
"""Data validation and look-ahead safeguards for UTIS backtesting.

Validates historical candle data and backtest request boundaries
before a simulation is executed.

Provides safeguards against look-ahead bias by ensuring that a
simulated entry cannot occur before the signal candle has closed.

This module is for historical research and signal evaluation only.
It does not execute live trades.
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Iterable

from app.analysis.models import OHLCV
from app.backtesting.models import BacktestRequest


ZERO = Decimal("0")


@dataclass(frozen=True)
class ValidationIssue:
    """One validation finding."""

    code: str
    message: str
    severity: str = "ERROR"
    candle_index: int | None = None

    def __post_init__(self) -> None:
        if not self.code.strip():
            raise ValueError("Validation issue code cannot be empty.")

        if not self.message.strip():
            raise ValueError("Validation issue message cannot be empty.")

        if self.severity not in ("ERROR", "WARNING"):
            raise ValueError("Severity must be ERROR or WARNING.")

        if self.candle_index is not None and self.candle_index < 0:
            raise ValueError("Candle index cannot be negative.")


@dataclass(frozen=True)
class BacktestValidationResult:
    """Complete validation report for a backtest request."""

    issues: tuple[ValidationIssue, ...] = ()

    @property
    def is_valid(self) -> bool:
        """Return True when no error-level issue exists."""

        return not any(
            issue.severity == "ERROR"
            for issue in self.issues
        )

    @property
    def errors(self) -> tuple[ValidationIssue, ...]:
        """Return all error-level findings."""

        return tuple(
            issue for issue in self.issues
            if issue.severity == "ERROR"
        )

    @property
    def warnings(self) -> tuple[ValidationIssue, ...]:
        """Return all warning-level findings."""

        return tuple(
            issue for issue in self.issues
            if issue.severity == "WARNING"
        )


def _is_finite_decimal(value: Decimal) -> bool:
    """Check whether a value is a finite Decimal."""

    try:
        return (
            isinstance(value, Decimal)
            and value.is_finite()
        )
    except (InvalidOperation, TypeError):
        return False


def validate_candle(
    candle: OHLCV,
    *,
    candle_index: int | None = None,
) -> tuple[ValidationIssue, ...]:
    """Validate one OHLCV candle.

    Checks finite numeric values, positive prices, non-negative
    volume, timezone-aware timestamps, and OHLC relationships.
    """

    issues: list[ValidationIssue] = []

    def add_error(code: str, message: str) -> None:
        issues.append(
            ValidationIssue(
                code=code,
                message=message,
                severity="ERROR",
                candle_index=candle_index,
            )
        )

    if not isinstance(candle, OHLCV):
        add_error(
            "INVALID_CANDLE_TYPE",
            "Candle must be an OHLCV instance.",
        )
        return tuple(issues)

    if candle.timestamp.tzinfo is None:
        add_error(
            "NAIVE_TIMESTAMP",
            "Candle timestamp must be timezone-aware.",
        )

    price_fields = {
        "open": candle.open,
        "high": candle.high,
        "low": candle.low,
        "close": candle.close,
    }

    for name, value in price_fields.items():
        if not _is_finite_decimal(value):
            add_error(
                "NON_FINITE_PRICE",
                f"Candle {name} price must be a finite Decimal.",
            )
        elif value <= ZERO:
            add_error(
                "NON_POSITIVE_PRICE",
                f"Candle {name} price must be positive.",
            )

    if not _is_finite_decimal(candle.volume):
        add_error(
            "NON_FINITE_VOLUME",
            "Candle volume must be a finite Decimal.",
        )
    elif candle.volume < ZERO:
        add_error(
            "NEGATIVE_VOLUME",
            "Candle volume cannot be negative.",
        )

    if all(
        _is_finite_decimal(value)
        for value in price_fields.values()
    ):
        if candle.high < max(
            candle.open,
            candle.close,
            candle.low,
        ):
            add_error(
                "INVALID_HIGH",
                "Candle high is below one or more OHLC values.",
            )

        if candle.low > min(
            candle.open,
            candle.close,
            candle.high,
        ):
            add_error(
                "INVALID_LOW",
                "Candle low is above one or more OHLC values.",
            )

    return tuple(issues)


def validate_candles(
    candles: Iterable[OHLCV],
) -> BacktestValidationResult:
    """Validate a complete historical candle sequence.

    Checks individual candles, chronological ordering, and
    duplicate timestamps.

    Missing time intervals are not automatically treated as errors,
    because trading sessions and market schedules can differ.
    """

    issues: list[ValidationIssue] = []
    candle_list = list(candles)

    if not candle_list:
        issues.append(
            ValidationIssue(
                code="EMPTY_DATASET",
                message="At least one historical candle is required.",
            )
        )
        return BacktestValidationResult(tuple(issues))

    previous_timestamp = None
    seen_timestamps = set()

    for index, candle in enumerate(candle_list):
        candle_issues = validate_candle(
            candle,
            candle_index=index,
        )
        issues.extend(candle_issues)

        if not isinstance(candle, OHLCV):
            continue

        timestamp = candle.timestamp

        if timestamp.tzinfo is None:
            continue

        if timestamp in seen_timestamps:
            issues.append(
                ValidationIssue(
                    code="DUPLICATE_TIMESTAMP",
                    message="Duplicate candle timestamp detected.",
                    candle_index=index,
                )
            )
        else:
            seen_timestamps.add(timestamp)

        if (
            previous_timestamp is not None
            and timestamp <= previous_timestamp
        ):
            issues.append(
                ValidationIssue(
                    code="NON_CHRONOLOGICAL_DATA",
                    message=(
                        "Candle timestamps must be strictly "
                        "chronologically increasing."
                    ),
                    candle_index=index,
                )
            )

        previous_timestamp = timestamp

    return BacktestValidationResult(tuple(issues))


def validate_backtest_request(
    request: BacktestRequest,
) -> BacktestValidationResult:
    """Validate a backtest request before engine execution.

    Checks dataset integrity, requested index boundaries, and
    minimum candle availability.

    The request's end_index is treated as inclusive, matching
    the backtesting engine's historical data slicing.
    """

    issues: list[ValidationIssue] = []

    if not isinstance(request, BacktestRequest):
        issues.append(
            ValidationIssue(
                code="INVALID_REQUEST_TYPE",
                message="Request must be a BacktestRequest instance.",
            )
        )
        return BacktestValidationResult(tuple(issues))

    candles = request.data.candles
    candle_count = len(candles)

    candle_report = validate_candles(candles)
    issues.extend(candle_report.issues)

    if candle_count < 2:
        issues.append(
            ValidationIssue(
                code="INSUFFICIENT_CANDLES",
                message=(
                    "At least two candles are required to evaluate "
                    "a signal and simulate a later entry."
                ),
            )
        )

    if request.start_index < 0:
        issues.append(
            ValidationIssue(
                code="INVALID_START_INDEX",
                message="Start index cannot be negative.",
            )
        )

    if request.start_index >= candle_count:
        issues.append(
            ValidationIssue(
                code="START_INDEX_OUT_OF_RANGE",
                message="Start index is outside the dataset.",
            )
        )

    final_index = (
        request.end_index
        if request.end_index is not None
        else candle_count - 1
    )

    if final_index < 0 or final_index >= candle_count:
        issues.append(
            ValidationIssue(
                code="END_INDEX_OUT_OF_RANGE",
                message="End index is outside the dataset.",
            )
        )

    if final_index <= request.start_index:
        issues.append(
            ValidationIssue(
                code="INVALID_BACKTEST_RANGE",
                message=(
                    "End index must be greater than start index."
                ),
            )
        )

    if (
        0 <= request.start_index < candle_count
        and 0 <= final_index < candle_count
        and final_index - request.start_index < 1
    ):
        issues.append(
            ValidationIssue(
                code="INSUFFICIENT_BACKTEST_RANGE",
                message=(
                    "The selected range must contain a signal candle "
                    "and at least one later entry candle."
                ),
            )
        )

    return BacktestValidationResult(tuple(issues))


def validate_signal_timing(
    signal_index: int,
    entry_index: int,
) -> None:
    """Prevent simulated entries from using the signal candle itself.

    A signal is generated after its candle closes. Therefore, the
    simulated entry must occur on a later candle.

    Raises:
        ValueError: If the indexes are invalid or entry is not later
        than the signal candle.
    """

    if signal_index < 0:
        raise ValueError("Signal index cannot be negative.")

    if entry_index < 0:
        raise ValueError("Entry index cannot be negative.")

    if entry_index <= signal_index:
        raise ValueError(
            "Look-ahead bias detected: entry must occur after "
            "the signal candle."
        )


def validate_historical_window(
    available_candles: int,
    start_index: int,
    end_index: int,
) -> None:
    """Validate a historical window before strategy evaluation."""

    if available_candles < 1:
        raise ValueError("Historical dataset cannot be empty.")

    if start_index < 0:
        raise ValueError("Start index cannot be negative.")

    if end_index < 0:
        raise ValueError("End index cannot be negative.")

    if start_index >= available_candles:
        raise ValueError("Start index is outside the dataset.")

    if end_index >= available_candles:
        raise ValueError("End index is outside the dataset.")

    if end_index <= start_index:
        raise ValueError(
            "End index must be greater than start index."
)
      
