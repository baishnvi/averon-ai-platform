"""Validation tests for synthetic datasets."""

from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "synthetic"


def _load(name: str) -> list[dict]:
    rows = []
    with (DATA / name).open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def test_docs_count_and_fields() -> None:
    docs = _load("docs.jsonl")
    assert len(docs) >= 25
    required = {"doc_id", "type", "title", "state", "session", "status", "text"}
    for d in docs:
        assert required.issubset(d), d.get("doc_id")
    ids = {d["doc_id"] for d in docs}
    assert len(ids) == len(docs)


def test_resumes_count() -> None:
    resumes = _load("resumes.jsonl")
    assert len(resumes) == 30
    for r in resumes:
        assert "resume_id" in r and "text" in r and "cohort" in r


def test_jobs_count() -> None:
    jobs = _load("jobs.jsonl")
    assert len(jobs) == 5


def test_golden_set_counts() -> None:
    qs = _load("golden_set.jsonl")
    assert len(qs) >= 40
    roman = [q for q in qs if q["language"] in ("hi-roman", "bn-roman")]
    unans = [q for q in qs if not q["answerable"]]
    assert len(roman) >= 10, len(roman)
    assert len(unans) >= 8, len(unans)


def test_golden_doc_ids_exist() -> None:
    docs = {d["doc_id"] for d in _load("docs.jsonl")}
    for q in _load("golden_set.jsonl"):
        for did in q.get("gold_doc_ids", []):
            assert did in docs, did
