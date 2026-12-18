
"""Production safety tests for the UTIS signal-only architecture."""

import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

os.environ.setdefault(
    "UTIS_DATABASE_URL",
    "postgresql://utis_test:utis_test@localhost:5432/utis_test",
)

from app.analysis.models import OHLCV
from app.backtesting.execution import ExecutionFill, simulate_entry
from app.main import app
from app.signals.manager import SignalManager
from app.signals.models import SignalRecord
from app.signals.risk import position_size


# ==========================================================
# 1. LIVE EXECUTION ENDPOINT PROTECTION
# ==========================================================

def test_api_does_not_expose_live_order_execution_endpoints():
    """The public API must not expose live order execution routes."""

    api_paths = [
        path
        for path in app.openapi()["paths"]
        if path.startswith("/api/")
    ]

    assert api_paths, "Expected at least one registered API route."
    assert "/api/v1/health" in api_paths

    forbidden_path_terms = (
        "order",
        "execute",
        "broker",
        "place-trade",
        "live-trade",
    )

    for path in api_paths:
        normalized_path = path.lower()

        assert not any(
            term in normalized_path
            for term in forbidden_path_terms
        ), f"Live execution endpoint detected: {path}"


def test_api_routes_do_not_allow_mutating_http_methods():
    """Public API routes must not expose trade-mutating methods."""

    mutating_methods = {
        "post",
        "put",
        "patch",
        "delete",
    }

    api_paths = {
        path: operations
        for path, operations in app.openapi()["paths"].items()
        if path.startswith("/api/")
    }

    assert api_paths, "Expected at least one registered API route."

    for path, operations in api_paths.items():
        exposed_methods = set(operations).intersection(
            mutating_methods
        )

        assert not exposed_methods, (
            f"Mutating methods are not permitted on {path}: "
            f"{sorted(exposed_methods)}"
        )


# ==========================================================
# 2. SIGNAL-ONLY ARCHITECTURE
# ==========================================================

def make_signal(
    direction: str = "WAIT",
    signal_id: str = "production-safety-001",
) -> SignalRecord:
    """Build a valid informational signal for safety tests."""

    now = datetime.now(timezone.utc)

    levels = {
        "BUY": (
            Decimal("100"),
            Decimal("95"),
            Decimal("110"),
        ),
        "SELL": (
            Decimal("100"),
            Decimal("105"),
            Decimal("90"),
        ),
    }

    entry = None
    stop_loss = None
    take_profit = None

    if direction in levels:
        entry, stop_loss, take_profit = levels[direction]

    return SignalRecord(
        signal_id=signal_id,
        strategy_id="production-safety-test",
        instrument_id="BTC-USD",
        symbol="BTC/USD",
        market="crypto",
        timeframe="1h",
        direction=direction,
        reason="Production safety test signal.",
        confidence=Decimal("0.80"),
        generated_at=now,
        expires_at=now + timedelta(hours=1),
        entry_price=entry,
        stop_loss=stop_loss,
        take_profit=take_profit,
    )


def test_signal_manager_records_information_without_order_execution():
    """Signal management stores informational signals and audit events."""

    manager = SignalManager()
    signal = make_signal()

    registered = manager.register_signal(signal)

    assert registered == signal
    assert manager.get_signal(signal.signal_id) == signal

    events = manager.get_signal_events(signal.signal_id)

    assert len(events) == 1
    assert events[0].event_type == "CREATED"
    assert events[0].new_status == "ACTIVE"

    assert manager.get_signal_count() == 1
    assert manager.get_active_signal_count() == 1


@pytest.mark.parametrize("direction", ["WAIT", "NO_TRADE"])
def test_non_directional_signals_cannot_contain_trade_levels(direction):
    """WAIT and NO_TRADE signals must not contain trade levels."""

    signal = make_signal(direction=direction)

    assert signal.direction == direction
    assert signal.entry_price is None
    assert signal.stop_loss is None
    assert signal.take_profit is None


@pytest.mark.parametrize("direction", ["BUY", "SELL"])
def test_directional_signals_require_valid_trade_levels(direction):
    """BUY and SELL signals must contain valid informational levels."""

    signal = make_signal(direction=direction)

    assert signal.entry_price is not None
    assert signal.stop_loss is not None
    assert signal.take_profit is not None

    assert signal.entry_price > 0
    assert signal.stop_loss > 0
    assert signal.take_profit > 0


def test_directional_signal_without_levels_is_rejected():
    """A directional signal must not omit its required levels."""

    now = datetime.now(timezone.utc)

    with pytest.raises(ValueError):
        SignalRecord(
            signal_id="invalid-production-signal",
            strategy_id="production-safety-test",
            instrument_id="BTC-USD",
            symbol="BTC/USD",
            market="crypto",
            timeframe="1h",
            direction="BUY",
            reason="Invalid signal without levels.",
            confidence=Decimal("0.80"),
            generated_at=now,
            expires_at=now + timedelta(hours=1),
        )


# ==========================================================
# 3. BACKTESTING EXECUTION IS SIMULATION ONLY
# ==========================================================

def test_backtesting_entry_returns_simulated_execution_fill():
    """Historical entry simulation must return a simulation result."""

    timestamp = datetime.now(timezone.utc)

    candle = OHLCV(
        timestamp=timestamp,
        open=Decimal("100"),
        high=Decimal("105"),
        low=Decimal("98"),
        close=Decimal("103"),
        volume=Decimal("10"),
    )

    result = simulate_entry(
        candle,
        direction="BUY",
        use_next_open=True,
    )

    assert isinstance(result, ExecutionFill)
    assert result.timestamp == timestamp
    assert result.price == candle.open
    assert result.direction == "BUY"
    assert result.reason == "ENTRY"


def test_backtesting_simulation_can_use_close_price_explicitly():
    """Close-price simulation must use the supplied historical candle."""

    candle = OHLCV(
        timestamp=datetime.now(timezone.utc),
        open=Decimal("100"),
        high=Decimal("105"),
        low=Decimal("98"),
        close=Decimal("103"),
        volume=Decimal("10"),
    )

    result = simulate_entry(
        candle,
        direction="SELL",
        use_next_open=False,
    )

    assert isinstance(result, ExecutionFill)
    assert result.price == candle.close
    assert result.direction == "SELL"


# ==========================================================
# 4. POSITION SIZE AND CAPITAL PROTECTION
# ==========================================================

def test_position_size_never_exceeds_available_capital():
    """Calculated position notional must remain within capital."""

    capital = Decimal("1000")
    entry = Decimal("100")
    stop_loss = Decimal("90")

    quantity = position_size(
        capital=capital,
        entry=entry,
        stop_loss=stop_loss,
        risk_percent=Decimal("1"),
    )

    assert quantity > 0
    assert quantity * entry <= capital


def test_position_size_respects_two_percent_risk_limit():
    """Position sizing must reject risk above the hard limit."""

    with pytest.raises(ValueError):
        position_size(
            capital=Decimal("1000"),
            entry=Decimal("100"),
            stop_loss=Decimal("90"),
            risk_percent=Decimal("2.01"),
        )


@pytest.mark.parametrize(
    "capital,entry,stop_loss",
    [
        (Decimal("0"), Decimal("100"), Decimal("90")),
        (Decimal("1000"), Decimal("0"), Decimal("90")),
        (Decimal("1000"), Decimal("100"), Decimal("0")),
        (Decimal("1000"), Decimal("100"), Decimal("100")),
    ],
)
def test_position_size_rejects_invalid_capital_or_prices(
    capital,
    entry,
    stop_loss,
):
    """Invalid capital and prices must never produce a position."""

    with pytest.raises(ValueError):
        position_size(
            capital=capital,
            entry=entry,
            stop_loss=stop_loss,
    )
    
