"""Tests for table extraction helpers."""

from __future__ import annotations

from averon.retrieval.tables import parse_pipe_table, table_to_chunks


def test_parse_pipe_table() -> None:
    text = "| College | Fee |\n|---|---|\n| Sunrise | 1300000 |\n| Metro | 1300000 |"
    rows = parse_pipe_table(text)
    assert len(rows) == 2
    assert rows[0]["College"] == "Sunrise"


def test_table_to_chunks() -> None:
    rows = [{"College": "Sunrise", "Fee": "1300000"}]
    chunks = table_to_chunks(rows, "DOC-1")
    assert chunks[0]["doc_id"] == "DOC-1"
    assert "Fee=1300000" in chunks[0]["text"]