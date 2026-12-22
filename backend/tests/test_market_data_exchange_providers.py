
"""Dedicated tests for Coinbase and Kraken market-data providers."""

import asyncio
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import httpx
import pytest

from app.market_data.providers.coinbase import CoinbaseProvider
from app.market_data.providers.errors import ProviderInvalidResponseError
from app.market_data.providers.kraken import KrakenProvider
from app.market_data.schemas import Timeframe, VolumeType


START_TIME = datetime(2024, 1, 1, tzinfo=timezone.utc)
END_TIME = START_TIME + timedelta(hours=2)


def make_client(handler):
    """Create an isolated HTTP client using a mocked transport."""

    return httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    )


def test_coinbase_provider_parses_ticker_response():
    async def scenario():
        def handler(request):
            assert request.url.path.endswith(
                "/products/BTC-USD/ticker"
            )
            return httpx.Response(
                200,
                json={
                    "price": "42000.50",
                    "bid": "41999.50",
                    "ask": "42001.50",
                    "volume": "125.75",
                },
            )

        client = make_client(handler)
        provider = CoinbaseProvider(client=client)

        try:
            ticker = await provider.fetch_ticker(
                instrument_id=1,
                symbol="BTC-USD",
            )

            assert ticker.provider == "coinbase"
            assert ticker.instrument_id == 1
            assert ticker.last_price == Decimal("42000.50")
            assert ticker.bid_price == Decimal("41999.50")
            assert ticker.ask_price == Decimal("42001.50")
            assert ticker.volume == Decimal("125.75")
            assert ticker.volume_type == VolumeType.BASE_VOLUME
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_coinbase_provider_parses_candles_in_ascending_order():
    async def scenario():
        first_timestamp = int(START_TIME.timestamp())
        second_timestamp = first_timestamp + 3600

        def handler(request):
            assert request.url.path.endswith(
                "/products/BTC-USD/candles"
            )
            assert request.url.params["granularity"] == "3600"

            return httpx.Response(
                200,
                json=[
                    [
                        second_timestamp,
                        "105",
                        "110",
                        "106",
                        "108",
                        "20",
                    ],
                    [
                        first_timestamp,
                        "95",
                        "105",
                        "100",
                        "102",
                        "10",
                    ],
                ],
            )

        client = make_client(handler)
        provider = CoinbaseProvider(client=client)

        try:
            candles = await provider.fetch_candles(
                instrument_id=1,
                symbol="BTC-USD",
                timeframe=Timeframe.H1,
                start_time=START_TIME,
                end_time=END_TIME,
                limit=10,
            )

            assert len(candles) == 2
            assert candles[0].open_time == START_TIME
            assert candles[1].open_time == (
                START_TIME + timedelta(hours=1)
            )
            assert candles[0].open_price == Decimal("100")
            assert candles[0].high_price == Decimal("105")
            assert candles[0].low_price == Decimal("95")
            assert candles[0].close_price == Decimal("102")
            assert candles[0].volume == Decimal("10")
            assert all(
                candle.provider == "coinbase"
                for candle in candles
            )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_coinbase_provider_rejects_invalid_ticker_response():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={"unexpected": "response"},
            )

        client = make_client(handler)
        provider = CoinbaseProvider(client=client)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_ticker(
                    instrument_id=1,
                    symbol="BTC-USD",
                )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_kraken_provider_parses_ticker_response():
    async def scenario():
        def handler(request):
            assert request.url.path.endswith("/Ticker")
            assert request.url.params["pair"] == "XBTUSD"

            return httpx.Response(
                200,
                json={
                    "error": [],
                    "result": {
                        "XXBTZUSD": {
                            "c": ["42000.50", "1"],
                            "b": ["41999.50", "2", "2.0"],
                            "a": ["42001.50", "3", "3.0"],
                            "v": ["10.0", "125.75"],
                        },
                        "last": 123456789,
                    },
                },
            )

        client = make_client(handler)
        provider = KrakenProvider(client=client)

        try:
            ticker = await provider.fetch_ticker(
                instrument_id=2,
                symbol="XBTUSD",
            )

            assert ticker.provider == "kraken"
            assert ticker.instrument_id == 2
            assert ticker.last_price == Decimal("42000.50")
            assert ticker.bid_price == Decimal("41999.50")
            assert ticker.ask_price == Decimal("42001.50")
            assert ticker.volume == Decimal("125.75")
            assert ticker.volume_type == VolumeType.BASE_VOLUME
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_kraken_provider_parses_candles():
    async def scenario():
        first_timestamp = int(START_TIME.timestamp())
        second_timestamp = first_timestamp + 3600

        def handler(request):
            assert request.url.path.endswith("/OHLC")
            assert request.url.params["interval"] == "60"

            return httpx.Response(
                200,
                json={
                    "error": [],
                    "result": {
                        "XXBTZUSD": [
                            [
                                second_timestamp,
                                "102",
                                "110",
                                "100",
                                "108",
                                "105",
                                "20",
                                10,
                            ],
                            [
                                first_timestamp,
                                "100",
                                "105",
                                "95",
                                "102",
                                "101",
                                "10",
                                8,
                            ],
                        ],
                        "last": second_timestamp,
                    },
                },
            )

        client = make_client(handler)
        provider = KrakenProvider(client=client)

        try:
            candles = await provider.fetch_candles(
                instrument_id=2,
                symbol="XBTUSD",
                timeframe=Timeframe.H1,
                start_time=START_TIME,
                end_time=END_TIME,
                limit=10,
            )

            assert len(candles) == 2
            assert candles[0].open_time == START_TIME
            assert candles[1].open_time == (
                START_TIME + timedelta(hours=1)
            )
            assert candles[0].open_price == Decimal("100")
            assert candles[0].high_price == Decimal("105")
            assert candles[0].low_price == Decimal("95")
            assert candles[0].close_price == Decimal("102")
            assert candles[0].volume == Decimal("10")
            assert all(
                candle.provider == "kraken"
                for candle in candles
            )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_kraken_provider_excludes_incomplete_current_candle():
    async def scenario():
        now = datetime.now(timezone.utc)

        current_open = now.replace(
            minute=0,
            second=0,
            microsecond=0,
        )

        previous_open = current_open - timedelta(hours=1)

        previous_timestamp = int(previous_open.timestamp())
        current_timestamp = int(current_open.timestamp())

        def handler(request):
            assert request.url.path.endswith("/OHLC")
            assert request.url.params["interval"] == "60"

            return httpx.Response(
                200,
                json={
                    "error": [],
                    "result": {
                        "XXBTZUSD": [
                            [
                                previous_timestamp,
                                "100",
                                "105",
                                "95",
                                "102",
                                "101",
                                "10",
                                8,
                            ],
                            [
                                current_timestamp,
                                "102",
                                "110",
                                "100",
                                "108",
                                "105",
                                "20",
                                10,
                            ],
                        ],
                        "last": current_timestamp,
                    },
                },
            )

        client = make_client(handler)
        provider = KrakenProvider(client=client)

        try:
            candles = await provider.fetch_candles(
                instrument_id=2,
                symbol="XBTUSD",
                timeframe=Timeframe.H1,
                start_time=previous_open,
                end_time=current_open + timedelta(hours=1),
                limit=10,
            )

            assert len(candles) == 1
            assert candles[0].open_time == previous_open
            assert candles[0].close_time == current_open
            assert candles[0].provider == "kraken"

        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_kraken_provider_rejects_api_error_response():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "error": ["EQuery:Invalid asset pair"],
                    "result": {},
                },
            )

        client = make_client(handler)
        provider = KrakenProvider(client=client)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_ticker(
                    instrument_id=2,
                    symbol="INVALIDPAIR",
                )
        finally:
            await client.aclose()

    asyncio.run(scenario())


def test_kraken_provider_rejects_invalid_candle_row():
    async def scenario():
        def handler(request):
            return httpx.Response(
                200,
                json={
                    "error": [],
                    "result": {
                        "XXBTZUSD": [
                            [int(START_TIME.timestamp()), "100"]
                        ],
                        "last": 123456789,
                    },
                },
            )

        client = make_client(handler)
        provider = KrakenProvider(client=client)

        try:
            with pytest.raises(ProviderInvalidResponseError):
                await provider.fetch_candles(
                    instrument_id=2,
                    symbol="XBTUSD",
                    timeframe=Timeframe.H1,
                    start_time=START_TIME,
                    end_time=END_TIME,
                    limit=10,
                )
        finally:
            await client.aclose()

    asyncio.run(scenario())
    
