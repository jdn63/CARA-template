"""
NOAA NCEI Storm Events connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/storm_events.py.
Returns historical storm event counts and damages per county from the NOAA
Storm Events Database.
"""

from utils.connectors.us._stub_base import StubUSConnector


class NOAANCEIConnector(StubUSConnector):
    SOURCE = {
        'name': 'NOAA NCEI Storm Events Database',
        'url': 'https://www.ncdc.noaa.gov/stormevents/',
        'update_frequency': 'monthly',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (county)',
        'notes': 'Historical severe weather events, injuries, deaths, and damages.',
        'wisconsin_source': 'utils/storm_events.py',
    }
