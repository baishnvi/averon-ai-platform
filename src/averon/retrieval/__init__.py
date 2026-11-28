"""Hybrid retrieval entry point."""

from __future__ import annotations

from typing import Any

from averon.core.types import Chunk, Document
from averon.retrieval.bm25 import BM25Index
from averon.retrieval.chunking import chunk_documents
from averon.retrieval.dense import DenseIndex, HashingEmbedder, get_embedder
from averon.retrieval.filters import apply_filters
from averon.retrieval.fusion import reciprocal_rank_fusion
from averon.retrieval.ingest import load_documents


class Retriever:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self.bm25 = BM25Index(chunks)
        self.embedder = get_embedder()
        self.dense = DenseIndex(chunks, self.embedder)
        self._use_dense = not isinstance(self.embedder, HashingEmbedder)

    def search(
        self,
        query: str,
        *,
        session: str | None = None,
        state: str | None = None,
        college: str | None = None,
        top_k: int = 5,
    ) -> list[Chunk]:
        candidates = apply_filters(
            self.chunks, session=session, state=state, college=college, status="active"
        )
        if not candidates:
            candidates = apply_filters(self.chunks, status="active")
        allowed = {c.chunk_id for c in candidates}
        bm25_hits = self.bm25.search(query, top_k=top_k * 2, allowed_ids=allowed)
        if self._use_dense:
            dense_hits = self.dense.search(query, top_k=top_k * 2, allowed_ids=allowed)
            fused = reciprocal_rank_fusion(
                [[c.chunk_id for c, _ in bm25_hits], [c.chunk_id for c, _ in dense_hits]]
            )
        else:
            fused = [c.chunk_id for c, _ in bm25_hits]
        by_id = {c.chunk_id: c for c in self.chunks}
        out: list[Chunk] = []
        for cid in fused:
            if cid in by_id:
                out.append(by_id[cid])
            if len(out) >= top_k:
                break
        return out


def build_retriever_from_docs(docs: list[Document]) -> Retriever:
    return Retriever(chunk_documents(docs))


def load_and_build(path: Any) -> Retriever:
    return build_retriever_from_docs(load_documents(path))