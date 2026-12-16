
"""Final trading decision logic for UTIS."""

from dataclasses import dataclass
from typing import Literal

from app.risk.scoring import ScoreResult


DecisionDirection = Literal["BUY", "SELL", "WAIT", "NO_TRADE"]


@dataclass(frozen=True)
class DecisionResult:
    """Final decision produced from a strategy scoring result."""

    symbol: str
    market: str
    timeframe: str
    direction: DecisionDirection
    approved_by_scoring: bool
    buy_score: float
    sell_score: float
    directional_score: float
    agreement_percent: float
    score_margin: float
    reasons: tuple[str, ...]


def decide_signal(score: ScoreResult) -> DecisionResult:
    """
    Convert a ScoreResult into BUY, SELL, WAIT, or NO_TRADE.

    This function only makes a scoring-based direction decision.
    Stop-loss, take-profit, position sizing, and risk approval
    are handled by separate risk components.
    """

    if not isinstance(score, ScoreResult):
        raise TypeError("score must be a ScoreResult instance.")

    if score.candidate_direction not in ("BUY", "SELL", None):
        raise ValueError("Unsupported candidate direction.")

    if not isinstance(score.eligible, bool):
        raise ValueError("Score eligibility must be a boolean.")

    reasons = list(score.reasons)

    if score.candidate_direction is None:
        direction: DecisionDirection = "NO_TRADE"

        if not reasons:
            reasons.append("No clear directional candidate was found.")

    elif not score.eligible:
        direction = "WAIT"

        if not reasons:
            reasons.append(
                "Scoring requirements were not satisfied."
            )

    else:
        direction = score.candidate_direction

        reasons.append(
            f"{direction} decision passed scoring requirements."
        )

    return DecisionResult(
        symbol=score.symbol,
        market=score.market,
        timeframe=score.timeframe,
        direction=direction,
        approved_by_scoring=score.eligible,
        buy_score=float(score.buy_score),
        sell_score=float(score.sell_score),
        directional_score=float(score.directional_score),
        agreement_percent=float(score.agreement_percent),
        score_margin=float(score.score_margin),
        reasons=tuple(reasons),
    )
    
