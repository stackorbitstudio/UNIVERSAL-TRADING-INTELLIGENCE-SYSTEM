"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import SignalCard from "../components/SignalCard";
import { Candle, Signal, evaluate } from "../../lib/strategy";

const SYMBOLS = ["BTCUSDT", "ETHUSDT"];
const REFRESH_INTERVAL = 60_000;
const MAX_DATA_AGE = 5 * 60 * 60 * 1000;

type SignalRow = {
symbol: string;
signal: Signal;
closedAt: number;
};

type PageStatus = "loading" | "connected" | "error";
type FilterType = "ALL" | "BUY" | "SELL" | "WAIT" | "NO_TRADE";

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

function getEnglishReason(reason: string): string {
const translations: Record<string, string> = {
"Uptrend pullback confirm": "Uptrend pullback confirmation detected.",
"Uptrend, confirmation ka intezar":
"An uptrend is present. Waiting for confirmation.",
"Downtrend pullback confirm":
"Downtrend pullback confirmation detected.",
"Downtrend, confirmation ka intezar":
"A downtrend is present. Waiting for confirmation.",
"Saaf trend nahi": "No clear market trend is currently detected.",
"Candles kam hain": "Insufficient candle history for analysis.",
};

return translations[reason] ?? reason;
}

async function fetchSignal(
symbol: string,
abortSignal: AbortSignal
): Promise<SignalRow> {
const url =
"https://api.binance.com/api/v3/klines" +
"?symbol=${symbol}&interval=4h&limit=301";

const response = await fetch(url, {
signal: abortSignal,
cache: "no-store",
});

if (!response.ok) {
throw new Error("${symbol}: Market provider returned ${response.status}");
}

const data: unknown = await response.json();

if (!Array.isArray(data)) {
throw new Error("${symbol}: Invalid market data response");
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
throw new Error("${symbol}: Not enough valid closed candles");
}

const lastCandle = candles[candles.length - 1];
const closedAt = lastCandle.time + 4 * 60 * 60 * 1000;

if (now - closedAt > MAX_DATA_AGE) {
throw new Error("${symbol}: Market data is outdated");
}

const signal = evaluate(candles);

return {
symbol,
signal: {
...signal,
reason: getEnglishReason(signal.reason),
},
closedAt,
};
}

function SummaryCard({
label,
value,
description,
accent,
}: {
label: string;
value: number;
description: string;
accent: string;
}) {
return (
<div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
<p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
{label}
</p>
<p className={"mt-3 text-3xl font-extrabold ${accent}"}>{value}</p>
<p className="mt-2 text-xs text-slate-500">{description}</p>
</div>
);
}

export default function SignalsPage() {
const [signals, setSignals] = useState<SignalRow[]>([]);
const [status, setStatus] = useState<PageStatus>("loading");
const [error, setError] = useState<string | null>(null);
const [lastUpdated, setLastUpdated] = useState<number | null>(null);
const [refreshing, setRefreshing] = useState(false);
const [filter, setFilter] = useState<FilterType>("ALL");
const [search, setSearch] = useState("");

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
    SYMBOLS.map((symbol) => fetchSignal(symbol, controller.signal))
  );

  if (!mountedRef.current || controller.signal.aborted) {
    return;
  }

  setSignals(results);
  setStatus("connected");
  setError(null);
  setLastUpdated(Date.now());
} catch (err) {
  if (err instanceof Error && err.name === "AbortError") {
    return;
  }

  if (mountedRef.current) {
    setStatus("error");
    setError(
      err instanceof Error
        ? err.message
        : "Unable to load trading signals."
    );
  }
} finally {
  if (mountedRef.current) {
    setRefreshing(false);
    runningRef.current = false;
  }
}

}, []);

useEffect(() => {
mountedRef.current = true;

void refresh();

const timer = window.setInterval(() => {
  void refresh();
}, REFRESH_INTERVAL);

return () => {
  mountedRef.current = false;
  window.clearInterval(timer);
  controllerRef.current?.abort();
  runningRef.current = false;
};

}, [refresh]);

const counts = useMemo(() => {
return {
all: signals.length,
buy: signals.filter((item) => item.signal.direction === "BUY").length,
sell: signals.filter((item) => item.signal.direction === "SELL").length,
wait: signals.filter((item) => item.signal.direction === "WAIT").length,
noTrade: signals.filter((item) => item.signal.direction === "NO_TRADE").length,
};
}, [signals]);

const filteredSignals = useMemo(() => {
const query = search.trim().toLowerCase();

return signals.filter((item) => {
  const matchesFilter =
    filter === "ALL" || item.signal.direction === filter;

  const matchesSearch =
    !query ||
    item.symbol.toLowerCase().includes(query) ||
    item.signal.reason.toLowerCase().includes(query);

  return matchesFilter && matchesSearch;
});

}, [signals, filter, search]);

const filters: { label: string; value: FilterType; count: number }[] = [
{ label: "All signals", value: "ALL", count: counts.all },
{ label: "Buy", value: "BUY", count: counts.buy },
{ label: "Sell", value: "SELL", count: counts.sell },
{ label: "Wait", value: "WAIT", count: counts.wait },
{ label: "No trade", value: "NO_TRADE", count: counts.noTrade },
];

return (
<main className="mx-auto min-h-screen w-full max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
<section className="relative mb-8 overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-[#172338] via-[#111827] to-[#10131d] p-6 sm:p-9">
<div className="pointer-events-none absolute -right-20 -top-24 h-72 w-72 rounded-full bg-emerald-400/10 blur-3xl" />

    <div className="relative">
      <div className="flex flex-wrap items-center gap-2">
        <span className="rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1 text-[10px] font-bold uppercase tracking-[0.18em] text-emerald-400">
          Intelligence Center
        </span>
        <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
          Experimental
        </span>
      </div>

      <h1 className="mt-5 text-3xl font-black tracking-tight text-white sm:text-5xl">
        Trading Signals
      </h1>

      <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
        Monitor algorithmic market analysis, explore directional
        opportunities and review signal conditions across supported
        crypto assets.
      </p>

      <div className="mt-7 flex flex-wrap gap-3">
        <div className="rounded-xl border border-white/10 bg-black/20 px-4 py-3">
          <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
            Analysis timeframe
          </p>
          <p className="mt-1 text-sm font-bold text-white">4 Hours</p>
        </div>
        <div className="rounded-xl border border-white/10 bg-black/20 px-4 py-3">
          <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
            Supported assets
          </p>
          <p className="mt-1 text-sm font-bold text-white">2 Crypto Pairs</p>
        </div>
        <div className="rounded-xl border border-white/10 bg-black/20 px-4 py-3">
          <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
            Strategy
          </p>
          <p className="mt-1 text-sm font-bold text-white">Trend Pullback</p>
        </div>
      </div>
    </div>
  </section>

  <section className="mb-8 grid grid-cols-2 gap-3 lg:grid-cols-5">
    <SummaryCard
      label="Total signals"
      value={counts.all}
      description="Loaded market pairs"
      accent="text-white"
    />
    <SummaryCard
      label="Buy signals"
      value={counts.buy}
      description="Bullish conditions"
      accent="text-emerald-400"
    />
    <SummaryCard
      label="Sell signals"
      value={counts.sell}
      description="Bearish conditions"
      accent="text-rose-400"
    />
    <SummaryCard
      label="Wait signals"
      value={counts.wait}
      description="Confirmation pending"
      accent="text-amber-400"
    />
    <SummaryCard
      label="No trade"
      value={counts.noTrade}
      description="No clear opportunity"
      accent="text-slate-300"
    />
  </section>

  <section className="mb-8 rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6">
    <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-slate-500">
          Market connection
        </p>
        <div className="mt-2 flex flex-wrap items-center gap-3">
          <span
            className={`h-2.5 w-2.5 rounded-full ${
              status === "connected"
                ? "bg-emerald-400"
                : status === "error"
                  ? "bg-rose-400"
                  : "bg-amber-400"
            }`}
          />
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
                ? "CONNECTION ERROR"
                : "CONNECTING"}
          </span>
          <span className="text-xs text-slate-500">
            Binance Public Market API
          </span>
        </div>
      </div>

      <button
        type="button"
        onClick={() => void refresh()}
        disabled={refreshing}
        className="rounded-xl border border-emerald-400/30 bg-emerald-400/10 px-5 py-3 text-sm font-bold text-emerald-300 transition hover:bg-emerald-400/20 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {refreshing ? "Refreshing..." : "Refresh analysis"}
      </button>
    </div>

    <div className="mt-5 grid gap-4 border-t border-white/10 pt-4 sm:grid-cols-2">
      <div>
        <p className="text-xs text-slate-500">Last successful update</p>
        <p className="mt-1 text-sm font-semibold text-slate-300">
          {lastUpdated ? new Date(lastUpdated).toLocaleString() : "Not available"}
        </p>
      </div>
      <div>
        <p className="text-xs text-slate-500">Automatic refresh interval</p>
        <p className="mt-1 text-sm font-semibold text-slate-300">
          Every 60 seconds
        </p>
      </div>
    </div>
  </section>

  {error && (
    <div
      role="alert"
      className="mb-6 rounded-2xl border border-rose-500/20 bg-rose-500/5 p-5"
    >
      <p className="text-sm font-bold text-rose-400">
        Unable to refresh market analysis
      </p>
      <p className="mt-2 break-words text-sm text-slate-400">{error}</p>
      {signals.length > 0 && (
        <p className="mt-2 text-xs text-slate-500">
          Previously loaded signals remain visible.
        </p>
      )}
    </div>
  )}

  <section className="mb-5">
    <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
      <div>
        <p className="text-xs font-bold uppercase tracking-[0.18em] text-emerald-400">
          Signal Explorer
        </p>
        <h2 className="mt-2 text-2xl font-extrabold text-white">
          Market opportunities
        </h2>
        <p className="mt-2 text-sm text-slate-500">
          Review the latest completed-candle analysis.
        </p>
      </div>

      <div className="w-full sm:max-w-xs">
        <label
          htmlFor="signal-search"
          className="mb-2 block text-xs font-semibold text-slate-400"
        >
          Search markets
        </label>
        <input
          id="signal-search"
          type="search"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search BTC, ETH or conditions..."
          className="w-full rounded-xl border border-white/10 bg-[#111827] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-emerald-400/50"
        />
      </div>
    </div>
  </section>

  <div className="mb-6 flex gap-2 overflow-x-auto pb-2">
    {filters.map((item) => (
      <button
        key={item.value}
        type="button"
        onClick={() => setFilter(item.value)}
        aria-pressed={filter === item.value}
        className={`shrink-0 rounded-xl border px-4 py-2.5 text-xs font-bold transition ${
          filter === item.value
            ? "border-emerald-400/40 bg-emerald-400/10 text-emerald-300"
            : "border-white/10 bg-[#111827] text-slate-400 hover:bg-white/5 hover:text-white"
        }`}
      >
        {item.label}
        <span className="ml-2 opacity-70">{item.count}</span>
      </button>
    ))}
  </div>

  {status === "loading" && signals.length === 0 && (
    <div className="rounded-2xl border border-white/10 bg-[#111827] p-10 text-center">
      <div className="mx-auto h-8 w-8 animate-spin rounded-full border-2 border-white/10 border-t-emerald-400" />
      <p className="mt-4 text-sm font-semibold text-slate-300">
        Loading market intelligence...
      </p>
      <p className="mt-2 text-xs text-slate-500">
        Retrieving completed market candles and evaluating strategy rules.
      </p>
    </div>
  )}

  {signals.length > 0 && filteredSignals.length > 0 && (
    <section
      aria-label="Available trading signals"
      className="grid gap-5"
    >
      {filteredSignals.map((item) => (
        <SignalCard
          key={item.symbol}
          symbol={item.symbol.replace("USDT", " / USDT")}
          signal={item.signal}
          closedAt={item.closedAt}
        />
      ))}
    </section>
  )}

  {signals.length > 0 && filteredSignals.length === 0 && (
    <div className="rounded-2xl border border-white/10 bg-[#111827] p-10 text-center">
      <h3 className="font-bold text-white">No matching signals</h3>
      <p className="mt-2 text-sm text-slate-500">
        Try another filter or change your search.
      </p>
      <button
        type="button"
        onClick={() => {
          setFilter("ALL");
          setSearch("");
        }}
        className="mt-5 rounded-xl border border-white/10 px-4 py-2 text-sm font-semibold text-slate-300 hover:bg-white/5"
      >
        Clear filters
      </button>
    </div>
  )}

  {status === "error" && signals.length === 0 && (
    <div className="rounded-2xl border border-white/10 bg-[#111827] p-10 text-center">
      <h3 className="font-bold text-white">
        Market signals are unavailable
      </h3>
      <p className="mt-2 text-sm text-slate-400">
        The market data provider could not supply valid candle data.
        Please try refreshing the analysis.
      </p>
      <button
        type="button"
        onClick={() => void refresh()}
        disabled={refreshing}
        className="mt-5 rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-[#07110a] disabled:opacity-50"
      >
        Try again
      </button>
    </div>
  )}

  <section className="mt-8 rounded-2xl border border-amber-400/20 bg-amber-400/5 p-5 sm:p-6">
    <p className="text-xs font-bold uppercase tracking-wider text-amber-400">
      Risk and data disclosure
    </p>
    <h2 className="mt-2 text-lg font-bold text-white">
      Experimental analytical signals
    </h2>
    <p className="mt-3 text-xs leading-6 text-slate-400">
      Signals are calculated in the browser using historical Binance
      four-hour candles and the existing UTIS trend pullback test
      strategy. This page currently supports BTC/USDT and ETH/USDT only.
      These are not verified production backend signals, financial advice
      or executed trades. Entry, Stop Loss and Take Profit levels are
      analytical estimates, not guaranteed executable prices. Past
      market behaviour does not guarantee future results. Forex signal
      generation and production signal validation are not represented
      as available on this page.
    </p>
  </section>
</main>

);
}
