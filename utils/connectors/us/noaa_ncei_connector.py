"""NOAA NCEI Storm Events & Climate snapshot-backed connector."""
from utils.connectors.us._snapshot_base import SnapshotUSConnector


class NOAANCEIConnector(SnapshotUSConnector):
    CONNECTOR_NAME = "noaa_ncei"
    SOURCE = {
        "name": "NOAA NCEI Storm Events & Climate Normals",
        "url": "https://www.ncdc.noaa.gov/stormevents/",
        "update_frequency": "monthly / annual snapshot",
        "notes": "Drop county event or heat-day summaries at data/snapshots/noaa_ncei.csv (keyed by 5-digit FIPS).",
    }
