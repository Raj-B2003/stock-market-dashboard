import time
from datetime import date, datetime, timedelta, timezone

import httpx

from .base import RANGES, ProviderError

BASE = "https://finnhub.io/api/v1"


class FinnhubProvider:
    name = "finnhub"

    def __init__(self, api_key: str):
        if not api_key:
            raise ProviderError("FINNHUB_API_KEY is not set")
        self.key = api_key
        self.http = httpx.Client(timeout=8)

    def _get(self, path: str, **params):
        r = self.http.get(f"{BASE}{path}", params={**params, "token": self.key})
        r.raise_for_status()  # 429 / 403 surface as exceptions -> cache/fallback logic
        return r.json()

    def get_quote(self, symbol: str) -> dict:
        d = self._get("/quote", symbol=symbol)
        if not d.get("c"):
            raise ProviderError(f"unknown symbol or no data: {symbol}")
        return {"price": float(d["c"]), "prev_close": float(d["pc"])}

    def get_candles(self, symbol: str, range_key: str) -> list[dict]:
        now = int(time.time())
        d = self._get("/stock/candle", symbol=symbol, resolution="D",
                      **{"from": now - RANGES[range_key] * 86400, "to": now})
        if d.get("s") != "ok":
            raise ProviderError("no candle data (free keys may not include /stock/candle)")
        return [
            {"time": datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d"), "open": o, "high": h,
             "low": l, "close": c, "volume": v}
            for t, o, h, l, c, v in zip(d["t"], d["o"], d["h"], d["l"], d["c"], d["v"])
        ]

    def get_news(self, symbol: str) -> list[str]:
        today = date.today()
        d = self._get("/company-news", symbol=symbol,
                      **{"from": (today - timedelta(days=7)).isoformat(), "to": today.isoformat()})
        return [n["headline"] for n in d[:10] if n.get("headline")]
