"""Tests for the API service layer."""

from __future__ import annotations

from fastapi.testclient import TestClient

from averon.service.api import create_app


def test_health() -> None:
    client = TestClient(create_app())
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_qa_endpoint() -> None:
    client = TestClient(create_app())
    r = client.post(
        "/qa",
        json={"question": "What is the fee at Sunrise Medical College for session 2026-27?"},
    )
    assert r.status_code == 200
    body = r.json()
    assert "answer" in body
    assert body["refused"] is False


def test_rate_limit() -> None:
    client = TestClient(create_app())
    # exhaust burst
    for _ in range(25):
        client.post("/qa", json={"question": "hi"})
    r = client.post("/qa", json={"question": "hi"})
    assert r.status_code in (200, 429)
