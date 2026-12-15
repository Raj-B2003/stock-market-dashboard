from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Alert, WatchlistItem
from . import calculations as calc
from .alerts import check_alerts
from .sentiment import sentiment_for


def _f(x):
    return None if x is None else float(x)  # Decimal -> float at the boundary


def alert_view(a: Alert, price: float | None) -> dict:
    target = float(a.target_price)
    out = {"id": a.id, "symbol": a.symbol, "condition": a.condition, "target_price": target,
           "status": a.status, "triggered_price": _f(a.triggered_price),
           "distance_pct": None, "message": None}
    if a.status == "ACTIVE" and price:
        out["distance_pct"] = round(calc.distance_pct(price, target), 2)
    if a.status == "TRIGGERED":
        out["message"] = calc.alert_message(a.symbol, a.condition, target,
                                            float(a.triggered_price or target))
    return out


def build_watchlist(db: Session, market, include_sentiment: bool) -> dict:
    check_alerts(db, market)
    items = db.scalars(select(WatchlistItem).order_by(WatchlistItem.id)).all()
    quotes = market.quotes_many([i.symbol for i in items])
    alerts = db.scalars(select(Alert).where(Alert.status.in_(["ACTIVE", "TRIGGERED"]))).all()
    sentiments = {}
    if include_sentiment and items:
        syms = [i.symbol for i in items]
        sentiments = dict(zip(syms, market.map(lambda s: sentiment_for(market, s), syms)))

    out, invested, value = [], 0.0, 0.0
    for i in items:
        q = quotes[i.symbol]
        price, entry, qty = q["price"], _f(i.entry_price), _f(i.quantity)
        p = calc.pnl(price, entry, qty)
        if p is not None:
            invested += entry * qty
            value += price * qty
        change = calc.pct_change(price, q["prev_close"])
        pnl_pct = calc.pct_change(price, entry)
        out.append({
            "symbol": i.symbol, "price": price, "prev_close": q["prev_close"],
            "change_pct": round(change or 0.0, 2), "entry_price": entry, "quantity": qty,
            "pnl": None if p is None else round(p, 2),
            "pnl_pct": None if pnl_pct is None or entry is None else round(pnl_pct, 2),
            "sentiment": sentiments.get(i.symbol),
            "alerts": [alert_view(a, price) for a in alerts if a.symbol == i.symbol],
            "data_source": q["source"],
        })
    total = value - invested
    return {"items": out, "summary": {
        "invested": round(invested, 2), "current_value": round(value, 2),
        "total_pnl": round(total, 2),
        "total_pnl_pct": round(total / invested * 100, 2) if invested else None}}
