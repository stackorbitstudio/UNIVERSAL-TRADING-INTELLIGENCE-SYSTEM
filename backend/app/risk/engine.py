
"""Central risk management engine for the UTIS trading system."""

from dataclasses import dataclass
from decimal import Decimal

from app.risk.approval import (
    ApprovalConfig,
    ApprovalResult,
    evaluate_approval,
)
from app.risk.models import RiskContext, RiskProfile
from app.risk.validator import (
    RiskValidationResult,
    RiskValidatorConfig,
    validate_trade_risk,
)


@dataclass(frozen=True)
class RiskEngineConfig:
    """Configuration for the complete risk management engine."""

    validator_config: RiskValidatorConfig = RiskValidatorConfig()
    approval_config: ApprovalConfig = ApprovalConfig()

    def __post_init__(self) -> None:
        if not isinstance(
            self.validator_config,
            RiskValidatorConfig,
        ):
            raise TypeError(
                "validator_config must be a RiskValidatorConfig."
            )

        if not isinstance(
            self.approval_config,
            ApprovalConfig,
        ):
            raise TypeError(
                "approval_config must be an ApprovalConfig."
            )


@dataclass(frozen=True)
class RiskEngineResult:
    """Combined validation and final approval output."""

    validation: RiskValidationResult
    approval: ApprovalResult

    def __post_init__(self) -> None:
        if not isinstance(self.validation, RiskValidationResult):
            raise TypeError(
                "validation must be a RiskValidationResult."
            )

        if not isinstance(self.approval, ApprovalResult):
            raise TypeError(
                "approval must be an ApprovalResult."
            )

        if (
            self.approval.validation_approved
            != self.validation.assessment.approved
        ):
            raise ValueError(
                "Approval and validation results are inconsistent."
            )

        if self.approval.approved and not self.validation.assessment.approved:
            raise ValueError(
                "Risk engine cannot approve a failed validation."
            )

    @property
    def approved(self) -> bool:
        """Return whether the trade received final approval."""
        return self.approval.approved

    @property
    def status(self) -> str:
        """Return the final approval status."""
        return self.approval.status

    @property
    def reasons(self) -> tuple[str, ...]:
        """Return final approval reasons."""
        return self.approval.reasons


class RiskEngine:
    """Coordinate trade-risk validation and final approval."""

    def __init__(
        self,
        profile: RiskProfile | None = None,
        config: RiskEngineConfig | None = None,
    ) -> None:
        if profile is None:
            profile = RiskProfile()
        elif not isinstance(profile, RiskProfile):
            raise TypeError(
                "profile must be a RiskProfile instance."
            )

        if config is None:
            config = RiskEngineConfig()
        elif not isinstance(config, RiskEngineConfig):
            raise TypeError(
                "config must be a RiskEngineConfig instance."
            )

        self.profile = profile
        self.config = config

    def evaluate(
        self,
        context: RiskContext,
        *,
        risk_amount: Decimal | None = None,
        position_size: Decimal | None = None,
        reward_risk_ratio: Decimal | None = None,
        proposed_exposure: Decimal | None = None,
        correlation: Decimal | None = None,
        current_drawdown_percent: Decimal | None = None,
        manual_approval_granted: bool | None = None,
    ) -> RiskEngineResult:
        """
        Validate a proposed trade and produce its approval result.

        No orders are placed and no funds are moved.
        """

        if not isinstance(context, RiskContext):
            raise TypeError(
                "context must be a RiskContext instance."
            )

        validation = validate_trade_risk(
            context=context,
            profile=self.profile,
            risk_amount=risk_amount,
            position_size=position_size,
            reward_risk_ratio=reward_risk_ratio,
            proposed_exposure=proposed_exposure,
            correlation=correlation,
            current_drawdown_percent=current_drawdown_percent,
            config=self.config.validator_config,
        )

        approval = evaluate_approval(
            validation=validation,
            config=self.config.approval_config,
            manual_approval_granted=manual_approval_granted,
        )

        return RiskEngineResult(
            validation=validation,
            approval=approval,
        )


def evaluate_trade(
    context: RiskContext,
    profile: RiskProfile | None = None,
    config: RiskEngineConfig | None = None,
    **metrics: Decimal | bool | None,
) -> RiskEngineResult:
    """Convenience function for a one-time risk evaluation."""

    engine = RiskEngine(
        profile=profile,
        config=config,
    )

    return engine.evaluate(
        context,
        **metrics,
    )
    
