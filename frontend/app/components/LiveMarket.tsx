"use client";

import { useCallback, useEffect, useRef, useState } from "react";

type CryptoTicker = {
  symbol: string;
  lastPrice: string;
  priceChangePercent: string;
  quoteVolume: string;
};

type ForexRates = {
  base: string;
  rates: Record<string, number>;
};

type MarketStatus = "loading" | "success" | "error";

const CRYPTO_SYMBOLS = [
  "BTCUSDT",
  "ETHUSDT",
  "BNBUSDT",
  "SOLUSDT",
  "XRPUSDT",
];

const FOREX_CURRENCIES = ["EUR", "GBP", "JPY", "CHF", "AUD", "CAD"];

function formatPrice(value: number): string {
  if (!Number.isFinite(value)) return "Unavailable";

  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: 2,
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

function formatChange(value: string): string {
  const change = Number(value);

  if (!Number.isFinite(change)) return "Unavailable";

  return `${change >= 0 ? "+" : ""}${change.toFixed(2)}%`;
}

export default function LiveMarket() {
  const [crypto, setCrypto] = useState<CryptoTicker[]>([]);
  const [forex, setForex] = useState<ForexRates | null>(null);

  const [cryptoStatus, setCryptoStatus] =
    useState<MarketStatus>("loading");
  const [forexStatus, setForexStatus] =
    useState<MarketStatus>("loading");

  const [cryptoError, setCryptoError] = useState("");
  const [forexError, setForexError] = useState("");

  const [lastUpdated, setLastUpdated] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const requestRef = useRef<AbortController | null>(null);
  const inFlight = useRef(false);

  const fetchMarkets = useCallback(async () => {
    if (inFlight.current) return;

    inFlight.current = true;
    const controller = new AbortController();
    requestRef.current = controller;

    setRefreshing(true);

    setCryptoStatus((current) =>
      crypto.length > 0 ? current : "loading"
    );
    setForexStatus((current) =>
      forex ? current : "loading"
    );

    setCryptoError("");
    setForexError("");

    try {
      const [cryptoResult, forexResult] = await Promise.allSettled([
        fetch("https://api.binance.com/api/v3/ticker/24hr", {
          cache: "no-store",
          signal: controller.signal,
        }),
        fetch("https://api.exchangerate.host/latest?base=USD", {
          cache: "no-store",
          signal: controller.signal,
        }),
      ]);

      if (controller.signal.aborted) return;

      let anySuccess = false;

      // Process cryptocurrency data independently.
      if (cryptoResult.status === "fulfilled") {
        try {
          if (!cryptoResult.value.ok) {
            throw new Error("Crypto provider returned an error.");
          }

          const data: unknown = await cryptoResult.value.json();

          if (!Array.isArray(data)) {
            throw new Error("Invalid crypto response.");
          }

          const selected = CRYPTO_SYMBOLS.map((symbol) =>
            data.find(
              (item): item is CryptoTicker =>
                item !== null &&
                typeof item === "object" &&
                item.symbol === symbol
            )
          ).filter((item): item is CryptoTicker => Boolean(item));

          if (selected.length === 0) {
            throw new Error("No supported crypto pairs were returned.");
          }

          const validRows = selected.filter((item) => {
            const price = Number(item.lastPrice);
            const change = Number(item.priceChangePercent);
            const volume = Number(item.quoteVolume);

            return (
              Number.isFinite(price) &&
              price > 0 &&
              Number.isFinite(change) &&
              Number.isFinite(volume) &&
              volume >= 0
            );
          });

          if (validRows.length === 0) {
            throw new Error("No valid crypto prices were returned.");
          }

          if (controller.signal.aborted) return;

          setCrypto(validRows);
          setCryptoStatus("success");
          setCryptoError("");
          anySuccess = true;
        } catch (error) {
          if (controller.signal.aborted) return;

          setCryptoStatus("error");
          setCryptoError(
            error instanceof Error
              ? error.message
              : "Unable to process cryptocurrency market data."
          );
        }
      } else {
        setCryptoStatus("error");
        setCryptoError("Cryptocurrency data provider is unavailable.");
      }

      if (controller.signal.aborted) return;

      // Process forex data independently.
      if (forexResult.status === "fulfilled") {
        try {
          if (!forexResult.value.ok) {
            throw new Error("Forex provider returned an error.");
          }

          const data = (await forexResult.value.json()) as ForexRates;

          if (
            !data.rates ||
            typeof data.rates !== "object" ||
            !data.rates.EUR ||
            typeof data.rates.EUR !== "number" ||
            !Number.isFinite(data.rates.EUR) ||
            data.rates.EUR <= 0
          ) {
            throw new Error("Invalid forex response.");
          }

          if (
            typeof data.base !== "string" ||
            data.base.toUpperCase() !== "USD"
          ) {
            throw new Error("Unexpected forex base currency.");
          }

          const validRates: Record<string, number> = {};

          for (const currency of FOREX_CURRENCIES) {
            const rate = data.rates[currency];

            if (
              typeof rate === "number" &&
              Number.isFinite(rate) &&
              rate > 0
            ) {
              validRates[currency] = rate;
            }
          }

          if (controller.signal.aborted) return;

          setForex({
            base: data.base,
            rates: validRates,
          });
          setForexStatus("success");
          setForexError("");
          anySuccess = true;
        } catch (error) {
          if (controller.signal.aborted) return;

          setForexStatus("error");
          setForexError(
            error instanceof Error
              ? error.message
              : "Unable to process forex market data."
          );
        }
      } else {
        setForexStatus("error");
        setForexError("Forex data provider is unavailable.");
      }

      if (!controller.signal.aborted && anySuccess) {
        setLastUpdated(new Date().toISOString());
      }
    } catch (error) {
      if (!controller.signal.aborted) {
        setCryptoStatus("error");
        setForexStatus("error");
        setCryptoError("Unable to refresh market data.");
        setForexError("Unable to refresh reference rates.");
      }
    } finally {
      if (requestRef.current === controller) {
        requestRef.current = null;
      }

      inFlight.current = false;

      if (!controller.signal.aborted) {
        setRefreshing(false);
      }
    }
  }, [crypto.length, forex]);

  useEffect(() => {
    void fetchMarkets();

    const interval = window.setInterval(() => {
      void fetchMarkets();
    }, 30000);

    return () => {
      window.clearInterval(interval);
      requestRef.current?.abort();
    };
  }, [fetchMarkets]);

  const statusLabel = (status: MarketStatus) => {
    if (status === "loading") return "Connecting";
    if (status === "success") return "Connected";
    return "Unavailable";
  };

  const lastUpdatedLabel = lastUpdated
    ? new Date(lastUpdated).toLocaleTimeString()
    : "Waiting for market data";

  return (
    <section
      className="space-y-6"
      aria-label="Live market overview"
    >
      <div className="rounded-2xl border border-indigo-500/20 bg-gradient-to-br from-[#17163d] via-[#11152f] to-[#101d3b] p-5 shadow-xl shadow-indigo-950/20">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-cyan-300">
              UTIS Market Intelligence
            </p>

            <h3 className="mt-2 text-xl font-bold text-white">
              Live Market Overview
            </h3>

            <p className="mt-1 text-sm text-slate-400">
              External raw market data. Updates approximately every
              30 seconds.
            </p>
          </div>

          <button
            type="button"
            onClick={() => void fetchMarkets()}
            disabled={refreshing}
            className="rounded-xl border border-cyan-400/30 bg-cyan-400/10 px-4 py-2.5 text-sm font-semibold text-cyan-200 transition hover:bg-cyan-400/20 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {refreshing ? "Refreshing..." : "Refresh Markets"}
          </button>
        </div>

        <div className="mt-5 flex flex-wrap gap-x-6 gap-y-3 border-t border-white/10 pt-4 text-xs">
          <span className="text-slate-400">
            Crypto:{" "}
            <span className="font-semibold text-cyan-300">
              {statusLabel(cryptoStatus)}
            </span>
          </span>

          <span className="text-slate-400">
            Forex:{" "}
            <span className="font-semibold text-cyan-300">
              {statusLabel(forexStatus)}
            </span>
          </span>

          <span className="text-slate-400">
            Last successful update:{" "}
            <span className="text-slate-200">
              {lastUpdatedLabel}
            </span>
          </span>
        </div>
      </div>

      <div className="rounded-2xl border border-indigo-500/20 bg-[#10132b] p-5">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-lg font-bold text-white">
              Cryptocurrency Markets
            </h3>

            <p className="mt-1 text-xs text-slate-400">
              Binance public ticker • Selected USDT pairs
            </p>
          </div>

          <span className="text-xs font-semibold text-cyan-300">
            {statusLabel(cryptoStatus)}
          </span>
        </div>

        {cryptoError && (
          <p
            className="mb-4 rounded-xl border border-rose-500/20 bg-rose-500/10 p-3 text-sm text-rose-300"
            role="alert"
          >
            {cryptoError}
            {crypto.length > 0 && (
              <span className="mt-1 block text-xs text-slate-400">
                Showing previously received data.
              </span>
            )}
          </p>
        )}

        {crypto.length === 0 ? (
          <div className="rounded-xl border border-white/5 bg-[#151936] p-8 text-center">
            <p className="text-sm text-slate-400">
              {cryptoStatus === "loading"
                ? "Connecting to the crypto data provider..."
                : "Cryptocurrency market data is unavailable."}
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[540px] text-left text-sm">
              <thead>
                <tr className="border-b border-white/10 text-xs uppercase tracking-wider text-slate-500">
                  <th className="pb-3 pr-4 font-medium">Pair</th>
                  <th className="pb-3 pr-4 text-right font-medium">
                    Last Price
                  </th>
                  <th className="pb-3 pr-4 text-right font-medium">
                    24h Change
                  </th>
                  <th className="pb-3 text-right font-medium">
                    24h Volume (USDT)
                  </th>
                </tr>
              </thead>

              <tbody>
                {crypto.map((item) => {
                  const change = Number(item.priceChangePercent);

                  return (
                    <tr
                      key={item.symbol}
                      className="border-b border-white/5 last:border-0"
                    >
                      <td className="py-4 pr-4 font-semibold text-white">
                        {item.symbol.replace("USDT", "")}
                        <span className="ml-2 text-xs font-normal text-slate-500">
                          / USDT
                        </span>
                      </td>

                      <td className="py-4 pr-4 text-right tabular-nums text-slate-200">
                        ${formatPrice(Number(item.lastPrice))}
                      </td>

                      <td
                        className={`py-4 pr-4 text-right font-semibold tabular-nums ${
                          change >= 0
                            ? "text-cyan-300"
                            : "text-rose-400"
                        }`}
                      >
                        {formatChange(item.priceChangePercent)}
                      </td>

                      <td className="py-4 text-right tabular-nums text-slate-400">
                        ${formatVolume(Number(item.quoteVolume))}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="rounded-2xl border border-indigo-500/20 bg-[#10132b] p-5">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-lg font-bold text-white">
              Forex Reference Rates
            </h3>

            <p className="mt-1 text-xs text-slate-400">
              Base currency: USD
            </p>
          </div>

          <span className="text-xs font-semibold text-cyan-300">
            {statusLabel(forexStatus)}
          </span>
        </div>

        {forexError && (
          <p
            className="mb-4 rounded-xl border border-rose-500/20 bg-rose-500/10 p-3 text-sm text-rose-300"
            role="alert"
          >
            {forexError}
            {forex && (
              <span className="mt-1 block text-xs text-slate-400">
                Showing previously received data.
              </span>
            )}
          </p>
        )}

        {forexStatus === "loading" && !forex && (
          <p className="text-sm text-slate-400">
            Connecting to the forex reference-rate provider...
          </p>
        )}

        {forex && (
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {FOREX_CURRENCIES.map((currency) => {
              const rate = forex.rates[currency];

              return (
                <div
                  key={currency}
                  className="rounded-xl border border-indigo-400/10 bg-gradient-to-br from-[#171b3b] to-[#121a35] p-4"
                >
                  <p className="text-xs font-semibold text-slate-400">
                    USD / {currency}
                  </p>

                  <p className="mt-2 text-xl font-bold tabular-nums text-white">
                    {typeof rate === "number" &&
                    Number.isFinite(rate)
                      ? formatPrice(rate)
                      : "Unavailable"}
                  </p>

                  <p className="mt-1 text-xs text-slate-500">
                    Reference rate
                  </p>
                </div>
              );
            })}
          </div>
        )}

        {forexStatus === "error" && !forex && (
          <p className="text-sm text-slate-400">
            Forex reference rates are currently unavailable.
          </p>
        )}

        <p className="mt-5 text-xs leading-relaxed text-slate-500">
          These are USD-based reference exchange rates, not
          guaranteed executable broker quotes. Actual forex
          trading rates may differ.
        </p>
      </div>

      <div className="rounded-xl border border-cyan-500/10 bg-cyan-500/5 p-4">
        <p className="text-xs leading-relaxed text-slate-400">
          <span className="font-semibold text-cyan-300">
            Data transparency:
          </span>{" "}
          This component displays raw market data only. UTIS
          trading signals are generated separately by UTIS
          strategies; no third-party ready-made signals are used.
        </p>
      </div>
    </section>
  );
}
