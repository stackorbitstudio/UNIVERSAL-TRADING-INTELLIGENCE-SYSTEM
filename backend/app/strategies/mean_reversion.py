
from .base import BaseStrategy, candle_values, average
from .models import StrategyConfig


class MeanReversionStrategy(BaseStrategy):
    strategy_id = "mean_reversion"

    def evaluate(
        self,
        candles,
        symbol,
        market,
        timeframe,
        config=None,
    ):
        config = config or StrategyConfig()

        closes = candle_values(candles)

        lookback = max(3, config.lookback)

        if len(closes) < lookback:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient candles for mean reversion analysis",
            )

        recent_prices = closes[-lookback:]
        rolling_mean = average(recent_prices)

        if rolling_mean <= 0:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "NO_TRADE",
                "Invalid rolling mean",
            )

        deviation = (
            closes[-1] - rolling_mean
        ) / rolling_mean

        threshold = 0.015

        if deviation > threshold:
            direction = "SELL"
            confidence = "0.55"
            reason = "Price is significantly above rolling mean"

        elif deviation < -threshold:
            direction = "BUY"
            confidence = "0.55"
            reason = "Price is significantly below rolling mean"

        else:
            direction = "WAIT"
            confidence = "0"
            reason = "Price is near rolling mean"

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
                "rolling_mean": rolling_mean,
                "deviation": deviation,
                "threshold": threshold,
                "lookback": lookback,
            },
            )
      
