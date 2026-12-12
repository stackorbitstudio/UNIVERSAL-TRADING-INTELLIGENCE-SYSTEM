
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)
from app.analysis.models import OHLCV, IndicatorValue


@dataclass(frozen=True)
class RollingReturnLag6AutocorrelationConfig(IndicatorConfig):
    period: int = 50

    def __post_init__(self) -> None:
        if self.period < 10:
            raise ValueError("Period must be at least 10.")


class RollingReturnLag6AutocorrelationIndicator(TechnicalIndicator):
    """Calculates lag-6 autocorrelation of rolling percentage returns."""

    name = "rolling_return_lag6_autocorrelation"

    def __init__(
        self,
        config: RollingReturnLag6AutocorrelationConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnLag6AutocorrelationConfig()

    @staticmethod
    def _calculate_correlation(
        values: list[Decimal],
        lag: int,
    ) -> Decimal | None:
        if len(values) <= lag:
            return None

        first = values[:-lag]
        second = values[lag:]

        first_mean = sum(first, Decimal("0")) / Decimal(len(first))
        second_mean = sum(second, Decimal("0")) / Decimal(len(second))

        numerator = sum(
            (first[i] - first_mean) * (second[i] - second_mean)
            for i in range(len(first))
        )

        first_variance = sum(
            (value - first_mean) ** 2 for value in first
        )
        second_variance = sum(
            (value - second_mean) ** 2 for value in second
        )

        denominator = (first_variance * second_variance).sqrt()

        if denominator == 0:
            return None

        return numerator / denominator

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        lag = 6
        results: list[IndicatorValue] = []

        if len(candles) < period + 1:
            return results

        for end in range(period, len(candles)):
            window = candles[end - period:end + 1]
            returns: list[Decimal] = []
            valid = True

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= 0:
                    valid = False
                    break

                returns.append((current - previous) / previous)

            if not valid or len(returns) != period:
                continue

            correlation = self._calculate_correlation(
                returns,
                lag,
            )

            if correlation is None:
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=window[-1].timestamp,
                    value=correlation,
                )
            )

        return results
      
