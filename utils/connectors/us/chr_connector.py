"""County Health Rankings (CHR) snapshot-backed connector."""
from utils.connectors.us._snapshot_base import SnapshotUSConnector


class CHRConnector(SnapshotUSConnector):
    CONNECTOR_NAME = "chr"
    SOURCE = {
        "name": "County Health Rankings & Roadmaps",
        "url": "https://www.countyhealthrankings.org/health-data/methodology-and-sources/data-documentation",
        "update_frequency": "annual",
        "notes": "Drop your state's CHR CSV or JSON at data/snapshots/chr.csv (keyed by 5-digit FIPS).",
    }
