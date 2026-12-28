
import Link from "next/link";
import LiveMarket from "../components/LiveMarket";
import LiveSignals from "../components/LiveSignals";

const panel =
  "rounded-2xl border border-white/10 bg-[#10152a] shadow-[0_12px_40px_rgba(0,0,0,0.18)]";

const navigation = [
  { label: "Markets Overview", href: "/markets" },
  { label: "Technical Analysis", href: "/technical-analysis" },
  { label: "Signal History", href: "/signal-history" },
];

export default function SignalsPage() {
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
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-cyan-300">
                UTIS Intelligence Center
              </span>

              <span className="rounded-full border border-amber-300/20 bg-amber-300/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-amber-200">
                Experimental Signals
              </span>
            </div>

            <h1 className="mt-6 text-4xl font-black tracking-tight sm:text-5xl lg:text-6xl">
              Trading
              <span className="block bg-gradient-to-r from-violet-300 via-blue-300 to-cyan-300 bg-clip-text text-transparent">
                Intelligence.
              </span>
            </h1>

            <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
              Monitor external market prices and UTIS strategy analysis
              in one workspace. Review market conditions, backend-generated
              signals and analytical risk levels across supported crypto pairs.
            </p>

            <div className="mt-7 flex flex-wrap gap-3">
              <a
                href="#live-prices"
                className="rounded-xl bg-gradient-to-r from-violet-500 via-blue-500 to-cyan-400 px-5 py-3 text-sm font-bold text-white shadow-lg shadow-blue-950/30 transition hover:brightness-110"
              >
                View Live Prices
              </a>

              <a
                href="#utis-signals"
                className="rounded-xl border border-white/15 bg-white/[0.05] px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
              >
                View UTIS Signals
              </a>
            </div>

            <div className="mt-8 grid gap-3 sm:grid-cols-3">
              <div className="rounded-xl border border-white/10 bg-black/20 p-4">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                  Crypto Price Source
                </p>
                <p className="mt-2 text-sm font-bold text-cyan-300">
                  Binance Public API
                </p>
                <p className="mt-1 text-xs text-slate-400">
                  No API key required
                </p>
              </div>

              <div className="rounded-xl border border-white/10 bg-black/20 p-4">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                  Signal Source
                </p>
                <p className="mt-2 text-sm font-bold text-violet-300">
                  UTIS StrategyEngine
                </p>
                <p className="mt-1 text-xs text-slate-400">
                  Backend-generated analysis
                </p>
              </div>

              <div className="rounded-xl border border-white/10 bg-black/20 p-4">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                  Trade Execution
                </p>
                <p className="mt-2 text-sm font-bold text-amber-300">
                  Not Enabled
                </p>
                <p className="mt-1 text-xs text-slate-400">
                  Research and analysis only
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* LIVE MARKET PRICES */}
        <section id="live-prices" className="mt-10 scroll-mt-6">
          <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
                External Market Feed
              </p>
              <h2 className="mt-2 text-2xl font-bold sm:text-3xl">
                Live Market Prices
              </h2>
              <p className="mt-2 text-sm leading-6 text-slate-400">
                Cryptocurrency ticker prices and forex exchange-rate references.
              </p>
            </div>

            <span className="rounded-full border border-cyan-400/20 bg-cyan-400/10 px-3 py-2 text-xs font-semibold text-cyan-200">
              Automatic refresh · 30 seconds
            </span>
          </div>

          <div className={`${panel} overflow-hidden p-4 sm:p-6`}>
            <LiveMarket />
          </div>
        </section>

        {/* BACKEND SIGNALS */}
        <section id="utis-signals" className="mt-12 scroll-mt-6">
          <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.18em] text-violet-300">
                UTIS StrategyEngine
              </p>
              <h2 className="mt-2 text-2xl font-bold sm:text-3xl">
                Strategy Signals
              </h2>
              <p className="mt-2 text-sm leading-6 text-slate-400">
                Backend-generated strategy results using collected market candles.
              </p>
            </div>

            <span className="rounded-full border border-violet-400/20 bg-violet-400/10 px-3 py-2 text-xs font-semibold text-violet-200">
              Automatic refresh · 60 seconds
            </span>
          </div>

          <div className={`${panel} overflow-hidden p-3 sm:p-5`}>
            <LiveSignals />
          </div>
        </section>

        {/* NAVIGATION */}
        <section className="mt-10 rounded-2xl border border-violet-400/20 bg-gradient-to-r from-violet-500/[0.08] via-blue-500/[0.06] to-cyan-500/[0.08] p-5 sm:p-7">
          <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
            Continue Research
          </p>

          <h2 className="mt-2 text-xl font-bold text-white">
            Explore the UTIS Workspaces
          </h2>

          <p className="mt-2 text-sm leading-6 text-slate-400">
            Continue from live market data to technical research and historical
            signal review.
          </p>

          <div className="mt-5 flex flex-wrap gap-3">
            {navigation.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="rounded-xl border border-white/10 bg-white/[0.04] px-5 py-3 text-sm font-semibold text-slate-200 transition hover:border-cyan-400/30 hover:bg-white/[0.08]"
              >
                {item.label}
              </Link>
            ))}
          </div>
        </section>

        {/* DISCLOSURE */}
        <section className="mt-8 rounded-2xl border border-amber-400/20 bg-amber-400/[0.05] p-5 sm:p-6">
          <p className="text-xs font-bold uppercase tracking-[0.18em] text-amber-300">
            Data and Risk Disclosure
          </p>

          <h2 className="mt-2 text-lg font-bold text-white">
            Market information is not a guaranteed trading instruction
          </h2>

          <p className="mt-3 text-xs leading-6 text-slate-400 sm:text-sm">
            Binance public ticker data provides external cryptocurrency
            market information. Forex exchange-rate references may not
            represent executable broker quotes or live interbank prices.
            UTIS strategy signals are analytical outputs and may be
            delayed, incomplete or unavailable. Entry, Stop Loss and
            Take Profit values are not guaranteed executable prices.
            UTIS does not execute real-money trades and does not guarantee
            profitability.
          </p>
        </section>

        {/* FOOTER */}
        <footer className="mt-10 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-6 text-xs text-slate-500">
          <span>UTIS · Trading Intelligence Workspace</span>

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
