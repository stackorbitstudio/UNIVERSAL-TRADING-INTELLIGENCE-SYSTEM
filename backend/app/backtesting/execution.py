
"""Historical order execution simulation for UTIS backtesting.

Simulates entries and exits using OHLCV candles.
No live orders are submitted and no exchange connection is used.
"""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Literal

from app.analysis.models import OHLCV


TradeDirection = Literal["BUY", "SELL"]
ExitReason = Literal["STOP_LOSS", "TAKE_PROFIT", "END_OF_DATA"]

ZERO = Decimal("0")
ONE = Decimal("1")


@dataclass(frozen=True)
class ExecutionFill:
    """Details of a simulated execution fill."""

    timestamp: datetime
    price: Decimal
    direction: TradeDirection
    reason: str

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None:
            raise ValueError("Execution timestamp must be timezone-aware.")

        if self.price <= ZERO:
            raise ValueError("Execution price must be positive.")


@dataclass(frozen=True)
class ExitSimulation:
    """Result of checking an open position against historical candles."""

    exit_fill: ExecutionFill
    exit_reason: ExitReason
    candles_held: int

    def __post_init__(self) -> None:
        if self.candles_held < 1:
            raise ValueError("Candles held must be at least 1.")


def _validate_direction(direction: str) -> None:
    if direction not in ("BUY", "SELL"):
        raise ValueError("Direction must be BUY or SELL.")


def _validate_price(price: Decimal, name: str) -> None:
    if price <= ZERO:
        raise ValueError(f"{name} must be positive.")


def simulate_entry(
    candle: OHLCV,
    direction: TradeDirection,
    *,
    use_next_open: bool = True,
) -> ExecutionFill:
    """Simulate an entry at the candle open or close.

    For non-look-ahead backtesting, use the next candle open after a
    strategy signal has been generated from a fully closed candle.
    """

    _validate_direction(direction)

    price = candle.open if use_next_open else candle.close

    return ExecutionFill(
        timestamp=candle.timestamp,
        price=price,
        direction=direction,
        reason="ENTRY",
    )


def simulate_exit(
    candles: tuple[OHLCV, ...] | list[OHLCV],
    *,
    direction: TradeDirection,
    stop_loss: Decimal,
    take_profit: Decimal,
    start_index: int = 0,
) -> ExitSimulation:
    """Find the first stop-loss, take-profit, or end-of-data exit.

    Both stop and target are checked against each candle's high and low.
    If both are reached in the same candle, stop-loss is assumed first.

    If the market opens beyond the stop or target, the open price is used
    to model a gap rather than assuming a fill at the requested level.
    """

    _validate_direction(direction)
    _validate_price(stop_loss, "Stop loss")
    _validate_price(take_profit, "Take profit")

    if not candles:
        raise ValueError("At least one candle is required.")

    if start_index < 0 or start_index >= len(candles):
        raise ValueError("Start index is outside the candle data.")

    if direction == "BUY" and stop_loss >= take_profit:
        raise ValueError("BUY stop loss must be below take profit.")

    if direction == "SELL" and stop_loss <= take_profit:
        raise ValueError("SELL stop loss must be above take profit.")

    for index in range(start_index, len(candles)):
        candle = candles[index]

        if direction == "BUY":
            stopped = candle.low <= stop_loss
            targeted = candle.high >= take_profit

            if stopped:
                fill_price = (
                    candle.open
                    if candle.open < stop_loss
                    else stop_loss
                )
                return ExitSimulation(
                    exit_fill=ExecutionFill(
                        timestamp=candle.timestamp,
                        price=fill_price,
                        direction="SELL",
                        reason="STOP_LOSS",
                    ),
                    exit_reason="STOP_LOSS",
                    candles_held=index - start_index + 1,
                )

            if targeted:
                fill_price = (
                    candle.open
                    if candle.open > take_profit
                    else take_profit
                )
                return ExitSimulation(
                    exit_fill=ExecutionFill(
                        timestamp=candle.timestamp,
                        price=fill_price,
                        direction="SELL",
                        reason="TAKE_PROFIT",
                    ),
                    exit_reason="TAKE_PROFIT",
                    candles_held=index - start_index + 1,
                )

        else:
            stopped = candle.high >= stop_loss
            targeted = candle.low <= take_profit

            if stopped:
                fill_price = (
                    candle.open
                    if candle.open > stop_loss
                    else stop_loss
                )
                return ExitSimulation(
                    exit_fill=ExecutionFill(
                        timestamp=candle.timestamp,
                        price=fill_price,
                        direction="BUY",
                        reason="STOP_LOSS",
                    ),
                    exit_reason="STOP_LOSS",
                    candles_held=index - start_index + 1,
                )

            if targeted:
                fill_price = (
                    candle.open
                    if candle.open < take_profit
                    else take_profit
                )
                return ExitSimulation(
                    exit_fill=ExecutionFill(
                        timestamp=candle.timestamp,
                        price=fill_price,
                        direction="BUY",
                        reason="TAKE_PROFIT",
                    ),
                    exit_reason="TAKE_PROFIT",
                    candles_held=index - start_index + 1,
                )

    final_candle = candles[-1]

    closing_direction: TradeDirection = (
        "SELL" if direction == "BUY" else "BUY"
    )

    return ExitSimulation(
        exit_fill=ExecutionFill(
            timestamp=final_candle.timestamp,
            price=final_candle.close,
            direction=closing_direction,
            reason="END_OF_DATA",
        ),
        exit_reason="END_OF_DATA",
        candles_held=len(candles) - start_index,
)
