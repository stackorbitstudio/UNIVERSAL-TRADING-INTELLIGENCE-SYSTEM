
"use client";

import { useMemo, useState } from "react";
import Link from "next/link";

type DirectionFilter = "ALL" | "BUY" | "SELL" | "WAIT" | "NO_TRADE";

const FILTERS: { label: string; value: DirectionFilter }[] = [
  { label: "All signals", value: "ALL" },
  { label: "Buy", value: "BUY" },
  { label: "Sell", value: "SELL" },
  { label: "Wait", value: "WAIT" },
  { label: "No trade", value: "NO_TRADE" },
];

const HISTORY_COLUMNS = [
  "Instrument",
  "Direction",
  "Strategy",
  "Timeframe",
  "Generated",
  "Outcome",
];

const STATUS_DETAILS = [
  {
    title: "Generated",
    description: "A signal has been created by the UTIS analysis engine.",
    color: "text-cyan-300",
    background: "bg-cyan-400/10",
    border: "border-cyan-400/20",
  },
  {
    title: "Active",
    description: "A signal is currently within its validity period.",
    color: "text-violet-300",
    background: "bg-violet-400/10",
    border: "border-violet-400/20",
  },
  {
    title: "Closed",
    description: "A signal has reached a completed lifecycle state.",
    color: "text-slate-300",
    background: "bg-white/5",
    border: "border-white/10",
  },
  {
    title: "Expired",
    description: "A signal has passed its configured expiry time.",
    color: "text-amber-300",
    background: "bg-amber-400/10",
    border: "border-amber-400/20",
  },
];

const SUMMARY_CARDS = [
  {
    title: "Total Recorded",
    description: "Awaiting verified archive records",
    accent: "from-violet-500/20 to-transparent",
  },
  {
    title: "Active Signals",
    description: "Awaiting lifecycle data",
    accent: "from-cyan-500/20 to-transparent",
  },
  {
    title: "Closed Signals",
    description: "Awaiting verified outcomes",
    accent: "from-blue-500/20 to-transparent",
  },
  {
    title: "Expired Signals",
    description: "Awaiting expiry records",
    accent: "from-amber-500/20 to-transparent",
  },
];

export default function SignalHistoryPage() {
  const [search, setSearch] = useState("");
  const [direction, setDirection] = useState<DirectionFilter>("ALL");
  const [dateRange, setDateRange] = useState("all");
  const [showFilters, setShowFilters] = useState(false);

  const activeFilterCount = useMemo(() => {
    let count = 0;

    if (direction !== "ALL") count += 1;
    if (dateRange !== "all") count += 1;
    if (search.trim()) count += 1;

    return count;
  }, [direction, dateRange, search]);

  const resetFilters = () => {
    setSearch("");
    setDirection("ALL");
    setDateRange("all");
  };

  const selectedFilterLabel =
    FILTERS.find((item) => item.value === direction)?.label ??
    "All signals";

  return (
    <main className="relative min-h-screen overflow-hidden bg-[#050510] px-4 py-8 text-white sm:px-6 lg:px-10 lg:py-12">
      {/* BACKGROUND EFFECTS */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -left-40 top-20 h-96 w-96 rounded-full bg-violet-600/10 blur-[130px]" />
        <div className="absolute -right-40 top-96 h-96 w-96 rounded-full bg-cyan-500/10 blur-[130px]" />
      </div>

      <div className="relative z-10 mx-auto w-full max-w-[1600px]">

        {/* HERO */}
        <section className="relative mb-8 overflow-hidden rounded-3xl border border-violet-400/20 bg-gradient-to-br from-[#191637] via-[#101a37] to-[#082b3b] p-6 sm:p-9 lg:p-12">
          <div className="pointer-events-none absolute -right-20 -top-20 h-80 w-80 rounded-full bg-violet-500/15 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-32 right-1/4 h-72 w-72 rounded-full bg-cyan-400/10 blur-3xl" />

          <div className="relative z-10 max-w-4xl">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-cyan-300">
                Intelligence Archive
              </span>

              <span className="rounded-full border border-amber-300/20 bg-amber-300/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-amber-200">
                Integration Pending
              </span>
            </div>

            <h1 className="mt-6 text-4xl font-black tracking-tight sm:text-5xl lg:text-6xl">
              Signal
              <span className="block bg-gradient-to-r from-violet-300 via-blue-300 to-cyan-300 bg-clip-text text-transparent">
                History
              </span>
            </h1>

            <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
              Explore the historical lifecycle of UTIS trading signals.
              Review generated signals, lifecycle changes, strategy
              versions and recorded outcomes when verified archive
              data becomes available.
            </p>

            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                href="/signals"
                className="rounded-xl bg-gradient-to-r from-violet-500 to-blue-500 px-5 py-3 text-sm font-bold text-white shadow-lg shadow-violet-900/20 transition hover:brightness-110"
              >
                View Current Signals
              </Link>

              <Link
                href="/markets"
                className="rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:border-cyan-300/30 hover:bg-white/10"
              >
                Explore Markets
              </Link>
            </div>
          </div>
        </section>

        {/* SUMMARY CARDS */}
        <section className="mb-8 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {SUMMARY_CARDS.map((item) => (
            <article
              key={item.title}
              className="relative overflow-hidden rounded-2xl border border-white/10 bg-[#10152a] p-5"
            >
              <div
                className={`pointer-events-none absolute inset-0 bg-gradient-to-br ${item.accent}`}
              />

              <div className="relative">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  {item.title}
                </p>

                <p className="mt-4 text-3xl font-black text-slate-400">
                  —
                </p>

                <p className="mt-2 text-xs leading-5 text-slate-500">
                  {item.description}
                </p>
              </div>
            </article>
          ))}
        </section>

        {/* ARCHIVE CONNECTION */}
        <section className="mb-8 rounded-2xl border border-white/10 bg-[#10152a] p-5 sm:p-7">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
                Historical Data Service
              </p>

              <h2 className="mt-2 text-xl font-bold">
                Signal archive connection
              </h2>
            </div>

            <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-4 py-2 text-[10px] font-bold tracking-wider text-amber-300">
              NOT CONNECTED
            </span>
          </div>

          <p className="mt-4 max-w-4xl text-sm leading-7 text-slate-400">
            UTIS contains signal and signal-event model definitions,
            but a verified historical archive API has not yet been
            implemented. The current signal manager also uses
            process-local storage rather than a confirmed persistent
            history service. Historical records and performance
            outcomes will remain unavailable until database-backed
            archive integration is implemented and validated.
          </p>

          <div className="mt-6 grid gap-4 border-t border-white/10 pt-5 sm:grid-cols-3">
            <div>
              <p className="text-xs text-slate-500">
                Expected data source
              </p>
              <p className="mt-2 text-sm font-semibold text-slate-300">
                UTIS Signal Archive
              </p>
            </div>

            <div>
              <p className="text-xs text-slate-500">
                Record verification
              </p>
              <p className="mt-2 text-sm font-semibold text-amber-300">
                Pending
              </p>
            </div>

            <div>
              <p className="text-xs text-slate-500">
                Outcome tracking
              </p>
              <p className="mt-2 text-sm font-semibold text-amber-300">
                Pending
              </p>
            </div>
          </div>
        </section>

        {/* EXPLORER HEADING */}
        <section className="mb-5">
          <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
                Historical Explorer
              </p>

              <h2 className="mt-2 text-2xl font-extrabold sm:text-3xl">
                Signal records
              </h2>

              <p className="mt-2 text-sm text-slate-500">
                Search and configure the historical archive view.
              </p>
            </div>

            <button
              type="button"
              onClick={() => setShowFilters((current) => !current)}
              aria-expanded={showFilters}
              aria-controls="history-filters"
              className="rounded-xl border border-violet-400/20 bg-violet-400/10 px-4 py-3 text-sm font-semibold text-violet-200 transition hover:border-cyan-300/30 hover:bg-violet-400/15"
            >
              {showFilters ? "Hide filters" : "Advanced filters"}

              {activeFilterCount > 0 && (
                <span className="ml-2 rounded-full bg-cyan-300/15 px-2 py-1 text-xs text-cyan-300">
                  {activeFilterCount}
                </span>
              )}
            </button>
          </div>
        </section>

        {/* SEARCH AND FILTERS */}
        <section
          id="history-filters"
          className="mb-6 rounded-2xl border border-white/10 bg-[#10152a] p-5 sm:p-6"
        >
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <label
                htmlFor="history-search"
                className="mb-2 block text-xs font-semibold text-slate-400"
              >
                Search instrument or strategy
              </label>

              <input
                id="history-search"
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search BTC, ETH or strategy..."
                className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none placeholder:text-slate-600 transition focus:border-violet-400/60 focus:ring-2 focus:ring-violet-500/10"
              />
            </div>

            <div>
              <label
                htmlFor="history-direction"
                className="mb-2 block text-xs font-semibold text-slate-400"
              >
                Signal direction
              </label>

              <select
                id="history-direction"
                value={direction}
                onChange={(event) =>
                  setDirection(event.target.value as DirectionFilter)
                }
                className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none transition focus:border-violet-400/60"
              >
                {FILTERS.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {showFilters && (
            <div className="mt-5 grid gap-4 border-t border-white/10 pt-5 sm:grid-cols-2">
              <div>
                <label
                  htmlFor="history-date"
                  className="mb-2 block text-xs font-semibold text-slate-400"
                >
                  Date range
                </label>

                <select
                  id="history-date"
                  value={dateRange}
                  onChange={(event) => setDateRange(event.target.value)}
                  className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none transition focus:border-violet-400/60"
                >
                  <option value="all">All time</option>
                  <option value="24h">Last 24 hours</option>
                  <option value="7d">Last 7 days</option>
                  <option value="30d">Last 30 days</option>
                  <option value="90d">Last 90 days</option>
                </select>
              </div>

              <div className="flex items-end">
                <button
                  type="button"
                  onClick={resetFilters}
                  className="w-full rounded-xl border border-white/10 px-4 py-3 text-sm font-semibold text-slate-300 transition hover:border-cyan-300/30 hover:bg-white/5"
                >
                  Reset all filters
                </button>
              </div>
            </div>
          )}

          <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-4">
            <p className="text-xs text-slate-500">
              Current direction filter:{" "}
              <span className="font-semibold text-slate-300">
                {selectedFilterLabel}
              </span>
            </p>

            <p className="text-xs text-amber-300">
              Archive records: Not available
            </p>
          </div>
        </section>

        {/* HISTORY TABLE */}
        <section className="overflow-hidden rounded-2xl border border-white/10 bg-[#10152a]">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 p-5 sm:p-6">
            <div>
              <h2 className="font-bold text-white">
                Historical signal archive
              </h2>

              <p className="mt-1 text-xs text-slate-500">
                Verified historical records will appear here.
              </p>
            </div>

            <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-amber-300">
              Awaiting API
            </span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] border-collapse text-left">
              <thead className="bg-white/[0.03]">
                <tr>
                  {HISTORY_COLUMNS.map((column) => (
                    <th
                      key={column}
                      className="px-5 py-4 text-[10px] font-bold uppercase tracking-wider text-slate-500"
                    >
                      {column}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                <tr>
                  <td
                    colSpan={HISTORY_COLUMNS.length}
                    className="px-5 py-16"
                  >
                    <div className="mx-auto max-w-md text-center">
                      <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl border border-violet-400/20 bg-violet-400/10 text-2xl text-violet-300">
                        ◷
                      </div>

                      <h3 className="mt-5 text-base font-bold text-white">
                        No historical records available
                      </h3>

                      <p className="mt-2 text-sm leading-6 text-slate-500">
                        The signal history service has not been
                        connected. This archive will display verified
                        records after backend integration is completed.
                      </p>

                      <Link
                        href="/signals"
                        className="mt-5 inline-flex rounded-xl border border-violet-400/30 bg-violet-400/10 px-4 py-2.5 text-sm font-semibold text-violet-200 transition hover:border-cyan-300/40 hover:bg-violet-400/15"
                      >
                        View current signals
                      </Link>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div className="border-t border-white/10 px-5 py-4">
            <p className="text-xs leading-5 text-slate-500">
              Historical data, pagination and export will be enabled
              after the verified archive API is connected.
            </p>
          </div>
        </section>

        {/* SIGNAL LIFECYCLE */}
        <section className="mt-8 rounded-2xl border border-white/10 bg-[#10152a] p-5 sm:p-7">
          <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
            Signal Lifecycle Reference
          </p>

          <h2 className="mt-2 text-xl font-bold text-white">
            Understanding signal records
          </h2>

          <div className="mt-5 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {STATUS_DETAILS.map((item) => (
              <div
                key={item.title}
                className={`rounded-xl border ${item.border} ${item.background} p-4`}
              >
                <p className={`text-sm font-bold ${item.color}`}>
                  {item.title}
                </p>

                <p className="mt-2 text-xs leading-6 text-slate-400">
                  {item.description}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* DISCLAIMER */}
        <section className="mt-8 rounded-2xl border border-amber-400/20 bg-amber-400/5 p-5 sm:p-6">
          <h2 className="text-sm font-bold text-amber-300">
            Historical Performance Disclaimer
          </h2>

          <p className="mt-3 text-xs leading-6 text-slate-400">
            Historical signals and their outcomes must be derived from
            verified stored records. No historical win rate, profit,
            loss, accuracy or performance result is displayed until
            the corresponding records have been validated. Historical
            results, when available, will not guarantee future
            performance.
          </p>
        </section>

        {/* PAGE NAVIGATION */}
        <section className="mt-8 flex flex-wrap items-center justify-between gap-4 border-t border-white/10 pt-6">
          <Link
            href="/signals"
            className="text-sm font-semibold text-violet-300 transition hover:text-cyan-300"
          >
            ← Current Trading Signals
          </Link>

          <Link
            href="/"
            className="text-sm font-semibold text-cyan-300 transition hover:text-violet-300"
          >
            Back to Dashboard ↑
          </Link>
        </section>
      </div>
    </main>
  );
}
