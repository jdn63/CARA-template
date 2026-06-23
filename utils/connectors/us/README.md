## US Connector Stubs

This directory contains connectors for US-specific data sources used by the `us_state` profile.

Every connector below ships as a runnable stub (a subclass of
`_stub_base.StubUSConnector`) that reports `is_available() == False`, so the template runs
out of the box. When a connector is unavailable, the risk engine simply excludes that domain
from scoring rather than crashing or fabricating a zero. To turn a stub into a real
connector, implement its `fetch()` by adapting the Wisconsin source noted in the file's
module docstring and update `is_available()`.

Stub connectors:

- `airnow_connector.py` — EPA AirNow API (requires AIRNOW_API_KEY)
- `nws_connector.py` — NOAA NWS heat forecasts and alerts (no key required)
- `open_fema_connector.py` — OpenFEMA Disaster Declarations and NFIP Claims (no key required)
- `cdc_nssp_connector.py` — CDC NSSP ED visits (no key required)
- `fema_nri_connector.py` — FEMA National Risk Index (static CSV)
- `cdc_svi_connector.py` — CDC SVI ArcGIS REST API (no key required)
- `census_connector.py` — US Census ACS (requires CENSUS_API_KEY)
- `chr_connector.py` — County Health Rankings annual CSV (no key required)
- `cdc_places_connector.py` — CDC PLACES Socrata API (no key required)
- `cdc_arbonet_connector.py` — CDC ArboNET vector-borne disease (no key required)
- `noaa_ncei_connector.py` — NOAA Storm Events Database (no key required)
- `nid_connector.py` — USACE National Inventory of Dams (no key required)

Each connector should implement:

```python
class MyConnector(BaseConnector):
    def fetch(self, jurisdiction_id: str, **kwargs) -> Dict[str, Any]: ...
    def is_available(self) -> bool: ...
    def source_info(self) -> Dict[str, str]: ...
```

See `utils/connectors/base_connector.py` for the full interface.
See `docs/adding_custom_connector.md` for a step-by-step guide.
