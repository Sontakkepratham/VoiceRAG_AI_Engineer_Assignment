import time

from app.cache import TTLCache


def test_cache_returns_copy():
    cache = TTLCache(ttl_seconds=10)
    cache.set("k", {"answer": "original"})
    value = cache.get("k")
    value["answer"] = "mutated"
    assert cache.get("k") == {"answer": "original"}


def test_cache_expires_entries():
    cache = TTLCache(ttl_seconds=0.01)
    cache.set("k", {"answer": "value"})
    time.sleep(0.02)
    assert cache.get("k") is None


def test_cache_respects_capacity():
    cache = TTLCache(ttl_seconds=10, max_entries=2)
    cache.set("a", {"n": 1})
    time.sleep(0.002)
    cache.set("b", {"n": 2})
    time.sleep(0.002)
    cache.set("c", {"n": 3})
    assert cache.get("a") is None
    assert cache.get("b") == {"n": 2}
    assert cache.get("c") == {"n": 3}


def test_zero_ttl_disables_cache():
    cache = TTLCache(ttl_seconds=0)
    cache.set("k", {"answer": "value"})
    assert cache.get("k") is None
