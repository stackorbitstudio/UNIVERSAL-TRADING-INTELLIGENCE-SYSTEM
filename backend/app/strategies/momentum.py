
from .base import BaseStrategy, candle_values
from .models import StrategyConfig


class MomentumStrategy(BaseStrategy):
    strategy_id = "momentum"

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

        if len(closes) < 3:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient candles for momentum analysis",
            )

        previous_price = closes[-3]
        current_price = closes[-1]

        if previous_price <= 0:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "NO_TRADE",
                "Invalid previous closing price",
            )

        momentum = (
            current_price - previous_price
        ) / previous_price

        threshold = 0.002

        if momentum > threshold:
            direction = "BUY"
            confidence = "0.58"
            reason = "Positive price momentum detected"

        elif momentum < -threshold:
            direction = "SELL"
            confidence = "0.58"
            reason = "Negative price momentum detected"

        else:
            direction = "WAIT"
            confidence = "0"
            reason = "Momentum is below the required threshold"

        return self._signal(
            strategy_id=self.strategy_id,
            symbol=symbol,
            market=market,
            timeframe=timeframe,
            direction=direction,
            reason=reason,
            confidence=confidence,
            entry=current_price,
            metadata={
                "momentum_fraction": momentum,
                "threshold": threshold,
            },
      )
      
