"""Token-bucket rate limiter (in-memory)."""

from __future__ import annotations

import time
from threading import Lock


class TokenBucket:
    def __init__(self, rate: float = 10.0, burst: int = 20) -> None:
        self.rate = rate
        self.burst = burst
        self._tokens: dict[str, float] = {}
        self._last: dict[str, float] = {}
        self._lock = Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            if key not in self._tokens:
                self._tokens[key] = float(self.burst)
                self._last[key] = now
            elapsed = now - self._last[key]
            self._last[key] = now
            self._tokens[key] = min(self.burst, self._tokens[key] + elapsed * self.rate)
            if self._tokens[key] >= 1.0:
                self._tokens[key] -= 1.0
                return True
            return False