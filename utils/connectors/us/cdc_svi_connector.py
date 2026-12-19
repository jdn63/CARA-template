"""CDC Social Vulnerability Index (SVI) snapshot-backed connector."""
from utils.connectors.us._snapshot_base import SnapshotUSConnector


class CDCSVIConnector(SnapshotUSConnector):
    CONNECTOR_NAME = "cdc_svi"
    SOURCE = {
        "name": "CDC/ATSDR Social Vulnerability Index (SVI)",
        "url": "https://www.atsdr.cdc.gov/placeandhealth/svi/data_documentation_download.html",
        "update_frequency": "biennial",
        "notes": "Drop your state's county SVI CSV or JSON at data/snapshots/cdc_svi.csv (columns: fips, svi_percentile).",
    }
