"""
Cache-only request path test.

Proves the T004 acceptance criterion: scoring a jurisdiction on a page render
reads connector data from the cache and NEVER instantiates or calls a live
connector. We make ConnectorRegistry explode if it is touched, feed synthetic
data through the cache reader, and confirm scoring still succeeds.
"""

import importlib


SYNTHETIC_CONNECTOR_DATA = {
    "acled": {"available": True, "violent_events_12mo": 120, "fatalities_12mo": 300,
              "conflict_intensity_score": 0.45, "trend_direction": "stable",
              "hotspot_districts": [], "events_by_type": {}},
    "worldbank": {"available": True, "vulnerability_index": 0.55,
                  "gdp_per_capita": 8500, "access_electricity": 72.0},
    "em_dat": {"available": True, "total_events_10yr": 18, "dominant_hazard": "Flood",
               "events_by_type": {"Flood": 10}},
}

JCONFIG = {"jurisdiction": {"name": "Test", "short_name": "TT", "country_code": "TT"}}


def test_score_jurisdiction_reads_cache_and_never_fetches_live(monkeypatch):
    routes = importlib.import_module("routes")
    cache_mod = importlib.import_module("utils.connector_cache")
    registry_mod = importlib.import_module("utils.connector_registry")

    # 1. Cache returns synthetic data instead of hitting the database.
    monkeypatch.setattr(
        cache_mod, "get_cached_connector_data",
        lambda jurisdiction_id: SYNTHETIC_CONNECTOR_DATA,
    )

    # 2. Any attempt to build a live connector registry must blow up. If the
    #    request path is truly cache-only, this is never reached.
    def _boom(*args, **kwargs):
        raise AssertionError("request path must not instantiate a live connector")

    monkeypatch.setattr(registry_mod.ConnectorRegistry, "__init__", _boom)

    scored = routes._score_jurisdiction("test_jx", "international", JCONFIG)

    assert isinstance(scored["total_score"], float)
    assert 0.0 <= scored["total_score"] <= 1.0
    # At least the domains backed by synthetic data must be present and finite.
    present = [s for s in scored["domain_scores"].values() if s is not None]
    assert present, "expected at least one domain scored from cached data"


def test_empty_cache_yields_no_fabricated_scores(monkeypatch):
    """
    With an empty cache (scheduler has not run, or no connector returned data),
    NO domain may report a score. Every domain must be carried as None and
    available=False. A domain must base its availability on whether real
    connector input was present, not on whether a number could be computed from
    hardcoded defaults. This is the honest-scores contract.
    """
    import math

    routes = importlib.import_module("routes")
    cache_mod = importlib.import_module("utils.connector_cache")

    monkeypatch.setattr(
        cache_mod, "get_cached_connector_data",
        lambda jurisdiction_id: {},
    )

    scored = routes._score_jurisdiction("test_jx", "international", JCONFIG)

    # No domain may surface a score from an empty cache.
    fabricated = {
        domain_id: score
        for domain_id, score in scored["domain_scores"].items()
        if score is not None
    }
    assert not fabricated, (
        f"empty cache must yield no domain scores, got fabricated: {fabricated}"
    )

    # And no domain may claim to be available.
    claimed_available = [
        domain_id for domain_id, result in scored["domain_results"].items()
        if result.get("available")
    ]
    assert not claimed_available, (
        f"empty cache must yield no available domains, got: {claimed_available}"
    )

    # Composite stays finite and the breakdown reports zero data coverage.
    total = scored["total_score"]
    assert isinstance(total, float) and math.isfinite(total)
    assert 0.0 <= total <= 1.0
    assert scored["breakdown"].get("data_coverage") == 0.0


def test_unrelated_cache_data_does_not_make_domains_available(monkeypatch):
    """
    A domain must be gated on its OWN signal inputs, not on the mere presence of
    any cached connector data. World Bank emits generic demographic/economic keys
    (population, vulnerability_index, ...) that none of the default-driven domains
    actually consume. With ONLY World Bank data cached, those domains must stay
    unavailable and None rather than computing a plausible score from hardcoded
    defaults.
    """
    routes = importlib.import_module("routes")
    cache_mod = importlib.import_module("utils.connector_cache")

    worldbank_only = {
        "worldbank": {
            "available": True,
            "population": 2_000_000,
            "population_density": 35.0,
            "gdp_per_capita": 8500,
            "vulnerability_index": 0.55,
            "access_electricity": 72.0,
        }
    }
    monkeypatch.setattr(
        cache_mod, "get_cached_connector_data",
        lambda jurisdiction_id: worldbank_only,
    )

    scored = routes._score_jurisdiction("test_jx", "international", JCONFIG)

    default_driven = (
        "natural_hazards", "health_metrics", "air_quality",
        "extreme_heat", "vector_borne_disease",
    )
    for domain_id in default_driven:
        result = scored["domain_results"].get(domain_id)
        if result is None:
            continue
        assert not result.get("available"), (
            f"{domain_id} must not be available on World Bank-only data"
        )
        assert scored["domain_scores"].get(domain_id) is None, (
            f"{domain_id} must be None on World Bank-only data, "
            f"got {scored['domain_scores'].get(domain_id)!r}"
        )
