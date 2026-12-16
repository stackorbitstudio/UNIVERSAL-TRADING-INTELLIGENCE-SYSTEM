
"""ATR-based stop-loss calculation for UTIS."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal, Sequence

from app.analysis.models import OHLCV


TradeDirection = Literal["BUY", "SELL"]


@dataclass(frozen=True)
class StopLossConfig:
    """Configuration for ATR-based stop-loss calculation."""

    atr_period: int = 14
    atr_multiplier: Decimal = Decimal("2.0")
    minimum_distance_percent: Decimal = Decimal("0.1")
    maximum_distance_percent: Decimal = Decimal("10.0")

    def __post_init__(self) -> None:
        if self.atr_period < 2:
            raise ValueError("ATR period must be at least 2.")

        if self.atr_multiplier <= 0:
            raise ValueError("ATR multiplier must be positive.")

        if not (
            Decimal("0") < self.minimum_distance_percent
            <= self.maximum_distance_percent
        ):
            raise ValueError("Invalid stop-loss distance limits.")


@dataclass(frozen=True)
class StopLossResult:
    """Calculated stop-loss price and supporting information."""

    direction: TradeDirection
    entry_price: Decimal
    stop_loss_price: Decimal
    distance: Decimal
    distance_percent: Decimal
    atr_value: Decimal
    atr_period: int
    atr_multiplier: Decimal
    method: str = "ATR"

    def __post_init__(self) -> None:
        if self.entry_price <= 0:
            raise ValueError("Entry price must be positive.")

        if self.stop_loss_price <= 0:
            raise ValueError("Stop-loss price must be positive.")

        if self.distance <= 0:
            raise ValueError("Stop-loss distance must be positive.")

        if self.distance_percent <= 0:
            raise ValueError("Stop-loss percentage must be positive.")

        if self.atr_value <= 0:
            raise ValueError("ATR value must be positive.")

        if self.direction == "BUY":
            if self.stop_loss_price >= self.entry_price:
                raise ValueError("BUY stop loss must be below entry.")

        elif self.direction == "SELL":
            if self.stop_loss_price <= self.entry_price:
                raise ValueError("SELL stop loss must be above entry.")


def _to_decimal(value: Decimal | int | float | str) -> Decimal:
    """Convert numeric input to Decimal without float arithmetic."""

    if isinstance(value, bool):
        raise TypeError("Boolean values are not valid prices.")

    try:
        result = value if isinstance(value, Decimal) else Decimal(str(value))
    except Exception as exc:
        raise ValueError("Invalid numeric value.") from exc

    if not result.is_finite():
        raise ValueError("Numeric values must be finite.")

    return result


def calculate_atr(
    candles: Sequence[OHLCV],
    period: int = 14,
) -> Decimal:
    """
    Calculate the latest ATR using Wilder smoothing.

    Requires period + 1 candles because true range uses
    the previous candle's closing price.
    """

    if period < 2:
        raise ValueError("ATR period must be at least 2.")

    if len(candles) < period + 1:
        raise ValueError(
            f"ATR requires at least {period + 1} candles; "
            f"received {len(candles)}."
        )

    timestamps = [candle.timestamp for candle in candles]

    if timestamps != sorted(timestamps):
        raise ValueError("Candles must be chronologically ordered.")

    if len(timestamps) != len(set(timestamps)):
        raise ValueError("Duplicate candle timestamps detected.")

    true_ranges: list[Decimal] = []

    for index in range(1, len(candles)):
        current = candles[index]
        previous = candles[index - 1]

        high_low = current.high - current.low
        high_previous_close = abs(
            current.high - previous.close
        )
        low_previous_close = abs(
            current.low - previous.close
        )

        true_range = max(
            high_low,
            high_previous_close,
            low_previous_close,
        )

        true_ranges.append(true_range)

    atr = (
        sum(true_ranges[:period], Decimal("0"))
        / Decimal(period)
    )

    for true_range in true_ranges[period:]:
        atr = (
            atr * Decimal(period - 1) + true_range
        ) / Decimal(period)

    if atr <= 0:
        raise ValueError("Calculated ATR must be positive.")

    return atr


def calculate_stop_loss(
    direction: TradeDirection,
    entry_price: Decimal | int | float | str,
    candles: Sequence[OHLCV],
    config: StopLossConfig | None = None,
) -> StopLossResult:
    """
    Calculate an ATR-based stop-loss price.

    BUY:
        Stop loss is below the entry price.

    SELL:
        Stop loss is above the entry price.

    The result is a calculation only. It does not execute
    trades or place orders.
    """

    if direction not in ("BUY", "SELL"):
        raise ValueError("Direction must be BUY or SELL.")

    entry = _to_decimal(entry_price)

    if entry <= 0:
        raise ValueError("Entry price must be positive.")

    if not candles:
        raise ValueError("At least one candle is required.")

    config = config or StopLossConfig()

    atr = calculate_atr(
        candles=candles,
        period=config.atr_period,
    )

    stop_distance = atr * config.atr_multiplier

    distance_percent = (
        stop_distance / entry
    ) * Decimal("100")

    if distance_percent < config.minimum_distance_percent:
        raise ValueError(
            "ATR stop-loss distance is below the configured minimum."
        )

    if distance_percent > config.maximum_distance_percent:
        raise ValueError(
            "ATR stop-loss distance exceeds the configured maximum."
        )

    if direction == "BUY":
        stop_price = entry - stop_distance
    else:
        stop_price = entry + stop_distance

    if stop_price <= 0:
        raise ValueError("Calculated stop-loss price is invalid.")

    return StopLossResult(
        direction=direction,
        entry_price=entry,
        stop_loss_price=stop_price,
        distance=stop_distance,
        distance_percent=distance_percent,
        atr_value=atr,
        atr_period=config.atr_period,
        atr_multiplier=config.atr_multiplier,
          )
  
