"""
NOAA National Weather Service connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/heat_risk.py.
Maps a jurisdiction to NWS grid points and returns heat forecasts and weather
alerts. The NWS API is keyless.
"""

from utils.connectors.us._stub_base import StubUSConnector


class NWSConnector(StubUSConnector):
    SOURCE = {
        'name': 'NOAA National Weather Service',
        'url': 'https://www.weather.gov/documentation/services-web-api',
        'update_frequency': 'hourly',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (grid points)',
        'notes': 'Heat forecasts and active weather alerts. Keyless.',
        'wisconsin_source': 'utils/heat_risk.py',
    }
