from contextlib import asynccontextmanager

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import alerts, market, watchlist
from .services.alerts import check_alerts
from .services.market import get_market


def alert_job():
    """Runs in the background so alerts fire even when no browser is open."""
    db = SessionLocal()
    try:
        check_alerts(db, get_market())
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    sched = BackgroundScheduler()
    sched.add_job(alert_job, "interval", seconds=settings.alert_check_seconds, max_instances=1)
    sched.start()
    yield
    sched.shutdown(wait=False)


app = FastAPI(title="Stock Market Dashboard", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins.split(","),
                   allow_methods=["*"], allow_headers=["*"])
for r in (watchlist.router, market.router, alerts.router):
    app.include_router(r)


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"error": {"code": "internal", "message": "Something went wrong"}})


@app.get("/api/health")
def health():
    return {"status": "ok", "provider": get_market().primary.name}
