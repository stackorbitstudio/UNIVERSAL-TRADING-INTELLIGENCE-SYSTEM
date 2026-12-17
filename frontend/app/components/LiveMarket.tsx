
"use client";

import { useCallback, useEffect, useState } from "react";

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

function formatPrice(value: number) {
  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: value < 1 ? 6 : 2,
  }).format(value);
}

function formatVolume(value: number) {
  if (!Number.isFinite(value)) return "Unavailable";

  return new Intl.NumberFormat("en-US", {
    notation: "compact",
    maximumFractionDigits: 2,
  }).format(value);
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

  const fetchMarkets = useCallback(async () => {
    setCryptoStatus((current) =>
      crypto.length > 0 ? current : "loading"
    );

    setForexStatus((current) =>
      forex ? current : "loading"
    );

    setCryptoError("");
    setForexError("");

    const cryptoRequest = fetch(
      "https://api.binance.com/api/v3/ticker/24hr",
      { cache: "no-store" }
    );

    const forexRequest = fetch(
      "https://api.exchangerate.host/latest?base=USD",
      { cache: "no-store" }
    );

    const [cryptoResult, forexResult] = await Promise.allSettled([
      cryptoRequest,
      forexRequest,
    ]);

    let anySuccess = false;

    if (cryptoResult.status === "fulfilled") {
      try {
        if (!cryptoResult.value.ok) {
          throw new Error("Crypto provider returned an error.");
        }

        const data = (await cryptoResult.value.json()) as CryptoTicker[];

        if (!Array.isArray(data)) {
          throw new Error("Invalid crypto response.");
        }

        const selected = CRYPTO_SYMBOLS.map((symbol) =>
          data.find((item) => item.symbol === symbol)
        ).filter((item): item is CryptoTicker => Boolean(item));

        if (selected.length === 0) {
          throw new Error("No supported crypto pairs were returned.");
        }

        setCrypto(selected);
        setCryptoStatus("success");
        anySuccess = true;
      } catch {
        setCryptoError("Unable to process cryptocurrency market data.");
        setCryptoStatus("error");
      }
    } else {
      setCryptoError("Cryptocurrency data provider is unavailable.");
      setCryptoStatus("error");
    }

    if (forexResult.status === "fulfilled") {
      try {
        if (!forexResult.value.ok) {
          throw new Error("Forex provider returned an error.");
        }

        const data = (await forexResult.value.json()) as ForexRates;

        if (
          !data.rates ||
          typeof data.rates !== "object" ||
          !data.rates.EUR
        ) {
          throw new Error("Invalid forex response.");
        }

        setForex(data);
        setForexStatus("success");
        anySuccess = true;
      } catch {
        setForexError("Unable to process forex market data.");
        setForexStatus("error");
      }
    } else {
      setForexError("Forex data provider is unavailable.");
      setForexStatus("error");
    }

    if (anySuccess) {
      setLastUpdated(new Date().toISOString());
    }
  }, [crypto.length, forex]);

  useEffect(() => {
    let active = true;

    const run = async () => {
      if (active) {
        await fetchMarkets();
      }
    };

    void run();

    const interval = window.setInterval(() => {
      void run();
    }, 30000);

    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, [fetchMarkets]);

  const statusLabel = (status: MarketStatus) => {
    if (status === "loading") return "Loading";
    if (status === "success") return "Connected";
    return "Unavailable";
  };

  return (
    <section className="space-y-8" aria-label="Live market overview">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-xl font-bold text-white">
            Market Overview
          </h3>

          <p className="mt-1 text-sm text-slate-400">
            External market data. Updates approximately every 30 seconds.
          </p>
        </div>

        <div className="text-xs text-slate-400">
          {lastUpdated
            ? `Last successful update: ${new Date(lastUpdated).toLocaleTimeString()}`
            : "Waiting for market data"}
        </div>
      </div>

      <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-lg font-bold text-white">
              Cryptocurrency Markets
            </h3>

            <p className="mt-1 text-xs text-slate-400">
              Selected USDT trading pairs • 24-hour statistics
            </p>
          </div>

          <span className="text-xs text-emerald-400">
            {statusLabel(cryptoStatus)}
          </span>
        </div>

        {cryptoStatus === "loading" && crypto.length === 0 && (
          <p className="text-sm text-slate-400">
            Loading cryptocurrency market data...
          </p>
        )}

        {cryptoError && (
          <p className="mb-4 text-sm text-rose-400" role="alert">
            {cryptoError}
          </p>
        )}

        {crypto.length > 0 && (
          <div className="overflow-x-auto">
            <table className="min-w-[560px] text-sm">
              <thead>
                <tr>
                  <th>Pair</th>
                  <th>Last Price</th>
                  <th>24h Change</th>
                  <th>24h Volume (USDT)</th>
                </tr>
              </thead>

              <tbody>
                {crypto.map((item) => {
                  const price = Number(item.lastPrice);
                  const change = Number(item.priceChangePercent);
                  const volume = Number(item.quoteVolume);

                  return (
                    <tr key={item.symbol}>
                      <td className="font-semibold text-white">
                        {item.symbol.replace("USDT", "/USDT")}
                      </td>

                      <td>{formatPrice(price)}</td>

                      <td
                        className={
                          change >= 0
                            ? "font-semibold text-emerald-400"
                            : "font-semibold text-rose-400"
                        }
                      >
                        {change >= 0 ? "+" : ""}
                        {change.toFixed(2)}%
                      </td>

                      <td>{formatVolume(volume)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-lg font-bold text-white">
              Forex Exchange Rates
            </h3>

            <p className="mt-1 text-xs text-slate-400">
              Base currency: USD
            </p>
          </div>

          <span className="text-xs text-emerald-400">
            {statusLabel(forexStatus)}
          </span>
        </div>

        {forexStatus === "loading" && !forex && (
          <p className="text-sm text-slate-400">
            Loading forex exchange rates...
          </p>
        )}

        {forexError && (
          <p className="mb-4 text-sm text-rose-400" role="alert">
            {forexError}
          </p>
        )}

        {forex && (
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {FOREX_CURRENCIES.map((currency) => {
              const rate = forex.rates[currency];

              return (
                <div
                  key={currency}
                  className="rounded-xl border border-white/10 bg-white/[0.03] p-4"
                >
                  <p className="text-xs font-semibold text-slate-400">
                    USD / {currency}
                  </p>

                  <p className="mt-2 text-xl font-bold text-white">
                    {typeof rate === "number"
                      ? formatPrice(rate)
                      : "Unavailable"}
                  </p>
                </div>
              );
            })}
          </div>
        )}

        <p className="mt-5 text-xs leading-6 text-slate-500">
          Forex exchange rates may not represent executable broker
          quotes. Provider availability, update frequency and data
          accuracy may vary.
        </p>
      </div>
    </section>
  );
      }
          
