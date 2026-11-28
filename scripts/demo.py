"""Single entry point for `make demo`."""

from __future__ import annotations

import json
from pathlib import Path

from averon.products.counsellor.answer import answer_question
from averon.products.hirrx.extract import extract_job, extract_resume
from averon.products.hirrx.fairness import pool_rates, selection_rates
from averon.products.hirrx.rank import rank_resumes
from averon.retrieval import Retriever
from averon.retrieval.chunking import chunk_documents
from averon.retrieval.ingest import load_documents


def _load_jsonl(path: Path) -> list[dict]:
    out: list[dict] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                out.append(json.loads(line))
    return out


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    data = root / "data" / "synthetic"

    # --- Grounded Q&A ---
    docs = load_documents(data / "docs.jsonl")
    retriever = Retriever(chunk_documents(docs))
    golden = _load_jsonl(data / "golden_set.jsonl")
    sample_qs = [q for q in golden if q["answerable"]][:3]
    print("=== Counsellor Assist (grounded Q&A) ===")
    for q in sample_qs:
        ans = answer_question(retriever, q["question"], session=q.get("session"))
        print(f"Q: {q['question']}")
        print(f"A: {ans.text}")
        print(f"   refused={ans.refused} guard_ok={ans.guard_ok} citations={ans.citations}\n")

    # --- Hirrx Match ---
    resumes = [extract_resume(r) for r in _load_jsonl(data / "resumes.jsonl")]
    jobs = [extract_job(j) for j in _load_jsonl(data / "jobs.jsonl")]
    job = jobs[0]
    ranked = rank_resumes(job, resumes, top_k=5)
    print(f"=== Hirrx Match: top 5 for {job.job_id} ({job.specialty}) ===")
    for i, c in enumerate(ranked, start=1):
        print(f"{i}. {c.resume_id} {c.name} score={c.score}")
        print(f"   {c.explanation}")
    print()

    sel = selection_rates(ranked, k=5, group_attr="cohort")
    pool = pool_rates(resumes, group_attr="cohort")
    print("=== Fairness report (top-5 selection rate vs pool) ===")
    for g in sorted(pool):
        print(f"  {g}: top5={sel.get(g, 0.0):.2f} pool={pool.get(g, 0.0):.2f}")
    print("\nAveron demo complete.")


if __name__ == "__main__":
    main()