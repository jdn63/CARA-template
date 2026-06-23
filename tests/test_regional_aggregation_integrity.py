"""
Regional aggregation integrity tests.

These guard the rule that an absent domain must never be coerced to 0.0 when
rolling per-jurisdiction scores up into a regional composite. They mirror the
Wisconsin regression suite that caught two fabricated-zero bugs:

- missing key, None, NaN, inf, and booleans are all excluded from means and the
  weight sum,
- weights renormalize over only the domains that carry real data,
- a domain absent across every jurisdiction stays absent (None),
- the headline total comes from the same provenance as the breakdown.

Run with pytest:
    pytest cara_template/tests/test_regional_aggregation_integrity.py -v
"""

import importlib
import math


def _import(module_path: str):
    """Import via bare path (resolved by conftest path setup)."""
    return importlib.import_module(module_path)


def _agg():
    return _import("utils.regional_aggregation")


def _weights():
    # Four equal domains so renormalization math is easy to reason about.
    return {'a': 0.25, 'b': 0.25, 'c': 0.25, 'd': 0.25}


def test_is_available_rejects_non_finite_and_bool():
    m = _agg()
    assert m._is_available(0.5) is True
    assert m._is_available(0.0) is True
    assert m._is_available(None) is False
    assert m._is_available(float('nan')) is False
    assert m._is_available(float('inf')) is False
    assert m._is_available(True) is False
    assert m._is_available("0.4") is False


def test_domain_effective_score_honors_available_flag():
    m = _agg()
    # available True with real score -> score
    assert m.domain_effective_score({'available': True, 'score': 0.6}) == 0.6
    # available False (even with a 0.0 score from _unavailable_result) -> None
    assert m.domain_effective_score({'available': False, 'score': 0.0}) is None
    # missing score -> None
    assert m.domain_effective_score({'available': True}) is None
    # NaN score -> None
    assert m.domain_effective_score({'available': True, 'score': float('nan')}) is None


def test_aggregate_domain_scores_excludes_missing_none_nan_inf():
    m = _agg()
    maps = [
        {'a': 0.4, 'b': None, 'c': float('nan')},          # b None, c NaN excluded
        {'a': 0.6, 'b': 0.2, 'c': float('inf'), 'd': 0.8}, # c inf excluded
        {'a': 0.5},                                         # b, c, d missing
    ]
    agg = m.aggregate_domain_scores(maps)
    # a: mean(0.4, 0.6, 0.5) = 0.5
    assert math.isclose(agg['a'], 0.5)
    # b: only one real sample (0.2)
    assert math.isclose(agg['b'], 0.2)
    # c: no real samples -> None (never 0.0)
    assert agg['c'] is None
    # d: one real sample
    assert math.isclose(agg['d'], 0.8)


def test_domain_absent_everywhere_stays_none():
    m = _agg()
    maps = [{'a': 0.5, 'd': None}, {'a': 0.5, 'd': float('nan')}]
    agg = m.aggregate_domain_scores(maps)
    assert agg['d'] is None


def test_weights_renormalize_over_present_domains_only():
    m = _agg()
    # Only domains a and b carry data; c and d absent everywhere.
    aggregated = {'a': 0.5, 'b': 0.5, 'c': None, 'd': None}
    prov = m.build_regional_provenance(aggregated, _weights())
    # weights_sum spans only present domains: 0.25 + 0.25 = 0.5
    assert math.isclose(prov['weights_sum'], 0.5)
    assert prov['contributing_domains'] == ['a', 'b']
    assert prov['absent_domains'] == ['c', 'd']
    # With renormalization, two equal domains of 0.5 give a composite of 0.5,
    # NOT the ~0.354 a fabricated-zero would produce.
    assert math.isclose(prov['total_risk_score'], 0.5, abs_tol=0.01)


def test_fabricated_zero_would_lower_score_but_does_not():
    m = _agg()
    honest = m.build_regional_provenance({'a': 0.6, 'b': 0.6, 'c': None, 'd': None}, _weights())
    fabricated = m.build_regional_provenance({'a': 0.6, 'b': 0.6, 'c': 0.0, 'd': 0.0}, _weights())
    # The honest (renormalized) score must be strictly higher than the one that
    # treats absent domains as real zeros.
    assert honest['total_risk_score'] > fabricated['total_risk_score']


def test_headline_total_matches_provenance():
    m = _agg()
    maps = [
        {'a': 0.4, 'b': 0.6, 'c': None, 'd': 0.2},
        {'a': 0.5, 'b': 0.5, 'c': None, 'd': 0.4},
    ]
    out = m.aggregate_region(maps, _weights())
    assert out['total_risk_score'] == out['score_provenance']['total_risk_score']
    assert 0.0 <= out['total_risk_score'] <= 1.0
    assert 'risk_class' in out and 'label' in out['risk_class']


def test_all_domains_absent_returns_zero_with_empty_provenance():
    m = _agg()
    maps = [{'a': None, 'b': None}, {'a': float('nan'), 'b': None}]
    out = m.aggregate_region(maps, _weights())
    assert out['score_provenance']['contributing_domains'] == []
    assert math.isclose(out['total_risk_score'], 0.0)
