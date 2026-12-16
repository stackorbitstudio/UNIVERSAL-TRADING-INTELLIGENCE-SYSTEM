
from .base import BaseStrategy, candle_values, average
from .models import StrategyConfig


class QuantitativeStrategy(BaseStrategy):
    strategy_id = "quantitative"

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

        lookback = max(5, config.lookback)

        if len(closes) < lookback:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient candles for quantitative analysis",
            )

        recent_closes = closes[-lookback:]

        returns = []

        for index in range(1, len(recent_closes)):
            previous_price = recent_closes[index - 1]
            current_price = recent_closes[index]

            if previous_price <= 0:
                return self._signal(
                    self.strategy_id,
                    symbol,
                    market,
                    timeframe,
                    "NO_TRADE",
                    "Invalid price encountered in return calculation",
                )

            returns.append(
                (current_price / previous_price) - 1
            )

        if len(returns) < 3:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Insufficient return observations",
            )

        mean_return = average(returns)

        variance = average(
            [
                (value - mean_return) ** 2
                for value in returns
            ]
        )

        standard_deviation = variance ** 0.5

        if standard_deviation == 0:
            return self._signal(
                self.strategy_id,
                symbol,
                market,
                timeframe,
                "WAIT",
                "Return volatility is zero",
            )

        z_score = (
            returns[-1] - mean_return
        ) / standard_deviation

        threshold = 1.5

        if z_score > threshold:
            direction = "BUY"
            confidence = "0.55"
            reason = "Positive return deviation detected"

        elif z_score < -threshold:
            direction = "SELL"
            confidence = "0.55"
            reason = "Negative return deviation detected"

        else:
            direction = "WAIT"
            confidence = "0"
            reason = "Return deviation is within the threshold"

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
                "mean_return": mean_return,
                "standard_deviation": standard_deviation,
                "return_z_score": z_score,
                "threshold": threshold,
                "lookback": lookback,
            },
      )
      
