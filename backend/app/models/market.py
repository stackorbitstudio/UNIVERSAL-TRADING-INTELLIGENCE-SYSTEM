
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class MarketInstrument(Base):
    __tablename__ = "market_instruments"

    __table_args__ = (
        CheckConstraint(
            "market_type IN ('crypto', 'forex')",
            name="check_market_instrument_type",
        ),
        CheckConstraint(
            "length(trim(symbol)) > 0",
            name="check_market_symbol",
        ),
        CheckConstraint(
            "length(trim(base_asset)) > 0 "
            "AND length(trim(quote_asset)) > 0",
            name="check_market_assets",
        ),
        CheckConstraint(
            "base_asset <> quote_asset",
            name="check_market_distinct_assets",
        ),
        CheckConstraint(
            "length(trim(provider)) > 0",
            name="check_market_provider",
        ),
        UniqueConstraint(
            "provider",
            "symbol",
            name="uq_market_provider_symbol",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    symbol: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    market_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    base_asset: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    quote_asset: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    provider: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    
