# Adapting CARA for a US State, County, Territory, or Tribal Nation

This guide walks through standing up CARA for any US jurisdiction using the
`us_state` profile. No Wisconsin-specific files are required; all US federal
connectors are parameterized by your 2-letter state code and 5-digit county
FIPS codes.

## Step 1: Run the Setup Wizard

From the repository root:

```bash
pip install -r requirements.txt
python setup_jurisdiction.py
```

When prompted, choose `us_state`, enter your state or locality name, 2-letter
state code (for example `CO`, `MN`, or `OH`), and your counties as
`FIPS:County Name` pairs (for example `08031:Denver County,08013:Boulder County`).

The wizard writes `config/jurisdiction.yaml` and a starter `.env`. You can
edit `config/jurisdiction.yaml` later to add all counties in your state and
organize them into `regional_groups` (such as Healthcare Coalitions or public
health regions).

## Step 2: Launch Locally (Zero Database Setup Required)

```bash
python main.py
```

By default, leaving `DATABASE_URL` blank uses a local SQLite database
(`cara_local.db`) so you can verify your configuration immediately. For
production deployments (such as Render or Railway), set `DATABASE_URL` to a
PostgreSQL connection string and set a strong `SESSION_SECRET`.

## Step 3: Live Federal Connectors (Work Out of the Box)

The following connectors query public US federal APIs automatically using your
5-digit county FIPS codes and 2-letter state code:

| Connector | Data Provided | API Key Needed? |
|-----------|---------------|-----------------|
| `open_fema` | OpenFEMA Disaster Declarations v2 | No |
| `cdc_places` | County COPD, diabetes, CHD, asthma prevalence | No |
| `census` | ACS 5-Year population, poverty, insurance coverage | Optional (`CENSUS_API_KEY`) |
| `nws` | National Weather Service active weather alerts | No |
| `airnow` | EPA AirNow current AQI (or annual AirData snapshot) | Optional (`AIRNOW_API_KEY`) |

The background scheduler (`ENABLE_SCRAPERS=1`) refreshes these connectors into
the database cache. User page loads read only from the cache and never block on
external APIs.

## Step 4: Drop Static National Snapshots (Optional, Recommended)

Several authoritative federal datasets are published as annual national CSV
downloads rather than per-county APIs. To include them without writing any
code, filter the official CSV to your state's counties (with a `fips` column
containing 5-digit county FIPS codes) and drop the file into `data/snapshots/`:

- `data/snapshots/fema_nri.csv` — FEMA National Risk Index (`fips`, `event_count`, `declaration_count`, `years_analyzed`, `housing_pre1980_pct`, `pop_density_km2`)
- `data/snapshots/cdc_svi.csv` — CDC/ATSDR Social Vulnerability Index (`fips`, `svi_percentile`)
- `data/snapshots/chr.csv` — County Health Rankings (`fips`, `primary_care_per_100k`, `flu_vaccination_rate`, `food_insecurity_rate`)
- `data/snapshots/nid.csv` — USACE National Inventory of Dams (`fips`, `high_hazard_dam_count`, `downstream_population_exposed`)
- `data/snapshots/noaa_ncei.csv` — NOAA NCEI Storm Events / Extreme Heat (`fips`, `heat_days_over_90f`, `heat_wave_events_annual`)
- `data/snapshots/cdc_arbonet.csv` — CDC ArboNET / Vector-Borne Disease (`fips`, `lyme_cases_per_100k`, `wnv_cases_per_100k`)

Any connector whose snapshot file is not present cleanly reports
`available: False` and is excluded from the composite (remaining weights
renormalize automatically) rather than fabricating zeros.

## Step 5: Customize Domain Weights and Regional Groups

- Default weights live in `config/risk_weights.yaml` under `profiles.us_state`
  (clean 5% tiers summing to 1.00).
- To override weights for your jurisdiction without modifying the shared
  profile, add an `overrides.weights` block in `config/jurisdiction.yaml`.
- Define multi-county coalitions or preparedness regions under
  `jurisdiction.regional_groups`; CARA automatically creates `/region/<id>` and
  `/region-data/<id>` rollups for each group.

## Step 6: Verify Before Deploying

```bash
CARA_PROFILE=us_state python verify_profile.py config/jurisdiction.yaml
pytest -q
```

For a full production example of CARA adapted to a 72-county state, see the
Wisconsin reference repository at https://github.com/jdn63/CARA.
