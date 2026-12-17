
"""Focused tests for UTIS technical analysis indicators."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.analysis.indicators.atr import ATRIndicator
from app.analysis.indicators.base import IndicatorConfig
from app.analysis.indicators.bollinger_bands import (
    BollingerBandsIndicator,
)
from app.analysis.indicators.ema import EMAIndicator
from app.analysis.indicators.macd import MACDIndicator
from app.analysis.indicators.rsi import RSIIndicator
from app.analysis.indicators.sma import SMAIndicator
from app.analysis.models import AnalysisInput, OHLCV


D = Decimal


def make_candles(closes):
    """Create deterministic valid OHLCV candles."""

    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    candles = []

    for index, raw_close in enumerate(closes):
        close = D(str(raw_close))
        previous = (
            D(str(closes[index - 1]))
            if index > 0
            else close
        )

        high = max(previous, close) + D("1")
        low = min(previous, close) - D("1")

        candles.append(
            OHLCV(
                timestamp=start + timedelta(hours=index),
                open=previous,
                high=high,
                low=low,
                close=close,
                volume=D("1000"),
            )
        )

    return tuple(candles)


def make_input(closes):
    """Build a valid analysis input dataset."""

    return AnalysisInput(
        instrument_id="test-instrument",
        symbol="BTCUSDT",
        market="crypto",
        timeframe="1h",
        candles=make_candles(closes),
    )


def values(result):
    """Extract Decimal values from indicator results."""

    return [item.value for item in result]


# ---------------------------------------------------------
# Configuration tests
# ---------------------------------------------------------


def test_indicator_config_rejects_zero_period():
    with pytest.raises(ValueError):
        IndicatorConfig(period=0)


def test_indicator_config_rejects_negative_period():
    with pytest.raises(ValueError):
        IndicatorConfig(period=-1)


@pytest.mark.parametrize(
    "indicator_factory",
    [
        lambda: SMAIndicator(period=0),
        lambda: EMAIndicator(period=0),
        lambda: RSIIndicator(period=0),
        lambda: ATRIndicator(period=0),
        lambda: BollingerBandsIndicator(period=0),
    ],
)
def test_indicators_reject_invalid_period(indicator_factory):
    with pytest.raises(ValueError):
        indicator_factory()


def test_macd_rejects_invalid_period_order():
    with pytest.raises(ValueError):
        MACDIndicator(
            fast_period=26,
            slow_period=12,
            signal_period=9,
        )


def test_macd_rejects_zero_signal_period():
    with pytest.raises(ValueError):
        MACDIndicator(signal_period=0)


def test_bollinger_bands_rejects_zero_deviations():
    with pytest.raises(ValueError):
        BollingerBandsIndicator(
            period=5,
            standard_deviations=D("0"),
        )


# ---------------------------------------------------------
# SMA tests
# ---------------------------------------------------------


def test_sma_calculates_expected_values():
    data = make_input([10, 20, 30, 40, 50])

    result = SMAIndicator(period=3).calculate(data)

    assert values(result) == [
        D("20"),
        D("30"),
        D("40"),
    ]


def test_sma_returns_correct_number_of_values():
    data = make_input([10, 20, 30, 40, 50, 60])

    result = SMAIndicator(period=3).calculate(data)

    assert len(result) == 4


def test_sma_first_value_uses_period_end_timestamp():
    data = make_input([10, 20, 30, 40])

    result = SMAIndicator(period=3).calculate(data)

    assert result[0].timestamp == data.candles[2].timestamp


def test_sma_rejects_insufficient_history():
    data = make_input([10, 20])

    with pytest.raises(ValueError):
        SMAIndicator(period=3).calculate(data)


def test_sma_constant_prices_remain_constant():
    data = make_input([25, 25, 25, 25, 25])

    result = SMAIndicator(period=3).calculate(data)

    assert values(result) == [
        D("25"),
        D("25"),
        D("25"),
    ]


# ---------------------------------------------------------
# EMA tests
# ---------------------------------------------------------


def test_ema_uses_sma_initial_seed():
    data = make_input([10, 20, 30, 40])

    result = EMAIndicator(period=3).calculate(data)

    assert result[0].value == D("20")


def test_ema_calculates_expected_next_value():
    data = make_input([10, 20, 30, 40])

    result = EMAIndicator(period=3).calculate(data)

    assert result[1].value == D("30")


def test_ema_returns_correct_number_of_values():
    data = make_input([10, 20, 30, 40, 50])

    result = EMAIndicator(period=3).calculate(data)

    assert len(result) == 3


def test_ema_rejects_insufficient_history():
    data = make_input([10, 20])

    with pytest.raises(ValueError):
        EMAIndicator(period=3).calculate(data)


def test_ema_constant_prices_remain_constant():
    data = make_input([50, 50, 50, 50, 50])

    result = EMAIndicator(period=3).calculate(data)

    assert all(item.value == D("50") for item in result)


# ---------------------------------------------------------
# RSI tests
# ---------------------------------------------------------


def test_rsi_returns_one_hundred_for_only_gains():
    data = make_input([10, 11, 12, 13, 14])

    result = RSIIndicator(period=3).calculate(data)

    assert result
    assert all(item.value == D("100") for item in result)


def test_rsi_returns_zero_for_only_losses():
    data = make_input([14, 13, 12, 11, 10])

    result = RSIIndicator(period=3).calculate(data)

    assert result
    assert all(item.value == D("0") for item in result)


def test_rsi_returns_fifty_for_constant_prices():
    data = make_input([10, 10, 10, 10, 10])

    result = RSIIndicator(period=3).calculate(data)

    assert result
    assert all(item.value == D("50") for item in result)


def test_rsi_values_stay_between_zero_and_one_hundred():
    data = make_input(
        [10, 12, 11, 14, 13, 15, 12, 16, 14, 18]
    )

    result = RSIIndicator(period=3).calculate(data)

    assert result

    for item in result:
        assert D("0") <= item.value <= D("100")


def test_rsi_rejects_insufficient_history():
    data = make_input([10, 11, 12])

    with pytest.raises(ValueError):
        RSIIndicator(period=3).calculate(data)


def test_rsi_first_value_timestamp_is_period_plus_one_candle():
    data = make_input([10, 11, 12, 13, 14])

    result = RSIIndicator(period=3).calculate(data)

    assert result[0].timestamp == data.candles[3].timestamp


# ---------------------------------------------------------
# MACD tests
# ---------------------------------------------------------


def test_macd_returns_three_components_per_output():
    data = make_input(
        list(range(100, 140))
    )

    result = MACDIndicator(
        fast_period=3,
        slow_period=5,
        signal_period=2,
    ).calculate(data)

    assert result
    assert len(result) % 3 == 0


def test_macd_component_names_are_correct():
    data = make_input(
        list(range(100, 140))
    )

    result = MACDIndicator(
        fast_period=3,
        slow_period=5,
        signal_period=2,
    ).calculate(data)

    names = {item.name for item in result}

    assert names == {
        "macd_line",
        "macd_signal",
        "macd_histogram",
    }


def test_macd_histogram_equals_line_minus_signal():
    data = make_input(
        list(range(100, 140))
    )

    result = MACDIndicator(
        fast_period=3,
        slow_period=5,
        signal_period=2,
    ).calculate(data)

    for index in range(0, len(result), 3):
        line = result[index]
        signal = result[index + 1]
        histogram = result[index + 2]

        assert line.name == "macd_line"
        assert signal.name == "macd_signal"
        assert histogram.name == "macd_histogram"

        assert histogram.value == line.value - signal.value


def test_macd_rejects_insufficient_history():
    data = make_input([10, 11, 12, 13, 14])

    with pytest.raises(ValueError):
        MACDIndicator(
            fast_period=3,
            slow_period=5,
            signal_period=3,
        ).calculate(data)


# ---------------------------------------------------------
# ATR tests
# ---------------------------------------------------------


def test_atr_calculates_expected_true_range_average():
    data = make_input([10, 10, 10, 10])

    result = ATRIndicator(period=2).calculate(data)

    assert result
    assert result[0].value == D("2")


def test_atr_returns_correct_number_of_values():
    data = make_input([10, 11, 12, 13, 14, 15])

    result = ATRIndicator(period=2).calculate(data)

    assert len(result) == 4


def test_atr_values_are_non_negative():
    data = make_input([10, 12, 11, 14, 13, 15])

    result = ATRIndicator(period=2).calculate(data)

    assert result
    assert all(item.value >= 0 for item in result)


def test_atr_rejects_insufficient_history():
    data = make_input([10, 11])

    with pytest.raises(ValueError):
        ATRIndicator(period=2).calculate(data)


def test_atr_first_value_timestamp_is_period_plus_one_candle():
    data = make_input([10, 11, 12, 13])

    result = ATRIndicator(period=2).calculate(data)

    assert result[0].timestamp == data.candles[2].timestamp


# ---------------------------------------------------------
# Bollinger Bands tests
# ---------------------------------------------------------


def test_bollinger_bands_return_five_components_per_candle():
    data = make_input([10, 11, 12, 13, 14])

    result = BollingerBandsIndicator(period=3).calculate(data)

    assert len(result) == 15


def test_bollinger_bands_component_names_are_correct():
    data = make_input([10, 11, 12, 13])

    result = BollingerBandsIndicator(period=3).calculate(data)

    names = {item.name for item in result}

    assert names == {
        "bollinger_middle",
        "bollinger_upper",
        "bollinger_lower",
        "bollinger_bandwidth",
        "bollinger_percent_b",
    }


def test_bollinger_middle_band_matches_sma():
    data = make_input([10, 20, 30, 40])

    result = BollingerBandsIndicator(period=3).calculate(data)

    middle_values = [
        item.value
        for item in result
        if item.name == "bollinger_middle"
    ]

    assert middle_values == [
        D("20"),
        D("30"),
    ]


def test_bollinger_upper_band_is_above_lower_band():
    data = make_input([10, 12, 11, 14, 13, 15])

    result = BollingerBandsIndicator(period=3).calculate(data)

    for index in range(0, len(result), 5):
        components = result[index:index + 5]

        upper = next(
            item.value
            for item in components
            if item.name == "bollinger_upper"
        )

        lower = next(
            item.value
            for item in components
            if item.name == "bollinger_lower"
        )

        assert upper >= lower


def test_bollinger_constant_prices_have_zero_bandwidth():
    data = make_input([50, 50, 50, 50, 50])

    result = BollingerBandsIndicator(period=3).calculate(data)

    bandwidths = [
        item.value
        for item in result
        if item.name == "bollinger_bandwidth"
    ]

    assert bandwidths
    assert all(value == 0 for value in bandwidths)


def test_bollinger_constant_prices_percent_b_is_half():
    data = make_input([50, 50, 50, 50])

    result = BollingerBandsIndicator(period=3).calculate(data)

    percent_b = [
        item.value
        for item in result
        if item.name == "bollinger_percent_b"
    ]

    assert percent_b
    assert all(value == D("0.5") for value in percent_b)


def test_bollinger_rejects_insufficient_history():
    data = make_input([10, 11])

    with pytest.raises(ValueError):
        BollingerBandsIndicator(period=3).calculate(data)


# ---------------------------------------------------------
# General indicator output tests
# ---------------------------------------------------------


@pytest.mark.parametrize(
    "indicator_factory,minimum",
    [
        (lambda: SMAIndicator(period=3), 3),
        (lambda: EMAIndicator(period=3), 3),
        (lambda: RSIIndicator(period=3), 4),
        (lambda: ATRIndicator(period=3), 4),
    ],
)
def test_indicator_output_timestamps_are_ordered(
    indicator_factory,
    minimum,
):
    data = make_input(
        list(range(100, 100 + minimum + 5))
    )

    result = indicator_factory().calculate(data)

    timestamps = [
        item.timestamp
        for item in result
    ]

    assert timestamps == sorted(timestamps)


def test_indicator_values_use_decimal():
    data = make_input([10, 11, 12, 13, 14])

    indicators = [
        SMAIndicator(period=3),
        EMAIndicator(period=3),
        RSIIndicator(period=3),
        ATRIndicator(period=2),
    ]

    for indicator in indicators:
        result = indicator.calculate(data)

        assert result

        for item in result:
            assert isinstance(item.value, Decimal)
