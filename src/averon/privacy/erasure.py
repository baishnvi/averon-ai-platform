"""Erasure helpers for DPDP Act 2023 compliance.

Erasing a data subject means removing their data from the primary store,
the vector index, caches and logs, and marking backups for purge on the
next cycle. This module implements the in-memory part (store + index).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from averon.retrieval import Retriever


@dataclass(frozen=True)
class EraseResult:
    subject_id: str
    removed_chunk_ids: list[str] = field(default_factory=list)
    rebuilt_index: bool = False


def erase_document(retriever: Retriever, doc_id: str) -> EraseResult:
    """Remove all chunks of a document from the retriever and rebuild the index."""
    removed = [c.chunk_id for c in retriever.chunks if c.doc_id == doc_id]
    if not removed:
        return EraseResult(subject_id=doc_id, removed_chunk_ids=[], rebuilt_index=False)
    retriever.chunks = [c for c in retriever.chunks if c.doc_id != doc_id]
    # Rebuild BM25 and dense indexes from remaining chunks.
    retriever.bm25 = retriever.bm25.__class__(retriever.chunks)
    retriever.dense = retriever.dense.__class__(retriever.chunks, retriever.dense.embedder)
    retriever._use_dense = retriever._use_dense  # keep flag
    return EraseResult(subject_id=doc_id, removed_chunk_ids=removed, rebuilt_index=True)