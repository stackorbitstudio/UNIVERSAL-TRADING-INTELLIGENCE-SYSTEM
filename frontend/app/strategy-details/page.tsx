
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
  considerations: string[];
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
    considerations: [
      "Trend direction is assessed using moving averages.",
      "Price structure is reviewed for pullback confirmation.",
      "RSI is used as an additional momentum condition.",
      "The strategy requires further validation before production use.",
    ],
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
    considerations: [
      "Moving average periods require configuration.",
      "Crossover conditions need implementation and testing.",
      "Sideways market behaviour should be evaluated.",
    ],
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
    considerations: [
      "RSI thresholds require validation.",
      "Price action confirmation rules must be defined.",
      "False reversal conditions should be measured during testing.",
    ],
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
    indicators: ["MACD Line", "Signal Line", "MACD Histogram"],
    considerations: [
      "MACD parameters require configuration.",
      "Momentum confirmation rules need implementation.",
      "Signal behaviour should be tested across market conditions.",
    ],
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
    considerations: [
      "Band parameters require configuration.",
      "Breakout confirmation rules need implementation.",
      "False breakouts should be evaluated during backtesting.",
    ],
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
    considerations: [
      "ATR period and calculation settings require configuration.",
      "Volatility measurements are not guaranteed risk limits.",
      "Risk rules require separate testing and validation.",
    ],
  },
];

function StatusBadge({ status }: { status: StrategyStatus }) {
  const experimental = status === "experimental";

  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border px-3 py-2 text-xs font-bold ${
        experimental
          ? "border-amber-400/20 bg-amber-400/10 text-amber-300"
          : "border-slate-400/20 bg-slate-400/10 text-slate-300"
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

export default function StrategyDetailsPage() {
  const [selectedId, setSelectedId] = useState("trend-pullback");

  const [activeTab, setActiveTab] = useState<
    "overview" | "methodology" | "validation"
  >("overview");

  const strategy = useMemo(
    () =>
      STRATEGIES.find((item) => item.id === selectedId) ??
      STRATEGIES[0],
    [selectedId]
  );

  const experimentalCount = STRATEGIES.filter(
    (item) => item.status === "experimental"
  ).length;

  const plannedCount = STRATEGIES.filter(
    (item) => item.status === "planned"
  ).length;

  const isExperimental = strategy.status === "experimental";

  return (
    <main className="mx-auto min-h-screen w-full max-w-7xl px-4 py-8 text-white sm:px-6 lg:px-8">
      <section className="relative overflow-hidden rounded-3xl border border-white/[0.08] bg-gradient-to-br from-[#171b3a] via-[#111827] to-[#0b1420] p-6 sm:p-9">
        <div className="pointer-events-none absolute -right-16 -top-20 h-72 w-72 rounded-full bg-blue-500/[0.12] blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 left-1/3 h-64 w-64 rounded-full bg-cyan-500/[0.07] blur-3xl" />

        <div className="relative">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full border border-cyan-400/20 bg-cyan-400/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-cyan-300">
              Strategy Intelligence
            </span>

            <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-amber-300">
              Validation Required
            </span>
          </div>

          <h1 className="mt-5 text-3xl font-black tracking-tight sm:text-5xl">
            Strategy <span className="text-cyan-400">Details</span>
          </h1>

          <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
            Explore strategy methodology, supported markets, timeframes,
            indicator requirements and validation status across the UTIS
            strategy catalogue.
          </p>

          <div className="mt-7 flex flex-wrap gap-3">
            <Link
              href="/strategies"
              className="rounded-xl border border-white/10 bg-white/[0.04] px-5 py-3 text-sm font-semibold text-slate-200 transition hover:border-cyan-400/30 hover:bg-white/[0.08] hover:text-cyan-300"
            >
              Strategy Library
            </Link>

            <Link
              href="/backtesting"
              className="rounded-xl bg-cyan-400 px-5 py-3 text-sm font-bold text-[#080b14] transition hover:bg-cyan-300"
            >
              Open Backtesting Lab
            </Link>
          </div>
        </div>
      </section>

      <section className="mt-6 grid gap-4 sm:grid-cols-3">
        <article className="rounded-2xl border border-white/[0.08] bg-[#111827] p-5">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Listed Strategies
          </p>
          <p className="mt-3 text-3xl font-black text-white">
            {STRATEGIES.length}
          </p>
          <p className="mt-2 text-xs text-slate-500">
            Current strategy catalogue
          </p>
        </article>

        <article className="rounded-2xl border border-amber-400/15 bg-[#111827] p-5">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Experimental
          </p>
          <p className="mt-3 text-3xl font-black text-amber-300">
            {experimentalCount}
          </p>
          <p className="mt-2 text-xs text-slate-500">
            Requires further validation
          </p>
        </article>

        <article className="rounded-2xl border border-white/[0.08] bg-[#111827] p-5">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Planned
          </p>
          <p className="mt-3 text-3xl font-black text-slate-300">
            {plannedCount}
          </p>
          <p className="mt-2 text-xs text-slate-500">
            Implementation pending
          </p>
        </article>
      </section>

      <section className="mt-8 grid gap-6 lg:grid-cols-[300px_minmax(0,1fr)]">
        <aside className="h-fit rounded-2xl border border-white/[0.08] bg-[#111827] p-5">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-cyan-400">
              Catalogue
            </p>

            <h2 className="mt-2 text-lg font-bold text-white">
              Select a strategy
            </h2>

            <p className="mt-2 text-xs leading-5 text-slate-500">
              Choose a strategy to inspect its available information.
            </p>
          </div>

          <div className="mt-5 space-y-2">
            {STRATEGIES.map((item) => {
              const selected = item.id === selectedId;

              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => {
                    setSelectedId(item.id);
                    setActiveTab("overview");
                  }}
                  aria-pressed={selected}
                  className={`w-full rounded-xl border p-4 text-left transition ${
                    selected
                      ? "border-cyan-400/40 bg-cyan-400/[0.08] shadow-lg shadow-blue-950/20"
                      : "border-white/[0.08] bg-white/[0.02] hover:border-blue-400/25 hover:bg-white/[0.05]"
                  }`}
                >
                  <span className="block text-sm font-bold text-white">
                    {item.name}
                  </span>

                  <span className="mt-1 block text-xs text-slate-500">
                    {item.category}
                  </span>

                  <span className="mt-3 block">
                    <StatusBadge status={item.status} />
                  </span>
                </button>
              );
            })}
          </div>
        </aside>

        <div className="min-w-0 space-y-6">
          <section className="rounded-2xl border border-white/[0.08] bg-[#111827] p-5 sm:p-7">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-xs font-bold uppercase tracking-wider text-cyan-400">
                  {strategy.category}
                </p>

                <h2 className="mt-3 text-2xl font-black text-white sm:text-3xl">
                  {strategy.name}
                </h2>
              </div>

              <StatusBadge status={strategy.status} />
            </div>

            <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-400">
              {strategy.description}
            </p>

            <div className="mt-6 grid gap-4 border-t border-white/[0.08] pt-5 sm:grid-cols-2">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Supported Markets
                </p>

                <div className="mt-3 flex flex-wrap gap-2">
                  {strategy.markets.map((market) => (
                    <span
                      key={market}
                      className="rounded-lg border border-white/[0.08] bg-white/[0.04] px-3 py-2 text-xs font-semibold text-slate-300"
                    >
                      {market}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Listed Timeframes
                </p>

                <div className="mt-3 flex flex-wrap gap-2">
                  {strategy.timeframes.map((timeframe) => (
                    <span
                      key={timeframe}
                      className="rounded-lg border border-cyan-400/15 bg-cyan-400/[0.07] px-3 py-2 text-xs font-semibold text-cyan-300"
                    >
                      {timeframe}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </section>

          <section className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#111827]">
            <div className="flex flex-wrap gap-2 border-b border-white/[0.08] p-3">
              {[
                { id: "overview", label: "Overview" },
                { id: "methodology", label: "Methodology" },
                { id: "validation", label: "Validation" },
              ].map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() =>
                    setActiveTab(
                      tab.id as
                        | "overview"
                        | "methodology"
                        | "validation"
                    )
                  }
                  aria-pressed={activeTab === tab.id}
                  className={`rounded-lg px-4 py-2.5 text-xs font-bold transition ${
                    activeTab === tab.id
                      ? "bg-cyan-400 text-[#080b14]"
                      : "text-slate-400 hover:bg-white/[0.05] hover:text-cyan-300"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            <div className="p-5 sm:p-7">
              {activeTab === "overview" && (
                <div>
                  <h3 className="text-lg font-bold text-white">
                    Strategy Overview
                  </h3>

                  <p className="mt-3 text-sm leading-7 text-slate-400">
                    {strategy.description}
                  </p>

                  <div className="mt-6">
                    <p className="text-xs font-bold uppercase tracking-wider text-slate-500">
                      Associated Indicators and Inputs
                    </p>

                    <div className="mt-3 flex flex-wrap gap-2">
                      {strategy.indicators.map((indicator) => (
                        <span
                          key={indicator}
                          className="rounded-lg border border-white/[0.08] bg-white/[0.04] px-3 py-2 text-xs text-slate-300"
                        >
                          {indicator}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {activeTab === "methodology" && (
                <div>
                  <h3 className="text-lg font-bold text-white">
                    Methodology
                  </h3>

                  <p className="mt-3 text-sm leading-7 text-slate-400">
                    {strategy.methodology}
                  </p>

                  <div className="mt-6 rounded-xl border border-white/[0.08] bg-white/[0.02] p-4">
                    <p className="text-xs font-bold uppercase tracking-wider text-slate-500">
                      Methodology Components
                    </p>

                    <ul className="mt-3 space-y-3">
                      {strategy.indicators.map((indicator) => (
                        <li
                          key={indicator}
                          className="flex items-center gap-3 text-sm text-slate-300"
                        >
                          <span className="h-2 w-2 rounded-full bg-cyan-400" />
                          {indicator}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}

              {activeTab === "validation" && (
                <div>
                  <h3 className="text-lg font-bold text-white">
                    Validation Status
                  </h3>

                  <p className="mt-3 text-sm leading-7 text-slate-400">
                    {isExperimental
                      ? "This strategy is marked experimental in the current strategy catalogue. Further testing and validation are required."
                      : "This strategy is listed as planned. Its implementation and validation have not been confirmed."}
                  </p>

                  <div className="mt-5 space-y-3">
                    {strategy.considerations.map((item, index) => (
                      <div
                        key={item}
                        className="flex gap-3 rounded-xl border border-white/[0.08] bg-white/[0.02] p-4"
                      >
                        <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-cyan-400/20 bg-cyan-400/[0.08] text-xs font-bold text-cyan-300">
                          {index + 1}
                        </span>

                        <p className="text-sm leading-6 text-slate-400">
                          {item}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </section>

          <section className="rounded-2xl border border-amber-400/20 bg-amber-400/[0.04] p-5">
            <h3 className="text-sm font-bold text-amber-300">
              Strategy Readiness Notice
            </h3>

            <p className="mt-3 text-xs leading-6 text-slate-400">
              A listed or experimental strategy is not automatically
              production-ready. No profitability, win rate or verified
              performance is claimed on this page. Strategies require
              implementation review, backtesting, out-of-sample testing
              and appropriate validation before production approval.
            </p>
          </section>
        </div>
      </section>

      <footer className="mt-8 border-t border-white/[0.08] py-6 text-center">
        <p className="text-xs leading-6 text-slate-500">
          UTIS is an analytical intelligence platform. Strategy
          information is provided for research and educational purposes
          and is not financial advice.
        </p>
      </footer>
    </main>
  );
}
