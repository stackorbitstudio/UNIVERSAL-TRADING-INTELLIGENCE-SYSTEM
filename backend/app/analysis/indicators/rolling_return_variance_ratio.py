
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
class RollingReturnVarianceRatioConfig(IndicatorConfig):
    period: int = 30
    horizon: int = 5

    def __post_init__(self) -> None:
        if self.period < 3:
            raise ValueError("Period must be at least 3.")
        if self.horizon < 2:
            raise ValueError("Horizon must be at least 2.")
        if self.horizon >= self.period:
            raise ValueError("Horizon must be smaller than period.")


class RollingReturnVarianceRatioIndicator(TechnicalIndicator):
    """Compares multi-period return variance with scaled one-period variance."""

    name = "rolling_return_variance_ratio"

    def __init__(
        self,
        config: RollingReturnVarianceRatioConfig | None = None,
    ) -> None:
        self.config = config or RollingReturnVarianceRatioConfig()

    @staticmethod
    def _variance(values: list[Decimal]) -> Decimal:
        if len(values) < 2:
            return Decimal("0")

        mean = sum(values, Decimal("0")) / Decimal(len(values))

        squared_deviations = [
            (value - mean) ** 2 for value in values
        ]

        return (
            sum(squared_deviations, Decimal("0"))
            / Decimal(len(values) - 1)
        )

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(candles)

        period = self.config.period
        horizon = self.config.horizon
        results: list[IndicatorValue] = []

        required = period + horizon

        if len(candles) < required:
            return results

        for end in range(required - 1, len(candles)):
            window = candles[end - required + 1:end + 1]

            one_period_returns: list[Decimal] = []
            valid = True

            for index in range(1, len(window)):
                previous = window[index - 1].close
                current = window[index].close

                if previous <= Decimal("0"):
                    valid = False
                    break

                one_period_returns.append(
                    (current - previous) / previous
                )

            if not valid or len(one_period_returns) != period + horizon - 1:
                continue

            base_returns = one_period_returns[:period]

            multi_period_returns: list[Decimal] = []

            for index in range(len(window) - horizon):
                start_price = window[index].close
                end_price = window[index + horizon].close

                if start_price <= Decimal("0"):
                    valid = False
                    break

                multi_period_returns.append(
                    (end_price - start_price) / start_price
                )

            if not valid or len(multi_period_returns) < 2:
                continue

            base_variance = self._variance(base_returns)
            multi_variance = self._variance(multi_period_returns)

            denominator = Decimal(horizon) * base_variance

            if denominator == Decimal("0"):
                continue

            ratio = multi_variance / denominator

            results.append(
                IndicatorValue(
                    name="rolling_return_variance_ratio",
                    timestamp=window[-1].timestamp,
                    value=ratio,
                )
            )

        return results
                  
