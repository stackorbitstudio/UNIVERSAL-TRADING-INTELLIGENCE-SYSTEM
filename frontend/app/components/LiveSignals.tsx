
"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { Candle, Signal, evaluate } from "../../lib/strategy";

const SYMBOLS = ["BTCUSDT", "ETHUSDT"];
const REFRESH_INTERVAL = 60_000;
const MAX_DATA_AGE = 5 * 60 * 60 * 1000;

type Row = {
  symbol: string;
  signal?: Signal;
  closedAt?: number;
  error?: string;
};

type ConnectionState = "loading" | "connected" | "error";

const COLORS: Record<Signal["direction"], string> = {
  BUY: "#00ff88",
  SELL: "#ff5555",
  WAIT: "#f0b90b",
  NO_TRADE: "#a1a1aa",
};

function formatPrice(value: number): string {
  return value.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 8,
  });
}

function validateCandle(candle: Candle): boolean {
  return (
    Number.isFinite(candle.time) &&
    Number.isFinite(candle.open) &&
    Number.isFinite(candle.high) &&
    Number.isFinite(candle.low) &&
    Number.isFinite(candle.close) &&
    candle.open > 0 &&
    candle.high > 0 &&
    candle.low > 0 &&
    candle.close > 0 &&
    candle.high >= Math.max(candle.open, candle.close) &&
    candle.low <= Math.min(candle.open, candle.close)
  );
}

async function loadSignal(
  symbol: string,
  signal?: AbortSignal
): Promise<Row> {
  try {
    const url =
      `https://api.binance.com/api/v3/klines` +
      `?symbol=${symbol}&interval=4h&limit=301`;

    const response = await fetch(url, {
      signal,
      cache: "no-store",
    });

    if (!response.ok) {
      throw new Error(`Market provider returned ${response.status}`);
    }

    const data: unknown = await response.json();

    if (!Array.isArray(data)) {
      throw new Error("Invalid market data response");
    }

    const now = Date.now();

    const candles: Candle[] = data
      .filter((item): item is unknown[] => Array.isArray(item))
      .filter((item) => {
        const closeTime = Number(item[6]);
        return Number.isFinite(closeTime) && closeTime < now;
      })
      .map((item) => ({
        time: Number(item[0]),
        open: Number(item[1]),
        high: Number(item[2]),
        low: Number(item[3]),
        close: Number(item[4]),
      }))
      .filter(validateCandle);

    if (candles.length < 52) {
      throw new Error("Not enough valid closed candles");
    }

    const lastCandle = candles[candles.length - 1];
    const closedAt = lastCandle.time + 4 * 60 * 60 * 1000;

    if (now - closedAt > MAX_DATA_AGE) {
      throw new Error("Market data is outdated");
    }

    const signalResult = evaluate(candles);

    return {
      symbol,
      signal: signalResult,
      closedAt,
    };
  } catch (error) {
    if (error instanceof Error && error.name === "AbortError") {
      throw error;
    }

    return {
      symbol,
      error:
        error instanceof Error
          ? error.message
          : "Unable to load market data",
    };
  }
}

export default function LiveSignals() {
  const [rows, setRows] = useState<Row[]>([]);
  const [status, setStatus] = useState<ConnectionState>("loading");
  const [lastUpdated, setLastUpdated] = useState<number | null>(null);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const requestRef = useRef<AbortController | null>(null);
  const mountedRef = useRef(false);
  const runningRef = useRef(false);

  const refresh = useCallback(async () => {
    if (!mountedRef.current || runningRef.current) {
      return;
    }

    runningRef.current = true;
    setIsRefreshing(true);

    requestRef.current?.abort();

    const controller = new AbortController();
    requestRef.current = controller;

    try {
      const results = await Promise.all(
        SYMBOLS.map((symbol) =>
          loadSignal(symbol, controller.signal)
        )
      );

      if (!mountedRef.current || controller.signal.aborted) {
        return;
      }

      setRows(results);

      const successful = results.some((row) => row.signal);

      setStatus(successful ? "connected" : "error");

      if (successful) {
        setLastUpdated(Date.now());
      }
    } catch (error) {
      if (
        error instanceof Error &&
        error.name === "AbortError"
      ) {
        return;
      }

      if (mountedRef.current) {
        setStatus("error");
      }
    } finally {
      if (mountedRef.current && !controller.signal.aborted) {
        setIsRefreshing(false);
        runningRef.current = false;
      }
    }
  }, []);

  useEffect(() => {
    mountedRef.current = true;

    void refresh();

    const timer = window.setInterval(
      () => void refresh(),
      REFRESH_INTERVAL
    );

    return () => {
      mountedRef.current = false;
      window.clearInterval(timer);
      requestRef.current?.abort();
      runningRef.current = false;
    };
  }, [refresh]);

  return (
    <section
      aria-labelledby="live-signals-heading"
      className="mx-auto w-full max-w-5xl px-4 py-8"
    >
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-widest text-emerald-400">
            UTIS Analysis Engine
          </p>

          <h2
            id="live-signals-heading"
            className="mt-2 text-2xl font-extrabold text-white"
          >
            Trading Signals
          </h2>

          <p className="mt-2 text-sm text-slate-400">
            Experimental 4-hour crypto strategy analysis
          </p>
        </div>

        <button
          type="button"
          onClick={() => void refresh()}
          disabled={isRefreshing}
          className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm font-semibold text-white transition hover:bg-white/10 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isRefreshing ? "Refreshing..." : "Refresh"}
        </button>
      </div>

      <div className="mb-5 rounded-xl border border-white/10 bg-[#111827] p-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-sm text-slate-300">
            Market data connection
          </span>

          <span
            className={`text-sm font-bold ${
              status === "connected"
                ? "text-emerald-400"
                : status === "error"
                  ? "text-rose-400"
                  : "text-amber-400"
            }`}
          >
            {status === "connected"
              ? "CONNECTED"
              : status === "error"
                ? "ERROR"
                : "LOADING"}
          </span>
        </div>

        <p className="mt-2 text-xs text-slate-500">
          Provider: Binance public market data API
        </p>

        <p className="mt-1 text-xs text-slate-500">
          Last successful update:{" "}
          {lastUpdated
            ? new Date(lastUpdated).toLocaleString()
            : "Not available"}
        </p>
      </div>

      {rows.length === 0 && (
        <div className="rounded-xl border border-white/10 bg-[#111827] p-6 text-center text-slate-400">
          Loading market analysis...
        </div>
      )}

      <div className="grid gap-4">
        {rows.map((row) => (
          <article
            key={row.symbol}
            className="rounded-2xl border border-white/10 bg-[#111827] p-5"
          >
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h3 className="text-lg font-bold text-white">
                {row.symbol.replace("USDT", " / USDT")}
              </h3>

              {row.signal && (
                <span
                  className="rounded-full px-3 py-1 text-xs font-extrabold"
                  style={{
                    color: COLORS[row.signal.direction],
                    backgroundColor: `${COLORS[row.signal.direction]}18`,
                  }}
                >
                  {row.signal.direction}
                </span>
              )}
            </div>

            {row.error && (
              <p className="mt-4 text-sm text-rose-400">
                Data error: {row.error}
              </p>
            )}

            {row.signal && (
              <>
                <p
                  className="mt-4 text-sm font-semibold"
                  style={{
                    color: COLORS[row.signal.direction],
                  }}
                >
                  {row.signal.reason}
                </p>

                {row.signal.entry !== undefined && (
                  <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-3">
                    <div className="rounded-lg bg-white/5 p-3">
                      <p className="text-xs text-slate-500">
                        Entry
                      </p>
                      <p className="mt-1 font-bold text-white">
                        {formatPrice(row.signal.entry)}
                      </p>
                    </div>

                    <div className="rounded-lg bg-white/5 p-3">
                      <p className="text-xs text-slate-500">
                        Stop Loss
                      </p>
                      <p className="mt-1 font-bold text-rose-400">
                        {row.signal.stop !== undefined
                          ? formatPrice(row.signal.stop)
                          : "N/A"}
                      </p>
                    </div>

                    <div className="rounded-lg bg-white/5 p-3">
                      <p className="text-xs text-slate-500">
                        Take Profit
                      </p>
                      <p className="mt-1 font-bold text-emerald-400">
                        {row.signal.target !== undefined
                          ? formatPrice(row.signal.target)
                          : "N/A"}
                      </p>
                    </div>
                  </div>
                )}

                <p className="mt-4 text-xs text-slate-500">
                  Last closed candle:{" "}
                  {row.closedAt
                    ? new Date(row.closedAt).toLocaleString()
                    : "Unavailable"}
                </p>
              </>
            )}
          </article>
        ))}
      </div>

      <div className="mt-6 rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">
        <h3 className="text-sm font-bold text-amber-400">
          Important Risk Disclaimer
        </h3>

        <p className="mt-2 text-xs leading-6 text-slate-400">
          These are experimental signals calculated in the
          browser using the existing UTIS test strategy and
          Binance historical candles. They are not verified
          backend signals or financial advice. No profitability
          is guaranteed. Entry is based on the last closed
          candle and may differ from the current market price.
          SELL indicates a strategy direction, not an executed
          trade.
        </p>
      </div>
    </section>
  );
      }
                                      
