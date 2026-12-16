
from typing import Mapping, Sequence

from .models import StrategyConfig, StrategySignal
from .registry import build_strategy_registry


class StrategyEngine:
    """
    Central engine for evaluating registered UTIS strategies.

    The engine runs each strategy independently and collects
    its resulting signal. It does not execute trades.
    """

    def __init__(self, registry=None):
        self.registry = (
            registry
            if registry is not None
            else build_strategy_registry()
        )

    def evaluate(
        self,
        candles: Sequence[dict],
        symbol: str,
        market: str,
        timeframe: str,
        configs: Mapping[str, StrategyConfig] | None = None,
    ) -> list[StrategySignal]:

        if not candles:
            raise ValueError(
                "Candles cannot be empty."
            )

        if not symbol or not market or not timeframe:
            raise ValueError(
                "Symbol, market and timeframe are required."
            )

        configs = configs or {}

        results = []

        for strategy_id, strategy in self.registry.items():

            config = configs.get(strategy_id)

            if config is None:
                config = StrategyConfig()

            if not isinstance(config, StrategyConfig):
                raise TypeError(
                    f"Invalid configuration for strategy: {strategy_id}"
                )

            signal = strategy.evaluate(
                candles=candles,
                symbol=symbol,
                market=market,
                timeframe=timeframe,
                config=config,
            )

            if not isinstance(signal, StrategySignal):
                raise TypeError(
                    f"Strategy '{strategy_id}' returned an invalid signal."
                )

            results.append(signal)

        return results

    def get_registered_strategies(self) -> list[str]:
        """
        Return IDs of all registered strategies.
        """

        return list(self.registry.keys())

    def get_strategy_count(self) -> int:
        """
        Return the number of registered strategies.
        """

        return len(self.registry)
