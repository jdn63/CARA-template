"""
Shared snapshot-backed base class for US federal dataset connectors.

Many authoritative US county datasets (FEMA National Risk Index, CDC Social
Vulnerability Index, County Health Rankings, USACE National Inventory of Dams,
NOAA Storm Events) are distributed as static national CSV/JSON downloads rather
than per-county REST APIs.

Any connector subclassing ``SnapshotUSConnector`` automatically reads
``data/snapshots/<CONNECTOR_NAME>.json`` or ``.csv`` keyed by 5-digit county
FIPS code (for example ``27053`` for Hennepin County, MN). If no snapshot file
is present, ``is_available()`` returns ``False`` and the risk engine cleanly
excludes that domain rather than fabricating a score.
"""

import logging
from typing import Any, Dict, Optional

from utils.connectors.base_connector import BaseConnector
from utils.snapshot_loader import SnapshotLoader

logger = logging.getLogger(__name__)


class SnapshotUSConnector(BaseConnector):
    """Base class for US connectors backed by ``data/snapshots/<name>.json|.csv``."""

    CONNECTOR_NAME: str = ""
    SOURCE: Dict[str, str] = {}

    def __init__(self, snapshot_dir: Optional[str] = None, **kwargs):
        super().__init__(**kwargs)
        self.loader = SnapshotLoader(snapshot_dir) if snapshot_dir else SnapshotLoader()

    def fetch(self, jurisdiction_id: str, **kwargs) -> Dict[str, Any]:
        record = self.loader.get_record(self.CONNECTOR_NAME, jurisdiction_id)
        if not record:
            return self._unavailable_response(
                f"No {self.SOURCE.get('name', self.CONNECTOR_NAME)} snapshot record "
                f"for jurisdiction '{jurisdiction_id}'. Drop a CSV or JSON file at "
                f"data/snapshots/{self.CONNECTOR_NAME}.csv (or .json) keyed by FIPS."
            )
        payload = dict(record)
        payload["available"] = True
        payload.setdefault("sources", [self.SOURCE.get("name", self.CONNECTOR_NAME)])
        return payload

    def is_available(self) -> bool:
        return self.loader.has_snapshot(self.CONNECTOR_NAME)

    def source_info(self) -> Dict[str, str]:
        return {
            "name": self.SOURCE.get("name", self.__class__.__name__),
            "url": self.SOURCE.get("url", ""),
            "update_frequency": self.SOURCE.get("update_frequency", "annual"),
            "license": self.SOURCE.get("license", "Public Domain"),
            "geographic_coverage": self.SOURCE.get("geographic_coverage", "United States (county FIPS)"),
            "notes": self.SOURCE.get(
                "notes",
                f"Reads data/snapshots/{self.CONNECTOR_NAME}.csv or .json keyed by 5-digit county FIPS.",
            ),
        }
