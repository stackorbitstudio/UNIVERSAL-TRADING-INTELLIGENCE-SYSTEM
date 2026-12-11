
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    JSON,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class TradingSignal(Base):
    __tablename__ = "trading_signals"

    __table_args__ = (
        CheckConstraint(
            "direction IN ('BUY', 'SELL', 'WAIT', 'NO_TRADE')",
            name="check_signal_direction",
        ),
        CheckConstraint(
            "timeframe IN ('1m', '5m', '15m', '30m', "
            "'1h', '4h', '1d', '1w')",
            name="check_signal_timeframe",
        ),
        CheckConstraint(
            "signal_score >= 0 AND signal_score <= 100",
            name="check_signal_score",
        ),
        CheckConstraint(
            "entry_price IS NULL OR entry_price > 0",
            name="check_signal_entry_price",
        ),
        CheckConstraint(
            "stop_loss IS NULL OR stop_loss > 0",
            name="check_signal_stop_loss",
        ),
        CheckConstraint(
            "expires_at > created_at",
            name="check_signal_expiry",
        ),
        CheckConstraint(
            "direction NOT IN ('BUY', 'SELL') OR "
            "(entry_price IS NOT NULL AND stop_loss IS NOT NULL)",
            name="check_signal_required_risk_prices",
        ),
        CheckConstraint(
            "direction <> 'BUY' OR stop_loss < entry_price",
            name="check_buy_stop_loss_position",
        ),
        CheckConstraint(
            "direction <> 'SELL' OR stop_loss > entry_price",
            name="check_sell_stop_loss_position",
        ),
        ForeignKeyConstraint(
            ["strategy_key", "strategy_version"],
            [
                "strategy_registry.strategy_key",
                "strategy_registry.version",
            ],
            name="fk_signal_registered_strategy",
        ),
        Index(
            "ix_signal_instrument_created",
            "instrument_id",
            "created_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    instrument_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("market_instruments.id"),
        nullable=False,
        index=True,
    )

    timeframe: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    direction: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    entry_price: Mapped[Decimal | None] = mapped_column(
        Numeric(30, 12),
        nullable=True,
    )

    stop_loss: Mapped[Decimal | None] = mapped_column(
        Numeric(30, 12),
        nullable=True,
    )

    take_profit_targets: Mapped[list[Any] | None] = mapped_column(
        JSON,
        nullable=True,
    )

    signal_score: Mapped[Decimal] = mapped_column(
        Numeric(5, 2),
        nullable=False,
    )

    strategy_key: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    strategy_version: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    reasoning: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    
