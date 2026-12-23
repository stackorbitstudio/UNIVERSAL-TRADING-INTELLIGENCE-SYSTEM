"""Tests for the Twelve Data Forex market-data provider."""

import asyncio
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import httpx
import pytest

from app.market_data.providers.errors import (
    MarketDataProviderError,
    ProviderAuthenticationError,
    ProviderInvalidResponseError,
    ProviderRateLimitError,
)
from app.market_data.providers.twelvedata import TwelveDataProvider
from app.market_data.providers.twelvedata_config import TwelveDataConfig
from app.market_data.schemas import Timeframe, VolumeType


NOW = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)


def make_config(**overrides):
    values = {
        "api_key": "test-api-key",
        "request_timeout_seconds": 5.0,
        "max_candles_per_request": 100,
    }
    values.update(overrides)
    return TwelveDataConfig(**values)


def make_provider(handler):
    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )
    provider = TwelveDataProvider(
        config=make_config(),
        client=client,
    )
    return provider, client


def test_provider_has_expected_name():
    provider = TwelveDataProvider(
        config=make_config()
    )

    assert provider.provider_name == "twelvedata"

    asyncio.run(provider.close())


def test_config_requires_api_key():
    with pytest.raises(ValueError, match="TWELVEDATA_API_KEY"):
        TwelveDataConfig(api_key="")


def test_config_rejects_non_https_url():
    with pytest.raises(ValueError, match="HTTPS"):
        make_config(base_url="http://api.example.com")


def test_config_rejects_invalid_timeout():
    with pytest.raises(ValueError, match="timeout"):
        make_config(request_timeout_seconds=0)


def test_config_rejects_invalid_candle_limit():
    with pytest.raises(ValueError, match="candle limit"):
        make_config(max_candles_per_request=5001)


def test_provider_normalizes_forex_symbol():
    assert (
        TwelveDataProvider._normalize_symbol("EURUSD")
        == "EUR/USD"
    )
    assert (
        TwelveDataProvider._normalize_symbol(" eur/usd ")
        == "EUR/USD"
    )


@pytest.mark.parametrize(
    "symbol",
    [
        "",
        "EUR",
        "EURUSDX",
        "EUR/USD/GBP",
        "123456",
        "EUR-USD",
    ],
)
def test_provider_rejects_invalid_forex_symbol(symbol):
    with pytest.raises(ValueError):
        TwelveDataProvider._normalize_symbol(symbol)


def test_provider_fetches_ticker():
    async def scenario():
        def handler(request):
            assert request.url.path.endswith("/quote")
            assert request.url.params["symbol"] == "EUR/USD"
            assert request.url.params["apikey"] == "test-api-key"

            return httpx.Response(
                200,
                json={
                    "symbol": "EUR/USD",
                    "close": "1.08450",
                    "bid": "1.08440",
                    "ask": "1.08460",
                    "datetime": "2026-12-23 12:00:00",
                },
            )

        provider, client = make_provider(handler)

        try:
            ticker = await provider.fetch_ticker(
                instrument_id=7,
                symbol="EURUSD",
            )

            assert ticker.instrument_id == 7
            assert ticker.provider == "twelvedata"
            assert ticker.last_price == Decimal("1.08450")
            assert ticker.bid_price == Decimal("1.08440")
            assert ticker.ask_price == Decimal("1.08460")
            assert ticker.observed_at == NOW
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_accepts_quote_without_optional_fields():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "close": "1.085",
                },
            )

        provider, client = make_provider(handler)

        try:
            ticker = await provider.fetch_ticker(7, "EUR/USD")

            assert ticker.last_price == Decimal("1.085")
            assert ticker.bid_price is None
            assert ticker.ask_price is None
            assert ticker.volume is None
            assert ticker.volume_type == VolumeType.UNKNOWN
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_rejects_quote_without_price():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={"symbol": "EUR/USD"},
            )

        provider, client = make_provider(handler)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_ticker(7, "EUR/USD")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_rejects_invalid_numeric_quote():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={"close": "NaN"},
            )

        provider, client = make_provider(handler)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_ticker(7, "EUR/USD")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_maps_authentication_error():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "code": 401,
                    "message": "Invalid API key",
                },
            )

        provider, client = make_provider(handler)

        try:
            with pytest.raises(ProviderAuthenticationError):
                await provider.fetch_ticker(7, "EUR/USD")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_maps_rate_limit_error():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "code": 429,
                    "message": "Rate limit exceeded",
                },
            )

        provider, client = make_provider(handler)

        try:
            with pytest.raises(ProviderRateLimitError):
                await provider.fetch_ticker(7, "EUR/USD")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_maps_other_api_errors():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "code": 400,
                    "message": "Invalid symbol",
                },
            )

        provider, client = make_provider(handler)

        try:
            with pytest.raises(MarketDataProviderError):
                await provider.fetch_ticker(7, "EUR/USD")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_rejects_http_error_response():
    async def scenario():
        def handler(request):
            return httpx.Response(
                500,
                json={"message": "Server error"},
            )

        provider, client = make_provider(handler)

        try:
            with pytest.raises(MarketDataProviderError):
                await provider.fetch_ticker(7, "EUR/USD")
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_fetches_historical_candles():
    async def scenario():
        start = NOW - timedelta(hours=2)
        end = NOW

        def handler(request):
            assert request.url.path.endswith("/time_series")
            assert request.url.params["symbol"] == "EUR/USD"
            assert request.url.params["interval"] == "1h"
            assert request.url.params["apikey"] == "test-api-key"

            return httpx.Response(
                200,
                json={
                    "values": [
                        {
                            "datetime": "2026-12-23 10:00:00",
                            "open": "1.0800",
                            "high": "1.0900",
                            "low": "1.0700",
                            "close": "1.0850",
                            "volume": "120",
                        },
                        {
                            "datetime": "2026-12-23 11:00:00",
                            "open": "1.0850",
                            "high": "1.0950",
                            "low": "1.0800",
                            "close": "1.0900",
                            "volume": "150",
                        },
                    ]
                },
            )

        provider, client = make_provider(handler)

        try:
            candles = await provider.fetch_candles(
                instrument_id=7,
                symbol="EURUSD",
                timeframe=Timeframe.H1,
                start_time=start,
                end_time=end,
                limit=10,
            )

            assert len(candles) == 2
            assert candles[0].instrument_id == 7
            assert candles[0].provider == "twelvedata"
            assert candles[0].open_price == Decimal("1.0800")
            assert candles[0].high_price == Decimal("1.0900")
            assert candles[0].low_price == Decimal("1.0700")
            assert candles[0].close_price == Decimal("1.0850")
            assert candles[0].volume == Decimal("120")
            assert candles[0].volume_type == VolumeType.TICK_VOLUME
            assert candles[0].close_time == (
                candles[0].open_time + timedelta(hours=1)
            )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_handles_missing_candle_volume():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "values": [
                        {
                            "datetime": "2026-12-23 11:00:00",
                            "open": "1.0800",
                            "high": "1.0900",
                            "low": "1.0700",
                            "close": "1.0850",
                        }
                    ]
                },
            )

        provider, client = make_provider(handler)

        try:
            candles = await provider.fetch_candles(
                7,
                "EUR/USD",
                Timeframe.H1,
                NOW - timedelta(hours=2),
                NOW,
                10,
            )

            assert len(candles) == 1
            assert candles[0].volume == Decimal("0")
            assert candles[0].volume_type == VolumeType.UNKNOWN
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_sorts_candles_chronologically():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "values": [
                        {
                            "datetime": "2026-12-23 11:00:00",
                            "open": "1.1",
                            "high": "1.2",
                            "low": "1.0",
                            "close": "1.15",
                        },
                        {
                            "datetime": "2026-12-23 10:00:00",
                            "open": "1.0",
                            "high": "1.1",
                            "low": "0.9",
                            "close": "1.05",
                        },
                    ]
                },
            )

        provider, client = make_provider(handler)

        try:
            candles = await provider.fetch_candles(
                7,
                "EUR/USD",
                Timeframe.H1,
                NOW - timedelta(hours=2),
                NOW,
                10,
            )

            assert len(candles) == 2
            assert candles[0].open_time < candles[1].open_time
        finally:
            await client.aclose()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "start_time,end_time",
    [
        (
            datetime(2026, 12, 23, 10, 0),
            NOW,
        ),
        (
            NOW - timedelta(hours=1),
            datetime(2026, 12, 23, 12, 0),
        ),
        (
            NOW,
            NOW,
        ),
        (
            NOW,
            NOW - timedelta(hours=1),
        ),
    ],
)
def test_provider_rejects_invalid_candle_time_range(
    start_time,
    end_time,
):
    async def scenario():
        provider = TwelveDataProvider(config=make_config())

        try:
            with pytest.raises(ValueError):
                await provider.fetch_candles(
                    7,
                    "EUR/USD",
                    Timeframe.H1,
                    start_time,
                    end_time,
                    10,
                )
        finally:
            await provider.close()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "limit",
    [
        0,
        -1,
        101,
        True,
        1.5,
    ],
)
def test_provider_rejects_invalid_candle_limit(limit):
    async def scenario():
        provider = TwelveDataProvider(config=make_config())

        try:
            with pytest.raises(ValueError):
                await provider.fetch_candles(
                    7,
                    "EUR/USD",
                    Timeframe.H1,
                    NOW - timedelta(hours=2),
                    NOW,
                    limit,
                )
        finally:
            await provider.close()

    asyncio.run(scenario())


def test_provider_rejects_invalid_candle_response_structure():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={"unexpected": "response"},
            )

        provider, client = make_provider(handler)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_candles(
                    7,
                    "EUR/USD",
                    Timeframe.H1,
                    NOW - timedelta(hours=2),
                    NOW,
                    10,
                )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_rejects_duplicate_candle_timestamps():
    async def scenario():
        row = {
            "datetime": "2026-12-23 11:00:00",
            "open": "1.0",
            "high": "1.2",
            "low": "0.9",
            "close": "1.1",
        }

        def handler(request):
            return httpx.Response(
                200,
                json={"values": [row, row]},
            )

        provider, client = make_provider(handler)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_candles(
                    7,
                    "EUR/USD",
                    Timeframe.H1,
                    NOW - timedelta(hours=2),
                    NOW,
                    10,
                )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_provider_does_not_close_injected_http_client():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={"close": "1.085"},
            )

        provider, client = make_provider(handler)

        await provider.close()

        assert client.is_closed is False

        await client.aclose()

    asyncio.run(scenario())


def test_provider_closes_owned_http_client():
    async def scenario():
        provider = TwelveDataProvider(config=make_config())

        client = provider.client

        await provider.close()

        assert client.is_closed is True

    asyncio.run(scenario())
