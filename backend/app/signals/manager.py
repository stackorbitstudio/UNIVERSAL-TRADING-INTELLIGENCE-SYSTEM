
"""Signal management service for UTIS.

Creates, stores, retrieves, and filters informational trading signals.
This module does not execute live trades or submit exchange orders.
"""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from threading import RLock
from typing import Callable
from uuid import uuid4

from app.analysis.models import AnalysisInput
from app.signals.models import (
    SignalCollection,
    SignalEvent,
    SignalRecord,
)
from app.strategies.models import StrategySignal


class SignalManager:
    """In-memory signal manager with immutable audit events.

    This implementation provides process-local storage. Persistent
    database storage and lifecycle transitions are handled separately.
    """

    def __init__(
        self,
        default_expiry: timedelta = timedelta(hours=24),
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if default_expiry.total_seconds() <= 0:
            raise ValueError("Default signal expiry must be positive.")

        self.default_expiry = default_expiry
        self._clock = clock or (lambda: datetime.now(timezone.utc))

        self._signals: dict[str, SignalRecord] = {}
        self._events: list[SignalEvent] = []
        self._lock = RLock()

    def _now(self) -> datetime:
        """Return the current timezone-aware UTC timestamp."""

        value = self._clock()

        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Clock must return a timezone-aware datetime.")

        return value.astimezone(timezone.utc)

    @staticmethod
    def _create_event(
        signal_id: str,
        event_type: str,
        occurred_at: datetime,
        new_status: str,
        reason: str | None = None,
    ) -> SignalEvent:
        """Build an immutable audit event."""

        return SignalEvent(
            event_id=str(uuid4()),
            signal_id=signal_id,
            event_type=event_type,
            occurred_at=occurred_at,
            previous_status=None,
            new_status=new_status,
            reason=reason,
        )

    def create_signal(
        self,
        strategy_signal: StrategySignal,
        analysis_input: AnalysisInput,
        expires_at: datetime | None = None,
    ) -> SignalRecord:
        """Convert a strategy output into a managed signal record."""

        if not isinstance(strategy_signal, StrategySignal):
            raise TypeError(
                "strategy_signal must be a StrategySignal instance."
            )

        if not isinstance(analysis_input, AnalysisInput):
            raise TypeError(
                "analysis_input must be an AnalysisInput instance."
            )

        if (
            strategy_signal.symbol != analysis_input.symbol
            or strategy_signal.market != analysis_input.market
            or strategy_signal.timeframe != analysis_input.timeframe
        ):
            raise ValueError(
                "Strategy signal and analysis input must identify "
                "the same symbol, market, and timeframe."
            )

        now = self._now()
        expiry = expires_at or (now + self.default_expiry)

        if expiry.tzinfo is None or expiry.utcoffset() is None:
            raise ValueError("Expiry time must be timezone-aware.")

        expiry = expiry.astimezone(timezone.utc)

        if expiry <= now:
            raise ValueError("Expiry time must be in the future.")

        direction = strategy_signal.direction

        if direction not in ("BUY", "SELL", "WAIT", "NO_TRADE"):
            raise ValueError("Unsupported strategy signal direction.")

        entry_price = strategy_signal.entry
        stop_loss = strategy_signal.stop_loss
        take_profit = strategy_signal.take_profit

        if direction in ("BUY", "SELL"):
            if (
                entry_price is None
                or stop_loss is None
                or take_profit is None
            ):
                raise ValueError(
                    "BUY/SELL strategy signals require entry, "
                    "stop-loss, and take-profit levels."
                )
        else:
            entry_price = None
            stop_loss = None
            take_profit = None

        signal = SignalRecord(
            signal_id=str(uuid4()),
            strategy_id=strategy_signal.strategy_id,
            instrument_id=analysis_input.instrument_id,
            symbol=strategy_signal.symbol,
            market=strategy_signal.market,
            timeframe=strategy_signal.timeframe,
            direction=direction,
            reason=strategy_signal.reason,
            confidence=Decimal(str(strategy_signal.confidence)),
            generated_at=now,
            expires_at=expiry,
            entry_price=(
                Decimal(str(entry_price))
                if entry_price is not None
                else None
            ),
            stop_loss=(
                Decimal(str(stop_loss))
                if stop_loss is not None
                else None
            ),
            take_profit=(
                Decimal(str(take_profit))
                if take_profit is not None
                else None
            ),
            metadata=dict(strategy_signal.metadata),
        )

        event = self._create_event(
            signal_id=signal.signal_id,
            event_type="CREATED",
            occurred_at=now,
            new_status="ACTIVE",
        )

        with self._lock:
            self._signals[signal.signal_id] = signal
            self._events.append(event)

        return signal

    def register_signal(self, signal: SignalRecord) -> SignalRecord:
        """Register an already-created signal record."""

        if not isinstance(signal, SignalRecord):
            raise TypeError("signal must be a SignalRecord instance.")

        if signal.status != "ACTIVE":
            raise ValueError("Only ACTIVE signals can be registered.")

        now = self._now()

        if signal.expires_at <= now:
            raise ValueError("Expired signals cannot be registered.")

        event = self._create_event(
            signal_id=signal.signal_id,
            event_type="CREATED",
            occurred_at=now,
            new_status="ACTIVE",
        )

        with self._lock:
            if signal.signal_id in self._signals:
                raise ValueError(
                    f"Signal already exists: {signal.signal_id}"
                )

            self._signals[signal.signal_id] = signal
            self._events.append(event)

        return signal

    def get_signal(self, signal_id: str) -> SignalRecord | None:
        """Retrieve a signal by its unique ID."""

        if not signal_id or not signal_id.strip():
            raise ValueError("Signal ID cannot be empty.")

        with self._lock:
            return self._signals.get(signal_id)

    def require_signal(self, signal_id: str) -> SignalRecord:
        """Retrieve a signal or raise an error if it does not exist."""

        signal = self.get_signal(signal_id)

        if signal is None:
            raise KeyError(f"Signal not found: {signal_id}")

        return signal

    def list_signals(
        self,
        status: str | None = None,
        symbol: str | None = None,
        market: str | None = None,
        strategy_id: str | None = None,
        limit: int | None = None,
    ) -> tuple[SignalRecord, ...]:
        """Return signals matching the supplied filters."""

        if limit is not None and limit < 1:
            raise ValueError("Limit must be at least 1.")

        with self._lock:
            signals = list(self._signals.values())

        if status is not None:
            signals = [
                signal for signal in signals
                if signal.status == status
            ]

        if symbol is not None:
            signals = [
                signal for signal in signals
                if signal.symbol == symbol
            ]

        if market is not None:
            signals = [
                signal for signal in signals
                if signal.market == market
            ]

        if strategy_id is not None:
            signals = [
                signal for signal in signals
                if signal.strategy_id == strategy_id
            ]

        signals.sort(
            key=lambda signal: signal.generated_at,
            reverse=True,
        )

        if limit is not None:
            signals = signals[:limit]

        return tuple(signals)

    def get_collection(
        self,
        status: str | None = None,
        symbol: str | None = None,
        market: str | None = None,
        strategy_id: str | None = None,
        limit: int | None = None,
    ) -> SignalCollection:
        """Return filtered signals as a SignalCollection."""

        return SignalCollection(
            signals=self.list_signals(
                status=status,
                symbol=symbol,
                market=market,
                strategy_id=strategy_id,
                limit=limit,
            )
        )

    def get_signal_events(
        self,
        signal_id: str | None = None,
    ) -> tuple[SignalEvent, ...]:
        """Return immutable audit events, optionally for one signal."""

        with self._lock:
            events = tuple(self._events)

        if signal_id is not None:
            if not signal_id.strip():
                raise ValueError("Signal ID cannot be empty.")

            events = tuple(
                event
                for event in events
                if event.signal_id == signal_id
            )

        return events

    def get_signal_count(self) -> int:
        """Return the total number of stored signals."""

        with self._lock:
            return len(self._signals)

    def get_active_signal_count(self) -> int:
        """Return the number of currently active stored signals."""

        with self._lock:
            return sum(
                signal.status == "ACTIVE"
                for signal in self._signals.values()
            )

    def get_event_count(self) -> int:
        """Return the total number of stored audit events."""

        with self._lock:
            return len(self._events)
