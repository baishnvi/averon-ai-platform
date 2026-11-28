"""Dense (embedding) retrieval with a dependency-free fallback."""

from __future__ import annotations

import hashlib
import math
from typing import Protocol

from averon.core.types import Chunk


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...


class HashingEmbedder:
    """Dependency-free bag-of-words hashing embedder (fallback)."""

    def __init__(self, dim: int = 512) -> None:
        self.dim = dim

    def embed(self, texts: list[str]) -> list[list[float]]:
        out: list[list[float]] = []
        for text in texts:
            vec = [0.0] * self.dim
            for token in text.lower().split():
                idx = int(hashlib.md5(token.encode()).hexdigest(), 16) % self.dim
                vec[idx] += 1.0
            # l2 normalize
            norm = math.sqrt(sum(v * v for v in vec)) or 1.0
            out.append([v / norm for v in vec])
        return out


def get_embedder() -> Embedder:
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore

        class STEmbedder:
            def __init__(self) -> None:
                self.model = SentenceTransformer("all-MiniLM-L6-v2")

            def embed(self, texts: list[str]) -> list[list[float]]:
                return [list(v) for v in self.model.encode(texts, normalize_embeddings=True)]

        return STEmbedder()
    except Exception:
        return HashingEmbedder()


def _cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b, strict=False))


class DenseIndex:
    def __init__(self, chunks: list[Chunk], embedder: Embedder | None = None) -> None:
        self.chunks = chunks
        self.embedder = embedder or get_embedder()
        self._vectors = self.embedder.embed([c.text for c in chunks]) if chunks else []

    def search(
        self,
        query: str,
        top_k: int = 10,
        allowed_ids: set[str] | None = None,
    ) -> list[tuple[Chunk, float]]:
        if not self.chunks:
            return []
        qv = self.embedder.embed([query])[0]
        scored: list[tuple[Chunk, float]] = []
        for c, v in zip(self.chunks, self._vectors, strict=False):
            if allowed_ids is not None and c.chunk_id not in allowed_ids:
                continue
            scored.append((c, _cosine(qv, v)))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]