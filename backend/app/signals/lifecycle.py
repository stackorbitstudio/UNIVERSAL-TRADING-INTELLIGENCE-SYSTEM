
"""Signal lifecycle management for UTIS.

Handles closing, expiring, and invalidating informational signals.
This module never executes live trades or submits exchange orders.
"""

from dataclasses import replace
from datetime import datetime
from threading import RLock

from app.signals.manager import SignalManager
from app.signals.models import SignalEvent, SignalRecord


class SignalLifecycle:
    """Manage valid lifecycle transitions for stored trading signals.

    Only ACTIVE signals can transition to a resolved state.
    All transitions are recorded as immutable audit events.
    """

    def __init__(self, manager: SignalManager) -> None:
        if not isinstance(manager, SignalManager):
            raise TypeError("manager must be a SignalManager instance.")

        self.manager = manager
        self._lock = RLock()

    def _transition(
        self,
        signal_id: str,
        new_status: str,
        event_type: str,
        reason: str | None = None,
        require_expired: bool = False,
    ) -> SignalRecord:
        """Apply one atomic lifecycle transition."""

        if not isinstance(signal_id, str) or not signal_id.strip():
            raise ValueError("Signal ID cannot be empty.")

        allowed_transitions = {
            "CLOSED": "CLOSED",
            "EXPIRED": "EXPIRED",
            "INVALIDATED": "INVALIDATED",
        }

        if allowed_transitions.get(event_type) != new_status:
            raise ValueError("Unsupported lifecycle transition.")

        if event_type == "INVALIDATED":
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(
                    "Invalidation requires a non-empty reason."
                )

        with self._lock, self.manager._lock:
            signal = self.manager._signals.get(signal_id)

            if signal is None:
                raise KeyError(f"Signal not found: {signal_id}")

            if signal.status != "ACTIVE":
                raise ValueError(
                    f"Only ACTIVE signals can transition. "
                    f"Current status: {signal.status}"
                )

            now = self.manager._now()

            if now < signal.generated_at:
                raise ValueError(
                    "Lifecycle time cannot precede signal generation."
                )

            if require_expired and now < signal.expires_at:
                raise ValueError(
                    "Signal cannot expire before its expiry time."
                )

            updated_signal = replace(
                signal,
                status=new_status,
                updated_at=now,
                resolved_at=now,
                resolution_reason=reason,
            )

            event = SignalEvent(
                event_id=self.manager._create_event(
                    signal_id=signal.signal_id,
                    event_type=event_type,
                    occurred_at=now,
                    new_status=new_status,
                    reason=reason,
                ).event_id,
                signal_id=signal.signal_id,
                event_type=event_type,
                occurred_at=now,
                previous_status="ACTIVE",
                new_status=new_status,
                reason=reason,
            )

            self.manager._signals[signal_id] = updated_signal
            self.manager._events.append(event)

            return updated_signal

    def close_signal(
        self,
        signal_id: str,
        reason: str | None = None,
    ) -> SignalRecord:
        """Mark an active signal as CLOSED."""

        return self._transition(
            signal_id=signal_id,
            new_status="CLOSED",
            event_type="CLOSED",
            reason=reason,
        )

    def expire_signal(self, signal_id: str) -> SignalRecord:
        """Mark a signal EXPIRED after its expiry timestamp."""

        return self._transition(
            signal_id=signal_id,
            new_status="EXPIRED",
            event_type="EXPIRED",
            reason="Signal expiry time reached.",
            require_expired=True,
        )

    def invalidate_signal(
        self,
        signal_id: str,
        reason: str,
    ) -> SignalRecord:
        """Invalidate an active signal with a mandatory reason."""

        return self._transition(
            signal_id=signal_id,
            new_status="INVALIDATED",
            event_type="INVALIDATED",
            reason=reason,
        )

    def expire_due_signals(self) -> tuple[SignalRecord, ...]:
        """Expire every active signal whose expiry time has passed."""

        now = self.manager._now()

        with self.manager._lock:
            due_signal_ids = tuple(
                signal.signal_id
                for signal in self.manager._signals.values()
                if (
                    signal.status == "ACTIVE"
                    and signal.expires_at <= now
                )
            )

        expired: list[SignalRecord] = []

        for signal_id in due_signal_ids:
            try:
                expired.append(self.expire_signal(signal_id))
            except ValueError:
                # Another lifecycle operation may have resolved it.
                continue

        return tuple(expired)

    def get_signal_status(self, signal_id: str) -> str:
        """Return the current status of a stored signal."""

        signal = self.manager.require_signal(signal_id)
        return signal.status

    def is_active(self, signal_id: str) -> bool:
        """Return whether a stored signal is currently ACTIVE."""

        return self.get_signal_status(signal_id) == "ACTIVE"
