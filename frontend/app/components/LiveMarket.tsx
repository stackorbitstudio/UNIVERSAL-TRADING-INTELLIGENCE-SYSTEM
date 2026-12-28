"use client";

import { useCallback, useEffect, useRef, useState } from "react";

type CryptoMarket = {
  symbol: string;
  price: number;
  change: number;
  volume: number;
};

type ForexMarket = {
  symbol: string;
  rate: number;
};

type MarketStatus = "loading" | "live" | "error";

const CRYPTO_SYMBOLS = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"];
const FOREX_SYMBOLS = ["EUR", "GBP", "JPY", "CHF", "AUD", "CAD"];
const REFRESH_INTERVAL = 30_000;

function toFiniteNumber(value: unknown): number | null {
  if (typeof value !== "string" && typeof value !== "number") {
    return null;
  }

  if (typeof value === "string" && value.trim() === "") {
    return null;
  }

  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

function formatPrice(value: number): string {
  if (!Number.isFinite(value)) return "Unavailable";

  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: value < 1 ? 4 : 2,
    maximumFractionDigits: value < 1 ? 6 : 2,
  }).format(value);
}

function formatVolume(value: number): string {
  if (!Number.isFinite(value)) return "Unavailable";

  return new Intl.NumberFormat("en-US", {
    notation: "compact",
    maximumFractionDigits: 2,
  }).format(value);
}

function formatPercent(value: number): string {
  if (!Number.isFinite(value)) return "Unavailable";

  return `${value > 0 ? "+" : ""}${value.toFixed(2)}%`;
}

function formatTime(value: Date | null): string {
  if (!value) return "Not updated yet";

  return value.toLocaleTimeString("en-US", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

function StatusIndicator({
  status,
  label,
}: {
  status: MarketStatus;
  label: string;
}) {
  const styles: Record<MarketStatus, string> = {
    loading: "bg-amber-400",
    live: "bg-cyan-400",
    error: "bg-rose-400",
  };

  const statusText: Record<MarketStatus, string> = {
    loading: "Connecting",
    live: "Live",
    error: "Unavailable",
  };

  return (
    <div className="flex items-center gap-2 text-xs text-slate-400">
      <span
        className={`h-2 w-2 rounded-full ${styles[status]}`}
        aria-hidden="true"
      />
      <span>{label}: {statusText[status]}</span>
    </div>
  );
}

export default function LiveMarket() {
  const [crypto, setCrypto] = useState<CryptoMarket[]>([]);
  const [forex, setForex] = useState<ForexMarket[]>([]);

  const [cryptoStatus, setCryptoStatus] =
    useState<MarketStatus>("loading");
  const [forexStatus, setForexStatus] =
    useState<MarketStatus>("loading");

  const [cryptoError, setCryptoError] = useState<string | null>(null);
  const [forexError, setForexError] = useState<string | null>(null);

  const [lastUpdated, setLastUpdated] = useState<Date | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const inFlight = useRef(false);

  const fetchMarkets = useCallback(async (signal: AbortSignal) => {
    if (inFlight.current || signal.aborted) return;

    inFlight.current = true;
    setRefreshing(true);

    let anySourceSucceeded = false;

    const cryptoRequest = async () => {
      try {
        const response = await fetch(
          "https://api.binance.com/api/v3/ticker/24hr",
          {
            method: "GET",
            signal,
            cache: "no-store",
          }
        );

        if (!response.ok) {
          throw new Error(`Binance request failed (${response.status}).`);
        }

        const payload: unknown = await response.json();

        if (!Array.isArray(payload)) {
          throw new Error("Binance returned an invalid response.");
        }

        const rows: CryptoMarket[] = [];

        for (const item of payload) {
          if (!item || typeof item !== "object") continue;

          const record = item as Record<string, unknown>;
          const symbol =
            typeof record.symbol === "string" ? record.symbol : "";

          if (!CRYPTO_SYMBOLS.includes(symbol)) continue;

          const price = toFiniteNumber(record.lastPrice);
          const change = toFiniteNumber(record.priceChangePercent);
          const volume = toFiniteNumber(record.quoteVolume);

          if (price === null || change === null || volume === null) {
            continue;
          }

          rows.push({
            symbol,
            price,
            change,
            volume,
          });
        }

        if (signal.aborted) return;

        if (rows.length === 0) {
          throw new Error("No valid crypto market data was returned.");
        }

        rows.sort(
          (a, b) =>
            CRYPTO_SYMBOLS.indexOf(a.symbol) -
            CRYPTO_SYMBOLS.indexOf(b.symbol)
        );

        setCrypto(rows);
        setCryptoStatus("live");
        setCryptoError(null);
        anySourceSucceeded = true;
      } catch (error) {
        if (signal.aborted) return;

        setCryptoStatus("error");
        setCryptoError(
          error instanceof Error
            ? error.message
            : "Unable to load crypto market data."
        );
      }
    };

    const forexRequest = async () => {
      try {
        const response = await fetch(
          "https://api.exchangerate.host/latest?base=USD",
          {
            method: "GET",
            signal,
            cache: "no-store",
          }
        );

        if (!response.ok) {
          throw new Error(
            `Forex reference-rate request failed (${response.status}).`
          );
        }

        const payload: unknown = await response.json();

        if (!payload || typeof payload !== "object") {
          throw new Error("Invalid forex reference-rate response.");
        }

        const record = payload as Record<string, unknown>;

        if (
          typeof record.base === "string" &&
          record.base.toUpperCase() !== "USD"
        ) {
          throw new Error("Unexpected forex reference-rate base currency.");
        }

        if (
          !record.rates ||
          typeof record.rates !== "object" ||
          Array.isArray(record.rates)
        ) {
          throw new Error("Forex reference rates are unavailable.");
        }

        const rates = record.rates as Record<string, unknown>;
        const rows: ForexMarket[] = [];

        for (const symbol of FOREX_SYMBOLS) {
          const rate = toFiniteNumber(rates[symbol]);

          if (rate !== null && rate > 0) {
            rows.push({ symbol, rate });
          }
        }

        if (signal.aborted) return;

        if (rows.length === 0) {
          throw new Error("No valid forex reference rates were returned.");
        }

        setForex(rows);
        setForexStatus("live");
        setForexError(null);
        anySourceSucceeded = true;
      } catch (error) {
        if (signal.aborted) return;

        setForexStatus("error");
        setForexError(
          error instanceof Error
            ? error.message
            : "Unable to load forex reference rates."
        );
      }
    };

    try {
      await Promise.all([cryptoRequest(), forexRequest()]);

      if (!signal.aborted && anySourceSucceeded) {
        setLastUpdated(new Date());
      }
    } finally {
      inFlight.current = false;

      if (!signal.aborted) {
        setRefreshing(false);
      }
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();

    void fetchMarkets(controller.signal);

    const interval = window.setInterval(() => {
      void fetchMarkets(controller.signal);
    }, REFRESH_INTERVAL);

    return () => {
      controller.abort();
      window.clearInterval(interval);
    };
  }, [fetchMarkets]);

  const handleRefresh = () => {
    if (inFlight.current) return;

    const controller = new AbortController();
    void fetchMarkets(controller.signal);
  };

  return (
    <section className="space-y-6">
      <div className="rounded-2xl border border-indigo-500/20 bg-gradient-to-br from-[#151538] via-[#11152f] to-[#101d3b] p-5 shadow-xl shadow-indigo-950/20">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-cyan-300">
              UTIS Market Intelligence
            </p>

            <h2 className="mt-2 text-xl font-bold text-white sm:text-2xl">
              Live Market Overview
            </h2>

            <p className="mt-1 text-sm text-slate-400">
              Raw market data from external data sources.
            </p>
          </div>

          <button
            type="button"
            onClick={handleRefresh}
            disabled={refreshing}
            className="rounded-xl border border-cyan-400/30 bg-cyan-400/10 px-4 py-2.5 text-sm font-semibold text-cyan-200 transition hover:border-cyan-300/60 hover:bg-cyan-400/20 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {refreshing ? "Refreshing..." : "Refresh Markets"}
          </button>
        </div>

        <div className="mt-5 flex flex-wrap items-center gap-x-6 gap-y-3 border-t border-white/10 pt-4">
          <StatusIndicator status={cryptoStatus} label="Crypto" />
          <StatusIndicator status={forexStatus} label="Forex" />

          <div className="text-xs text-slate-500">
            Last successful update:{" "}
            <span className="text-slate-300">
              {formatTime(lastUpdated)}
            </span>
          </div>

          <div className="text-xs text-slate-500">
            Auto-refresh: 30 seconds
          </div>
        </div>
      </div>

      <div className="rounded-2xl border border-indigo-500/20 bg-[#10132b] p-5">
        <div className="mb-5 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h3 className="text-lg font-bold text-white">
              Cryptocurrency Markets
            </h3>
            <p className="mt-1 text-xs text-slate-500">
              Binance public 24-hour ticker data
            </p>
          </div>

          <StatusIndicator status={cryptoStatus} label="Data source" />
        </div>

        {cryptoError && (
          <div
            role="alert"
            className="mb-4 rounded-xl border border-rose-500/20 bg-rose-500/10 p-3 text-sm text-rose-300"
          >
            {cryptoError}
            {crypto.length > 0 && (
              <span className="block mt-1 text-xs text-slate-400">
                Showing previously received data.
              </span>
            )}
          </div>
        )}

        {crypto.length === 0 ? (
          <div className="rounded-xl border border-white/5 bg-[#151936] p-8 text-center">
            <p className="text-sm text-slate-400">
              {cryptoStatus === "loading"
                ? "Connecting to the crypto data source..."
                : "Crypto market data is currently unavailable."}
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[520px] text-left">
              <thead>
                <tr className="border-b border-white/10 text-xs uppercase tracking-wider text-slate-500">
                  <th className="pb-3 pr-4 font-medium">Asset</th>
                  <th className="pb-3 pr-4 text-right font-medium">
                    Price (USD)
                  </th>
                  <th className="pb-3 pr-4 text-right font-medium">
                    24h Change
                  </th>
                  <th className="pb-3 text-right font-medium">
                    24h Volume
                  </th>
                </tr>
              </thead>

              <tbody>
                {crypto.map((market) => (
                  <tr
                    key={market.symbol}
                    className="border-b border-white/5 last:border-0"
                  >
                    <td className="py-4 pr-4 font-semibold text-white">
                      {market.symbol.replace("USDT", "")}
                      <span className="ml-2 text-xs font-normal text-slate-500">
                        / USDT
                      </span>
                    </td>

                    <td className="py-4 pr-4 text-right font-medium tabular-nums text-slate-200">
                      ${formatPrice(market.price)}
                    </td>

                    <td
                      className={`py-4 pr-4 text-right font-semibold tabular-nums ${
                        market.change >= 0
                          ? "text-cyan-300"
                          : "text-rose-400"
                      }`}
                    >
                      {formatPercent(market.change)}
                    </td>

                    <td className="py-4 text-right tabular-nums text-slate-400">
                      ${formatVolume(market.volume)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="rounded-2xl border border-indigo-500/20 bg-[#10132b] p-5">
        <div className="mb-5 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h3 className="text-lg font-bold text-white">
              Forex Reference Rates
            </h3>
            <p className="mt-1 text-xs text-slate-500">
              USD-based currency reference rates
            </p>
          </div>

          <StatusIndicator status={forexStatus} label="Data source" />
        </div>

        {forexError && (
          <div
            role="alert"
            className="mb-4 rounded-xl border border-rose-500/20 bg-rose-500/10 p-3 text-sm text-rose-300"
          >
            {forexError}
            {forex.length > 0 && (
              <span className="block mt-1 text-xs text-slate-400">
                Showing previously received data.
              </span>
            )}
          </div>
        )}

        {forex.length === 0 ? (
          <div className="rounded-xl border border-white/5 bg-[#151936] p-8 text-center">
            <p className="text-sm text-slate-400">
              {forexStatus === "loading"
                ? "Connecting to the forex reference-rate source..."
                : "Forex reference rates are currently unavailable."}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {forex.map((market) => (
              <div
                key={market.symbol}
                className="rounded-xl border border-indigo-400/10 bg-gradient-to-br from-[#171b3b] to-[#121a35] p-4"
              >
                <p className="text-sm font-semibold text-slate-300">
                  USD / {market.symbol}
                </p>

                <p className="mt-2 text-xl font-bold tabular-nums text-white">
                  {formatPrice(market.rate)}
                </p>

                <p className="mt-1 text-xs text-slate-500">
                  Reference rate
                </p>
              </div>
            ))}
          </div>
        )}

        <p className="mt-4 text-xs leading-relaxed text-slate-500">
          These are USD-based reference exchange rates, not guaranteed
          executable broker quotes or live trading prices. Actual forex
          trading rates may differ.
        </p>
      </div>

      <div className="rounded-xl border border-cyan-500/10 bg-cyan-500/5 p-4">
        <p className="text-xs leading-relaxed text-slate-400">
          <span className="font-semibold text-cyan-300">
            Data transparency:
          </span>{" "}
          Cryptocurrency prices and forex reference rates are retrieved
          from their respective external data sources. This component
          displays raw market data only. It does not generate or display
          trading signals.
        </p>
      </div>
    </section>
  );
}
