
"""Weighted strategy scoring for UTIS."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable, Mapping

from app.strategies.models import StrategySignal


@dataclass(frozen=True)
class ScoringConfig:
    """Thresholds used when combining strategy signals."""

    minimum_directional_score: Decimal = Decimal("60")
    minimum_agreement_percent: Decimal = Decimal("50")
    minimum_score_margin: Decimal = Decimal("10")

    def __post_init__(self) -> None:
        if not Decimal("0") <= self.minimum_directional_score <= Decimal("100"):
            raise ValueError("Directional score must be between 0 and 100.")

        if not Decimal("0") <= self.minimum_agreement_percent <= Decimal("100"):
            raise ValueError("Agreement percentage must be between 0 and 100.")

        if not Decimal("0") <= self.minimum_score_margin <= Decimal("100"):
            raise ValueError("Score margin must be between 0 and 100.")


@dataclass(frozen=True)
class ScoreResult:
    """Combined scores and supporting information."""

    symbol: str
    market: str
    timeframe: str
    buy_score: Decimal
    sell_score: Decimal
    directional_score: Decimal
    agreement_percent: Decimal
    score_margin: Decimal
    candidate_direction: str | None
    eligible: bool
    reasons: tuple[str, ...]


def score_strategies(
    signals: Iterable[StrategySignal],
    weights: Mapping[str, Decimal] | None = None,
    config: ScoringConfig | None = None,
) -> ScoreResult:
    """
    Combine strategy confidence values into BUY and SELL scores.

    Strategy confidence must be between 0 and 1.
    Strategy weights must be positive.
    WAIT and NO_TRADE signals do not support either direction,
    but their weights remain part of the total weight.
    """

    signal_list = list(signals)

    if not signal_list:
        raise ValueError("At least one strategy signal is required.")

    config = config or ScoringConfig()
    weights = weights or {}

    first = signal_list[0]
    symbol = first.symbol
    market = first.market
    timeframe = first.timeframe

    seen_strategy_ids: set[str] = set()

    total_weight = Decimal("0")
    buy_weighted_score = Decimal("0")
    sell_weighted_score = Decimal("0")
    buy_support_weight = Decimal("0")
    sell_support_weight = Decimal("0")

    for signal in signal_list:
        if not signal.strategy_id.strip():
            raise ValueError("Strategy ID cannot be empty.")

        if signal.strategy_id in seen_strategy_ids:
            raise ValueError(
                f"Duplicate strategy signal: {signal.strategy_id}"
            )

        seen_strategy_ids.add(signal.strategy_id)

        if (
            signal.symbol != symbol
            or signal.market != market
            or signal.timeframe != timeframe
        ):
            raise ValueError(
                "All strategy signals must use the same "
                "symbol, market, and timeframe."
            )

        if signal.direction not in ("BUY", "SELL", "WAIT", "NO_TRADE"):
            raise ValueError(
                f"Unsupported direction: {signal.direction}"
            )

        if not Decimal("0") <= signal.confidence <= Decimal("1"):
            raise ValueError(
                f"Invalid confidence from {signal.strategy_id}."
            )

        weight = weights.get(
            signal.strategy_id,
            Decimal("1"),
        )

        if not isinstance(weight, Decimal) or weight <= 0:
            raise ValueError(
                f"Weight for {signal.strategy_id} must be a positive Decimal."
            )

        total_weight += weight

        if signal.direction == "BUY":
            buy_weighted_score += signal.confidence * weight
            buy_support_weight += weight

        elif signal.direction == "SELL":
            sell_weighted_score += signal.confidence * weight
            sell_support_weight += weight

    buy_score = (
        buy_weighted_score / total_weight
    ) * Decimal("100")

    sell_score = (
        sell_weighted_score / total_weight
    ) * Decimal("100")

    score_margin = abs(buy_score - sell_score)

    candidate_direction: str | None = None
    winning_score = Decimal("0")
    winning_support_weight = Decimal("0")

    if buy_score > sell_score:
        candidate_direction = "BUY"
        winning_score = buy_score
        winning_support_weight = buy_support_weight

    elif sell_score > buy_score:
        candidate_direction = "SELL"
        winning_score = sell_score
        winning_support_weight = sell_support_weight

    agreement_percent = (
        winning_support_weight / total_weight
    ) * Decimal("100")

    reasons: list[str] = []

    if candidate_direction is None:
        reasons.append("BUY and SELL scores are tied.")
    else:
        if winning_score < config.minimum_directional_score:
            reasons.append("Directional score is below the minimum.")

        if agreement_percent < config.minimum_agreement_percent:
            reasons.append("Strategy agreement is below the minimum.")

        if score_margin < config.minimum_score_margin:
            reasons.append("Score margin is below the minimum.")

    eligible = candidate_direction is not None and not reasons

    return ScoreResult(
        symbol=symbol,
        market=market,
        timeframe=timeframe,
        buy_score=buy_score,
        sell_score=sell_score,
        directional_score=winning_score,
        agreement_percent=agreement_percent,
        score_margin=score_margin,
        candidate_direction=candidate_direction,
        eligible=eligible,
        reasons=tuple(reasons),
      )
  
