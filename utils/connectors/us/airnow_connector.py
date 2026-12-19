"""
EPA AirNow / AirData connector (US State / County profile).

Reads ``data/snapshots/airnow.json|.csv`` first (recommended for multi-year
annual AQI summaries like EPA AirData). When no snapshot is present and
``AIRNOW_API_KEY`` is configured plus lat/lon are supplied, queries the live
EPA AirNow current observation API.
"""

import logging
import os
from typing import Any, Dict

import requests

from utils.connectors.base_connector import BaseConnector
from utils.snapshot_loader import SnapshotLoader

logger = logging.getLogger(__name__)

AIRNOW_LATLON_URL = "https://www.airnowapi.org/aq/observation/latLong/current/"


class AirNowConnector(BaseConnector):
    """EPA AirNow / AirData connector for US jurisdictions."""

    def __init__(self, timeout: int = 12, snapshot_dir: str = None, **kwargs):
        super().__init__(**kwargs)
        self.api_key = os.environ.get("AIRNOW_API_KEY", "").strip()
        self.timeout = timeout
        self.loader = SnapshotLoader(snapshot_dir) if snapshot_dir else SnapshotLoader()

    def fetch(self, jurisdiction_id: str, **kwargs) -> Dict[str, Any]:
        snap = self.loader.get_record("airnow", jurisdiction_id)
        if snap:
            snap["available"] = True
            snap.setdefault("sources", ["EPA AirData / AirNow (snapshot)"])
            return snap

        lat = kwargs.get("lat")
        lon = kwargs.get("lon")
        if not self.api_key or lat is None or lon is None:
            return self._unavailable_response(
                "AirNow requires data/snapshots/airnow.csv (or .json), or AIRNOW_API_KEY with coordinates."
            )

        try:
            resp = requests.get(
                AIRNOW_LATLON_URL,
                params={
                    "format": "application/json",
                    "latitude": lat,
                    "longitude": lon,
                    "distance": 50,
                    "API_KEY": self.api_key,
                },
                timeout=self.timeout,
            )
            resp.raise_for_status()
            obs = resp.json()
            if not obs:
                return self._unavailable_response("No nearby AirNow monitoring observations")
            max_aqi = max(float(o.get("AQI", 0)) for o in obs)
            return {
                "available": True,
                "current_aqi": max_aqi,
                "station_count": len(obs),
                "sources": ["EPA AirNow API"],
            }
        except Exception as exc:
            logger.warning("AirNow fetch failed for %s: %s", jurisdiction_id, exc)
            return self._unavailable_response(f"AirNow API error: {exc}")

    def is_available(self) -> bool:
        return self.loader.has_snapshot("airnow") or bool(self.api_key)

    def source_info(self) -> Dict[str, str]:
        return {
            "name": "EPA AirNow / AirData",
            "url": "https://docs.airnowapi.org/",
            "update_frequency": "hourly / annual snapshot",
            "license": "Public Domain",
            "geographic_coverage": "United States",
            "notes": "Reads data/snapshots/airnow.csv|.json or live API with AIRNOW_API_KEY.",
        }
