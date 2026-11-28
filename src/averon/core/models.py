"""LLM generator interface (stub by default, Ollama optional)."""

from __future__ import annotations

import json
import urllib.request
from typing import Any, Protocol

from averon.config import get_settings


class Generator(Protocol):
    def generate(self, question: str, chunks: list[Any], strict: bool = False) -> str: ...


class StubGenerator:
    """Dependency-free generator used by default and in zipped demos."""

    def generate(self, question: str, chunks: list[Any], strict: bool = False) -> str:
        if not chunks:
            return "I don't know based on the available sources."
        c = chunks[0]
        return f"According to [{c.doc_id}], {c.text}"


class OllamaGenerator:
    """Optional generator backed by a local Ollama instance (<=8B models)."""

    def __init__(self, model: str | None = None, url: str | None = None) -> None:
        settings = get_settings()
        self.model = model or settings.ollama_model
        self.url = (url or settings.ollama_url).rstrip("/")

    def generate(self, question: str, chunks: list[Any], strict: bool = False) -> str:
        context = "\n".join(f"[{c.doc_id}] {c.text}" for c in chunks)
        strict_note = (
            "\nUse ONLY numbers that appear verbatim in the sources above."
            if strict
            else ""
        )
        prompt = (
            "Answer the question using only the provided sources. "
            "Cite document IDs in brackets like [DOC-...]. "
            "If the answer is not in the sources, say "
            '"I don\'t know based on the available sources."'
            f"{strict_note}\n\nSources:\n{context}\n\nQuestion: {question}\nAnswer:"
        )
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.0},
        }
        req = urllib.request.Request(
            f"{self.url}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return str(data.get("response", "")).strip()


def get_generator() -> Generator:
    settings = get_settings()
    backend = settings.generator_backend.lower()
    if backend == "ollama":
        return OllamaGenerator()
    return StubGenerator()