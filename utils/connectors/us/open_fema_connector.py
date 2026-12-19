"""
OpenFEMA Disaster Declarations connector (US State / County profile).

Queries the free, keyless OpenFEMA DisasterDeclarationsSummaries v2 API for any
US county identified by its 5-digit county FIPS code (e.g. ``27053``).
Falls back to ``data/snapshots/open_fema.json|.csv`` if present.
"""

import logging
from typing import Any, Dict

import requests

from utils.connectors.base_connector import BaseConnector
from utils.snapshot_loader import SnapshotLoader

logger = logging.getLogger(__name__)

OPENFEMA_URL = "https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries"


def _split_fips(jurisdiction_id: str):
    digits = "".join(ch for ch in str(jurisdiction_id) if ch.isdigit())
    if len(digits) == 4:
        digits = digits.zfill(5)
    if len(digits) == 5:
        return digits[:2], digits[2:]
    return None, None


class OpenFEMAConnector(BaseConnector):
    """Fetches federal disaster declaration counts for any US county FIPS."""

    def __init__(self, timeout: int = 15, snapshot_dir: str = None, **kwargs):
        super().__init__(**kwargs)
        self.timeout = timeout
        self.loader = SnapshotLoader(snapshot_dir) if snapshot_dir else SnapshotLoader()

    def fetch(self, jurisdiction_id: str, **kwargs) -> Dict[str, Any]:
        snap = self.loader.get_record("open_fema", jurisdiction_id)
        if snap:
            snap["available"] = True
            snap.setdefault("sources", ["OpenFEMA Disaster Declarations (snapshot)"])
            return snap

        state_fips, county_fips = _split_fips(jurisdiction_id)
        if not state_fips:
            return self._unavailable_response(
                f"OpenFEMA requires a 5-digit US county FIPS code; got '{jurisdiction_id}'."
            )

        try:
            filt = f"fipsStateCode eq '{state_fips}' and fipsCountyCode eq '{county_fips}'"
            resp = requests.get(
                OPENFEMA_URL,
                params={
                    "$filter": filt,
                    "$select": "disasterNumber,incidentType,fyDeclared",
                    "$top": 1000,
                },
                timeout=self.timeout,
            )
            resp.raise_for_status()
            rows = resp.json().get("DisasterDeclarationsSummaries", [])
            unique_disasters = {r.get("disasterNumber") for r in rows if r.get("disasterNumber")}
            years = [int(r["fyDeclared"]) for r in rows if r.get("fyDeclared")]
            years_span = (max(years) - min(years) + 1) if years else 0
            return {
                "available": True,
                "declaration_count": len(unique_disasters),
                "disaster_declarations": len(unique_disasters),
                "event_count": len(rows),
                "years_analyzed": years_span,
                "sources": ["OpenFEMA Disaster Declarations v2 API"],
            }
        except Exception as exc:
            logger.warning("OpenFEMA fetch failed for %s: %s", jurisdiction_id, exc)
            return self._unavailable_response(f"OpenFEMA API error: {exc}")

    def is_available(self) -> bool:
        return True

    def source_info(self) -> Dict[str, str]:
        return {
            "name": "OpenFEMA Disaster Declarations v2",
            "url": "https://www.fema.gov/about/openfema/data-sets",
            "update_frequency": "daily",
            "license": "Public Domain",
            "geographic_coverage": "United States (all counties/territories)",
            "notes": "Free, no API key required. Uses 5-digit county FIPS.",
        }
