"""
CDC PLACES County Data connector (US State / County profile).

Queries the free, keyless CDC PLACES County Data Socrata API for any US county
identified by its 5-digit FIPS code (``locationid``) and extracts chronic
disease prevalence indicators used by CARA's Health Metrics domain.
"""

import logging
from typing import Any, Dict

import requests

from utils.connectors.base_connector import BaseConnector
from utils.snapshot_loader import SnapshotLoader

logger = logging.getLogger(__name__)

CDC_PLACES_URL = "https://data.cdc.gov/resource/swc5-untb.json"
MEASURE_MAP = {
    "COPD": "copd_prevalence_pct",
    "DIABETES": "diabetes_prevalence_pct",
    "CHD": "cardiovascular_prevalence_pct",
    "CASTHMA": "asthma_prevalence_pct",
}


class CDCPlacesConnector(BaseConnector):
    """Fetches county-level chronic disease prevalence from CDC PLACES."""

    def __init__(self, timeout: int = 15, snapshot_dir: str = None, **kwargs):
        super().__init__(**kwargs)
        self.timeout = timeout
        self.loader = SnapshotLoader(snapshot_dir) if snapshot_dir else SnapshotLoader()

    def fetch(self, jurisdiction_id: str, **kwargs) -> Dict[str, Any]:
        snap = self.loader.get_record("cdc_places", jurisdiction_id)
        if snap:
            snap["available"] = True
            snap.setdefault("sources", ["CDC PLACES (snapshot)"])
            return snap

        fips = "".join(ch for ch in str(jurisdiction_id) if ch.isdigit()).zfill(5)
        if len(fips) != 5:
            return self._unavailable_response(
                f"CDC PLACES requires a 5-digit US county FIPS; got '{jurisdiction_id}'."
            )

        try:
            resp = requests.get(
                CDC_PLACES_URL,
                params={
                    "locationid": fips,
                    "data_value_type": "Crude prevalence",
                    "$limit": 200,
                },
                timeout=self.timeout,
            )
            resp.raise_for_status()
            rows = resp.json()
            out: Dict[str, Any] = {}
            for row in rows:
                mid = row.get("measureid")
                if mid in MEASURE_MAP and row.get("data_value") is not None:
                    try:
                        out[MEASURE_MAP[mid]] = float(row["data_value"])
                    except (TypeError, ValueError):
                        continue
            if not out:
                return self._unavailable_response(f"No CDC PLACES records returned for FIPS {fips}")
            out["available"] = True
            out["sources"] = ["CDC PLACES County Data API"]
            return out
        except Exception as exc:
            logger.warning("CDC PLACES fetch failed for %s: %s", jurisdiction_id, exc)
            return self._unavailable_response(f"CDC PLACES API error: {exc}")

    def is_available(self) -> bool:
        return True

    def source_info(self) -> Dict[str, str]:
        return {
            "name": "CDC PLACES County Data",
            "url": "https://www.cdc.gov/places/",
            "update_frequency": "annual",
            "license": "Public Domain",
            "geographic_coverage": "United States (all counties)",
            "notes": "Free Socrata API, no key required. Uses 5-digit county FIPS.",
        }
