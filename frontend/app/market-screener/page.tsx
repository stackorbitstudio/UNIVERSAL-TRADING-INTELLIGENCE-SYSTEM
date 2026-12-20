
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Market Screener | UTIS",
  description:
    "Search and filter the UTIS cryptocurrency and forex instrument directory.",
};

type MarketCategory = "crypto" | "forex";

type Instrument = {
  symbol: string;
  name: string;
  category: MarketCategory;
  quote: string;
  description: string;
};

const instruments: Instrument[] = [
  {
    symbol: "BTC/USDT",
    name: "Bitcoin",
    category: "crypto",
    quote: "USDT",
    description: "Bitcoin quoted against Tether",
  },
  {
    symbol: "ETH/USDT",
    name: "Ethereum",
    category: "crypto",
    quote: "USDT",
    description: "Ethereum quoted against Tether",
  },
  {
    symbol: "BNB/USDT",
    name: "BNB",
    category: "crypto",
    quote: "USDT",
    description: "BNB quoted against Tether",
  },
  {
    symbol: "SOL/USDT",
    name: "Solana",
    category: "crypto",
    quote: "USDT",
    description: "Solana quoted against Tether",
  },
  {
    symbol: "XRP/USDT",
    name: "XRP",
    category: "crypto",
    quote: "USDT",
    description: "XRP quoted against Tether",
  },
  {
    symbol: "USD/EUR",
    name: "US Dollar / Euro",
    category: "forex",
    quote: "EUR",
    description: "USD-based exchange reference",
  },
  {
    symbol: "USD/GBP",
    name: "US Dollar / British Pound",
    category: "forex",
    quote: "GBP",
    description: "USD-based exchange reference",
  },
  {
    symbol: "USD/JPY",
    name: "US Dollar / Japanese Yen",
    category: "forex",
    quote: "JPY",
    description: "USD-based exchange reference",
  },
  {
    symbol: "USD/CHF",
    name: "US Dollar / Swiss Franc",
    category: "forex",
    quote: "CHF",
    description: "USD-based exchange reference",
  },
  {
    symbol: "USD/AUD",
    name: "US Dollar / Australian Dollar",
    category: "forex",
    quote: "AUD",
    description: "USD-based exchange reference",
  },
  {
    symbol: "USD/CAD",
    name: "US Dollar / Canadian Dollar",
    category: "forex",
    quote: "CAD",
    description: "USD-based exchange reference",
  },
];

type SearchParams = {
  q?: string | string[];
  category?: string | string[];
  quote?: string | string[];
  sort?: string | string[];
};

function getParam(value: string | string[] | undefined): string {
  return Array.isArray(value) ? value[0] ?? "" : value ?? "";
}

function categoryLabel(category: MarketCategory): string {
  return category === "crypto" ? "Crypto" : "Forex";
}

export default function MarketScreenerPage({
  searchParams,
}: {
  searchParams?: SearchParams;
}) {
  const query = getParam(searchParams?.q).trim().toLowerCase();
  const selectedCategory = getParam(searchParams?.category).toLowerCase();
  const selectedQuote = getParam(searchParams?.quote).toUpperCase();
  const selectedSort = getParam(searchParams?.sort);

  const validCategory =
    selectedCategory === "crypto" || selectedCategory === "forex"
      ? selectedCategory
      : "all";

  const filteredInstruments = instruments.filter((instrument) => {
    const matchesQuery =
      query.length === 0 ||
      instrument.symbol.toLowerCase().includes(query) ||
      instrument.name.toLowerCase().includes(query) ||
      instrument.description.toLowerCase().includes(query);

    const matchesCategory =
      validCategory === "all" ||
      instrument.category === validCategory;

    const matchesQuote =
      selectedQuote.length === 0 ||
      instrument.quote === selectedQuote;

    return matchesQuery && matchesCategory && matchesQuote;
  });

  if (selectedSort === "za") {
    filteredInstruments.sort((a, b) =>
      b.symbol.localeCompare(a.symbol)
    );
  } else {
    filteredInstruments.sort((a, b) =>
      a.symbol.localeCompare(b.symbol)
    );
  }

  const cryptoCount = instruments.filter(
    (item) => item.category === "crypto"
  ).length;

  const forexCount = instruments.filter(
    (item) => item.category === "forex"
  ).length;

  const quoteCurrencies = Array.from(
    new Set(instruments.map((item) => item.quote))
  ).sort();

  return (
    <main className="min-h-screen bg-[#080b14] text-white">
      <div className="mx-auto w-full max-w-[1600px] px-4 pb-16 pt-8 sm:px-6 lg:px-10 lg:pt-12">
        {/* Page header */}
        <section className="relative overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-[#172033] via-[#111827] to-[#101b1a] p-6 sm:p-9 lg:p-12">
          <div className="pointer-events-none absolute -right-20 -top-24 h-80 w-80 rounded-full bg-violet-500/10 blur-3xl" />

          <div className="relative z-10 max-w-4xl">
            <span className="inline-flex items-center rounded-full border border-violet-400/20 bg-violet-400/10 px-3 py-1.5 text-[11px] font-bold uppercase tracking-[0.18em] text-violet-300">
              Advanced Market Discovery
            </span>

            <h1 className="mt-6 text-4xl font-black tracking-tight sm:text-5xl lg:text-6xl">
              Market
              <span className="block bg-gradient-to-r from-violet-300 to-emerald-300 bg-clip-text text-transparent">
                Screener.
              </span>
            </h1>

            <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
              Discover and organize supported market instruments.
              Narrow your search by asset class, quote currency
              and instrument name in one workspace.
            </p>

            <div className="mt-7 flex flex-wrap gap-3">
              <Link
                href="#screener"
                className="rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
              >
                Open Screener ↓
              </Link>

              <Link
                href="/markets"
                className="rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
              >
                Market Overview
              </Link>
            </div>
          </div>
        </section>

        {/* Coverage summary */}
        <section className="mt-8 grid gap-4 sm:grid-cols-3">
          <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Listed Instruments
            </p>
            <p className="mt-3 text-3xl font-black text-white">
              {instruments.length.toString().padStart(2, "0")}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Current directory coverage
            </p>
          </div>

          <div className="rounded-2xl border border-emerald-400/15 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Cryptocurrency
            </p>
            <p className="mt-3 text-3xl font-black text-emerald-400">
              {cryptoCount.toString().padStart(2, "0")}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Selected USDT pairs
            </p>
          </div>

          <div className="rounded-2xl border border-sky-400/15 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Forex References
            </p>
            <p className="mt-3 text-3xl font-black text-sky-400">
              {forexCount.toString().padStart(2, "0")}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              USD-based currency references
            </p>
          </div>
        </section>

        {/* Screener controls */}
        <section id="screener" className="mt-12 scroll-mt-24">
          <div className="mb-5">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-emerald-400">
              Instrument Discovery
            </p>
            <h2 className="mt-2 text-2xl font-bold sm:text-3xl">
              Screen the Market
            </h2>
            <p className="mt-2 text-sm leading-6 text-slate-400">
              Combine search and filters to narrow the instrument list.
            </p>
          </div>

          <form
            method="GET"
            action="/market-screener"
            className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-7"
          >
            <div className="grid gap-5 lg:grid-cols-2">
              <div>
                <label
                  htmlFor="market-query"
                  className="mb-2 block text-sm font-semibold text-slate-300"
                >
                  Search instruments
                </label>
                <input
                  id="market-query"
                  name="q"
                  type="search"
                  defaultValue={getParam(searchParams?.q)}
                  placeholder="Search Bitcoin, BTC, EUR..."
                  className="min-h-12 w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-emerald-400"
                />
              </div>

              <div>
                <label
                  htmlFor="market-category"
                  className="mb-2 block text-sm font-semibold text-slate-300"
                >
                  Market category
                </label>
                <select
                  id="market-category"
                  name="category"
                  defaultValue={validCategory}
                  className="min-h-12 w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400"
                >
                  <option value="all">All Markets</option>
                  <option value="crypto">Cryptocurrency</option>
                  <option value="forex">Forex</option>
                </select>
              </div>

              <div>
                <label
                  htmlFor="market-quote"
                  className="mb-2 block text-sm font-semibold text-slate-300"
                >
                  Quote currency
                </label>
                <select
                  id="market-quote"
                  name="quote"
                  defaultValue={selectedQuote}
                  className="min-h-12 w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400"
                >
                  <option value="">All quote currencies</option>
                  {quoteCurrencies.map((currency) => (
                    <option key={currency} value={currency}>
                      {currency}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label
                  htmlFor="market-sort"
                  className="mb-2 block text-sm font-semibold text-slate-300"
                >
                  Sort instruments
                </label>
                <select
                  id="market-sort"
                  name="sort"
                  defaultValue={selectedSort === "za" ? "za" : "az"}
                  className="min-h-12 w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400"
                >
                  <option value="az">Symbol: A to Z</option>
                  <option value="za">Symbol: Z to A</option>
                </select>
              </div>
            </div>

            <div className="mt-6 flex flex-wrap items-center gap-3 border-t border-white/10 pt-5">
              <button
                type="submit"
                className="rounded-xl bg-emerald-400 px-6 py-3 text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
              >
                Apply Filters
              </button>

              <Link
                href="/market-screener"
                className="rounded-xl border border-white/10 bg-white/5 px-6 py-3 text-sm font-semibold text-slate-300 transition hover:bg-white/10"
              >
                Reset
              </Link>

              <p className="text-xs text-slate-500">
                Filters are applied to the listed instrument directory.
              </p>
            </div>
          </form>
        </section>

        {/* Results */}
        <section className="mt-10">
          <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.18em] text-emerald-400">
                Screener Results
              </p>
              <h2 className="mt-2 text-2xl font-bold">
                Available Instruments
              </h2>
            </div>

            <span className="rounded-full border border-white/10 bg-white/5 px-3 py-2 text-xs font-semibold text-slate-300">
              {filteredInstruments.length} of {instruments.length} instruments
            </span>
          </div>

          <div className="overflow-hidden rounded-2xl border border-white/10 bg-[#111827]">
            <div className="overflow-x-auto">
              <table className="w-full min-w-[650px] text-left text-sm">
                <thead className="bg-white/[0.03]">
                  <tr>
                    <th className="px-5 py-4 text-xs font-bold uppercase tracking-wider text-slate-500">
                      Instrument
                    </th>
                    <th className="px-5 py-4 text-xs font-bold uppercase tracking-wider text-slate-500">
                      Category
                    </th>
                    <th className="px-5 py-4 text-xs font-bold uppercase tracking-wider text-slate-500">
                      Quote
                    </th>
                    <th className="px-5 py-4 text-xs font-bold uppercase tracking-wider text-slate-500">
                      Directory Status
                    </th>
                  </tr>
                </thead>

                <tbody>
                  {filteredInstruments.map((instrument) => (
                    <tr
                      key={instrument.symbol}
                      className="transition hover:bg-white/[0.03]"
                    >
                      <td className="px-5 py-4">
                        <p className="font-bold text-white">
                          {instrument.symbol}
                        </p>
                        <p className="mt-1 text-xs text-slate-500">
                          {instrument.name}
                        </p>
                      </td>

                      <td className="px-5 py-4">
                        <span
                          className={`inline-flex rounded-full px-3 py-1 text-[10px] font-bold uppercase tracking-wider ${
                            instrument.category === "crypto"
                              ? "bg-emerald-400/10 text-emerald-300"
                              : "bg-sky-400/10 text-sky-300"
                          }`}
                        >
                          {categoryLabel(instrument.category)}
                        </span>
                      </td>

                      <td className="px-5 py-4 font-semibold text-slate-300">
                        {instrument.quote}
                      </td>

                      <td className="px-5 py-4">
                        <span className="text-xs text-slate-400">
                          Listed in directory
                        </span>
                      </td>
                    </tr>
                  ))}

                  {filteredInstruments.length === 0 && (
                    <tr>
                      <td
                        colSpan={4}
                        className="px-5 py-12 text-center"
                      >
                        <p className="font-semibold text-white">
                          No matching instruments
                        </p>
                        <p className="mt-2 text-sm text-slate-500">
                          Try changing your search or filters.
                        </p>
                        <Link
                          href="/market-screener"
                          className="mt-4 inline-flex text-sm font-semibold text-emerald-400 hover:text-emerald-300"
                        >
                          Clear all filters
                        </Link>
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </section>

        {/* Data limitations */}
        <section className="mt-8 rounded-2xl border border-amber-400/20 bg-amber-400/[0.04] p-5 sm:p-6">
          <h2 className="text-sm font-bold text-amber-300">
            Screener Coverage Notice
          </h2>
          <p className="mt-2 text-xs leading-6 text-slate-400 sm:text-sm">
            This page currently screens the configured instrument
            directory. Listing an instrument does not mean that
            live pricing, trading signals or broker execution
            support is available for it. Market data availability
            is shown separately in the Market Overview. Forex
            entries represent USD-based exchange references and
            should not be interpreted as executable broker quotes.
          </p>
        </section>

        <div className="mt-10 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-6 text-xs text-slate-500">
          <span>UTIS · Market Screener</span>
          <Link
            href="/markets"
            className="font-semibold text-emerald-400 hover:text-emerald-300"
          >
            Return to Markets ↑
          </Link>
        </div>
      </div>
    </main>
  );
}
