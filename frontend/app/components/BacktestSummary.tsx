
export type BacktestSummaryData = {
  totalTrades: number;
  winningTrades: number;
  losingTrades: number;
  winRate: number;
  profitFactor: number | null;
  expectancyR: number;
  maxDrawdownPercent: number;
  netReturnPercent: number;
  period: string;
  strategyName: string;
  market: string;
  isSample: boolean;
};

type BacktestSummaryProps = {
  report?: BacktestSummaryData | null;
};

function formatNumber(value: number, digits = 2): string {
  if (!Number.isFinite(value)) {
    return "N/A";
  }

  return value.toFixed(digits);
}

function formatPercent(value: number): string {
  if (!Number.isFinite(value)) {
    return "N/A";
  }

  return `${value > 0 ? "+" : ""}${value.toFixed(2)}%`;
}

function MetricCard({
  label,
  value,
  description,
  valueClass = "text-white",
}: {
  label: string;
  value: string;
  description: string;
  valueClass?: string;
}) {
  return (
    <article className="rounded-xl border border-white/10 bg-[#111827] p-5">
      <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
        {label}
      </p>

      <p className={`mt-3 text-2xl font-extrabold ${valueClass}`}>
        {value}
      </p>

      <p className="mt-2 text-xs leading-5 text-slate-500">
        {description}
      </p>
    </article>
  );
}

function EmptyState() {
  return (
    <div className="rounded-2xl border border-dashed border-white/15 bg-[#111827] p-8 text-center">
      <h3 className="text-lg font-bold text-white">
        No Backtest Report Available
      </h3>

      <p className="mx-auto mt-3 max-w-xl text-sm leading-6 text-slate-400">
        No completed backtesting report has been connected
        to this dashboard yet. Metrics will appear here when
        validated report data becomes available.
      </p>
    </div>
  );
}

export default function BacktestSummary({
  report = null,
}: BacktestSummaryProps) {
  if (!report) {
    return (
      <section className="mx-auto w-full max-w-6xl px-4 py-10">
        <header className="mb-6">
          <p className="text-xs font-bold uppercase tracking-wider text-emerald-400">
            UTIS Performance Analytics
          </p>

          <h2 className="mt-2 text-2xl font-extrabold text-white">
            Backtesting Summary
          </h2>
        </header>

        <EmptyState />
      </section>
    );
  }

  const values = [
    report.totalTrades,
    report.winningTrades,
    report.losingTrades,
    report.winRate,
    report.expectancyR,
    report.maxDrawdownPercent,
    report.netReturnPercent,
  ];

  const validReport =
    values.every(Number.isFinite) &&
    report.totalTrades >= 0 &&
    report.winningTrades >= 0 &&
    report.losingTrades >= 0 &&
    report.winningTrades + report.losingTrades <= report.totalTrades &&
    report.winRate >= 0 &&
    report.winRate <= 100 &&
    report.maxDrawdownPercent >= 0;

  if (!validReport) {
    return (
      <section className="mx-auto w-full max-w-6xl px-4 py-10">
        <h2 className="mb-4 text-2xl font-extrabold text-white">
          Backtesting Summary
        </h2>

        <div className="rounded-xl border border-red-400/20 bg-red-400/5 p-5">
          <p className="text-sm font-semibold text-red-300">
            Invalid backtesting report
          </p>

          <p className="mt-2 text-xs leading-6 text-slate-400">
            The supplied report contains missing or invalid
            metric values and cannot be displayed safely.
          </p>
        </div>
      </section>
    );
  }

  const returnClass =
    report.netReturnPercent > 0
      ? "text-emerald-400"
      : report.netReturnPercent < 0
        ? "text-red-400"
        : "text-slate-300";

  const profitFactor =
    report.profitFactor === null
      ? "N/A"
      : Number.isFinite(report.profitFactor) &&
          report.profitFactor >= 0
        ? formatNumber(report.profitFactor)
        : "N/A";

  return (
    <section className="mx-auto w-full max-w-6xl px-4 py-10">
      <header className="mb-8">
        <p className="text-xs font-bold uppercase tracking-wider text-emerald-400">
          UTIS Performance Analytics
        </p>

        <h2 className="mt-2 text-2xl font-extrabold text-white sm:text-3xl">
          Backtesting Summary
        </h2>

        <p className="mt-3 text-sm leading-6 text-slate-400">
          Historical strategy performance metrics. Past
          backtesting results do not guarantee future results.
        </p>
      </header>

      {report.isSample && (
        <div className="mb-6 rounded-xl border border-amber-400/20 bg-amber-400/5 p-4">
          <p className="text-sm font-bold text-amber-400">
            Sample Data — Not a Real Backtest
          </p>

          <p className="mt-1 text-xs leading-5 text-slate-400">
            These figures are illustrative only and must not
            be treated as actual strategy performance.
          </p>
        </div>
      )}

      <div className="mb-6 rounded-xl border border-white/10 bg-[#111827] p-5">
        <div className="grid gap-4 sm:grid-cols-3">
          <div>
            <p className="text-xs text-slate-500">Strategy</p>
            <p className="mt-1 font-bold text-white">
              {report.strategyName || "Unnamed Strategy"}
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Market</p>
            <p className="mt-1 font-bold text-white">
              {report.market || "Not specified"}
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Test Period</p>
            <p className="mt-1 font-bold text-white">
              {report.period || "Not specified"}
            </p>
          </div>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <MetricCard
          label="Total Trades"
          value={formatNumber(report.totalTrades, 0)}
          description="Number of trades included in the report."
        />

        <MetricCard
          label="Win Rate"
          value={`${formatNumber(report.winRate)}%`}
          description="Winning trades as a percentage of total trades."
        />

        <MetricCard
          label="Profit Factor"
          value={profitFactor}
          description="Gross profit divided by gross loss. Undefined when there are no losses."
        />

        <MetricCard
          label="Expectancy"
          value={`${formatNumber(report.expectancyR)} R`}
          description="Average expected result per trade, expressed in R multiples."
          valueClass={
            report.expectancyR > 0
              ? "text-emerald-400"
              : report.expectancyR < 0
                ? "text-red-400"
                : "text-slate-300"
          }
        />

        <MetricCard
          label="Maximum Drawdown"
          value={`${formatNumber(report.maxDrawdownPercent)}%`}
          description="Largest peak-to-trough equity decline."
          valueClass="text-amber-400"
        />

        <MetricCard
          label="Net Return"
          value={formatPercent(report.netReturnPercent)}
          description="Reported net return after applicable backtesting costs."
          valueClass={returnClass}
        />
      </div>

      <div className="mt-6 rounded-xl border border-white/10 bg-[#111827] p-5">
        <h3 className="text-sm font-bold text-white">
          Trade Breakdown
        </h3>

        <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-3">
          <div>
            <p className="text-xs text-slate-500">Winning Trades</p>
            <p className="mt-1 text-xl font-bold text-emerald-400">
              {formatNumber(report.winningTrades, 0)}
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Losing Trades</p>
            <p className="mt-1 text-xl font-bold text-red-400">
              {formatNumber(report.losingTrades, 0)}
            </p>
          </div>

          <div>
            <p className="text-xs text-slate-500">Unclassified Trades</p>
            <p className="mt-1 text-xl font-bold text-slate-300">
              {formatNumber(
                report.totalTrades -
                  report.winningTrades -
                  report.losingTrades,
                0
              )}
            </p>
          </div>
        </div>
      </div>

      <p className="mt-6 text-xs leading-6 text-slate-500">
        Backtesting is a historical simulation. Results depend
        on data quality, execution assumptions, fees, spread
        and slippage. They do not guarantee future performance.
      </p>
    </section>
  );
                       }
        
