
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

import httpx

from app.market_data.providers.base import MarketDataProvider
from app.market_data.providers.binance_config import BinanceConfig
from app.market_data.providers.http_client import create_http_client
from app.market_data.providers.http_request import get_json
from app.market_data.schemas import (
    MarketCandleCreate,
    MarketTickerData,
    Timeframe,
    VolumeType,
)


class BinanceProvider(MarketDataProvider):
    """Read-only Binance public market-data provider."""

    def __init__(
        self,
        config: BinanceConfig | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.config = config or BinanceConfig()
        self.client = client or create_http_client()
        self._owns_client = client is None

    @property
    def provider_name(self) -> str:
        return "binance"

    async def fetch_ticker(
        self,
        instrument_id: int,
        symbol: str,
    ) -> MarketTickerData:
        data = await get_json(
            client=self.client,
            url=f"{self.config.base_url}/api/v3/ticker/24hr",
            provider_name=self.provider_name,
            params={"symbol": symbol.upper()},
        )

        if not isinstance(data, dict):
            raise ValueError("Unexpected Binance ticker response.")

        try:
            return MarketTickerData(
                instrument_id=instrument_id,
                provider=self.provider_name,
                observed_at=datetime.fromtimestamp(
                    int(data["closeTime"]) / 1000,
                    tz=timezone.utc,
                ),
                last_price=Decimal(str(data["lastPrice"])),
                bid_price=Decimal(str(data["bidPrice"])),
                ask_price=Decimal(str(data["askPrice"])),
                volume=Decimal(str(data["volume"])),
                volume_type=VolumeType.BASE_VOLUME,
            )
        except (KeyError, ValueError, TypeError, InvalidOperation) as error:
            raise ValueError(
                "Invalid ticker data received from Binance."
            ) from error

    async def fetch_candles(
        self,
        instrument_id: int,
        symbol: str,
        timeframe: Timeframe,
        start_time: datetime,
        end_time: datetime,
        limit: int = 500,
    ) -> list[MarketCandleCreate]:
        if start_time.tzinfo is None or end_time.tzinfo is None:
            raise ValueError("Candle dates must include a timezone.")

        if end_time <= start_time:
            raise ValueError("end_time must be later than start_time.")

        if not 1 <= limit <= self.config.max_candles_per_request:
            raise ValueError("Invalid Binance candle request limit.")

        data = await get_json(
            client=self.client,
            url=f"{self.config.base_url}/api/v3/klines",
            provider_name=self.provider_name,
            params={
                "symbol": symbol.upper(),
                "interval": timeframe.value,
                "startTime": int(start_time.timestamp() * 1000),
                "endTime": int(end_time.timestamp() * 1000),
                "limit": limit,
            },
        )

        if not isinstance(data, list):
            raise ValueError("Unexpected Binance candle response.")

        candles = []

        try:
            for item in data:
                if not isinstance(item, list) or len(item) < 6:
                    raise ValueError("Invalid Binance candle row.")

                open_time = datetime.fromtimestamp(
                    int(item[0]) / 1000,
                    tz=timezone.utc,
                )

                close_time = datetime.fromtimestamp(
                    int(item[6]) / 1000,
                    tz=timezone.utc,
                ) + timedelta(milliseconds=1)

                candles.append(
                    MarketCandleCreate(
                        instrument_id=instrument_id,
                        timeframe=timeframe,
                        open_time=open_time,
                        close_time=close_time,
                        open_price=Decimal(str(item[1])),
                        high_price=Decimal(str(item[2])),
                        low_price=Decimal(str(item[3])),
                        close_price=Decimal(str(item[4])),
                        volume=Decimal(str(item[5])),
                        volume_type=VolumeType.BASE_VOLUME,
                        provider=self.provider_name,
                    )
                )

        except (ValueError, TypeError, InvalidOperation, IndexError) as error:
            raise ValueError(
                "Unable to validate Binance candle data."
            ) from error

        return candles

    async def close(self) -> None:
        if self._owns_client and not self.client.is_closed:
            await self.client.aclose()
