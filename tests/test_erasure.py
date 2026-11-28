"""Tests for DPDP erasure flow."""

from __future__ import annotations

from pathlib import Path

from averon.privacy.erasure import erase_document
from averon.retrieval import Retriever, load_documents
from averon.retrieval.chunking import chunk_documents


def test_erase_document_removes_chunks_and_rebuilds() -> None:
    root = Path(__file__).resolve().parents[1]
    docs = load_documents(root / "data/synthetic/docs.jsonl")
    retriever = Retriever(chunk_documents(docs))
    target = docs[0].doc_id
    before = len(retriever.chunks)
    res = erase_document(retriever, target)
    assert res.rebuilt_index
    assert len(res.removed_chunk_ids) > 0
    assert all(c.doc_id != target for c in retriever.chunks)
    assert len(retriever.chunks) < before
    # search should no longer return the erased doc
    results = retriever.search("fee", top_k=10)
    assert all(c.doc_id != target for c in results)