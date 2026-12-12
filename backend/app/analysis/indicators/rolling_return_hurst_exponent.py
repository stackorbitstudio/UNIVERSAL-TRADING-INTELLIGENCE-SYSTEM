
from dataclasses import dataclass
from decimal import Decimal
from math import log
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import OHLCV, IndicatorValue


@dataclass(frozen=True)
class RollingReturnHurstExponentConfig(IndicatorConfig):
    period: int = 100

    def __post_init__(self) -> None:
        if self.period < 20:
            raise ValueError("Period must be at least 20.")


class RollingReturnHurstExponentIndicator(TechnicalIndicator):
    """Estimates the Hurst exponent using rescaled range analysis."""

    name = "rolling_return_hurst_exponent"

    def __init__(
        self,
        config: RollingReturnHurstExponentConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnHurstExponentConfig()

    @staticmethod
    def _rescaled_range(
        values: list[float],
    ) -> float | None:
        count = len(values)

        if count < 2:
            return None

        mean = sum(values) / count
        deviations = [value - mean for value in values]

        cumulative = 0.0
        cumulative_values: list[float] = []

        for value in deviations:
            cumulative += value
            cumulative_values.append(cumulative)

        value_range = (
            max(cumulative_values) - min(cumulative_values)
        )

        variance = sum(value * value for value in deviations) / count
        standard_deviation = variance ** 0.5

        if standard_deviation <= 0:
            return None

        return value_range / standard_deviation

    @staticmethod
    def _estimate_hurst(values: list[float]) -> Decimal | None:
        count = len(values)

        if count < 20:
            return None

        sizes = sorted({
            size
            for size in (
                count // 4,
                count // 3,
                count // 2,
                count,
            )
            if size >= 5
        })

        points: list[tuple[float, float]] = []

        for size in sizes:
            segment = values[-size:]
            rs = RollingReturnHurstExponentIndicator._rescaled_range(
                segment
            )

            if rs is None or rs <= 0:
                continue

            points.append((log(size), log(rs)))

        if len(points) < 2:
            return None

        x_mean = sum(x for x, _ in points) / len(points)
        y_mean = sum(y for _, y in points) / len(points)

        numerator = sum(
            (x - x_mean) * (y - y_mean)
            for x, y in points
        )

        denominator = sum(
            (x - x_mean) ** 2 for x, _ in points
        )

        if denominator <= 0:
            return None

        exponent = numerator / denominator

        if not (-1.0 <= exponent <= 2.0):
            return None

        return Decimal(str(exponent))

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        results: list[IndicatorValue] = []

        if len(candles) < period + 1:
            return results

        for end in range(period, len(candles)):
            window = candles[end - period:end + 1]

            returns: list[float] = []
            valid = True

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0") or current <= Decimal("0"):
                    valid = False
                    break

                returns.append(
                    log(float(current / previous))
                )

            if not valid:
                continue

            hurst = self._estimate_hurst(returns)

            if hurst is None:
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=window[-1].timestamp,
                    value=hurst,
                )
            )

        return results
      
