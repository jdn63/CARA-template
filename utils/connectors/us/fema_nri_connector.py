"""FEMA National Risk Index (NRI) snapshot-backed connector."""
from utils.connectors.us._snapshot_base import SnapshotUSConnector


class FEMANRIConnector(SnapshotUSConnector):
    CONNECTOR_NAME = "fema_nri"
    SOURCE = {
        "name": "FEMA National Risk Index (NRI)",
        "url": "https://hazards.fema.gov/nri/data-resources",
        "update_frequency": "annual",
        "notes": "Drop your state's county-level NRI CSV or JSON at data/snapshots/fema_nri.csv (keyed by 5-digit FIPS).",
    }
