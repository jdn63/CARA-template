# CARA Template (v2.0.0)

Comprehensive Automated Risk Assessment (CARA) — Deployable Template

CARA is an open-source geospatial public health and emergency preparedness risk
assessment platform. This template is designed to work out of the box for any
US state, county, territory, Tribal nation, or international jurisdiction.

## Zero-Config Quick Start (60 seconds)

```bash
git clone https://github.com/jdn63/CARA-template.git
cd CARA-template
pip install -r requirements.txt
python main.py
```

With no database setup and no API keys required:
- If `DATABASE_URL` is not set, CARA automatically uses a local SQLite database
  (`cara_local.db`) for development and testing (PostgreSQL is used whenever
  `DATABASE_URL` is provided in production).
- If `config/jurisdiction.yaml` does not exist yet, CARA launches in **Demo Mode**
  using bundled sample data (`config/samples/minnesota.yaml` + `data/snapshots/sample_mn.json`)
  so you can explore working dashboards, regional rollups, and exports immediately.

## Configure Your Own Jurisdiction

Run the interactive setup wizard to generate `config/jurisdiction.yaml` and `.env`:

```bash
python setup_jurisdiction.py
```

Or copy a starting file manually:
- `config/jurisdiction.yaml.example` — blank starter template
- `config/samples/minnesota.yaml` — US state example (`us_state` profile)
- `config/samples/libya.yaml` — international example (`international` profile)

Verify either sample profile end to end with the included smoke harness:

```bash
CARA_PROFILE=us_state      python verify_profile.py config/samples/minnesota.yaml
CARA_PROFILE=international python verify_profile.py config/samples/libya.yaml
```

## Two Deployment Profiles Included

**US State / County / Territory / Tribal Nation (`us_state`)**
- Live federal API connectors parameterized by 5-digit county FIPS and 2-letter
  state code (no custom code required): OpenFEMA Disaster Declarations v2,
  National Weather Service Active Alerts, CDC PLACES County Data, US Census
  ACS 5-Year, and EPA AirNow.
- Snapshot drop-folder (`data/snapshots/<name>.csv` or `.json`, keyed by 5-digit
  county FIPS) for static national datasets: FEMA NRI, CDC SVI, County Health
  Rankings, USACE National Inventory of Dams, NOAA NCEI Storm Events, and
  CDC ArboNET.
- Assessment framework: CDC PHEP (15 capabilities).

**International (`international`)**
- Global connectors: WHO Global Health Observatory, EM-DAT, ACLED conflict data,
  IDMC displacement data, OpenAQ, NOAA GSOD, World Bank Open Data, and GADM.
- Includes **Conflict and Displacement Risk** and generalized **Mass Casualty**
  domains.
- Assessment framework: WHO International Health Regulations (IHR 2005).

## Scoring Methodology (Aligned with CARA v3.12)

- **PHRAT Weighted Quadratic Mean:**
  `Hazard Composite = sqrt( sum( weight_i * score_i^2 ) )`
- **Clean 5% Weight Tiers:** Configurable per profile in `config/risk_weights.yaml`
  and overridable per jurisdiction in `config/jurisdiction.yaml`.
- **Midpoint Percentile Scale:** `midpoint_percentiles()` in `utils/risk_engine.py`
  places recurring hazard domains on a shared (0, 1) scale across subdivisions so
  stated weights match actual composite contributions.
- **Rare-Event Exception:** `mass_casualty` is listed under `raw_scale_domains`
  in `config/risk_weights.yaml` so low-probability mass-violence events stay on
  their raw baseline scale instead of being stretched into artificial High Risk.
- **Single-Pass Social Vulnerability:** `apply_single_svi_composite()` blends
  CDC SVI once at the composite layer (15% default) rather than double-counting
  it inside individual hazards.
- **Honest Unavailability:** Every domain returns `score: None` and
  `available: False` when no real data is cached; unavailable domains are
  excluded and remaining weights are renormalized rather than scored as zero.
- **Baseline Risk Framing:** Scores reflect baseline hazard exposure and
  population vulnerability; local preparedness and resilience are left to
  practitioner judgment.

## Built-In Practitioner Exports

Every jurisdiction dashboard includes one-click exports:
- **Print Risk Summary** (`/dashboard/<id>/summary`) — print/PDF-ready report
- **CSV Export** (`/dashboard/<id>/export/csv`) — all domain scores, weights, and sources
- **Kaiser Permanente HVA Export** (`/dashboard/<id>/export/kp-hva`) — ready for local HVA workshops

## Documentation

- `docs/adapting_for_us_state.md` — step-by-step guide for US states, counties, and Tribal nations
- `docs/adapting_for_international.md` — guide for international deployments
- `docs/adding_custom_connector.md` — how to add a custom local data source
- `docs/configuration_reference.md` — complete configuration reference

## Reference Implementation

The live Wisconsin deployment of CARA (https://github.com/jdn63/CARA) serves as
an optional real-world reference implementation.

## License

GNU Affero General Public License v3.0 (AGPLv3). See `LICENSE`.
