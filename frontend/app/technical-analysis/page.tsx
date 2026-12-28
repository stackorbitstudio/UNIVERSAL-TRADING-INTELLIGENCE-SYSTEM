
"use client";

import { useMemo, useState } from "react";
import Link from "next/link";

type IndicatorCategory = "Trend" | "Momentum" | "Volatility" | "Volume";

type Indicator = {
  id: string;
  name: string;
  category: IndicatorCategory;
  description: string;
  defaultSettings: string;
  purpose: string;
};

const indicators: Indicator[] = [
  {
    id: "sma",
    name: "Simple Moving Average",
    category: "Trend",
    description: "Calculates the average closing price over a selected period.",
    defaultSettings: "20 periods",
    purpose: "Trend direction and dynamic support or resistance.",
  },
  {
    id: "ema",
    name: "Exponential Moving Average",
    category: "Trend",
    description: "Gives greater weight to recent prices when calculating an average.",
    defaultSettings: "20 periods",
    purpose: "Responsive trend analysis and moving average structure.",
  },
  {
    id: "macd",
    name: "MACD",
    category: "Momentum",
    description: "Studies the relationship between two exponential moving averages.",
    defaultSettings: "12 / 26 / 9",
    purpose: "Momentum shifts, convergence and divergence.",
  },
  {
    id: "rsi",
    name: "Relative Strength Index",
    category: "Momentum",
    description: "Measures the speed and magnitude of recent price changes.",
    defaultSettings: "14 periods",
    purpose: "Momentum conditions and potential overbought or oversold zones.",
  },
  {
    id: "stochastic",
    name: "Stochastic Oscillator",
    category: "Momentum",
    description: "Compares the closing price with its recent trading range.",
    defaultSettings: "14 / 3 / 3",
    purpose: "Momentum comparison and potential turning points.",
  },
  {
    id: "atr",
    name: "Average True Range",
    category: "Volatility",
    description: "Measures market volatility using true range calculations.",
    defaultSettings: "14 periods",
    purpose: "Volatility assessment and risk-management context.",
  },
  {
    id: "bollinger",
    name: "Bollinger Bands",
    category: "Volatility",
    description: "Uses a moving average and standard deviation to form price bands.",
    defaultSettings: "20 periods / 2 deviations",
    purpose: "Volatility expansion, contraction and relative price position.",
  },
  {
    id: "obv",
    name: "On-Balance Volume",
    category: "Volume",
    description: "Uses trading volume and price direction to build a cumulative measure.",
    defaultSettings: "Default",
    purpose: "Volume-flow context and potential price-volume divergence.",
  },
];

const categories = ["All", "Trend", "Momentum", "Volatility", "Volume"] as const;
const timeframes = ["15m", "1h", "4h", "1D", "1W", "1M"] as const;

const assets = [
  {
    group: "Cryptocurrency",
    items: [
      ["BTC/USDT", "Bitcoin"],
      ["ETH/USDT", "Ethereum"],
      ["BNB/USDT", "BNB"],
      ["SOL/USDT", "Solana"],
      ["XRP/USDT", "XRP"],
    ],
  },
  {
    group: "Foreign Exchange",
    items: [
      ["EUR/USD", "Euro / US Dollar"],
      ["GBP/USD", "British Pound / US Dollar"],
      ["USD/JPY", "US Dollar / Japanese Yen"],
      ["USD/CHF", "US Dollar / Swiss Franc"],
      ["AUD/USD", "Australian Dollar / US Dollar"],
      ["USD/CAD", "US Dollar / Canadian Dollar"],
    ],
  },
];

const panel =
  "rounded-2xl border border-white/10 bg-[#10152a] shadow-[0_12px_40px_rgba(0,0,0,0.18)]";

const field =
  "min-h-12 w-full rounded-xl border border-white/10 bg-[#080d1d] px-4 py-3 text-sm text-white outline-none transition focus:border-cyan-400 focus:ring-2 focus:ring-cyan-400/10";

const primaryButton =
  "rounded-xl bg-gradient-to-r from-violet-500 via-blue-500 to-cyan-400 px-5 py-3 text-sm font-bold text-white shadow-lg shadow-blue-950/30 transition hover:brightness-110";

const secondaryButton =
  "rounded-xl border border-white/10 bg-white/[0.04] px-5 py-3 text-sm font-semibold text-slate-200 transition hover:border-cyan-400/30 hover:bg-white/[0.08]";

export default function TechnicalAnalysisPage() {
  const [category, setCategory] =
    useState<(typeof categories)[number]>("All");

  const [search, setSearch] = useState("");
  const [selectedIds, setSelectedIds] = useState<string[]>([
    "ema",
    "rsi",
    "macd",
  ]);

  const [timeframe, setTimeframe] =
    useState<(typeof timeframes)[number]>("1D");

  const [asset, setAsset] = useState("BTC/USDT");

  const filteredIndicators = useMemo(() => {
    const query = search.trim().toLowerCase();

    return indicators.filter((indicator) => {
      const matchesCategory =
        category === "All" || indicator.category === category;

      const searchableText = [
        indicator.name,
        indicator.description,
        indicator.purpose,
        indicator.category,
      ]
        .join(" ")
        .toLowerCase();

      return matchesCategory && (!query || searchableText.includes(query));
    });
  }, [category, search]);

  const selectedIndicators = useMemo(
    () => indicators.filter((indicator) => selectedIds.includes(indicator.id)),
    [selectedIds]
  );

  function toggleIndicator(id: string) {
    setSelectedIds((current) =>
      current.includes(id)
        ? current.filter((item) => item !== id)
        : [...current, id]
    );
  }

  return (
    <main className="min-h-screen overflow-hidden bg-[#050510] text-white">
      <div className="pointer-events-none fixed inset-0 -z-0 overflow-hidden">
        <div className="absolute -left-40 top-20 h-96 w-96 rounded-full bg-violet-600/10 blur-[120px]" />
        <div className="absolute -right-40 top-96 h-96 w-96 rounded-full bg-cyan-500/10 blur-[120px]" />
      </div>

      <div className="relative z-10 mx-auto w-full max-w-[1600px] px-4 pb-16 pt-8 sm:px-6 lg:px-10 lg:pt-12">
        {/* HERO */}
        <section className="relative overflow-hidden rounded-3xl border border-violet-400/20 bg-gradient-to-br from-[#191637] via-[#101a37] to-[#082b3b] p-6 sm:p-9 lg:p-12">
          <div className="pointer-events-none absolute -right-20 -top-20 h-80 w-80 rounded-full bg-violet-500/15 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-32 right-1/4 h-72 w-72 rounded-full bg-cyan-400/10 blur-3xl" />

          <div className="relative z-10 max-w-4xl">
            <span className="inline-flex rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1.5 text-[11px] font-bold uppercase tracking-[0.18em] text-cyan-300">
              Quantitative Market Research
            </span>

            <h1 className="mt-6 text-4xl font-black tracking-tight sm:text-5xl lg:text-6xl">
              Technical
              <span className="block bg-gradient-to-r from-violet-300 via-blue-300 to-cyan-300 bg-clip-text text-transparent">
                Analysis.
              </span>
            </h1>

            <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
              Build a structured technical research workspace using trend,
              momentum, volatility and volume indicators. Configure your
              studies for supported cryptocurrency and forex instruments.
            </p>

            <div className="mt-7 flex flex-wrap gap-3">
              <Link href="/asset-details" className={primaryButton}>
                Open Asset Details
              </Link>

              <Link href="/signals" className={secondaryButton}>
                View Trading Signals
              </Link>
            </div>
          </div>
        </section>

        {/* OVERVIEW */}
        <section className="mt-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {[
            {
              label: "Indicator Library",
              value: String(indicators.length).padStart(2, "0"),
              detail: "Available study definitions",
              color: "text-cyan-300",
            },
            {
              label: "Study Categories",
              value: "04",
              detail: "Core analytical groups",
              color: "text-violet-300",
            },
            {
              label: "Selected Studies",
              value: String(selectedIds.length).padStart(2, "0"),
              detail: "Current workspace selection",
              color: "text-blue-300",
            },
            {
              label: "Calculation Status",
              value: "Pending",
              detail: "Live calculation integration",
              color: "text-amber-300",
            },
          ].map((item) => (
            <article key={item.label} className={`${panel} p-5`}>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                {item.label}
              </p>
              <p className={`mt-3 text-3xl font-black ${item.color}`}>
                {item.value}
              </p>
              <p className="mt-2 text-xs text-slate-400">{item.detail}</p>
            </article>
          ))}
        </section>

        {/* CONFIGURATION */}
        <section className={`${panel} mt-8 p-5 sm:p-7`}>
          <div className="mb-6">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
              Analysis Configuration
            </p>
            <h2 className="mt-2 text-2xl font-bold">Research Workspace</h2>
            <p className="mt-2 text-sm leading-6 text-slate-400">
              Choose the market instrument and timeframe for your analytical setup.
            </p>
          </div>

          <div className="grid gap-5 lg:grid-cols-2">
            <div>
              <label
                htmlFor="analysis-asset"
                className="mb-2 block text-sm font-semibold text-slate-300"
              >
                Market Instrument
              </label>

              <select
                id="analysis-asset"
                value={asset}
                onChange={(event) => setAsset(event.target.value)}
                className={field}
              >
                {assets.map((group) => (
                  <optgroup key={group.group} label={group.group}>
                    {group.items.map(([symbol, name]) => (
                      <option key={symbol} value={symbol}>
                        {symbol} — {name}
                      </option>
                    ))}
                  </optgroup>
                ))}
              </select>
            </div>

            <div>
              <span className="mb-2 block text-sm font-semibold text-slate-300">
                Analysis Timeframe
              </span>

              <div className="flex flex-wrap gap-2">
                {timeframes.map((period) => (
                  <button
                    key={period}
                    type="button"
                    onClick={() => setTimeframe(period)}
                    aria-pressed={timeframe === period}
                    className={`rounded-lg px-4 py-3 text-xs font-bold transition ${
                      timeframe === period
                        ? "bg-gradient-to-r from-violet-500 to-cyan-400 text-white shadow-lg shadow-blue-950/30"
                        : "border border-white/10 bg-[#080d1d] text-slate-400 hover:border-cyan-400/30 hover:text-white"
                    }`}
                  >
                    {period}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* INDICATOR LIBRARY */}
        <section className="mt-10">
          <div className="mb-5 flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
                Technical Studies
              </p>
              <h2 className="mt-2 text-2xl font-bold sm:text-3xl">
                Indicator Library
              </h2>
              <p className="mt-2 text-sm leading-6 text-slate-400">
                Explore available indicator definitions and select studies for your workspace.
              </p>
            </div>

            <span className="rounded-full border border-cyan-400/20 bg-cyan-400/10 px-3 py-2 text-xs font-semibold text-cyan-200">
              {filteredIndicators.length} studies shown
            </span>
          </div>

          <div className={`${panel} p-5 sm:p-6`}>
            <label
              htmlFor="indicator-search"
              className="mb-2 block text-sm font-semibold text-slate-300"
            >
              Search Indicators
            </label>

            <input
              id="indicator-search"
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search by name, category or purpose..."
              className={field}
            />

            <div className="mt-4 flex flex-wrap gap-2">
              {categories.map((item) => (
                <button
                  key={item}
                  type="button"
                  onClick={() => setCategory(item)}
                  aria-pressed={category === item}
                  className={`rounded-lg px-4 py-2 text-xs font-bold transition ${
                    category === item
                      ? "bg-gradient-to-r from-violet-500 to-blue-500 text-white"
                      : "border border-white/10 bg-white/[0.04] text-slate-400 hover:border-cyan-400/30 hover:text-white"
                  }`}
                >
                  {item}
                </button>
              ))}
            </div>

            <div className="mt-5 grid gap-4 md:grid-cols-2">
              {filteredIndicators.map((indicator) => {
                const selected = selectedIds.includes(indicator.id);

                return (
                  <article
                    key={indicator.id}
                    className={`rounded-xl border p-5 transition ${
                      selected
                        ? "border-cyan-400/30 bg-gradient-to-br from-violet-500/[0.08] to-cyan-500/[0.06]"
                        : "border-white/10 bg-[#080d1d] hover:border-white/20"
                    }`}
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-cyan-300">
                          {indicator.category}
                        </span>

                        <h3 className="mt-2 text-lg font-bold text-white">
                          {indicator.name}
                        </h3>
                      </div>

                      <button
                        type="button"
                        onClick={() => toggleIndicator(indicator.id)}
                        aria-pressed={selected}
                        className={`rounded-lg px-3 py-2 text-xs font-bold transition ${
                          selected
                            ? "bg-cyan-400/15 text-cyan-200 border border-cyan-400/30"
                            : "border border-white/10 bg-white/[0.04] text-slate-300 hover:border-violet-400/40 hover:text-white"
                        }`}
                      >
                        {selected ? "Selected" : "Add Study"}
                      </button>
                    </div>

                    <p className="mt-4 text-sm leading-6 text-slate-400">
                      {indicator.description}
                    </p>

                    <div className="mt-5 grid gap-3 border-t border-white/10 pt-4 sm:grid-cols-2">
                      <div>
                        <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                          Default Settings
                        </p>
                        <p className="mt-1 text-xs font-semibold text-slate-300">
                          {indicator.defaultSettings}
                        </p>
                      </div>

                      <div>
                        <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                          Research Purpose
                        </p>
                        <p className="mt-1 text-xs leading-5 text-slate-300">
                          {indicator.purpose}
                        </p>
                      </div>
                    </div>
                  </article>
                );
              })}

              {filteredIndicators.length === 0 && (
                <p className="col-span-full rounded-xl border border-white/10 p-6 text-center text-sm text-slate-400">
                  No indicators match your search.
                </p>
              )}
            </div>
          </div>
        </section>

        
        {/* SELECTED STUDIES + STATUS */}
        <section className="mt-10 grid gap-5 xl:grid-cols-[1.3fr_0.7fr]">
          <div className={`${panel} p-5 sm:p-7`}>
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
                  Active Configuration
                </p>
                <h2 className="mt-2 text-2xl font-bold">Selected Studies</h2>
              </div>

              <span className="rounded-full border border-violet-400/20 bg-violet-400/10 px-3 py-1.5 text-xs font-semibold text-violet-200">
                {selectedIndicators.length} selected
              </span>
            </div>

            <div className="mt-5 space-y-3">
              {selectedIndicators.map((indicator) => (
                <div
                  key={indicator.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-white/10 bg-[#080d1d] p-4"
                >
                  <div>
                    <p className="font-semibold text-white">
                      {indicator.name}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {indicator.category} · {indicator.defaultSettings}
                    </p>
                  </div>

                  <button
                    type="button"
                    onClick={() => toggleIndicator(indicator.id)}
                    className="text-xs font-semibold text-rose-300 transition hover:text-rose-200"
                    aria-label={`Remove ${indicator.name}`}
                  >
                    Remove
                  </button>
                </div>
              ))}

              {selectedIndicators.length === 0 && (
                <p className="rounded-xl border border-dashed border-white/10 p-6 text-center text-sm text-slate-400">
                  No studies selected. Add indicators from the library above.
                </p>
              )}
            </div>
          </div>

          <aside className="rounded-2xl border border-amber-400/20 bg-gradient-to-br from-amber-400/[0.06] to-transparent p-5 sm:p-7">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-amber-300">
              Integration Status
            </p>

            <h2 className="mt-3 text-xl font-bold text-white">
              Calculation Engine Pending
            </h2>

            <p className="mt-4 text-sm leading-7 text-slate-400">
              This page currently provides indicator discovery and workspace
              configuration. Selected studies are not yet connected to live
              candle data or calculation results.
            </p>

            <p className="mt-4 text-sm leading-7 text-slate-400">
              No fabricated indicator readings, chart values or trading
              conclusions are displayed.
            </p>

            <div className="mt-6 rounded-xl border border-white/10 bg-[#080d1d] p-4">
              <p className="text-xs text-slate-500">Current configuration</p>
              <p className="mt-2 text-sm font-bold text-white">{asset}</p>
              <p className="mt-1 text-xs text-slate-400">
                Timeframe: {timeframe}
              </p>
              <p className="mt-1 text-xs text-slate-400">
                Selected studies: {selectedIndicators.length}
              </p>
            </div>
          </aside>
        </section>

        {/* NAVIGATION */}
        <section className="mt-10 rounded-2xl border border-violet-400/20 bg-gradient-to-r from-violet-500/[0.08] via-blue-500/[0.06] to-cyan-500/[0.08] p-5 sm:p-7">
          <h2 className="text-lg font-bold text-violet-200">
            Continue Market Research
          </h2>

          <p className="mt-2 max-w-3xl text-sm leading-7 text-slate-400">
            Use the asset workspace to review individual instruments, or explore
            the signal area for the separate signal-management interface.
          </p>

          <div className="mt-5 flex flex-wrap gap-3">
            <Link href="/asset-details" className={secondaryButton}>
              Asset Details
            </Link>

            <Link href="/signals" className={secondaryButton}>
              Trading Signals
            </Link>

            <Link href="/markets" className={secondaryButton}>
              Market Directory
            </Link>
          </div>
        </section>

        <footer className="mt-10 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-6 text-xs text-slate-500">
          <span>UTIS · Technical Analysis Workspace</span>

          <Link
            href="/"
            className="font-semibold text-cyan-300 transition hover:text-cyan-200"
          >
            Back to Dashboard ↑
          </Link>
        </footer>
      </div>
    </main>
  );
}

              
