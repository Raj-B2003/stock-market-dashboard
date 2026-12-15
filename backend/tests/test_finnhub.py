import httpx
import pytest
from app.providers.base import ProviderError
from app.providers.finnhub import FinnhubProvider
from app.services.market import MarketService


def provider_with(handler):
    p = FinnhubProvider("test-key")
    p.http = httpx.Client(transport=httpx.MockTransport(handler))
    return p


def test_quote_parsed():
    p = provider_with(lambda r: httpx.Response(200, json={"c": 190.5, "pc": 188.0}))
    assert p.get_quote("AAPL") == {"price": 190.5, "prev_close": 188.0}


def test_unknown_symbol_raises():
    p = provider_with(lambda r: httpx.Response(200, json={"c": 0, "pc": 0}))
    with pytest.raises(ProviderError):
        p.get_quote("ZZZZ")


def test_candles_parsed_ascending():
    body = {
        "s": "ok",
        "t": [1700000000, 1700086400],
        "o": [1, 2],
        "h": [2, 3],
        "l": [0.5, 1.5],
        "c": [1.5, 2.5],
        "v": [10, 20],
    }
    p = provider_with(lambda r: httpx.Response(200, json=body))
    c = p.get_candles("AAPL", "1M")
    assert c[0]["time"] < c[1]["time"] and c[0]["close"] == 1.5


def test_rate_limit_falls_back_to_mock():
    p = provider_with(lambda r: httpx.Response(429))
    assert MarketService(provider=p).quote("AAPL")["source"] == "fallback"
