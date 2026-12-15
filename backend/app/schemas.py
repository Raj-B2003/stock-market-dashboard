import re
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

SYMBOL_RE = re.compile(r"^[A-Z][A-Z0-9.\-]{0,9}$")


def _clean_symbol(v: str) -> str:
    v = v.strip().upper()
    if not SYMBOL_RE.match(v):
        raise ValueError("symbol must be 1-10 chars: letters, digits, '.' or '-'")
    return v


class WatchlistCreate(BaseModel):
    symbol: str
    entry_price: Optional[float] = Field(default=None, gt=0)
    quantity: Optional[float] = Field(default=None, gt=0)

    _sym = field_validator("symbol")(_clean_symbol)

    @field_validator("quantity")
    @classmethod
    def qty_needs_entry(cls, v, info):
        if v is not None and info.data.get("entry_price") is None:
            raise ValueError("quantity requires entry_price")
        return v


class AlertCreate(BaseModel):
    symbol: str
    condition: Literal["ABOVE", "BELOW"]
    target_price: float = Field(gt=0)

    _sym = field_validator("symbol")(_clean_symbol)


class AlertOut(BaseModel):
    id: int
    symbol: str
    condition: str
    target_price: float
    status: str
    distance_pct: Optional[float] = None
    triggered_price: Optional[float] = None
    message: Optional[str] = None


class SentimentHeadline(BaseModel):
    text: str
    score: int


class SentimentOut(BaseModel):
    label: str
    score: float
    border_variant: str
    headlines: list[SentimentHeadline]


class StockOut(BaseModel):
    symbol: str
    price: float
    prev_close: float
    change_pct: float
    entry_price: Optional[float]
    quantity: Optional[float]
    pnl: Optional[float]
    pnl_pct: Optional[float]
    sentiment: Optional[SentimentOut]
    alerts: list[AlertOut]
    data_source: str  # live | cache | fallback | mock


class SummaryOut(BaseModel):
    invested: float
    current_value: float
    total_pnl: float
    total_pnl_pct: Optional[float]


class WatchlistOut(BaseModel):
    items: list[StockOut]
    summary: SummaryOut


class Candle(BaseModel):
    time: str
    open: float
    high: float
    low: float
    close: float
    volume: float


class CandlesOut(BaseModel):
    symbol: str
    range: str
    candles: list[Candle]
    entry_price: Optional[float]
    alerts: list[AlertOut]
    data_source: str
