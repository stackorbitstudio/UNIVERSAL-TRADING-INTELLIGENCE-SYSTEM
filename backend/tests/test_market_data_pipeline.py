"""Integration tests for the UTIS market-data pipeline."""

import asyncio
from datetime import datetime, timezone
from decimal import Decimal

import pytest

from app.market_data.pipeline import MarketDataPipeline
from app.market_data.providers.registry import ProviderRegistry
from app.market_data.schemas import MarketTickerData, VolumeType


def make_ticker(provider: str) -> MarketTickerData:
    """Build a valid, fresh ticker for pipeline tests."""

    return MarketTickerData(
        instrument_id=1,
        provider=provider,
        observed_at=datetime.now(timezone.utc),
        last_price=Decimal("100"),
        bid_price=Decimal("99"),
        ask_price=Decimal("101"),
        volume=Decimal("500"),
        volume_type=VolumeType.BASE_VOLUME,
    )


class RecordingProvider:
    """Fake provider that records the requested exchange symbol."""

    def __init__(self, provider_name: str) -> None:
        self.provider_name = provider_name
        self.requested_symbols: list[str] = []

    async def fetch_ticker(
        self,
        instrument_id: int,
        symbol: str,
    ) -> MarketTickerData:
        self.requested_symbols.append(symbol)
        return make_ticker(self.provider_name)


def test_pipeline_normalizes_symbol_and_maps_each_exchange():
    async def scenario():
        registry = ProviderRegistry()

        binance = RecordingProvider("binance")
        coinbase = RecordingProvider("coinbase")
        kraken = RecordingProvider("kraken")

        registry.register(binance)
        registry.register(coinbase)
        registry.register(kraken)

        pipeline = MarketDataPipeline(registry=registry)

        result = await pipeline.collect(
            instrument_id=1,
            symbol=" btc-usdt ",
        )

        assert result.symbol == "BTC/USDT"
        assert result.is_successful is True

        assert binance.requested_symbols == ["BTCUSDT"]
        assert coinbase.requested_symbols == ["BTC-USDT"]
        assert kraken.requested_symbols == ["XBTUSDT"]

        assert result.successful_providers == (
            "binance",
            "coinbase",
            "kraken",
        )
        assert result.failed_providers == {}

    asyncio.run(scenario())


def test_pipeline_accepts_slash_separated_symbol():
    async def scenario():
        registry = ProviderRegistry()
        provider = RecordingProvider("binance")
        registry.register(provider)

        pipeline = MarketDataPipeline(registry=registry)

        result = await pipeline.collect(1, "BTC/USDT")

        assert result.symbol == "BTC/USDT"
        assert provider.requested_symbols == ["BTCUSDT"]
        assert result.is_successful is True

    asyncio.run(scenario())


def test_pipeline_accepts_compact_crypto_symbol():
    async def scenario():
        registry = ProviderRegistry()
        provider = RecordingProvider("binance")
        registry.register(provider)

        pipeline = MarketDataPipeline(registry=registry)

        result = await pipeline.collect(1, "BTCUSDT")

        assert result.symbol == "BTC/USDT"
        assert provider.requested_symbols == ["BTCUSDT"]
        assert result.is_successful is True

    asyncio.run(scenario())


def test_pipeline_accepts_compact_forex_symbol_for_twelvedata():
    async def scenario():
        registry = ProviderRegistry()
        provider = RecordingProvider("twelvedata")
        registry.register(provider)

        pipeline = MarketDataPipeline(registry=registry)

        result = await pipeline.collect(1, "EURUSD")

        assert result.symbol == "EUR/USD"
        assert provider.requested_symbols == ["EUR/USD"]
        assert result.is_successful is True

    asyncio.run(scenario())


def test_pipeline_rejects_unknown_compact_symbol_before_provider_calls():
    async def scenario():
        registry = ProviderRegistry()
        provider = RecordingProvider("binance")
        registry.register(provider)

        pipeline = MarketDataPipeline(registry=registry)

        with pytest.raises(ValueError):
            await pipeline.collect(1, "INVALIDPAIR")

        assert provider.requested_symbols == []

    asyncio.run(scenario())


def test_pipeline_rejects_invalid_symbol_before_provider_calls():
    async def scenario():
        registry = ProviderRegistry()
        provider = RecordingProvider("binance")
        registry.register(provider)

        pipeline = MarketDataPipeline(registry=registry)

        with pytest.raises(ValueError):
            await pipeline.collect(1, "BTC/USDT/ETH")

        assert provider.requested_symbols == []

    asyncio.run(scenario())


def test_pipeline_requires_registered_providers():
    async def scenario():
        registry = ProviderRegistry()
        pipeline = MarketDataPipeline(registry=registry)

        with pytest.raises(
            RuntimeError,
            match="No market-data providers",
        ):
            await pipeline.collect(1, "BTC/USDT")

    asyncio.run(scenario())


def test_pipeline_records_provider_failure_without_crashing():
    async def scenario():
        class FailingProvider:
            provider_name = "binance"

            async def fetch_ticker(
                self,
                instrument_id: int,
                symbol: str,
            ) -> MarketTickerData:
                raise RuntimeError("exchange unavailable")

        registry = ProviderRegistry()
        registry.register(FailingProvider())

        pipeline = MarketDataPipeline(registry=registry)

        result = await pipeline.collect(1, "BTC/USDT")

        assert result.is_successful is False
        assert result.successful_providers == ()
        assert (
            result.failed_providers["binance"]
            == "exchange unavailable"
        )

    asyncio.run(scenario())
