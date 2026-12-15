"""Pure functions (no I/O). Every number the UI shows is computed here."""
from typing import Optional


def pct_change(price: float, base: Optional[float]) -> Optional[float]:
    if not base:
        return None
    return (price - base) / base * 100


def pnl(price: float, entry: Optional[float], qty: Optional[float]) -> Optional[float]:
    if entry is None or qty is None:
        return None
    return (price - entry) * qty


def is_alert_hit(condition: str, price: float, target: float) -> bool:
    return price <= target if condition == "BELOW" else price >= target


def distance_pct(price: float, target: float) -> Optional[float]:
    """How far the price must still move to reach the target (signed, % of price)."""
    if not price:
        return None
    return (target - price) / price * 100


def alert_message(symbol: str, condition: str, target: float, price: float) -> str:
    verb = "fell to" if condition == "BELOW" else "rose to"
    side = "below" if condition == "BELOW" else "above"
    return f"{symbol} {verb} {price:.2f} (target: {side} {target:.2f})"
