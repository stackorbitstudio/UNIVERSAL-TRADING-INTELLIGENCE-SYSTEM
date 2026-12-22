
import json
from decimal import Decimal
from typing import Any, Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.strategies import StrategyConfig, StrategyEngine


router = APIRouter(
    prefix="/signals",
    tags=["UTIS Signals"],
)

# Reuse the existing UTIS strategy engine.
strategy_engine = StrategyEngine()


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
    """Convert an existing UTIS strategy result into API-safe data."""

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

        request = SignalGenerationRequest.model_validate(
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
        set(request.configs.keys()) - registered_strategies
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
        for candle in request.candles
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
        for strategy_id, config in request.configs.items()
    }

    try:
        results = strategy_engine.evaluate(
            candles=validated_candles,
            symbol=request.symbol,
            market=request.market,
            timeframe=request.timeframe,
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
        "symbol": request.symbol,
        "market": request.market,
        "timeframe": request.timeframe,
        "strategy_count": strategy_engine.get_strategy_count(),
        "evaluated_strategy_count": len(serialized_results),
        "actionable_signal_count": len(actionable_results),
        "signals": serialized_results,
        "actionable_signals": actionable_results,
    }
    
