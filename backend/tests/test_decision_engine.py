
from decimal import Decimal

import pytest

from app.risk.decision import DecisionResult, decide_signal
from app.risk.scoring import (
    ScoreResult,
    ScoringConfig,
    score_strategies,
)
from app.strategies.models import StrategySignal


def make_signal(
    strategy_id="strategy_1",
    direction="BUY",
    confidence="0.90",
    symbol="BTCUSDT",
    market="crypto",
    timeframe="1h",
):
    """Create a valid strategy signal for decision-engine tests."""
    return StrategySignal(
        strategy_id=strategy_id,
        symbol=symbol,
        market=market,
        timeframe=timeframe,
        direction=direction,
        reason=f"{strategy_id} test signal",
        confidence=Decimal(confidence),
    )


def make_score(
    candidate_direction="BUY",
    eligible=True,
    reasons=(),
):
    """Create a ScoreResult using the actual scoring interface."""
    return ScoreResult(
        symbol="BTCUSDT",
        market="crypto",
        timeframe="1h",
        buy_score=Decimal("90"),
        sell_score=Decimal("10"),
        directional_score=Decimal("90"),
        agreement_percent=Decimal("75"),
        score_margin=Decimal("80"),
        candidate_direction=candidate_direction,
        eligible=eligible,
        reasons=tuple(reasons),
    )


# ==========================================================
# DECISION RESULT CONTRACT
# ==========================================================

def assert_decision_contract(result, expected_direction):
    assert isinstance(result, DecisionResult)
    assert result.symbol == "BTCUSDT"
    assert result.market == "crypto"
    assert result.timeframe == "1h"
    assert result.direction == expected_direction

    assert result.direction in {
        "BUY",
        "SELL",
        "WAIT",
        "NO_TRADE",
    }

    assert isinstance(result.approved_by_scoring, bool)
    assert isinstance(result.buy_score, float)
    assert isinstance(result.sell_score, float)
    assert isinstance(result.directional_score, float)
    assert isinstance(result.agreement_percent, float)
    assert isinstance(result.score_margin, float)

    assert isinstance(result.reasons, tuple)
    assert all(
        isinstance(reason, str) and reason.strip()
        for reason in result.reasons
    )


# ==========================================================
# BUY / SELL DECISIONS
# ==========================================================

@pytest.mark.parametrize(
    ("candidate_direction", "expected_direction"),
    [
        ("BUY", "BUY"),
        ("SELL", "SELL"),
    ],
)
def test_decide_signal_approves_eligible_direction(
    candidate_direction,
    expected_direction,
):
    score = make_score(
        candidate_direction=candidate_direction,
        eligible=True,
    )

    result = decide_signal(score)

    assert_decision_contract(result, expected_direction)
    assert result.approved_by_scoring is True
    assert (
        f"{expected_direction} decision passed scoring requirements."
        in result.reasons
    )


def test_buy_decision_preserves_score_values():
    result = decide_signal(make_score())

    assert result.direction == "BUY"
    assert result.buy_score == 90.0
    assert result.sell_score == 10.0
    assert result.directional_score == 90.0
    assert result.agreement_percent == 75.0
    assert result.score_margin == 80.0


# ==========================================================
# WAIT / NO_TRADE DECISIONS
# ==========================================================

def test_ineligible_buy_candidate_becomes_wait():
    score = make_score(
        candidate_direction="BUY",
        eligible=False,
        reasons=("Directional score is below the minimum.",),
    )

    result = decide_signal(score)

    assert_decision_contract(result, "WAIT")
    assert result.approved_by_scoring is False
    assert result.reasons == (
        "Directional score is below the minimum.",
    )


def test_ineligible_sell_candidate_becomes_wait():
    score = make_score(
        candidate_direction="SELL",
        eligible=False,
        reasons=("Strategy agreement is below the minimum.",),
    )

    result = decide_signal(score)

    assert_decision_contract(result, "WAIT")
    assert result.approved_by_scoring is False


def test_missing_candidate_becomes_no_trade():
    score = make_score(
        candidate_direction=None,
        eligible=False,
        reasons=("BUY and SELL scores are tied.",),
    )

    result = decide_signal(score)

    assert_decision_contract(result, "NO_TRADE")
    assert result.approved_by_scoring is False
    assert result.reasons == (
        "BUY and SELL scores are tied.",
    )


def test_no_trade_adds_reason_when_none_was_provided():
    score = make_score(
        candidate_direction=None,
        eligible=False,
        reasons=(),
    )

    result = decide_signal(score)

    assert result.direction == "NO_TRADE"
    assert result.reasons == (
        "No clear directional candidate was found.",
    )


def test_wait_adds_reason_when_none_was_provided():
    score = make_score(
        candidate_direction="BUY",
        eligible=False,
        reasons=(),
    )

    result = decide_signal(score)

    assert result.direction == "WAIT"
    assert result.reasons == (
        "Scoring requirements were not satisfied.",
    )


# ==========================================================
# INPUT VALIDATION
# ==========================================================

def test_decide_signal_rejects_non_score_result():
    with pytest.raises(
        TypeError,
        match="score must be a ScoreResult instance",
    ):
        decide_signal({"direction": "BUY"})


def test_decide_signal_rejects_unsupported_candidate():
    score = make_score(
        candidate_direction="HOLD",
        eligible=True,
    )

    with pytest.raises(
        ValueError,
        match="Unsupported candidate direction",
    ):
        decide_signal(score)


@pytest.mark.parametrize(
    "invalid_eligibility",
    [
        "true",
        1,
        None,
    ],
)
def test_decide_signal_requires_boolean_eligibility(
    invalid_eligibility,
):
    score = make_score(
        candidate_direction="BUY",
        eligible=invalid_eligibility,
    )

    with pytest.raises(
        ValueError,
        match="Score eligibility must be a boolean",
    ):
        decide_signal(score)


# ==========================================================
# STRATEGY SCORING INTEGRATION
# ==========================================================

def test_strategy_scoring_produces_eligible_buy():
    signals = [
        make_signal("trend", "BUY", "1.00"),
        make_signal("momentum", "BUY", "0.90"),
        make_signal("volume", "WAIT", "0.50"),
    ]

    score = score_strategies(signals)
    result = decide_signal(score)

    assert score.candidate_direction == "BUY"
    assert score.eligible is True
    assert result.direction == "BUY"
    assert result.approved_by_scoring is True


def test_strategy_scoring_produces_eligible_sell():
    signals = [
        make_signal("trend", "SELL", "1.00"),
        make_signal("momentum", "SELL", "0.90"),
        make_signal("volume", "WAIT", "0.50"),
    ]

    score = score_strategies(signals)
    result = decide_signal(score)

    assert score.candidate_direction == "SELL"
    assert score.eligible is True
    assert result.direction == "SELL"
    assert result.approved_by_scoring is True


def test_strategy_scoring_turns_weak_candidate_into_wait():
    signals = [
        make_signal("trend", "BUY", "0.40"),
        make_signal("momentum", "WAIT", "0.50"),
    ]

    score = score_strategies(signals)
    result = decide_signal(score)

    assert score.candidate_direction == "BUY"
    assert score.eligible is False
    assert result.direction == "WAIT"


def test_strategy_scoring_turns_tied_scores_into_no_trade():
    signals = [
        make_signal("trend", "BUY", "0.80"),
        make_signal("momentum", "SELL", "0.80"),
    ]

    score = score_strategies(signals)
    result = decide_signal(score)

    assert score.candidate_direction is None
    assert score.eligible is False
    assert result.direction == "NO_TRADE"


def test_all_wait_signals_produce_no_trade():
    signals = [
        make_signal("trend", "WAIT", "0.70"),
        make_signal("momentum", "WAIT", "0.60"),
    ]

    score = score_strategies(signals)
    result = decide_signal(score)

    assert score.candidate_direction is None
    assert result.direction == "NO_TRADE"


# ==========================================================
# SCORING INPUT VALIDATION
# ==========================================================

def test_scoring_rejects_empty_signal_collection():
    with pytest.raises(
        ValueError,
        match="At least one strategy signal is required",
    ):
        score_strategies([])


def test_scoring_rejects_duplicate_strategy_ids():
    signals = [
        make_signal("trend", "BUY", "0.90"),
        make_signal("trend", "SELL", "0.80"),
    ]

    with pytest.raises(
        ValueError,
        match="Duplicate strategy signal",
    ):
        score_strategies(signals)


def test_scoring_rejects_mixed_market_instruments():
    signals = [
        make_signal(
            "trend",
            "BUY",
            "0.90",
            symbol="BTCUSDT",
        ),
        make_signal(
            "momentum",
            "BUY",
            "0.80",
            symbol="ETHUSDT",
        ),
    ]

    with pytest.raises(
        ValueError,
        match="same symbol, market, and timeframe",
    ):
        score_strategies(signals)


def test_scoring_rejects_invalid_confidence():
    signals = [
        make_signal("trend", "BUY", "1.20"),
    ]

    with pytest.raises(
        ValueError,
        match="Invalid confidence",
    ):
        score_strategies(signals)


def test_scoring_rejects_non_positive_strategy_weight():
    signals = [
        make_signal("trend", "BUY", "0.90"),
    ]

    with pytest.raises(
        ValueError,
        match="positive Decimal",
    ):
        score_strategies(
            signals,
            weights={"trend": Decimal("0")},
        )


# ==========================================================
# SCORING CONFIGURATION VALIDATION
# ==========================================================

@pytest.mark.parametrize(
    "config_values",
    [
        {"minimum_directional_score": Decimal("-1")},
        {"minimum_directional_score": Decimal("101")},
        {"minimum_agreement_percent": Decimal("-1")},
        {"minimum_agreement_percent": Decimal("101")},
        {"minimum_score_margin": Decimal("-1")},
        {"minimum_score_margin": Decimal("101")},
    ],
)
def test_scoring_config_rejects_out_of_range_thresholds(
    config_values,
):
    with pytest.raises(ValueError):
        ScoringConfig(**config_values)
    
