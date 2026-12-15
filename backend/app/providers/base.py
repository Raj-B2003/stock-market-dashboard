from typing import Protocol

RANGES = {"1M": 30, "3M": 90, "6M": 180, "1Y": 365}


class ProviderError(Exception):
    pass


class MarketProvider(Protocol):
    """Services depend on this interface only, so vendors are swappable."""

    name: str

    def get_quote(self, symbol: str) -> dict: ...  # {"price": float, "prev_close": float}

    def get_candles(self, symbol: str, range_key: str) -> list[dict]: ...  # ascending, unique 'time'

    def get_news(self, symbol: str) -> list[str]: ...
