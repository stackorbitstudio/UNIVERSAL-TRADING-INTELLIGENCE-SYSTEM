
"""Read-only API endpoints for UTIS market data."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.market_data.collector import MarketDataCollector
from app.market_data.providers.registry import ProviderRegistry
from app.market_data.schemas import (
    MarketCandleRead,
    MarketTickerData,
    Timeframe,
)
from app.models.market import MarketInstrument


router = APIRouter(
    prefix="/market-data",
    tags=["Market Data"],
)


class ProviderStatusResponse(BaseModel):
    """Public, non-sensitive provider availability information."""

    model_config = ConfigDict(extra="forbid")

    provider: str
    available: bool


class TickerResponse(BaseModel):
    """Normalized ticker response."""

    model_config = ConfigDict(extra="forbid")

    instrument_id: int
    symbol: str
    market_type: str
    ticker: MarketTickerData


class CandleResponse(BaseModel):
    """Normalized historical candle response."""

    model_config = ConfigDict(extra="forbid")

    instrument_id: int
    symbol: str
    market_type: str
    timeframe: Timeframe
    provider: str
    candle_count: int
    candles: list[MarketCandleRead]


def _get_instrument(
    db: Session,
    symbol: str,
    market: Literal["crypto", "forex"],
) -> MarketInstrument:
    """Return an active registered instrument."""

    normalized_symbol = symbol.strip().upper()

    instrument = (
        db.query(MarketInstrument)
        .filter(
            MarketInstrument.symbol == normalized_symbol,
            MarketInstrument.market_type == market,
            MarketInstrument.is_active.is_(True),
        )
        .first()
    )

    if instrument is None:
        raise HTTPException(
            status_code=404,
            detail="No active instrument is registered for this symbol.",
        )

    return instrument


def _get_provider_manager(request: Request):
    """Return the application-managed provider manager."""

    manager = getattr(
        request.app.state,
        "market_data_provider_manager",
        None,
    )

    if manager is None:
        raise HTTPException(
            status_code=503,
            detail="Market-data service is unavailable.",
        )

    return manager


def _get_instrument_provider(
    request: Request,
    instrument: MarketInstrument,
):
    """Resolve only the provider assigned to the instrument."""

    manager = _get_provider_manager(request)

    provider_name = instrument.provider.strip().lower()

    try:
        provider = manager.get_provider(provider_name)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="The assigned market-data provider is unavailable.",
        ) from exc

    if provider is None:
        raise HTTPException(
            status_code=503,
            detail="The assigned market-data provider is unavailable.",
        )

    return provider


def _create_isolated_collector(provider):
    """Prevent unrelated registered providers from being queried."""

    registry = ProviderRegistry()
    registry.register(provider)

    return MarketDataCollector(registry=registry)


def _serialize_ticker(ticker: MarketTickerData) -> dict:
    """Serialize Decimal and datetime fields safely."""

    return {
        "instrument_id": ticker.instrument_id,
        "provider": ticker.provider,
        "observed_at": ticker.observed_at.isoformat(),
        "last_price": str(ticker.last_price),
        "bid_price": (
            str(ticker.bid_price)
            if ticker.bid_price is not None
            else None
        ),
        "ask_price": (
            str(ticker.ask_price)
            if ticker.ask_price is not None
            else None
        ),
        "volume": (
            str(ticker.volume)
            if ticker.volume is not None
            else None
        ),
        "volume_type": ticker.volume_type.value,
    }


def _serialize_candle(candle) -> dict:
    """Serialize a validated candle."""

    return {
        "instrument_id": candle.instrument_id,
        "timeframe": candle.timeframe.value,
        "open_time": candle.open_time.isoformat(),
        "close_time": candle.close_time.isoformat(),
        "open_price": str(candle.open_price),
        "high_price": str(candle.high_price),
        "low_price": str(candle.low_price),
        "close_price": str(candle.close_price),
        "volume": str(candle.volume),
        "volume_type": candle.volume_type.value,
        "provider": candle.provider,
    }


@router.get("/providers")
async def get_provider_status(
    request: Request,
):
    """List enabled providers without exposing credentials."""

    manager = _get_provider_manager(request)

    try:
        providers = manager.registry.list_providers()
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Unable to read provider availability.",
        ) from exc

    return {
        "status": "available",
        "provider_count": len(providers),
        "providers": [
            ProviderStatusResponse(
                provider=name,
                available=True,
            ).model_dump()
            for name in sorted(providers)
        ],
    }


@router.get("/instruments")
async def list_market_instruments(
    market: Literal["crypto", "forex"] | None = Query(
        default=None,
    ),
    db: Session = Depends(get_db),
):
    """List active registered crypto and forex instruments."""

    query = db.query(MarketInstrument).filter(
        MarketInstrument.is_active.is_(True),
    )

    if market is not None:
        query = query.filter(
            MarketInstrument.market_type == market,
        )

    instruments = (
        query
        .order_by(MarketInstrument.symbol.asc())
        .all()
    )

    return {
        "instrument_count": len(instruments),
        "instruments": [
            {
                "id": item.id,
                "symbol": item.symbol,
                "market_type": (
                    item.market_type.value
                    if hasattr(item.market_type, "value")
                    else item.market_type
                ),
                "base_asset": item.base_asset,
                "quote_asset": item.quote_asset,
                "provider": item.provider,
            }
            for item in instruments
        ],
    }


@router.get("/ticker")
async def get_market_ticker(
    request: Request,
    symbol: str = Query(
        ...,
        min_length=1,
        max_length=50,
    ),
    market: Literal["crypto", "forex"] = Query(...),
    db: Session = Depends(get_db),
):
    """Fetch raw ticker data from the instrument's assigned provider."""

    instrument = _get_instrument(
        db=db,
        symbol=symbol,
        market=market,
    )

    provider = _get_instrument_provider(
        request=request,
        instrument=instrument,
    )

    collector = _create_isolated_collector(provider)

    try:
        results = await collector.collect_tickers(
            instrument_id=instrument.id,
            symbol=instrument.symbol,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Market ticker collection failed.",
        ) from exc

    if not results:
        raise HTTPException(
            status_code=502,
            detail="No ticker data was returned.",
        )

    result = results[0]

    if result.error or result.ticker is None:
        raise HTTPException(
            status_code=502,
            detail="Ticker data is unavailable or failed validation.",
        )

    if result.provider != instrument.provider.strip().lower():
        raise HTTPException(
            status_code=502,
            detail="Unexpected market-data provider response.",
        )

    return {
        "instrument_id": instrument.id,
        "symbol": instrument.symbol,
        "market_type": market,
        "ticker": _serialize_ticker(result.ticker),
    }


@router.get("/candles")
async def get_market_candles(
    request: Request,
    symbol: str = Query(
        ...,
        min_length=1,
        max_length=50,
    ),
    market: Literal["crypto", "forex"] = Query(...),
    timeframe: Timeframe = Query(default=Timeframe.H1),
    limit: int = Query(default=200, ge=1, le=500),
    end_time: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """
    Fetch validated raw OHLCV candles.

    This endpoint fetches provider data; it does not claim
    that candles have been persisted to PostgreSQL.
    """

    instrument = _get_instrument(
        db=db,
        symbol=symbol,
        market=market,
    )

    provider = _get_instrument_provider(
        request=request,
        instrument=instrument,
    )

    if end_time is None:
        effective_end = datetime.now(timezone.utc)
    else:
        if (
            end_time.tzinfo is None
            or end_time.utcoffset() is None
        ):
            raise HTTPException(
                status_code=422,
                detail="end_time must include a timezone.",
            )

        effective_end = end_time.astimezone(timezone.utc)

    timeframe_seconds = {
        Timeframe.M1: 60,
        Timeframe.M5: 300,
        Timeframe.M15: 900,
        Timeframe.M30: 1800,
        Timeframe.H1: 3600,
        Timeframe.H4: 14400,
        Timeframe.D1: 86400,
        Timeframe.W1: 604800,
    }

    start_time = effective_end - timedelta(
        seconds=timeframe_seconds[timeframe] * (limit + 1),
    )

    collector = _create_isolated_collector(provider)

    try:
        results = await collector.collect_candles(
            instrument_id=instrument.id,
            symbol=instrument.symbol,
            timeframe=timeframe,
            start_time=start_time,
            end_time=effective_end,
            limit=limit,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Market candle collection failed.",
        ) from exc

    if not results:
        raise HTTPException(
            status_code=502,
            detail="No candle data was returned.",
        )

    result = results[0]

    if result.error:
        raise HTTPException(
            status_code=502,
            detail="Candle data is unavailable or failed validation.",
        )

    if result.provider != instrument.provider.strip().lower():
        raise HTTPException(
            status_code=502,
            detail="Unexpected market-data provider response.",
        )

    candles = sorted(
        result.candles,
        key=lambda candle: candle.open_time,
    )

    return {
        "instrument_id": instrument.id,
        "symbol": instrument.symbol,
        "market_type": market,
        "timeframe": timeframe.value,
        "provider": result.provider,
        "candle_count": len(candles),
        "candles": [
            _serialize_candle(candle)
            for candle in candles
        ],
    }
    
