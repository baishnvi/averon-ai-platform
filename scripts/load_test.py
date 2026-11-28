"""Lightweight load test for Counsellor Assist (in-process)."""

from __future__ import annotations

import concurrent.futures
import json
import statistics
import time
from pathlib import Path

from averon.products.counsellor.answer import answer_question
from averon.retrieval import Retriever, load_documents
from averon.retrieval.chunking import chunk_documents


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    docs = load_documents(root / "data/synthetic/docs.jsonl")
    retriever = Retriever(chunk_documents(docs))
    # build a list of questions
    questions = []
    with (root / "data/synthetic/golden_set.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                questions.append(json.loads(line))
    qtexts = [q["question"] for q in questions if q["answerable"]][:50]
    if not qtexts:
        qtexts = [q["question"] for q in questions][:50]

    concurrency = 8
    total = len(qtexts)

    def worker(q: str) -> float:
        t0 = time.perf_counter()
        answer_question(retriever, q, top_k=5)
        return (time.perf_counter() - t0) * 1000.0

    latencies: list[float] = []
    t_start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as ex:
        futures = [ex.submit(worker, q) for q in qtexts]
        for fut in concurrent.futures.as_completed(futures):
            latencies.append(fut.result())
    elapsed = time.perf_counter() - t_start

    latencies.sort()
    p50 = statistics.median(latencies)
    p95 = latencies[int(0.95 * len(latencies)) - 1]
    p99 = latencies[int(0.99 * len(latencies)) - 1]
    print(f"requests={total} concurrency={concurrency} elapsed={elapsed:.2f}s")
    print(f"throughput={total / elapsed:.1f} req/s")
    print(f"p50={p50:.1f}ms p95={p95:.1f}ms p99={p99:.1f}ms")
    print(f"target p95 TTFT<=2500ms: {'PASS' if p95 <= 2500 else 'FAIL'}")


if __name__ == "__main__":
    main()