
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    IndicatorConfig,
    TechnicalIndicator,
    require_candles,
)


class GainLossRatioConfig(IndicatorConfig):
    period: int = 20


class GainLossRatioIndicator(TechnicalIndicator):
    name = "GAIN_LOSS_RATIO"

    def __init__(
        self,
        config: GainLossRatioConfig | None = None,
    ):
        self.config = config or GainLossRatioConfig()

        if self.config.period < 1:
            raise ValueError(
                "Gain-loss ratio period must be positive."
            )

    def calculate(
        self,
        candles: Sequence[OHLCV],
    ) -> list[IndicatorValue]:

        period = self.config.period
        require_candles(candles, period + 1)

        returns: list[tuple[Decimal, object]] = []

        for index in range(1, len(candles)):
            previous_close = candles[index - 1].close
            current_close = candles[index].close

            if previous_close == 0:
                continue

            change = (
                (current_close - previous_close)
                / abs(previous_close)
            ) * Decimal("100")

            returns.append((change, candles[index].timestamp))

        results: list[IndicatorValue] = []

        for index in range(period - 1, len(returns)):
            window = returns[index - period + 1:index + 1]

            gains = sum(
                (value for value, _ in window if value > 0),
                Decimal("0"),
            )

            losses = sum(
                (abs(value) for value, _ in window if value < 0),
                Decimal("0"),
            )

            if losses == 0:
                ratio = (
                    Decimal("0") if gains == 0 else None
                )
            else:
                ratio = gains / losses

            if ratio is not None:
                results.append(
                    IndicatorValue(
                        name=self.name,
                        value=ratio,
                        timestamp=window[-1][1],
                    )
                )

        return results
  
