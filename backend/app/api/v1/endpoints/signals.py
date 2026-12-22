
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.market_data.collector import MarketDataCollector
from app.market_data.providers.registry import ProviderRegistry
from app.market_data.schemas import Timeframe
from app.models.market import MarketInstrument
from app.strategies import StrategyConfig, StrategyEngine


router = APIRouter(
    prefix="/signals",
    tags=["UTIS Signals"],
)

strategy_engine = StrategyEngine()

TIMEFRAME_SECONDS = {
    "1m": 60,
    "5m": 300,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "4h": 14400,
    "1d": 86400,
    "1w": 604800,
}


class CandleInput(BaseModel):
    """Raw OHLCV data for analysis by UTIS."""

    model_config = ConfigDict(extra="forbid")

    timestamp: str | int | None = None
    open: Decimal = Field(gt=0)
    high: Decimal = Field(gt=0)
    low: Decimal = Field(gt=0)
    close: Decimal = Field(gt=0)
    volume: Decimal = Field(ge=0)


class StrategyConfigInput(BaseModel):
    """Configuration for an already registered UTIS strategy."""

    model_config = ConfigDict(extra="forbid")

    lookback: int = Field(default=50, ge=2, le=500)
    reward_risk: Decimal = Field(default=Decimal("2"), gt=0)
    min_confidence: Decimal = Field(
        default=Decimal("0.55"),
        ge=0,
        le=1,
    )


class SignalGenerationRequest(BaseModel):
    """Validated raw market data for UTIS strategy evaluation."""

    model_config = ConfigDict(extra="forbid")

    symbol: str = Field(min_length=1, max_length=50)
    market: Literal["crypto", "forex"]
    timeframe: Literal[
        "1m",
        "5m",
        "15m",
        "30m",
        "1h",
        "4h",
        "1d",
        "1w",
    ]
    candles: list[CandleInput] = Field(min_length=2, max_length=500)
    configs: dict[str, StrategyConfigInput] = Field(
        default_factory=dict
    )


def serialize_result(signal: Any) -> dict[str, Any]:
    """Convert a UTIS strategy result into API-safe data."""

    return {
        "strategy_id": signal.strategy_id,
        "symbol": signal.symbol,
        "market": signal.market,
        "timeframe": signal.timeframe,
        "direction": signal.direction,
        "reason": signal.reason,
        "confidence": str(signal.confidence),
        "entry": (
            str(signal.entry)
            if signal.entry is not None
            else None
        ),
        "stop_loss": (
            str(signal.stop_loss)
            if signal.stop_loss is not None
            else None
        ),
        "take_profit": (
            str(signal.take_profit)
            if signal.take_profit is not None
            else None
        ),
        "metadata": signal.metadata,
    }


def _candle_to_strategy_input(candle: Any) -> dict[str, Any]:
    """Convert a validated market candle to StrategyEngine input."""

    return {
        "timestamp": candle.open_time.isoformat(),
        "open": candle.open_price,
        "high": candle.high_price,
        "low": candle.low_price,
        "close": candle.close_price,
        "volume": candle.volume,
    }


def _no_live_signal(
    symbol: str,
    timeframe: str,
    message: str = "No UTIS Signal Yet",
    candle_count: int = 0,
) -> dict[str, Any]:
    """Return an explicit no-signal response without inventing a trade."""

    return {
        "status": "NO_UTIS_SIGNAL_YET",
        "message": message,
        "source": "UTIS StrategyEngine",
        "market_data_provider": "binance",
        "market_data_type": "raw_ohlcv_only",
        "symbol": symbol,
        "market": "crypto",
        "timeframe": timeframe,
        "candle_count": candle_count,
        "strategy_count": strategy_engine.get_strategy_count(),
        "evaluated_strategy_count": 0,
        "actionable_signal_count": 0,
        "signals": [],
        "actionable_signals": [],
    }


@router.get("/strategies")
async def get_registered_strategies():
    """List strategies registered in the existing UTIS engine."""

    return {
        "engine": "UTIS StrategyEngine",
        "strategy_count": strategy_engine.get_strategy_count(),
        "strategies": strategy_engine.get_registered_strategies(),
    }


@router.get("/generate")
async def generate_utis_signals(
    symbol: str = Query(..., min_length=1, max_length=50),
    market: Literal["crypto", "forex"] = Query(...),
    timeframe: Literal[
        "1m",
        "5m",
        "15m",
        "30m",
        "1h",
        "4h",
        "1d",
        "1w",
    ] = Query(...),
    candles: str = Query(..., min_length=2, max_length=50000),
    configs: str | None = Query(default=None, max_length=10000),
):
    """
    Evaluate raw OHLCV candles using registered UTIS strategies.

    This is a read-only GET endpoint.
    All signal directions originate from StrategyEngine.evaluate().
    """

    try:
        candle_data = json.loads(candles)
        config_data = (
            json.loads(configs)
            if configs is not None
            else {}
        )

        request_data = SignalGenerationRequest.model_validate(
            {
                "symbol": symbol.strip().upper(),
                "market": market,
                "timeframe": timeframe,
                "candles": candle_data,
                "configs": config_data,
            }
        )

    except (json.JSONDecodeError, ValidationError, TypeError) as exc:
        raise HTTPException(
            status_code=422,
            detail="Invalid UTIS signal request data.",
        ) from exc

    registered_strategies = set(
        strategy_engine.get_registered_strategies()
    )

    unknown_configs = (
        set(request_data.configs.keys()) - registered_strategies
    )

    if unknown_configs:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Unknown UTIS strategy configuration.",
                "unknown_strategies": sorted(unknown_configs),
            },
        )

    validated_candles = [
        candle.model_dump(exclude_none=True)
        for candle in request_data.candles
    ]

    for index, candle in enumerate(validated_candles):
        if candle["high"] < max(
            candle["open"],
            candle["close"],
            candle["low"],
        ):
            raise HTTPException(
                status_code=422,
                detail=f"Invalid candle high at index {index}.",
            )

        if candle["low"] > min(
            candle["open"],
            candle["close"],
            candle["high"],
        ):
            raise HTTPException(
                status_code=422,
                detail=f"Invalid candle low at index {index}.",
            )

    strategy_configs = {
        strategy_id: StrategyConfig(
            lookback=config.lookback,
            reward_risk=config.reward_risk,
            min_confidence=config.min_confidence,
        )
        for strategy_id, config in request_data.configs.items()
    }

    try:
        results = strategy_engine.evaluate(
            candles=validated_candles,
            symbol=request_data.symbol,
            market=request_data.market,
            timeframe=request_data.timeframe,
            configs=strategy_configs,
        )

    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=422,
            detail="UTIS could not evaluate the supplied candles.",
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="UTIS strategy evaluation failed.",
        ) from exc

    serialized_results = [
        serialize_result(result)
        for result in results
    ]

    actionable_results = [
        result
        for result in serialized_results
        if result["direction"] in ("BUY", "SELL")
    ]

    if actionable_results:
        status = "UTIS_SIGNAL_GENERATED"
        message = "UTIS strategies generated actionable results."
    else:
        status = "NO_UTIS_SIGNAL_YET"
        message = "No UTIS Signal Yet"

    return {
        "status": status,
        "message": message,
        "source": "UTIS StrategyEngine",
        "symbol": request_data.symbol,
        "market": request_data.market,
        "timeframe": request_data.timeframe,
        "strategy_count": strategy_engine.get_strategy_count(),
        "evaluated_strategy_count": len(serialized_results),
        "actionable_signal_count": len(actionable_results),
        "signals": serialized_results,
        "actionable_signals": actionable_results,
    }


@router.get("/live")
async def get_live_utis_signals(
    request: Request,
    symbol: str = Query(..., min_length=1, max_length=50),
    timeframe: Timeframe = Query(default=Timeframe.H1),
    limit: int = Query(default=200, ge=2, le=500),
    db: Session = Depends(get_db),
):
    """
    Generate live crypto signals from Binance raw OHLCV data
    using the existing UTIS StrategyEngine.

    Binance is only a raw market-data provider.
    Binance trading signals and recommendations are never consumed.
    This endpoint does not execute trades.
    """

    normalized_symbol = symbol.strip().upper()
    timeframe_value = timeframe.value

    instrument = (
        db.query(MarketInstrument)
        .filter(
            MarketInstrument.symbol == normalized_symbol,
            MarketInstrument.market_type == "crypto",
            MarketInstrument.provider == "binance",
            MarketInstrument.is_active.is_(True),
        )
        .first()
    )

    if instrument is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "No active Binance crypto instrument is registered "
                "for this symbol."
            ),
        )

    provider_manager = getattr(
        request.app.state,
        "market_data_provider_manager",
        None,
    )

    if provider_manager is None:
        raise HTTPException(
            status_code=503,
            detail="Market-data provider manager is unavailable.",
        )

    try:
        binance_provider = provider_manager.get_provider("binance")
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Binance raw market-data provider is unavailable.",
        ) from exc

    if binance_provider is None:
        raise HTTPException(
            status_code=503,
            detail="Binance raw market-data provider is unavailable.",
        )

    isolated_registry = ProviderRegistry()
    isolated_registry.register(binance_provider)

    collector = MarketDataCollector(
        registry=isolated_registry,
    )

    now = datetime.now(timezone.utc)
    candle_seconds = TIMEFRAME_SECONDS[timeframe_value]

    start_time = now - timedelta(
        seconds=candle_seconds * (limit + 2)
    )

    try:
        collection_results = await collector.collect_candles(
            instrument_id=instrument.id,
            symbol=normalized_symbol,
            timeframe=timeframe,
            start_time=start_time,
            end_time=now,
            limit=limit,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Unable to collect Binance market candles.",
        ) from exc

    if not collection_results:
        return _no_live_signal(
            normalized_symbol,
            timeframe_value,
            "No Binance candle data is currently available.",
        )

    collection = collection_results[0]

    if collection.error:
        raise HTTPException(
            status_code=502,
            detail="Binance candle data failed validation or collection.",
        )

    if collection.provider != "binance":
        raise HTTPException(
            status_code=502,
            detail="Unexpected market-data provider returned.",
        )

    # Require at least two collected candles before analysis.
    # This preserves the insufficient-history safety check.
    if len(collection.candles) < 2:
        return _no_live_signal(
            normalized_symbol,
            timeframe_value,
            "Not enough completed Binance candles for UTIS analysis.",
            candle_count=0,
        )

    # Exclude the currently forming candle to prevent look-ahead bias.
    completed_candles = [
        candle
        for candle in collection.candles
        if candle.close_time <= now
    ]

    completed_candles.sort(
        key=lambda candle: candle.open_time
    )

    if not completed_candles:
        return _no_live_signal(
            normalized_symbol,
            timeframe_value,
            "Not enough completed Binance candles for UTIS analysis.",
            candle_count=0,
        )

    strategy_candles = [
        _candle_to_strategy_input(candle)
        for candle in completed_candles
    ]

    try:
        results = strategy_engine.evaluate(
            candles=strategy_candles,
            symbol=normalized_symbol,
            market="crypto",
            timeframe=timeframe_value,
        )
    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=422,
            detail="UTIS could not evaluate the collected candles.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="UTIS live strategy evaluation failed.",
        ) from exc

    serialized_results = [
        serialize_result(result)
        for result in results
    ]

    actionable_results = [
        result
        for result in serialized_results
        if result["direction"] in ("BUY", "SELL")
    ]

    if actionable_results:
        status = "UTIS_SIGNAL_GENERATED"
        message = "UTIS strategies generated actionable results."
    else:
        status = "NO_UTIS_SIGNAL_YET"
        message = "No UTIS Signal Yet"

    return {
        "status": status,
        "message": message,
        "source": "UTIS StrategyEngine",
        "market_data_provider": "binance",
        "market_data_type": "raw_ohlcv_only",
        "symbol": normalized_symbol,
        "market": "crypto",
        "timeframe": timeframe_value,
        "candle_count": len(completed_candles),
        "latest_completed_candle": (
            completed_candles[-1].close_time.isoformat()
        ),
        "strategy_count": strategy_engine.get_strategy_count(),
        "evaluated_strategy_count": len(serialized_results),
        "actionable_signal_count": len(actionable_results),
        "signals": serialized_results,
        "actionable_signals": actionable_results,
    }
    
