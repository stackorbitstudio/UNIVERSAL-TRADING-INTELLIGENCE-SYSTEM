
"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { apiRequest, ApiError } from "../../lib/api";

const SYMBOLS = ["BTCUSDT", "ETHUSDT"];
const TIMEFRAME = "4h";
const REFRESH_INTERVAL = 60_000;
const REQUEST_TIMEOUT = 30_000;

type SignalDirection = "BUY" | "SELL" | "WAIT" | "NO_TRADE";

interface UTISSignal {
  strategy_id: string;
  symbol: string;
  market: string;
  timeframe: string;
  direction: SignalDirection;
  reason: string;
  confidence: string;
  entry: string | null;
  stop_loss: string | null;
  take_profit: string | null;
  metadata?: Record<string, unknown>;
}

interface LiveSignalResponse {
  status: string;
  message: string;
  source: string;
  market_data_provider?: string;
  market_data_type?: string;
  symbol: string;
  market: string;
  timeframe: string;
  candle_count?: number;
  latest_completed_candle?: string | null;
  strategy_count: number;
  evaluated_strategy_count: number;
  actionable_signal_count: number;
  signals: UTISSignal[];
  actionable_signals: UTISSignal[];
}

interface SignalRow {
  symbol: string;
  response?: LiveSignalResponse;
  error?: string;
}

type ConnectionState =
  | "loading"
  | "connected"
  | "partial"
  | "error";

const COLORS: Record<SignalDirection, string> = {
  BUY: "#00ff88",
  SELL: "#ff5555",
  WAIT: "#f0b90b",
  NO_TRADE: "#a1a1aa",
};

function formatPrice(value: string | null | undefined): string {
  if (value === null || value === undefined || value === "") {
    return "N/A";
  }

  const number = Number(value);

  if (!Number.isFinite(number)) {
    return "N/A";
  }

  return number.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 8,
  });
}

function formatConfidence(value: string): string {
  const confidence = Number(value);

  if (!Number.isFinite(confidence)) {
    return "N/A";
  }

  return `${(confidence * 100).toFixed(1)}%`;
}

function formatDate(value?: string | null): string {
  if (!value) {
    return "Unavailable";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Unavailable";
  }

  return date.toLocaleString();
}

function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 404) {
      return "This symbol is not registered as an active Binance instrument in the UTIS backend.";
    }

    if (error.status === 503) {
      return "UTIS market-data provider is currently unavailable.";
    }

    if (error.status === 502) {
      return "UTIS could not collect valid Binance market candles.";
    }

    if (error.status === 408) {
      return "UTIS API request timed out. Please try again.";
    }

    return error.message;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return "Unable to retrieve UTIS signal data.";
}

async function loadSignal(
  symbol: string,
  signal: AbortSignal
): Promise<SignalRow> {
  try {
    const query = new URLSearchParams({
      symbol,
      timeframe: TIMEFRAME,
      limit: "200",
    });

    const response = await apiRequest<LiveSignalResponse>(
      `/signals/live?${query.toString()}`,
      {
        method: "GET",
        signal,
        timeoutMs: REQUEST_TIMEOUT,
        cache: "no-store",
      }
    );

    if (
      !response ||
      typeof response !== "object" ||
      !Array.isArray(response.signals)
    ) {
      throw new Error("Invalid UTIS live-signal response.");
    }

    return {
      symbol,
      response,
    };
  } catch (error) {
    if (signal.aborted) {
      throw error;
    }

    return {
      symbol,
      error: getErrorMessage(error),
    };
  }
}

export default function LiveSignals() {
  const [rows, setRows] = useState<SignalRow[]>([]);
  const [status, setStatus] =
    useState<ConnectionState>("loading");
  const [lastUpdated, setLastUpdated] =
    useState<number | null>(null);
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

      const successfulCount = results.filter(
        (row) => row.response !== undefined
      ).length;

      if (successfulCount === results.length) {
        setStatus("connected");
      } else if (successfulCount > 0) {
        setStatus("partial");
      } else {
        setStatus("error");
      }

      if (successfulCount > 0) {
        setLastUpdated(Date.now());
      }
    } catch (error) {
      if (controller.signal.aborted) {
        return;
      }

      if (mountedRef.current) {
        setStatus("error");
      }
    } finally {
      if (mountedRef.current) {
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

  const statusLabel: Record<ConnectionState, string> = {
    loading: "CONNECTING",
    connected: "CONNECTED",
    partial: "PARTIAL CONNECTION",
    error: "API UNAVAILABLE",
  };

  const statusColor: Record<ConnectionState, string> = {
    loading: "text-amber-400",
    connected: "text-emerald-400",
    partial: "text-amber-400",
    error: "text-rose-400",
  };

  return (
    <section
      aria-labelledby="live-signals-heading"
      className="mx-auto w-full max-w-5xl px-4 py-8"
    >
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-widest text-emerald-400">
            UTIS StrategyEngine
          </p>

          <h2
            id="live-signals-heading"
            className="mt-2 text-2xl font-extrabold text-white"
          >
            Trading Signals
          </h2>

          <p className="mt-2 text-sm text-slate-400">
            Backend-generated cryptocurrency analysis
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
            UTIS backend connection
          </span>

          <span
            className={`text-sm font-bold ${statusColor[status]}`}
          >
            {statusLabel[status]}
          </span>
        </div>

        <p className="mt-2 text-xs text-slate-500">
          Signal source: UTIS StrategyEngine
        </p>

        <p className="mt-1 text-xs text-slate-500">
          Raw market data: Binance OHLCV only
        </p>

        <p className="mt-1 text-xs text-slate-500">
          Timeframe: {TIMEFRAME.toUpperCase()}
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
          Connecting to the UTIS backend...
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

              {row.response && (
                <span className="rounded-full bg-white/5 px-3 py-1 text-xs font-bold text-slate-300">
                  {row.response.status === "UTIS_SIGNAL_GENERATED"
                    ? "UTIS SIGNALS GENERATED"
                    : "NO UTIS SIGNAL YET"}
                </span>
              )}
            </div>

            {row.error && (
              <div className="mt-4 rounded-lg border border-rose-500/20 bg-rose-500/5 p-3">
                <p className="text-sm font-semibold text-rose-400">
                  Backend error
                </p>

                <p className="mt-1 text-sm text-slate-400">
                  {row.error}
                </p>
              </div>
            )}

            {row.response && (
              <>
                <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3">
                  <div className="rounded-lg bg-white/5 p-3">
                    <p className="text-xs text-slate-500">
                      Available strategies
                    </p>
                    <p className="mt-1 font-bold text-white">
                      {row.response.strategy_count}
                    </p>
                  </div>

                  <div className="rounded-lg bg-white/5 p-3">
                    <p className="text-xs text-slate-500">
                      Evaluated strategies
                    </p>
                    <p className="mt-1 font-bold text-white">
                      {row.response.evaluated_strategy_count}
                    </p>
                  </div>

                  <div className="rounded-lg bg-white/5 p-3">
                    <p className="text-xs text-slate-500">
                      Actionable signals
                    </p>
                    <p className="mt-1 font-bold text-white">
                      {row.response.actionable_signal_count}
                    </p>
                  </div>
                </div>

                <p className="mt-4 text-sm text-slate-300">
                  {row.response.message}
                </p>

                {row.response.signals.length > 0 ? (
                  <div className="mt-4 grid gap-3">
                    {row.response.signals.map((signal, index) => (
                      <div
                        key={`${signal.strategy_id}-${index}`}
                        className="rounded-xl border border-white/10 bg-black/20 p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div>
                            <p className="text-sm font-bold text-white">
                              {signal.strategy_id}
                            </p>

                            <p className="mt-1 text-xs text-slate-500">
                              {signal.timeframe.toUpperCase()} ·{" "}
                              {signal.market.toUpperCase()}
                            </p>
                          </div>

                          <span
                            className="rounded-full px-3 py-1 text-xs font-extrabold"
                            style={{
                              color: COLORS[signal.direction],
                              backgroundColor: `${COLORS[signal.direction]}18`,
                            }}
                          >
                            {signal.direction}
                          </span>
                        </div>

                        <p
                          className="mt-3 text-sm"
                          style={{
                            color: COLORS[signal.direction],
                          }}
                        >
                          {signal.reason}
                        </p>

                        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
                          <div className="rounded-lg bg-white/5 p-3">
                            <p className="text-xs text-slate-500">
                              Confidence
                            </p>
                            <p className="mt-1 font-bold text-white">
                              {formatConfidence(signal.confidence)}
                            </p>
                          </div>

                          <div className="rounded-lg bg-white/5 p-3">
                            <p className="text-xs text-slate-500">
                              Entry
                            </p>
                            <p className="mt-1 font-bold text-white">
                              {formatPrice(signal.entry)}
                            </p>
                          </div>

                          <div className="rounded-lg bg-white/5 p-3">
                            <p className="text-xs text-slate-500">
                              Stop Loss
                            </p>
                            <p className="mt-1 font-bold text-rose-400">
                              {formatPrice(signal.stop_loss)}
                            </p>
                          </div>

                          <div className="rounded-lg bg-white/5 p-3">
                            <p className="text-xs text-slate-500">
                              Take Profit
                            </p>
                            <p className="mt-1 font-bold text-emerald-400">
                              {formatPrice(signal.take_profit)}
                            </p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="mt-4 rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">
                    <p className="text-sm font-bold text-amber-400">
                      No UTIS Signal Yet
                    </p>

                    <p className="mt-1 text-xs leading-5 text-slate-400">
                      The backend has not returned a strategy signal
                      for this market. UTIS will not invent or
                      substitute an external trading recommendation.
                    </p>
                  </div>
                )}

                <div className="mt-4 border-t border-white/10 pt-3">
                  <p className="text-xs text-slate-500">
                    Completed candles:{" "}
                    {row.response.candle_count ?? "Unavailable"}
                  </p>

                  <p className="mt-1 text-xs text-slate-500">
                    Last completed candle:{" "}
                    {formatDate(
                      row.response.latest_completed_candle
                    )}
                  </p>

                  <p className="mt-1 text-xs text-slate-500">
                    Data type:{" "}
                    {row.response.market_data_type ?? "Not specified"}
                  </p>
                </div>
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
          Signals displayed here are returned by the UTIS backend
          StrategyEngine after evaluation of collected market data.
          They are analytical outputs, not guaranteed trading
          instructions or executed orders. Market data can be
          delayed, incomplete, or unavailable. No profitability
          is guaranteed. UTIS does not execute real-money trades.
        </p>
      </div>
    </section>
  );
}
