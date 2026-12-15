import threading
import time
from collections import defaultdict


class TTLCache:
    """TTL cache with stale-if-error and a per-key lock (one upstream call per key)."""

    def __init__(self):
        self._data: dict = {}
        self._locks = defaultdict(threading.Lock)

    def get_or_fetch(self, key: str, ttl: int, fn):
        """Returns (value, source). source: 'live' for fresh data, 'cache' for stale-on-error."""
        entry = self._data.get(key)
        if entry and entry[1] > time.time():
            return entry[0], "live"
        with self._locks[key]:
            entry = self._data.get(key)  # another thread may have filled it while we waited
            if entry and entry[1] > time.time():
                return entry[0], "live"
            try:
                value = fn()
            except Exception:
                if entry:  # stale value beats no value
                    return entry[0], "cache"
                raise
            self._data[key] = (value, time.time() + ttl)
            return value, "live"
