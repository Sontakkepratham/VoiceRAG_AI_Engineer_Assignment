import time
from threading import Lock
from typing import Any


class TTLCache:
    """Thread-safe, bounded, process-local TTL cache."""

    def __init__(self, ttl_seconds: int = 60, max_entries: int = 256):
        if ttl_seconds < 0 or max_entries < 1:
            raise ValueError("ttl_seconds must be >= 0 and max_entries must be >= 1")
        self.ttl = ttl_seconds
        self.max_entries = max_entries
        self._items: dict[str, dict[str, Any]] = {}
        self._lock = Lock()

    def get(self, key: str) -> dict | None:
        if self.ttl == 0:
            return None
        now = time.monotonic()
        with self._lock:
            item = self._items.get(key)
            if item is None:
                return None
            if now - item["created"] >= self.ttl:
                self._items.pop(key, None)
                return None
            return dict(item["value"])

    def set(self, key: str, value: dict) -> None:
        if self.ttl == 0:
            return
        now = time.monotonic()
        with self._lock:
            # Remove expired entries before applying the capacity limit.
            expired = [
                item_key for item_key, item in self._items.items()
                if now - item["created"] >= self.ttl
            ]
            for item_key in expired:
                self._items.pop(item_key, None)
            if key not in self._items and len(self._items) >= self.max_entries:
                oldest = min(self._items, key=lambda item_key: self._items[item_key]["created"])
                self._items.pop(oldest, None)
            self._items[key] = {"created": now, "value": dict(value)}
