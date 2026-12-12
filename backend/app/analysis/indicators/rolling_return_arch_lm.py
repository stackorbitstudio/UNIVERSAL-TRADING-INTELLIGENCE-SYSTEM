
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
class RollingReturnARCHLMConfig(IndicatorConfig):
    period: int = 50
    lags: int = 5

    def __post_init__(self) -> None:
        if self.period < 10:
            raise ValueError("Period must be at least 10.")
        if self.lags < 1:
            raise ValueError("Lags must be at least 1.")
        if self.lags >= self.period:
            raise ValueError("Lags must be smaller than period.")


class RollingReturnARCHLMIndicator(TechnicalIndicator):
    """Calculates a simplified ARCH-LM test statistic."""

    name = "rolling_return_arch_lm"

    def __init__(
        self,
        config: RollingReturnARCHLMConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnARCHLMConfig()

    @staticmethod
    def _correlation(
        first: list[Decimal],
        second: list[Decimal],
    ) -> Decimal | None:
        if len(first) != len(second) or len(first) < 2:
            return None

        first_mean = sum(first, Decimal("0")) / Decimal(len(first))
        second_mean = sum(second, Decimal("0")) / Decimal(len(second))

        numerator = sum(
            (first[i] - first_mean) * (second[i] - second_mean)
            for i in range(len(first))
        )

        first_var = sum(
            (value - first_mean) ** 2 for value in first
        )
        second_var = sum(
            (value - second_mean) ** 2 for value in second
        )

        denominator = (first_var * second_var).sqrt()

        if denominator == 0:
            return None

        return numerator / denominator

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        lags = self.config.lags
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

            squared = [value ** 2 for value in returns]
            target = squared[lags:]

            lagged_columns = [
                squared[lags - lag:period - lag]
                for lag in range(1, lags + 1)
            ]

            correlations: list[Decimal] = []
            target_mean = sum(target, Decimal("0")) / Decimal(len(target))
            target_variance = sum(
                (value - target_mean) ** 2 for value in target
            )

            if target_variance == 0:
                continue

            for column in lagged_columns:
                correlation = self._correlation(target, column)

                if correlation is None:
                    valid = False
                    break

                correlations.append(correlation)

            if not valid:
                continue

            # Approximate joint explanatory power using squared correlations.
            r_squared = sum(
                (value ** 2 for value in correlations),
                Decimal("0"),
            )

            if r_squared > Decimal("1"):
                r_squared = Decimal("1")

            sample_size = Decimal(len(target))
            statistic = sample_size * r_squared

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=window[-1].timestamp,
                    value=statistic,
                )
            )

        return results
  
