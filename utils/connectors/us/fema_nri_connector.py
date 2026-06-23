"""
FEMA National Risk Index connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/nri_data.py.
Returns a composite natural-hazard risk index per county from the static
FEMA NRI CSV download.
"""

from utils.connectors.us._stub_base import StubUSConnector


class FEMANRIConnector(StubUSConnector):
    SOURCE = {
        'name': 'FEMA National Risk Index',
        'url': 'https://hazards.fema.gov/nri/',
        'update_frequency': 'annual',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (county and tract)',
        'notes': 'Composite natural-hazard risk index. Distributed as a static CSV.',
        'wisconsin_source': 'utils/nri_data.py',
    }
