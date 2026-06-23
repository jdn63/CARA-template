"""
CDC Social Vulnerability Index connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/svi_data.py.
Returns the CDC/ATSDR SVI overall percentile and theme scores per county
from the CDC SVI ArcGIS REST service.
"""

from utils.connectors.us._stub_base import StubUSConnector


class CDCSVIConnector(StubUSConnector):
    SOURCE = {
        'name': 'CDC/ATSDR Social Vulnerability Index',
        'url': 'https://www.atsdr.cdc.gov/placeandhealth/svi/',
        'update_frequency': 'biennial',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (county and tract)',
        'notes': 'Social vulnerability percentile across four themes.',
        'wisconsin_source': 'utils/svi_data.py',
    }
