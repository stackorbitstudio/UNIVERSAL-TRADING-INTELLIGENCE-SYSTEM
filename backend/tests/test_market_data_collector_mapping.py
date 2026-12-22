
"""Tests for exchange-specific symbol mapping in MarketDataCollector."""

import asyncio
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.market_data.collector import MarketDataCollector
from app.market_data.providers.registry import ProviderRegistry
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
    VolumeType,
)


NOW = datetime.now(timezone.utc)


class RecordingProvider:
    """Fake provider that records ticker and candle symbols."""

    def __init__(self, provider_name: str) -> None:
        self.provider_name = provider_name
        self.ticker_symbols: list[str] = []
        self.candle_symbols: list[str] = []

    async def fetch_ticker(
        self,
        instrument_id: int,
        symbol: str,
    ) -> MarketTickerData:
        self.ticker_symbols.append(symbol)

        return MarketTickerData(
            instrument_id=instrument_id,
            provider=self.provider_name,
            observed_at=datetime.now(timezone.utc),
            last_price=Decimal("100"),
            bid_price=Decimal("99"),
            ask_price=Decimal("101"),
            volume=Decimal("500"),
            volume_type=VolumeType.BASE_VOLUME,
        )

    async def fetch_candles(
        self,
        instrument_id: int,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        limit: int = 500,
    ) -> list[MarketCandleCreate]:
        self.candle_symbols.append(symbol)

        return [
            MarketCandleCreate(
                instrument_id=instrument_id,
                timeframe=timeframe,
                open_time=NOW - timedelta(hours=1),
                close_time=NOW,
                open_price=Decimal("100"),
                high_price=Decimal("105"),
                low_price=Decimal("95"),
                close_price=Decimal("102"),
                volume=Decimal("1000"),
                volume_type=VolumeType.BASE_VOLUME,
                provider=self.provider_name,
            )
        ]


@pytest.mark.parametrize(
    ("provider_name", "expected_symbol"),
    [
        ("binance", "BTCUSDT"),
        ("coinbase", "BTC-USDT"),
        ("kraken", "XBTUSDT"),
    ],
)
def test_collector_maps_ticker_symbol_for_each_exchange(
    provider_name,
    expected_symbol,
):
    async def scenario():
        registry = ProviderRegistry()
        provider = RecordingProvider(provider_name)
        registry.register(provider)

        collector = MarketDataCollector(registry=registry)

        results = await collector.collect_tickers(
            instrument_id=1,
            symbol="BTC/USDT",
        )

        assert len(results) == 1
        assert results[0].ticker is not None
        assert results[0].error is None
        assert provider.ticker_symbols == [expected_symbol]

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("provider_name", "expected_symbol"),
    [
        ("binance", "BTCUSDT"),
        ("coinbase", "BTC-USDT"),
        ("kraken", "XBTUSDT"),
    ],
)
def test_collector_maps_candle_symbol_for_each_exchange(
    provider_name,
    expected_symbol,
):
    async def scenario():
        registry = ProviderRegistry()
        provider = RecordingProvider(provider_name)
        registry.register(provider)

        collector = MarketDataCollector(registry=registry)

        results = await collector.collect_candles(
            instrument_id=1,
            symbol="BTC/USDT",
            timeframe=Timeframe.H1,
            start_time=NOW - timedelta(hours=2),
            end_time=NOW,
            limit=100,
        )

        assert len(results) == 1
        assert len(results[0].candles) == 1
        assert results[0].error is None
        assert provider.candle_symbols == [expected_symbol]

    asyncio.run(scenario())


def test_collector_preserves_symbol_for_custom_provider():
    async def scenario():
        registry = ProviderRegistry()
        provider = RecordingProvider("custom-provider")
        registry.register(provider)

        collector = MarketDataCollector(registry=registry)

        results = await collector.collect_tickers(
            instrument_id=1,
            symbol="BTC/USDT",
        )

        assert len(results) == 1
        assert results[0].ticker is not None
        assert provider.ticker_symbols == ["BTC/USDT"]

    asyncio.run(scenario())
    
