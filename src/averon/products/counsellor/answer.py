"""Grounded question answering for Counsellor Assist."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from averon.core.models import get_generator
from averon.core.types import Chunk
from averon.guard.numeric import check as numeric_check
from averon.retrieval import Retriever


@dataclass(frozen=True)
class Answer:
    question: str
    text: str
    citations: list[str] = field(default_factory=list)
    refused: bool = False
    chunks: list[Chunk] = field(default_factory=list)
    guard_ok: bool = True


REFUSAL_TEXT = "I don't know based on the available sources. Please ask a counsellor."


def answer_question(
    retriever: Retriever,
    question: str,
    *,
    session: str | None = None,
    top_k: int = 5,
) -> Answer:
    chunks = retriever.search(question, session=session, top_k=top_k)
    if not chunks:
        return Answer(question=question, text=REFUSAL_TEXT, refused=True, guard_ok=True)

    q_tokens = {t.strip("?.,") for t in question.lower().split() if len(t) >= 4}
    stopwords = {"What", "Which", "How", "When", "Where", "Who", "The", "Is", "Are", "Was"}
    proper = {
        t.strip("?.,") for t in question.split()
        if t[:1].isupper() and len(t) >= 3 and t.strip("?.,") not in stopwords
    }
    subject_tokens = q_tokens & {
        "fee",
        "bond",
        "tuition",
        "hostel",
        "documents",
        "schedule",
        "seat",
        "seats",
        "matrix",
        "cost",
    }
    qualifier_tokens = q_tokens & {"nri", "quota", "date", "last", "government", "private"}
    requested_sessions = set(re.findall(r"\d{4}-\d{2}", question))
    chosen: Chunk | None = None
    for c in chunks:
        low = c.text.lower()
        if subject_tokens and not any(tok in low for tok in subject_tokens):
            continue
        if proper and not any(p.lower() in low for p in proper):
            continue
        if qualifier_tokens and not any(qt in low for qt in qualifier_tokens):
            continue
        if requested_sessions and str(c.metadata.get("session")) not in requested_sessions:
            continue
        if q_tokens and not any(tok in low for tok in q_tokens):
            continue
        chosen = c
        break
    if chosen is None:
        return Answer(
            question=question,
            text=REFUSAL_TEXT,
            refused=True,
            chunks=chunks,
            guard_ok=True,
        )

    generator = get_generator()
    text = generator.generate(question, chunks, strict=False)
    guard = numeric_check(text, [c.text for c in chunks])
    if not guard.ok:
        text = generator.generate(question, chunks, strict=True)
        guard = numeric_check(text, [c.text for c in chunks])
    if not guard.ok:
        return Answer(
            question=question,
            text=REFUSAL_TEXT,
            refused=True,
            chunks=chunks,
            guard_ok=False,
        )
    citations = guard.citations
    if not citations:
        citations = [chosen.doc_id]
        text = text.rstrip() + f" [{chosen.doc_id}]"
    return Answer(
        question=question,
        text=text,
        citations=citations,
        refused=False,
        chunks=chunks,
        guard_ok=True,
    )
