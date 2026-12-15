from concurrent.futures import ThreadPoolExecutor

from ..config import settings
from ..providers.base import RANGES, MarketProvider, ProviderError
from ..providers.finnhub import FinnhubProvider
from ..providers.mock import MockProvider
from .cache import TTLCache


def build_provider() -> MarketProvider:
    if settings.market_provider == "finnhub":
        try:
            return FinnhubProvider(settings.finnhub_api_key)
        except ProviderError:
            pass  # missing key -> run on mock rather than crash
    return MockProvider()


class MarketService:
    """Cache + fallback around a provider. Every result is tagged with data_source."""

    def __init__(self, provider: MarketProvider | None = None):
        self.primary = provider or build_provider()
        self.fallback = MockProvider()
        self.cache = TTLCache()
        self._pool = ThreadPoolExecutor(max_workers=8)

    def _get(self, kind: str, symbol: str, ttl: int, call: str, *args):
        key = f"{kind}:{symbol}:{':'.join(args)}"
        try:
            value, source = self.cache.get_or_fetch(
                key, ttl, lambda: getattr(self.primary, call)(symbol, *args))
            return value, ("mock" if self.primary.name == "mock" else source)
        except Exception:
            return getattr(self.fallback, call)(symbol, *args), "fallback"

    def quote(self, symbol: str) -> dict:
        value, source = self._get("quote", symbol, settings.quote_ttl, "get_quote")
        return {**value, "source": source}

    def quotes_many(self, symbols) -> dict[str, dict]:
        symbols = list(symbols)
        return dict(zip(symbols, self._pool.map(self.quote, symbols)))

    def candles(self, symbol: str, range_key: str):
        if range_key not in RANGES:
            raise ValueError("invalid range")
        return self._get("candles", symbol, settings.candle_ttl, "get_candles", range_key)

    def news(self, symbol: str):
        return self._get("news", symbol, settings.news_ttl, "get_news")

    def map(self, fn, items):
        return list(self._pool.map(fn, items))


_market: MarketService | None = None


def get_market() -> MarketService:
    global _market
    if _market is None:
        _market = MarketService()
    return _market
