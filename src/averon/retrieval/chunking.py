"""Document chunking (sentence-based, table-friendly)."""

from __future__ import annotations

import re
from collections.abc import Iterable

from averon.core.types import Chunk, Document


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def chunk_document(doc: Document, chunk_size: int = 400, overlap: int = 60) -> list[Chunk]:
    """Split a document into overlapping sentence chunks."""
    sentences = _sentences(doc.text)
    chunks: list[Chunk] = []
    current: list[str] = []
    current_len = 0
    for sent in sentences:
        if current and current_len + len(sent) + 1 > chunk_size:
            body = " ".join(current)
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}::c{len(chunks)}",
                    doc_id=doc.doc_id,
                    text=body,
                    metadata={
                        "session": doc.session,
                        "state": doc.state,
                        "college": doc.college,
                        "status": doc.status,
                        "doc_type": doc.doc_type,
                    },
                )
            )
            # overlap: carry tail sentences
            tail: list[str] = []
            tail_len = 0
            for s in reversed(current):
                if tail_len + len(s) + 1 > overlap:
                    break
                tail.insert(0, s)
                tail_len += len(s) + 1
            current = tail + [sent]
            current_len = sum(len(s) for s in current) + len(current)
        else:
            current.append(sent)
            current_len += len(sent) + 1
    if current:
        chunks.append(
            Chunk(
                chunk_id=f"{doc.doc_id}::c{len(chunks)}",
                doc_id=doc.doc_id,
                text=" ".join(current),
                metadata={
                    "session": doc.session,
                    "state": doc.state,
                    "college": doc.college,
                    "status": doc.status,
                    "doc_type": doc.doc_type,
                },
            )
        )
    if not chunks:
        chunks.append(
            Chunk(
                chunk_id=f"{doc.doc_id}::c0",
                doc_id=doc.doc_id,
                text=doc.text,
                metadata={
                    "session": doc.session,
                    "state": doc.state,
                    "college": doc.college,
                    "status": doc.status,
                    "doc_type": doc.doc_type,
                },
            )
        )
    return chunks


def chunk_documents(docs: Iterable[Document]) -> list[Chunk]:
    out: list[Chunk] = []
    for d in docs:
        out.extend(chunk_document(d))
    return out