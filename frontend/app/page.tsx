import Link from "next/link";
import LiveMarket from "./components/LiveMarket";
import LiveSignals from "./components/LiveSignals";

const workspaceLinks = [
  {
    number: "01",
    title: "Markets",
    description:
      "Explore cryptocurrency and forex instruments with available external market data.",
    href: "/markets",
    label: "Explore markets",
    category: "MARKET INTELLIGENCE",
  },
  {
    number: "02",
    title: "Market Screener",
    description:
      "Filter and discover instruments using the available market directory.",
    href: "/market-screener",
    label: "Open screener",
    category: "DISCOVERY",
  },
  {
    number: "03",
    title: "Asset Details",
    description:
      "Open individual instrument profiles and review available analysis modules.",
    href: "/asset-details",
    label: "View assets",
    category: "INSTRUMENT RESEARCH",
  },
  {
    number: "04",
    title: "Technical Analysis",
    description:
      "Explore technical indicators, study categories and analysis configuration.",
    href: "/technical-analysis",
    label: "Open analysis",
    category: "TECHNICAL STUDIES",
  },
  {
    number: "05",
    title: "Trading Signals",
    description:
      "Review available experimental BUY, SELL, WAIT and NO TRADE analysis.",
    href: "/signals",
    label: "View signals",
    category: "SIGNAL INTELLIGENCE",
  },
  {
    number: "06",
    title: "Signal History",
    description:
      "Access the planned signal archive and historical outcome workspace.",
    href: "/signal-history",
    label: "Open history",
    category: "SIGNAL RECORDS",
  },
  {
    number: "07",
    title: "Strategy Library",
    description:
      "Explore the UTIS strategy catalogue and implementation status.",
    href: "/strategies",
    label: "Browse strategies",
    category: "STRATEGY RESEARCH",
  },
  {
    number: "08",
    title: "Strategy Details",
    description:
      "Review strategy methodology, rules and validation information.",
    href: "/strategy-details",
    label: "View details",
    category: "STRATEGY CONFIGURATION",
  },
  {
    number: "09",
    title: "Backtesting Lab",
    description:
      "Configure historical testing parameters for supported strategy research.",
    href: "/backtesting",
    label: "Open backtesting",
    category: "HISTORICAL TESTING",
  },
  {
    number: "10",
    title: "Performance Reports",
    description:
      "Explore the planned performance reporting and strategy comparison workspace.",
    href: "/performance-reports",
    label: "View reports",
    category: "PERFORMANCE",
  },
  {
    number: "11",
    title: "Risk Analytics",
    description:
      "Explore portfolio exposure, downside risk and risk management modules.",
    href: "/risk-analytics",
    label: "Open risk analytics",
    category: "RISK INTELLIGENCE",
  },
];

const systemModules = [
  {
    title: "Market Intelligence",
    status: "External data",
    description:
      "Market information from connected public data providers where available.",
    href: "/markets",
  },
  {
    title: "Analysis Infrastructure",
    status: "Integration in progress",
    description:
      "Technical indicators and analytical studies across supported markets.",
    href: "/technical-analysis",
  },
  {
    title: "Signal Intelligence",
    status: "Experimental",
    description:
      "Existing browser-side crypto strategy analysis using closed candles.",
    href: "/signals",
  },
  {
    title: "Risk Management",
    status: "Integration pending",
    description:
      "Portfolio risk and exposure modules awaiting connected portfolio data.",
    href: "/risk-analytics",
  },
];

function StatusDot({ color = "bg-emerald-400" }: { color?: string }) {
  return (
    <span
      className={`inline-block h-2 w-2 rounded-full ${color}`}
      aria-hidden="true"
    />
  );
}

function OverviewCard({
  label,
  value,
  description,
  status,
}: {
  label: string;
  value: string;
  description: string;
  status: string;
}) {
  return (
    <div className="rounded-2xl border border-white/10 bg-[#111827] p-5 transition hover:border-emerald-400/30">
      <div className="flex items-center justify-between gap-3">
        <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
          {label}
        </p>
        <span className="rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1 text-[10px] font-semibold text-slate-400">
          {status}
        </span>
      </div>
      <p className="mt-5 text-3xl font-black tracking-tight text-white">
        {value}
      </p>
      <p className="mt-2 text-xs leading-5 text-slate-500">
        {description}
      </p>
    </div>
  );
}

export default function HomePage() {
  return (
    <main className="min-h-screen overflow-hidden bg-[#080b14] text-slate-200">
      <section className="relative border-b border-white/10 bg-gradient-to-br from-[#111c2e] via-[#0b1020] to-[#080b14]">
        <div className="pointer-events-none absolute -right-32 -top-32 h-[480px] w-[480px] rounded-full bg-emerald-400/[0.07] blur-3xl" />
        <div className="pointer-events-none absolute -bottom-40 left-1/4 h-[400px] w-[400px] rounded-full bg-violet-500/[0.08] blur-3xl" />

        <div className="relative mx-auto max-w-7xl px-5 py-12 sm:px-8 sm:py-16 lg:py-20">
          <div className="flex flex-wrap items-center gap-3">
            <span className="inline-flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-[0.18em] text-emerald-300">
              <StatusDot />
              Universal Trading Intelligence System
            </span>
            <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-400">
              Crypto + Forex
            </span>
          </div>

          <div className="mt-9 grid items-end gap-10 lg:grid-cols-[1fr_300px]">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.28em] text-emerald-300">
                Intelligence at every level
              </p>

              <h1 className="mt-4 max-w-4xl text-4xl font-black leading-[1.08] tracking-tight text-white sm:text-5xl lg:text-7xl">
                See the market.
                <span className="block bg-gradient-to-r from-emerald-300 to-emerald-500 bg-clip-text text-transparent">
                  Understand the risk.
                </span>
              </h1>

              <p className="mt-6 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
                A unified intelligence workspace for cryptocurrency
                and forex research. Explore market data, technical
                studies, experimental signals, strategy frameworks,
                backtesting and risk analytics.
              </p>

              <div className="mt-8 flex flex-wrap gap-3">
                <Link
                  href="/markets"
                  className="rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
                >
                  Explore Markets
                </Link>
                <Link
                  href="/technical-analysis"
                  className="rounded-xl border border-white/15 bg-white/[0.04] px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
                >
                  Technical Analysis
                </Link>
                <Link
                  href="/risk-analytics"
                  className="rounded-xl border border-white/15 bg-white/[0.04] px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
                >
                  Risk Workspace
                </Link>
              </div>
            </div>

            <div className="rounded-2xl border border-white/10 bg-black/20 p-5 backdrop-blur-sm">
              <div className="flex items-center justify-between">
                <p className="text-xs font-bold uppercase tracking-wider text-slate-400">
                  Platform status
                </p>
                <StatusDot color="bg-amber-400" />
              </div>
              <p className="mt-4 text-2xl font-black text-white">
                Intelligence
              </p>
              <p className="mt-1 text-sm font-semibold text-emerald-300">
                Workspace
              </p>
              <div className="my-5 h-px bg-white/10" />
              <div className="space-y-3 text-xs">
                <div className="flex justify-between gap-3">
                  <span className="text-slate-500">Market coverage</span>
                  <span className="font-semibold text-slate-200">
                    Crypto + Forex
                  </span>
                </div>
                <div className="flex justify-between gap-3">
                  <span className="text-slate-500">Trade execution</span>
                  <span className="font-semibold text-slate-200">
                    Not supported
                  </span>
                </div>
                <div className="flex justify-between gap-3">
                  <span className="text-slate-500">Data integration</span>
                  <span className="font-semibold text-amber-300">
                    In progress
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <div className="mx-auto max-w-7xl space-y-14 px-5 py-12 sm:px-8 lg:py-16">
        <section>
          <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-[0.22em] text-emerald-300">
                System overview
              </p>
              <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">
                Intelligence at a glance
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                Current platform data availability and integration status.
              </p>
            </div>
            <span className="text-xs text-slate-500">
              No fabricated performance metrics
            </span>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <OverviewCard
              label="Market Instruments"
              value="—"
              description="Live instrument coverage is provider-dependent."
              status="External data"
            />
            <OverviewCard
              label="Active Signals"
              value="—"
              description="Signal counts require a connected signal service."
              status="Experimental"
            />
            <OverviewCard
              label="Strategy Performance"
              value="—"
              description="Verified performance reports are not connected."
              status="Pending"
            />
            <OverviewCard
              label="Portfolio Risk"
              value="—"
              description="Portfolio and position data are not connected."
              status="Pending"
            />
          </div>
        </section>

        <section className="grid gap-5 lg:grid-cols-[1.3fr_0.7fr]">
          <div className="rounded-2xl border border-white/10 bg-[#111827] p-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-[11px] font-bold uppercase tracking-[0.2em] text-emerald-300">
                  Unified market coverage
                </p>
                <h2 className="mt-2 text-xl font-bold text-white">
                  Two markets. One intelligence workspace.
                </h2>
              </div>
              <Link
                href="/markets"
                className="text-xs font-bold text-emerald-300 hover:text-emerald-200"
              >
                Open markets →
              </Link>
            </div>

            <div className="mt-6 grid gap-3 sm:grid-cols-2">
              <div className="rounded-xl border border-white/10 bg-gradient-to-br from-emerald-400/[0.09] to-transparent p-5">
                <p className="text-xs font-bold uppercase tracking-wider text-emerald-300">
                  Digital assets
                </p>
                <h3 className="mt-3 text-2xl font-black text-white">
                  Crypto
                </h3>
                <p className="mt-2 text-xs leading-6 text-slate-400">
                  Cryptocurrency market research, instrument discovery
                  and experimental technical signals.
                </p>
                <Link
                  href="/markets"
                  className="mt-4 inline-block text-xs font-bold text-emerald-300"
                >
                  Explore crypto →
                </Link>
              </div>

              <div className="rounded-xl border border-white/10 bg-gradient-to-br from-violet-400/[0.09] to-transparent p-5">
                <p className="text-xs font-bold uppercase tracking-wider text-violet-300">
                  Global currencies
                </p>
                <h3 className="mt-3 text-2xl font-black text-white">
                  Forex
                </h3>
                <p className="mt-2 text-xs leading-6 text-slate-400">
                  Currency pair discovery, exchange-rate context
                  and planned technical analysis coverage.
                </p>
                <Link
                  href="/markets"
                  className="mt-4 inline-block text-xs font-bold text-violet-300"
                >
                  Explore forex →
                </Link>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-[#111827] p-6">
            <p className="text-[11px] font-bold uppercase tracking-[0.2em] text-emerald-300">
              Research workflow
            </p>
            <h2 className="mt-2 text-xl font-bold text-white">
              From discovery to risk
            </h2>

            <div className="mt-6 space-y-5">
              {[
                ["01", "Discover", "Find instruments and market context."],
                ["02", "Analyse", "Review technical studies and signals."],
                ["03", "Evaluate", "Explore strategy testing and reports."],
                ["04", "Protect", "Understand exposure and risk."],
              ].map(([number, title, description]) => (
                <div key={number} className="flex gap-3">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-emerald-400/10 text-xs font-bold text-emerald-300">
                    {number}
                  </span>
                  <div>
                    <h3 className="text-sm font-bold text-white">
                      {title}
                    </h3>
                    <p className="mt-1 text-xs leading-5 text-slate-500">
                      {description}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
                <section id="live-markets" className="scroll-mt-8">
          <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-[0.22em] text-emerald-300">
                External market feeds
              </p>
              <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">
                Live Market Overview
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                Available cryptocurrency and currency exchange-rate data.
              </p>
            </div>
            <Link
              href="/markets"
              className="text-sm font-bold text-emerald-300 hover:text-emerald-200"
            >
              Full market directory →
            </Link>
          </div>

          <LiveMarket />
        </section>

        <section id="signals" className="scroll-mt-8">
          <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-[0.22em] text-emerald-300">
                Experimental analysis
              </p>
              <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">
                Signal Intelligence
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                Existing 4-hour crypto strategy analysis using closed candles.
              </p>
            </div>
            <Link
              href="/signals"
              className="text-sm font-bold text-emerald-300 hover:text-emerald-200"
            >
              Full signals workspace →
            </Link>
          </div>

          <div className="rounded-2xl border border-white/10 bg-[#0b1020] p-2 sm:p-4">
            <LiveSignals />
          </div>
        </section>

        <section>
          <div className="mb-6 flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-[0.22em] text-emerald-300">
                Platform navigation
              </p>
              <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">
                Your Intelligence Workspace
              </h2>
              <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
                Access every major UTIS research module from one place.
                Module availability depends on its current integration status.
              </p>
            </div>
            <span className="rounded-full border border-white/10 bg-white/[0.03] px-3 py-1.5 text-xs font-semibold text-slate-400">
              11 dedicated workspaces
            </span>
          </div>

          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            {workspaceLinks.map((item) => (
              <article
                key={item.number}
                className="group flex flex-col rounded-2xl border border-white/10 bg-[#111827] p-5 transition duration-200 hover:-translate-y-1 hover:border-emerald-400/30 hover:bg-[#151f30]"
              >
                <div className="flex items-center justify-between gap-3">
                  <span className="text-xs font-black tracking-widest text-emerald-300">
                    {item.number}
                  </span>
                  <span className="text-[9px] font-bold tracking-[0.13em] text-slate-500">
                    {item.category}
                  </span>
                </div>

                <h3 className="mt-5 text-lg font-bold text-white">
                  {item.title}
                </h3>

                <p className="mt-2 min-h-[66px] text-xs leading-6 text-slate-400">
                  {item.description}
                </p>

                <div className="mt-5 border-t border-white/10 pt-4">
                  <Link
                    href={item.href}
                    className="inline-flex items-center gap-2 text-xs font-bold text-emerald-300 transition group-hover:gap-3 group-hover:text-emerald-200"
                  >
                    {item.label}
                    <span aria-hidden="true">→</span>
                  </Link>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section>
          <div className="mb-6">
            <p className="text-[11px] font-bold uppercase tracking-[0.22em] text-emerald-300">
              Infrastructure overview
            </p>
            <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">
              System Modules
            </h2>
            <p className="mt-2 text-sm text-slate-400">
              A transparent view of the current analytical capabilities.
            </p>
          </div>

          <div className="overflow-hidden rounded-2xl border border-white/10 bg-[#111827]">
            {systemModules.map((module, index) => (
              <Link
                key={module.title}
                href={module.href}
                className={`flex flex-col gap-3 p-5 transition hover:bg-white/[0.03] sm:flex-row sm:items-center sm:justify-between ${
                  index !== systemModules.length - 1
                    ? "border-b border-white/10"
                    : ""
                }`}
              >
                <div className="max-w-2xl">
                  <h3 className="text-sm font-bold text-white">
                    {module.title}
                  </h3>
                  <p className="mt-1 text-xs leading-5 text-slate-500">
                    {module.description}
                  </p>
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
                  <span className="text-xs font-semibold text-slate-400">
                    {module.status}
                  </span>
                  <span className="ml-2 text-slate-500" aria-hidden="true">
                    →
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </section>

        <section>
          <div className="relative overflow-hidden rounded-3xl border border-emerald-400/15 bg-gradient-to-br from-[#10251f] via-[#111827] to-[#111827] p-6 sm:p-9">
            <div className="pointer-events-none absolute -right-20 -top-24 h-64 w-64 rounded-full bg-emerald-400/[0.08] blur-3xl" />

            <div className="relative grid gap-8 lg:grid-cols-[1fr_auto] lg:items-center">
              <div>
                <p className="text-[11px] font-bold uppercase tracking-[0.22em] text-emerald-300">
                  Research. Validate. Manage risk.
                </p>
                <h2 className="mt-3 max-w-2xl text-2xl font-black text-white sm:text-3xl">
                  Build a more structured approach to market analysis.
                </h2>
                <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-400">
                  Explore strategy methodologies, configure historical
                  testing parameters and review the risk analytics
                  framework within UTIS.
                </p>
              </div>

              <div className="flex flex-wrap gap-3 lg:flex-col">
                <Link
                  href="/strategies"
                  className="rounded-xl bg-emerald-400 px-5 py-3 text-center text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
                >
                  Explore Strategies
                </Link>
                <Link
                  href="/backtesting"
                  className="rounded-xl border border-white/15 bg-white/[0.04] px-5 py-3 text-center text-sm font-semibold text-white transition hover:bg-white/10"
                >
                  Open Backtesting Lab
                </Link>
              </div>
            </div>
          </div>
        </section>

        <section className="rounded-2xl border border-amber-400/20 bg-amber-400/[0.05] p-5 sm:p-7">
          <div className="flex items-start gap-4">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-amber-400/10 text-lg font-bold text-amber-300">
              !
            </span>
            <div>
              <h2 className="font-bold text-amber-200">
                Risk, Data and Research Disclaimer
              </h2>
              <p className="mt-2 text-xs leading-6 text-slate-400 sm:text-sm">
                UTIS is an analytical research platform and does not
                execute trades. External market data may be delayed,
                incomplete or unavailable. Current browser-side signals
                are experimental and limited to the supported crypto
                instruments and strategy implementation. Forex signal
                generation, portfolio risk calculations, verified
                backtesting results and production performance reporting
                require further integration and validation. Nothing on
                this platform guarantees profitability or removes the
                risk of financial loss. Always conduct independent
                research before making financial decisions.
              </p>
            </div>
          </div>
        </section>

        <footer className="border-t border-white/10 pt-7">
          <div className="flex flex-col gap-3 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
            <p>
              Universal Trading Intelligence System
            </p>
            <p>
              Crypto Intelligence · Forex Intelligence · Technical Analysis · Risk Research
            </p>
            <Link
              href="/markets"
              className="font-semibold text-emerald-300 hover:text-emerald-200"
            >
              Explore UTIS →
            </Link>
          </div>
        </footer>
      </div>
    </main>
  );
}
