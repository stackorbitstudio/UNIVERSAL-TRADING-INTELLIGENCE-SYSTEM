
"""Unit tests for UTIS signal management and lifecycle."""

import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.analysis.models import AnalysisInput
from app.signals.lifecycle import SignalLifecycle
from app.signals.manager import SignalManager
from app.signals.models import SignalRecord
from app.strategies.models import StrategySignal


D = Decimal


class SignalManagementTests(unittest.TestCase):
    """Tests for informational signal storage and lifecycle."""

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
        generated_at: datetime | None = None,
        symbol: str = "BTC/USD",
        market: str = "crypto",
        strategy_id: str = "test-strategy",
    ) -> SignalRecord:
        """Create a valid informational WAIT signal."""

        generated = generated_at or self.now

        return SignalRecord(
            signal_id=signal_id,
            strategy_id=strategy_id,
            instrument_id="BTC-USD",
            symbol=symbol,
            market=market,
            timeframe="1h",
            direction="WAIT",
            reason="Waiting for market confirmation.",
            confidence=D("0.75"),
            generated_at=generated,
            expires_at=generated + timedelta(
                hours=expires_in_hours
            ),
        )

    def make_analysis_input(self) -> AnalysisInput:
        """Create valid analysis context for signal generation."""

        from app.analysis.models import OHLCV

        return AnalysisInput(
            instrument_id="BTC-USD",
            symbol="BTC/USD",
            market="crypto",
            timeframe="1h",
            candles=(
                OHLCV(
                    timestamp=self.now,
                    open=D("100"),
                    high=D("105"),
                    low=D("95"),
                    close=D("102"),
                    volume=D("1000"),
                ),
            ),
        )

    def make_strategy_signal(
        self,
        direction: str = "BUY",
    ) -> StrategySignal:
        """Create a deterministic strategy output."""

        return StrategySignal(
            strategy_id="test-strategy",
            symbol="BTC/USD",
            market="crypto",
            timeframe="1h",
            direction=direction,
            reason="Test strategy signal.",
            confidence=D("0.80"),
            entry=D("100") if direction in ("BUY", "SELL") else None,
            stop_loss=(
                D("90") if direction == "BUY"
                else D("110") if direction == "SELL"
                else None
            ),
            take_profit=(
                D("120") if direction == "BUY"
                else D("90") if direction == "SELL"
                else None
            ),
            metadata={"source": "unit-test"},
        )

    def test_register_and_retrieve_signal(self) -> None:
        signal = self.manager.register_signal(
            self.make_signal()
        )

        retrieved = self.manager.get_signal(signal.signal_id)

        self.assertEqual(retrieved, signal)
        self.assertEqual(self.manager.get_signal_count(), 1)
        self.assertEqual(self.manager.get_active_signal_count(), 1)

    def test_create_signal_from_strategy_output(self) -> None:
        signal = self.manager.create_signal(
            self.make_strategy_signal(),
            self.make_analysis_input(),
        )

        self.assertTrue(signal.signal_id)
        self.assertEqual(signal.direction, "BUY")
        self.assertEqual(signal.entry_price, D("100"))
        self.assertEqual(signal.stop_loss, D("90"))
        self.assertEqual(signal.take_profit, D("120"))
        self.assertEqual(signal.confidence, D("0.80"))
        self.assertEqual(signal.status, "ACTIVE")
        self.assertEqual(signal.metadata["source"], "unit-test")
        self.assertEqual(self.manager.get_signal_count(), 1)

    def test_create_wait_signal_without_trade_levels(self) -> None:
        signal = self.manager.create_signal(
            self.make_strategy_signal("WAIT"),
            self.make_analysis_input(),
        )

        self.assertEqual(signal.direction, "WAIT")
        self.assertIsNone(signal.entry_price)
        self.assertIsNone(signal.stop_loss)
        self.assertIsNone(signal.take_profit)

    def test_create_sell_signal_preserves_trade_levels(self) -> None:
        signal = self.manager.create_signal(
            self.make_strategy_signal("SELL"),
            self.make_analysis_input(),
        )

        self.assertEqual(signal.direction, "SELL")
        self.assertEqual(signal.entry_price, D("100"))
        self.assertEqual(signal.stop_loss, D("110"))
        self.assertEqual(signal.take_profit, D("90"))

    def test_created_signal_uses_default_expiry(self) -> None:
        signal = self.manager.create_signal(
            self.make_strategy_signal(),
            self.make_analysis_input(),
        )

        self.assertEqual(
            signal.expires_at,
            self.now + timedelta(hours=24),
        )

    def test_create_signal_records_creation_event(self) -> None:
        signal = self.manager.create_signal(
            self.make_strategy_signal(),
            self.make_analysis_input(),
        )

        events = self.manager.get_signal_events(
            signal.signal_id
        )

        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].event_type, "CREATED")
        self.assertEqual(events[0].new_status, "ACTIVE")
        self.assertIsNone(events[0].previous_status)

    def test_create_signal_rejects_mismatched_instrument_context(self):
        strategy_signal = self.make_strategy_signal()
        strategy_signal.symbol = "ETH/USD"

        with self.assertRaises(ValueError):
            self.manager.create_signal(
                strategy_signal,
                self.make_analysis_input(),
            )

        self.assertEqual(self.manager.get_signal_count(), 0)

    def test_create_signal_rejects_unsupported_direction(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.create_signal(
                self.make_strategy_signal("HOLD"),
                self.make_analysis_input(),
            )

        self.assertEqual(self.manager.get_signal_count(), 0)

    def test_create_signal_rejects_wrong_strategy_signal_type(self) -> None:
        with self.assertRaises(TypeError):
            self.manager.create_signal(
                object(),
                self.make_analysis_input(),
            )

    def test_create_signal_rejects_wrong_analysis_input_type(self) -> None:
        with self.assertRaises(TypeError):
            self.manager.create_signal(
                self.make_strategy_signal(),
                object(),
            )

    def test_duplicate_signal_registration_is_rejected(self) -> None:
        signal = self.make_signal()

        self.manager.register_signal(signal)

        with self.assertRaises(ValueError):
            self.manager.register_signal(signal)

        self.assertEqual(self.manager.get_signal_count(), 1)
        self.assertEqual(self.manager.get_event_count(), 1)

    def test_registering_expired_signal_is_rejected(self) -> None:
        signal = self.make_signal(expires_in_hours=1)

        self.current_time = self.now + timedelta(hours=2)

        with self.assertRaises(ValueError):
            self.manager.register_signal(signal)

        self.assertEqual(self.manager.get_signal_count(), 0)

    def test_registering_resolved_signal_is_rejected(self) -> None:
        signal = self.make_signal()

        from dataclasses import replace

        resolved = replace(
            signal,
            status="CLOSED",
            resolved_at=self.now,
        )

        with self.assertRaises(ValueError):
            self.manager.register_signal(resolved)

    def test_registering_wrong_record_type_is_rejected(self) -> None:
        with self.assertRaises(TypeError):
            self.manager.register_signal(object())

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

    def test_signal_filtering_by_market_and_strategy(self) -> None:
        self.manager.register_signal(
            self.make_signal("signal-001")
        )
        self.manager.register_signal(
            self.make_signal(
                "signal-002",
                market="forex",
                symbol="EUR/USD",
            )
        )

        forex = self.manager.list_signals(market="forex")
        strategy = self.manager.list_signals(
            strategy_id="test-strategy"
        )

        self.assertEqual(len(forex), 1)
        self.assertEqual(forex[0].symbol, "EUR/USD")
        self.assertEqual(len(strategy), 2)

    def test_signal_results_are_sorted_newest_first(self) -> None:
        older = self.make_signal(
            "signal-older",
            generated_at=self.now,
        )
        newer = self.make_signal(
            "signal-newer",
            generated_at=self.now + timedelta(hours=1),
        )

        self.manager.register_signal(older)
        self.manager.register_signal(newer)

        signals = self.manager.list_signals()

        self.assertEqual(
            [signal.signal_id for signal in signals],
            ["signal-newer", "signal-older"],
        )

    def test_signal_filter_limit(self) -> None:
        self.manager.register_signal(
            self.make_signal("signal-001")
        )
        self.manager.register_signal(
            self.make_signal("signal-002")
        )

        signals = self.manager.list_signals(limit=1)

        self.assertEqual(len(signals), 1)

    def test_invalid_signal_filter_limit_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.list_signals(limit=0)

    def test_collection_returns_filtered_signals(self) -> None:
        self.manager.register_signal(
            self.make_signal("signal-001")
        )
        self.manager.register_signal(
            self.make_signal("signal-002")
        )

        collection = self.manager.get_collection(
            symbol="BTC/USD"
        )

        self.assertEqual(collection.total_signals, 2)
        self.assertEqual(len(collection.active_signals), 2)
        self.assertEqual(len(collection.resolved_signals), 0)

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
        self.assertEqual(events[-1].previous_status, "ACTIVE")
        self.assertEqual(events[-1].new_status, "CLOSED")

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

    def test_unknown_signal_returns_none_from_get_signal(self) -> None:
        self.assertIsNone(
            self.manager.get_signal("unknown-signal")
        )

    def test_unknown_signal_raises_key_error_when_required(self) -> None:
        with self.assertRaises(KeyError):
            self.manager.require_signal("unknown-signal")

    def test_unknown_signal_raises_key_error_in_lifecycle(self) -> None:
        with self.assertRaises(KeyError):
            self.lifecycle.get_signal_status("unknown-signal")

    def test_empty_signal_id_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.get_signal(" ")

    def test_empty_event_filter_id_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.get_signal_events(" ")

    def test_invalid_default_expiry_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            SignalManager(
                default_expiry=timedelta(seconds=0),
                clock=lambda: self.now,
            )

     def test_naive_clock_datetime_is_rejected(self) -> None:
        manager = SignalManager(
            clock=lambda: datetime(2025, 1, 1)
        )

        with self.assertRaises(ValueError):
            manager.register_signal(self.make_signal())

    def test_expiry_must_be_in_the_future_when_creating_signal(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.create_signal(
                self.make_strategy_signal(),
                self.make_analysis_input(),
                expires_at=self.now,
            )

    def test_expiry_must_be_timezone_aware_when_creating_signal(self):
        with self.assertRaises(ValueError):
            self.manager.create_signal(
                self.make_strategy_signal(),
                self.make_analysis_input(),
                expires_at=datetime(2025, 1, 2),
            )

    def test_close_signal_updates_active_signal_count(self) -> None:
        signal = self.manager.register_signal(
            self.make_signal()
        )

        self.assertEqual(self.manager.get_active_signal_count(), 1)

        self.lifecycle.close_signal(signal.signal_id)

        self.assertEqual(self.manager.get_active_signal_count(), 0)
        self.assertEqual(self.manager.get_signal_count(), 1)

    def test_signal_event_count_tracks_lifecycle_changes(self) -> None:
        signal = self.manager.register_signal(
            self.make_signal()
        )

        self.assertEqual(self.manager.get_event_count(), 1)

        self.lifecycle.close_signal(signal.signal_id)

        self.assertEqual(self.manager.get_event_count(), 2)


if __name__ == "__main__":
    unittest.main()
        
