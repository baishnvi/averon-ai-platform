"""Metadata filters for retrieval."""

from __future__ import annotations

from collections.abc import Iterable

from averon.core.types import Chunk


def apply_filters(
    chunks: Iterable[Chunk],
    *,
    session: str | None = None,
    state: str | None = None,
    college: str | None = None,
    quota: str | None = None,
    status: str | None = "active",
) -> list[Chunk]:
    out: list[Chunk] = []
    for c in chunks:
        m = c.metadata
        if status is not None and m.get("status") != status:
            continue
        if session is not None and m.get("session") != session:
            continue
        if state is not None and m.get("state") != state:
            continue
        if college is not None and m.get("college") != college:
            continue
        if quota is not None and m.get("quota") != quota:
            continue
        out.append(c)
    return out