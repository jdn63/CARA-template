"""
CDC NSSP Emergency Department Visits connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/nssp_respiratory.py.
Filters by state/jurisdiction and returns the percent of ED visits for
Influenza, COVID-19, and RSV. Keyless; updated weekly.
"""

from utils.connectors.us._stub_base import StubUSConnector


class CDCNSSPConnector(StubUSConnector):
    SOURCE = {
        'name': 'CDC NSSP Emergency Department Visits',
        'url': 'https://data.cdc.gov/resource/vutn-jzwm.json',
        'update_frequency': 'weekly',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (state)',
        'notes': 'Percent of ED visits for Influenza, COVID-19, RSV. Keyless.',
        'wisconsin_source': 'utils/nssp_respiratory.py',
    }
