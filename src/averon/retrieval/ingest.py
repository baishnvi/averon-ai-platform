"""Load synthetic documents into domain objects."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from averon.core.types import Document


def load_documents(path: Path) -> list[Document]:
    docs: list[Document] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            raw: dict[str, Any] = json.loads(line)
            docs.append(
                Document(
                    doc_id=raw["doc_id"],
                    doc_type=raw["type"],
                    title=raw["title"],
                    state=raw["state"],
                    session=raw["session"],
                    status=raw["status"],
                    college=raw["college"],
                    quota=raw["quota"],
                    text=raw["text"],
                    metadata={
                        "source_url": raw.get("source_url"),
                        "published_date": raw.get("published_date"),
                    },
                )
            )
    return docs