"""Rank fusion (Reciprocal Rank Fusion)."""

from __future__ import annotations

from collections.abc import Iterable


def reciprocal_rank_fusion(
    rankings: Iterable[list[str]],
    k: int = 60,
) -> list[str]:
    """Fuse multiple ranked id-lists into one ranked id-list."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank + 1)
    return sorted(scores, key=lambda x: scores[x], reverse=True)