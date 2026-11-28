"""FastAPI application with security, caching, rate limiting."""

from __future__ import annotations

import os

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from averon.config import get_settings
from averon.products.counsellor.answer import answer_question
from averon.retrieval import Retriever
from averon.retrieval.chunking import chunk_documents
from averon.retrieval.ingest import load_documents
from averon.service.cache import LRUCache
from averon.service.db import AuditDB
from averon.service.ratelimit import TokenBucket


class QARequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    session: str | None = None


class QAResponse(BaseModel):
    answer: str
    citations: list[str]
    refused: bool
    guard_ok: bool


def create_app() -> FastAPI:
    settings = get_settings()
    root = settings.project_root
    docs = load_documents(root / "data" / "synthetic" / "docs.jsonl")
    retriever = Retriever(chunk_documents(docs))

    cache: LRUCache[str, QAResponse] = LRUCache(capacity=512)
    limiter = TokenBucket(rate=5.0, burst=20)
    db = AuditDB(root / "data" / "audit.sqlite")

    api_key = os.getenv("AVERON_API_KEY", "")

    app = FastAPI(title="Averon API", version="0.1.0")

    def _auth(key: str | None) -> None:
        if api_key and key != api_key:
            raise HTTPException(status_code=401, detail="invalid api key")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/qa", response_model=QAResponse)
    def qa(req: QARequest, x_api_key: str | None = Header(default=None)) -> QAResponse:
        _auth(x_api_key)
        client_key = x_api_key or "anonymous"
        if not limiter.allow(client_key):
            raise HTTPException(status_code=429, detail="rate limit exceeded")
        cache_key = f"{req.session or ''}::{req.question}"
        cached = cache.get(cache_key)
        if cached is not None:
            return cached
        ans = answer_question(retriever, req.question, session=req.session)
        resp = QAResponse(
            answer=ans.text,
            citations=ans.citations,
            refused=ans.refused,
            guard_ok=ans.guard_ok,
        )
        cache.set(cache_key, resp)
        db.log("qa", {"question": req.question, "refused": ans.refused})
        return resp

    return app


app = create_app()