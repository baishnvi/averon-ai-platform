"""Retrieval tests."""

from __future__ import annotations

import json
from pathlib import Path

from averon.retrieval import Retriever, load_documents
from averon.retrieval.chunking import chunk_documents

ROOT = Path(__file__).resolve().parents[1]
DOCS_PATH = ROOT / "data" / "synthetic" / "docs.jsonl"
GOLDEN_PATH = ROOT / "data" / "synthetic" / "golden_set.jsonl"


def _load_jsonl(path: Path) -> list[dict]:
    out = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def test_retriever_recall_at_5() -> None:
    docs = load_documents(DOCS_PATH)
    retriever = Retriever(chunk_documents(docs))
    golden = _load_jsonl(GOLDEN_PATH)
    answerable = [q for q in golden if q["answerable"] and q.get("gold_doc_ids")]
    hits = 0
    for q in answerable:
        session = q.get("session")
        results = retriever.search(q["question"], session=session, top_k=5)
        retrieved_doc_ids = {c.doc_id for c in results}
        if any(d in retrieved_doc_ids for d in q["gold_doc_ids"]):
            hits += 1
    recall = hits / len(answerable) if answerable else 0.0
    print(f"recall@5={recall:.3f} ({hits}/{len(answerable)})")
    assert recall >= 0.5, recall


def test_session_filter_excludes_other_session() -> None:
    docs = load_documents(DOCS_PATH)
    retriever = Retriever(chunk_documents(docs))
    res = retriever.search("tuition fee Sunrise", session="2026-27", top_k=5)
    assert all(c.metadata["session"] == "2026-27" for c in res)