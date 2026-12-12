
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class VolumeDeltaConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class VolumeDeltaIndicator(TechnicalIndicator):
    """
    Estimates volume delta using candle direction.

    Approximation:
        Bullish candle: positive volume
        Bearish candle: negative volume
        Unchanged close: zero volume

    This is NOT true bid/ask order-flow delta.
    Accurate delta requires trade-level or buy/sell
    volume data from the exchange.

    Outputs:
        volume_delta
        cumulative_volume_delta
        volume_delta_ratio
    """

    def __init__(self, period: int = 20) -> None:
        self.config = VolumeDeltaConfig(period=period)

    @property
    def name(self) -> str:
        return f"volume_delta_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, self.config.period)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(self.config.period)),
            ("method", "candle_direction_volume_estimate"),
            ("true_order_flow", "false"),
        )

        estimated_deltas: list[Decimal] = []
        cumulative_delta = Decimal("0")

        for index, candle in enumerate(data):
            if candle.close > candle.open:
                delta = candle.volume
            elif candle.close < candle.open:
                delta = -candle.volume
            else:
                delta = Decimal("0")

            estimated_deltas.append(delta)
            cumulative_delta += delta

            if index < self.config.period - 1:
                continue

            window_start = index - self.config.period + 1

            rolling_delta = sum(
                estimated_deltas[window_start:index + 1],
                Decimal("0"),
            )

            rolling_volume = sum(
                (
                    item.volume
                    for item in data[window_start:index + 1]
                ),
                Decimal("0"),
            )

            if rolling_volume > 0:
                delta_ratio = (
                    rolling_delta
                    / rolling_volume
                    * Decimal("100")
                )
            else:
                delta_ratio = Decimal("0")

            values = (
                ("volume_delta", rolling_delta),
                ("cumulative_volume_delta", cumulative_delta),
                ("volume_delta_ratio", delta_ratio),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=name,
                        value=value,
                        timestamp=candle.timestamp,
                        parameters=parameters,
                    )
                )

        return results
  
