# Stock Market Dashboard

Candlestick charts, a persistent watchlist, price-target alerts and a sentiment "Vibe Check".
**All business logic runs on the server**; the React app only renders and sends user input.

## Run

```bash
docker compose up -d db                      # PostgreSQL
cd backend && cp .env.example .env
pip install -r requirements.txt
python seed.py                               # optional demo data
uvicorn app.main:app --reload                # http://localhost:8000/docs
cd ../frontend && npm install && npm run dev # http://localhost:5173
cd ../backend && pytest                      # tests
```

Set `MARKET_PROVIDER=finnhub` and `FINNHUB_API_KEY` in `.env` for real data. The default `mock`
provider is deterministic and offline; the UI shows a banner whenever prices are simulated.

## Architecture

```
React (render only) -> FastAPI routers (validate) -> services (logic) -> providers / PostgreSQL
                                                     calculations.py is pure (no I/O)
```

| Concern | Where |
|---|---|
| % change, P&L, alert condition, distance | `services/calculations.py` |
| Alert lifecycle (ACTIVE -> TRIGGERED -> DISMISSED) | `services/alerts.py` + APScheduler job |
| Sentiment lexicon scoring + `border_variant` | `services/sentiment.py` |
| Provider interface, TTL cache, fallback | `providers/`, `services/cache.py`, `services/market.py` |

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/watchlist?include_sentiment=` | Enriched stocks + portfolio summary |
| POST / DELETE | `/api/watchlist[/{symbol}]` | Add/update or remove a ticker |
| GET | `/api/market/candles/{symbol}?range=1M\|3M\|6M\|1Y` | OHLCV for the chart, plus entry/alert levels |
| GET / POST | `/api/alerts` | List / create alerts |
| PATCH | `/api/alerts/{id}/dismiss` | Dismiss a triggered alert |
| DELETE | `/api/alerts/{id}` | Delete an alert |

## Design decisions

- **NUMERIC(12,4)** for money (exact), converted to float only at the API boundary.
- **Alerts fire once**: a conditional `UPDATE ... WHERE status='ACTIVE'` makes firing atomic.
  A scheduler evaluates alerts even with no browser open. Alerts never fire on fallback prices.
- **Cache**: per-key TTL (quote 30s, news 10m, candles 15m), per-key lock, stale-if-error.
  Every payload carries `data_source`: live, cache, fallback or mock.
- **Sentiment**: weighted lexicon with negation and a neutral band (no signal is not "Bullish").
  Production upgrade: a finance-tuned model such as FinBERT in a background pipeline.
- **Scope cuts**: single user, no auth; polling (15s) instead of websockets.
