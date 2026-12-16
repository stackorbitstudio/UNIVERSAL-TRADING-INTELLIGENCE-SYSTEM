
"""Market volatility calculation and validation for UTIS."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence


def _validate_decimal(value: Decimal, name: str) -> None:
    """Ensure a value is a finite Decimal."""
    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite.")


@dataclass(frozen=True)
class VolatilityConfig:
    """Configuration for return volatility analysis."""

    periods_per_year: int = 252
    maximum_period_volatility_percent: Decimal = Decimal("5.0")
    maximum_annualized_volatility_percent: Decimal = Decimal("100.0")
    minimum_observations: int = 20

    def __post_init__(self) -> None:
        for name, value in (
            ("periods_per_year", self.periods_per_year),
            ("minimum_observations", self.minimum_observations),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value < 2
            ):
                raise ValueError(f"{name} must be an integer of at least 2.")

        _validate_decimal(
            self.maximum_period_volatility_percent,
            "maximum_period_volatility_percent",
        )
        _validate_decimal(
            self.maximum_annualized_volatility_percent,
            "maximum_annualized_volatility_percent",
        )

        if self.maximum_period_volatility_percent <= 0:
            raise ValueError(
                "Maximum period volatility must be positive."
            )

        if self.maximum_annualized_volatility_percent <= 0:
            raise ValueError(
                "Maximum annualized volatility must be positive."
            )


@dataclass(frozen=True)
class VolatilityResult:
    """Calculated volatility measurements and risk assessment."""

    observations: int
    periods_per_year: int
    mean_return: Decimal
    variance: Decimal
    period_volatility: Decimal
    period_volatility_percent: Decimal
    annualized_volatility: Decimal
    annualized_volatility_percent: Decimal
    maximum_allowed_period_volatility_percent: Decimal
    maximum_allowed_annualized_volatility_percent: Decimal
    period_limit_breached: bool
    annualized_limit_breached: bool
    approved: bool
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        decimal_values = (
            self.mean_return,
            self.variance,
            self.period_volatility,
            self.period_volatility_percent,
            self.annualized_volatility,
            self.annualized_volatility_percent,
            self.maximum_allowed_period_volatility_percent,
            self.maximum_allowed_annualized_volatility_percent,
        )

        for value in decimal_values:
            _validate_decimal(value, "volatility result value")

        if self.observations < 2:
            raise ValueError("At least two observations are required.")

        if self.periods_per_year < 2:
            raise ValueError("periods_per_year must be at least 2.")

        if self.variance < 0:
            raise ValueError("Variance cannot be negative.")

        if self.period_volatility < 0:
            raise ValueError("Period volatility cannot be negative.")

        if self.annualized_volatility < 0:
            raise ValueError("Annualized volatility cannot be negative.")

        if (
            self.period_volatility_percent
            != self.period_volatility * Decimal("100")
        ):
            raise ValueError("Period volatility percentage is inconsistent.")

        if (
            self.annualized_volatility_percent
            != self.annualized_volatility * Decimal("100")
        ):
            raise ValueError(
                "Annualized volatility percentage is inconsistent."
            )

        if (
            self.maximum_allowed_period_volatility_percent <= 0
            or self.maximum_allowed_annualized_volatility_percent <= 0
        ):
            raise ValueError("Volatility limits must be positive.")

        if not isinstance(self.period_limit_breached, bool):
            raise TypeError("period_limit_breached must be a boolean.")

        if not isinstance(self.annualized_limit_breached, bool):
            raise TypeError("annualized_limit_breached must be a boolean.")

        if not isinstance(self.approved, bool):
            raise TypeError("approved must be a boolean.")

        expected_period_breach = (
            self.period_volatility_percent
            > self.maximum_allowed_period_volatility_percent
        )
        expected_annualized_breach = (
            self.annualized_volatility_percent
            > self.maximum_allowed_annualized_volatility_percent
        )

        if self.period_limit_breached != expected_period_breach:
            raise ValueError("Period volatility breach flag is inconsistent.")

        if self.annualized_limit_breached != expected_annualized_breach:
            raise ValueError(
                "Annualized volatility breach flag is inconsistent."
            )

        expected_approved = not (
            expected_period_breach or expected_annualized_breach
        )

        if self.approved != expected_approved:
            raise ValueError("Volatility approval status is inconsistent.")

        if self.approved and self.reasons:
            raise ValueError(
                "Approved volatility results cannot contain rejection reasons."
            )


def calculate_volatility(
    returns: Sequence[Decimal],
    config: VolatilityConfig | None = None,
) -> VolatilityResult:
    """
    Calculate sample standard deviation of periodic returns.

    Returns must be finite Decimal values expressed as decimal returns,
    for example Decimal("0.01") for a 1% return.

    Annualization uses the square root of periods_per_year. The caller
    must choose a frequency appropriate to the market and timeframe.
    """

    if isinstance(returns, (str, bytes)):
        raise TypeError("returns must be a sequence of Decimal values.")

    if not isinstance(returns, Sequence):
        raise TypeError("returns must be a sequence.")

    config = config or VolatilityConfig()

    if len(returns) < config.minimum_observations:
        raise ValueError(
            "Insufficient observations for volatility calculation."
        )

    for value in returns:
        _validate_decimal(value, "return observation")

    count = Decimal(len(returns))

    mean_return = sum(returns, Decimal("0")) / count

    squared_deviations = [
        (value - mean_return) ** 2
        for value in returns
    ]

    # Sample variance uses n - 1 degrees of freedom.
    variance = (
        sum(squared_deviations, Decimal("0"))
        / Decimal(len(returns) - 1)
    )

    period_volatility = variance.sqrt()

    annualization_factor = Decimal(
        config.periods_per_year
    ).sqrt()

    annualized_volatility = (
        period_volatility * annualization_factor
    )

    period_volatility_percent = (
        period_volatility * Decimal("100")
    )

    annualized_volatility_percent = (
        annualized_volatility * Decimal("100")
    )

    period_limit_breached = (
        period_volatility_percent
        > config.maximum_period_volatility_percent
    )

    annualized_limit_breached = (
        annualized_volatility_percent
        > config.maximum_annualized_volatility_percent
    )

    reasons: list[str] = []

    if period_limit_breached:
        reasons.append(
            "Period volatility exceeds the configured limit."
        )

    if annualized_limit_breached:
        reasons.append(
            "Annualized volatility exceeds the configured limit."
        )

    return VolatilityResult(
        observations=len(returns),
        periods_per_year=config.periods_per_year,
        mean_return=mean_return,
        variance=variance,
        period_volatility=period_volatility,
        period_volatility_percent=period_volatility_percent,
        annualized_volatility=annualized_volatility,
        annualized_volatility_percent=annualized_volatility_percent,
        maximum_allowed_period_volatility_percent=(
            config.maximum_period_volatility_percent
        ),
        maximum_allowed_annualized_volatility_percent=(
            config.maximum_annualized_volatility_percent
        ),
        period_limit_breached=period_limit_breached,
        annualized_limit_breached=annualized_limit_breached,
        approved=not reasons,
        reasons=tuple(reasons),
      )
              
