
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
class RollingReturnJarqueBeraConfig(IndicatorConfig):
    period: int = 30

    def __post_init__(self) -> None:
        if self.period < 8:
            raise ValueError("Period must be at least 8.")


class RollingReturnJarqueBeraIndicator(TechnicalIndicator):
    """Calculates the Jarque-Bera statistic for rolling returns."""

    name = "rolling_return_jarque_bera"

    def __init__(
        self,
        config: RollingReturnJarqueBeraConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnJarqueBeraConfig()

    @staticmethod
    def _calculate_statistic(
        returns: list[Decimal],
    ) -> Decimal | None:
        count = len(returns)

        if count < 8:
            return None

        mean = sum(returns, Decimal("0")) / Decimal(count)
        deviations = [value - mean for value in returns]

        second_moment = sum(
            value ** 2 for value in deviations
        ) / Decimal(count)

        if second_moment <= 0:
            return None

        third_moment = sum(
            value ** 3 for value in deviations
        ) / Decimal(count)

        fourth_moment = sum(
            value ** 4 for value in deviations
        ) / Decimal(count)

        skewness = third_moment / (
            second_moment ** 2
        ).sqrt()

        kurtosis = fourth_moment / (
            second_moment ** 2
        )

        excess_kurtosis = kurtosis - Decimal("3")

        statistic = (
            Decimal(count) / Decimal("6")
        ) * (
            skewness ** 2
            + (excess_kurtosis ** 2) / Decimal("4")
        )

        return statistic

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
            returns: list[Decimal] = []
            valid = True

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    valid = False
                    break

                returns.append(
                    (current - previous) / previous
                )

            if not valid or len(returns) != period:
                continue

            statistic = self._calculate_statistic(returns)

            if statistic is None:
                continue

            results.append(
                IndicatorValue(
                    name=self.name,
                    timestamp=window[-1].timestamp,
                    value=statistic,
                )
            )

        return results
  
