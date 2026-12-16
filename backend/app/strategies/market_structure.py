
from .base import BaseStrategy


class MarketStructureStrategy(BaseStrategy):
    strategy_id = "market_structure"

    def evaluate(
        self,
        candles,
        symbol,
        market,
        timeframe,
        config=None,
    ):
        if len(candles) < 5:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient candles for market structure analysis",
            )

        try:
            recent = candles[-5:]

            highs = [float(candle["high"]) for candle in recent]
            lows = [float(candle["low"]) for candle in recent]
            current_close = float(recent[-1]["close"])

        except (KeyError, TypeError, ValueError):
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "NO_TRADE",
                "Invalid candle data",
            )

        previous_high = max(highs[:-1])
        previous_low = min(lows[:-1])

        higher_high = highs[-1] > previous_high
        higher_low = lows[-1] > min(lows[:-1])

        lower_low = lows[-1] < previous_low
        lower_high = highs[-1] < max(highs[:-1])

        if higher_high and higher_low:
            direction = "BUY"
            confidence = "0.57"
            reason = "Higher high and higher low structure detected"

        elif lower_low and lower_high:
            direction = "SELL"
            confidence = "0.57"
            reason = "Lower low and lower high structure detected"

        else:
            direction = "WAIT"
            confidence = "0"
            reason = "No clear market structure direction detected"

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
                "previous_high": previous_high,
                "previous_low": previous_low,
                "current_high": highs[-1],
                "current_low": lows[-1],
                "higher_high": higher_high,
                "higher_low": higher_low,
                "lower_high": lower_high,
                "lower_low": lower_low,
            },
    )
  
