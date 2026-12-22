
import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient


# The application requires a database URL during import.
# Tests below mock database access and do not open a real connection.
os.environ.setdefault(
    "UTIS_DATABASE_URL",
    "postgresql://utis_test:utis_test@localhost:5432/utis_test",
)

from app.api.v1.endpoints import signals as signals_api
from app.main import app
from app.strategies.models import StrategySignal


@pytest.fixture
def client():
    """Create a test client without starting application lifespan."""
    test_client = TestClient(app)
    yield test_client
    test_client.close()


@pytest.fixture
def fake_instrument():
    """Return an active Binance crypto instrument."""
    return SimpleNamespace(
        id=1,
        symbol="BTCUSDT",
        market_type="crypto",
        provider="binance",
        is_active=True,
    )


@pytest.fixture
def fake_db(fake_instrument):
    """Create a mocked SQLAlchemy query for MarketInstrument."""
    db = MagicMock()
    query = db.query.return_value
    filtered_query = query.filter.return_value
    filtered_query.first.return_value = fake_instrument
    return db


@pytest.fixture
def install_db_override(fake_db):
    """Override the endpoint database dependency."""
    app.dependency_overrides[signals_api.get_db] = (
        lambda: fake_db
    )

    yield fake_db

    app.dependency_overrides.pop(
        signals_api.get_db,
        None,
    )


def make_candle(
    open_time,
    close_time,
    close_price="101",
):
    """Build a candle matching the market-data candle interface."""
    return SimpleNamespace(
        open_time=open_time,
        close_time=close_time,
        open_price=Decimal("100"),
        high_price=Decimal("103"),
        low_price=Decimal("99"),
        close_price=Decimal(close_price),
        volume=Decimal("500"),
    )


def make_signal(
    direction="BUY",
    symbol="BTCUSDT",
    timeframe="1h",
):
    """Create a valid UTIS strategy result."""
    return StrategySignal(
        strategy_id="trend_following",
        symbol=symbol,
        market="crypto",
        timeframe=timeframe,
        direction=direction,
        reason="Test UTIS strategy result.",
        confidence=Decimal("0.80"),
        entry=Decimal("101"),
        stop_loss=Decimal("98"),
        take_profit=Decimal("107"),
        metadata={"test": True},
    )


def install_provider_manager(monkeypatch, provider=None):
    """Install an application-owned Binance provider manager."""
    if provider is None:
        provider = SimpleNamespace(
            provider_name="binance",
        )

    manager = MagicMock()
    manager.get_provider.return_value = provider

    monkeypatch.setattr(
        app.state,
        "market_data_provider_manager",
        manager,
        raising=False,
    )

    return manager, provider


def install_collector(monkeypatch, results):
    """Replace the collector with a deterministic async mock."""
    collector_instance = MagicMock()
    collector_instance.collect_candles = AsyncMock(
        return_value=results
    )

    collector_class = MagicMock(
        return_value=collector_instance
    )

    monkeypatch.setattr(
        signals_api,
        "MarketDataCollector",
        collector_class,
    )

    return collector_class, collector_instance


def install_strategy_engine(monkeypatch, results):
    """Replace StrategyEngine with a controlled test double."""
    engine = MagicMock()
    engine.evaluate.return_value = results
    engine.get_strategy_count.return_value = 8
    engine.get_registered_strategies.return_value = [
        "trend_following",
        "momentum",
    ]

    monkeypatch.setattr(
        signals_api,
        "strategy_engine",
        engine,
    )

    return engine


def collection_result(
    candles,
    provider="binance",
    error=None,
):
    """Build a collector result matching its public data contract."""
    return SimpleNamespace(
        provider=provider,
        candles=tuple(candles),
        quality=None,
        error=error,
    )


# ==========================================================
# EXISTING STRATEGY ENDPOINT
# ==========================================================

def test_registered_strategies_endpoint(client, monkeypatch):
    engine = install_strategy_engine(monkeypatch, [])

    response = client.get("/api/v1/signals/strategies")

    assert response.status_code == 200

    body = response.json()

    assert body["engine"] == "UTIS StrategyEngine"
    assert body["strategy_count"] == 8
    assert "trend_following" in body["strategies"]

    engine.get_strategy_count.assert_called_once()
    engine.get_registered_strategies.assert_called_once()


def test_generate_endpoint_preserves_existing_contract(
    client,
    monkeypatch,
):
    signal = make_signal()

    engine = install_strategy_engine(
        monkeypatch,
        [signal],
    )

    response = client.get(
        "/api/v1/signals/generate",
        params={
            "symbol": "btcusdt",
            "market": "crypto",
            "timeframe": "1h",
            "candles": (
                '[{"open":100,"high":103,"low":99,'
                '"close":101,"volume":500},'
                '{"open":101,"high":104,"low":100,'
                '"close":102,"volume":600}]'
            ),
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "UTIS_SIGNAL_GENERATED"
    assert body["source"] == "UTIS StrategyEngine"
    assert body["symbol"] == "BTCUSDT"
    assert body["market"] == "crypto"
    assert body["actionable_signal_count"] == 1
    assert body["actionable_signals"][0]["direction"] == "BUY"

    engine.evaluate.assert_called_once()


def test_generate_endpoint_rejects_invalid_candle_data(client):
    response = client.get(
        "/api/v1/signals/generate",
        params={
            "symbol": "BTCUSDT",
            "market": "crypto",
            "timeframe": "1h",
            "candles": "not-json",
        },
    )

    assert response.status_code == 422


def test_generate_endpoint_returns_no_signal_when_engine_waits(
    client,
    monkeypatch,
):
    install_strategy_engine(
        monkeypatch,
        [make_signal(direction="WAIT")],
    )

    response = client.get(
        "/api/v1/signals/generate",
        params={
            "symbol": "BTCUSDT",
            "market": "crypto",
            "timeframe": "1h",
            "candles": (
                '[{"open":100,"high":103,"low":99,'
                '"close":101,"volume":500},'
                '{"open":101,"high":104,"low":100,'
                '"close":102,"volume":600}]'
            ),
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "NO_UTIS_SIGNAL_YET"
    assert body["message"] == "No UTIS Signal Yet"
    assert body["actionable_signal_count"] == 0
    assert body["actionable_signals"] == []


# ==========================================================
# LIVE ENDPOINT - INSTRUMENT VALIDATION
# ==========================================================

def test_live_endpoint_returns_404_for_unknown_instrument(
    client,
    fake_db,
):
    app.dependency_overrides[signals_api.get_db] = (
        lambda: fake_db
    )

    fake_db.query.return_value.filter.return_value.first.return_value = (
        None
    )

    try:
        response = client.get(
            "/api/v1/signals/live",
            params={"symbol": "UNKNOWNUSDT"},
        )
    finally:
        app.dependency_overrides.pop(
            signals_api.get_db,
            None,
        )

    assert response.status_code == 404
    assert "No active Binance crypto instrument" in (
        response.json()["detail"]
    )


def test_live_endpoint_rejects_invalid_timeframe(client):
    response = client.get(
        "/api/v1/signals/live",
        params={
            "symbol": "BTCUSDT",
            "timeframe": "2h",
        },
    )

    assert response.status_code == 422


def test_live_endpoint_rejects_invalid_limit(client):
    response = client.get(
        "/api/v1/signals/live",
        params={
            "symbol": "BTCUSDT",
            "limit": 501,
        },
    )

    assert response.status_code == 422


# ==========================================================
# LIVE ENDPOINT - PROVIDER AVAILABILITY
# ==========================================================

def test_live_endpoint_returns_503_without_provider_manager(
    client,
    install_db_override,
    monkeypatch,
):
    if hasattr(
        app.state,
        "market_data_provider_manager",
    ):
        monkeypatch.delattr(
            app.state,
            "market_data_provider_manager",
            raising=False,
        )

    response = client.get(
        "/api/v1/signals/live",
        params={"symbol": "BTCUSDT"},
    )

    assert response.status_code == 503
    assert "provider manager is unavailable" in (
        response.json()["detail"]
    )


def test_live_endpoint_returns_503_when_binance_unavailable(
    client,
    install_db_override,
    monkeypatch,
):
    manager = MagicMock()
    manager.get_provider.side_effect = RuntimeError(
        "Binance unavailable"
    )

    monkeypatch.setattr(
        app.state,
        "market_data_provider_manager",
        manager,
        raising=False,
    )

    response = client.get(
        "/api/v1/signals/live",
        params={"symbol": "BTCUSDT"},
    )

    assert response.status_code == 503

    manager.get_provider.assert_called_once_with("binance")


# ==========================================================
# LIVE ENDPOINT - RAW BINANCE DATA
# ==========================================================

def test_live_endpoint_uses_only_binance_provider(
    client,
    install_db_override,
    monkeypatch,
):
    now = datetime.now(timezone.utc)

    candles = [
        make_candle(
            now - timedelta(hours=2),
            now - timedelta(hours=1),
        ),
        make_candle(
            now - timedelta(hours=1),
            now,
        ),
    ]

    manager, provider = install_provider_manager(
        monkeypatch
    )

    collector_class, collector = install_collector(
        monkeypatch,
        [collection_result(candles)],
    )

    engine = install_strategy_engine(
        monkeypatch,
        [make_signal()],
    )

    response = client.get(
        "/api/v1/signals/live",
        params={
            "symbol": "btcusdt",
            "timeframe": "1h",
            "limit": 100,
        },
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "UTIS_SIGNAL_GENERATED"
    assert body["source"] == "UTIS StrategyEngine"
    assert body["market_data_provider"] == "binance"
    assert body["market_data_type"] == "raw_ohlcv_only"
    assert body["symbol"] == "BTCUSDT"
    assert body["market"] == "crypto"
    assert body["timeframe"] == "1h"
    assert body["actionable_signal_count"] == 1

    manager.get_provider.assert_called_once_with("binance")

    collector_class.assert_called_once()
    collector.collect_candles.assert_awaited_once()

    engine.evaluate.assert_called_once()

    evaluate_kwargs = engine.evaluate.call_args.kwargs

    assert evaluate_kwargs["symbol"] == "BTCUSDT"
    assert evaluate_kwargs["market"] == "crypto"
    assert evaluate_kwargs["timeframe"] == "1h"
    assert len(evaluate_kwargs["candles"]) == 2

    # The isolated registry must contain only the Binance provider.
    registry = collector_class.call_args.kwargs["registry"]

    assert registry.list_providers() == {
        "binance": provider,
    }


def test_live_endpoint_excludes_currently_forming_candle(
    client,
    install_db_override,
    monkeypatch,
):
    now = datetime.now(timezone.utc)

    completed = make_candle(
        now - timedelta(hours=2),
        now - timedelta(hours=1),
    )

    forming = make_candle(
        now - timedelta(minutes=30),
        now + timedelta(minutes=30),
    )

    install_provider_manager(monkeypatch)

    install_collector(
        monkeypatch,
        [collection_result([completed, forming])],
    )

    engine = install_strategy_engine(
        monkeypatch,
        [make_signal()],
    )

    response = client.get(
        "/api/v1/signals/live",
        params={"symbol": "BTCUSDT"},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["candle_count"] == 1

    evaluated_candles = (
        engine.evaluate.call_args.kwargs["candles"]
    )

    assert len(evaluated_candles) == 1


def test_live_endpoint_returns_no_signal_for_insufficient_candles(
    client,
    install_db_override,
    monkeypatch,
):
    now = datetime.now(timezone.utc)

    only_candle = make_candle(
        now - timedelta(hours=2),
        now - timedelta(hours=1),
    )

    install_provider_manager(monkeypatch)

    install_collector(
        monkeypatch,
        [collection_result([only_candle])],
    )

    engine = install_strategy_engine(
        monkeypatch,
        [],
    )

    response = client.get(
        "/api/v1/signals/live",
        params={"symbol": "BTCUSDT"},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "NO_UTIS_SIGNAL_YET"
    assert body["message"] == (
        "Not enough completed Binance candles for UTIS analysis."
    )
    assert body["signals"] == []
    assert body["actionable_signals"] == []

    engine.evaluate.assert_not_called()


def test_live_endpoint_returns_no_signal_when_strategy_waits(
    client,
    install_db_override,
    monkeypatch,
):
    now = datetime.now(timezone.utc)

    candles = [
        make_candle(
            now - timedelta(hours=2),
            now - timedelta(hours=1),
        ),
        make_candle(
            now - timedelta(hours=1),
            now,
        ),
    ]

    install_provider_manager(monkeypatch)

    install_collector(
        monkeypatch,
        [collection_result(candles)],
    )

    engine = install_strategy_engine(
        monkeypatch,
        [make_signal(direction="WAIT")],
    )

    response = client.get(
        "/api/v1/signals/live",
        params={"symbol": "BTCUSDT"},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "NO_UTIS_SIGNAL_YET"
    assert body["message"] == "No UTIS Signal Yet"
    assert body["actionable_signal_count"] == 0
    assert body["actionable_signals"] == []

    engine.evaluate.assert_called_once()


def test_live_endpoint_rejects_collector_error(
    client,
    install_db_override,
    monkeypatch,
):
    install_provider_manager(monkeypatch)

    install_collector(
        monkeypatch,
        [
            collection_result(
                [],
                error="Invalid market candles",
            )
        ],
    )

    response = client.get(
        "/api/v1/signals/live",
        params={"symbol": "BTCUSDT"},
    )

    assert response.status_code == 502


def test_live_endpoint_rejects_unexpected_provider(
    client,
    install_db_override,
    monkeypatch,
):
    now = datetime.now(timezone.utc)

    candles = [
        make_candle(
            now - timedelta(hours=2),
            now - timedelta(hours=1),
        ),
        make_candle(
            now - timedelta(hours=1),
            now,
        ),
    ]

    install_provider_manager(monkeypatch)

    install_collector(
        monkeypatch,
        [
            collection_result(
                candles,
                provider="unexpected-provider",
            )
        ],
    )

    response = client.get(
        "/api/v1/signals/live",
        params={"symbol": "BTCUSDT"},
    )

    assert response.status_code == 502
    assert "Unexpected market-data provider" in (
        response.json()["detail"]
    )


# ==========================================================
# READ-ONLY API CONTRACT
# ==========================================================

def test_live_endpoint_does_not_accept_post(client):
    response = client.post(
        "/api/v1/signals/live",
        params={"symbol": "BTCUSDT"},
    )

    assert response.status_code == 405
    
