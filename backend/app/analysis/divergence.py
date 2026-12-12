
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Sequence

from app.analysis.models import OHLCV


class DivergenceType(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    HIDDEN_BULLISH = "hidden_bullish"
    HIDDEN_BEARISH = "hidden_bearish"


@dataclass(frozen=True)
class PivotPoint:
    index: int
    timestamp: object
    price: Decimal
    oscillator: Decimal


@dataclass(frozen=True)
class DivergenceSignal:
    divergence_type: DivergenceType
    start_timestamp: object
    end_timestamp: object
    start_price: Decimal
    end_price: Decimal
    start_oscillator: Decimal
    end_oscillator: Decimal
    description: str


@dataclass(frozen=True)
class DivergenceConfig:
    pivot_left: int = 3
    pivot_right: int = 3
    minimum_distance: int = 5
    maximum_distance: int = 60

    def __post_init__(self) -> None:
        if self.pivot_left < 1 or self.pivot_right < 1:
            raise ValueError("Pivot sizes must be positive.")
        if self.minimum_distance < 1:
            raise ValueError("Minimum distance must be positive.")
        if self.maximum_distance < self.minimum_distance:
            raise ValueError("Maximum distance must be >= minimum distance.")


class DivergenceDetector:
    """
    Detects regular and hidden divergences between price and an oscillator.

    The detector does not calculate RSI itself. Supply an oscillator
    series aligned one-to-one with the supplied candles.

    Pivot confirmation requires pivot_right future candles.
    Therefore, signals are timestamped at the confirmation candle
    to avoid presenting a pivot as known before confirmation.
    """

    def __init__(
        self,
        config: DivergenceConfig | None = None,
    ) -> None:
        self.config = config or DivergenceConfig()

    def _find_pivots(
        self,
        candles: Sequence[OHLCV],
        oscillator: Sequence[Decimal],
        is_high: bool,
    ) -> list[PivotPoint]:
        config = self.config
        pivots: list[PivotPoint] = []

        left = config.pivot_left
        right = config.pivot_right

        for index in range(left, len(candles) - right):
            start = index - left
            end = index + right + 1

            if is_high:
                price = candles[index].high
                neighbors = [
                    candles[position].high
                    for position in range(start, end)
                    if position != index
                ]

                is_pivot = all(price > value for value in neighbors)
            else:
                price = candles[index].low
                neighbors = [
                    candles[position].low
                    for position in range(start, end)
                    if position != index
                ]

                is_pivot = all(price < value for value in neighbors)

            if not is_pivot:
                continue

            pivots.append(
                PivotPoint(
                    index=index,
                    timestamp=candles[index + right].timestamp,
                    price=price,
                    oscillator=oscillator[index],
                )
            )

        return pivots

    def _compare_pivots(
        self,
        first: PivotPoint,
        second: PivotPoint,
        is_high: bool,
    ) -> DivergenceSignal | None:
        distance = second.index - first.index

        if not (
            self.config.minimum_distance
            <= distance
            <= self.config.maximum_distance
        ):
            return None

        if is_high:
            if (
                second.price > first.price
                and second.oscillator < first.oscillator
            ):
                divergence = DivergenceType.BEARISH

            elif (
                second.price < first.price
                and second.oscillator > first.oscillator
            ):
                divergence = DivergenceType.HIDDEN_BEARISH
            else:
                return None

        else:
            if (
                second.price < first.price
                and second.oscillator > first.oscillator
            ):
                divergence = DivergenceType.BULLISH

            elif (
                second.price > first.price
                and second.oscillator < first.oscillator
            ):
                divergence = DivergenceType.HIDDEN_BULLISH
            else:
                return None

        return DivergenceSignal(
            divergence_type=divergence,
            start_timestamp=first.timestamp,
            end_timestamp=second.timestamp,
            start_price=first.price,
            end_price=second.price,
            start_oscillator=first.oscillator,
            end_oscillator=second.oscillator,
            description=(
                f"{divergence.value.replace('_', ' ').title()} "
                "divergence detected."
            ),
        )

    def detect(
        self,
        candles: Sequence[OHLCV],
        oscillator: Sequence[Decimal],
    ) -> list[DivergenceSignal]:
        if len(candles) != len(oscillator):
            raise ValueError(
                "Candles and oscillator must have equal lengths."
            )

        minimum = (
            self.config.pivot_left
            + self.config.pivot_right
            + 2
        )

        if len(candles) < minimum:
            return []

        if any(not value.is_finite() for value in oscillator):
            raise ValueError("Oscillator contains non-finite values.")

        low_pivots = self._find_pivots(
            candles,
            oscillator,
            is_high=False,
        )

        high_pivots = self._find_pivots(
            candles,
            oscillator,
            is_high=True,
        )

        signals: list[DivergenceSignal] = []

        for pivots, is_high in (
            (low_pivots, False),
            (high_pivots, True),
        ):
            for index in range(1, len(pivots)):
                signal = self._compare_pivots(
                    pivots[index - 1],
                    pivots[index],
                    is_high,
                )

                if signal is not None:
                    signals.append(signal)

        signals.sort(key=lambda signal: signal.end_timestamp)

        return signals
  
