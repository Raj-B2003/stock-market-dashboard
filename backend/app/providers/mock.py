"""Deterministic offline provider. Used for demos, tests and as the failure fallback."""
import hashlib
import math
import random
import time
from datetime import date, timedelta

from .base import RANGES

POOL = [
    "{s} shares surge after earnings beat expectations",
    "Analysts upgrade {s} citing record growth",
    "{s} rally continues as investors cheer strong guidance",
    "{s} hits record revenue, outperforms peers",
    "{s} faces lawsuit over product claims",
    "Analysts downgrade {s} as growth slump deepens",
    "{s} stock plunge follows missed revenue targets",
    "{s} announces layoffs amid weak demand",
    "{s} to present at industry conference next week",
    "{s} appoints new regional head",
    "{s} not strong enough to hold gains, analysts warn",
]


def _seed(symbol: str) -> int:
    return int(hashlib.md5(symbol.encode()).hexdigest()[:8], 16)


def _base(symbol: str) -> float:
    return 50 + (_seed(symbol) % 45000) / 100  # 50.00 .. 500.00


class MockProvider:
    name = "mock"

    def get_quote(self, symbol: str) -> dict:
        s, base = _seed(symbol), _base(symbol)
        wobble = 1 + 0.015 * math.sin(time.time() / 45 + s % 7)
        prev = base * (1 + 0.004 * ((s % 5) - 2))
        return {"price": round(base * wobble, 2), "prev_close": round(prev, 2)}

    def get_candles(self, symbol: str, range_key: str) -> list[dict]:
        n = RANGES[range_key]
        rng = random.Random(_seed(symbol))
        days, d = [], date.today()
        while len(days) < n:
            if d.weekday() < 5:
                days.append(d)
            d -= timedelta(days=1)
        days.reverse()
        closes, p = [], 1.0
        for _ in days:
            p *= 1 + rng.gauss(0.0004, 0.014)
            closes.append(p)
        scale = _base(symbol) / closes[-1]
        out, prev = [], closes[0] * scale
        for day, c in zip(days, closes):
            c *= scale
            o = prev
            hi = max(o, c) * (1 + abs(rng.gauss(0, 0.006)))
            lo = min(o, c) * (1 - abs(rng.gauss(0, 0.006)))
            out.append({"time": day.isoformat(), "open": round(o, 2), "high": round(hi, 2),
                        "low": round(lo, 2), "close": round(c, 2),
                        "volume": float(rng.randint(500_000, 5_000_000))})
            prev = c
        return out

    def get_news(self, symbol: str) -> list[str]:
        rng = random.Random(f"{symbol}-{int(time.time() // 3600)}")  # changes hourly
        return [t.format(s=symbol) for t in rng.sample(POOL, 8)]
