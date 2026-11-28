"""BM25 retrieval."""

from __future__ import annotations

import re

from rank_bm25 import BM25Okapi  # type: ignore[import-untyped]

from averon.core.types import Chunk


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25Index:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self._tokenized = [tokenize(c.text) for c in chunks]
        self._bm25 = BM25Okapi(self._tokenized) if chunks else None

    def search(
        self,
        query: str,
        top_k: int = 10,
        allowed_ids: set[str] | None = None,
    ) -> list[tuple[Chunk, float]]:
        if not self.chunks or self._bm25 is None:
            return []
        scores = self._bm25.get_scores(tokenize(query))
        ranked = sorted(
            range(len(self.chunks)),
            key=lambda i: scores[i],
            reverse=True,
        )
        out: list[tuple[Chunk, float]] = []
        for i in ranked:
            c = self.chunks[i]
            if allowed_ids is not None and c.chunk_id not in allowed_ids:
                continue
            out.append((c, float(scores[i])))
            if len(out) >= top_k:
                break
        return out