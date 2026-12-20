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
description: "A signal has been created by the analysis engine.",
color: "text-sky-400",
},
{
title: "Active",
description: "A signal is currently within its validity period.",
color: "text-emerald-400",
},
{
title: "Closed",
description: "A signal has reached a completed lifecycle state.",
color: "text-slate-300",
},
{
title: "Expired",
description: "A signal has passed its configured expiry time.",
color: "text-amber-400",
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
<main className="mx-auto min-h-screen w-full max-w-7xl px-4 py-8 text-white sm:px-6 lg:px-8">
<section className="relative mb-8 overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-[#19243a] via-[#111827] to-[#10131d] p-6 sm:p-9">
<div className="pointer-events-none absolute -right-16 -top-20 h-72 w-72 rounded-full bg-violet-500/10 blur-3xl" />

    <div className="relative">
      <div className="flex flex-wrap items-center gap-2">
        <span className="rounded-full border border-violet-400/20 bg-violet-400/10 px-3 py-1 text-[10px] font-bold uppercase tracking-[0.18em] text-violet-300">
          Intelligence Archive
        </span>

        <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-amber-300">
          Integration Pending
        </span>
      </div>

      <h1 className="mt-5 text-3xl font-black tracking-tight sm:text-5xl">
        Signal History
      </h1>

      <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
        Explore the historical lifecycle of UTIS trading signals.
        Review generated signals, status changes, strategy versions
        and recorded outcomes when verified history data becomes
        available.
      </p>

      <div className="mt-7 flex flex-wrap gap-3">
        <Link
          href="/signals"
          className="rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
        >
          View Current Signals
        </Link>

        <Link
          href="/markets"
          className="rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
        >
          Explore Markets
        </Link>
      </div>
    </div>
  </section>

  <section className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
    {[
      {
        title: "Total Recorded",
        value: "—",
        description: "Awaiting historical records",
      },
      {
        title: "Active Signals",
        value: "—",
        description: "Awaiting lifecycle data",
      },
      {
        title: "Closed Signals",
        value: "—",
        description: "Awaiting verified outcomes",
      },
      {
        title: "Expired Signals",
        value: "—",
        description: "Awaiting expiry records",
      },
    ].map((item) => (
      <article
        key={item.title}
        className="rounded-2xl border border-white/10 bg-[#111827] p-5"
      >
        <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          {item.title}
        </p>

        <p className="mt-3 text-3xl font-extrabold text-slate-400">
          {item.value}
        </p>

        <p className="mt-2 text-xs text-slate-500">
          {item.description}
        </p>
      </article>
    ))}
  </section>

  <section className="mb-8 rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6">
    <div className="flex flex-wrap items-center justify-between gap-4">
      <div>
        <p className="text-xs font-bold uppercase tracking-wider text-emerald-400">
          Historical Data Service
        </p>

        <h2 className="mt-2 text-xl font-bold">
          Signal archive connection
        </h2>
      </div>

      <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-2 text-xs font-bold text-amber-300">
        NOT CONNECTED
      </span>
    </div>

    <p className="mt-4 text-sm leading-7 text-slate-400">
      The database currently contains signal and signal-event model
      definitions. A verified history API and connected archive
      service have not yet been confirmed. Historical records and
      performance outcomes will remain unavailable until that
      integration is implemented and validated.
    </p>

    <div className="mt-5 grid gap-3 border-t border-white/10 pt-5 sm:grid-cols-3">
      <div>
        <p className="text-xs text-slate-500">Expected data source</p>
        <p className="mt-1 text-sm font-semibold text-slate-300">
          UTIS Signal Archive
        </p>
      </div>

      <div>
        <p className="text-xs text-slate-500">Record verification</p>
        <p className="mt-1 text-sm font-semibold text-slate-300">
          Pending
        </p>
      </div>

      <div>
        <p className="text-xs text-slate-500">Outcome tracking</p>
        <p className="mt-1 text-sm font-semibold text-slate-300">
          Pending
        </p>
      </div>
    </div>
  </section>

  <section className="mb-5">
    <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
      <div>
        <p className="text-xs font-bold uppercase tracking-[0.18em] text-emerald-400">
          Historical Explorer
        </p>

        <h2 className="mt-2 text-2xl font-extrabold">
          Signal records
        </h2>

        <p className="mt-2 text-sm text-slate-500">
          Search and configure the archive view.
        </p>
      </div>

      <button
        type="button"
        onClick={() => setShowFilters((current) => !current)}
        aria-expanded={showFilters}
        className="rounded-xl border border-white/10 bg-white/5 px-4 py-3 text-sm font-semibold text-slate-300 transition hover:bg-white/10"
      >
        {showFilters ? "Hide filters" : "Advanced filters"}
        {activeFilterCount > 0 && (
          <span className="ml-2 rounded-full bg-emerald-400/15 px-2 py-1 text-xs text-emerald-300">
            {activeFilterCount}
          </span>
        )}
      </button>
    </div>
  </section>

  <section className="mb-6 rounded-2xl border border-white/10 bg-[#111827] p-5">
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
          className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none placeholder:text-slate-600 focus:border-emerald-400/50"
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
          className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400/50"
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
            className="w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400/50"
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
            className="w-full rounded-xl border border-white/10 px-4 py-3 text-sm font-semibold text-slate-300 transition hover:bg-white/5"
          >
            Reset all filters
          </button>
        </div>
      </div>
    )}

    <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-4">
      <p className="text-xs text-slate-500">
        Current direction filter: {selectedFilterLabel}
      </p>

      <p className="text-xs text-slate-500">
        Archive records: Not available
      </p>
    </div>
  </section>

  <section className="overflow-hidden rounded-2xl border border-white/10 bg-[#111827]">
    <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 p-5">
      <div>
        <h2 className="font-bold text-white">Historical signal archive</h2>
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
            <td colSpan={HISTORY_COLUMNS.length} className="px-5 py-16">
              <div className="mx-auto max-w-md text-center">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl border border-white/10 bg-white/5 text-2xl text-slate-400">
                  ◷
                </div>

                <h3 className="mt-5 text-base font-bold text-white">
                  No historical records available
                </h3>

                <p className="mt-2 text-sm leading-6 text-slate-500">
                  The signal history service has not been connected.
                  This archive will display verified records after
                  backend integration is completed.
                </p>

                <Link
                  href="/signals"
                  className="mt-5 inline-flex rounded-xl border border-emerald-400/30 bg-emerald-400/10 px-4 py-2.5 text-sm font-semibold text-emerald-300 transition hover:bg-emerald-400/15"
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
      <p className="text-xs text-slate-500">
        Historical data, pagination and export will be enabled
        after the verified archive API is connected.
      </p>
    </div>
  </section>

  <section className="mt-8 rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6">
    <p className="text-xs font-bold uppercase tracking-wider text-violet-300">
      Signal lifecycle reference
    </p>

    <h2 className="mt-2 text-xl font-bold text-white">
      Understanding signal records
    </h2>

    <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {STATUS_DETAILS.map((item) => (
        <div
          key={item.title}
          className="rounded-xl border border-white/10 bg-white/[0.03] p-4"
        >
          <p className={`text-sm font-bold ${item.color}`}>
            {item.title}
          </p>

          <p className="mt-2 text-xs leading-6 text-slate-500">
            {item.description}
          </p>
        </div>
      ))}
    </div>
  </section>

  <section className="mt-8 rounded-2xl border border-amber-400/20 bg-amber-400/5 p-5">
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
</main>

);
}
