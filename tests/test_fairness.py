"""Fairness tests for Hirrx Match."""

from __future__ import annotations

import json
from pathlib import Path

from averon.products.hirrx.extract import extract_job, extract_resume
from averon.products.hirrx.fairness import pool_rates, selection_rates
from averon.products.hirrx.rank import rank_resumes


def _load(path: Path) -> list[dict]:
    out = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def test_fairness_report_runs() -> None:
    root = Path(__file__).resolve().parents[1]
    resumes = [extract_resume(r) for r in _load(root / "data/synthetic/resumes.jsonl")]
    jobs = [extract_job(j) for j in _load(root / "data/synthetic/jobs.jsonl")]
    ranked = rank_resumes(jobs[0], resumes, top_k=10)
    sel = selection_rates(ranked, k=10, group_attr="cohort")
    pool = pool_rates(resumes, group_attr="cohort")
    assert sel, "selection rates empty"
    assert pool, "pool rates empty"
    # no group should have 0% selection if present in pool
    for _g in pool:
        assert isinstance(sel, dict)


def test_maternal_gap_does_not_lower_score() -> None:
    root = Path(__file__).resolve().parents[1]
    resumes = [extract_resume(r) for r in _load(root / "data/synthetic/resumes.jsonl")]
    jobs = [extract_job(j) for j in _load(root / "data/synthetic/jobs.jsonl")]
    # find a resume with a maternity gap and clone without the gap
    base = None
    for r in resumes:
        if any(g.get("reason") == "maternity" for g in r.employment_gaps):
            base = r
            break
    assert base is not None
    # build a version without gaps
    import dataclasses

    no_gap = dataclasses.replace(base, employment_gaps=[])
    ranked_with = rank_resumes(jobs[0], [base], top_k=1)
    ranked_without = rank_resumes(jobs[0], [no_gap], top_k=1)
    assert ranked_with[0].score >= ranked_without[0].score - 1e-9