
"use client";

import { useMemo, useState } from "react";
import Link from "next/link";

type StrategyStatus = "experimental" | "planned";

type Strategy = {
  id: string;
  name: string;
  category: string;
  markets: string[];
  timeframes: string[];
  description: string;
  methodology: string;
  status: StrategyStatus;
  indicators: string[];
  objective: string;
};

const STRATEGIES: Strategy[] = [
  {
    id: "trend-pullback",
    name: "Trend Pullback",
    category: "Trend Following",
    markets: ["Crypto"],
    timeframes: ["4H"],
    description:
      "Identifies potential trend continuation after a pullback and confirmation.",
    methodology:
      "Uses EMA 20, EMA 50, RSI and recent candle structure.",
    status: "experimental",
    indicators: ["EMA 20", "EMA 50", "RSI", "Candle Structure"],
    objective: "Trend continuation analysis",
  },
  {
    id: "moving-average-crossover",
    name: "Moving Average Crossover",
    category: "Trend Following",
    markets: ["Crypto", "Forex"],
    timeframes: ["1H", "4H", "1D"],
    description:
      "Studies changes in trend direction through moving average crossovers.",
    methodology:
      "Compares faster and slower moving averages to identify possible momentum shifts.",
    status: "planned",
    indicators: ["Fast Moving Average", "Slow Moving Average"],
    objective: "Trend direction analysis",
  },
  {
    id: "rsi-reversal",
    name: "RSI Reversal",
    category: "Momentum",
    markets: ["Crypto", "Forex"],
    timeframes: ["15M", "1H", "4H"],
    description:
      "Examines momentum conditions that may indicate a possible reversal.",
    methodology:
      "Uses RSI readings with price action confirmation.",
    status: "planned",
    indicators: ["RSI", "Price Action"],
    objective: "Momentum reversal analysis",
  },
  {
    id: "macd-momentum",
    name: "MACD Momentum",
    category: "Momentum",
    markets: ["Crypto", "Forex"],
    timeframes: ["1H", "4H", "1D"],
    description:
      "Studies momentum changes and possible trend strength.",
    methodology:
      "Uses MACD line, signal line and histogram behaviour.",
    status: "planned",
    indicators: ["MACD Line", "Signal Line", "Histogram"],
    objective: "Momentum strength analysis",
  },
  {
    id: "bollinger-breakout",
    name: "Bollinger Breakout",
    category: "Volatility",
    markets: ["Crypto", "Forex"],
    timeframes: ["1H", "4H"],
    description:
      "Examines price movement around volatility bands for potential breakout conditions.",
    methodology:
      "Uses Bollinger Bands with price and volatility confirmation.",
    status: "planned",
    indicators: ["Bollinger Bands", "Price Structure", "Volatility"],
    objective: "Volatility breakout analysis",
  },
  {
    id: "atr-volatility",
    name: "ATR Volatility Analysis",
    category: "Risk Analysis",
    markets: ["Crypto", "Forex"],
    timeframes: ["1H", "4H", "1D"],
    description:
      "Measures market volatility to support stop-loss and risk analysis.",
    methodology:
      "Uses Average True Range to estimate recent price movement.",
    status: "planned",
    indicators: ["Average True Range (ATR)"],
    objective: "Volatility and risk measurement",
  },
];

const CATEGORIES = [
  "All Categories",
  "Trend Following",
  "Momentum",
  "Volatility",
  "Risk Analysis",
];

const MARKET_OPTIONS = ["All Markets", "Crypto", "Forex"];
const STATUS_OPTIONS = ["All Statuses", "Experimental", "Planned"];

function StatusBadge({ status }: { status: StrategyStatus }) {
  const experimental = status === "experimental";

  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider ${
        experimental
          ? "border-amber-400/20 bg-amber-400/10 text-amber-300"
          : "border-slate-500/20 bg-slate-500/10 text-slate-400"
      }`}
    >
      <span
        className={`h-1.5 w-1.5 rounded-full ${
          experimental ? "bg-amber-400" : "bg-slate-400"
        }`}
      />
      {experimental ? "Experimental" : "Planned"}
    </span>
  );
}

function StrategyCard({ strategy }: { strategy: Strategy }) {
  return (
    <article className="group flex h-full flex-col overflow-hidden rounded-2xl border border-white/[0.08] bg-[#111827] transition duration-300 hover:-translate-y-1 hover:border-emerald-400/30 hover:shadow-xl hover:shadow-emerald-950/20">
      <div className="border-b border-white/[0.06] p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <span className="text-[10px] font-bold uppercase tracking-[0.18em] text-emerald-400">
            {strategy.category}
          </span>
          <StatusBadge status={strategy.status} />
        </div>

        <h3 className="mt-5 text-xl font-extrabold tracking-tight text-white transition group-hover:text-emerald-300">
          {strategy.name}
        </h3>

        <p className="mt-3 min-h-[48px] text-sm leading-6 text-slate-400">
          {strategy.description}
        </p>

        <div className="mt-5 flex flex-wrap gap-2">
          {strategy.markets.map((market) => (
            <span
              key={market}
              className="rounded-lg border border-white/[0.08] bg-white/[0.03] px-3 py-1.5 text-xs font-medium text-slate-300"
            >
              {market}
            </span>
          ))}
          {strategy.timeframes.map((timeframe) => (
            <span
              key={timeframe}
              className="rounded-lg border border-emerald-400/10 bg-emerald-400/[0.06] px-3 py-1.5 text-xs font-semibold text-emerald-300"
            >
              {timeframe}
            </span>
          ))}
        </div>
      </div>

      <div className="flex flex-1 flex-col p-5 sm:p-6">
        <div>
          <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-slate-500">
            Methodology
          </p>
          <p className="mt-2 text-sm leading-6 text-slate-300">
            {strategy.methodology}
          </p>
        </div>

        <div className="mt-5">
          <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-slate-500">
            Analysis Components
          </p>
          <div className="mt-3 flex flex-wrap gap-2">
            {strategy.indicators.map((indicator) => (
              <span
                key={indicator}
                className="rounded-md bg-[#080b14] px-2.5 py-1.5 text-[11px] text-slate-400"
              >
                {indicator}
              </span>
            ))}
          </div>
        </div>

        <div className="mt-5 rounded-xl border border-white/[0.06] bg-[#080b14]/70 p-3">
          <p className="text-[10px] uppercase tracking-wider text-slate-500">
            Research Objective
          </p>
          <p className="mt-1 text-xs font-semibold text-slate-300">
            {strategy.objective}
          </p>
        </div>

        <div className="mt-auto pt-6">
          <Link
            href="/strategy-details"
            className="flex w-full items-center justify-center gap-2 rounded-xl border border-emerald-400/20 bg-emerald-400/[0.07] px-4 py-3 text-xs font-bold text-emerald-300 transition hover:border-emerald-400/50 hover:bg-emerald-400/15"
          >
            Explore Strategy Details
            <span aria-hidden="true">→</span>
          </Link>
        </div>
      </div>
    </article>
  );
}

export default function StrategyLibrary() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All Categories");
  const [market, setMarket] = useState("All Markets");
  const [status, setStatus] = useState("All Statuses");
  const [sortOrder, setSortOrder] = useState("default");

  const filteredStrategies = useMemo(() => {
    let results = STRATEGIES.filter((strategy) => {
      const query = search.trim().toLowerCase();

      const matchesSearch =
        !query ||
        strategy.name.toLowerCase().includes(query) ||
        strategy.category.toLowerCase().includes(query) ||
        strategy.description.toLowerCase().includes(query) ||
        strategy.methodology.toLowerCase().includes(query) ||
        strategy.indicators.some((item) =>
          item.toLowerCase().includes(query)
        );

      const matchesCategory =
        category === "All Categories" ||
        strategy.category === category;

      const matchesMarket =
        market === "All Markets" ||
        strategy.markets.includes(market);

      const matchesStatus =
        status === "All Statuses" ||
        strategy.status.toLowerCase() === status.toLowerCase();

      return (
        matchesSearch &&
        matchesCategory &&
        matchesMarket &&
        matchesStatus
      );
    });

    if (sortOrder === "alphabetical") {
      results = [...results].sort((a, b) =>
        a.name.localeCompare(b.name)
      );
    }

    if (sortOrder === "category") {
      results = [...results].sort((a, b) =>
        a.category.localeCompare(b.category)
      );
    }

    return results;
  }, [search, category, market, status, sortOrder]);

  const experimentalCount = STRATEGIES.filter(
    (strategy) => strategy.status === "experimental"
  ).length;

  const plannedCount = STRATEGIES.filter(
    (strategy) => strategy.status === "planned"
  ).length;

  const resetFilters = () => {
    setSearch("");
    setCategory("All Categories");
    setMarket("All Markets");
    setStatus("All Statuses");
    setSortOrder("default");
  };

  return (
    <section className="mx-auto w-full max-w-7xl px-4 py-10 sm:px-6 lg:px-8 lg:py-14">
      <div className="relative overflow-hidden rounded-3xl border border-white/[0.08] bg-gradient-to-br from-[#111827] via-[#101827] to-[#0b1420] p-6 sm:p-8 lg:p-10">
        <div className="pointer-events-none absolute -right-20 -top-24 h-72 w-72 rounded-full bg-emerald-400/[0.07] blur-3xl" />

        <div className="relative">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-emerald-300">
              UTIS Intelligence Engine
            </span>
            <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
              Research Catalogue
            </span>
          </div>

          <div className="mt-6 grid gap-8 lg:grid-cols-[1fr_auto] lg:items-end">
            <div>
              <h1 className="max-w-3xl text-3xl font-black tracking-tight text-white sm:text-4xl lg:text-5xl">
                Strategy
                <span className="text-emerald-400"> Library</span>
              </h1>

              <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
                Explore the analytical frameworks behind UTIS.
                Compare strategy methodologies, supported markets,
                timeframes and implementation status in one
                research workspace.
              </p>
            </div>

            <div className="rounded-2xl border border-white/[0.08] bg-black/20 p-4 lg:min-w-[190px]">
              <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                Catalogue Size
              </p>
              <p className="mt-2 text-4xl font-black tabular-nums text-white">
                {STRATEGIES.length.toString().padStart(2, "0")}
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Listed strategy frameworks
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="mt-6 grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-white/[0.08] bg-[#111827] p-5">
          <p className="text-xs font-medium text-slate-500">
            Total Strategies
          </p>
          <p className="mt-3 text-3xl font-extrabold text-white">
            {STRATEGIES.length}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Available in the catalogue
          </p>
        </div>

        <div className="rounded-2xl border border-amber-400/15 bg-[#111827] p-5">
          <p className="text-xs font-medium text-slate-500">
            Experimental
          </p>
          <p className="mt-3 text-3xl font-extrabold text-amber-300">
            {experimentalCount}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Requires further validation
          </p>
        </div>

        <div className="rounded-2xl border border-white/[0.08] bg-[#111827] p-5">
          <p className="text-xs font-medium text-slate-500">
            Planned
          </p>
          <p className="mt-3 text-3xl font-extrabold text-slate-300">
            {plannedCount}
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Not yet implemented
          </p>
        </div>
      </div>

      <div className="mt-10">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-emerald-400">
              Research Workspace
            </p>
            <h2 className="mt-2 text-2xl font-extrabold text-white">
              Explore Strategies
            </h2>
            <p className="mt-2 text-sm text-slate-500">
              Search, filter and compare the available frameworks.
            </p>
          </div>

          <p className="text-xs font-semibold text-slate-400">
            Showing{" "}
            <span className="text-emerald-300">
              {filteredStrategies.length}
            </span>{" "}
            of {STRATEGIES.length} strategies
          </p>
        </div>

        <div className="mt-6 rounded-2xl border border-white/[0.08] bg-[#111827] p-4 sm:p-5">
          <div className="grid gap-4 lg:grid-cols-2">
            <div>
              <label
                htmlFor="strategy-search"
                className="mb-2 block text-xs font-semibold text-slate-400"
              >
                Search Strategies
              </label>
              <input
                id="strategy-search"
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search name, indicator or methodology..."
                className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-emerald-400/50"
              />
            </div>

            <div>
              <label
                htmlFor="strategy-category"
                className="mb-2 block text-xs font-semibold text-slate-400"
              >
                Strategy Category
              </label>
              <select
                id="strategy-category"
                value={category}
                onChange={(event) => setCategory(event.target.value)}
                className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-slate-200 outline-none focus:border-emerald-400/50"
              >
                {CATEGORIES.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="strategy-market"
                className="mb-2 block text-xs font-semibold text-slate-400"
              >
                Market
              </label>
              <select
                id="strategy-market"
                value={market}
                onChange={(event) => setMarket(event.target.value)}
                className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-slate-200 outline-none focus:border-emerald-400/50"
              >
                {MARKET_OPTIONS.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                htmlFor="strategy-status"
                className="mb-2 block text-xs font-semibold text-slate-400"
              >
                Implementation Status
              </label>
              <select
                id="strategy-status"
                value={status}
                onChange={(event) => setStatus(event.target.value)}
                className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-slate-200 outline-none focus:border-emerald-400/50"
              >
                {STATUS_OPTIONS.map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.06] pt-4">
            <div className="flex items-center gap-2">
              <label
                htmlFor="strategy-sort"
                className="text-xs text-slate-500"
              >
                Sort by
              </label>
              <select
                id="strategy-sort"
                value={sortOrder}
                onChange={(event) => setSortOrder(event.target.value)}
                className="rounded-lg border border-white/10 bg-[#080b14] px-3 py-2 text-xs text-slate-300 outline-none focus:border-emerald-400/50"
              >
                <option value="default">Default</option>
                <option value="alphabetical">Alphabetical</option>
                <option value="category">Category</option>
              </select>
            </div>

            <button
              type="button"
              onClick={resetFilters}
              className="rounded-lg border border-white/10 px-4 py-2 text-xs font-semibold text-slate-400 transition hover:border-emerald-400/30 hover:text-emerald-300"
            >
              Reset Filters
            </button>
          </div>
        </div>
      </div>

      {filteredStrategies.length > 0 ? (
        <div className="mt-6 grid gap-5 md:grid-cols-2 xl:grid-cols-3">
          {filteredStrategies.map((strategy) => (
            <StrategyCard key={strategy.id} strategy={strategy} />
          ))}
        </div>
      ) : (
        <div className="mt-6 rounded-2xl border border-dashed border-white/15 bg-[#111827] px-6 py-14 text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-white/[0.05] text-xl text-slate-400">
            ⌕
          </div>
          <h3 className="mt-4 text-lg font-bold text-white">
            No Matching Strategies
          </h3>
          <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-slate-500">
            No strategies match the current search and filter
            settings. Adjust your filters or reset the search.
          </p>
          <button
            type="button"
            onClick={resetFilters}
            className="mt-5 rounded-xl bg-emerald-400 px-5 py-3 text-xs font-bold text-[#080b14] transition hover:bg-emerald-300"
          >
            Clear All Filters
          </button>
        </div>
      )}

      <div className="mt-10 rounded-2xl border border-amber-400/15 bg-amber-400/[0.04] p-5 sm:p-6">
        <div className="flex items-start gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-amber-400/10 text-amber-300">
            !
          </div>
          <div>
            <h3 className="text-sm font-bold text-amber-300">
              Strategy Validation and Risk Notice
            </h3>
            <p className="mt-2 text-xs leading-6 text-slate-400">
              A strategy appearing in this library does not mean
              it is fully implemented, profitable or approved for
              live trading. Planned strategies are descriptions
              only. Experimental strategies require further
              backtesting, out-of-sample validation and paper
              trading before production use. UTIS is an analytical
              research platform and does not execute trades.
            </p>
          </div>
        </div>
      </div>
      <div className="mt-8 flex flex-wrap gap-3">
        <Link
          href="/strategy-details"
          className="rounded-xl bg-emerald-400 px-5 py-3 text-xs font-bold text-[#080b14] transition hover:bg-emerald-300"
        >
          Strategy Details →
        </Link>
        <Link
          href="/backtesting"
          className="rounded-xl border border-white/10 px-5 py-3 text-xs font-semibold text-slate-300 transition hover:border-emerald-400/30 hover:text-emerald-300"
        >
          Open Backtesting Lab
        </Link>
      </div>
    </section>
  );
}
