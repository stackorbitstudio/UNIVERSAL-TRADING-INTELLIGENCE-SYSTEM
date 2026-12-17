
import Link from "next/link";
import LiveMarket from "./components/LiveMarket";
import LiveSignals from "./components/LiveSignals";

const dashboardSections = [
  {
    number: "01",
    title: "Market Intelligence",
    description:
      "Explore cryptocurrency and forex market prices, market movements and available trading pairs.",
    href: "/markets",
    action: "Explore Markets",
  },
  {
    number: "02",
    title: "Trading Signals",
    description:
      "Review available BUY, SELL, WAIT and NO TRADE analysis with entry and risk levels where available.",
    href: "/signals",
    action: "View Signals",
  },
  {
    number: "03",
    title: "Strategy Library",
    description:
      "Discover the strategy framework used by the Universal Trading Intelligence System.",
    href: "/strategies",
    action: "Explore Strategies",
  },
  {
    number: "04",
    title: "Backtesting Reports",
    description:
      "Review historical strategy testing, performance measurements and risk statistics.",
    href: "/backtesting",
    action: "View Reports",
  },
];

export default function HomePage() {
  return (
    <main className="min-h-screen bg-[#080b14] text-white">
      {/* HERO SECTION */}
      <section className="relative overflow-hidden border-b border-white/10">
        <div className="pointer-events-none absolute -top-40 left-1/2 h-96 w-96 -translate-x-1/2 rounded-full bg-blue-600/10 blur-3xl" />

        <div className="relative mx-auto max-w-7xl px-5 py-20 sm:px-8 lg:py-28">
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-4 py-2 text-sm text-emerald-300">
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
            CRYPTO + FOREX INTELLIGENCE
          </div>

          <h1 className="max-w-4xl text-4xl font-black leading-tight tracking-tight sm:text-5xl lg:text-7xl">
            UNIVERSAL TRADING
            <span className="block text-emerald-400">
              INTELLIGENCE SYSTEM
            </span>
          </h1>

          <p className="mt-7 max-w-2xl text-base leading-8 text-slate-400 sm:text-lg">
            A unified trading intelligence platform for cryptocurrency
            and forex markets. Explore market data, technical analysis,
            trading signals, strategies and historical performance.
          </p>

          <div className="mt-9 flex flex-wrap gap-4">
            <Link
              href="/markets"
              className="rounded-xl bg-emerald-400 px-6 py-3 font-bold text-slate-950 transition hover:bg-emerald-300"
            >
              Explore Markets
            </Link>

            <Link
              href="/signals"
              className="rounded-xl border border-white/15 bg-white/5 px-6 py-3 font-semibold text-white transition hover:bg-white/10"
            >
              View Signals
            </Link>
          </div>

          <p className="mt-8 text-xs leading-6 text-slate-500">
            UTIS provides analytical information and experimental
            signals. It does not execute trades or guarantee profits.
          </p>
        </div>
      </section>

      {/* DASHBOARD INTRODUCTION */}
      <section className="mx-auto max-w-7xl px-5 py-14 sm:px-8">
        <div className="mb-8">
          <p className="text-sm font-bold uppercase tracking-[0.2em] text-emerald-400">
            SYSTEM DASHBOARD
          </p>

          <h2 className="mt-3 text-3xl font-extrabold sm:text-4xl">
            Trading Intelligence Overview
          </h2>

          <p className="mt-3 max-w-2xl leading-7 text-slate-400">
            Access the main analytical sections of UTIS from one
            unified dashboard.
          </p>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {dashboardSections.map((section) => (
            <article
              key={section.number}
              className="rounded-2xl border border-white/10 bg-[#111827] p-6 transition hover:border-emerald-400/40"
            >
              <span className="text-sm font-bold text-emerald-400">
                {section.number}
              </span>

              <h3 className="mt-5 text-xl font-bold">
                {section.title}
              </h3>

              <p className="mt-3 min-h-24 text-sm leading-6 text-slate-400">
                {section.description}
              </p>

              <Link
                href={section.href}
                className="mt-5 inline-flex font-semibold text-emerald-400 hover:text-emerald-300"
              >
                {section.action} →
              </Link>
            </article>
          ))}
        </div>
      </section>

      {/* LIVE MARKET SECTION */}
      <section className="border-y border-white/10 bg-[#0b1020] py-12">
        <div className="mx-auto max-w-7xl px-5 sm:px-8">
          <div className="mb-5">
            <p className="text-sm font-bold tracking-widest text-emerald-400">
              MARKET DATA
            </p>

            <h2 className="mt-2 text-3xl font-extrabold">
              Crypto & Forex Markets
            </h2>

            <p className="mt-3 text-sm leading-6 text-slate-400">
              Market information is supplied by external data
              providers. Availability and update frequency may vary.
            </p>
          </div>

          <LiveMarket />
        </div>
      </section>

      {/* SIGNALS SECTION */}
      <section className="mx-auto max-w-7xl px-5 py-14 sm:px-8">
        <div className="mb-5">
          <p className="text-sm font-bold tracking-widest text-emerald-400">
            ANALYTICAL ENGINE
          </p>

          <h2 className="mt-2 text-3xl font-extrabold">
            Trading Signals
          </h2>

          <p className="mt-3 max-w-2xl text-sm leading-6 text-slate-400">
            Review experimental technical-analysis signals.
            These signals are not verified profitable recommendations.
          </p>
        </div>

        <LiveSignals />
      </section>

      {/* RISK DISCLAIMER */}
      <section className="mx-auto max-w-7xl px-5 pb-16 sm:px-8">
        <div className="rounded-2xl border border-amber-400/20 bg-amber-400/5 p-6 sm:p-8">
          <h2 className="text-lg font-bold text-amber-300">
            Risk & Information Disclaimer
          </h2>

          <p className="mt-3 text-sm leading-7 text-slate-400">
            UTIS is a trading research and analytical information
            platform. Market data may be delayed, incomplete or
            unavailable. Signals and backtesting results are
            experimental and do not guarantee future performance.
            Cryptocurrency and forex trading involve substantial
            financial risk. Always conduct independent research
            before making financial decisions.
          </p>
        </div>
      </section>

      {/* FOOTER */}
      <footer className="border-t border-white/10 bg-[#080b14]">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-5 py-8 text-sm text-slate-500 sm:px-8 md:flex-row md:items-center md:justify-between">
          <p>
            © {new Date().getFullYear()} Universal Trading
            Intelligence System.
          </p>

          <p>Crypto Intelligence • Forex Intelligence • Risk Analysis</p>
        </div>
      </footer>
    </main>
  );
        }
                
