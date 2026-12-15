from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Alert, WatchlistItem
from ..schemas import AlertCreate, AlertOut
from ..services.market import MarketService, get_market
from ..services.watchlist import alert_view

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertOut])
def list_alerts(db: Session = Depends(get_db), market: MarketService = Depends(get_market)):
    alerts = db.scalars(select(Alert).where(Alert.status != "DISMISSED").order_by(Alert.id)).all()
    quotes = market.quotes_many({a.symbol for a in alerts})
    return [alert_view(a, quotes[a.symbol]["price"]) for a in alerts]


@router.post("", response_model=AlertOut, status_code=201)
def create_alert(body: AlertCreate, db: Session = Depends(get_db),
                 market: MarketService = Depends(get_market)):
    if not db.scalar(select(WatchlistItem).where(WatchlistItem.symbol == body.symbol)):
        db.add(WatchlistItem(symbol=body.symbol))  # alerting on a ticker implies watching it
        db.flush()
    a = Alert(symbol=body.symbol, condition=body.condition, target_price=body.target_price)
    db.add(a)
    db.commit()
    return alert_view(a, market.quote(a.symbol)["price"])


@router.patch("/{alert_id}/dismiss", status_code=204)
def dismiss(alert_id: int, db: Session = Depends(get_db)):
    a = db.get(Alert, alert_id)
    if not a:
        raise HTTPException(404, "alert not found")
    a.status = "DISMISSED"
    db.commit()


@router.delete("/{alert_id}", status_code=204)
def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    a = db.get(Alert, alert_id)
    if not a:
        raise HTTPException(404, "alert not found")
    db.delete(a)
    db.commit()
