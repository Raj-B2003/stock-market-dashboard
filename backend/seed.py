"""python seed.py  -> demo tickers + one alert."""
from app.database import Base, SessionLocal, engine
from app.models import Alert, WatchlistItem

Base.metadata.create_all(engine)
db = SessionLocal()
if not db.query(WatchlistItem).count():
    db.add_all([WatchlistItem(symbol="AAPL", entry_price=150, quantity=10),
                WatchlistItem(symbol="MSFT", entry_price=300, quantity=5),
                WatchlistItem(symbol="TSLA"), WatchlistItem(symbol="NVDA")])
    db.flush()
    db.add(Alert(symbol="AAPL", condition="BELOW", target_price=100))
    db.commit()
print("seeded")
