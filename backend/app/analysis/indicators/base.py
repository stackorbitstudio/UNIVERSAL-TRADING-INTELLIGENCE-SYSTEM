
"""Base interfaces for technical indicator calculations."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.analysis.models import AnalysisInput, IndicatorValue


@dataclass(frozen=True)
class IndicatorConfig:
    """Configuration for a technical indicator."""

    period: int = 14

    def __post_init__(self) -> None:
        if self.period < 1:
            raise ValueError("Indicator period must be positive.")


class TechnicalIndicator(ABC):
    """Abstract base class for technical indicators."""

    def __init__(self, config: IndicatorConfig | None = None) -> None:
        self.config = config or IndicatorConfig()

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the indicator's unique name."""
        raise NotImplementedError

    @abstractmethod
    def calculate(
        self,
        data: AnalysisInput,
    ) -> list[IndicatorValue]:
        """Calculate indicator values for an analysis dataset."""
        raise NotImplementedError

    @staticmethod
    def decimal_value(value: Decimal | int | float | str) -> Decimal:
        """Convert a numeric value safely to Decimal."""

        return (
            value
            if isinstance(value, Decimal)
            else Decimal(str(value))
        )

    @staticmethod
    def require_candles(
        data: AnalysisInput,
        minimum: int,
    ) -> None:
        """Ensure sufficient candles exist for calculation."""

        if minimum < 1:
            raise ValueError("Minimum candle count must be positive.")

        if len(data.candles) < minimum:
            raise ValueError(
                f"Indicator requires at least {minimum} candles; "
                f"received {len(data.candles)}."
      )


def decimal_value(value: Decimal | int | float | str) -> Decimal:
    """Module-level form of TechnicalIndicator.decimal_value."""

    return TechnicalIndicator.decimal_value(value)


def require_candles(data: Any, minimum: int = 1):
    """Check the candle count and return the candles.

    Accepts an AnalysisInput or a plain sequence of OHLCV candles.
    """

    candles = getattr(data, "candles", data)

    if minimum < 1:
        raise ValueError("Minimum candle count must be positive.")

    if len(candles) < minimum:
        raise ValueError(
            f"Indicator requires at least {minimum} candles; "
            f"received {len(candles)}."
        )

    return candles
