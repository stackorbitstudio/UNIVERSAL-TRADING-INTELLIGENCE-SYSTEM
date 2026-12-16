
"""Central risk-limit validation for the UTIS risk management system."""

from dataclasses import dataclass
from decimal import Decimal

from app.risk.models import RiskContext, RiskProfile


HUNDRED = Decimal("100")


def _validate_decimal(
    value: Decimal,
    name: str,
    *,
    allow_none: bool = False,
) -> None:
    """Validate a Decimal input and reject non-finite values."""
    if value is None and allow_none:
        return

    if isinstance(value, bool) or not isinstance(value, Decimal):
        raise TypeError(f"{name} must be a Decimal.")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite.")


@dataclass(frozen=True)
class RiskLimitCheck:
    """Result of checking one risk-management limit."""

    name: str
    passed: bool
    actual_value: Decimal | int | None
    maximum_allowed: Decimal | int | None
    message: str

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Check name cannot be empty.")

        if not isinstance(self.passed, bool):
            raise TypeError("passed must be a boolean.")

        if not isinstance(self.message, str) or not self.message.strip():
            raise ValueError("Check message cannot be empty.")

        for name, value in (
            ("actual_value", self.actual_value),
            ("maximum_allowed", self.maximum_allowed),
        ):
            if value is None:
                continue

            if isinstance(value, bool) or not isinstance(
                value, (Decimal, int)
            ):
                raise TypeError(f"{name} must be a Decimal, integer or None.")

            if isinstance(value, Decimal) and not value.is_finite():
                raise ValueError(f"{name} must be finite.")


@dataclass(frozen=True)
class RiskLimitResult:
    """Combined result of all applicable risk-limit checks."""

    approved: bool
    checks: tuple[RiskLimitCheck, ...]
    reasons: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.approved, bool):
            raise TypeError("approved must be a boolean.")

        if not isinstance(self.checks, tuple):
            raise TypeError("checks must be a tuple.")

        if any(
            not isinstance(check, RiskLimitCheck)
            for check in self.checks
        ):
            raise TypeError("Every check must be a RiskLimitCheck.")

        if not isinstance(self.reasons, tuple):
            raise TypeError("reasons must be a tuple.")

        if any(
            not isinstance(reason, str) or not reason.strip()
            for reason in self.reasons
        ):
            raise ValueError("Every rejection reason must be non-empty.")

        expected_reasons = tuple(
            check.message for check in self.checks if not check.passed
        )

        if self.reasons != expected_reasons:
            raise ValueError("Risk-limit reasons are inconsistent.")

        if self.approved != (len(self.reasons) == 0):
            raise ValueError("Risk-limit approval status is inconsistent.")


def evaluate_risk_limits(
    context: RiskContext,
    profile: RiskProfile | None = None,
    *,
    risk_amount: Decimal | None = None,
    reward_risk_ratio: Decimal | None = None,
    proposed_exposure: Decimal | None = None,
    correlation: Decimal | None = None,
    current_drawdown_percent: Decimal | None = None,
) -> RiskLimitResult:
    """
    Evaluate available trade and portfolio values against a risk profile.

    Required context values:
        - account equity
        - current portfolio exposure
        - open position count
        - spread
        - estimated slippage

    Optional values:
        - risk_amount: estimated monetary loss at the stop loss
        - reward_risk_ratio: expected reward divided by expected risk
        - proposed_exposure: additional notional exposure for this trade
        - correlation: correlation with an existing portfolio position
        - current_drawdown_percent: current account drawdown percentage

    Optional checks are skipped when their values are not supplied.
    This function validates supplied values; it does not calculate
    position size, correlation, drawdown, or transaction costs.

    All monetary exposure and risk values must use the same account
    currency. Correlation must be a signed coefficient from -1 to 1.
    """

    if not isinstance(context, RiskContext):
        raise TypeError("context must be a RiskContext instance.")

    if profile is None:
        profile = RiskProfile()
    elif not isinstance(profile, RiskProfile):
        raise TypeError("profile must be a RiskProfile instance.")

    optional_values = (
        ("risk_amount", risk_amount),
        ("reward_risk_ratio", reward_risk_ratio),
        ("proposed_exposure", proposed_exposure),
        ("correlation", correlation),
        ("current_drawdown_percent", current_drawdown_percent),
    )

    for name, value in optional_values:
        _validate_decimal(value, name, allow_none=True)

    if risk_amount is not None and risk_amount < 0:
        raise ValueError("risk_amount cannot be negative.")

    if reward_risk_ratio is not None and reward_risk_ratio < 0:
        raise ValueError("reward_risk_ratio cannot be negative.")

    if proposed_exposure is not None and proposed_exposure < 0:
        raise ValueError("proposed_exposure cannot be negative.")

    if correlation is not None and not (
        Decimal("-1") <= correlation <= Decimal("1")
    ):
        raise ValueError("correlation must be between -1 and 1.")

    if (
        current_drawdown_percent is not None
        and not (
            Decimal("0")
            <= current_drawdown_percent
            <= HUNDRED
        )
    ):
        raise ValueError(
            "current_drawdown_percent must be between 0 and 100."
        )

    checks: list[RiskLimitCheck] = []

    def add_check(
        name: str,
        passed: bool,
        actual: Decimal | int | None,
        maximum: Decimal | int | None,
        message: str,
    ) -> None:
        checks.append(
            RiskLimitCheck(
                name=name,
                passed=passed,
                actual_value=actual,
                maximum_allowed=maximum,
                message=message,
            )
        )

    # Stop-loss requirement.
    if profile.require_stop_loss and context.direction in ("BUY", "SELL"):
        stop_loss_present = context.stop_loss is not None

        add_check(
            name="stop_loss",
            passed=stop_loss_present,
            actual=Decimal("1") if stop_loss_present else Decimal("0"),
            maximum=Decimal("1"),
            message="A stop loss is required for this trade.",
        )

    # Per-trade monetary risk.
    if risk_amount is not None:
        risk_percent = (
            risk_amount / context.account_equity
        ) * HUNDRED

        add_check(
            name="per_trade_risk",
            passed=(
                risk_percent <= profile.max_risk_per_trade_percent
            ),
            actual=risk_percent,
            maximum=profile.max_risk_per_trade_percent,
            message=(
                "Estimated per-trade risk exceeds the configured limit."
            ),
        )

    # Portfolio exposure, including any proposed new position.
    total_exposure = context.current_portfolio_exposure

    if proposed_exposure is not None:
        total_exposure += proposed_exposure

    exposure_percent = (
        total_exposure / context.account_equity
    ) * HUNDRED

    add_check(
        name="portfolio_exposure",
        passed=(
            exposure_percent
            <= profile.max_portfolio_exposure_percent
        ),
        actual=exposure_percent,
        maximum=profile.max_portfolio_exposure_percent,
        message=(
            "Portfolio exposure exceeds the configured limit."
        ),
    )

    # Maximum number of open positions.
    resulting_positions = context.open_positions

    if proposed_exposure is not None and proposed_exposure > 0:
        resulting_positions += 1

    add_check(
        name="open_positions",
        passed=(
            resulting_positions <= profile.maximum_open_positions
        ),
        actual=resulting_positions,
        maximum=profile.maximum_open_positions,
        message=(
            "Maximum number of open positions would be exceeded."
        ),
    )

    # Spread.
    add_check(
        name="spread",
        passed=(
            context.spread_bps <= profile.maximum_spread_bps
        ),
        actual=context.spread_bps,
        maximum=profile.maximum_spread_bps,
        message="Market spread exceeds the configured limit.",
    )

    # Estimated slippage.
    add_check(
        name="slippage",
        passed=(
            context.estimated_slippage_bps
            <= profile.maximum_slippage_bps
        ),
        actual=context.estimated_slippage_bps,
        maximum=profile.maximum_slippage_bps,
        message="Estimated slippage exceeds the configured limit.",
    )

    # Minimum reward-to-risk ratio.
    if reward_risk_ratio is not None:
        add_check(
            name="reward_risk_ratio",
            passed=(
                reward_risk_ratio
                >= profile.minimum_reward_risk_ratio
            ),
            actual=reward_risk_ratio,
            maximum=profile.minimum_reward_risk_ratio,
            message=(
                "Reward-to-risk ratio is below the configured minimum."
            ),
        )

    # Maximum absolute correlation.
    if correlation is not None:
        absolute_correlation = abs(correlation)

        add_check(
            name="correlation",
            passed=(
                absolute_correlation
                <= profile.maximum_correlation
            ),
            actual=absolute_correlation,
            maximum=profile.maximum_correlation,
            message=(
                "Absolute correlation exceeds the configured limit."
            ),
        )

    # Maximum account drawdown.
    if current_drawdown_percent is not None:
        add_check(
            name="drawdown",
            passed=(
                current_drawdown_percent
                <= profile.max_drawdown_percent
            ),
            actual=current_drawdown_percent,
            maximum=profile.max_drawdown_percent,
            message=(
                "Current drawdown exceeds the configured maximum."
            ),
        )

    reasons = tuple(
        check.message for check in checks if not check.passed
    )

    return RiskLimitResult(
        approved=not reasons,
        checks=tuple(checks),
        reasons=reasons,
  )
                          
