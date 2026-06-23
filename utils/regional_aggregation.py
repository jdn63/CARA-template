"""
Regional aggregation for CARA template.

Rolls per-jurisdiction domain scores up into a regional group composite while
preserving data integrity. The rules below were hardened in the Wisconsin
deployment after two consecutive reviews failed on fabricated-zero bugs:

1. An absent domain stays absent (None) all the way through. It is NEVER coerced
   to 0.0. A fabricated zero would enter the weighted mean and the weights_sum,
   dragging the composite down and diverging from the per-jurisdiction rule.
2. Weights are renormalized over ONLY the domains that carry real data, so a
   region missing a domain is scored on the domains it actually has.
3. The headline total is always taken from the same provenance the breakdown is
   built from (single source of truth), so the tile and the detail never diverge.

_is_available() is the single gate for "is this a real number": it is true only
for finite real numbers and rejects None, NaN, inf, booleans, and non-numerics.
"""

import logging
import math
from typing import Any, Dict, List, Optional

from utils.risk_engine import calculate_phrat, classify_risk

logger = logging.getLogger(__name__)


def _is_available(value: Any) -> bool:
    """True only for real, finite numbers. Rejects None, NaN, inf, bool, and any
    non-numeric type (including numeric strings like '0.4')."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(value)


def domain_effective_score(domain_result: Dict[str, Any]) -> Optional[float]:
    """
    Extract the integrity-respecting score from a single domain result.

    A domain contributes its score only if it reported available=True AND the
    score is a real finite number. Otherwise it is absent (None) and must be
    excluded from every downstream mean and weight sum. This honors the
    'available' flag even though _unavailable_result() carries a 0.0 score.
    """
    if not domain_result or not domain_result.get('available'):
        return None
    score = domain_result.get('score')
    return float(score) if _is_available(score) else None


def extract_domain_scores(domain_results: Dict[str, Dict[str, Any]]) -> Dict[str, Optional[float]]:
    """Map domain_id -> effective score (or None) for one jurisdiction."""
    return {
        domain_id: domain_effective_score(result or {})
        for domain_id, result in domain_results.items()
    }


def aggregate_domain_scores(
    per_jurisdiction_domains: List[Dict[str, Optional[float]]],
) -> Dict[str, Optional[float]]:
    """
    Mean each domain across jurisdictions, counting only real finite samples.

    A domain with zero real samples across all jurisdictions returns None
    (absent), never 0.0.
    """
    domain_ids = set()
    for d in per_jurisdiction_domains:
        domain_ids.update(d.keys())

    aggregated: Dict[str, Optional[float]] = {}
    for domain_id in domain_ids:
        real = [
            float(d.get(domain_id))
            for d in per_jurisdiction_domains
            if _is_available(d.get(domain_id))
        ]
        aggregated[domain_id] = sum(real) / len(real) if real else None
    return aggregated


def build_regional_provenance(
    aggregated_domains: Dict[str, Optional[float]],
    weights: Dict[str, float],
) -> Dict[str, Any]:
    """
    Build the regional composite from aggregated domain scores.

    Only domains that are available AND carry a weight participate. calculate_phrat
    already skips absent domains and rescales by 1/sum(present weights), so passing
    the present-only scores with the full weights renormalizes correctly.
    """
    present = {
        domain_id: score
        for domain_id, score in aggregated_domains.items()
        if _is_available(score) and domain_id in weights
    }

    total_score, breakdown = calculate_phrat(present, weights)
    weights_sum = sum(weights[d] for d in present)

    return {
        'total_risk_score': total_score,
        'breakdown': breakdown,
        'weights_sum': round(weights_sum, 4),
        'contributing_domains': sorted(present.keys()),
        'absent_domains': sorted(d for d in weights if d not in present),
    }


def aggregate_region(
    jurisdiction_domain_maps: List[Dict[str, Optional[float]]],
    weights: Dict[str, float],
) -> Dict[str, Any]:
    """
    Top-level regional rollup.

    Args:
        jurisdiction_domain_maps: one {domain_id: score_or_None} map per
            jurisdiction in the group (use extract_domain_scores() to build them).
        weights: the full domain weight dict for the active profile.

    Returns:
        Dict with aggregated_domains, score_provenance, the headline
        total_risk_score (taken from provenance), and risk_class.
    """
    aggregated = aggregate_domain_scores(jurisdiction_domain_maps)
    provenance = build_regional_provenance(aggregated, weights)
    total = provenance['total_risk_score']
    return {
        'aggregated_domains': aggregated,
        'score_provenance': provenance,
        'total_risk_score': total,
        'risk_class': classify_risk(total),
    }
