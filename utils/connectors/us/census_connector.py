"""
US Census ACS 5-Year County connector (US State / County profile).

Queries the free US Census Bureau ACS 5-Year API for any US county by 5-digit
FIPS code. Optional ``CENSUS_API_KEY`` environment variable raises rate limits
but is not required for small deployments.
"""

import logging
import os
from typing import Any, Dict

import requests

from utils.connectors.base_connector import BaseConnector
from utils.snapshot_loader import SnapshotLoader

logger = logging.getLogger(__name__)

ACS_URL = "https://api.census.gov/data/2023/acs/acs5"
# Total pop, poverty count, poverty universe, total housing, pre-1980 housing sum proxies
ACS_VARS = "B01003_001E,B17001_002E,B17001_001E,B27010_001E,B27010_017E,B27010_033E,B27010_050E,B27010_066E"


class CensusConnector(BaseConnector):
    """Fetches county population, poverty, and insurance coverage from US Census ACS."""

    def __init__(self, timeout: int = 15, snapshot_dir: str = None, **kwargs):
        super().__init__(**kwargs)
        self.timeout = timeout
        self.api_key = os.environ.get("CENSUS_API_KEY", "").strip()
        self.loader = SnapshotLoader(snapshot_dir) if snapshot_dir else SnapshotLoader()

    def fetch(self, jurisdiction_id: str, **kwargs) -> Dict[str, Any]:
        snap = self.loader.get_record("census", jurisdiction_id)
        if snap:
            snap["available"] = True
            snap.setdefault("sources", ["US Census ACS 5-Year (snapshot)"])
            return snap

        digits = "".join(ch for ch in str(jurisdiction_id) if ch.isdigit()).zfill(5)
        if len(digits) != 5:
            return self._unavailable_response(
                f"Census ACS requires a 5-digit US county FIPS; got '{jurisdiction_id}'."
            )

        state_fips, county_fips = digits[:2], digits[2:]
        params = {
            "get": f"NAME,{ACS_VARS}",
            "for": f"county:{county_fips}",
            "in": f"state:{state_fips}",
        }
        if self.api_key:
            params["key"] = self.api_key

        try:
            resp = requests.get(ACS_URL, params=params, timeout=self.timeout)
            resp.raise_for_status()
            rows = resp.json()
            if not rows or len(rows) < 2:
                return self._unavailable_response(f"No Census ACS row for FIPS {digits}")
            header, values = rows[0], rows[1]
            rec = dict(zip(header, values))

            def _num(key: str) -> float:
                try:
                    return float(rec.get(key) or 0)
                except (TypeError, ValueError):
                    return 0.0

            pop = _num("B01003_001E")
            pov_num = _num("B17001_002E")
            pov_den = _num("B17001_001E")
            ins_den = _num("B27010_001E")
            uninsured = (
                _num("B27010_017E")
                + _num("B27010_033E")
                + _num("B27010_050E")
                + _num("B27010_066E")
            )
            out: Dict[str, Any] = {
                "available": True,
                "population": int(pop),
                "sources": ["US Census Bureau ACS 5-Year API"],
            }
            if pov_den > 0:
                out["poverty_rate"] = round(pov_num / pov_den, 4)
            if ins_den > 0:
                out["insurance_coverage_rate"] = round(max(0.0, 1.0 - uninsured / ins_den), 4)
            return out
        except Exception as exc:
            logger.warning("Census ACS fetch failed for %s: %s", jurisdiction_id, exc)
            return self._unavailable_response(f"Census ACS API error: {exc}")

    def is_available(self) -> bool:
        return True

    def source_info(self) -> Dict[str, str]:
        return {
            "name": "US Census Bureau ACS 5-Year",
            "url": "https://www.census.gov/data/developers/data-sets/acs-5year.html",
            "update_frequency": "annual",
            "license": "Public Domain",
            "geographic_coverage": "United States (all counties)",
            "notes": "Free API; optional CENSUS_API_KEY increases rate limits.",
        }
