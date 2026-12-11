
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Index,
    Integer,
    JSON,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class StrategyRegistry(Base):
    __tablename__ = "strategy_registry"

    __table_args__ = (
        UniqueConstraint(
            "strategy_key",
            "version",
            name="uq_strategy_key_version",
        ),
        CheckConstraint(
            "family IN ("
            "'trend', 'momentum', 'price_action', "
            "'mean_reversion', 'market_structure', "
            "'liquidity', 'volume', 'advanced'"
            ")",
            name="check_strategy_family",
        ),
        CheckConstraint(
            "length(trim(strategy_key)) > 0",
            name="check_strategy_key",
        ),
        CheckConstraint(
            "length(trim(version)) > 0",
            name="check_strategy_version",
        ),
        CheckConstraint(
            "length(trim(name)) > 0",
            name="check_strategy_name",
        ),
        Index(
            "ix_strategy_enabled_family",
            "is_enabled",
            "family",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    strategy_key: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    version: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    family: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )

    supported_timeframes: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    parameters: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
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
    
