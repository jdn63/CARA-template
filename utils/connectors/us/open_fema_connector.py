"""
OpenFEMA connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/fema_data.py.
Filters by the jurisdiction's state code and returns disaster declarations,
NFIP redacted claims, and Hazard Mitigation Assistance projects. Keyless.
"""

from utils.connectors.us._stub_base import StubUSConnector


class OpenFEMAConnector(StubUSConnector):
    SOURCE = {
        'name': 'OpenFEMA',
        'url': 'https://www.fema.gov/about/reports-and-data/openfema',
        'update_frequency': 'weekly',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (county and state)',
        'notes': 'Disaster Declarations, NFIP Redacted Claims, HMA Projects. Keyless.',
        'wisconsin_source': 'utils/fema_data.py',
    }
