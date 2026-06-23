"""
EPA AirNow connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/air_quality_data.py.
Maps a jurisdiction to its nearest AirNow monitoring stations and returns daily
AQI readings. Requires AIRNOW_API_KEY.
"""

from utils.connectors.us._stub_base import StubUSConnector


class AirNowConnector(StubUSConnector):
    SOURCE = {
        'name': 'EPA AirNow',
        'url': 'https://docs.airnowapi.org/',
        'update_frequency': 'daily',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (monitoring stations)',
        'notes': 'Daily AQI readings at monitoring stations. Requires AIRNOW_API_KEY.',
        'wisconsin_source': 'utils/air_quality_data.py',
    }
