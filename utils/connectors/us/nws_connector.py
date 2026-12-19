"""
National Weather Service (NWS) Active Alerts connector (US State profile).

Queries the free, keyless api.weather.gov alerts endpoint filtered by the
2-letter state code from ``config/jurisdiction.yaml`` (``short_name``).
"""

import logging
from typing import Any, Dict

import requests

from utils.connectors.base_connector import BaseConnector

logger = logging.getLogger(__name__)

NWS_ALERTS_URL = "https://api.weather.gov/alerts/active"


class NWSConnector(BaseConnector):
    """Fetches active NWS weather alerts for any US state."""

    def __init__(self, state_code: str = "", timeout: int = 12, **kwargs):
        super().__init__(**kwargs)
        self.state_code = (state_code or "").strip().upper()
        self.timeout = timeout

    def fetch(self, jurisdiction_id: str, **kwargs) -> Dict[str, Any]:
        area = (kwargs.get("state_code") or self.state_code).strip().upper()
        if len(area) != 2:
            return self._unavailable_response(
                "NWS connector requires a 2-letter US state code (jurisdiction.short_name)."
            )
        try:
            resp = requests.get(
                NWS_ALERTS_URL,
                params={"area": area},
                headers={"User-Agent": "CARA-Template/2.0 (public-health-preparedness)"},
                timeout=self.timeout,
            )
            resp.raise_for_status()
            features = resp.json().get("features", [])
            alerts = [
                {
                    "event": f.get("properties", {}).get("event"),
                    "severity": f.get("properties", {}).get("severity"),
                    "headline": f.get("properties", {}).get("headline"),
                }
                for f in features[:25]
            ]
            return {
                "available": True,
                "active_alert_count": len(features),
                "alerts": alerts,
                "sources": [f"National Weather Service Alerts API ({area})"],
            }
        except Exception as exc:
            logger.warning("NWS alerts fetch failed for %s: %s", area, exc)
            return self._unavailable_response(f"NWS API error: {exc}")

    def is_available(self) -> bool:
        return len(self.state_code) == 2

    def source_info(self) -> Dict[str, str]:
        return {
            "name": "National Weather Service Active Alerts",
            "url": "https://www.weather.gov/documentation/services-web-api",
            "update_frequency": "hourly",
            "license": "Public Domain",
            "geographic_coverage": "United States (by 2-letter state code)",
            "notes": "Free, no API key required.",
        }
