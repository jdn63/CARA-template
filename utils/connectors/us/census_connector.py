"""
US Census ACS connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/census_data.py.
Returns American Community Survey demographic and socioeconomic estimates
per jurisdiction. Requires CENSUS_API_KEY.
"""

from utils.connectors.us._stub_base import StubUSConnector


class CensusConnector(StubUSConnector):
    SOURCE = {
        'name': 'US Census Bureau (ACS)',
        'url': 'https://www.census.gov/programs-surveys/acs/',
        'update_frequency': 'annual',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (county and tract)',
        'notes': 'American Community Survey 5-year estimates. Requires CENSUS_API_KEY.',
        'wisconsin_source': 'utils/census_data.py',
    }
