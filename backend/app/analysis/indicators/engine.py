
"""Central execution engine for technical indicators."""

from dataclasses import dataclass
from datetime import datetime, timezone

from app.analysis.indicators.base import TechnicalIndicator
from app.analysis.models import (
    AnalysisInput,
    IndicatorValue,
)


@dataclass(frozen=True)
class IndicatorExecutionError:
    """Error produced by an indicator calculation."""

    indicator_name: str
    message: str


@dataclass(frozen=True)
class IndicatorEngineResult:
    """Combined output from all registered indicators."""

    instrument_id: str
    symbol: str
    timeframe: str
    calculated_at: datetime
    results: tuple[IndicatorValue, ...]
    errors: tuple[IndicatorExecutionError, ...]

    @property
    def successful(self) -> bool:
        return not self.errors

    @property
    def indicator_count(self) -> int:
        return len(self.results)


class TechnicalIndicatorEngine:
    """Register and execute multiple technical indicators."""

    def __init__(self) -> None:
        self._indicators: dict[str, TechnicalIndicator] = {}

    def register(
        self,
        indicator: TechnicalIndicator,
        replace: bool = False,
    ) -> None:
        """Register an indicator using its unique name."""

        name = indicator.name.strip().lower()

        if not name:
            raise ValueError("Indicator name cannot be empty.")

        if name in self._indicators and not replace:
            raise ValueError(
                f"Indicator '{name}' is already registered."
            )

        self._indicators[name] = indicator

    def unregister(self, name: str) -> bool:
        """Remove a registered indicator."""

        normalized = name.strip().lower()

        if normalized not in self._indicators:
            return False

        del self._indicators[normalized]
        return True

    def get_indicator(
        self,
        name: str,
    ) -> TechnicalIndicator | None:
        """Return a registered indicator by name."""

        return self._indicators.get(name.strip().lower())

    def list_indicators(self) -> tuple[str, ...]:
        """Return registered indicator names."""

        return tuple(sorted(self._indicators))

    def calculate(
        self,
        data: AnalysisInput,
        selected_indicators: list[str] | None = None,
        strict: bool = False,
    ) -> IndicatorEngineResult:
        """Execute registered indicators on one analysis dataset."""

        if selected_indicators is None:
            indicators = list(self._indicators.items())
        else:
            requested = [
                name.strip().lower()
                for name in selected_indicators
            ]

            if len(requested) != len(set(requested)):
                raise ValueError(
                    "Duplicate indicator names were requested."
                )

            missing = [
                name for name in requested
                if name not in self._indicators
            ]

            if missing:
                raise ValueError(
                    f"Unregistered indicators: {', '.join(missing)}"
                )

            indicators = [
                (name, self._indicators[name])
                for name in requested
            ]

        all_results: list[IndicatorValue] = []
        errors: list[IndicatorExecutionError] = []

        for name, indicator in indicators:
            try:
                calculated = indicator.calculate(data)

                if calculated is None:
                    raise TypeError(
                        "Indicator returned None instead of a list."
                    )

                for value in calculated:
                    if not isinstance(value, IndicatorValue):
                        raise TypeError(
                            "Indicator returned an invalid result type."
                        )

                all_results.extend(calculated)

            except Exception as exc:
                if strict:
                    raise

                errors.append(
                    IndicatorExecutionError(
                        indicator_name=name,
                        message=str(exc),
                    )
                )

        return IndicatorEngineResult(
            instrument_id=data.instrument_id,
            symbol=data.symbol,
            timeframe=data.timeframe,
            calculated_at=datetime.now(timezone.utc),
            results=tuple(all_results),
            errors=tuple(errors),
  )
      
