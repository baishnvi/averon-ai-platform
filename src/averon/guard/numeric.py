"""Numeric faithfulness guard.

Any number present in the answer must also appear (after normalising
commas) in at least one of the cited chunks. Otherwise the answer is
blocked.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_NUMBER_RE = re.compile(r"\d[\d,]*\.?\d*")
_CITATION_RE = re.compile(r"DOC-[A-Z]+-\d+")


@dataclass(frozen=True)
class GuardResult:
    ok: bool
    ungrounded: list[str] = field(default_factory=list)
    citations: list[str] = field(default_factory=list)


def extract_numbers(text: str) -> set[str]:
    """Extract numeric tokens, normalised by removing thousands separators."""
    found: set[str] = set()
    for match in _NUMBER_RE.findall(text):
        norm = match.replace(",", "").strip(".")
        if norm and norm not in {".", ""}:
            found.add(norm)
    return found


def extract_citations(text: str) -> list[str]:
    return sorted(set(_CITATION_RE.findall(text)))


def _strip_citations(text: str) -> str:
    text = _CITATION_RE.sub("", text)
    text = re.sub(r"\[[^\]]*\]", "", text)
    return text


def check(answer: str, cited_texts: list[str]) -> GuardResult:
    answer_nums = extract_numbers(_strip_citations(answer))
    context_nums: set[str] = set()
    for text in cited_texts:
        context_nums |= extract_numbers(text)
    ungrounded = sorted(answer_nums - context_nums)
    return GuardResult(
        ok=not ungrounded,
        ungrounded=ungrounded,
        citations=extract_citations(answer),
    )