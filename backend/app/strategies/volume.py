
from .base import BaseStrategy, candle_values, average
from .models import StrategyConfig


class VolumeStrategy(BaseStrategy):
    strategy_id = "volume"

    def evaluate(
        self,
        candles,
        symbol,
        market,
        timeframe,
        config=None,
    ):
        config = config or StrategyConfig()

        if len(candles) < 4:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient candles for volume analysis",
            )

        try:
            volumes = [
                float(candle["volume"])
                for candle in candles
            ]

            closes = candle_values(candles)

        except (KeyError, TypeError, ValueError):
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "NO_TRADE",
                "Invalid volume or candle data",
            )

        if len(closes) < 2:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient closing prices",
            )

        if any(volume < 0 for volume in volumes):
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "NO_TRADE",
                "Negative volume values are invalid",
            )

        baseline_volume = average(volumes[-4:-1])
        current_volume = volumes[-1]

        volume_multiplier = 1.5

        strong_volume = (
            baseline_volume > 0
            and current_volume > baseline_volume * volume_multiplier
        )

        if strong_volume and closes[-1] > closes[-2]:
            direction = "BUY"
            confidence = "0.55"
            reason = "Volume expansion with upward price movement"

        elif strong_volume and closes[-1] < closes[-2]:
            direction = "SELL"
            confidence = "0.55"
            reason = "Volume expansion with downward price movement"

        else:
            direction = "WAIT"
            confidence = "0"
            reason = "No qualifying volume expansion detected"

        return self._signal(
            strategy_id=self.strategy_id,
            symbol=symbol,
            market=market,
            timeframe=timeframe,
            direction=direction,
            reason=reason,
            confidence=confidence,
            entry=closes[-1],
            metadata={
                "current_volume": current_volume,
                "baseline_volume": baseline_volume,
                "volume_multiplier": volume_multiplier,
            },
      )
          
