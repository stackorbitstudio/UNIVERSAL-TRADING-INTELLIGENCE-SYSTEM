
from decimal import Decimal

import pytest

from app.strategies.liquidity import LiquidityStrategy
from app.strategies.market_structure import MarketStructureStrategy
from app.strategies.mean_reversion import MeanReversionStrategy
from app.strategies.models import StrategyConfig, StrategySignal
from app.strategies.momentum import MomentumStrategy
from app.strategies.price_action import PriceActionStrategy
from app.strategies.quantitative import QuantitativeStrategy
from app.strategies.trend_following import TrendFollowingStrategy
from app.strategies.volume import VolumeStrategy


def make_candle(close, open_price=None, volume=100.0):
    """Create a deterministic candle for strategy tests."""
    if open_price is None:
        open_price = close

    return {
        "open": float(open_price),
        "high": float(max(open_price, close) + 1),
        "low": float(min(open_price, close) - 1),
        "close": float(close),
        "volume": float(volume),
    }


def make_candles(closes, volumes=None):
    """Build candles from closing prices and optional volumes."""
    if volumes is None:
        volumes = [100.0] * len(closes)

    return [
        make_candle(close, volume=volume)
        for close, volume in zip(closes, volumes)
    ]


def assert_signal_contract(signal, strategy_id, direction):
    """Validate the common UTIS strategy signal contract."""
    assert isinstance(signal, StrategySignal)
    assert signal.strategy_id == strategy_id
    assert signal.symbol == "BTCUSDT"
    assert signal.market == "crypto"
    assert signal.timeframe == "1h"
    assert signal.direction == direction
    assert signal.direction in {
        "BUY",
        "SELL",
        "WAIT",
        "NO_TRADE",
    }
    assert isinstance(signal.reason, str)
    assert signal.reason.strip()
    assert isinstance(signal.confidence, Decimal)
    assert isinstance(signal.metadata, dict)


def evaluate(strategy, candles, config=None):
    """Run a strategy using consistent market information."""
    return strategy.evaluate(
        candles=candles,
        symbol="BTCUSDT",
        market="crypto",
        timeframe="1h",
        config=config,
    )


# ==========================================================
# TREND FOLLOWING
# ==========================================================

@pytest.mark.parametrize(
    ("closes", "expected_direction"),
    [
        ([100, 100, 110, 110], "BUY"),
        ([110, 110, 100, 100], "SELL"),
        ([100, 100, 100, 100], "WAIT"),
    ],
)
def test_trend_following_direction(closes, expected_direction):
    strategy = TrendFollowingStrategy()
    config = StrategyConfig(lookback=2)

    signal = evaluate(
        strategy,
        make_candles(closes),
        config,
    )

    assert_signal_contract(
        signal,
        "trend_following",
        expected_direction,
    )


def test_trend_following_waits_for_sufficient_history():
    signal = evaluate(
        TrendFollowingStrategy(),
        make_candles([100, 101, 102]),
        StrategyConfig(lookback=2),
    )

    assert_signal_contract(signal, "trend_following", "WAIT")


# ==========================================================
# MOMENTUM
# ==========================================================

@pytest.mark.parametrize(
    ("closes", "expected_direction"),
    [
        ([100, 100, 101], "BUY"),
        ([100, 100, 99], "SELL"),
        ([100, 100, 100], "WAIT"),
        ([0, 1, 2], "NO_TRADE"),
    ],
)
def test_momentum_direction(closes, expected_direction):
    signal = evaluate(
        MomentumStrategy(),
        make_candles(closes),
    )

    assert_signal_contract(
        signal,
        "momentum",
        expected_direction,
    )


def test_momentum_waits_for_sufficient_history():
    signal = evaluate(
        MomentumStrategy(),
        make_candles([100, 101]),
    )

    assert_signal_contract(signal, "momentum", "WAIT")


# ==========================================================
# PRICE ACTION
# ==========================================================

@pytest.mark.parametrize(
    ("current_open", "current_close", "expected_direction"),
    [
        (11, 13, "BUY"),
        (9, 7, "SELL"),
        (10, 10, "WAIT"),
    ],
)
def test_price_action_direction(
    current_open,
    current_close,
    expected_direction,
):
    previous = {
        "open": 9.0,
        "high": 10.0,
        "low": 8.0,
        "close": 9.0,
        "volume": 100.0,
    }

    current = {
        "open": float(current_open),
        "high": float(max(current_open, current_close) + 1),
        "low": float(min(current_open, current_close) - 1),
        "close": float(current_close),
        "volume": 100.0,
    }

    signal = evaluate(
        PriceActionStrategy(),
        [previous, current],
    )

    assert_signal_contract(
        signal,
        "price_action",
        expected_direction,
    )


def test_price_action_returns_no_trade_for_invalid_candle():
    candles = [
        make_candle(100),
        {
            "open": "invalid",
            "high": 105,
            "low": 95,
            "close": 101,
            "volume": 100,
        },
    ]

    signal = evaluate(PriceActionStrategy(), candles)

    assert_signal_contract(signal, "price_action", "NO_TRADE")


def test_price_action_waits_for_sufficient_history():
    signal = evaluate(
        PriceActionStrategy(),
        [make_candle(100)],
    )

    assert_signal_contract(signal, "price_action", "WAIT")


# ==========================================================
# MEAN REVERSION
# ==========================================================

@pytest.mark.parametrize(
    ("closes", "expected_direction"),
    [
        ([100, 100, 110], "SELL"),
        ([100, 100, 90], "BUY"),
        ([100, 100, 100], "WAIT"),
        ([0, 0, 0], "NO_TRADE"),
    ],
)
def test_mean_reversion_direction(closes, expected_direction):
    signal = evaluate(
        MeanReversionStrategy(),
        make_candles(closes),
        StrategyConfig(lookback=3),
    )

    assert_signal_contract(
        signal,
        "mean_reversion",
        expected_direction,
    )


def test_mean_reversion_waits_for_sufficient_history():
    signal = evaluate(
        MeanReversionStrategy(),
        make_candles([100, 101]),
        StrategyConfig(lookback=3),
    )

    assert_signal_contract(signal, "mean_reversion", "WAIT")


# ==========================================================
# MARKET STRUCTURE
# ==========================================================


def test_market_structure_detects_bullish_structure():
    candles = [
        {
            "open": 7.0,
            "high": 10.0,
            "low": 5.0,
            "close": 8.0,
            "volume": 100.0,
        }
        for _ in range(4)
    ]

    candles.append({
        "open": 10.0,
        "high": 12.0,
        "low": 7.0,
        "close": 11.0,
        "volume": 100.0,
    })

    signal = evaluate(MarketStructureStrategy(), candles)

    assert_signal_contract(signal, "market_structure", "BUY")
            


def test_market_structure_detects_bearish_structure():
    candles = [
        make_candle(8),
        make_candle(8),
        make_candle(8),
        make_candle(8),
        {
            "open": 6.0,
            "high": 8.0,
            "low": 3.0,
            "close": 4.0,
            "volume": 100.0,
        },
    ]

    signal = evaluate(MarketStructureStrategy(), candles)

    assert_signal_contract(signal, "market_structure", "SELL")


def test_market_structure_waits_without_clear_direction():
    candles = [
        {
            "open": 8.0,
            "high": 10.0,
            "low": 5.0,
            "close": 8.0,
            "volume": 100.0,
        }
        for _ in range(5)
    ]

    signal = evaluate(MarketStructureStrategy(), candles)

    assert_signal_contract(signal, "market_structure", "WAIT")


def test_market_structure_returns_no_trade_for_invalid_data():
    candles = [make_candle(100) for _ in range(4)]
    candles.append({
        "open": 100,
        "high": "invalid",
        "low": 95,
        "close": 98,
        "volume": 100,
    })

    signal = evaluate(MarketStructureStrategy(), candles)

    assert_signal_contract(
        signal,
        "market_structure",
        "NO_TRADE",
    )


# ==========================================================
# LIQUIDITY
# ==========================================================

def liquidity_candles(
    current_high,
    current_low,
    current_close,
):
    candles = [
        {
            "open": 8.0,
            "high": 10.0,
            "low": 5.0,
            "close": 8.0,
            "volume": 100.0,
        }
        for _ in range(5)
    ]

    candles.append({
        "open": float(current_close),
        "high": float(current_high),
        "low": float(current_low),
        "close": float(current_close),
        "volume": 100.0,
    })

    return candles


@pytest.mark.parametrize(
    (
        "current_high",
        "current_low",
        "current_close",
        "expected_direction",
    ),
    [
        (11, 6, 9, "SELL"),
        (9, 4, 6, "BUY"),
        (9, 6, 8, "WAIT"),
    ],
)
def test_liquidity_direction(
    current_high,
    current_low,
    current_close,
    expected_direction,
):
    signal = evaluate(
        LiquidityStrategy(),
        liquidity_candles(
            current_high,
            current_low,
            current_close,
        ),
    )

    assert_signal_contract(
        signal,
        "liquidity",
        expected_direction,
    )


def test_liquidity_returns_no_trade_for_invalid_data():
    candles = liquidity_candles(9, 6, 8)
    candles[-1]["high"] = "invalid"

    signal = evaluate(LiquidityStrategy(), candles)

    assert_signal_contract(signal, "liquidity", "NO_TRADE")


def test_liquidity_waits_for_sufficient_history():
    signal = evaluate(
        LiquidityStrategy(),
        make_candles([100, 101, 102, 103, 104]),
    )

    assert_signal_contract(signal, "liquidity", "WAIT")


# ==========================================================
# VOLUME
# ==========================================================

@pytest.mark.parametrize(
    ("closes", "volumes", "expected_direction"),
    [
        (
            [100, 101, 102, 103],
            [100, 100, 100, 200],
            "BUY",
        ),
        (
            [103, 102, 101, 100],
            [100, 100, 100, 200],
            "SELL",
        ),
        (
            [100, 101, 102, 103],
            [100, 100, 100, 100],
            "WAIT",
        ),
        (
            [100, 101, 102, 103],
            [100, 100, 100, -10],
            "NO_TRADE",
        ),
    ],
)
def test_volume_direction(closes, volumes, expected_direction):
    signal = evaluate(
        VolumeStrategy(),
        make_candles(closes, volumes),
    )

    assert_signal_contract(signal, "volume", expected_direction)


def test_volume_waits_for_sufficient_history():
    signal = evaluate(
        VolumeStrategy(),
        make_candles([100, 101, 102]),
    )

    assert_signal_contract(signal, "volume", "WAIT")


# ==========================================================
# QUANTITATIVE
# ==========================================================

@pytest.mark.parametrize(
    ("closes", "expected_direction"),
    [
        ([100, 100, 100, 100, 150], "BUY"),
        ([100, 100, 100, 100, 50], "SELL"),
        ([100, 101, 102, 103, 104], "WAIT"),
        ([100, 0, 1, 2, 3], "NO_TRADE"),
    ],
)
def test_quantitative_direction(closes, expected_direction):
    signal = evaluate(
        QuantitativeStrategy(),
        make_candles(closes),
        StrategyConfig(lookback=5),
    )

    assert_signal_contract(
        signal,
        "quantitative",
        expected_direction,
    )


def test_quantitative_waits_for_sufficient_history():
    signal = evaluate(
        QuantitativeStrategy(),
        make_candles([100, 101, 102, 103]),
        StrategyConfig(lookback=5),
    )

    assert_signal_contract(signal, "quantitative", "WAIT")
