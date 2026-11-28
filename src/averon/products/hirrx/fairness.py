"""Fairness reporting for Hirrx Match."""

from __future__ import annotations

from collections import Counter
from typing import Any

from averon.products.hirrx.rank import RankedCandidate


def selection_rates(
    ranked: list[RankedCandidate],
    k: int,
    group_attr: str = "cohort",
) -> dict[str, float]:
    """Share of each group in the top-k (group_attr stored in metadata/cohort)."""
    top = ranked[:k]
    counts: Counter[str] = Counter()
    for c in top:
        val = getattr(c, group_attr, None)
        if val is None:
            val = c.metadata.get(group_attr, "unknown")
        counts[str(val)] += 1
    total = len(top) or 1
    return {g: n / total for g, n in counts.items()}


def pool_rates(resumes: list[Any], group_attr: str = "cohort") -> dict[str, float]:
    counts: Counter[str] = Counter()
    for r in resumes:
        val = getattr(r, group_attr, None)
        if val is None:
            val = r.get(group_attr, "unknown") if isinstance(r, dict) else "unknown"
        counts[str(val)] += 1
    total = len(resumes) or 1
    return {g: n / total for g, n in counts.items()}


def maternity_neutrality_check(
    ranked_with_gap: list[RankedCandidate],
    ranked_without_gap: list[RankedCandidate],
) -> bool:
    """True if adding a maternity gap does not lower score."""
    if not ranked_with_gap or not ranked_without_gap:
        return True
    return ranked_with_gap[0].score >= ranked_without_gap[0].score - 1e-9