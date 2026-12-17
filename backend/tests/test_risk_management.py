
"""Tests for the UTIS Phase 5 risk management system."""

from decimal import Decimal

import pytest

from app.risk.approval import ApprovalConfig
from app.risk.engine import (
    RiskEngine,
    RiskEngineConfig,
    evaluate_trade,
)
from app.risk.models import RiskContext, RiskProfile
from app.risk.validator import RiskValidatorConfig


def make_valid_context() -> RiskContext:
    """Create a valid BUY trade context for testing."""

    return RiskContext(
        symbol="BTCUSDT",
        market="CRYPTO",
        timeframe="1h",
        direction="BUY",
        entry_price=Decimal("100"),
        stop_loss=Decimal("95"),
        take_profit=Decimal("110"),
        account_equity=Decimal("1000"),
        available_capital=Decimal("800"),
        current_portfolio_exposure=Decimal("100"),
        open_positions=2,
        spread_bps=Decimal("5"),
        estimated_slippage_bps=Decimal("3"),
    )


def test_valid_trade_is_approved():
    """A trade within configured limits should be approved."""

    result = RiskEngine().evaluate(
        make_valid_context(),
        risk_amount=Decimal("10"),
        position_size=Decimal("2"),
    )

    assert result.approved is True
    assert result.status == "APPROVED"
    assert result.validation.assessment.approved is True


def test_excessive_trade_risk_is_rejected():
    """Risk above the configured maximum must be rejected."""

    result = RiskEngine().evaluate(
        make_valid_context(),
        risk_amount=Decimal("30"),
    )

    assert result.approved is False
    assert result.status == "REJECTED"
    assert any(
        "per-trade risk" in reason.lower()
        for reason in result.reasons
    )


def test_low_reward_risk_ratio_is_rejected():
    """A reward/risk ratio below the profile minimum is rejected."""

    result = RiskEngine().evaluate(
        make_valid_context(),
        reward_risk_ratio=Decimal("1.0"),
    )

    assert result.approved is False
    assert result.status == "REJECTED"


def test_excessive_portfolio_exposure_is_rejected():
    """Portfolio exposure above the configured limit is rejected."""

    result = RiskEngine().evaluate(
        make_valid_context(),
        proposed_exposure=Decimal("200"),
    )

    assert result.approved is False
    assert result.status == "REJECTED"


def test_manual_approval_produces_pending_status():
    """A trade awaiting required manual approval stays pending."""

    config = RiskEngineConfig(
        approval_config=ApprovalConfig(
            require_manual_approval=True,
            allow_pending_status=True,
        )
    )

    result = RiskEngine(config=config).evaluate(
        make_valid_context(),
        risk_amount=Decimal("10"),
    )

    assert result.approved is False
    assert result.status == "PENDING"
    assert result.approval.manual_review_required is True


def test_manual_approval_can_approve_valid_trade():
    """Manual approval can approve a trade that passed validation."""

    config = RiskEngineConfig(
        approval_config=ApprovalConfig(
            require_manual_approval=True,
        )
    )

    result = RiskEngine(config=config).evaluate(
        make_valid_context(),
        risk_amount=Decimal("10"),
        manual_approval_granted=True,
    )

    assert result.approved is True
    assert result.status == "APPROVED"


def test_manual_denial_rejects_validated_trade():
    """Manual denial rejects a trade even when validation passed."""

    config = RiskEngineConfig(
        approval_config=ApprovalConfig(
            require_manual_approval=True,
        )
    )

    result = RiskEngine(config=config).evaluate(
        make_valid_context(),
        risk_amount=Decimal("10"),
        manual_approval_granted=False,
    )

    assert result.approved is False
    assert result.status == "REJECTED"
    assert any(
        "denied" in reason.lower()
        for reason in result.reasons
    )


def test_invalid_risk_context_type_is_rejected():
    """The engine must reject an invalid context object."""

    with pytest.raises(TypeError):
        RiskEngine().evaluate("invalid context")


def test_invalid_risk_amount_type_is_rejected():
    """Risk amounts must be supplied as Decimal values."""

    with pytest.raises(TypeError):
        RiskEngine().evaluate(
            make_valid_context(),
            risk_amount=10,
        )


def test_evaluate_trade_convenience_function():
    """The convenience function should use the central engine."""

    result = evaluate_trade(
        context=make_valid_context(),
        risk_amount=Decimal("10"),
    )

    assert result.status == "APPROVED"
    assert result.approved is True


def test_custom_risk_profile_is_used():
    """A custom risk profile should control validation limits."""

    profile = RiskProfile(
        risk_per_trade_percent=Decimal("0.5"),
        max_risk_per_trade_percent=Decimal("1.0"),
    )

    result = RiskEngine(profile=profile).evaluate(
        make_valid_context(),
        risk_amount=Decimal("15"),
    )

    assert result.approved is False
    assert result.status == "REJECTED"


def test_missing_take_profit_is_rejected():
    """A BUY trade without take profit fails default validation."""

    context = RiskContext(
        symbol="BTCUSDT",
        market="CRYPTO",
        timeframe="1h",
        direction="BUY",
        entry_price=Decimal("100"),
        stop_loss=Decimal("95"),
        take_profit=None,
        account_equity=Decimal("1000"),
        available_capital=Decimal("800"),
    )

    result = RiskEngine().evaluate(
        context,
        risk_amount=Decimal("10"),
    )

    assert result.approved is False
    assert result.status == "REJECTED"


def test_non_trade_signal_is_rejected():
    """WAIT signals must not be approved as trade entries."""

    context = RiskContext(
        symbol="BTCUSDT",
        market="CRYPTO",
        timeframe="1h",
        direction="WAIT",
        entry_price=None,
        stop_loss=None,
        take_profit=None,
        account_equity=Decimal("1000"),
        available_capital=Decimal("800"),
    )

    result = RiskEngine().evaluate(context)

    assert result.approved is False
    assert result.status == "REJECTED"
