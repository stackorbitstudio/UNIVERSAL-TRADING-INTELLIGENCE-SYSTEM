
"""Integration tests for the UTIS backend.

These tests connect existing application components without requiring
live market-data providers, a running PostgreSQL server, or Redis.
"""

import asyncio
import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

from fastapi.testclient import TestClient

# The application requires a database URL during import.
# This fallback is only for isolated test environments.
os.environ.setdefault(
    "UTIS_DATABASE_URL",
    "postgresql://utis_test:utis_test@localhost:5432/utis_test",
)

from app import main
from app.api import health as health_api
from app.market_data.collector import MarketDataCollector
from app.market_data.providers.registry import ProviderRegistry
from app.market_data.schemas import (
    MarketCandleCreate,
    Timeframe,
    VolumeType,
)
from app.market_data.normalizer import MarketDataNormalizer
from app.risk.decision import decide_signal
from app.risk.scoring import score_strategies
from app.strategies.engine import StrategyEngine
from app.strategies.models import StrategyConfig
from app.strategies.trend_following import TrendFollowingStrategy


# ==========================================================
# TEST PROVIDER
# ==========================================================

class IntegrationMarketDataProvider:
    """Deterministic provider used only by integration tests."""

    provider_name = "integration-fixture"

    def __init__(self, candles):
        self.candles = candles

    async def fetch_ticker(self, instrument_id, symbol):
        raise NotImplementedError(
            "Ticker collection is not used by this integration fixture."
        )

    async def fetch_candles(
        self,
        instrument_id,
        symbol,
        timeframe,
        start_time,
        end_time,
        limit=500,
    ):
        return list(self.candles)

    async def close(self):
        return None


# ==========================================================
# TEST DATA
# ==========================================================

def make_candles():
    """Create four valid, chronological hourly candles."""

    now = datetime.now(timezone.utc).replace(
        minute=0,
        second=0,
        microsecond=0,
    )

    closing_prices = [
        Decimal("100"),
        Decimal("101"),
        Decimal("102"),
        Decimal("103"),
    ]

    candles = []

    for index, close_price in enumerate(closing_prices):
        open_time = now - timedelta(hours=4 - index)
        close_time = open_time + timedelta(hours=1)

        open_price = close_price - Decimal("0.5")

        candles.append(
            MarketCandleCreate(
                instrument_id=1,
                timeframe=Timeframe.H1,
                open_time=open_time,
                close_time=close_time,
                open_price=open_price,
                high_price=close_price + Decimal("1"),
                low_price=open_price - Decimal("1"),
                close_price=close_price,
                volume=Decimal("100"),
                volume_type=VolumeType.BASE_VOLUME,
                provider="integration-fixture",
            )
        )

    return candles


# ==========================================================
# APPLICATION STARTUP AND HEALTH INTEGRATION
# ==========================================================

def test_application_lifespan_and_health_endpoint(monkeypatch):
    """Application startup, health checks and shutdown use services."""

    database_engine = MagicMock()
    connection = MagicMock()

    database_engine.connect.return_value.__enter__.return_value = (
        connection
    )

    redis_service = MagicMock()
    redis_service.ping = AsyncMock(return_value=True)

    close_redis = AsyncMock()

    monkeypatch.setattr(
        main,
        "engine",
        database_engine,
    )
    monkeypatch.setattr(
        health_api,
        "engine",
        database_engine,
    )

    monkeypatch.setattr(
        main,
        "redis_client",
        redis_service,
    )
    monkeypatch.setattr(
        health_api,
        "redis_client",
        redis_service,
    )

    monkeypatch.setattr(
        main,
        "close_redis_connection",
        close_redis,
    )

    with TestClient(main.app) as client:
        root_response = client.get("/")

        assert root_response.status_code == 200
        assert root_response.json()["status"] == "online"

        health_response = client.get("/api/v1/health")

        assert health_response.status_code == 200

        health_body = health_response.json()

        assert health_body["status"] == "healthy"
        assert health_body["components"] == {
            "database": "healthy",
            "redis": "healthy",
        }

    # Startup and health endpoint both check the database.
    assert database_engine.connect.call_count == 2
    assert connection.execute.call_count == 2

    # Startup and health endpoint both check Redis.
    assert redis_service.ping.await_count == 2

    # Shutdown releases the application resources.
    close_redis.assert_awaited_once()
    database_engine.dispose.assert_called_once()


# ==========================================================
# MARKET DATA -> STRATEGY -> DECISION INTEGRATION
# ==========================================================

def test_market_data_to_final_signal_pipeline():
    """Validated candles flow through strategy scoring and decision."""

    async def scenario():
        candles = make_candles()

        registry = ProviderRegistry()
        registry.register(
            IntegrationMarketDataProvider(candles)
        )

        collector = MarketDataCollector(registry=registry)

        now = candles[-1].close_time

        collection_results = await collector.collect_candles(
            instrument_id=1,
            symbol="BTCUSDT",
            timeframe=Timeframe.H1,
            start_time=candles[0].open_time,
            end_time=now,
        )

        assert len(collection_results) == 1

        collection = collection_results[0]

        assert collection.error is None
        assert collection.quality is not None
        assert collection.quality.is_valid is True
        assert len(collection.candles) == 4

        normalizer = MarketDataNormalizer()

        normalized_candles = normalizer.normalize_candles(
            list(collection.candles)
        )

        assert len(normalized_candles) == 4

        assert normalized_candles[0].open_time < (
            normalized_candles[-1].open_time
        )

        strategy_candles = [
            {
                "open": float(candle.open_price),
                "high": float(candle.high_price),
                "low": float(candle.low_price),
                "close": float(candle.close_price),
                "volume": float(candle.volume),
            }
            for candle in normalized_candles
        ]

        strategy_engine = StrategyEngine(
            registry={
                "trend_following": TrendFollowingStrategy(),
            }
        )

        strategy_signals = strategy_engine.evaluate(
            candles=strategy_candles,
            symbol="BTCUSDT",
            market="crypto",
            timeframe="1h",
            configs={
                "trend_following": StrategyConfig(
                    lookback=2,
                )
            },
        )

        assert len(strategy_signals) == 1
        assert strategy_signals[0].direction == "BUY"

        score = score_strategies(strategy_signals)

        assert score.candidate_direction == "BUY"
        assert score.eligible is True

        decision = decide_signal(score)

        assert decision.symbol == "BTCUSDT"
        assert decision.market == "crypto"
        assert decision.timeframe == "1h"
        assert decision.direction == "BUY"
        assert decision.approved_by_scoring is True

    asyncio.run(scenario())


# ==========================================================
# INVALID MARKET DATA SAFETY
# ==========================================================

def test_duplicate_market_candles_are_blocked_before_strategy():
    """Invalid duplicate candles must not enter the strategy pipeline."""

    async def scenario():
        candle = make_candles()[0]

        registry = ProviderRegistry()
        registry.register(
            IntegrationMarketDataProvider(
                [candle, candle]
            )
        )

        collector = MarketDataCollector(registry=registry)

        results = await collector.collect_candles(
            instrument_id=1,
            symbol="BTCUSDT",
            timeframe=Timeframe.H1,
            start_time=candle.open_time,
            end_time=candle.close_time,
        )

        assert len(results) == 1

        result = results[0]

        assert result.quality is not None
        assert result.quality.is_valid is False
        assert result.candles == ()
        assert result.error is not None
        assert "duplicate" in result.error.lower()

    asyncio.run(scenario())
