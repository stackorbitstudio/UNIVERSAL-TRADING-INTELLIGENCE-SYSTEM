
import Link from "next/link";
import LiveMarket from "./components/LiveMarket";
import LiveSignals from "./components/LiveSignals";

const workspaceLinks = [
  { number: "01", title: "Markets", description: "Explore cryptocurrency and forex instruments with available external market data.", href: "/markets", label: "Explore markets", category: "MARKET INTELLIGENCE" },
  { number: "02", title: "Market Screener", description: "Filter and discover instruments using the available market directory.", href: "/market-screener", label: "Open screener", category: "DISCOVERY" },
  { number: "03", title: "Asset Details", description: "Open individual instrument profiles and review available analysis modules.", href: "/asset-details", label: "View assets", category: "INSTRUMENT RESEARCH" },
  { number: "04", title: "Technical Analysis", description: "Explore technical indicators, study categories and analysis configuration.", href: "/technical-analysis", label: "Open analysis", category: "TECHNICAL STUDIES" },
  { number: "05", title: "Trading Signals", description: "Review available experimental BUY, SELL, WAIT and NO TRADE analysis.", href: "/signals", label: "View signals", category: "SIGNAL INTELLIGENCE" },
  { number: "06", title: "Signal History", description: "Access the planned signal archive and historical outcome workspace.", href: "/signal-history", label: "Open history", category: "SIGNAL RECORDS" },
  { number: "07", title: "Strategy Library", description: "Explore the UTIS strategy catalogue and implementation status.", href: "/strategies", label: "Browse strategies", category: "STRATEGY RESEARCH" },
  { number: "08", title: "Strategy Details", description: "Review strategy methodology, rules and validation information.", href: "/strategy-details", label: "View details", category: "STRATEGY CONFIGURATION" },
  { number: "09", title: "Backtesting Lab", description: "Configure historical testing parameters for supported strategy research.", href: "/backtesting", label: "Open backtesting", category: "HISTORICAL TESTING" },
  { number: "10", title: "Performance Reports", description: "Explore the planned performance reporting and strategy comparison workspace.", href: "/performance-reports", label: "View reports", category: "PERFORMANCE" },
  { number: "11", title: "Risk Analytics", description: "Explore portfolio exposure, downside risk and risk management modules.", href: "/risk-analytics", label: "Open risk analytics", category: "RISK INTELLIGENCE" },
];

const systemModules = [
  { title: "Market Intelligence", status: "External data", description: "Market information from connected public data providers where available.", href: "/markets" },
  { title: "Analysis Infrastructure", status: "Integration in progress", description: "Technical indicators and analytical studies across supported markets.", href: "/technical-analysis" },
  { title: "Signal Intelligence", status: "Experimental", description: "Existing browser-side crypto strategy analysis using closed candles.", href: "/signals" },
  { title: "Risk Management", status: "Integration pending", description: "Portfolio risk and exposure modules awaiting connected portfolio data.", href: "/risk-analytics" },
];

function StatusDot({ color = "bg-emerald-400" }: { color?: string }) {
  return <span className={`inline-block h-2 w-2 rounded-full ${color}`} aria-hidden="true" />;
}

function OverviewCard({ label, value, description, status }: {
  label: string;
  value: string;
  description: string;
  status: string;
}) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.05] p-4 transition hover:border-cyan-400/30 sm:p-5">
      <div className="flex items-center justify-between gap-2">
        <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">{label}</p>
        <span className="rounded-full border border-white/10 bg-white/[0.04] px-2 py-1 text-[9px] font-semibold text-slate-400">{status}</span>
      </div>
      <p className="mt-4 text-3xl font-black tracking-tight text-white">{value}</p>
      <p className="mt-2 text-xs leading-5 text-slate-400">{description}</p>
    </div>
  );
}

export default function HomePage() {
  return (
    <main className="min-h-screen overflow-hidden bg-[#050510] text-white">
      {/* HERO */}
      <section className="relative border-b border-white/10 bg-gradient-to-br from-[#171039] via-[#0b1030] to-[#050510]">
        <div className="pointer-events-none absolute -right-28 -top-28 h-80 w-80 rounded-full bg-purple-500/20 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-32 left-1/4 h-80 w-80 rounded-full bg-cyan-400/10 blur-3xl" />

        <div className="relative mx-auto max-w-7xl px-4 py-10 sm:px-8 sm:py-16">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-2 rounded-full border border-cyan-400/20 bg-cyan-400/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-cyan-300">
              <StatusDot color="bg-cyan-400" />
              Universal Trading Intelligence System
            </span>
            <span className="rounded-full border border-white/10 bg-white/[0.05] px-3 py-1.5 text-[10px] font-semibold text-slate-300">
              CRYPTO + FOREX
            </span>
          </div>

          <div className="mt-8 grid items-end gap-8 lg:grid-cols-[1fr_300px]">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.25em] text-cyan-300">
                Intelligence at every level
              </p>
              <h1 className="mt-4 max-w-4xl text-4xl font-black leading-[1.08] tracking-tight text-white sm:text-5xl lg:text-7xl">
                See the market.
                <span className="block bg-gradient-to-r from-purple-400 via-blue-400 to-cyan-300 bg-clip-text text-transparent">
                  Understand the risk.
                </span>
              </h1>
              <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
                A unified intelligence workspace for cryptocurrency and forex research.
                Explore market data, technical studies, experimental signals, strategy
                frameworks, backtesting and risk analytics.
              </p>
              <div className="mt-7 flex flex-wrap gap-3">
                <Link href="/markets" className="rounded-xl bg-gradient-to-r from-purple-600 to-blue-600 px-5 py-3 text-sm font-bold text-white shadow-lg shadow-purple-900/20 transition hover:brightness-110">
                  Explore Markets →
                </Link>
                <Link href="/technical-analysis" className="rounded-xl border border-white/15 bg-white/[0.05] px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10">
                  Technical Analysis
                </Link>
                <Link href="/risk-analytics" className="rounded-xl border border-white/15 bg-white/[0.05] px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10">
                  Risk Workspace
                </Link>
              </div>
            </div>

            <div className="rounded-2xl border border-purple-400/20 bg-[#0b0b24]/80 p-5 backdrop-blur-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs font-bold uppercase tracking-wider text-slate-400">Platform status</p>
                <StatusDot color="bg-amber-400" />
              </div>
              <p className="mt-4 text-2xl font-black text-white">Intelligence</p>
              <p className="mt-1 text-sm font-semibold text-cyan-300">Workspace</p>
              <div className="my-5 h-px bg-white/10" />
              <div className="space-y-3 text-xs">
                <div className="flex justify-between gap-3"><span className="text-slate-400">Market coverage</span><span className="font-semibold text-white">Crypto + Forex</span></div>
                <div className="flex justify-between gap-3"><span className="text-slate-400">Trade execution</span><span className="font-semibold text-white">Not supported</span></div>
                <div className="flex justify-between gap-3"><span className="text-slate-400">Data integration</span><span className="font-semibold text-amber-300">In progress</span></div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <div className="mx-auto max-w-7xl space-y-10 px-4 py-10 sm:space-y-14 sm:px-8 sm:py-14">
        {/* LIVE MARKET TICKER */}
        <section>
          <div className="mb-3 flex items-center justify-between gap-3">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-cyan-300">Market feed</p>
              <h2 className="mt-1 text-lg font-bold text-white sm:text-xl">Live Market Overview</h2>
            </div>
            <Link href="/markets" className="text-xs font-semibold text-cyan-300 hover:text-cyan-200">Full Market View →</Link>
          </div>
          <div className="overflow-hidden rounded-2xl border border-white/10 bg-white/[0.04] p-3 sm:p-4">
            <LiveMarket />
          </div>
        </section>

        {/* SYSTEM OVERVIEW */}
        <section>
          <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-cyan-300">System overview</p>
              <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">Intelligence at a glance</h2>
              <p className="mt-2 text-sm text-slate-400">Current platform data availability and integration status.</p>
            </div>
            <span className="text-[10px] text-slate-500">No fabricated performance metrics</span>
          </div>
          <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">
            <OverviewCard label="Market Instruments" value="—" description="Live instrument coverage is provider-dependent." status="External data" />
            <OverviewCard label="Active Signals" value="—" description="Signal counts require a connected signal service." status="Experimental" />
            <OverviewCard label="Strategy Performance" value="—" description="Verified performance reports are not connected." status="Pending" />
            <OverviewCard label="Portfolio Risk" value="—" description="Portfolio and position data are not connected." status="Pending" />
          </div>
        </section>

        {/* MARKET COVERAGE */}
        <section className="grid gap-4 lg:grid-cols-[1.3fr_0.7fr]">
          <div className="rounded-2xl border border-white/10 bg-white/[0.04] p-5 sm:p-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-cyan-300">Unified market coverage</p>
                <h2 className="mt-2 text-xl font-bold text-white">Two markets. One intelligence workspace.</h2>
              </div>
              <Link href="/markets" className="text-xs font-bold text-cyan-300">Open markets →</Link>
            </div>
            <div className="mt-5 grid gap-3 sm:grid-cols-2">
              <div className="rounded-xl border border-cyan-400/15 bg-gradient-to-br from-cyan-400/10 to-transparent p-4 sm:p-5">
                <p className="text-xs font-bold uppercase tracking-wider text-cyan-300">Digital assets</p>
                <h3 className="mt-2 text-2xl font-black text-white">Crypto</h3>
                <p className="mt-2 text-xs leading-6 text-slate-400">Cryptocurrency market research, instrument discovery and experimental technical signals.</p>
                <Link href="/markets" className="mt-3 inline-block text-xs font-bold text-cyan-300">Explore crypto →</Link>
              </div>
              <div className="rounded-xl border border-purple-400/15 bg-gradient-to-br from-purple-400/10 to-transparent p-4 sm:p-5">
                <p className="text-xs font-bold uppercase tracking-wider text-purple-300">Global currencies</p>
                <h3 className="mt-2 text-2xl font-black text-white">Forex</h3>
                <p className="mt-2 text-xs leading-6 text-slate-400">Currency pair discovery, exchange-rate context and planned technical analysis coverage.</p>
                <Link href="/markets" className="mt-3 inline-block text-xs font-bold text-purple-300">Explore forex →</Link>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-white/[0.04] p-5 sm:p-6">
            <p className="text-[10px] font-bold uppercase tracking-[0.2em] text-cyan-300">Research workflow</p>
            <h2 className="mt-2 text-xl font-bold text-white">From discovery to risk</h2>
            <div className="mt-5 space-y-4">
              {[
                ["01", "Discover", "Find instruments and market context."],
                ["02", "Analyse", "Review technical studies and signals."],
                ["03", "Evaluate", "Explore strategy testing and reports."],
                ["04", "Protect", "Understand exposure and risk."],
              ].map(([number, title, description]) => (
                <div key={number} className="flex gap-3">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-purple-500/15 text-xs font-bold text-purple-300">{number}</span>
                  <div><h3 className="text-sm font-bold text-white">{title}</h3><p className="mt-1 text-xs leading-5 text-slate-400">{description}</p></div>
                </div>
              ))}
            </div>
          </div>
        </section>
        
        {/* LIVE SIGNALS */}
        <section id="signals" className="scroll-mt-8">
          <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-cyan-300">Experimental analysis</p>
              <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">Live Signals</h2>
              <p className="mt-2 text-sm text-slate-400">Existing 4-hour crypto strategy analysis using closed candles.</p>
            </div>
            <Link href="/signals" className="text-sm font-bold text-cyan-300 hover:text-cyan-200">View All Signals →</Link>
          </div>

          <div className="mb-3 flex gap-2 overflow-x-auto pb-2">
            {["All Signals", "BUY", "SELL", "WAIT", "NO TRADE", "Crypto", "Forex"].map((filter, index) => (
              <span
                key={filter}
                className={`whitespace-nowrap rounded-full px-3 py-2 text-[10px] font-bold ${
                  index === 0
                    ? "bg-gradient-to-r from-purple-500 to-blue-500 text-white"
                    : "border border-white/10 bg-white/[0.04] text-slate-300"
                }`}
              >
                {filter}
              </span>
            ))}
          </div>

          <div className="overflow-hidden rounded-2xl border border-white/10 bg-[#0b0b24] p-3 sm:p-4">
            <LiveSignals />
          </div>
        </section>

        {/* WORKSPACE */}
        <section>
          <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-cyan-300">Platform navigation</p>
              <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">UTIS Workspace</h2>
              <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
                Access every major UTIS research module from one place. Module availability depends on its current integration status.
              </p>
            </div>
            <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-xs font-semibold text-slate-400">
              11 dedicated workspaces
            </span>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
            {workspaceLinks.map((item) => (
              <article
                key={item.number}
                className="group flex flex-col rounded-2xl border border-white/10 bg-white/[0.04] p-4 transition duration-200 hover:-translate-y-1 hover:border-cyan-400/30 hover:bg-white/[0.07] sm:p-5"
              >
                <div className="flex items-center justify-between gap-3">
                  <span className="text-xs font-black tracking-widest text-purple-300">{item.number}</span>
                  <span className="text-[9px] font-bold tracking-[0.13em] text-cyan-300">{item.category}</span>
                </div>
                <h3 className="mt-4 text-lg font-bold text-white">{item.title}</h3>
                <p className="mt-2 min-h-[60px] text-xs leading-6 text-slate-400">{item.description}</p>
                <div className="mt-4 border-t border-white/10 pt-3">
                  <Link
                    href={item.href}
                    className="inline-flex items-center gap-2 text-xs font-bold text-cyan-300 transition group-hover:gap-3 group-hover:text-cyan-200"
                  >
                    {item.label}<span aria-hidden="true">→</span>
                  </Link>
                </div>
              </article>
            ))}
          </div>
        </section>

        {/* SYSTEM MODULES */}
        <section>
          <div className="mb-5">
            <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-cyan-300">Infrastructure overview</p>
            <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">System Modules</h2>
            <p className="mt-2 text-sm text-slate-400">A transparent view of the current analytical capabilities.</p>
          </div>

          <div className="overflow-hidden rounded-2xl border border-white/10 bg-white/[0.04]">
            {systemModules.map((module, index) => (
              <Link
                key={module.title}
                href={module.href}
                className={`flex flex-col gap-3 p-4 transition hover:bg-white/[0.04] sm:flex-row sm:items-center sm:justify-between sm:p-5 ${
                  index !== systemModules.length - 1 ? "border-b border-white/10" : ""
                }`}
              >
                <div className="max-w-2xl">
                  <h3 className="text-sm font-bold text-white">{module.title}</h3>
                  <p className="mt-1 text-xs leading-5 text-slate-400">{module.description}</p>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  <StatusDot
                    color={
                      module.status === "External data"
                        ? "bg-emerald-400"
                        : module.status === "Experimental"
                          ? "bg-amber-400"
                          : "bg-slate-500"
                    }
                  />
                  <span className="text-xs font-semibold text-slate-300">{module.status}</span>
                  <span className="ml-2 text-slate-500" aria-hidden="true">→</span>
                </div>
              </Link>
            ))}
          </div>
        </section>

        {/* STRATEGY AND BACKTESTING */}
        <section>
          <div className="relative overflow-hidden rounded-3xl border border-purple-400/20 bg-gradient-to-br from-[#21134a] via-[#11152e] to-[#0b1020] p-5 sm:p-8">
            <div className="pointer-events-none absolute -right-16 -top-20 h-64 w-64 rounded-full bg-purple-500/15 blur-3xl" />
            <div className="relative grid gap-6 lg:grid-cols-[1fr_auto] lg:items-center">
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-cyan-300">Research. Validate. Manage risk.</p>
                <h2 className="mt-3 max-w-2xl text-2xl font-black text-white sm:text-3xl">
                  Build a more structured approach to market analysis.
                </h2>
                <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-300">
                  Explore strategy methodologies, configure historical testing parameters and review the risk analytics framework within UTIS.
                </p>
              </div>
              <div className="flex flex-wrap gap-3 lg:flex-col">
                <Link href="/strategies" className="rounded-xl bg-gradient-to-r from-purple-600 to-blue-600 px-5 py-3 text-center text-sm font-bold text-white transition hover:brightness-110">
                  Explore Strategies
                </Link>
                <Link href="/backtesting" className="rounded-xl border border-white/15 bg-white/[0.05] px-5 py-3 text-center text-sm font-semibold text-white transition hover:bg-white/10">
                  Open Backtesting Lab
                </Link>
              </div>
            </div>
          </div>
        </section>

        {/* DISCLAIMER */}
        <section className="rounded-2xl border border-amber-400/20 bg-amber-400/[0.05] p-4 sm:p-6">
          <div className="flex items-start gap-3">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-amber-400/10 text-lg font-bold text-amber-300">!</span>
            <div>
              <h2 className="font-bold text-amber-200">Risk, Data and Research Disclaimer</h2>
              <p className="mt-2 text-xs leading-6 text-slate-400 sm:text-sm">
                UTIS is an analytical research platform and does not execute trades. External market data may be delayed, incomplete or unavailable. Current browser-side signals are experimental and limited to the supported crypto instruments and strategy implementation. Forex signal generation, portfolio risk calculations, verified backtesting results and production performance reporting require further integration and validation. Nothing on this platform guarantees profitability or removes the risk of financial loss. Always conduct independent research before making financial decisions.
              </p>
            </div>
          </div>
        </section>

        {/* FOOTER */}
        <footer className="border-t border-white/10 pt-6">
          <div className="flex flex-col gap-3 text-xs text-slate-400 sm:flex-row sm:items-center sm:justify-between">
            <p>Universal Trading Intelligence System</p>
            <p>Crypto Intelligence · Forex Intelligence · Technical Analysis · Risk Research</p>
            <Link href="/markets" className="font-semibold text-cyan-300 hover:text-cyan-200">
              Explore UTIS →
            </Link>
          </div>
          <p className="mt-4 text-center text-[10px] text-slate-500">
            UTIS • Signals Only • No Wallet • No Balance • Trade on your own broker
          </p>
        </footer>
      </div>
    </main>
  );
}
