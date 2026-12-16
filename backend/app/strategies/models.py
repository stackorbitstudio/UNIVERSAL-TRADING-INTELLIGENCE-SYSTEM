
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Literal


Direction = Literal["BUY", "SELL", "WAIT", "NO_TRADE"]


@dataclass(frozen=True)
class StrategyConfig:
    lookback: int = 50
    reward_risk: Decimal = Decimal("2")
    min_confidence: Decimal = Decimal("0.55")


@dataclass
class StrategySignal:
    strategy_id: str
    symbol: str
    market: str
    timeframe: str
    direction: Direction
    reason: str
    confidence: Decimal

    entry: Decimal | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None

    metadata: dict[str, Any] = field(default_factory=dict)
  
