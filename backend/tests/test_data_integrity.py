
"""Data-integrity tests for UTIS market data.

These tests verify schema constraints, OHLCV consistency,
timestamp integrity, duplicate detection, and normalization.
"""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.market_data.normalizer import MarketDataNormalizer
from app.market_data.quality import MarketDataQualityValidator
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketInstrumentCreate,
    MarketTickerData,
    MarketType,
    Timeframe,
    VolumeType,
)


UTC = timezone.utc

BASE_TIME = datetime(
    2026, 12, 18, 12, 0,
    tzinfo=UTC,
)


# ==========================================================
# FIXTURES
# ==========================================================

def make_candle(**overrides):
    """Create a valid market candle for integrity tests."""

    values = {
        "instrument_id": 1,
        "timeframe": Timeframe.H1,
        "open_time": BASE_TIME,
        "close_time": BASE_TIME + timedelta(hours=1),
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


def make_ticker(**overrides):
    """Create a valid market ticker for integrity tests."""

    values = {
        "instrument_id": 1,
        "provider": "test-provider",
        "observed_at": BASE_TIME,
        "last_price": Decimal("100"),
        "bid_price": Decimal("99"),
        "ask_price": Decimal("101"),
        "volume": Decimal("500"),
        "volume_type": VolumeType.BASE_VOLUME,
    }

    values.update(overrides)

    return MarketTickerData(**values)


# ==========================================================
# INSTRUMENT DATA INTEGRITY
# ==========================================================

@pytest.mark.parametrize(
    "market_type,symbol,base_asset,quote_asset",
    [
        (MarketType.CRYPTO, "BTCUSDT", "BTC", "USDT"),
        (MarketType.CRYPTO, "ETHUSDT", "ETH", "USDT"),
        (MarketType.FOREX, "EURUSD", "EUR", "USD"),
        (MarketType.FOREX, "GBPUSD", "GBP", "USD"),
    ],
)
def test_instrument_accepts_supported_markets(
    market_type,
    symbol,
    base_asset,
    quote_asset,
):
    instrument = MarketInstrumentCreate(
        symbol=symbol,
        market_type=market_type,
        base_asset=base_asset,
        quote_asset=quote_asset,
        provider="test-provider",
    )

    assert instrument.market_type == market_type
    assert instrument.base_asset == base_asset
    assert instrument.quote_asset == quote_asset


def test_instrument_normalizes_surrounding_whitespace():
    instrument = MarketInstrumentCreate(
        symbol=" BTCUSDT ",
        market_type=MarketType.CRYPTO,
        base_asset=" BTC ",
        quote_asset=" USDT ",
        provider=" test-provider ",
    )

    assert instrument.symbol == "BTCUSDT"
    assert instrument.base_asset == "BTC"
    assert instrument.quote_asset == "USDT"
    assert instrument.provider == "test-provider"


def test_instrument_rejects_identical_assets_case_insensitively():
    with pytest.raises(ValidationError):
        MarketInstrumentCreate(
            symbol="BTCbtc",
            market_type=MarketType.CRYPTO,
            base_asset="BTC",
            quote_asset="btc",
            provider="test-provider",
        )


def test_instrument_rejects_empty_provider():
    with pytest.raises(ValidationError):
        MarketInstrumentCreate(
            symbol="BTCUSDT",
            market_type=MarketType.CRYPTO,
            base_asset="BTC",
            quote_asset="USDT",
            provider="   ",
        )


# ==========================================================
# CANDLE SCHEMA INTEGRITY
# ==========================================================

def test_candle_preserves_decimal_precision():
    candle = make_candle(
        open_price=Decimal("100.12345678"),
        high_price=Decimal("105.12345678"),
        low_price=Decimal("95.12345678"),
        close_price=Decimal("102.12345678"),
    )

    assert candle.open_price == Decimal("100.12345678")
    assert candle.close_price == Decimal("102.12345678")
    assert isinstance(candle.close_price, Decimal)


def test_candle_accepts_zero_volume():
    candle = make_candle(volume=Decimal("0"))

    assert candle.volume == Decimal("0")


@pytest.mark.parametrize(
    "field,value",
    [
        ("instrument_id", 0),
        ("instrument_id", -1),
        ("open_price", Decimal("0")),
        ("high_price", Decimal("0")),
        ("low_price", Decimal("-1")),
        ("close_price", Decimal("0")),
        ("volume", Decimal("-0.01")),
    ],
)
def test_candle_rejects_invalid_numeric_values(field, value):
    with pytest.raises(ValidationError):
        make_candle(**{field: value})


@pytest.mark.parametrize(
    "field,value",
    [
        ("open_time", datetime(2026, 12, 18, 12, 0)),
        ("close_time", datetime(2026, 12, 18, 13, 0)),
    ],
)
def test_candle_rejects_timezone_naive_timestamps(field, value):
    with pytest.raises(ValidationError):
        make_candle(**{field: value})


def test_candle_rejects_zero_duration():
    with pytest.raises(ValidationError):
        make_candle(
            open_time=BASE_TIME,
            close_time=BASE_TIME,
        )


def test_candle_rejects_negative_duration():
    with pytest.raises(ValidationError):
        make_candle(
            open_time=BASE_TIME + timedelta(hours=1),
            close_time=BASE_TIME,
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("high_price", Decimal("99")),
        ("low_price", Decimal("101")),
    ],
)
def test_candle_rejects_inconsistent_ohlc(field, value):
    with pytest.raises(ValidationError):
        make_candle(**{field: value})


def test_candle_rejects_unknown_timeframe():
    with pytest.raises(ValidationError):
        make_candle(timeframe="2h")


# ==========================================================
# TICKER SCHEMA INTEGRITY
# ==========================================================

def test_ticker_preserves_decimal_price_precision():
    ticker = make_ticker(
        last_price=Decimal("1.123456789"),
        bid_price=Decimal("1.123456788"),
        ask_price=Decimal("1.123456790"),
    )

    assert ticker.last_price == Decimal("1.123456789")
    assert isinstance(ticker.last_price, Decimal)


def test_ticker_rejects_invalid_instrument_id():
    with pytest.raises(ValidationError):
        make_ticker(instrument_id=0)


def test_ticker_rejects_zero_last_price():
    with pytest.raises(ValidationError):
        make_ticker(last_price=Decimal("0"))


def test_ticker_rejects_negative_volume():
    with pytest.raises(ValidationError):
        make_ticker(volume=Decimal("-1"))


def test_ticker_accepts_missing_optional_quote_fields():
    ticker = MarketTickerData(
        instrument_id=1,
        provider="test-provider",
        observed_at=BASE_TIME,
        last_price=Decimal("100"),
    )

    assert ticker.bid_price is None
    assert ticker.ask_price is None
    assert ticker.volume is None


def test_ticker_rejects_inverted_bid_ask():
    with pytest.raises(ValidationError):
        make_ticker(
            bid_price=Decimal("102"),
            ask_price=Decimal("101"),
        )


# ==========================================================
# QUALITY VALIDATION INTEGRITY
# ==========================================================

def test_quality_validator_accepts_valid_candle():
    validator = MarketDataQualityValidator()

    result = validator.validate_candle(make_candle())

    assert result.is_valid is True
    assert result.errors == ()
    assert result.status == "valid"


def test_quality_validator_accepts_valid_candle_collection():
    validator = MarketDataQualityValidator()

    first = make_candle()

    second = make_candle(
        open_time=BASE_TIME + timedelta(hours=1),
        close_time=BASE_TIME + timedelta(hours=2),
    )

    result = validator.validate_candles([first, second])

    assert result.is_valid is True
    assert result.errors == ()


def test_quality_validator_detects_same_instrument_duplicate_time():
    validator = MarketDataQualityValidator()

    first = make_candle()
    second = make_candle(
        provider="another-provider",
    )

    result = validator.validate_candles([first, second])

    assert result.is_valid is False
    assert any(
        "duplicate" in error.lower()
        for error in result.errors
    )


def test_quality_validator_detects_duplicate_utc_instants():
    validator = MarketDataQualityValidator()

    first = make_candle()

    equivalent_time = BASE_TIME.astimezone(
        timezone(timedelta(hours=5))
    )

    second = make_candle(
        open_time=equivalent_time,
        close_time=equivalent_time + timedelta(hours=1),
    )

    result = validator.validate_candles([first, second])

    assert result.is_valid is False
    assert any(
        "duplicate" in error.lower()
        for error in result.errors
    )


def test_quality_validator_allows_same_time_for_different_instruments():
    validator = MarketDataQualityValidator()

    first = make_candle(instrument_id=1)
    second = make_candle(instrument_id=2)

    result = validator.validate_candles([first, second])

    assert result.is_valid is True
    assert result.errors == ()


def test_quality_validator_reports_multiple_invalid_candles():
    validator = MarketDataQualityValidator()

    first = make_candle()

    second = make_candle(
        open_time=BASE_TIME,
        close_time=BASE_TIME + timedelta(hours=1),
    )

    result = validator.validate_candles([first, second])

    assert result.is_valid is False
    assert len(result.errors) >= 1


def test_quality_validator_accepts_zero_volume_candle():
    validator = MarketDataQualityValidator()

    result = validator.validate_candle(
        make_candle(volume=Decimal("0"))
    )

    assert result.is_valid is True


def test_quality_validator_accepts_valid_ticker():
    validator = MarketDataQualityValidator()

    result = validator.validate_ticker(
        make_ticker(),
        now=BASE_TIME,
    )

    assert result.is_valid is True
    assert result.errors == ()


def test_quality_validator_rejects_stale_ticker():
    validator = MarketDataQualityValidator(
        max_ticker_age_seconds=60,
    )

    ticker = make_ticker(
        observed_at=BASE_TIME - timedelta(minutes=5),
    )

    result = validator.validate_ticker(
        ticker,
        now=BASE_TIME,
    )

    assert result.is_valid is False
    assert any(
        "stale" in error.lower()
        for error in result.errors
    )


def test_quality_validator_rejects_future_ticker():
    validator = MarketDataQualityValidator(
        max_future_seconds=5,
    )

    ticker = make_ticker(
        observed_at=BASE_TIME + timedelta(minutes=1),
    )

    result = validator.validate_ticker(
        ticker,
        now=BASE_TIME,
    )

    assert result.is_valid is False
    assert any(
        "future" in error.lower()
        for error in result.errors
    )


# ==========================================================
# NORMALIZATION INTEGRITY
# ==========================================================

def test_normalizer_converts_symbol_to_canonical_format():
    normalizer = MarketDataNormalizer()

    assert normalizer.normalize_symbol(" btc-usdt ") == "BTC/USDT"
    assert normalizer.normalize_symbol("eur_usd") == "EUR/USD"


@pytest.mark.parametrize(
    "symbol",
    [
        "",
        "BTC",
        "/USDT",
        "BTC/",
        "BTC/USDT/ETH",
    ],
)
def test_normalizer_rejects_invalid_symbols(symbol):
    with pytest.raises(ValueError):
        MarketDataNormalizer.normalize_symbol(symbol)


def test_normalizer_converts_timestamp_to_utc():
    normalizer = MarketDataNormalizer()

    local_time = datetime(
        2026,
        12,
        18,
        17,
        0,
        tzinfo=timezone(timedelta(hours=5)),
    )

    result = normalizer.normalize_timestamp(local_time)

    assert result == BASE_TIME
    assert result.tzinfo == UTC


def test_normalizer_rejects_naive_timestamp():
    normalizer = MarketDataNormalizer()

    with pytest.raises(ValueError):
        normalizer.normalize_timestamp(
            datetime(2026, 12, 18, 12, 0)
        )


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


def test_normalizer_preserves_decimal_value():
    normalizer = MarketDataNormalizer()

    result = normalizer.normalize_decimal("123.456789123")

    assert result == Decimal("123.456789123")
    assert isinstance(result, Decimal)


def test_normalizer_converts_candle_timestamps_and_provider():
    normalizer = MarketDataNormalizer()

    local_zone = timezone(timedelta(hours=5))

    local_open = datetime(
        2026, 12, 18, 17, 0,
        tzinfo=local_zone,
    )

    candle = make_candle(
        open_time=local_open,
        close_time=local_open + timedelta(hours=1),
        provider=" BINANCE ",
    )

    normalized = normalizer.normalize_candle(candle)

    assert normalized.open_time == BASE_TIME
    assert normalized.close_time == BASE_TIME + timedelta(hours=1)
    assert normalized.provider == "binance"

    # Pydantic schema strips whitespace when the model is created.
    # Normalization returns a separate model and does not mutate it.
    assert candle.provider == "BINANCE"


def test_normalizer_sorts_candles_chronologically():
    normalizer = MarketDataNormalizer()

    older = make_candle(
        open_time=BASE_TIME,
        close_time=BASE_TIME + timedelta(hours=1),
    )

    newer = make_candle(
        open_time=BASE_TIME + timedelta(hours=1),
        close_time=BASE_TIME + timedelta(hours=2),
    )

    result = normalizer.normalize_candles([newer, older])

    assert len(result) == 2
    assert result[0].open_time < result[1].open_time


def test_normalizer_sorts_by_instrument_before_time():
    normalizer = MarketDataNormalizer()

    first = make_candle(
        instrument_id=2,
        open_time=BASE_TIME,
        close_time=BASE_TIME + timedelta(hours=1),
    )

    second = make_candle(
        instrument_id=1,
        open_time=BASE_TIME + timedelta(hours=1),
        close_time=BASE_TIME + timedelta(hours=2),
    )

    result = normalizer.normalize_candles([first, second])

    assert result[0].instrument_id == 1
    assert result[1].instrument_id == 2


def test_normalizer_preserves_candle_count_and_values():
    normalizer = MarketDataNormalizer()

    candles = [
        make_candle(),
        make_candle(
            open_time=BASE_TIME + timedelta(hours=1),
            close_time=BASE_TIME + timedelta(hours=2),
        ),
    ]

    result = normalizer.normalize_candles(candles)

    assert len(result) == len(candles)

    assert [
        candle.close_price for candle in result
    ] == [
        candle.close_price for candle in candles
    ]
    
