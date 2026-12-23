import { describe, expect, it } from "vitest";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

import {
  Candle,
  ema,
  evaluate,
  rsi,
} from "../lib/strategy";

const frontendRoot = process.cwd();

function readFrontendFile(relativePath: string): string {
  const filePath = join(frontendRoot, relativePath);

  if (!existsSync(filePath)) {
    throw new Error(`Required frontend file is missing: ${relativePath}`);
  }

  return readFileSync(filePath, "utf-8");
}

function makeCandles(count: number, close = 100): Candle[] {
  return Array.from({ length: count }, (_, index) => ({
    time: index * 4 * 60 * 60 * 1000,
    open: close,
    high: close + 1,
    low: close - 1,
    close,
  }));
}

describe("UTIS market data tests", () => {
  describe("LiveMarket component", () => {
    const source = readFrontendFile("app/components/LiveMarket.tsx");

    it("uses the configured cryptocurrency provider", () => {
      expect(source).toContain(
        "https://api.binance.com/api/v3/ticker/24hr"
      );

      expect(source).toContain('"BTCUSDT"');
      expect(source).toContain('"ETHUSDT"');
      expect(source).toContain('"BNBUSDT"');
      expect(source).toContain('"SOLUSDT"');
      expect(source).toContain('"XRPUSDT"');
    });

    it("uses the configured USD-based forex provider", () => {
      expect(source).toContain(
        "https://api.exchangerate.host/latest?base=USD"
      );

      expect(source).toContain(
        'const FOREX_CURRENCIES = ["EUR", "GBP", "JPY", "CHF", "AUD", "CAD"]'
      );
      expect(source).toContain("base: string");
      expect(source).toContain("rates: Record<string, number>");
    });

    it("requests fresh market data without using the browser cache", () => {
      expect(source).toContain('{ cache: "no-store" }');
    });

    it("handles crypto and forex requests independently", () => {
      expect(source).toContain("Promise.allSettled");
      expect(source).toContain('setCryptoStatus("success")');
      expect(source).toContain('setForexStatus("success")');
      expect(source).toContain('setCryptoStatus("error")');
      expect(source).toContain('setForexStatus("error")');
    });

    it("rejects unsuccessful provider responses", () => {
      expect(source).toContain("if (!cryptoResult.value.ok)");
      expect(source).toContain("if (!forexResult.value.ok)");
    });

    it("checks the cryptocurrency response structure", () => {
      expect(source).toContain("if (!Array.isArray(data))");
      expect(source).toContain("data.find((item) => item.symbol === symbol)");
      expect(source).toContain("selected.length === 0");
    });

    it("checks the forex response before accepting it", () => {
      expect(source).toContain("!data.rates");
      expect(source).toContain('typeof data.rates !== "object"');
      expect(source).toContain("!data.rates.EUR");
    });

    it("does not display missing forex rates as numeric values", () => {
      expect(source).toContain('typeof rate === "number"');
      expect(source).toContain('"Unavailable"');
    });

    it("records the last successful market update", () => {
      expect(source).toContain("setLastUpdated(new Date().toISOString())");
      expect(source).toContain("Last successful update");
    });

    it("refreshes market data approximately every 30 seconds", () => {
      expect(source).toContain("}, 30000)");
      expect(source).toContain("window.clearInterval(interval)");
    });
  });

  describe("LiveSignals backend integration", () => {
    const source = readFrontendFile(
      "app/components/LiveSignals.tsx"
    );

    it("uses the shared UTIS API client", () => {
      expect(source).toContain(
        'import { apiRequest, ApiError } from "../../lib/api"'
      );
      expect(source).toContain("apiRequest<LiveSignalResponse>");
    });

    it("requests live signals from the UTIS backend endpoint", () => {
      expect(source).toContain('"/signals/live?${query.toString()}"');
      expect(source).toContain("symbol");
      expect(source).toContain("timeframe: TIMEFRAME");
      expect(source).toContain('limit: "200"');
      expect(source).toContain('const TIMEFRAME = "4h"');
    });

    it("uses the configured cryptocurrency pairs", () => {
      expect(source).toContain(
        'const SYMBOLS = ["BTCUSDT", "ETHUSDT"]'
      );
    });

    it("does not fetch Binance candles directly in the browser", () => {
      expect(source).not.toContain(
        "https://api.binance.com/api/v3/klines"
      );
      expect(source).not.toContain("/api/v3/klines");
      expect(source).not.toContain("fetch(url");
    });

    it("does not run the frontend strategy evaluator for live signals", () => {
      expect(source).not.toContain(
        'from "../../lib/strategy"'
      );
      expect(source).not.toContain("evaluate(candles)");
    });

    it("validates the UTIS backend response structure", () => {
      expect(source).toContain("!response");
      expect(source).toContain('typeof response !== "object"');
      expect(source).toContain("!Array.isArray(response.signals)");
      expect(source).toContain("Invalid UTIS live-signal response.");
    });

    it("uses the backend signal response fields", () => {
      expect(source).toContain("strategy_id: string");
      expect(source).toContain("direction: SignalDirection");
      expect(source).toContain("stop_loss: string | null");
      expect(source).toContain("take_profit: string | null");
      expect(source).toContain("actionable_signal_count: number");
      expect(source).toContain("evaluated_strategy_count: number");
    });

    it("displays backend-generated strategy results", () => {
      expect(source).toContain("row.response.signals.map");
      expect(source).toContain("signal.strategy_id");
      expect(source).toContain("signal.direction");
      expect(source).toContain("signal.reason");
      expect(source).toContain("signal.confidence");
      expect(source).toContain("signal.entry");
      expect(source).toContain("signal.stop_loss");
      expect(source).toContain("signal.take_profit");
    });

    it("shows an explicit no-signal state without inventing signals", () => {
      expect(source).toContain("No UTIS Signal Yet");
      expect(source).toContain("row.response.signals.length > 0");
      expect(source).toContain(
        "UTIS will not invent or"
      );
      expect(source).toContain(
        "substitute an external trading recommendation."
      );
    });

    it("handles backend provider and instrument errors", () => {
      expect(source).toContain("error.status === 404");
      expect(source).toContain("error.status === 503");
      expect(source).toContain("error.status === 502");
      expect(source).toContain("error.status === 408");
      expect(source).toContain("new ApiError");
    });

    it("supports request cancellation and timeout handling", () => {
      expect(source).toContain("AbortController");
      expect(source).toContain("requestRef.current?.abort()");
      expect(source).toContain("controller.signal");
      expect(source).toContain("timeoutMs: REQUEST_TIMEOUT");
      expect(source).toContain("const REQUEST_TIMEOUT = 30_000");
    });

    it("refreshes backend signal data every 60 seconds", () => {
      expect(source).toContain(
        "const REFRESH_INTERVAL = 60_000"
      );
      expect(source).toContain("window.clearInterval(timer)");
    });

    it("does not implement automatic trade execution", () => {
      expect(source).not.toContain("/api/v3/order");
      expect(source).not.toContain("createOrder(");
      expect(source).not.toContain("executeTrade(");
      expect(source).toContain(
        "UTIS does not execute real-money trades."
      );
    });

    it("does not consume external trading signal recommendations", () => {
      expect(source).not.toContain("binance.com/api/v3/");
      expect(source).not.toContain("tradingview.com");
      expect(source).not.toContain("third-party signal");
    });
  });

  describe("MarketFilters component", () => {
    const source = readFrontendFile(
      "app/components/MarketFilters.tsx"
    );

    it("supports all, crypto and forex categories", () => {
      expect(source).toContain(
        'export type MarketType = "all" | "crypto" | "forex"'
      );

      expect(source).toContain('value: "all"');
      expect(source).toContain('value: "crypto"');
      expect(source).toContain('value: "forex"');
    });

    it("provides search by market symbol and name", () => {
      expect(source).toContain("market.symbol.toLowerCase()");
      expect(source).toContain("market.name.toLowerCase()");
      expect(source).toContain("search.trim().toLowerCase()");
    });

    it("supports resetting market filters", () => {
      expect(source).toContain('setSearch("")');
      expect(source).toContain('setMarketType("all")');
    });

    it("handles markets that do not match a search", () => {
      expect(source).toContain(
        "No markets match your search."
      );
    });
  });

  describe("UTIS strategy calculations", () => {
    it("calculates EMA for constant values", () => {
      expect(ema([10, 10, 10, 10, 10], 3)).toBe(10);
    });

    it("calculates RSI as 100 for continuously rising values", () => {
      const values = Array.from(
        { length: 20 },
        (_, index) => index + 1
      );

      expect(rsi(values)).toBe(100);
    });

    it("calculates RSI as 0 for continuously falling values", () => {
      const values = Array.from(
        { length: 20 },
        (_, index) => 100 - index
      );

      expect(rsi(values)).toBe(0);
    });

    it("returns neutral RSI for unchanged prices", () => {
      expect(rsi(Array(20).fill(100))).toBe(50);
    });

    it("returns NO_TRADE when fewer than 52 candles are available", () => {
      const result = evaluate(makeCandles(51));

      expect(result.direction).toBe("NO_TRADE");
      expect(result.reason).toBe("Candles kam hain");
    });

    it("does not create a directional signal without a clear trend", () => {
      const result = evaluate(makeCandles(60));

      expect(result.direction).toBe("NO_TRADE");
      expect(result.entry).toBeUndefined();
      expect(result.stop).toBeUndefined();
      expect(result.target).toBeUndefined();
    });

    it("returns only supported signal directions", () => {
      const result = evaluate(makeCandles(60));

      expect(["BUY", "SELL", "WAIT", "NO_TRADE"]).toContain(
        result.direction
      );
    });

    it("does not modify the supplied candle data", () => {
      const candles = makeCandles(60);
      const original = JSON.stringify(candles);

      evaluate(candles);

      expect(JSON.stringify(candles)).toBe(original);
    });
  });
});
