"""Run evaluation and print a single metrics table."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from averon.eval.metrics import mean, recall_at_k, reciprocal_rank
from averon.products.counsellor.answer import answer_question
from averon.retrieval import Retriever
from averon.retrieval.chunking import chunk_documents
from averon.retrieval.ingest import load_documents


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    docs = load_documents(root / "data" / "synthetic" / "docs.jsonl")
    retriever = Retriever(chunk_documents(docs))
    golden = _load_jsonl(root / "data" / "synthetic" / "golden_set.jsonl")

    recalls: list[float] = []
    mrrs: list[float] = []
    citation_precisions: list[float] = []
    faithfulness: list[float] = []
    refusal_correct: list[float] = []

    failure_example: dict[str, Any] | None = None

    for q in golden:
        session = q.get("session")
        chunks = retriever.search(q["question"], session=session, top_k=5)
        retrieved_ids = [c.doc_id for c in chunks]
        ans = answer_question(retriever, q["question"], session=session, top_k=5)

        gold_ids = q.get("gold_doc_ids", [])
        if q["answerable"] and gold_ids:
            recalls.append(recall_at_k(retrieved_ids, gold_ids, 5))
            mrrs.append(reciprocal_rank(retrieved_ids, gold_ids))

        if not q["answerable"]:
            refusal_correct.append(1.0 if ans.refused else 0.0)
        else:
            refusal_correct.append(0.0 if ans.refused else 1.0)

        if not ans.refused:
            faithfulness.append(1.0 if ans.guard_ok else 0.0)
            # citation precision: all citations must be among retrieved doc ids
            ok_cite = all(c in retrieved_ids for c in ans.citations) and len(ans.citations) > 0
            citation_precisions.append(1.0 if ok_cite else 0.0)

        if failure_example is None and (
            (q["answerable"] and ans.refused)
            or (not q["answerable"] and not ans.refused)
            or (not ans.refused and not ans.guard_ok)
        ):
            failure_example = {
                "q_id": q["q_id"],
                "question": q["question"],
                "answerable": q["answerable"],
                "refused": ans.refused,
                "guard_ok": ans.guard_ok,
                "retrieved": retrieved_ids,
            }

    print("Metric                    Value")
    print("-------------------------  -------")
    print(f"recall@5                  {mean(recalls):.3f}")
    print(f"MRR                       {mean(mrrs):.3f}")
    print(f"citation precision        {mean(citation_precisions):.3f}")
    print(f"numeric-faithfulness      {mean(faithfulness):.3f}")
    print(f"refusal accuracy          {mean(refusal_correct):.3f}")

    if failure_example:
        print("\nExample failure:")
        for k, v in failure_example.items():
            print(f"  {k}: {v}")
        print(
            "  Why: relevance heuristic / retrieval mismatch; "
            "stub generator cannot reason about answerability."
        )


if __name__ == "__main__":
    main()