"""
CDC PLACES connector (stub).

Implement fetch() by adapting the Wisconsin reference: utils/places_data.py.
Returns model-based chronic disease and health risk behavior prevalence per
jurisdiction from the CDC PLACES Socrata API.
"""

from utils.connectors.us._stub_base import StubUSConnector


class CDCPlacesConnector(StubUSConnector):
    SOURCE = {
        'name': 'CDC PLACES',
        'url': 'https://www.cdc.gov/places/',
        'update_frequency': 'annual',
        'license': 'Public Domain',
        'geographic_coverage': 'United States (county, place, tract)',
        'notes': 'Model-based small-area estimates of chronic disease measures.',
        'wisconsin_source': 'utils/places_data.py',
    }
