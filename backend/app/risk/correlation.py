
"""Return correlation analysis for UTIS portfolio risk management."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence


def _validate_decimal(value: Decimal, name: str) -> None:
    """Validate a finite Decimal value."""
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite.")


@dataclass(frozen=True)
class CorrelationConfig:
    """Configuration for correlation analysis."""

    minimum_observations: int = 20
    maximum_allowed_correlation: Decimal = Decimal("0.85")

    def __post_init__(self) -> None:
        if (
            isinstance(self.minimum_observations, bool)
            or not isinstance(self.minimum_observations, int)
            or self.minimum_observations < 2
        ):
            raise ValueError(
                "Minimum observations must be an integer of at least 2."
            )

        _validate_decimal(
            self.maximum_allowed_correlation,
            "maximum_allowed_correlation",
        )

        if not (
            Decimal("0")
            <= self.maximum_allowed_correlation
            <= Decimal("1")
        ):
            raise ValueError(
                "Maximum allowed correlation must be between 0 and 1."
            )


@dataclass(frozen=True)
class CorrelationResult:
    """Pearson correlation result for two instruments."""

    symbol_a: str
    symbol_b: str
    observations: int
    correlation: Decimal
    absolute_correlation: Decimal
    maximum_allowed_correlation: Decimal
    highly_correlated: bool
    relationship: str

    def __post_init__(self) -> None:
        if not self.symbol_a.strip() or not self.symbol_b.strip():
            raise ValueError("Symbols cannot be empty.")

        if self.symbol_a == self.symbol_b:
            raise ValueError("Symbols must be different.")

        if self.observations < 2:
            raise ValueError("At least two observations are required.")

        _validate_decimal(self.correlation, "correlation")
        _validate_decimal(self.absolute_correlation, "absolute_correlation")
        _validate_decimal(
            self.maximum_allowed_correlation,
            "maximum_allowed_correlation",
        )

        if not Decimal("-1") <= self.correlation <= Decimal("1"):
            raise ValueError("Correlation must be between -1 and 1.")

        if self.absolute_correlation != abs(self.correlation):
            raise ValueError("Absolute correlation is inconsistent.")

        if not (
            Decimal("0")
            <= self.maximum_allowed_correlation
            <= Decimal("1")
        ):
            raise ValueError("Invalid maximum correlation threshold.")

        if self.relationship not in ("POSITIVE", "NEGATIVE", "NONE"):
            raise ValueError("Invalid correlation relationship.")

        if self.highly_correlated != (
            self.absolute_correlation >= self.maximum_allowed_correlation
        ):
            raise ValueError("Highly correlated flag is inconsistent.")


def calculate_pearson_correlation(
    returns_a: Sequence[Decimal],
    returns_b: Sequence[Decimal],
) -> Decimal:
    """
    Calculate Pearson correlation between two return sequences.

    Both sequences must contain the same number of finite Decimal
    observations. A constant series has undefined correlation and
    raises ValueError.
    """

    if isinstance(returns_a, (str, bytes)) or isinstance(
        returns_b, (str, bytes)
    ):
        raise TypeError("Return inputs must be numeric sequences.")

    if len(returns_a) != len(returns_b):
        raise ValueError("Return sequences must have equal lengths.")

    if len(returns_a) < 2:
        raise ValueError("At least two observations are required.")

    for value in returns_a:
        _validate_decimal(value, "returns_a value")

    for value in returns_b:
        _validate_decimal(value, "returns_b value")

    count = Decimal(len(returns_a))

    mean_a = sum(returns_a, Decimal("0")) / count
    mean_b = sum(returns_b, Decimal("0")) / count

    deviations_a = [value - mean_a for value in returns_a]
    deviations_b = [value - mean_b for value in returns_b]

    covariance_sum = sum(
        (
            deviation_a * deviation_b
            for deviation_a, deviation_b in zip(
                deviations_a, deviations_b
            )
        ),
        Decimal("0"),
    )

    variance_a = sum(
        (value * value for value in deviations_a),
        Decimal("0"),
    )

    variance_b = sum(
        (value * value for value in deviations_b),
        Decimal("0"),
    )

    if variance_a == 0 or variance_b == 0:
        raise ValueError(
            "Correlation is undefined for a constant return series."
        )

    denominator = (variance_a * variance_b).sqrt()

    if denominator == 0:
        raise ValueError("Correlation denominator cannot be zero.")

    correlation = covariance_sum / denominator

    # Protect against tiny Decimal rounding deviations.
    return max(
        Decimal("-1"),
        min(Decimal("1"), correlation),
    )


def analyze_correlation(
    symbol_a: str,
    symbol_b: str,
    returns_a: Sequence[Decimal],
    returns_b: Sequence[Decimal],
    config: CorrelationConfig | None = None,
) -> CorrelationResult:
    """
    Analyze correlation between two instruments' periodic returns.

    Inputs must be aligned observations from the same time intervals.
    This function does not align timestamps or calculate returns
    from raw prices.
    """

    if not isinstance(symbol_a, str) or not symbol_a.strip():
        raise ValueError("symbol_a cannot be empty.")

    if not isinstance(symbol_b, str) or not symbol_b.strip():
        raise ValueError("symbol_b cannot be empty.")

    if symbol_a == symbol_b:
        raise ValueError("Correlation requires two different symbols.")

    config = config or CorrelationConfig()

    if len(returns_a) < config.minimum_observations:
        raise ValueError(
            "Insufficient observations for correlation analysis."
        )

    if len(returns_a) != len(returns_b):
        raise ValueError("Return sequences must have equal lengths.")

    correlation = calculate_pearson_correlation(
        returns_a,
        returns_b,
    )

    absolute_correlation = abs(correlation)

    if correlation > Decimal("0"):
        relationship = "POSITIVE"
    elif correlation < Decimal("0"):
        relationship = "NEGATIVE"
    else:
        relationship = "NONE"

    highly_correlated = (
        absolute_correlation
        >= config.maximum_allowed_correlation
    )

    return CorrelationResult(
        symbol_a=symbol_a,
        symbol_b=symbol_b,
        observations=len(returns_a),
        correlation=correlation,
        absolute_correlation=absolute_correlation,
        maximum_allowed_correlation=config.maximum_allowed_correlation,
        highly_correlated=highly_correlated,
        relationship=relationship,
  )
  
