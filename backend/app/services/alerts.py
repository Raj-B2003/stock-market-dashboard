from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from ..models import Alert
from .calculations import is_alert_hit


def check_alerts(db: Session, market) -> list[int]:
    """Fire ACTIVE alerts whose condition is met. Returns ids fired by THIS call.

    The conditional UPDATE (WHERE status='ACTIVE') is atomic in the DB, so concurrent
    callers (scheduler + request) can never both fire the same alert.
    """
    active = db.scalars(select(Alert).where(Alert.status == "ACTIVE")).all()
    if not active:
        return []
    quotes = market.quotes_many({a.symbol for a in active})
    fired = []
    for a in active:
        q = quotes.get(a.symbol)
        if not q or q["source"] == "fallback":  # never fire on made-up prices
            continue
        if is_alert_hit(a.condition, q["price"], float(a.target_price)):
            res = db.execute(
                update(Alert)
                .where(Alert.id == a.id, Alert.status == "ACTIVE")
                .values(status="TRIGGERED", triggered_price=q["price"], triggered_at=func.now())
            )
            if res.rowcount == 1:
                fired.append(a.id)
    db.commit()
    return fired
