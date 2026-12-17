
"""Walk-forward window generation for UTIS backtesting.

Creates chronological development and out-of-sample test windows.
Each test window occurs strictly after its corresponding development
window. Windows can advance by a fixed number of candles.

This module prepares walk-forward datasets. It does not automatically
optimize strategies, execute trades, or guarantee future performance.
"""

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterator

from app.analysis.models import AnalysisInput


ZERO = Decimal("0")
ONE = Decimal("1")


@dataclass(frozen=True)
class WalkForwardWindow:
    """One chronological development and test window."""

    window_number: int
    development_data: AnalysisInput
    test_data: AnalysisInput

    development_start_index: int
    development_end_index: int
    test_start_index: int
    test_end_index: int

    gap_candles: int

    def __post_init__(self) -> None:
        if self.window_number < 1:
            raise ValueError("Window number must be at least 1.")

        if not self.development_data.candles:
            raise ValueError("Development data cannot be empty.")

        if not self.test_data.candles:
            raise ValueError("Test data cannot be empty.")

        if self.development_start_index < 0:
            raise ValueError("Development start index cannot be negative.")

        if (
            self.development_end_index
            < self.development_start_index
        ):
            raise ValueError("Development index range is invalid.")

        if self.test_start_index <= self.development_end_index:
            raise ValueError(
                "Test window must begin after development window."
            )

        if self.test_end_index < self.test_start_index:
            raise ValueError("Test index range is invalid.")

        if self.gap_candles < 0:
            raise ValueError("Gap candles cannot be negative.")

        if (
            self.development_data.symbol != self.test_data.symbol
            or self.development_data.market != self.test_data.market
            or self.development_data.timeframe != self.test_data.timeframe
        ):
            raise ValueError(
                "Development and test data must use the same "
                "instrument and timeframe."
            )

        development_last = self.development_data.candles[-1].timestamp
        test_first = self.test_data.candles[0].timestamp

        if test_first <= development_last:
            raise ValueError(
                "Test timestamps must occur after development timestamps."
            )


@dataclass(frozen=True)
class WalkForwardConfig:
    """Configuration for walk-forward window generation."""

    development_candles: int
    test_candles: int
    step_candles: int | None = None
    gap_candles: int = 0
    expanding_development: bool = False

    def __post_init__(self) -> None:
        if self.development_candles < 2:
            raise ValueError(
                "Development window must contain at least 2 candles."
            )

        if self.test_candles < 1:
            raise ValueError(
                "Test window must contain at least 1 candle."
            )

        if self.step_candles is not None and self.step_candles < 1:
            raise ValueError("Step candles must be at least 1.")

        if self.gap_candles < 0:
            raise ValueError("Gap candles cannot be negative.")


@dataclass(frozen=True)
class WalkForwardResult:
    """Generated walk-forward windows and coverage information."""

    windows: tuple[WalkForwardWindow, ...]
    total_candles: int
    unused_candles: int
    config: WalkForwardConfig

    def __post_init__(self) -> None:
        if self.total_candles < 1:
            raise ValueError("Total candles must be positive.")

        if self.unused_candles < 0:
            raise ValueError("Unused candles cannot be negative.")

        if not self.windows:
            raise ValueError("At least one walk-forward window is required.")

        numbers = [window.window_number for window in self.windows]

        if numbers != list(range(1, len(self.windows) + 1)):
            raise ValueError("Window numbers must be consecutive.")

        for previous, current in zip(
            self.windows,
            self.windows[1:],
        ):
            if (
                current.test_start_index
                <= previous.test_end_index
            ):
                raise ValueError(
                    "Walk-forward test windows must not overlap."
                )


def _validate_historical_data(data: AnalysisInput) -> None:
    """Validate the chronological input dataset."""

    if not isinstance(data, AnalysisInput):
        raise TypeError("Data must be an AnalysisInput instance.")

    if len(data.candles) < 2:
        raise ValueError(
            "At least two historical candles are required."
        )

    timestamps = [
        candle.timestamp
        for candle in data.candles
    ]

    if timestamps != sorted(timestamps):
        raise ValueError(
            "Historical candles must be chronologically ordered."
        )

    if len(timestamps) != len(set(timestamps)):
        raise ValueError(
            "Historical data contains duplicate timestamps."
        )


def generate_walk_forward_windows(
    data: AnalysisInput,
    config: WalkForwardConfig,
) -> WalkForwardResult:
    """Generate chronological walk-forward development/test windows.

    Fixed-window mode:
        Every development window has the configured development size.

    Expanding-window mode:
        The first development window uses the configured size.
        Later development windows include all earlier history.

    The test windows advance by step_candles. When step_candles is
    omitted, it defaults to the test window size, preventing overlap.

    Gap candles are excluded between development and test datasets.
    """

    _validate_historical_data(data)

    if not isinstance(config, WalkForwardConfig):
        raise TypeError("Config must be a WalkForwardConfig instance.")

    candles = data.candles
    total_candles = len(candles)

    step = (
        config.step_candles
        if config.step_candles is not None
        else config.test_candles
    )

    windows: list[WalkForwardWindow] = []

    development_start = 0
    development_end = config.development_candles - 1
    window_number = 1

    while True:
        test_start = development_end + config.gap_candles + 1
        test_end = test_start + config.test_candles - 1

        if test_end >= total_candles:
            break

        development_data = AnalysisInput(
            instrument_id=data.instrument_id,
            symbol=data.symbol,
            market=data.market,
            timeframe=data.timeframe,
            candles=tuple(
                candles[development_start: development_end + 1]
            ),
        )

        test_data = AnalysisInput(
            instrument_id=data.instrument_id,
            symbol=data.symbol,
            market=data.market,
            timeframe=data.timeframe,
            candles=tuple(candles[test_start: test_end + 1]),
        )

        windows.append(
            WalkForwardWindow(
                window_number=window_number,
                development_data=development_data,
                test_data=test_data,
                development_start_index=development_start,
                development_end_index=development_end,
                test_start_index=test_start,
                test_end_index=test_end,
                gap_candles=config.gap_candles,
            )
        )

        window_number += 1

        if config.expanding_development:
            development_end += step
        else:
            development_start += step
            development_end += step

    if not windows:
        required = (
            config.development_candles
            + config.gap_candles
            + config.test_candles
        )
        raise ValueError(
            "Not enough historical candles for one complete "
            f"walk-forward window. At least {required} are required."
        )

    covered_test_indices = {
        index
        for window in windows
        for index in range(
            window.test_start_index,
            window.test_end_index + 1,
        )
    }

    unused_candles = total_candles - len(covered_test_indices)

    return WalkForwardResult(
        windows=tuple(windows),
        total_candles=total_candles,
        unused_candles=unused_candles,
        config=config,
    )


def iter_walk_forward_windows(
    result: WalkForwardResult,
) -> Iterator[WalkForwardWindow]:
    """Iterate over generated windows in chronological order."""

    if not isinstance(result, WalkForwardResult):
        raise TypeError("Result must be a WalkForwardResult instance.")

    yield from result.windows


def get_walk_forward_summary(
    result: WalkForwardResult,
) -> dict[str, object]:
    """Return a compact summary of generated walk-forward windows."""

    if not isinstance(result, WalkForwardResult):
        raise TypeError("Result must be a WalkForwardResult instance.")

    return {
        "window_count": len(result.windows),
        "total_candles": result.total_candles,
        "unused_candles": result.unused_candles,
        "development_candles_per_initial_window": (
            result.config.development_candles
        ),
        "test_candles_per_window": result.config.test_candles,
        "step_candles": (
            result.config.step_candles
            if result.config.step_candles is not None
            else result.config.test_candles
        ),
        "gap_candles": result.config.gap_candles,
        "expanding_development": result.config.expanding_development,
        "windows": [
            {
                "window_number": window.window_number,
                "development_start": (
                    window.development_data.candles[0].timestamp
                ),
                "development_end": (
                    window.development_data.candles[-1].timestamp
                ),
                "test_start": window.test_data.candles[0].timestamp,
                "test_end": window.test_data.candles[-1].timestamp,
            }
            for window in result.windows
        ],
}
      
