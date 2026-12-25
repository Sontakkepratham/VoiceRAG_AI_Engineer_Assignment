import time
from threading import Lock

class TTLCache:
    def __init__(self, ttl_seconds: int = 60, max_entries: int = 256):
        self.ttl = ttl_seconds
        self.max_entries = max_entries
        self._items = {}
        self._lock = Lock()

    def get(self, key: str):
        with self._lock:
            item = self._items.get(key)
            if not item:
                return None
            if time.monotonic() - item["created"] >= self.ttl:
                self._items.pop(key, None)
                return None
            return dict(item["value"])

    def set(self, key: str, value: dict):
        with self._lock:
            if len(self._items) >= self.max_entries:
                oldest = min(self._items, key=lambda k: self._items[k]["created"])
                self._items.pop(oldest, None)
            self._items[key] = {"created": time.monotonic(), "value": dict(value)}
