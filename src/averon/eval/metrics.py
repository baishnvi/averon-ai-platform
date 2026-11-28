"""Evaluation metrics."""

from __future__ import annotations


def recall_at_k(retrieved: list[str], gold: list[str], k: int = 5) -> float:
    if not gold:
        return 0.0
    top = set(retrieved[:k])
    return 1.0 if any(g in top for g in gold) else 0.0


def reciprocal_rank(retrieved: list[str], gold: list[str]) -> float:
    gold_set = set(gold)
    for i, rid in enumerate(retrieved, start=1):
        if rid in gold_set:
            return 1.0 / i
    return 0.0


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0