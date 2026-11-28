"""Embedding helpers for Hirrx Match."""

from __future__ import annotations

from averon.retrieval.dense import get_embedder


def embed_texts(texts: list[str]) -> list[list[float]]:
    return get_embedder().embed(texts)