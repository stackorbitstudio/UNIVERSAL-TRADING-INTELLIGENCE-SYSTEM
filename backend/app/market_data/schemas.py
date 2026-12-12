
"""Validated request and response schemas for market-data operations."""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class MarketType(str, Enum):
    CRYPTO = "crypto"
    FOREX = "forex"


class Timeframe(str, Enum):
    M1 = "1m"
    M5 = "5m"
    M15 = "15m"
    M30 = "30m"
    H1 = "1h"
    H4 = "4h"
    D1 = "1d"
    W1 = "1w"


class VolumeType(str, Enum):
    PROVIDER_REPORTED = "provider_reported"
    BASE_VOLUME = "base_volume"
    QUOTE_VOLUME = "quote_volume"
    TICK_VOLUME = "tick_volume"
    UNKNOWN = "unknown"


NonEmptyText = Annotated[str, Field(min_length=1, max_length=100)]
PositivePrice = Annotated[Decimal, Field(gt=0)]
NonNegativeVolume = Annotated[Decimal, Field(ge=0)]


class MarketInstrumentCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    symbol: Annotated[str, Field(min_length=1, max_length=50)]
    market_type: MarketType
    base_asset: Annotated[str, Field(min_length=1, max_length=30)]
    quote_asset: Annotated[str, Field(min_length=1, max_length=30)]
    provider: NonEmptyText
    is_active: bool = True

    @field_validator("symbol", "base_asset", "quote_asset", "provider")
    @classmethod
    def normalize_identifiers(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank.")
        return value

    @model_validator(mode="after")
    def validate_assets(self):
        if self.base_asset.casefold() == self.quote_asset.casefold():
            raise ValueError("Base and quote assets must be different.")
        return self


class MarketInstrumentRead(MarketInstrumentCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class MarketCandleCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    instrument_id: Annotated[int, Field(gt=0)]
    timeframe: Timeframe
    open_time: datetime
    close_time: datetime
    open_price: PositivePrice
    high_price: PositivePrice
    low_price: PositivePrice
    close_price: PositivePrice
    volume: NonNegativeVolume
    volume_type: VolumeType = VolumeType.PROVIDER_REPORTED
    provider: NonEmptyText

    @field_validator("open_time", "close_time")
    @classmethod
    def require_timezone_aware_datetime(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Candle timestamps must include a timezone.")
        return value

    @field_validator("provider")
    @classmethod
    def validate_provider(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Provider cannot be blank.")
        return value

    @model_validator(mode="after")
    def validate_candle(self):
        if self.close_time <= self.open_time:
            raise ValueError("close_time must be later than open_time.")

        if self.high_price < max(
            self.open_price,
            self.close_price,
            self.low_price,
        ):
            raise ValueError("high_price must be the highest candle price.")

        if self.low_price > min(
            self.open_price,
            self.close_price,
            self.high_price,
        ):
            raise ValueError("low_price must be the lowest candle price.")

        return self


class MarketCandleRead(MarketCandleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class MarketTickerData(BaseModel):
    """Normalized point-in-time quote returned by a market-data provider."""

    model_config = ConfigDict(str_strip_whitespace=True)

    instrument_id: Annotated[int, Field(gt=0)]
    provider: NonEmptyText
    observed_at: datetime
    last_price: PositivePrice
    bid_price: PositivePrice | None = None
    ask_price: PositivePrice | None = None
    volume: NonNegativeVolume | None = None
    volume_type: VolumeType = VolumeType.UNKNOWN

    @field_validator("observed_at")
    @classmethod
    def require_timezone_aware_observation(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("observed_at must include a timezone.")
        return value

    @model_validator(mode="after")
    def validate_quote(self):
        if self.bid_price is not None and self.ask_price is not None:
            if self.bid_price > self.ask_price:
                raise ValueError("bid_price cannot exceed ask_price.")
        return self 
  
