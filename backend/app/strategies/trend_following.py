
from .base import BaseStrategy, candle_values, average
from .models import StrategyConfig


class TrendFollowingStrategy(BaseStrategy):
    strategy_id = "trend_following"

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

        lookback = max(2, config.lookback)

        if len(closes) < lookback * 2:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient candles for trend analysis",
            )

        recent_average = average(closes[-lookback:])
        previous_average = average(
            closes[-lookback * 2:-lookback]
        )

        if recent_average > previous_average:
            direction = "BUY"
            confidence = "0.60"
            reason = "Recent average is above previous average"

        elif recent_average < previous_average:
            direction = "SELL"
            confidence = "0.60"
            reason = "Recent average is below previous average"

        else:
            direction = "WAIT"
            confidence = "0"
            reason = "No clear trend detected"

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
                "recent_average": recent_average,
                "previous_average": previous_average,
                "lookback": lookback,
            },
      )
      
