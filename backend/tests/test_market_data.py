
"""Tests for UTIS market-data schemas, validation, normalization and providers."""

import asyncio
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import httpx
import pytest
from pydantic import ValidationError

from app.market_data.collector import MarketDataCollector
from app.market_data.freshness import MarketDataFreshnessMonitor
from app.market_data.normalizer import MarketDataNormalizer
from app.market_data.providers.binance import BinanceProvider
from app.market_data.providers.errors import ProviderInvalidResponseError
from app.market_data.providers.registry import ProviderRegistry
from app.market_data.quality import MarketDataQualityValidator
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketInstrumentCreate,
    MarketTickerData,
    MarketType,
    Timeframe,
    VolumeType,
)


NOW = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)


def make_ticker(**overrides):
    values = {
        "instrument_id": 1,
        "provider": "test-provider",
        "observed_at": NOW,
        "last_price": Decimal("100"),
        "bid_price": Decimal("99.9"),
        "ask_price": Decimal("100.1"),
        "volume": Decimal("500"),
        "volume_type": VolumeType.BASE_VOLUME,
    }
    values.update(overrides)
    return MarketTickerData(**values)


def make_candle(**overrides):
    values = {
        "instrument_id": 1,
        "timeframe": Timeframe.H1,
        "open_time": NOW - timedelta(hours=1),
        "close_time": NOW,
        "open_price": Decimal("100"),
        "high_price": Decimal("105"),
        "low_price": Decimal("95"),
        "close_price": Decimal("102"),
        "volume": Decimal("1000"),
        "volume_type": VolumeType.BASE_VOLUME,
        "provider": "test-provider",
    }
    values.update(overrides)
    return MarketCandleCreate(**values)


def test_market_instrument_accepts_crypto():
    instrument = MarketInstrumentCreate(
        symbol="BTCUSDT",
        market_type=MarketType.CRYPTO,
        base_asset="BTC",
        quote_asset="USDT",
        provider="binance",
    )

    assert instrument.market_type == MarketType.CRYPTO
    assert instrument.symbol == "BTCUSDT"


def test_market_instrument_accepts_forex():
    instrument = MarketInstrumentCreate(
        symbol="EURUSD",
        market_type=MarketType.FOREX,
        base_asset="EUR",
        quote_asset="USD",
        provider="provider",
    )

    assert instrument.market_type == MarketType.FOREX


def test_market_instrument_rejects_same_base_and_quote():
    with pytest.raises(ValidationError):
        MarketInstrumentCreate(
            symbol="BTCBTC",
            market_type=MarketType.CRYPTO,
            base_asset="BTC",
            quote_asset="BTC",
            provider="binance",
        )


def test_market_instrument_rejects_blank_identifiers():
    with pytest.raises(ValidationError):
        MarketInstrumentCreate(
            symbol="   ",
            market_type=MarketType.CRYPTO,
            base_asset="BTC",
            quote_asset="USDT",
            provider="binance",
        )


def test_market_instrument_rejects_invalid_market_type():
    with pytest.raises(ValidationError):
        MarketInstrumentCreate(
            symbol="BTCUSDT",
            market_type="stocks",
            base_asset="BTC",
            quote_asset="USDT",
            provider="binance",
        )


def test_candle_accepts_valid_ohlcv():
    candle = make_candle()

    assert candle.open_price == Decimal("100")
    assert candle.high_price == Decimal("105")
    assert candle.low_price == Decimal("95")
    assert candle.close_price == Decimal("102")


@pytest.mark.parametrize(
    "field,value",
    [
        ("open_price", Decimal("0")),
        ("high_price", Decimal("-1")),
        ("low_price", Decimal("0")),
        ("close_price", Decimal("-5")),
    ],
)
def test_candle_rejects_non_positive_prices(field, value):
    with pytest.raises(ValidationError):
        make_candle(**{field: value})


def test_candle_rejects_negative_volume():
    with pytest.raises(ValidationError):
        make_candle(volume=Decimal("-1"))


def test_candle_accepts_zero_volume():
    candle = make_candle(volume=Decimal("0"))

    assert candle.volume == Decimal("0")


def test_candle_rejects_naive_open_timestamp():
    with pytest.raises(ValidationError):
        make_candle(
            open_time=datetime(2026, 12, 18, 11, 0)
        )


def test_candle_rejects_close_before_open():
    with pytest.raises(ValidationError):
        make_candle(
            open_time=NOW,
            close_time=NOW - timedelta(minutes=1),
        )


def test_candle_rejects_high_below_ohlc_values():
    with pytest.raises(ValidationError):
        make_candle(high_price=Decimal("99"))


def test_candle_rejects_low_above_ohlc_values():
    with pytest.raises(ValidationError):
        make_candle(low_price=Decimal("101"))


def test_ticker_accepts_valid_quote():
    ticker = make_ticker()

    assert ticker.last_price == Decimal("100")
    assert ticker.bid_price == Decimal("99.9")
    assert ticker.ask_price == Decimal("100.1")


def test_ticker_rejects_naive_observation_time():
    with pytest.raises(ValidationError):
        make_ticker(
            observed_at=datetime(2026, 12, 18, 12, 0)
        )


def test_ticker_rejects_non_positive_last_price():
    with pytest.raises(ValidationError):
        make_ticker(last_price=Decimal("0"))


def test_ticker_rejects_bid_above_ask():
    with pytest.raises(ValidationError):
        make_ticker(
            bid_price=Decimal("101"),
            ask_price=Decimal("100"),
        )


def test_ticker_allows_missing_optional_bid_ask_and_volume():
    ticker = MarketTickerData(
        instrument_id=1,
        provider="test-provider",
        observed_at=NOW,
        last_price=Decimal("100"),
    )

    assert ticker.bid_price is None
    assert ticker.ask_price is None
    assert ticker.volume is None


def test_quality_validator_accepts_valid_ticker():
    validator = MarketDataQualityValidator()

    result = validator.validate_ticker(
        make_ticker(),
        now=NOW,
    )

    assert result.is_valid is True
    assert result.errors == ()


def test_quality_validator_rejects_stale_ticker():
    validator = MarketDataQualityValidator(
        max_ticker_age_seconds=120
    )

    ticker = make_ticker(
        observed_at=NOW - timedelta(minutes=10)
    )

    result = validator.validate_ticker(
        ticker,
        now=NOW,
    )

    assert result.is_valid is False
    assert any("stale" in error.lower() for error in result.errors)


def test_quality_validator_rejects_future_ticker():
    validator = MarketDataQualityValidator(
        max_future_seconds=10
    )

    ticker = make_ticker(
        observed_at=NOW + timedelta(minutes=1)
    )

    result = validator.validate_ticker(
        ticker,
        now=NOW,
    )

    assert result.is_valid is False
    assert any("future" in error.lower() for error in result.errors)


def test_quality_validator_accepts_ticker_within_future_tolerance():
    validator = MarketDataQualityValidator(
        max_future_seconds=10
    )

    ticker = make_ticker(
        observed_at=NOW + timedelta(seconds=5)
    )

    result = validator.validate_ticker(
        ticker,
        now=NOW,
    )

    assert result.is_valid is True


def test_quality_validator_warns_when_last_price_outside_spread():
    validator = MarketDataQualityValidator()

    ticker = make_ticker(
        last_price=Decimal("105"),
        bid_price=Decimal("99"),
        ask_price=Decimal("101"),
    )

    result = validator.validate_ticker(
        ticker,
        now=NOW,
    )

    assert result.is_valid is True
    assert any("outside" in warning.lower() for warning in result.warnings)


def test_quality_validator_accepts_valid_candle():
    validator = MarketDataQualityValidator()

    result = validator.validate_candle(make_candle())

    assert result.is_valid is True
    assert result.errors == ()


def test_quality_validator_detects_duplicate_candles():
    validator = MarketDataQualityValidator()

    candle = make_candle()

    result = validator.validate_candles(
        [candle, candle]
    )

    assert result.is_valid is False
    assert any("duplicate" in error.lower() for error in result.errors)


def test_quality_validator_accepts_distinct_candle_times():
    validator = MarketDataQualityValidator()

    first = make_candle()
    second = make_candle(
        open_time=NOW,
        close_time=NOW + timedelta(hours=1),
    )

    result = validator.validate_candles([first, second])

    assert result.is_valid is True


def test_freshness_monitor_accepts_fresh_ticker():
    monitor = MarketDataFreshnessMonitor(
        maximum_age_seconds=120
    )

    result = monitor.check(
        make_ticker(),
        now=NOW,
    )

    assert result.is_fresh is True
    assert result.age_seconds == 0


def test_freshness_monitor_rejects_stale_ticker():
    monitor = MarketDataFreshnessMonitor(
        maximum_age_seconds=60
    )

    result = monitor.check(
        make_ticker(
            observed_at=NOW - timedelta(minutes=5)
        ),
        now=NOW,
    )

    assert result.is_fresh is False
    assert "stale" in result.message.lower()


def test_freshness_monitor_rejects_future_timestamp():
    monitor = MarketDataFreshnessMonitor(
        future_tolerance_seconds=5
    )

    result = monitor.check(
        make_ticker(
            observed_at=NOW + timedelta(seconds=30)
        ),
        now=NOW,
    )

    assert result.is_fresh is False
    assert "future" in result.message.lower()

def test_freshness_monitor_rejects_naive_check_time():
    monitor = MarketDataFreshnessMonitor()

    with pytest.raises(ValueError):
        monitor.check(
            make_ticker(),
            now=datetime(2026, 12, 18, 12, 0),
        )


def test_freshness_monitor_rejects_invalid_configuration():
    with pytest.raises(ValueError):
        MarketDataFreshnessMonitor(maximum_age_seconds=0)

    with pytest.raises(ValueError):
        MarketDataFreshnessMonitor(future_tolerance_seconds=-1)


def test_normalizer_converts_symbol_to_base_quote():
    normalizer = MarketDataNormalizer()

    assert normalizer.normalize_symbol(" btc-usdt ") == "BTC/USDT"
    assert normalizer.normalize_symbol("eur_usd") == "EUR/USD"


@pytest.mark.parametrize(
    "symbol",
    [
        "",
        "BTC",
        "BTC/USDT/ETH",
        "/USDT",
        "BTC/",
    ],
)
def test_normalizer_rejects_invalid_symbols(symbol):
    with pytest.raises(ValueError):
        MarketDataNormalizer.normalize_symbol(symbol)


def test_normalizer_converts_numeric_values_to_decimal():
    result = MarketDataNormalizer.normalize_decimal("123.45")

    assert result == Decimal("123.45")
    assert isinstance(result, Decimal)


@pytest.mark.parametrize(
    "value",
    [
        "not-a-number",
        "NaN",
        "Infinity",
        "-Infinity",
    ],
)
def test_normalizer_rejects_invalid_or_non_finite_decimal(value):
    with pytest.raises(ValueError):
        MarketDataNormalizer.normalize_decimal(value)


def test_normalizer_converts_timestamp_to_utc():
    normalizer = MarketDataNormalizer()

    local_time = datetime(
        2026, 12, 18, 17, 0,
        tzinfo=timezone(timedelta(hours=5)),
    )

    result = normalizer.normalize_timestamp(local_time)

    assert result == NOW
    assert result.tzinfo == timezone.utc


def test_normalizer_rejects_naive_timestamp():
    with pytest.raises(ValueError):
        MarketDataNormalizer.normalize_timestamp(
            datetime(2026, 12, 18, 12, 0)
        )


def test_normalizer_normalizes_ticker():
    normalizer = MarketDataNormalizer()

    ticker = make_ticker(provider=" BINANCE ")

    result = normalizer.normalize_ticker(
        ticker,
        "btc-usdt",
    )

    assert result.symbol == "BTC/USDT"
    assert result.provider == "binance"
    assert result.last_price == Decimal("100")
    assert result.volume == Decimal("500")


def test_normalizer_sorts_candles_chronologically():
    normalizer = MarketDataNormalizer()

    older = make_candle(
        open_time=NOW - timedelta(hours=2),
        close_time=NOW - timedelta(hours=1),
    )
    newer = make_candle()

    result = normalizer.normalize_candles(
        [newer, older]
    )

    assert result[0].open_time < result[1].open_time


def test_normalizer_sorts_candles_by_instrument_and_timeframe():
    normalizer = MarketDataNormalizer()

    first = make_candle(
        instrument_id=2,
        timeframe=Timeframe.H1,
    )
    second = make_candle(
        instrument_id=1,
        timeframe=Timeframe.H4,
    )

    result = normalizer.normalize_candles(
        [first, second]
    )

    assert result[0].instrument_id == 1
    assert result[1].instrument_id == 2


class FakeProvider:
    provider_name = "fake"

    def __init__(self, ticker=None, candles=None, error=None):
        self.ticker = (
    ticker
    if ticker is not None
    else make_ticker(
        provider="fake",
        observed_at=datetime.now(timezone.utc),
    )
        )
        self.candles = (
            candles
            if candles is not None
            else [make_candle(provider="fake")]
        )
        self.error = error

    async def fetch_ticker(self, instrument_id, symbol):
        if self.error:
            raise self.error
        return self.ticker

    async def fetch_candles(
        self,
        instrument_id,
        symbol,
        timeframe,
        start_time,
        end_time,
        limit=500,
    ):
        if self.error:
            raise self.error
        return self.candles

    async def close(self):
        return None



def test_collector_accepts_valid_provider_ticker():
    async def scenario():
        valid_ticker = make_ticker(
            provider="fake",
            observed_at=datetime.now(timezone.utc),
        )

        registry = ProviderRegistry()
        registry.register(FakeProvider(ticker=valid_ticker))

        collector = MarketDataCollector(
            registry=registry,
            validator=MarketDataQualityValidator(),
        )

        results = await collector.collect_tickers(
            instrument_id=1,
            symbol="BTCUSDT",
        )

        assert len(results) == 1
        assert results[0].ticker is not None
        assert results[0].quality.is_valid is True
        assert results[0].error is None

    asyncio.run(scenario())



def test_collector_rejects_stale_provider_ticker():
    async def scenario():
        stale = make_ticker(
            provider="fake",
            observed_at=datetime.now(timezone.utc) - timedelta(hours=1),
        )

        registry = ProviderRegistry()
        registry.register(FakeProvider(ticker=stale))

        collector = MarketDataCollector(registry=registry)

        results = await collector.collect_tickers(1, "BTCUSDT")

        assert len(results) == 1
        assert results[0].ticker is None
        assert results[0].error is not None

    asyncio.run(scenario())


def test_collector_captures_provider_exceptions():
    async def scenario():
        registry = ProviderRegistry()
        registry.register(
            FakeProvider(error=RuntimeError("provider unavailable"))
        )

        collector = MarketDataCollector(registry=registry)

        results = await collector.collect_tickers(1, "BTCUSDT")

        assert len(results) == 1
        assert results[0].ticker is None
        assert "provider unavailable" in results[0].error

    asyncio.run(scenario())


def test_collector_accepts_valid_provider_candles():
    async def scenario():
        registry = ProviderRegistry()
        registry.register(FakeProvider())

        collector = MarketDataCollector(registry=registry)

        results = await collector.collect_candles(
            instrument_id=1,
            symbol="BTCUSDT",
            timeframe=Timeframe.H1,
            start_time=NOW - timedelta(hours=2),
            end_time=NOW,
        )

        assert len(results) == 1
        assert len(results[0].candles) == 1
        assert results[0].quality.is_valid is True

    asyncio.run(scenario())


def test_collector_rejects_duplicate_provider_candles():
    async def scenario():
        candle = make_candle(provider="fake")

        registry = ProviderRegistry()
        registry.register(
            FakeProvider(candles=[candle, candle])
        )

        collector = MarketDataCollector(registry=registry)

        results = await collector.collect_candles(
            instrument_id=1,
            symbol="BTCUSDT",
            timeframe=Timeframe.H1,
            start_time=NOW - timedelta(hours=2),
            end_time=NOW,
        )

        assert len(results) == 1
        assert results[0].candles == ()
        assert results[0].error is not None

    asyncio.run(scenario())


def test_binance_provider_parses_ticker_response():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "lastPrice": "100.5",
                    "bidPrice": "100.4",
                    "askPrice": "100.6",
                    "volume": "2500",
                },
            )

        client = httpx.AsyncClient(
            transport=httpx.MockTransport(handler)
        )

        provider = BinanceProvider(client=client)

        try:
            ticker = await provider.fetch_ticker(
                instrument_id=1,
                symbol="BTCUSDT",
            )

            assert ticker.provider == "binance"
            assert ticker.last_price == Decimal("100.5")
            assert ticker.bid_price == Decimal("100.4")
            assert ticker.ask_price == Decimal("100.6")
            assert ticker.volume == Decimal("2500")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_binance_provider_parses_candle_response():
    async def scenario():
        open_ms = int(
            (NOW - timedelta(hours=1)).timestamp() * 1000
        )
        close_ms = int(NOW.timestamp() * 1000)

        def handler(request):
            return httpx.Response(
                200,
                json=[
                    [
                        open_ms,
                        "100",
                        "105",
                        "95",
                        "102",
                        "1000",
                        close_ms,
                        "0",
                        10,
                        "0",
                        "0",
                        "0",
                    ]
                ],
            )

        client = httpx.AsyncClient(
            transport=httpx.MockTransport(handler)
        )

        provider = BinanceProvider(client=client)

        try:
            candles = await provider.fetch_candles(
                instrument_id=1,
                symbol="BTCUSDT",
                timeframe=Timeframe.H1,
                start_time=NOW - timedelta(hours=2),
                end_time=NOW,
                limit=10,
            )

            assert len(candles) == 1
            assert candles[0].open_price == Decimal("100")
            assert candles[0].high_price == Decimal("105")
            assert candles[0].low_price == Decimal("95")
            assert candles[0].close_price == Decimal("102")
            assert candles[0].volume == Decimal("1000")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_binance_provider_rejects_invalid_ticker_response():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={"unexpected": "response"},
            )

        client = httpx.AsyncClient(
            transport=httpx.MockTransport(handler)
        )

        provider = BinanceProvider(client=client)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_ticker(1, "BTCUSDT")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_binance_provider_rejects_invalid_candle_row():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json=[
                    [
                        int(NOW.timestamp() * 1000),
                        "100",
                    ]
                ],
            )

        client = httpx.AsyncClient(
            transport=httpx.MockTransport(handler)
        )

        provider = BinanceProvider(client=client)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_candles(
                    instrument_id=1,
                    symbol="BTCUSDT",
                    timeframe=Timeframe.H1,
                    start_time=NOW - timedelta(hours=2),
                    end_time=NOW,
                    limit=10,
                )
        finally:
            await client.aclose()

    asyncio.run(scenario())

