from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class WatchlistItem(Base):
    """A watched ticker. entry_price/quantity are optional: you can watch without owning."""

    __tablename__ = "watchlist_items"
    __table_args__ = (
        CheckConstraint("entry_price IS NULL OR entry_price > 0", name="ck_entry_positive"),
        CheckConstraint("quantity IS NULL OR quantity > 0", name="ck_qty_positive"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(12), unique=True, index=True)
    entry_price = mapped_column(Numeric(12, 4), nullable=True)  # NUMERIC, not FLOAT: exact money math
    quantity = mapped_column(Numeric(12, 4), nullable=True)
    created_at = mapped_column(DateTime(timezone=True), server_default=func.now())


class Alert(Base):
    """Price target. Lifecycle: ACTIVE -> TRIGGERED -> DISMISSED (fires once)."""

    __tablename__ = "alerts"
    __table_args__ = (
        CheckConstraint("target_price > 0", name="ck_target_positive"),
        CheckConstraint("condition IN ('ABOVE','BELOW')", name="ck_condition"),
        CheckConstraint("status IN ('ACTIVE','TRIGGERED','DISMISSED')", name="ck_status"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(
        String(12), ForeignKey("watchlist_items.symbol", ondelete="CASCADE"), index=True
    )
    condition: Mapped[str] = mapped_column(String(5))
    target_price = mapped_column(Numeric(12, 4))
    status: Mapped[str] = mapped_column(String(10), default="ACTIVE", index=True)
    triggered_price = mapped_column(Numeric(12, 4), nullable=True)
    triggered_at = mapped_column(DateTime(timezone=True), nullable=True)
    created_at = mapped_column(DateTime(timezone=True), server_default=func.now())
