
from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.strategies import StrategyConfig, StrategyEngine


router = APIRouter(
    prefix="/signals",
    tags=["UTIS Signals"],
)

# Reuse the existing UTIS strategy engine.
strategy_engine = StrategyEngine()


class CandleInput(BaseModel):
    """Raw OHLCV candle supplied for UTIS analysis."""

    model_config = ConfigDict(extra="forbid")

    timestamp: datetime | int | str | None = None
    open: Decimal = Field(gt=0)
    high: Decimal = Field(gt=0)
    low: Decimal = Field(gt=0)
    close: Decimal = Field(gt=0)
    volume: Decimal = Field(ge=0)


class StrategyConfigInput(BaseModel):
    """Optional configuration for an existing UTIS strategy."""

    model_config = ConfigDict(extra="forbid")

    lookback: int = Field(default=50, ge=2, le=1000)
    reward_risk: Decimal = Field(default=Decimal("2"), gt=0)
    min_confidence: Decimal = Field(
        default=Decimal("0.55"),
        ge=0,
        le=1,
    )


class SignalGenerationRequest(BaseModel):
    """Input required to evaluate registered UTIS strategies."""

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
    candles: list[CandleInput] = Field(min_length=2)
    configs: dict[str, StrategyConfigInput] = Field(
        default_factory=dict
    )


def _decimal_value(value: Decimal | None) -> str | None:
    if value is None:
        return None
    return str(value)


def _serialize_strategy_result(signal: Any) -> dict[str, Any]:
    return {
        "strategy_id": signal.strategy_id,
        "symbol": signal.symbol,
        "market": signal.market,
        "timeframe": signal.timeframe,
        "direction": signal.direction,
        "reason": signal.reason,
        "confidence": _decimal_value(signal.confidence),
        "entry": _decimal_value(signal.entry),
        "stop_loss": _decimal_value(signal.stop_loss),
        "take_profit": _decimal_value(signal.take_profit),
        "metadata": signal.metadata,
    }


@router.get("/strategies")
async def get_registered_strategies():
    """Return the strategies registered in the existing UTIS engine."""

    return {
        "engine": "UTIS StrategyEngine",
        "strategy_count": strategy_engine.get_strategy_count(),
        "strategies": strategy_engine.get_registered_strategies(),
    }


@router.post("/generate")
async def generate_utis_signals(
    request: SignalGenerationRequest,
):
    """
    Generate signals exclusively through registered UTIS strategies.

    Input contains raw OHLCV candles only.
    Every direction in the response comes from StrategyEngine.evaluate().
    No external signal recommendations are accepted or used.
    """

    symbol = request.symbol.strip().upper()

    if not symbol:
        raise HTTPException(
            status_code=422,
            detail="A valid symbol is required.",
        )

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

    candles = [
        candle.model_dump(exclude_none=True)
        for candle in request.candles
    ]

    # Reject structurally invalid OHLC candles.
    for index, candle in enumerate(candles):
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
        # Existing UTIS engine evaluates its registered strategies.
        strategy_results = strategy_engine.evaluate(
            candles=candles,
            symbol=symbol,
            market=request.market,
            timeframe=request.timeframe,
            configs=strategy_configs,
        )

    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="UTIS strategy evaluation failed.",
        ) from exc

    serialized_results = [
        _serialize_strategy_result(result)
        for result in strategy_results
    ]

    # Only actual actionable results produced by UTIS strategies
    # count as generated BUY/SELL signals.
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
        "symbol": symbol,
        "market": request.market,
        "timeframe": request.timeframe,
        "strategy_count": strategy_engine.get_strategy_count(),
        "evaluated_strategy_count": len(serialized_results),
        "actionable_signal_count": len(actionable_results),
        "signals": serialized_results,
        "actionable_signals": actionable_results,
    }
    
