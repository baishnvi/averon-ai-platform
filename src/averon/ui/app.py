"""Premium Gradio UI for Averon (optional dependency)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import gradio as gr

from averon.products.counsellor.answer import answer_question
from averon.products.hirrx.extract import extract_job, extract_resume
from averon.products.hirrx.fairness import pool_rates, selection_rates
from averon.products.hirrx.rank import rank_resumes
from averon.retrieval import Retriever
from averon.retrieval.chunking import chunk_documents
from averon.retrieval.ingest import load_documents as load_docs

ACCENT = "#1e3a8a"

THEME = gr.themes.Soft(
    primary_hue=gr.themes.colors.blue,
    secondary_hue=gr.themes.colors.gray,
    neutral_hue=gr.themes.colors.gray,
    font=gr.themes.GoogleFont("Inter"),
)


def _load() -> tuple[Retriever, list[Any], list[Any]]:
    root = Path(__file__).resolve().parents[3]
    data = root / "data" / "synthetic"
    docs = load_docs(data / "docs.jsonl")
    retriever = Retriever(chunk_documents(docs))
    resume_lines = (data / "resumes.jsonl").read_text().splitlines()
    job_lines = (data / "jobs.jsonl").read_text().splitlines()
    resumes = [extract_resume(json.loads(x)) for x in resume_lines if x.strip()]
    jobs = [extract_job(json.loads(x)) for x in job_lines if x.strip()]
    return retriever, resumes, jobs


_RETRIEVER, _RESUMES, _JOBS = _load()


def chat_fn(message: str, history: list[Any]) -> str:
    ans = answer_question(_RETRIEVER, message, top_k=5)
    out = ans.text
    if ans.citations:
        out += "\n\n**Sources:** " + ", ".join(f"`{c}`" for c in ans.citations)
    if ans.refused:
        out = "⚠️ " + out
    return out


def rank_fn(job_id: str) -> tuple[list[list[Any]], str]:
    job = next(j for j in _JOBS if j.job_id == job_id)
    ranked = rank_resumes(job, _RESUMES, top_k=10)
    rows = [[c.resume_id, c.name, c.score, c.explanation] for c in ranked]
    sel = selection_rates(ranked, k=10, group_attr="cohort")
    pool = pool_rates(_RESUMES, group_attr="cohort")
    fair = "Top-10 selection vs pool:\n" + "\n".join(
        f"  {g}: top10={sel.get(g, 0.0):.2f} pool={pool.get(g, 0.0):.2f}" for g in sorted(pool)
    )
    return rows, fair


def build_app() -> gr.Blocks:
    with gr.Blocks(title="Averon", fill_height=True) as app:
        gr.Markdown("# Averon")
        gr.Markdown(
            "Private AI platform — NEET.info Counsellor Assist & Hirrx Match. "
            "All answers are citation-grounded."
        )
        with gr.Tabs():
            with gr.Tab("Counsellor Assist"):
                gr.ChatInterface(
                    fn=chat_fn,
                    title="Ask a counselling question",
                    description="Answers cite document IDs. Ungrounded numbers are blocked.",
                    examples=[
                        "What is the annual tuition fee at Sunrise Medical College "
                        "for session 2026-27?",
                        "What is the bond amount for private medical colleges in Haryana?",
                    ],
                )
            with gr.Tab("Hirrx Match"):
                with gr.Row():
                    job_dd = gr.Dropdown(
                        choices=[j.job_id for j in _JOBS],
                        value=_JOBS[0].job_id,
                        label="Job",
                    )
                    btn = gr.Button("Rank candidates", variant="primary")
                table = gr.Dataframe(
                    headers=["Resume", "Name", "Score", "Explanation"],
                    interactive=False,
                )
                fair_box = gr.Textbox(label="Fairness report", lines=6)
                btn.click(rank_fn, inputs=job_dd, outputs=[table, fair_box])
            with gr.Tab("About"):
                gr.Markdown(
                    "Stub generator by default. Set `AVERON_GENERATOR_BACKEND=ollama` "
                    "for a real model. All numbers are citation-grounded; "
                    "ungrounded answers are blocked."
                )
    return app  # type: ignore[no-any-return]


def main() -> None:
    import os
    import socket

    start = int(os.getenv("GRADIO_SERVER_PORT", "7860"))
    port = start
    for candidate in range(start, start + 10):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", candidate))
                port = candidate
                break
            except OSError:
                continue
    print(f"Averon UI: http://127.0.0.1:{port}")
    build_app().launch(server_name="127.0.0.1", server_port=port, show_error=True, theme=THEME)


if __name__ == "__main__":
    main()