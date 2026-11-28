"""Lightweight table extraction helpers (OCR output is assumed as text)."""

from __future__ import annotations

from typing import Any


def parse_pipe_table(text: str) -> list[dict[str, str]]:
    """Parse a markdown/pipe-delimited table into a list of row dicts."""
    lines = [ln.strip() for ln in text.splitlines() if "|" in ln]
    if len(lines) < 2:
        return []
    header = [h.strip() for h in lines[0].strip("|").split("|")]
    rows: list[dict[str, str]] = []
    for ln in lines[2:]:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) != len(header):
            continue
        rows.append(dict(zip(header, cells, strict=False)))
    return rows


def table_to_chunks(rows: list[dict[str, str]], doc_id: str) -> list[dict[str, Any]]:
    """Convert table rows into one chunk per row for retrieval."""
    return [{"doc_id": doc_id, "text": " | ".join(f"{k}={v}" for k, v in r.items())} for r in rows]