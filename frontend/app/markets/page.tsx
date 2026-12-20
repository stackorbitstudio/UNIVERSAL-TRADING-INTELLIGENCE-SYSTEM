
import type { Metadata } from "next";
import Link from "next/link";
import LiveMarket from "../components/LiveMarket";
import MarketFilters from "../components/MarketFilters";

export const metadata: Metadata = {
  title: "Markets | UTIS",
  description:
    "Explore cryptocurrency markets and foreign exchange reference rates with UTIS market intelligence.",
};

const marketStats = [
  {
    label: "Crypto Pairs",
    value: "05",
    detail: "Selected USDT markets",
    accent: "text-emerald-400",
  },
  {
    label: "Forex References",
    value: "06",
    detail: "Selected currency rates",
    accent: "text-sky-400",
  },
  {
    label: "Market Categories",
    value: "02",
    detail: "Crypto and Forex",
    accent: "text-violet-400",
  },
];

const marketFeatures = [
  {
    number: "01",
    title: "Cryptocurrency",
    description:
      "Explore selected digital asset trading pairs and their available 24-hour market statistics.",
    tag: "Digital assets",
    color: "border-emerald-400/20",
  },
  {
    number: "02",
    title: "Foreign Exchange",
    description:
      "Review selected currency exchange reference rates with USD as the base currency.",
    tag: "Currency markets",
    color: "border-sky-400/20",
  },
];

export default function MarketsPage() {
  return (
    <main className="min-h-screen bg-[#080b14] text-white">
      <div className="mx-auto w-full max-w-[1600px] px-4 pb-16 pt-8 sm:px-6 lg:px-10 lg:pt-12">
        {/* Page introduction */}
        <section className="relative overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-[#14251f] via-[#111827] to-[#111827] p-6 sm:p-9 lg:p-12">
          <div className="pointer-events-none absolute -right-20 -top-28 h-80 w-80 rounded-full bg-emerald-400/10 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-32 left-1/3 h-64 w-64 rounded-full bg-violet-500/10 blur-3xl" />

          <div className="relative z-10 max-w-4xl">
            <div className="inline-flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1.5 text-[11px] font-bold uppercase tracking-[0.18em] text-emerald-300">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
              UTIS Market Intelligence
            </div>

            <h1 className="mt-6 text-4xl font-black tracking-tight sm:text-5xl lg:text-6xl">
              Explore the
              <span className="block bg-gradient-to-r from-emerald-300 to-teal-400 bg-clip-text text-transparent">
                Global Markets.
              </span>
            </h1>

            <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
              A unified market workspace for cryptocurrency and
              foreign exchange. Discover market instruments,
              review available price information and prepare
              for deeper analysis with UTIS.
            </p>

            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                href="#live-market"
                className="inline-flex items-center justify-center rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
              >
                Explore Live Data
                <span className="ml-2" aria-hidden="true">
                  →
                </span>
              </Link>

              <Link
                href="#market-directory"
                className="inline-flex items-center justify-center rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
              >
                Browse Markets
              </Link>
            </div>
          </div>

          <div className="relative z-10 mt-10 grid gap-3 border-t border-white/10 pt-6 sm:grid-cols-3">
            {marketStats.map((stat) => (
              <div key={stat.label} className="py-2">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  {stat.label}
                </p>
                <p className={`mt-2 text-3xl font-black ${stat.accent}`}>
                  {stat.value}
                </p>
                <p className="mt-1 text-xs text-slate-400">
                  {stat.detail}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* Market category cards */}
        <section className="mt-10">
          <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.18em] text-emerald-400">
                Market Coverage
              </p>
              <h2 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">
                Two Markets. One Intelligence Hub.
              </h2>
            </div>
            <p className="text-xs text-slate-500">
              Selected instruments available in this view
            </p>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            {marketFeatures.map((feature) => (
              <article
                key={feature.number}
                className={`rounded-2xl border ${feature.color} bg-[#111827] p-6 transition hover:bg-[#151f30] sm:p-7`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold tracking-[0.2em] text-slate-500">
                    {feature.number}
                  </span>
                  <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
                    {feature.tag}
                  </span>
                </div>

                <h3 className="mt-6 text-xl font-bold text-white">
                  {feature.title}
                </h3>

                <p className="mt-3 max-w-lg text-sm leading-7 text-slate-400">
                  {feature.description}
                </p>
              </article>
            ))}
          </div>
        </section>

        {/* Market directory */}
        <section id="market-directory" className="mt-12 scroll-mt-24">
          <div className="mb-5">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-emerald-400">
              Instrument Directory
            </p>
            <h2 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">
              Find Your Market
            </h2>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
              Search the currently listed instruments and filter
              the directory by market category.
            </p>
          </div>

          <MarketFilters />
        </section>

        {/* Live market data */}
        <section id="live-market" className="mt-12 scroll-mt-24">
          <div className="mb-5">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-emerald-400">
              Market Data Center
            </p>
            <h2 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">
              Market Overview
            </h2>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
              Review the latest information returned by the
              currently configured external data providers.
            </p>
          </div>

          <LiveMarket />
        </section>

        {/* Information and limitations */}
        <section className="mt-10 rounded-2xl border border-amber-400/20 bg-amber-400/[0.04] p-5 sm:p-6">
          <div className="flex items-start gap-3">
            <span
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-amber-400/10 text-lg text-amber-300"
              aria-hidden="true"
            >
              !
            </span>

            <div>
              <h2 className="text-sm font-bold text-amber-300">
                Market Data & Risk Information
              </h2>

              <p className="mt-2 text-xs leading-6 text-slate-400 sm:text-sm">
                Market information depends on external providers
                and may be delayed, incomplete or unavailable.
                Cryptocurrency statistics and forex reference
                rates may use different calculation methods.
                Forex reference rates are not necessarily
                executable broker prices. UTIS provides
                analytical information only and does not execute
                trades. Nothing on this page is a guarantee of
                future results or a recommendation to buy or sell
                any financial instrument.
              </p>
            </div>
          </div>
        </section>

        <div className="mt-10 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-6 text-xs text-slate-500">
          <span>UTIS · Universal Trading Intelligence System</span>
          <Link
            href="/"
            className="font-semibold text-emerald-400 transition hover:text-emerald-300"
          >
            Back to Dashboard ↑
          </Link>
        </div>
      </div>
    </main>
  );
}
