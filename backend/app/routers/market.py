from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Alert, WatchlistItem
from ..schemas import CandlesOut
from ..services.market import MarketService, get_market
from ..services.watchlist import _f, alert_view

router = APIRouter(prefix="/api/market", tags=["market"])


@router.get("/candles/{symbol}", response_model=CandlesOut)
def candles(symbol: str, range: Literal["1M", "3M", "6M", "1Y"] = "3M",
            db: Session = Depends(get_db), market: MarketService = Depends(get_market)):
    symbol = symbol.upper()
    data, source = market.candles(symbol, range)
    data = sorted({c["time"]: c for c in data}.values(), key=lambda c: c["time"])  # asc + unique
    q = market.quote(symbol)
    if data and data[-1]["time"] == date.today().isoformat():
        last = dict(data[-1])
        last["close"] = q["price"]
        last["high"] = max(last["high"], q["price"])
        last["low"] = min(last["low"], q["price"])
        data[-1] = last
    item = db.scalar(select(WatchlistItem).where(WatchlistItem.symbol == symbol))
    alerts = db.scalars(select(Alert).where(Alert.symbol == symbol, Alert.status == "ACTIVE")).all()
    return {"symbol": symbol, "range": range, "candles": data, "data_source": source,
            "entry_price": _f(item.entry_price) if item else None,
            "alerts": [alert_view(a, None) for a in alerts]}
