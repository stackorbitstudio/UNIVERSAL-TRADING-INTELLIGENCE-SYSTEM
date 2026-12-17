
"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import SignalCard from "../components/SignalCard";
import {
  Candle,
  Signal,
  evaluate,
} from "../../lib/strategy";

const SYMBOLS = ["BTCUSDT", "ETHUSDT"];
const REFRESH_INTERVAL = 60_000;
const MAX_DATA_AGE = 5 * 60 * 60 * 1000;

type SignalRow = {
  symbol: string;
  signal: Signal;
  closedAt: number;
};

type PageStatus = "loading" | "connected" | "error";

function isValidCandle(candle: Candle): boolean {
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

async function fetchSignal(
  symbol: string,
  abortSignal: AbortSignal
): Promise<SignalRow> {
  const url =
    `https://api.binance.com/api/v3/klines` +
    `?symbol=${symbol}&interval=4h&limit=301`;

  const response = await fetch(url, {
    signal: abortSignal,
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error(
      `${symbol}: Market provider returned ${response.status}`
    );
  }

  const data: unknown = await response.json();

  if (!Array.isArray(data)) {
    throw new Error(`${symbol}: Invalid market data response`);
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
    .filter(isValidCandle);

  if (candles.length < 52) {
    throw new Error(`${symbol}: Not enough valid closed candles`);
  }

  const lastCandle = candles[candles.length - 1];
  const closedAt = lastCandle.time + 4 * 60 * 60 * 1000;

  if (now - closedAt > MAX_DATA_AGE) {
    throw new Error(`${symbol}: Market data is outdated`);
  }

  return {
    symbol,
    signal: evaluate(candles),
    closedAt,
  };
}

export default function SignalsPage() {
  const [signals, setSignals] = useState<SignalRow[]>([]);
  const [status, setStatus] = useState<PageStatus>("loading");
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<number | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const mountedRef = useRef(false);
  const runningRef = useRef(false);
  const controllerRef = useRef<AbortController | null>(null);

  const refresh = useCallback(async () => {
    if (!mountedRef.current || runningRef.current) {
      return;
    }

    runningRef.current = true;
    setRefreshing(true);

    const controller = new AbortController();
    controllerRef.current = controller;

    try {
      const results = await Promise.all(
        SYMBOLS.map((symbol) =>
          fetchSignal(symbol, controller.signal)
        )
      );

      if (!mountedRef.current || controller.signal.aborted) {
        return;
      }

      setSignals(results);
      setStatus("connected");
      setError(null);
      setLastUpdated(Date.now());
    } catch (err) {
      if (
        err instanceof Error &&
        err.name === "AbortError"
      ) {
        return;
      }

      if (mountedRef.current) {
        setStatus("error");
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load trading signals"
        );
      }
    } finally {
      if (mountedRef.current && !controller.signal.aborted) {
        setRefreshing(false);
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
      controllerRef.current?.abort();
      runningRef.current = false;
    };
  }, [refresh]);

  return (
    <main className="mx-auto min-h-screen w-full max-w-6xl px-4 py-10">
      <header className="mb-8">
        <p className="text-xs font-bold uppercase tracking-[0.2em] text-emerald-400">
          Universal Trading Intelligence System
        </p>

        <h1 className="mt-3 text-3xl font-extrabold text-white sm:text-4xl">
          Trading Signals
        </h1>

        <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-400">
          Explore experimental crypto market analysis based
          on closed four-hour candles and the existing UTIS
          trend pullback strategy.
        </p>
      </header>

      <section className="mb-8 rounded-2xl border border-white/10 bg-[#111827] p-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Data connection
            </p>

            <p
              className={`mt-2 text-sm font-bold ${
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
            </p>
          </div>

          <button
            type="button"
            onClick={() => void refresh()}
            disabled={refreshing}
            className="rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-sm font-semibold text-white transition hover:bg-white/10 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {refreshing ? "Refreshing..." : "Refresh signals"}
          </button>
        </div>

        <div className="mt-4 grid gap-3 border-t border-white/10 pt-4 sm:grid-cols-2">
          <div>
            <p className="text-xs text-slate-500">Market data provider</p>
            <p className="mt-1 text-sm text-slate-300">
              Binance public API
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Last successful update</p>
            <p className="mt-1 text-sm text-slate-300">
              {lastUpdated
                ? new Date(lastUpdated).toLocaleString()
                : "Not available"}
            </p>
          </div>
        </div>
      </section>

      {status === "loading" && signals.length === 0 && (
        <div className="rounded-2xl border border-white/10 bg-[#111827] p-8 text-center">
          <p className="text-sm text-slate-300">
            Loading market analysis...
          </p>
        </div>
      )}

      {error && (
        <div
          role="alert"
          className="mb-6 rounded-xl border border-rose-500/20 bg-rose-500/5 p-4"
        >
          <p className="text-sm font-semibold text-rose-400">
            Unable to refresh signals
          </p>

          <p className="mt-2 text-sm text-slate-400">
            {error}
          </p>

          {signals.length > 0 && (
            <p className="mt-2 text-xs text-slate-500">
              Previously loaded signals are still displayed.
            </p>
          )}
        </div>
      )}

      {signals.length > 0 && (
        <section
          aria-label="Available trading signals"
          className="grid gap-5"
        >
          {signals.map((item) => (
            <SignalCard
              key={item.symbol}
              symbol={item.symbol.replace("USDT", " / USDT")}
              signal={item.signal}
              closedAt={item.closedAt}
            />
          ))}
        </section>
      )}

      {status === "error" && signals.length === 0 && (
        <div className="rounded-2xl border border-white/10 bg-[#111827] p-8 text-center">
          <p className="font-semibold text-white">
            Signals are currently unavailable.
          </p>

          <p className="mt-2 text-sm text-slate-400">
            Check the market data connection and try again.
          </p>
        </div>
      )}

      <section className="mt-8 rounded-2xl border border-amber-500/20 bg-amber-500/5 p-5">
        <h2 className="text-sm font-bold text-amber-400">
          Important Risk Disclaimer
        </h2>

        <p className="mt-3 text-xs leading-6 text-slate-400">
          These signals are experimental calculations performed
          in the browser using historical Binance candles and
          the existing UTIS test strategy. They are not verified
          backend signals, financial advice or executed trades.
          Past market data does not guarantee future results.
          Entry, Stop Loss and Take Profit levels are analytical
          estimates and may differ from executable market prices.
        </p>
      </section>
    </main>
  );
                    }
