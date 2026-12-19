"""USACE National Inventory of Dams (NID) snapshot-backed connector."""
from utils.connectors.us._snapshot_base import SnapshotUSConnector


class NIDConnector(SnapshotUSConnector):
    CONNECTOR_NAME = "nid"
    SOURCE = {
        "name": "USACE National Inventory of Dams (NID)",
        "url": "https://nid.sec.usace.army.mil/",
        "update_frequency": "annual",
        "notes": "Drop county-aggregated dam counts at data/snapshots/nid.csv (columns: fips, high_hazard_dam_count, downstream_population_exposed).",
    }
