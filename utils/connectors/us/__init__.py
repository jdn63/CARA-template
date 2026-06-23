"""
US-specific connector stubs for CARA template.

These connectors wrap the Wisconsin CARA data utilities for use in other
US state deployments. Each stub documents which Wisconsin source file to
adapt and what the connector expects.

All US connectors currently ship as stubs (subclasses of
_stub_base.StubUSConnector; is_available() is False until fetch() is implemented):
    airnow_connector.AirNowConnector          — EPA AirNow (requires AIRNOW_API_KEY)
    nws_connector.NWSConnector                — NOAA NWS heat forecasts (keyless)
    open_fema_connector.OpenFEMAConnector     — OpenFEMA declarations/NFIP/HMA (keyless)
    cdc_nssp_connector.CDCNSSPConnector       — CDC NSSP ED visits (keyless)
    fema_nri_connector.FEMANRIConnector       — FEMA National Risk Index
    noaa_ncei_connector.NOAANCEIConnector     — NOAA Storm Events
    cdc_svi_connector.CDCSVIConnector         — CDC Social Vulnerability Index
    chr_connector.CHRConnector                — County Health Rankings
    cdc_arbonet_connector.CDCArboNETConnector — CDC ArboNET vector-borne disease
    nid_connector.NIDConnector                — USACE National Inventory of Dams
    census_connector.CensusConnector          — US Census ACS (requires CENSUS_API_KEY)
    cdc_places_connector.CDCPlacesConnector   — CDC PLACES

To activate a stub connector:
1. Implement its fetch() method by adapting the Wisconsin source file noted in
   each connector's module docstring, and update is_available().
2. Add the connector name to config/profiles/us_state.yaml under connectors:.
3. Register any required environment variables in .env.example.
"""
