"""Small in-process AI request budget; never stores request bodies or credentials."""
from __future__ import annotations

import logging
import time
from collections import defaultdict, deque
from threading import Lock

WINDOW_SECONDS = 60
PER_CLIENT = 6
GLOBAL = 30
_lock = Lock()
_clients: dict[str, deque[float]] = defaultdict(deque)
_all: deque[float] = deque()
_log = logging.getLogger("uvicorn.error")


def allow_request(client_id: str, now: float | None = None) -> bool:
    """Apply per-client and whole-process windows before calling the paid AI API."""
    current = time.monotonic() if now is None else now
    with _lock:
        cutoff = current - WINDOW_SECONDS
        while _all and _all[0] <= cutoff:
            _all.popleft()
        recent = _clients[client_id]
        while recent and recent[0] <= cutoff:
            recent.popleft()
        if len(recent) >= PER_CLIENT or len(_all) >= GLOBAL:
            _log.info("ai_request rate_limited")
            return False
        recent.append(current)
        _all.append(current)
        _log.info("ai_request accepted")
        return True
