
"""Drawdown calculation and validation for UTIS risk management."""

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
class DrawdownConfig:
    """Configuration for account drawdown limits."""

    maximum_drawdown_percent: Decimal = Decimal("10.0")

    def __post_init__(self) -> None:
        _validate_decimal(
            self.maximum_drawdown_percent,
            "maximum_drawdown_percent",
        )

        if not (
            Decimal("0")
            < self.maximum_drawdown_percent
            <= Decimal("100")
        ):
            raise ValueError(
                "Maximum drawdown must be greater than 0 and at most 100."
            )


@dataclass(frozen=True)
class DrawdownResult:
    """Current and maximum drawdown measurements."""

    starting_equity: Decimal
    current_equity: Decimal
    current_peak_equity: Decimal
    current_drawdown_percent: Decimal
    maximum_drawdown_percent: Decimal
    maximum_allowed_drawdown_percent: Decimal
    maximum_drawdown_peak_index: int
    maximum_drawdown_trough_index: int
    observations: int
    limit_breached: bool
    approved: bool
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        decimal_values = (
            self.starting_equity,
            self.current_equity,
            self.current_peak_equity,
            self.current_drawdown_percent,
            self.maximum_drawdown_percent,
            self.maximum_allowed_drawdown_percent,
        )

        for value in decimal_values:
            _validate_decimal(value, "drawdown result value")

        if self.starting_equity <= 0:
            raise ValueError("Starting equity must be positive.")

        if self.current_equity <= 0:
            raise ValueError("Current equity must be positive.")

        if self.current_peak_equity <= 0:
            raise ValueError("Current peak equity must be positive.")

        if not (
            Decimal("0") <= self.current_drawdown_percent <= Decimal("100")
        ):
            raise ValueError("Invalid current drawdown percentage.")

        if not (
            Decimal("0") <= self.maximum_drawdown_percent <= Decimal("100")
        ):
            raise ValueError("Invalid maximum drawdown percentage.")

        if not (
            Decimal("0")
            < self.maximum_allowed_drawdown_percent
            <= Decimal("100")
        ):
            raise ValueError("Invalid maximum allowed drawdown.")

        if self.maximum_drawdown_peak_index < 0:
            raise ValueError("Peak index cannot be negative.")

        if self.maximum_drawdown_trough_index < 0:
            raise ValueError("Trough index cannot be negative.")

        if self.observations < 1:
            raise ValueError("At least one observation is required.")

        if self.maximum_drawdown_peak_index >= self.observations:
            raise ValueError("Peak index is outside the equity history.")

        if self.maximum_drawdown_trough_index >= self.observations:
            raise ValueError("Trough index is outside the equity history.")

        if (
            self.maximum_drawdown_peak_index
            > self.maximum_drawdown_trough_index
        ):
            raise ValueError("Peak cannot occur after the trough.")

        if not isinstance(self.limit_breached, bool):
            raise TypeError("limit_breached must be a boolean.")

        if not isinstance(self.approved, bool):
            raise TypeError("approved must be a boolean.")

        expected_breach = (
            self.maximum_drawdown_percent
            > self.maximum_allowed_drawdown_percent
        )

        if self.limit_breached != expected_breach:
            raise ValueError("Drawdown breach flag is inconsistent.")

        if self.approved == self.limit_breached:
            raise ValueError("Drawdown approval status is inconsistent.")

        if self.approved and self.reasons:
            raise ValueError(
                "Approved drawdown results cannot contain rejection reasons."
            )


def calculate_drawdown(
    equity_curve: Sequence[Decimal],
    config: DrawdownConfig | None = None,
) -> DrawdownResult:
    """
    Calculate current and maximum peak-to-trough drawdown.

    equity_curve must contain chronological account-equity observations.
    Every observation must be a positive finite Decimal.

    Drawdown is measured as the percentage decline from the highest
    previously observed equity value. This function does not calculate
    equity from individual trades or adjust for deposits and withdrawals.
    """

    if isinstance(equity_curve, (str, bytes)):
        raise TypeError("equity_curve must be a sequence of Decimal values.")

    if not isinstance(equity_curve, Sequence):
        raise TypeError("equity_curve must be a sequence.")

    if len(equity_curve) == 0:
        raise ValueError("Equity history cannot be empty.")

    for value in equity_curve:
        _validate_decimal(value, "equity observation")

        if value <= 0:
            raise ValueError("Every equity observation must be positive.")

    config = config or DrawdownConfig()

    starting_equity = equity_curve[0]
    current_equity = equity_curve[-1]

    running_peak = equity_curve[0]
    running_peak_index = 0

    maximum_drawdown = Decimal("0")
    maximum_peak_index = 0
    maximum_trough_index = 0

    for index, equity in enumerate(equity_curve):
        if equity > running_peak:
            running_peak = equity
            running_peak_index = index

        drawdown_percent = (
            (running_peak - equity)
            / running_peak
        ) * Decimal("100")

        if drawdown_percent > maximum_drawdown:
            maximum_drawdown = drawdown_percent
            maximum_peak_index = running_peak_index
            maximum_trough_index = index

    current_peak_equity = running_peak

    current_drawdown = (
        (current_peak_equity - current_equity)
        / current_peak_equity
    ) * Decimal("100")

    limit_breached = (
        maximum_drawdown > config.maximum_drawdown_percent
    )

    reasons: list[str] = []

    if limit_breached:
        reasons.append(
            "Maximum historical drawdown exceeds the configured limit."
        )

    return DrawdownResult(
        starting_equity=starting_equity,
        current_equity=current_equity,
        current_peak_equity=current_peak_equity,
        current_drawdown_percent=current_drawdown,
        maximum_drawdown_percent=maximum_drawdown,
        maximum_allowed_drawdown_percent=(
            config.maximum_drawdown_percent
        ),
        maximum_drawdown_peak_index=maximum_peak_index,
        maximum_drawdown_trough_index=maximum_trough_index,
        observations=len(equity_curve),
        limit_breached=limit_breached,
        approved=not limit_breached,
        reasons=tuple(reasons),
    )
    
