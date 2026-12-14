// Trend pullback strategy, same rules as backend/app/strategies/trend_pullback.py
export type Candle = { time: number; open: number; high: number; low: number; close: number };
export type Signal = {
  direction: "BUY" | "SELL" | "WAIT" | "NO_TRADE";
  reason: string;
  entry?: number;
  stop?: number;
  target?: number;
};

export function ema(values: number[], period: number): number {
  let result = values.slice(0, period).reduce((a, b) => a + b, 0) / period;
  for (let i = period; i < values.length; i++) result += (values[i] - result) * (2 / (period + 1));
  return result;
}

export function rsi(values: number[], period = 14): number {
  let gain = 0;
  let loss = 0;
  for (let i = 1; i < values.length; i++) {
    const change = values[i] - values[i - 1];
    const up = Math.max(change, 0);
    const down = Math.max(-change, 0);
    if (i <= period) {
      gain += up / period;
      loss += down / period;
    } else {
      gain = (gain * (period - 1) + up) / period;
      loss = (loss * (period - 1) + down) / period;
    }
  }
  if (loss === 0) return gain === 0 ? 50 : 100;
  return 100 - 100 / (1 + gain / loss);
}

// Pass closed candles only.
export function evaluate(candles: Candle[]): Signal {
  if (candles.length < 52) return { direction: "NO_TRADE", reason: "Candles kam hain" };
  const closes = candles.map((c) => c.close);
  const fast = ema(closes, 20);
  const slow = ema(closes, 50);
  const strength = rsi(closes);
  const last = candles[candles.length - 1];
  const previous = candles[candles.length - 2];
  const recent = candles.slice(-10);

  if (fast > slow && last.close > slow) {
    const stop = Math.min(...recent.map((c) => c.low));
    if (stop <= fast && last.close > previous.high && strength < 70 && last.close > stop) {
      const target = last.close + (last.close - stop) * 2;
      return { direction: "BUY", reason: "Uptrend pullback confirm", entry: last.close, stop, target };
    }
    return { direction: "WAIT", reason: "Uptrend, confirmation ka intezar" };
  }
  if (fast < slow && last.close < slow) {
    const stop = Math.max(...recent.map((c) => c.high));
    const target = last.close - (stop - last.close) * 2;
    if (stop >= fast && last.close < previous.low && strength > 30 && stop > last.close && target > 0) {
      return { direction: "SELL", reason: "Downtrend pullback confirm", entry: last.close, stop, target };
    }
    return { direction: "WAIT", reason: "Downtrend, confirmation ka intezar" };
  }
  return { direction: "NO_TRADE", reason: "Saaf trend nahi" };
}
