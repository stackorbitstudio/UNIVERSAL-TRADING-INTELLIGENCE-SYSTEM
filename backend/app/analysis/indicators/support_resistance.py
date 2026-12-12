
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

from app.analysis.models import OHLCV, IndicatorValue
from app.analysis.indicators.base import (
    TechnicalIndicator,
    require_candles,
)


@dataclass(frozen=True)
class SupportResistanceConfig:
    period: int = 50
    pivot_strength: int = 3
    tolerance_percent: Decimal = Decimal("0.5")

    def __post_init__(self) -> None:
        if self.period < 3:
            raise ValueError("Period must be at least 3.")

        if self.pivot_strength < 1:
            raise ValueError("Pivot strength must be positive.")

        if self.tolerance_percent < 0:
            raise ValueError("Tolerance cannot be negative.")


class SupportResistanceIndicator(TechnicalIndicator):
    """
    Detects local swing highs and lows as potential
    resistance and support levels.

    Nearby levels are grouped using a percentage tolerance.

    Outputs:
    - support_level
    - resistance_level
    - support_count
    - resistance_count
    """

    def __init__(
        self,
        period: int = 50,
        pivot_strength: int = 3,
        tolerance_percent: Decimal = Decimal("0.5"),
    ) -> None:
        self.config = SupportResistanceConfig(
            period=period,
            pivot_strength=pivot_strength,
            tolerance_percent=tolerance_percent,
        )

    @property
    def name(self) -> str:
        return (
            f"support_resistance_"
            f"{self.config.period}_"
            f"{self.config.pivot_strength}"
        )

    @staticmethod
    def _cluster_levels(
        levels: list[Decimal],
        tolerance_percent: Decimal,
    ) -> list[tuple[Decimal, int]]:
        if not levels:
            return []

        sorted_levels = sorted(levels)
        clusters: list[list[Decimal]] = []

        for level in sorted_levels:
            if not clusters:
                clusters.append([level])
                continue

            current_cluster = clusters[-1]

            reference = sum(
                current_cluster,
                Decimal("0"),
            ) / Decimal(len(current_cluster))

            if reference == 0:
                within_tolerance = level == reference
            else:
                difference = abs(level - reference)
                tolerance = (
                    abs(reference)
                    * tolerance_percent
                    / Decimal("100")
                )
                within_tolerance = difference <= tolerance

            if within_tolerance:
                current_cluster.append(level)
            else:
                clusters.append([level])

        return [
            (
                sum(cluster, Decimal("0"))
                / Decimal(len(cluster)),
                len(cluster),
            )
            for cluster in clusters
        ]

    def calculate(
        self,
        data: Sequence[OHLCV],
    ) -> list[IndicatorValue]:
        strength = self.config.pivot_strength

        required = max(
            self.config.period,
            (strength * 2) + 1,
        )

        require_candles(data, required)

        results: list[IndicatorValue] = []

        parameters = (
            ("period", str(self.config.period)),
            ("pivot_strength", str(strength)),
            (
                "tolerance_percent",
                str(self.config.tolerance_percent),
            ),
        )

        for index in range(self.config.period - 1, len(data)):
            window_start = index - self.config.period + 1

            support_candidates: list[Decimal] = []
            resistance_candidates: list[Decimal] = []

            # Only inspect completed candles. A pivot is confirmed
            # after the required candles on its right are available.
            last_pivot_index = index - strength

            first_pivot_index = max(
                window_start + strength,
                strength,
            )

            for pivot_index in range(
                first_pivot_index,
                last_pivot_index + 1,
            ):
                pivot = data[pivot_index]

                left = data[
                    pivot_index - strength:pivot_index
                ]

                right = data[
                    pivot_index + 1:pivot_index + strength + 1
                ]

                is_swing_low = all(
                    pivot.low < candle.low
                    for candle in (*left, *right)
                )

                is_swing_high = all(
                    pivot.high > candle.high
                    for candle in (*left, *right)
                )

                if is_swing_low:
                    support_candidates.append(pivot.low)

                if is_swing_high:
                    resistance_candidates.append(pivot.high)

            support_clusters = self._cluster_levels(
                support_candidates,
                self.config.tolerance_percent,
            )

            resistance_clusters = self._cluster_levels(
                resistance_candidates,
                self.config.tolerance_percent,
            )

            current_price = data[index].close

            supports = [
                cluster
                for cluster in support_clusters
                if cluster[0] <= current_price
            ]

            resistances = [
                cluster
                for cluster in resistance_clusters
                if cluster[0] >= current_price
            ]

            nearest_support = (
                max(supports, key=lambda item: item[0])
                if supports
                else None
            )

            nearest_resistance = (
                min(resistances, key=lambda item: item[0])
                if resistances
                else None
            )

            values = (
                (
                    "support_level",
                    nearest_support[0]
                    if nearest_support
                    else Decimal("0"),
                ),
                (
                    "support_count",
                    Decimal(nearest_support[1])
                    if nearest_support
                    else Decimal("0"),
                ),
                (
                    "resistance_level",
                    nearest_resistance[0]
                    if nearest_resistance
                    else Decimal("0"),
                ),
                (
                    "resistance_count",
                    Decimal(nearest_resistance[1])
                    if nearest_resistance
                    else Decimal("0"),
                ),
            )

            for name, value in values:
                results.append(
                    IndicatorValue(
                        name=f"sr_{name}",
                        value=value,
                        timestamp=data[index].timestamp,
                        parameters=parameters,
                    )
                )

        return results
