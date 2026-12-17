
type StrategyStatus = "experimental" | "planned";

type Strategy = {
  id: string;
  name: string;
  category: string;
  markets: string[];
  timeframes: string[];
  description: string;
  methodology: string;
  status: StrategyStatus;
};

const STRATEGIES: Strategy[] = [
  {
    id: "trend-pullback",
    name: "Trend Pullback",
    category: "Trend Following",
    markets: ["Crypto"],
    timeframes: ["4H"],
    description:
      "Identifies potential trend continuation after a pullback and confirmation.",
    methodology:
      "Uses EMA 20, EMA 50, RSI and recent candle structure.",
    status: "experimental",
  },
  {
    id: "moving-average-crossover",
    name: "Moving Average Crossover",
    category: "Trend Following",
    markets: ["Crypto", "Forex"],
    timeframes: ["1H", "4H", "1D"],
    description:
      "Studies changes in trend direction through moving average crossovers.",
    methodology:
      "Compares faster and slower moving averages to identify possible momentum shifts.",
    status: "planned",
  },
  {
    id: "rsi-reversal",
    name: "RSI Reversal",
    category: "Momentum",
    markets: ["Crypto", "Forex"],
    timeframes: ["15M", "1H", "4H"],
    description:
      "Examines momentum conditions that may indicate a possible reversal.",
    methodology:
      "Uses RSI readings with price action confirmation.",
    status: "planned",
  },
  {
    id: "macd-momentum",
    name: "MACD Momentum",
    category: "Momentum",
    markets: ["Crypto", "Forex"],
    timeframes: ["1H", "4H", "1D"],
    description:
      "Studies momentum changes and possible trend strength.",
    methodology:
      "Uses MACD line, signal line and histogram behaviour.",
    status: "planned",
  },
  {
    id: "bollinger-breakout",
    name: "Bollinger Breakout",
    category: "Volatility",
    markets: ["Crypto", "Forex"],
    timeframes: ["1H", "4H"],
    description:
      "Examines price movement around volatility bands for potential breakout conditions.",
    methodology:
      "Uses Bollinger Bands with price and volatility confirmation.",
    status: "planned",
  },
  {
    id: "atr-volatility",
    name: "ATR Volatility Analysis",
    category: "Risk Analysis",
    markets: ["Crypto", "Forex"],
    timeframes: ["1H", "4H", "1D"],
    description:
      "Measures market volatility to support stop-loss and risk analysis.",
    methodology:
      "Uses Average True Range to estimate recent price movement.",
    status: "planned",
  },
];

function StrategyCard({ strategy }: { strategy: Strategy }) {
  const experimental = strategy.status === "experimental";

  return (
    <article className="rounded-2xl border border-white/10 bg-[#111827] p-5 transition hover:border-emerald-400/30">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-emerald-400">
            {strategy.category}
          </p>

          <h3 className="mt-2 text-lg font-extrabold text-white">
            {strategy.name}
          </h3>
        </div>

        <span
          className={`rounded-full px-3 py-1 text-xs font-bold ${
            experimental
              ? "bg-amber-400/10 text-amber-400"
              : "bg-slate-400/10 text-slate-300"
          }`}
        >
          {experimental ? "Experimental" : "Planned"}
        </span>
      </div>

      <p className="mt-4 text-sm leading-6 text-slate-400">
        {strategy.description}
      </p>

      <div className="mt-5 border-t border-white/10 pt-4">
        <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          Methodology
        </p>

        <p className="mt-2 text-sm leading-6 text-slate-300">
          {strategy.methodology}
        </p>
      </div>

      <div className="mt-5 flex flex-wrap gap-2">
        {strategy.markets.map((market) => (
          <span
            key={market}
            className="rounded-lg bg-white/5 px-3 py-1 text-xs text-slate-300"
          >
            {market}
          </span>
        ))}

        {strategy.timeframes.map((timeframe) => (
          <span
            key={timeframe}
            className="rounded-lg bg-emerald-400/10 px-3 py-1 text-xs text-emerald-300"
          >
            {timeframe}
          </span>
        ))}
      </div>
    </article>
  );
}

export default function StrategyLibrary() {
  const experimentalCount = STRATEGIES.filter(
    (strategy) => strategy.status === "experimental"
  ).length;

  const plannedCount = STRATEGIES.filter(
    (strategy) => strategy.status === "planned"
  ).length;

  return (
    <section className="mx-auto w-full max-w-6xl px-4 py-10">
      <header className="mb-8">
        <p className="text-xs font-bold uppercase tracking-[0.2em] text-emerald-400">
          UTIS Strategy Engine
        </p>

        <h2 className="mt-3 text-3xl font-extrabold text-white">
          Strategy Library
        </h2>

        <p className="mt-3 max-w-3xl text-sm leading-7 text-slate-400">
          Explore the strategy families planned for the
          Universal Trading Intelligence System. Each strategy
          must undergo implementation, testing and validation
          before being considered production-ready.
        </p>
      </header>

      <div className="mb-8 grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-white/10 bg-[#111827] p-4">
          <p className="text-xs text-slate-500">
            Total strategies listed
          </p>
          <p className="mt-2 text-2xl font-extrabold text-white">
            {STRATEGIES.length}
          </p>
        </div>

        <div className="rounded-xl border border-amber-400/20 bg-[#111827] p-4">
          <p className="text-xs text-slate-500">
            Experimental
          </p>
          <p className="mt-2 text-2xl font-extrabold text-amber-400">
            {experimentalCount}
          </p>
        </div>

        <div className="rounded-xl border border-white/10 bg-[#111827] p-4">
          <p className="text-xs text-slate-500">
            Planned
          </p>
          <p className="mt-2 text-2xl font-extrabold text-slate-300">
            {plannedCount}
          </p>
        </div>
      </div>

      <div className="grid gap-5 md:grid-cols-2">
        {STRATEGIES.map((strategy) => (
          <StrategyCard
            key={strategy.id}
            strategy={strategy}
          />
        ))}
      </div>

      <div className="mt-8 rounded-xl border border-amber-400/20 bg-amber-400/5 p-5">
        <h3 className="text-sm font-bold text-amber-400">
          Strategy Validation Notice
        </h3>

        <p className="mt-2 text-xs leading-6 text-slate-400">
          A strategy appearing in this library does not mean
          it is fully implemented, profitable or approved for
          live trading. Planned strategies are descriptions
          only. Experimental strategies require further
          backtesting, out-of-sample validation and paper
          trading before production use.
        </p>
      </div>
    </section>
  );
  }
