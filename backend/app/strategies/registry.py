
from .trend_following import TrendFollowingStrategy
from .momentum import MomentumStrategy
from .price_action import PriceActionStrategy
from .mean_reversion import MeanReversionStrategy
from .market_structure import MarketStructureStrategy
from .liquidity import LiquidityStrategy
from .volume import VolumeStrategy
from .quantitative import QuantitativeStrategy


def build_strategy_registry():
    """
    Create and return all registered UTIS strategies.

    Each strategy is stored using its unique strategy_id.
    """

    strategies = [
        TrendFollowingStrategy(),
        MomentumStrategy(),
        PriceActionStrategy(),
        MeanReversionStrategy(),
        MarketStructureStrategy(),
        LiquidityStrategy(),
        VolumeStrategy(),
        QuantitativeStrategy(),
    ]

    registry = {}

    for strategy in strategies:
        if strategy.strategy_id in registry:
            raise ValueError(
                f"Duplicate strategy ID: {strategy.strategy_id}"
            )

        registry[strategy.strategy_id] = strategy

    return registry


def get_strategy(strategy_id):
    """
    Return a strategy by its registered ID.
    """

    registry = build_strategy_registry()

    if strategy_id not in registry:
        raise KeyError(
            f"Strategy not found: {strategy_id}"
        )

    return registry[strategy_id]
  
