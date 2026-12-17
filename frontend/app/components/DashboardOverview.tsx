
import Link from "next/link";

const overviewItems = [
  {
    number: "01",
    title: "Crypto Markets",
    description:
      "Explore cryptocurrency prices and available market pairs.",
    detail: "Market data",
    href: "/markets",
    action: "Open Markets",
  },
  {
    number: "02",
    title: "Forex Markets",
    description:
      "Explore foreign exchange market information and currency pairs.",
    detail: "Currency analysis",
    href: "/markets",
    action: "Explore Forex",
  },
  {
    number: "03",
    title: "Trading Signals",
    description:
      "Review experimental BUY, SELL, WAIT and NO TRADE analysis.",
    detail: "Experimental analysis",
    href: "/signals",
    action: "View Signals",
  },
  {
    number: "04",
    title: "Strategy Library",
    description:
      "Explore the trading strategies and analytical methods used by UTIS.",
    detail: "Strategy research",
    href: "/strategies",
    action: "View Strategies",
  },
  {
    number: "05",
    title: "Backtesting",
    description:
      "Explore historical strategy testing and performance measurements.",
    detail: "Historical testing",
    href: "/backtesting",
    action: "View Backtesting",
  },
  {
    number: "06",
    title: "Risk Awareness",
    description:
      "Understand trade risk, market volatility and the importance of risk management.",
    detail: "Risk management",
    href: "/signals",
    action: "Review Analysis",
  },
];

export default function DashboardOverview() {
  return (
    <section
      aria-labelledby="dashboard-overview-title"
      className="mx-auto w-full max-w-7xl px-5 py-12 sm:px-8"
    >
      <div className="mb-8">
        <p className="text-sm font-bold uppercase tracking-[0.2em] text-emerald-400">
          PLATFORM OVERVIEW
        </p>

        <h2
          id="dashboard-overview-title"
          className="mt-3 text-3xl font-extrabold text-white sm:text-4xl"
        >
          Your Trading Intelligence Hub
        </h2>

        <p className="mt-3 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
          Access the main features of the Universal Trading
          Intelligence System from one place.
        </p>
      </div>

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {overviewItems.map((item) => (
          <article
            key={item.number}
            className="flex flex-col rounded-2xl border border-white/10 bg-[#111827] p-6 transition hover:border-emerald-400/40"
          >
            <div className="flex items-center justify-between gap-3">
              <span className="text-sm font-bold text-emerald-400">
                {item.number}
              </span>

              <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs text-slate-400">
                {item.detail}
              </span>
            </div>

            <h3 className="mt-5 text-xl font-bold text-white">
              {item.title}
            </h3>

            <p className="mt-3 flex-1 text-sm leading-7 text-slate-400">
              {item.description}
            </p>

            <Link
              href={item.href}
              className="mt-6 inline-flex items-center font-semibold text-emerald-400 transition hover:text-emerald-300"
            >
              {item.action}
              <span className="ml-2" aria-hidden="true">
                →
              </span>
            </Link>
          </article>
        ))}
      </div>

      <div className="mt-8 rounded-2xl border border-amber-400/20 bg-amber-400/5 p-5">
        <h3 className="font-bold text-amber-300">
          Important Information
        </h3>

        <p className="mt-2 text-sm leading-7 text-slate-400">
          UTIS is an analytical and research platform. Market data
          availability may vary, and experimental signals or
          historical backtesting results do not guarantee future
          performance. UTIS does not execute live trades.
        </p>
      </div>
    </section>
  );
      }
                
