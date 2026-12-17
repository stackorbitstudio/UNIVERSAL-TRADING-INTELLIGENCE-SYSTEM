
"""Central trade-risk validation for the UTIS risk management system."""

from dataclasses import dataclass
from decimal import Decimal

from app.risk.limits import RiskLimitResult, evaluate_risk_limits
from app.risk.models import RiskAssessment, RiskContext, RiskProfile


@dataclass(frozen=True)
class RiskValidatorConfig:
    """Configuration for the central risk validator."""

    require_take_profit: bool = True
    reject_wait_signals: bool = True
    reject_no_trade_signals: bool = True

    def __post_init__(self) -> None:
        values = (
            self.require_take_profit,
            self.reject_wait_signals,
            self.reject_no_trade_signals,
        )

        if any(not isinstance(value, bool) for value in values):
            raise TypeError(
                "Validator configuration values must be boolean."
            )


@dataclass(frozen=True)
class RiskValidationResult:
    """Complete output from central trade-risk validation."""

    assessment: RiskAssessment
    limit_result: RiskLimitResult
    symbol: str
    market: str
    timeframe: str
    direction: str

    def __post_init__(self) -> None:
        if not isinstance(self.assessment, RiskAssessment):
            raise TypeError("assessment must be a RiskAssessment.")

        if not isinstance(self.limit_result, RiskLimitResult):
            raise TypeError("limit_result must be a RiskLimitResult.")

        for name, value in (
            ("symbol", self.symbol),
            ("market", self.market),
            ("timeframe", self.timeframe),
            ("direction", self.direction),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} cannot be empty.")

        # A failed risk limit must never result in approval.
        # However, validation may reject a trade for additional reasons
        # even when all quantitative risk limits have passed.
        if self.assessment.approved and not self.limit_result.approved:
            raise ValueError(
                "Assessment cannot approve when risk limits failed."
            )


def validate_trade_risk(
    context: RiskContext,
    profile: RiskProfile | None = None,
    *,
    risk_amount: Decimal | None = None,
    position_size: Decimal | None = None,
    reward_risk_ratio: Decimal | None = None,
    proposed_exposure: Decimal | None = None,
    correlation: Decimal | None = None,
    current_drawdown_percent: Decimal | None = None,
    config: RiskValidatorConfig | None = None,
) -> RiskValidationResult:
    """
    Validate a proposed trade against the configured risk profile.

    This function does not execute trades, place orders, fetch market
    data, calculate indicators, or guarantee future trading outcomes.

    Optional metrics are checked when supplied. Risk amount and
    position size must use compatible account and instrument units.
    """

    if not isinstance(context, RiskContext):
        raise TypeError("context must be a RiskContext instance.")

    if profile is None:
        profile = RiskProfile()
    elif not isinstance(profile, RiskProfile):
        raise TypeError("profile must be a RiskProfile instance.")

    if config is None:
        config = RiskValidatorConfig()
    elif not isinstance(config, RiskValidatorConfig):
        raise TypeError("config must be a RiskValidatorConfig instance.")

    optional_values = (
        ("risk_amount", risk_amount),
        ("position_size", position_size),
        ("reward_risk_ratio", reward_risk_ratio),
        ("proposed_exposure", proposed_exposure),
        ("correlation", correlation),
        ("current_drawdown_percent", current_drawdown_percent),
    )

    for name, value in optional_values:
        if value is None:
            continue

        if isinstance(value, bool) or not isinstance(value, Decimal):
            raise TypeError(f"{name} must be a Decimal.")

        if not value.is_finite():
            raise ValueError(f"{name} must be finite.")

        if value < 0 and name != "correlation":
            raise ValueError(f"{name} cannot be negative.")

    if correlation is not None and not (
        Decimal("-1") <= correlation <= Decimal("1")
    ):
        raise ValueError("Correlation must be between -1 and 1.")

    reasons: list[str] = []

    # Direction checks.
    if context.direction == "WAIT" and config.reject_wait_signals:
        reasons.append(
            "WAIT signals cannot be approved as trade entries."
        )

    if context.direction == "NO_TRADE" and config.reject_no_trade_signals:
        reasons.append("NO_TRADE signals cannot be approved.")

    is_trade = context.direction in ("BUY", "SELL")

    # Price-level validation.
    if is_trade:
        if context.entry_price is None:
            reasons.append("Trade entry price is missing.")

        if context.stop_loss is None:
            if profile.require_stop_loss:
                reasons.append("A stop loss is required.")
        elif context.entry_price is not None:
            if context.direction == "BUY":
                if context.stop_loss >= context.entry_price:
                    reasons.append(
                        "BUY stop loss must be below the entry price."
                    )
            elif context.stop_loss <= context.entry_price:
                reasons.append(
                    "SELL stop loss must be above the entry price."
                )

        if context.take_profit is None:
            if config.require_take_profit:
                reasons.append("A take-profit price is required.")
        elif context.entry_price is not None:
            if context.direction == "BUY":
                if context.take_profit <= context.entry_price:
                    reasons.append(
                        "BUY take profit must be above the entry price."
                    )
            elif context.take_profit >= context.entry_price:
                reasons.append(
                    "SELL take profit must be below the entry price."
                )

    # Calculate reward/risk from supplied prices if not provided.
    calculated_ratio = reward_risk_ratio

    if (
        calculated_ratio is None
        and is_trade
        and context.entry_price is not None
        and context.stop_loss is not None
        and context.take_profit is not None
    ):
        if context.direction == "BUY":
            risk_distance = context.entry_price - context.stop_loss
            reward_distance = context.take_profit - context.entry_price
        else:
            risk_distance = context.stop_loss - context.entry_price
            reward_distance = context.entry_price - context.take_profit

        if risk_distance > 0 and reward_distance > 0:
            calculated_ratio = reward_distance / risk_distance

    # Evaluate configured quantitative risk limits.
    limit_result = evaluate_risk_limits(
        context=context,
        profile=profile,
        risk_amount=risk_amount,
        reward_risk_ratio=calculated_ratio,
        proposed_exposure=proposed_exposure,
        correlation=correlation,
        current_drawdown_percent=current_drawdown_percent,
    )

    reasons.extend(limit_result.reasons)

    # Ensure rejection reasons are unique and stable.
    unique_reasons = tuple(dict.fromkeys(reasons))
    approved = len(unique_reasons) == 0

    assessment = RiskAssessment(
        status="APPROVED" if approved else "REJECTED",
        approved=approved,
        reasons=unique_reasons,
        risk_amount=risk_amount,
        position_size=position_size,
        reward_risk_ratio=calculated_ratio,
    )

    return RiskValidationResult(
        assessment=assessment,
        limit_result=limit_result,
        symbol=context.symbol,
        market=context.market,
        timeframe=context.timeframe,
        direction=context.direction,
        )
            
