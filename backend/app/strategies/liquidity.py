
from .base import BaseStrategy


class LiquidityStrategy(BaseStrategy):
    strategy_id = "liquidity"

    def evaluate(
        self,
        candles,
        symbol,
        market,
        timeframe,
        config=None,
    ):
        if len(candles) < 6:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient candles for liquidity analysis",
            )

        try:
            previous_candles = candles[-6:-1]

            previous_high = max(
                float(candle["high"])
                for candle in previous_candles
            )

            previous_low = min(
                float(candle["low"])
                for candle in previous_candles
            )

            current = candles[-1]

            current_high = float(current["high"])
            current_low = float(current["low"])
            current_close = float(current["close"])

        except (KeyError, TypeError, ValueError):
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "NO_TRADE",
                "Invalid candle data",
            )

        bearish_sweep = (
            current_high > previous_high
            and current_close < previous_high
        )

        bullish_sweep = (
            current_low < previous_low
            and current_close > previous_low
        )

        if bearish_sweep:
            direction = "SELL"
            confidence = "0.56"
            reason = "Possible buy-side liquidity sweep detected"

        elif bullish_sweep:
            direction = "BUY"
            confidence = "0.56"
            reason = "Possible sell-side liquidity sweep detected"

        else:
            direction = "WAIT"
            confidence = "0"
            reason = "No clear liquidity sweep detected"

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
                "current_high": current_high,
                "current_low": current_low,
            },
            )
              
