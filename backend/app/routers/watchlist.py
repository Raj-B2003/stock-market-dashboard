from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Alert, WatchlistItem
from ..schemas import WatchlistCreate, WatchlistOut
from ..services.market import MarketService, get_market
from ..services.watchlist import build_watchlist

router = APIRouter(prefix="/api/watchlist", tags=["watchlist"])


@router.get("", response_model=WatchlistOut)
def list_watchlist(include_sentiment: bool = False, db: Session = Depends(get_db),
                   market: MarketService = Depends(get_market)):
    return build_watchlist(db, market, include_sentiment)


@router.post("", status_code=201)
def add_or_update(body: WatchlistCreate, db: Session = Depends(get_db)):
    item = db.scalar(select(WatchlistItem).where(WatchlistItem.symbol == body.symbol))
    if item:  # upsert: re-adding with a position updates it
        if body.entry_price is not None:
            item.entry_price, item.quantity = body.entry_price, body.quantity or 1
    else:
        db.add(WatchlistItem(symbol=body.symbol, entry_price=body.entry_price,
                             quantity=(body.quantity or 1) if body.entry_price else None))
    db.commit()
    return {"symbol": body.symbol}


@router.delete("/{symbol}", status_code=204)
def remove(symbol: str, db: Session = Depends(get_db)):
    symbol = symbol.upper()
    if not db.scalar(select(WatchlistItem).where(WatchlistItem.symbol == symbol)):
        raise HTTPException(404, "symbol not in watchlist")
    db.execute(delete(Alert).where(Alert.symbol == symbol))  # explicit: SQLite ignores FK cascade
    db.execute(delete(WatchlistItem).where(WatchlistItem.symbol == symbol))
    db.commit()
