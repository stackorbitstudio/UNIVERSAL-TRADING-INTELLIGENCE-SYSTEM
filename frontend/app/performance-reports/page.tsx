
"use client";

import { useMemo, useState } from "react";
import Link from "next/link";

type MarketFilter = "ALL" | "CRYPTO" | "FOREX";

type ReportRecord = {
  id: string;
  strategy: string;
  market: "CRYPTO" | "FOREX";
  symbol: string;
  period: string;
  status: string;
};

const STRATEGIES = [
  {
    id: "trend-pullback",
    name: "Trend Pullback",
    category: "Trend Following",
    status: "Experimental",
    markets: ["CRYPTO"],
  },
  {
    id: "moving-average-crossover",
    name: "Moving Average Crossover",
    category: "Trend Following",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
  {
    id: "rsi-reversal",
    name: "RSI Reversal",
    category: "Momentum",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
  {
    id: "macd-momentum",
    name: "MACD Momentum",
    category: "Momentum",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
  {
    id: "bollinger-breakout",
    name: "Bollinger Breakout",
    category: "Volatility",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
  {
    id: "atr-volatility",
    name: "ATR Volatility Analysis",
    category: "Risk Analysis",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
];

const METRICS = [
  {
    label: "Total Return",
    description: "Net portfolio performance",
  },
  {
    label: "Win Rate",
    description: "Winning trades percentage",
  },
  {
    label: "Profit Factor",
    description: "Gross profit divided by gross loss",
  },
  {
    label: "Max Drawdown",
    description: "Largest peak-to-trough decline",
  },
  {
    label: "Total Trades",
    description: "Number of completed trades",
  },
  {
    label: "Expectancy",
    description: "Average expected result per trade",
  },
];

const REPORTS: ReportRecord[] = [];

const inputClass =
  "w-full rounded-lg border border-white/10 bg-[#111827] px-3 py-3 text-sm text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-400/50 focus:ring-2 focus:ring-cyan-400/10";

const labelClass =
  "mb-2 block text-xs font-semibold text-slate-400";

export default function PerformanceReportsPage() {
  const [market, setMarket] = useState<MarketFilter>("ALL");
  const [strategy, setStrategy] = useState("ALL");
  const [search, setSearch] = useState("");
  const [period, setPeriod] = useState("ALL");
  const [showFilters, setShowFilters] = useState(false);

  const filteredReports = useMemo(() => {
    return REPORTS.filter((report) => {
      const matchesMarket =
        market === "ALL" || report.market === market;

      const matchesStrategy =
        strategy === "ALL" || report.strategy === strategy;

      const matchesPeriod =
        period === "ALL" || report.period === period;

      const matchesSearch =
        `${report.strategy} ${report.symbol} ${report.id}`
          .toLowerCase()
          .includes(search.toLowerCase().trim());

      return (
        matchesMarket &&
        matchesStrategy &&
        matchesPeriod &&
        matchesSearch
      );
    });
  }, [market, strategy, period, search]);

  function resetFilters() {
    setMarket("ALL");
    setStrategy("ALL");
    setPeriod("ALL");
    setSearch("");
  }

  return (
    <main className="min-h-screen bg-[#080b14] px-4 py-8 text-white sm:px-6 lg:px-8">
      <div className="mx-auto w-full max-w-7xl">

        {/* HERO */}
        <section className="relative overflow-hidden rounded-3xl border border-violet-400/15 bg-gradient-to-br from-[#211b48] via-[#111827] to-[#0b1220] p-6 shadow-2xl shadow-violet-950/20 sm:p-10">
          <div className="pointer-events-none absolute -right-20 -top-20 h-80 w-80 rounded-full bg-violet-500/15 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-24 left-1/3 h-64 w-64 rounded-full bg-cyan-400/10 blur-3xl" />

          <div className="relative">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full border border-violet-400/25 bg-violet-400/10 px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-violet-300">
                Intelligence & Research
              </span>

              <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-amber-300">
                Report Integration Pending
              </span>
            </div>

            <h1 className="mt-5 text-3xl font-black tracking-tight sm:text-5xl">
              Performance{" "}
              <span className="text-cyan-300">Reports</span>
            </h1>

            <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-400 sm:text-base">
              Evaluate strategy performance through structured
              reporting, trading statistics, drawdown analysis
              and comparative research across crypto and forex
              markets.
            </p>

            <div className="mt-7 flex flex-wrap gap-3">
              <Link
                href="/backtesting"
                className="rounded-xl bg-gradient-to-r from-violet-500 to-blue-500 px-5 py-3 text-sm font-bold text-white shadow-lg shadow-violet-950/30 transition hover:brightness-110"
              >
                Open Backtesting Lab
              </Link>

              <Link
                href="/strategies"
                className="rounded-xl border border-violet-400/25 bg-violet-400/10 px-5 py-3 text-sm font-semibold text-violet-200 transition hover:border-violet-300/50 hover:bg-violet-400/15"
              >
                Explore Strategies
              </Link>
            </div>
          </div>
        </section>

        {/* SUMMARY */}
        <section className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <article className="rounded-2xl border border-white/10 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Verified Reports
            </p>
            <p className="mt-3 text-3xl font-black text-cyan-300">
              {REPORTS.length}
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Connected report records
            </p>
          </article>

          <article className="rounded-2xl border border-white/10 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Strategy Catalogue
            </p>
            <p className="mt-3 text-3xl font-black text-violet-300">
              {STRATEGIES.length}
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Listed research strategies
            </p>
          </article>

          <article className="rounded-2xl border border-white/10 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Supported Markets
            </p>
            <p className="mt-3 text-3xl font-black text-cyan-300">
              02
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Crypto and Forex
            </p>
          </article>

          <article className="rounded-2xl border border-amber-400/20 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Reporting Engine
            </p>
            <p className="mt-3 text-lg font-black text-amber-300">
              Pending
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Backend integration required
            </p>
          </article>
        </section>

        {/* PERFORMANCE METRICS */}
        <section className="mt-8">
          <div className="mb-5">
            <p className="text-xs font-bold uppercase tracking-widest text-cyan-300">
              Performance Overview
            </p>

            <h2 className="mt-2 text-2xl font-black">
              Key Performance Indicators
            </h2>

            <p className="mt-2 text-sm leading-6 text-slate-500">
              Metrics will populate from verified backtesting
              and historical report records.
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {METRICS.map((metric) => (
              <article
                key={metric.label}
                className="rounded-2xl border border-white/10 bg-[#111827] p-5 transition hover:border-cyan-400/30"
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-sm font-semibold text-slate-300">
                      {metric.label}
                    </p>

                    <p className="mt-2 text-xs leading-5 text-slate-500">
                      {metric.description}
                    </p>
                  </div>

                  <span className="rounded-lg border border-amber-400/15 bg-amber-400/5 px-2 py-1 text-[10px] font-bold uppercase text-amber-300">
                    Pending
                  </span>
                </div>

                <p className="mt-5 text-3xl font-black text-slate-400">
                  —
                </p>

                <p className="mt-2 text-[11px] text-slate-600">
                  No verified data available
                </p>
              </article>
            ))}
          </div>
        </section>

        {/* STRATEGY COMPARISON */}
        <section className="mt-8 rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-7">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-widest text-cyan-300">
                Strategy Research
              </p>

              <h2 className="mt-2 text-2xl font-black">
                Strategy Comparison
              </h2>

              <p className="mt-2 text-sm leading-6 text-slate-500">
                Compare strategies using consistent, validated
                performance measurements.
              </p>
            </div>

            <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-2 text-xs font-bold text-amber-300">
              Data Pending
            </span>
          </div>

          <div className="mt-6 overflow-x-auto">
            <table className="w-full min-w-[650px] text-left text-sm">
              <thead>
                <tr className="border-b border-white/10 text-xs uppercase tracking-wider text-slate-500">
                  <th className="px-4 py-4 font-semibold">Strategy</th>
                  <th className="px-4 py-4 font-semibold">Category</th>
                  <th className="px-4 py-4 font-semibold">Markets</th>
                  <th className="px-4 py-4 font-semibold">Status</th>
                  <th className="px-4 py-4 font-semibold">Verified Results</th>
                </tr>
              </thead>

              <tbody>
                {STRATEGIES.map((item) => (
                  <tr
                    key={item.id}
                    className="border-b border-white/5 last:border-0"
                  >
                    <td className="px-4 py-4 font-semibold text-white">
                      {item.name}
                    </td>

                    <td className="px-4 py-4 text-slate-400">
                      {item.category}
                    </td>

                    <td className="px-4 py-4 text-slate-400">
                      {item.markets.join(" / ")}
                    </td>

                    <td className="px-4 py-4">
                      <span
                        className={`rounded-full px-3 py-1 text-[10px] font-bold ${
                          item.status === "Experimental"
                            ? "bg-amber-400/10 text-amber-300"
                            : "bg-slate-400/10 text-slate-400"
                        }`}
                      >
                        {item.status}
                      </span>
                    </td>

                    <td className="px-4 py-4 text-slate-500">
                      Not available
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* RISK AND PERFORMANCE BREAKDOWN */}
        <section className="mt-8 grid gap-6 lg:grid-cols-2">
          <article className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-7">
            <p className="text-xs font-bold uppercase tracking-widest text-cyan-300">
              Risk Measurement
            </p>

            <h2 className="mt-2 text-xl font-black">
              Drawdown Analysis
            </h2>

            <p className="mt-2 text-sm leading-6 text-slate-500">
              Monitor equity declines, recovery periods and
              historical risk exposure.
            </p>

            <div className="mt-6 flex min-h-48 flex-col items-center justify-center rounded-xl border border-dashed border-violet-400/20 bg-[#0b1220] p-6 text-center">
              <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-violet-400/15 bg-violet-400/10 text-2xl text-cyan-300">
                ◇
              </div>

              <p className="mt-4 text-sm font-bold text-slate-300">
                Drawdown Chart Unavailable
              </p>

              <p className="mt-2 max-w-sm text-xs leading-5 text-slate-500">
                Verified equity-curve and drawdown history
                will appear after report data integration.
              </p>
            </div>
          </article>

          <article className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-7">
            <p className="text-xs font-bold uppercase tracking-widest text-cyan-300">
              Portfolio Research
            </p>

            <h2 className="mt-2 text-xl font-black">
              Performance Breakdown
            </h2>

            <p className="mt-2 text-sm leading-6 text-slate-500">
              Review returns and risk statistics across
              instruments, markets and strategy categories.
            </p>

            <div className="mt-6 space-y-3">
              {[
                "Market-wise performance",
                "Strategy-wise performance",
                "Monthly return distribution",
                "Risk-adjusted performance",
                "Trade outcome distribution",
              ].map((item) => (
                <div
                  key={item}
                  className="flex items-center justify-between gap-3 rounded-xl border border-white/5 bg-[#0b1220] p-4"
                >
                  <span className="text-sm font-medium text-slate-300">
                    {item}
                  </span>

                  <span className="rounded-md border border-amber-400/10 bg-amber-400/5 px-2 py-1 text-[10px] font-bold text-amber-300">
                    Pending
                  </span>
                </div>
              ))}
            </div>
          </article>
        </section>

        {/* REPORT ARCHIVE */}
        <section className="mt-8 rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-7">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-widest text-cyan-300">
                Historical Records
              </p>

              <h2 className="mt-2 text-2xl font-black">
                Report Archive
              </h2>

              <p className="mt-2 text-sm text-slate-500">
                Search and review available performance reports.
              </p>
            </div>

            <button
              type="button"
              onClick={() => setShowFilters((value) => !value)}
              className="rounded-xl border border-violet-400/20 bg-violet-400/10 px-4 py-3 text-sm font-semibold text-violet-200 transition hover:border-violet-300/40 hover:bg-violet-400/15"
              aria-expanded={showFilters}
            >
              {showFilters ? "Hide Filters" : "Show Filters"}
            </button>
          </div>

          {showFilters && (
            <div className="mt-6 grid gap-4 rounded-xl border border-white/10 bg-[#0b1220] p-4 sm:grid-cols-2 lg:grid-cols-4">
              <div>
                <label htmlFor="report-search" className={labelClass}>
                  Search Reports
                </label>

                <input
                  id="report-search"
                  type="search"
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                  placeholder="Strategy, asset or ID"
                  className={inputClass}
                />
              </div>

              <div>
                <label htmlFor="market-filter" className={labelClass}>
                  Market
                </label>

                <select
                  id="market-filter"
                  value={market}
                  onChange={(event) =>
                    setMarket(event.target.value as MarketFilter)
                  }
                  className={inputClass}
                >
                  <option value="ALL">All Markets</option>
                  <option value="CRYPTO">Crypto</option>
                  <option value="FOREX">Forex</option>
                </select>
              </div>

              <div>
                <label htmlFor="strategy-filter" className={labelClass}>
                  Strategy
                </label>

                <select
                  id="strategy-filter"
                  value={strategy}
                  onChange={(event) => setStrategy(event.target.value)}
                  className={inputClass}
                >
                  <option value="ALL">All Strategies</option>

                  {STRATEGIES.map((item) => (
                    <option key={item.id} value={item.name}>
                      {item.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label htmlFor="period-filter" className={labelClass}>
                  Report Period
                </label>

                <select
                  id="period-filter"
                  value={period}
                  onChange={(event) => setPeriod(event.target.value)}
                  className={inputClass}
                >
                  <option value="ALL">All Periods</option>
                  <option value="7D">Last 7 Days</option>
                  <option value="30D">Last 30 Days</option>
                  <option value="90D">Last 90 Days</option>
                  <option value="1Y">Last Year</option>
                </select>
              </div>

              <div className="sm:col-span-2 lg:col-span-4">
                <button
                  type="button"
                  onClick={resetFilters}
                  className="rounded-lg border border-white/10 px-4 py-2 text-xs font-semibold text-slate-300 transition hover:border-cyan-400/30 hover:bg-white/5"
                >
                  Reset Filters
                </button>
              </div>
            </div>
          )}

          <div className="mt-6 overflow-x-auto">
            <table className="w-full min-w-[650px] text-left text-sm">
              <thead>
                <tr className="border-b border-white/10 text-xs uppercase tracking-wider text-slate-500">
                  <th className="px-4 py-4 font-semibold">Report ID</th>
                  <th className="px-4 py-4 font-semibold">Strategy</th>
                  <th className="px-4 py-4 font-semibold">Market</th>
                  <th className="px-4 py-4 font-semibold">Instrument</th>
                  <th className="px-4 py-4 font-semibold">Period</th>
                  <th className="px-4 py-4 font-semibold">Status</th>
                </tr>
              </thead>

              <tbody>
                {filteredReports.length > 0 ? (
                  filteredReports.map((report) => (
                    <tr
                      key={report.id}
                      className="border-b border-white/5 last:border-0"
                    >
                      <td className="px-4 py-4 text-slate-400">
                        {report.id}
                      </td>

                      <td className="px-4 py-4 font-semibold text-white">
                        {report.strategy}
                      </td>

                      <td className="px-4 py-4 text-slate-400">
                        {report.market}
                      </td>

                      <td className="px-4 py-4 text-slate-400">
                        {report.symbol}
                      </td>

                      <td className="px-4 py-4 text-slate-400">
                        {report.period}
                      </td>

                      <td className="px-4 py-4 text-slate-400">
                        {report.status}
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={6} className="px-4 py-12 text-center">
                      <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl border border-violet-400/15 bg-violet-400/10 text-xl text-cyan-300">
                        ◇
                      </div>

                      <p className="mt-4 text-sm font-bold text-slate-300">
                        No Performance Reports Available
                      </p>

                      <p className="mx-auto mt-2 max-w-md text-xs leading-6 text-slate-500">
                        No verified report records are connected yet.
                        Reports will appear here when the backtesting
                        and reporting services are integrated.
                      </p>
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
        {/* DATA INTEGRITY NOTICE */}
        <section className="mt-8 rounded-2xl border border-amber-400/20 bg-amber-400/5 p-5 sm:p-6">
          <div className="flex items-start gap-3">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-amber-400/10 text-lg text-amber-300">
              !
            </span>

            <div>
              <h3 className="text-sm font-bold text-amber-300">
                Data Integrity & Performance Disclaimer
              </h3>
              <p className="mt-2 text-xs leading-6 text-slate-400">
                This page is a reporting interface, not proof of
                trading performance. No simulated or live returns,
                win rates, profit factors or drawdown figures are
                being presented as verified results. Performance
                reporting requires connected historical data,
                completed backtests, validated calculations and
                persisted report records. Past performance does
                not guarantee future results.
              </p>
            </div>
          </div>
        </section>
        {/* FOOTER */}
        <footer className="mt-8 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-6 text-xs text-slate-600">
          <span>UTIS Performance Intelligence</span>

          <span>
            Research interface · Report data integration pending
          </span>
        </footer>
      </div>
    </main>
  );
}
