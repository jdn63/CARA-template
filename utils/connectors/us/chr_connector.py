"""
County Health Rankings connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/chr_data.py.
Returns annual county health outcome and factor measures from the County
Health Rankings & Roadmaps program.
"""

from utils.connectors.us._stub_base import StubUSConnector


class CHRConnector(StubUSConnector):
    SOURCE = {
        'name': 'County Health Rankings & Roadmaps',
        'url': 'https://www.countyhealthrankings.org/',
        'update_frequency': 'annual',
        'license': 'CC BY-NC-ND 4.0',
        'geographic_coverage': 'United States (county)',
        'notes': 'Health outcomes and health factors per county. Annual CSV.',
        'wisconsin_source': 'utils/chr_data.py',
    }
