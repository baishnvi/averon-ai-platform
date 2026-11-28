"""SQLite audit store."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class AuditDB:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS audit "
                "(id INTEGER PRIMARY KEY, ts TEXT, kind TEXT, payload TEXT)"
            )
            conn.commit()

    def log(self, kind: str, payload: dict[str, Any]) -> None:
        import datetime

        ts = datetime.datetime.now(datetime.UTC).isoformat()
        with sqlite3.connect(self.path) as conn:
            conn.execute(
                "INSERT INTO audit (ts, kind, payload) VALUES (?, ?, ?)",
                (ts, kind, json.dumps(payload)),
            )
            conn.commit()
