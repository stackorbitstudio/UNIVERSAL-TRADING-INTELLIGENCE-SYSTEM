
from .base import BaseStrategy


class PriceActionStrategy(BaseStrategy):
    strategy_id = "price_action"

    def evaluate(
        self,
        candles,
        symbol,
        market,
        timeframe,
        config=None,
    ):
        if len(candles) < 2:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient candles for price action analysis",
            )

        previous = candles[-2]
        current = candles[-1]

        try:
            current_open = float(current["open"])
            current_close = float(current["close"])
            current_high = float(current["high"])
            current_low = float(current["low"])

            previous_high = float(previous["high"])
            previous_low = float(previous["low"])

        except (KeyError, TypeError, ValueError):
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "NO_TRADE",
                "Invalid candle data",
            )

        bullish_breakout = (
            current_close > current_open
            and current_close > previous_high
        )

        bearish_breakout = (
            current_close < current_open
            and current_close < previous_low
        )

        if bullish_breakout:
            direction = "BUY"
            confidence = "0.60"
            reason = "Bullish candle closed above previous candle high"

        elif bearish_breakout:
            direction = "SELL"
            confidence = "0.60"
            reason = "Bearish candle closed below previous candle low"

        else:
            direction = "WAIT"
            confidence = "0"
            reason = "No confirmed candle breakout"

        return self._signal(
            strategy_id=self.strategy_id,
            symbol=symbol,
            market=market,
            timeframe=timeframe,
            direction=direction,
            reason=reason,
            confidence=confidence,
            entry=current_close,
            metadata={
                "current_high": current_high,
                "current_low": current_low,
                "previous_high": previous_high,
                "previous_low": previous_low,
            },
            )
      
