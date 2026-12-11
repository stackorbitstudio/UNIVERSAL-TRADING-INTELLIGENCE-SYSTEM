
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class MarketCandle(Base):
    __tablename__ = "market_candles"

    __table_args__ = (
        CheckConstraint(
            "timeframe IN ('1m', '5m', '15m', '30m', "
            "'1h', '4h', '1d', '1w')",
            name="check_candle_timeframe",
        ),
        CheckConstraint(
            "high_price >= low_price",
            name="check_candle_high_low",
        ),
        CheckConstraint(
            "high_price >= open_price AND high_price >= close_price",
            name="check_candle_high",
        ),
        CheckConstraint(
            "low_price <= open_price AND low_price <= close_price",
            name="check_candle_low",
        ),
        CheckConstraint(
            "open_price > 0 AND high_price > 0 "
            "AND low_price > 0 AND close_price > 0",
            name="check_candle_positive_prices",
        ),
        CheckConstraint(
            "volume >= 0",
            name="check_candle_volume",
        ),
        CheckConstraint(
            "close_time > open_time",
            name="check_candle_time_order",
        ),
        UniqueConstraint(
            "instrument_id",
            "timeframe",
            "open_time",
            name="uq_candle_instrument_time",
        ),
        Index(
            "ix_candle_instrument_time",
            "instrument_id",
            "timeframe",
            "open_time",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    instrument_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("market_instruments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    timeframe: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    open_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    close_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    open_price: Mapped[Decimal] = mapped_column(
        Numeric(30, 12),
        nullable=False,
    )

    high_price: Mapped[Decimal] = mapped_column(
        Numeric(30, 12),
        nullable=False,
    )

    low_price: Mapped[Decimal] = mapped_column(
        Numeric(30, 12),
        nullable=False,
    )

    close_price: Mapped[Decimal] = mapped_column(
        Numeric(30, 12),
        nullable=False,
    )

    volume: Mapped[Decimal] = mapped_column(
        Numeric(35, 12),
        nullable=False,
    )

    volume_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="provider_reported",
    )

    provider: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    
