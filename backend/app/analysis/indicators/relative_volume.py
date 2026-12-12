
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class RelativeVolumeConfig:
    period: int = 20

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Period must be positive.")


class RelativeVolumeIndicator(TechnicalIndicator):
    """
    Calculates Relative Volume (RVOL).

    RVOL compares the current candle volume with
    the average volume of previous candles.

    Outputs:
        relative_volume:
            Current volume divided by average volume.

        relative_volume_percent:
            Relative volume expressed as a percentage.

        average_volume:
            Average volume of previous candles.

    RVOL interpretation:
        Above 1.0 = Higher than average volume.
        Below 1.0 = Lower than average volume.
        Equal 1.0 = Average volume.
    """

    def __init__(self, period: int = 20) -> None:
        self.config = RelativeVolumeConfig(period=period)

    @property
    def name(self) -> str:
        return f"relative_volume_{self.config.period}"

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, self.config.period + 1)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(self.config.period)),
            ("method", "previous_candles_average"),
        )

        for index in range(self.config.period, len(data)):
            current_volume = data[index].volume

            previous_volumes = [
                candle.volume
                for candle in data[
                    index - self.config.period:index
                ]
            ]

            average_volume = (
                sum(previous_volumes, Decimal("0"))
                / Decimal(self.config.period)
            )

            if average_volume > 0:
                relative_volume = (
                    current_volume / average_volume
                )
                relative_volume_percent = (
                    relative_volume * Decimal("100")
                )
            else:
                relative_volume = Decimal("0")
                relative_volume_percent = Decimal("0")

            values = (
                ("relative_volume", relative_volume),
                (
                    "relative_volume_percent",
                    relative_volume_percent,
                ),
                ("average_volume", average_volume),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=name,
                        value=value,
                        timestamp=data[index].timestamp,
                        parameters=parameters,
                    )
                )

        return results
  
