
from decimal import Decimal

import pytest

from app.strategies.base import BaseStrategy
from app.strategies.engine import StrategyEngine
from app.strategies.models import StrategyConfig, StrategySignal
from app.strategies.registry import (
    build_strategy_registry,
    get_strategy,
)


EXPECTED_STRATEGY_IDS = {
    "trend_following",
    "momentum",
    "price_action",
    "mean_reversion",
    "market_structure",
    "liquidity",
    "volume",
    "quantitative",
}


def sample_candles(count=120):
    """Create deterministic candles for strategy tests."""
    candles = []

    for index in range(count):
        close = 100.0 + (index * 0.1)

        candles.append(
            {
                "open": close - 0.05,
                "high": close + 0.2,
                "low": close - 0.2,
                "close": close,
                "volume": 1000.0 + index,
            }
        )

    return candles


def test_registry_contains_all_strategies():
    registry = build_strategy_registry()

    assert set(registry.keys()) == EXPECTED_STRATEGY_IDS
    assert len(registry) == 8


def test_registered_strategies_inherit_base_strategy():
    registry = build_strategy_registry()

    for strategy in registry.values():
        assert isinstance(strategy, BaseStrategy)


def test_strategy_ids_are_unique():
    registry = build_strategy_registry()

    strategy_ids = [
        strategy.strategy_id
        for strategy in registry.values()
    ]

    assert len(strategy_ids) == len(set(strategy_ids))


def test_get_strategy_returns_registered_strategy():
    strategy = get_strategy("momentum")

    assert isinstance(strategy, BaseStrategy)
    assert strategy.strategy_id == "momentum"


def test_get_strategy_rejects_unknown_id():
    with pytest.raises(KeyError):
        get_strategy("unknown_strategy")


def test_engine_registers_eight_strategies():
    engine = StrategyEngine()

    assert engine.get_strategy_count() == 8
    assert set(engine.get_registered_strategies()) == (
        EXPECTED_STRATEGY_IDS
    )


def test_engine_evaluates_all_strategies():
    engine = StrategyEngine()

    results = engine.evaluate(
        candles=sample_candles(),
        symbol="BTCUSDT",
        market="crypto",
        timeframe="1h",
    )

    assert len(results) == 8

    for signal in results:
        assert isinstance(signal, StrategySignal)
        assert signal.symbol == "BTCUSDT"
        assert signal.market == "crypto"
        assert signal.timeframe == "1h"
        assert signal.direction in {
            "BUY",
            "SELL",
            "WAIT",
            "NO_TRADE",
        }
        assert isinstance(signal.confidence, Decimal)


def test_engine_rejects_empty_candles():
    engine = StrategyEngine()

    with pytest.raises(ValueError):
        engine.evaluate(
            candles=[],
            symbol="BTCUSDT",
            market="crypto",
            timeframe="1h",
        )


def test_engine_rejects_missing_market_information():
    engine = StrategyEngine()

    with pytest.raises(ValueError):
        engine.evaluate(
            candles=sample_candles(),
            symbol="",
            market="crypto",
            timeframe="1h",
        )


def test_engine_rejects_invalid_strategy_config():
    engine = StrategyEngine()

    with pytest.raises(TypeError):
        engine.evaluate(
            candles=sample_candles(),
            symbol="BTCUSDT",
            market="crypto",
            timeframe="1h",
            configs={
                "momentum": "invalid_config",
            },
        )


def test_engine_accepts_strategy_config():
    engine = StrategyEngine()

    results = engine.evaluate(
        candles=sample_candles(),
        symbol="BTCUSDT",
        market="crypto",
        timeframe="1h",
        configs={
            "momentum": StrategyConfig(
                lookback=20,
                reward_risk=Decimal("2"),
                min_confidence=Decimal("0.55"),
            )
        },
    )

    assert len(results) == 8


def test_strategies_return_wait_when_history_is_insufficient():
    engine = StrategyEngine()

    results = engine.evaluate(
        candles=sample_candles(count=1),
        symbol="BTCUSDT",
        market="crypto",
        timeframe="1h",
    )

    assert len(results) == 8

    for signal in results:
        assert signal.direction == "WAIT"
