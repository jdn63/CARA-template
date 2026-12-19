"""CDC ArboNET / Vector-Borne Disease snapshot-backed connector."""
from utils.connectors.us._snapshot_base import SnapshotUSConnector


class CDCArboNETConnector(SnapshotUSConnector):
    CONNECTOR_NAME = "cdc_arbonet"
    SOURCE = {
        "name": "CDC ArboNET / Vector-Borne Disease Surveillance",
        "url": "https://www.cdc.gov/mosquitoes/php/arbonet/",
        "update_frequency": "annual",
        "notes": "Drop county incidence rates at data/snapshots/cdc_arbonet.csv (columns: fips, lyme_cases_per_100k, wnv_cases_per_100k).",
    }
