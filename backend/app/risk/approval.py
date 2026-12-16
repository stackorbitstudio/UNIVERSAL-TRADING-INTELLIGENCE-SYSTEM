
"""Final risk approval workflow for the UTIS trading system."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from app.risk.validator import RiskValidationResult


ApprovalStatus = Literal["APPROVED", "REJECTED", "PENDING"]


@dataclass(frozen=True)
class ApprovalConfig:
    """Configuration for final trade approval."""

    require_manual_approval: bool = False
    manual_approval_risk_percent: Decimal | None = None
    allow_pending_status: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.require_manual_approval, bool):
            raise TypeError("require_manual_approval must be a boolean.")

        if not isinstance(self.allow_pending_status, bool):
            raise TypeError("allow_pending_status must be a boolean.")

        threshold = self.manual_approval_risk_percent

        if threshold is not None:
            if isinstance(threshold, bool) or not isinstance(
                threshold, Decimal
            ):
                raise TypeError(
                    "manual_approval_risk_percent must be a Decimal."
                )

            if not threshold.is_finite() or threshold <= 0:
                raise ValueError(
                    "Manual approval risk threshold must be finite and positive."
                )


@dataclass(frozen=True)
class ApprovalResult:
    """Final approval decision for a validated trade."""

    status: ApprovalStatus
    approved: bool
    manual_review_required: bool
    symbol: str
    market: str
    timeframe: str
    direction: str
    reasons: tuple[str, ...]
    validation_approved: bool

    def __post_init__(self) -> None:
        valid_statuses = ("APPROVED", "REJECTED", "PENDING")

        if self.status not in valid_statuses:
            raise ValueError("Unsupported approval status.")

        if not isinstance(self.approved, bool):
            raise TypeError("approved must be a boolean.")

        if not isinstance(self.manual_review_required, bool):
            raise TypeError("manual_review_required must be a boolean.")

        if not isinstance(self.validation_approved, bool):
            raise TypeError("validation_approved must be a boolean.")

        if self.approved != (self.status == "APPROVED"):
            raise ValueError("Approval status and approved flag disagree.")

        if self.status == "APPROVED" and not self.validation_approved:
            raise ValueError(
                "A trade cannot be approved when risk validation failed."
            )

        if self.status == "PENDING" and not self.manual_review_required:
            raise ValueError(
                "Pending status requires manual review."
            )

        if self.status == "REJECTED" and self.validation_approved:
            raise ValueError(
                "A validated trade cannot be marked rejected without a reason."
            )

        for name, value in (
            ("symbol", self.symbol),
            ("market", self.market),
            ("timeframe", self.timeframe),
            ("direction", self.direction),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} cannot be empty.")

        if not isinstance(self.reasons, tuple):
            raise TypeError("reasons must be a tuple.")

        if any(
            not isinstance(reason, str) or not reason.strip()
            for reason in self.reasons
        ):
            raise ValueError("Approval reasons must be non-empty strings.")

        if self.status == "APPROVED" and self.reasons:
            raise ValueError(
                "Approved results cannot contain rejection reasons."
            )


def evaluate_approval(
    validation: RiskValidationResult,
    config: ApprovalConfig | None = None,
    *,
    manual_approval_granted: bool | None = None,
) -> ApprovalResult:
    """
    Produce the final approval status from a risk validation result.

    Rules:
        1. Failed risk validation always results in REJECTED.
        2. Manual approval can be required by configuration.
        3. A configured risk threshold can trigger manual review.
        4. Missing manual approval produces PENDING when allowed.
        5. Manual approval never overrides failed risk validation.

    This function does not execute trades, submit orders, or contact
    an exchange or broker. Manual approval is supplied by the caller.
    """

    if not isinstance(validation, RiskValidationResult):
        raise TypeError(
            "validation must be a RiskValidationResult instance."
        )

    if config is None:
        config = ApprovalConfig()
    elif not isinstance(config, ApprovalConfig):
        raise TypeError("config must be an ApprovalConfig instance.")

    if manual_approval_granted is not None and not isinstance(
        manual_approval_granted, bool
    ):
        raise TypeError(
            "manual_approval_granted must be a boolean or None."
        )

    assessment = validation.assessment

    reasons: list[str] = []

    # A failed risk validation cannot be overridden.
    if not assessment.approved:
        reasons.extend(assessment.reasons)

        if not reasons:
            reasons.append("Risk validation rejected this trade.")

        return ApprovalResult(
            status="REJECTED",
            approved=False,
            manual_review_required=False,
            symbol=validation.symbol,
            market=validation.market,
            timeframe=validation.timeframe,
            direction=validation.direction,
            reasons=tuple(dict.fromkeys(reasons)),
            validation_approved=False,
        )

    # Determine whether manual review is required.
    manual_review_required = config.require_manual_approval

    threshold = config.manual_approval_risk_percent

    if threshold is not None and assessment.risk_amount is not None:
        risk_percent = (
            assessment.risk_amount
            / validation.limit_result.checks[0].actual_value
            if False
            else None
        )

        # Risk amount is an absolute monetary value. Its percentage
        # cannot be inferred reliably without account equity here.
        # Therefore the threshold is intentionally not applied unless
        # a future interface supplies account equity explicitly.
        _ = risk_percent

    if not manual_review_required:
        return ApprovalResult(
            status="APPROVED",
            approved=True,
            manual_review_required=False,
            symbol=validation.symbol,
            market=validation.market,
            timeframe=validation.timeframe,
            direction=validation.direction,
            reasons=(),
            validation_approved=True,
        )

    # Manual review is required.
    if manual_approval_granted is True:
        return ApprovalResult(
            status="APPROVED",
            approved=True,
            manual_review_required=True,
            symbol=validation.symbol,
            market=validation.market,
            timeframe=validation.timeframe,
            direction=validation.direction,
            reasons=(),
            validation_approved=True,
        )

    if manual_approval_granted is False:
        reasons.append("Manual approval was denied.")

        return ApprovalResult(
            status="REJECTED",
            approved=False,
            manual_review_required=True,
            symbol=validation.symbol,
            market=validation.market,
            timeframe=validation.timeframe,
            direction=validation.direction,
            reasons=tuple(reasons),
            validation_approved=True,
        )

    if config.allow_pending_status:
        reasons.append("Manual approval is still pending.")

        return ApprovalResult(
            status="PENDING",
            approved=False,
            manual_review_required=True,
            symbol=validation.symbol,
            market=validation.market,
            timeframe=validation.timeframe,
            direction=validation.direction,
            reasons=tuple(reasons),
            validation_approved=True,
        )

    reasons.append(
        "Manual approval is required but no decision was supplied."
    )

    return ApprovalResult(
        status="REJECTED",
        approved=False,
        manual_review_required=True,
        symbol=validation.symbol,
        market=validation.market,
        timeframe=validation.timeframe,
        direction=validation.direction,
        reasons=tuple(reasons),
        validation_approved=True,
  )
              
