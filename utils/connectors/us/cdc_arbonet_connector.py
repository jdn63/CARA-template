"""
CDC ArboNET vector-borne disease connector (stub).

Implement fetch() by adapting the Wisconsin reference:
utils/disease_surveillance.py. Returns arboviral disease incidence
(e.g. West Nile, La Crosse) per jurisdiction from CDC ArboNET.
"""

from utils.connectors.us._stub_base import StubUSConnector


class CDCArboNETConnector(StubUSConnector):
    SOURCE = {
        'name': 'CDC ArboNET',
        'url': 'https://www.cdc.gov/mosquitoes/php/arbonet/',
        'update_frequency': 'annual',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (state and county)',
        'notes': 'National arboviral surveillance system.',
        'wisconsin_source': 'utils/disease_surveillance.py',
    }
