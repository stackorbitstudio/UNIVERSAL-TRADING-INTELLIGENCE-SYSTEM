
"""Unit tests for UTIS signal management and lifecycle."""

import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.signals.lifecycle import SignalLifecycle
from app.signals.manager import SignalManager
from app.signals.models import SignalRecord


class SignalManagementTests(unittest.TestCase):
    """Tests for signal storage, filtering, and lifecycle transitions."""

    def setUp(self) -> None:
        self.now = datetime(2025, 1, 1, tzinfo=timezone.utc)
        self.current_time = self.now

        self.manager = SignalManager(
            default_expiry=timedelta(hours=24),
            clock=lambda: self.current_time,
        )
        self.lifecycle = SignalLifecycle(self.manager)

    def make_signal(
        self,
        signal_id: str = "signal-001",
        expires_in_hours: int = 24,
    ) -> SignalRecord:
        """Create a valid informational WAIT signal."""

        return SignalRecord(
            signal_id=signal_id,
            strategy_id="test-strategy",
            instrument_id="BTC-USD",
            symbol="BTC/USD",
            market="crypto",
            timeframe="1h",
            direction="WAIT",
            reason="Waiting for market confirmation.",
            confidence=Decimal("0.75"),
            generated_at=self.now,
            expires_at=self.now + timedelta(
                hours=expires_in_hours
            ),
        )

    def test_register_and_retrieve_signal(self) -> None:
        signal = self.manager.register_signal(
            self.make_signal()
        )

        retrieved = self.manager.get_signal(signal.signal_id)

        self.assertEqual(retrieved, signal)
        self.assertEqual(self.manager.get_signal_count(), 1)
        self.assertEqual(self.manager.get_active_signal_count(), 1)

    def test_duplicate_signal_registration_is_rejected(self) -> None:
        signal = self.make_signal()

        self.manager.register_signal(signal)

        with self.assertRaises(ValueError):
            self.manager.register_signal(signal)

    def test_registering_expired_signal_is_rejected(self) -> None:
        signal = self.make_signal(expires_in_hours=1)

        self.current_time = self.now + timedelta(hours=2)

        with self.assertRaises(ValueError):
            self.manager.register_signal(signal)

    def test_signal_filtering_by_status_and_symbol(self) -> None:
        first = self.make_signal("signal-001")
        second = self.make_signal("signal-002")

        self.manager.register_signal(first)
        self.manager.register_signal(second)

        active = self.manager.list_signals(status="ACTIVE")
        matching_symbol = self.manager.list_signals(
            symbol="BTC/USD"
        )

        self.assertEqual(len(active), 2)
        self.assertEqual(len(matching_symbol), 2)

    def test_close_signal_records_lifecycle_event(self) -> None:
        signal = self.manager.register_signal(
            self.make_signal()
        )

        closed = self.lifecycle.close_signal(
            signal.signal_id,
            reason="Test signal completed.",
        )

        self.assertEqual(closed.status, "CLOSED")
        self.assertIsNotNone(closed.resolved_at)
        self.assertFalse(
            self.lifecycle.is_active(signal.signal_id)
        )

        events = self.manager.get_signal_events(
            signal.signal_id
        )

        self.assertEqual(len(events), 2)
        self.assertEqual(events[-1].event_type, "CLOSED")

    def test_signal_cannot_expire_before_expiry_time(self) -> None:
        signal = self.manager.register_signal(
            self.make_signal()
        )

        with self.assertRaises(ValueError):
            self.lifecycle.expire_signal(signal.signal_id)

        self.assertTrue(
            self.lifecycle.is_active(signal.signal_id)
        )

    def test_expire_due_signals(self) -> None:
        first = self.manager.register_signal(
            self.make_signal("signal-001", expires_in_hours=1)
        )
        second = self.manager.register_signal(
            self.make_signal("signal-002", expires_in_hours=5)
        )

        self.current_time = self.now + timedelta(hours=2)

        expired = self.lifecycle.expire_due_signals()

        self.assertEqual(len(expired), 1)
        self.assertEqual(expired[0].signal_id, first.signal_id)
        self.assertEqual(
            self.lifecycle.get_signal_status(first.signal_id),
            "EXPIRED",
        )
        self.assertTrue(
            self.lifecycle.is_active(second.signal_id)
        )

    def test_invalidation_requires_a_reason(self) -> None:
        signal = self.manager.register_signal(
            self.make_signal()
        )

        with self.assertRaises(ValueError):
            self.lifecycle.invalidate_signal(
                signal.signal_id,
                reason=" ",
            )

        invalidated = self.lifecycle.invalidate_signal(
            signal.signal_id,
            reason="Market conditions changed.",
        )

        self.assertEqual(invalidated.status, "INVALIDATED")
        self.assertEqual(
            invalidated.resolution_reason,
            "Market conditions changed.",
        )

    def test_resolved_signal_cannot_be_closed_again(self) -> None:
        signal = self.manager.register_signal(
            self.make_signal()
        )

        self.lifecycle.close_signal(signal.signal_id)

        with self.assertRaises(ValueError):
            self.lifecycle.close_signal(signal.signal_id)

    def test_unknown_signal_raises_key_error(self) -> None:
        with self.assertRaises(KeyError):
            self.lifecycle.get_signal_status("unknown-signal")


if __name__ == "__main__":
    unittest.main()
    
    
