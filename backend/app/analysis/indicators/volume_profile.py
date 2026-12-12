
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class VolumeProfileConfig:
    period: int = 50
    number_of_bins: int = 24
    value_area_percent: Decimal = Decimal("70")

    def __post_init__(self) -> None:
        if self.period < 2:
            raise ValueError("Period must be at least 2.")

        if self.number_of_bins < 2:
            raise ValueError("Number of bins must be at least 2.")

        if not Decimal("0") < self.value_area_percent <= Decimal("100"):
            raise ValueError(
                "Value area percent must be greater than 0 and at most 100."
            )


class VolumeProfileIndicator(TechnicalIndicator):
    """
    Calculates an approximate rolling Volume Profile.

    Each candle's volume is distributed equally across
    the price bins covered by its high-low range.

    Outputs:
    - volume_profile_poc: Point of Control price.
    - volume_profile_vah: Value Area High.
    - volume_profile_val: Value Area Low.
    - volume_profile_total: Total volume in the window.

    Note:
        This is an OHLCV-based approximation. It does not
        use exchange-level volume-at-price or tick data.
    """

    def __init__(
        self,
        period: int = 50,
        number_of_bins: int = 24,
        value_area_percent: Decimal = Decimal("70"),
    ) -> None:
        self.config = VolumeProfileConfig(
            period=period,
            number_of_bins=number_of_bins,
            value_area_percent=value_area_percent,
        )

    @property
    def name(self) -> str:
        return (
            f"volume_profile_"
            f"{self.config.period}_"
            f"{self.config.number_of_bins}"
        )

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        require_candles(data, self.config.period)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(self.config.period)),
            ("number_of_bins", str(self.config.number_of_bins)),
            ("value_area_percent", str(self.config.value_area_percent)),
            ("method", "equal_candle_volume_distribution"),
        )

        for index in range(self.config.period - 1, len(data)):
            start = index - self.config.period + 1
            window = data[start:index + 1]

            profile_low = min(candle.low for candle in window)
            profile_high = max(candle.high for candle in window)

            total_volume = sum(
                (candle.volume for candle in window),
                Decimal("0"),
            )

            bin_count = self.config.number_of_bins
            bin_volumes = [Decimal("0") for _ in range(bin_count)]

            price_range = profile_high - profile_low

            if price_range == 0:
                bin_volumes[0] = total_volume
                bin_width = Decimal("0")
            else:
                bin_width = price_range / Decimal(bin_count)

                for candle in window:
                    candle_range = candle.high - candle.low

                    if candle_range == 0:
                        position = int(
                            (candle.close - profile_low)
                            / bin_width
                        )
                        position = max(0, min(bin_count - 1, position))
                        bin_volumes[position] += candle.volume
                        continue

                    candle_volume_per_price = (
                        candle.volume / candle_range
                    )

                    for bin_index in range(bin_count):
                        bin_low = (
                            profile_low
                            + bin_width * Decimal(bin_index)
                        )
                        bin_high = bin_low + bin_width

                        overlap_low = max(candle.low, bin_low)
                        overlap_high = min(candle.high, bin_high)

                        overlap = overlap_high - overlap_low

                        if overlap > 0:
                            bin_volumes[bin_index] += (
                                candle_volume_per_price * overlap
                            )

            poc_index = max(
                range(bin_count),
                key=lambda item: bin_volumes[item],
            )

            target_volume = (
                total_volume
                * self.config.value_area_percent
                / Decimal("100")
            )

            included_volume = bin_volumes[poc_index]
            lower_index = poc_index
            upper_index = poc_index

            while (
                included_volume < target_volume
                and (lower_index > 0 or upper_index < bin_count - 1)
            ):
                next_lower_volume = (
                    bin_volumes[lower_index - 1]
                    if lower_index > 0
                    else Decimal("-1")
                )

                next_upper_volume = (
                    bin_volumes[upper_index + 1]
                    if upper_index < bin_count - 1
                    else Decimal("-1")
                )

                if next_upper_volume > next_lower_volume:
                    upper_index += 1
                    included_volume += bin_volumes[upper_index]
                else:
                    lower_index -= 1
                    included_volume += bin_volumes[lower_index]

            if bin_width == 0:
                poc = profile_low
                vah = profile_high
                val = profile_low
            else:
                poc = (
                    profile_low
                    + bin_width
                    * (Decimal(poc_index) + Decimal("0.5"))
                )

                val = profile_low + (
                    bin_width * Decimal(lower_index)
                )

                vah = profile_low + (
                    bin_width * Decimal(upper_index + 1)
                )

            values = (
                ("volume_profile_poc", poc),
                ("volume_profile_vah", vah),
                ("volume_profile_val", val),
                ("volume_profile_total", total_volume),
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
      
