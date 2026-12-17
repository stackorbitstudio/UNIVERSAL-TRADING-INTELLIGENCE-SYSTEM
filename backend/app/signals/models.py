
"""Domain models for UTIS signal management.

Signals are informational trading outputs only. These models do not
place, execute, or manage live exchange orders.
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Any, Literal


SignalDirection = Literal["BUY", "SELL", "WAIT", "NO_TRADE"]

SignalStatus = Literal[
    "ACTIVE",
    "CLOSED",
    "EXPIRED",
    "INVALIDATED",
    "REJECTED",
]

SignalEventType = Literal[
    "CREATED",
    "UPDATED",
    "CLOSED",
    "EXPIRED",
    "INVALIDATED",
    "REJECTED",
]

ZERO = Decimal("0")
ONE = Decimal("1")


@dataclass(frozen=True)
class SignalRecord:
    """A complete signal record stored by the signal management layer."""

    signal_id: str
    strategy_id: str
    instrument_id: str
    symbol: str
    market: str
    timeframe: str

    direction: SignalDirection
    reason: str
    confidence: Decimal

    generated_at: datetime
    expires_at: datetime

    entry_price: Decimal | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None

    status: SignalStatus = "ACTIVE"

    updated_at: datetime | None = None
    resolved_at: datetime | None = None
    resolution_reason: str | None = None

    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.signal_id.strip():
            raise ValueError("Signal ID cannot be empty.")

        if not self.strategy_id.strip():
            raise ValueError("Strategy ID cannot be empty.")

        if not self.instrument_id.strip():
            raise ValueError("Instrument ID cannot be empty.")

        if not self.symbol.strip():
            raise ValueError("Symbol cannot be empty.")

        if not self.market.strip() or not self.timeframe.strip():
            raise ValueError("Market and timeframe cannot be empty.")

        if not self.reason.strip():
            raise ValueError("Signal reason cannot be empty.")

        if not ZERO <= self.confidence <= ONE:
            raise ValueError("Confidence must be between 0 and 1.")

        if self.generated_at.tzinfo is None:
            raise ValueError("Generated time must be timezone-aware.")

        if self.expires_at.tzinfo is None:
            raise ValueError("Expiry time must be timezone-aware.")

        if self.expires_at <= self.generated_at:
            raise ValueError("Expiry time must be after generation time.")

        if self.updated_at is not None:
            if self.updated_at.tzinfo is None:
                raise ValueError("Updated time must be timezone-aware.")

            if self.updated_at < self.generated_at:
                raise ValueError(
                    "Updated time cannot precede generation time."
                )

        if self.resolved_at is not None:
            if self.resolved_at.tzinfo is None:
                raise ValueError("Resolution time must be timezone-aware.")

            if self.resolved_at < self.generated_at:
                raise ValueError(
                    "Resolution time cannot precede generation time."
                )

        if self.direction in ("BUY", "SELL"):
            if self.entry_price is None or self.entry_price <= ZERO:
                raise ValueError(
                    "BUY/SELL signals require a positive entry price."
                )

            if self.stop_loss is None or self.stop_loss <= ZERO:
                raise ValueError(
                    "BUY/SELL signals require a positive stop loss."
                )

            if self.take_profit is None or self.take_profit <= ZERO:
                raise ValueError(
                    "BUY/SELL signals require a positive take profit."
                )

            if self.direction == "BUY":
                if not (
                    self.stop_loss
                    < self.entry_price
                    < self.take_profit
                ):
                    raise ValueError(
                        "BUY levels must satisfy "
                        "stop_loss < entry_price < take_profit."
                    )

            if self.direction == "SELL":
                if not (
                    self.take_profit
                    < self.entry_price
                    < self.stop_loss
                ):
                    raise ValueError(
                        "SELL levels must satisfy "
                        "take_profit < entry_price < stop_loss."
                    )

        else:
            if any(
                value is not None
                for value in (
                    self.entry_price,
                    self.stop_loss,
                    self.take_profit,
                )
            ):
                raise ValueError(
                    "WAIT/NO_TRADE signals cannot contain trade levels."
                )

        for name, value in (
            ("entry price", self.entry_price),
            ("stop loss", self.stop_loss),
            ("take profit", self.take_profit),
        ):
            if value is not None and value <= ZERO:
                raise ValueError(f"{name.capitalize()} must be positive.")

        if self.status == "ACTIVE" and self.resolved_at is not None:
            raise ValueError(
                "Active signals cannot have a resolution timestamp."
            )

        if self.status != "ACTIVE" and self.resolved_at is None:
            raise ValueError(
                "Resolved signals require a resolution timestamp."
            )

        if (
            self.resolved_at is not None
            and self.resolved_at < self.generated_at
        ):
            raise ValueError(
                "Resolution time cannot precede generation time."
            )

        if (
            self.status in ("INVALIDATED", "REJECTED")
            and not (self.resolution_reason or "").strip()
        ):
            raise ValueError(
                "Invalidated and rejected signals require a reason."
            )


@dataclass(frozen=True)
class SignalEvent:
    """Immutable audit event describing a signal lifecycle change."""

    event_id: str
    signal_id: str
    event_type: SignalEventType
    occurred_at: datetime

    previous_status: SignalStatus | None = None
    new_status: SignalStatus | None = None

    reason: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.event_id.strip():
            raise ValueError("Event ID cannot be empty.")

        if not self.signal_id.strip():
            raise ValueError("Signal ID cannot be empty.")

        if self.occurred_at.tzinfo is None:
            raise ValueError("Event time must be timezone-aware.")

        if self.event_type == "CREATED":
            if self.previous_status is not None:
                raise ValueError(
                    "Created events cannot have a previous status."
                )

            if self.new_status != "ACTIVE":
                raise ValueError(
                    "Created events must produce ACTIVE status."
                )

        elif self.event_type == "UPDATED":
            if self.previous_status is None or self.new_status is None:
                raise ValueError(
                    "Updated events require previous and new statuses."
                )

        else:
            if self.new_status is None:
                raise ValueError(
                    "Lifecycle events require a new status."
                )

        expected_status = {
            "CLOSED": "CLOSED",
            "EXPIRED": "EXPIRED",
            "INVALIDATED": "INVALIDATED",
            "REJECTED": "REJECTED",
        }.get(self.event_type)

        if (
            expected_status is not None
            and self.new_status != expected_status
        ):
            raise ValueError(
                f"{self.event_type} events must produce "
                f"{expected_status} status."
            )

        if (
            self.event_type in ("INVALIDATED", "REJECTED")
            and not (self.reason or "").strip()
        ):
            raise ValueError(
                "Invalidation and rejection events require a reason."
            )


@dataclass(frozen=True)
class SignalCollection:
    """A read-only collection of signal records."""

    signals: tuple[SignalRecord, ...] = ()

    def __post_init__(self) -> None:
        signal_ids = [signal.signal_id for signal in self.signals]

        if len(signal_ids) != len(set(signal_ids)):
            raise ValueError(
                "Signal collection cannot contain duplicate signal IDs."
            )

    @property
    def total_signals(self) -> int:
        return len(self.signals)

    @property
    def active_signals(self) -> tuple[SignalRecord, ...]:
        return tuple(
            signal
            for signal in self.signals
            if signal.status == "ACTIVE"
        )

    @property
    def resolved_signals(self) -> tuple[SignalRecord, ...]:
        return tuple(
            signal
            for signal in self.signals
            if signal.status != "ACTIVE"
)
  
