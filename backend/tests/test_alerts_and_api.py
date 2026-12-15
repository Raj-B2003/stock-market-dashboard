import pytest
from fastapi.testclient import TestClient
from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import Alert, WatchlistItem
from app.services.alerts import check_alerts


class FakeMarket:
    def __init__(self, price):
        self.price = price

    def quotes_many(self, symbols):
        return {s: {"price": self.price, "prev_close": self.price, "source": "live"} for s in symbols}


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def test_alert_fires_exactly_once():
    db = SessionLocal()
    db.add(WatchlistItem(symbol="AAPL"))
    db.flush()
    db.add(Alert(symbol="AAPL", condition="BELOW", target_price=100))
    db.commit()
    assert len(check_alerts(db, FakeMarket(99))) == 1
    assert check_alerts(db, FakeMarket(98)) == []  # already TRIGGERED
    assert db.query(Alert).one().status == "TRIGGERED"


def test_alert_does_not_fire_on_fallback_prices():
    db = SessionLocal()
    db.add(WatchlistItem(symbol="AAPL"))
    db.flush()
    db.add(Alert(symbol="AAPL", condition="BELOW", target_price=100))
    db.commit()

    class Fallback(FakeMarket):
        def quotes_many(self, s):
            return {x: {"price": 1, "prev_close": 1, "source": "fallback"} for x in s}

    assert check_alerts(db, Fallback(1)) == []


def test_end_to_end_api():
    with TestClient(app) as c:
        assert c.post("/api/watchlist", json={"symbol": "aapl", "entry_price": 100, "quantity": 2}).status_code == 201
        assert c.post("/api/watchlist", json={"symbol": "bad symbol!"}).status_code == 422
        assert c.post("/api/alerts", json={"symbol": "AAPL", "condition": "ABOVE", "target_price": 1}).status_code == 201
        d = c.get("/api/watchlist?include_sentiment=true").json()
        item = d["items"][0]
        assert item["sentiment"]["border_variant"] in {"bullish", "bearish", "neutral"}
        assert item["pnl"] is not None and isinstance(item["price"], float)
        assert item["alerts"][0]["status"] == "TRIGGERED"  # price >= 1 -> fired
        assert c.get("/api/market/candles/AAPL?range=1M").json()["candles"]
        assert c.get("/api/watchlist").json()["items"][0]["sentiment"] is None
