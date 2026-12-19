"""
Regression and feature tests for CARA Template v2.0.0 modernization:
  - Honest unavailability across all 8 domains (never returns fabricated 0.0)
  - Midpoint percentile scaling + single-pass SVI composite
  - SnapshotLoader (CSV and JSON, FIPS zero-padding, demo bundle)
  - Parameterized US federal connectors (snapshot-backed + mocked live HTTP)
  - Practitioner exports (Print Summary, CSV, Kaiser Permanente HVA)
  - Interactive setup wizard (--non-interactive YAML generation)
"""

import csv
import json
import os
from unittest.mock import MagicMock, patch

import pytest
import yaml


def test_all_domains_return_unavailable_on_empty_cache():
    from utils.risk_engine import compute_all_domains

    jconfig = {"jurisdiction": {"short_name": "MN", "population": 500000}}
    for profile in ("us_state", "international"):
        results = compute_all_domains(
            connector_data={},
            jurisdiction_config=jconfig,
            profile=profile,
        )
        for domain_id, res in results.items():
            assert res.get("available") is False, f"{profile}/{domain_id} fabricated available=True"
            assert res.get("score") is None, f"{profile}/{domain_id} fabricated score={res.get('score')}"


def test_midpoint_percentiles_and_single_pass_svi():
    from utils.risk_engine import apply_single_svi_composite, midpoint_percentiles

    pct = midpoint_percentiles({"A": 0.1, "B": 0.2, "C": 0.2, "D": 0.5, "E": None})
    assert pct["E"] is None
    assert abs(pct["A"] - 0.125) < 1e-4
    assert abs(pct["B"] - 0.5) < 1e-4
    assert abs(pct["C"] - 0.5) < 1e-4
    assert abs(pct["D"] - 0.875) < 1e-4

    # Single-pass SVI blend (85% hazard + 15% SVI)
    blended = apply_single_svi_composite(0.80, 0.40, svi_weight=0.15)
    assert abs(blended - 0.74) < 1e-4
    # Missing SVI leaves hazard score untouched
    assert apply_single_svi_composite(0.80, None, svi_weight=0.15) == 0.80


def test_snapshot_loader_csv_json_and_demo_bundle(tmp_path):
    from utils.snapshot_loader import SnapshotLoader

    csv_file = tmp_path / "cdc_svi.csv"
    with open(csv_file, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["fips", "svi_percentile"])
        w.writerow(["8031", "0.61"])  # 4-digit FIPS auto-padded to 08031

    json_file = tmp_path / "nid.json"
    json_file.write_text(
        json.dumps({"08031": {"high_hazard_dam_count": 4, "downstream_population_exposed": 9000}}),
        encoding="utf-8",
    )

    loader = SnapshotLoader(str(tmp_path))
    svi_rec = loader.get_record("cdc_svi", "08031")
    assert svi_rec is not None and abs(svi_rec["svi_percentile"] - 0.61) < 1e-6

    nid_rec = loader.get_record("nid", "08031")
    assert nid_rec is not None and nid_rec["high_hazard_dam_count"] == 4

    # Bundled Minnesota demo bundle loads cleanly
    prod_loader = SnapshotLoader()
    bundle = prod_loader.load_demo_bundle("MN")
    assert "27053" in bundle and "fema_nri" in bundle["27053"]


def test_parameterized_us_connectors_snapshot_and_live(tmp_path):
    from utils.connectors.us.cdc_places_connector import CDCPlacesConnector
    from utils.connectors.us.fema_nri_connector import FEMANRIConnector
    from utils.connectors.us.open_fema_connector import OpenFEMAConnector

    # Snapshot-backed FEMA NRI connector reads custom snapshot dir
    (tmp_path / "fema_nri.json").write_text(
        json.dumps({"27053": {"event_count": 40, "declaration_count": 10, "years_analyzed": 20}}),
        encoding="utf-8",
    )
    nri = FEMANRIConnector(snapshot_dir=str(tmp_path))
    assert nri.is_available() is True
    nri_res = nri.fetch("27053")
    assert nri_res["available"] is True and nri_res["event_count"] == 40

    # Mocked OpenFEMA live API call works for any 5-digit county FIPS
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "DisasterDeclarationsSummaries": [
            {"disasterNumber": 4001, "fyDeclared": 2015},
            {"disasterNumber": 4502, "fyDeclared": 2024},
        ]
    }
    mock_resp.raise_for_status.return_value = None
    with patch("utils.connectors.us.open_fema_connector.requests.get", return_value=mock_resp):
        fema = OpenFEMAConnector(snapshot_dir=str(tmp_path))
        res = fema.fetch("08031")
        assert res["available"] is True
        assert res["declaration_count"] == 2
        assert res["years_analyzed"] == 10

    # Mocked CDC PLACES live API call maps measure IDs cleanly
    places_resp = MagicMock()
    places_resp.json.return_value = [
        {"measureid": "COPD", "data_value": "5.4"},
        {"measureid": "DIABETES", "data_value": "8.9"},
    ]
    places_resp.raise_for_status.return_value = None
    with patch("utils.connectors.us.cdc_places_connector.requests.get", return_value=places_resp):
        places = CDCPlacesConnector(snapshot_dir=str(tmp_path))
        pres = places.fetch("08031")
        assert pres["available"] is True
        assert pres["copd_prevalence_pct"] == 5.4
        assert pres["diabetes_prevalence_pct"] == 8.9


def test_practitioner_export_routes(tmp_path, monkeypatch):
    monkeypatch.setenv("CARA_PROFILE", "us_state")
    monkeypatch.setenv("ENABLE_SCRAPERS", "0")
    monkeypatch.setenv("SESSION_SECRET", "test-secret")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/exports.db")

    from app import create_app

    app = create_app()
    client = app.test_client()

    # Demo Mode automatically loads Minnesota sample when config/jurisdiction.yaml is absent
    summary = client.get("/dashboard/27053/summary")
    assert summary.status_code == 200
    assert b"Hennepin County" in summary.data

    csv_resp = client.get("/dashboard/27053/export/csv")
    assert csv_resp.status_code == 200
    assert "text/csv" in csv_resp.content_type
    assert b"TOTAL_COMPOSITE" in csv_resp.data

    kp_resp = client.get("/dashboard/27053/export/kp-hva")
    assert kp_resp.status_code == 200
    assert "text/csv" in kp_resp.content_type
    assert b"Probability (0-3)" in kp_resp.data


def test_setup_wizard_generates_valid_yaml(tmp_path):
    from setup_jurisdiction import build_config, write_outputs

    out_yaml = tmp_path / "jurisdiction.yaml"
    cfg = build_config(
        name="Colorado Risk Assessment",
        short_name="CO",
        profile="us_state",
        country_code="US",
        agency="CDPHE",
        subdivisions=[("08031", "Denver County"), ("08013", "Boulder County")],
        region_name="Front Range",
    )
    write_outputs(cfg, str(out_yaml), write_env=False)
    loaded = yaml.safe_load(out_yaml.read_text(encoding="utf-8"))
    assert loaded["jurisdiction"]["short_name"] == "CO"
    assert len(loaded["jurisdiction"]["subdivisions"]) == 2
    assert loaded["jurisdiction"]["regional_groups"][0]["name"] == "Front Range"
