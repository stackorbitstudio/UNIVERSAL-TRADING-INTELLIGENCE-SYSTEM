
from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    JSON,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class SignalEvent(Base):
    __tablename__ = "signal_events"

    __table_args__ = (
        CheckConstraint(
            "event_type IN ("
            "'CREATED', 'ACTIVE', 'TARGET_HIT', "
            "'STOP_LOSS_HIT', 'CLOSED', "
            "'EXPIRED', 'INVALIDATED'"
            ")",
            name="check_signal_event_type",
        ),
        Index(
            "ix_signal_event_signal_time",
            "signal_id",
            "occurred_at",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    signal_id: Mapped[int] = mapped_column(
        ForeignKey("trading_signals.id"),
        nullable=False,
        index=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    event_data: Mapped[dict[str, Any] | None] = mapped_column(
        JSON,
        nullable=True,
    )

    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    
