
"""Tests for exchange-specific market symbol and timeframe mapping."""

import pytest

from app.market_data.providers.symbol_mapper import (
    MarketSymbol,
    SymbolMapper,
)
from app.market_data.schemas import Timeframe
from app.market_data.timeframe_mapper import TimeframeMapper


@pytest.fixture
def symbol_mapper():
    return SymbolMapper()


@pytest.mark.parametrize(
    ("exchange", "symbol", "expected"),
    [
        ("binance", "BTC/USDT", "BTCUSDT"),
        ("binance", "eth-usdt", "ETHUSDT"),
        ("coinbase", "BTC/USDT", "BTC-USDT"),
        ("coinbase", "eth-usd", "ETH-USD"),
        ("kraken", "BTC/USD", "XBTUSD"),
        ("kraken", "ETH/USD", "ETHUSD"),
    ],
)
def test_symbol_mapper_returns_exchange_symbol(
    symbol_mapper,
    exchange,
    symbol,
    expected,
):
    result = symbol_mapper.map_symbol(exchange, symbol)

    assert isinstance(result, MarketSymbol)
    assert result.exchange_symbol == expected


def test_symbol_mapper_returns_normalized_symbol(symbol_mapper):
    result = symbol_mapper.map_symbol(
        "binance",
        " btc-usdt ",
    )

    assert result.base_asset == "BTC"
    assert result.quote_asset == "USDT"
    assert result.normalized_symbol == "BTC/USDT"


def test_symbol_mapper_accepts_all_supported_separators(
    symbol_mapper,
):
    expected = "BTCUSDT"

    for symbol in ("BTC/USDT", "BTC-USDT", "BTC_USDT"):
        result = symbol_mapper.map_symbol("binance", symbol)
        assert result.exchange_symbol == expected


def test_symbol_mapper_applies_custom_mapping():
    mapper = SymbolMapper(
        custom_mappings={
            "kraken": {
                "BTC/USD": "XXBTZUSD",
            },
        },
    )

    result = mapper.map_symbol("kraken", "BTC/USD")

    assert result.exchange_symbol == "XXBTZUSD"


@pytest.mark.parametrize(
    "symbol",
    [
        "",
        "BTC",
        "BTC/USDT/ETH",
        "/USDT",
        "BTC/",
        "BTC//USDT",
    ],
)
def test_symbol_mapper_rejects_invalid_symbols(
    symbol_mapper,
    symbol,
):
    with pytest.raises(ValueError):
        symbol_mapper.map_symbol("binance", symbol)


def test_symbol_mapper_rejects_unsupported_exchange(
    symbol_mapper,
):
    with pytest.raises(ValueError, match="Unsupported exchange"):
        symbol_mapper.map_symbol("unknown", "BTC/USDT")


def test_symbol_mapper_rejects_empty_custom_mapping():
    mapper = SymbolMapper(
        custom_mappings={
            "kraken": {
                "BTC/USD": "   ",
            },
        },
    )

    with pytest.raises(
        ValueError,
        match="Mapped exchange symbol cannot be empty",
    ):
        mapper.map_symbol("kraken", "BTC/USD")


@pytest.mark.parametrize(
    ("exchange", "timeframe", "expected"),
    [
        ("binance", Timeframe.M1, "1m"),
        ("binance", Timeframe.M5, "5m"),
        ("binance", Timeframe.M15, "15m"),
        ("binance", Timeframe.M30, "30m"),
        ("binance", Timeframe.H1, "1h"),
        ("binance", Timeframe.H4, "4h"),
        ("binance", Timeframe.D1, "1d"),
        ("binance", Timeframe.W1, "1w"),
        ("coinbase", Timeframe.M1, 60),
        ("coinbase", Timeframe.M5, 300),
        ("coinbase", Timeframe.M15, 900),
        ("coinbase", Timeframe.H1, 3600),
        ("coinbase", Timeframe.D1, 86400),
        ("kraken", Timeframe.M1, 1),
        ("kraken", Timeframe.M5, 5),
        ("kraken", Timeframe.M15, 15),
        ("kraken", Timeframe.M30, 30),
        ("kraken", Timeframe.H1, 60),
        ("kraken", Timeframe.H4, 240),
        ("kraken", Timeframe.D1, 1440),
        ("kraken", Timeframe.W1, 10080),
    ],
)
def test_timeframe_mapper_returns_correct_exchange_interval(
    exchange,
    timeframe,
    expected,
):
    assert TimeframeMapper.map(exchange, timeframe) == expected


@pytest.mark.parametrize(
    "timeframe",
    [
        Timeframe.M30,
        Timeframe.H4,
        Timeframe.W1,
    ],
)
def test_coinbase_rejects_unsupported_timeframes(timeframe):
    with pytest.raises(
        ValueError,
        match="coinbase does not support timeframe",
    ):
        TimeframeMapper.map("coinbase", timeframe)


def test_timeframe_mapper_accepts_case_insensitive_exchange_name():
    assert TimeframeMapper.map(
        " BINANCE ",
        Timeframe.H1,
    ) == "1h"


def test_timeframe_mapper_rejects_unsupported_exchange():
    with pytest.raises(
        ValueError,
        match="Unsupported exchange",
    ):
        TimeframeMapper.map("unknown", Timeframe.H1)
        
