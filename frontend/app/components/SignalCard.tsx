
import type { Signal } from "../../lib/strategy";

type SignalCardProps = {
  symbol: string;
  signal: Signal;
  closedAt?: number | null;
};

const DIRECTION_STYLES: Record<
  Signal["direction"],
  { text: string; background: string; label: string }
> = {
  BUY: {
    text: "text-emerald-400",
    background: "bg-emerald-400/10",
    label: "BUY",
  },
  SELL: {
    text: "text-rose-400",
    background: "bg-rose-400/10",
    label: "SELL",
  },
  WAIT: {
    text: "text-amber-400",
    background: "bg-amber-400/10",
    label: "WAIT",
  },
  NO_TRADE: {
    text: "text-slate-300",
    background: "bg-slate-400/10",
    label: "NO TRADE",
  },
};

function formatPrice(value?: number): string {
  if (value === undefined || !Number.isFinite(value)) {
    return "Not available";
  }

  return value.toLocaleString(undefined, {
    maximumFractionDigits: 8,
  });
}

function calculateRiskReward(signal: Signal): string {
  const { entry, stop, target, direction } = signal;

  if (
    entry === undefined ||
    stop === undefined ||
    target === undefined ||
    !Number.isFinite(entry) ||
    !Number.isFinite(stop) ||
    !Number.isFinite(target)
  ) {
    return "Not available";
  }

  let risk = 0;
  let reward = 0;

  if (direction === "BUY") {
    risk = entry - stop;
    reward = target - entry;
  } else if (direction === "SELL") {
    risk = stop - entry;
    reward = entry - target;
  } else {
    return "Not applicable";
  }

  if (risk <= 0 || reward <= 0) {
    return "Invalid levels";
  }

  return `1:${(reward / risk).toFixed(2)}`;
}

function formatCandleTime(value?: number | null): string {
  if (value === undefined || value === null) {
    return "Not available";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Not available";
  }

  return date.toLocaleString();
}

function Metric({
  label,
  value,
  valueClass = "text-white",
}: {
  label: string;
  value: string;
  valueClass?: string;
}) {
  return (
    <div className="rounded-xl border border-white/10 bg-white/[0.03] p-4">
      <p className="text-xs font-medium text-slate-500">
        {label}
      </p>

      <p
        className={`mt-2 break-words text-sm font-bold ${valueClass}`}
      >
        {value}
      </p>
    </div>
  );
}

export default function SignalCard({
  symbol,
  signal,
  closedAt = null,
}: SignalCardProps) {
  const style = DIRECTION_STYLES[signal.direction];

  const hasTradeLevels =
    signal.entry !== undefined &&
    signal.stop !== undefined &&
    signal.target !== undefined;

  return (
    <article
      className="rounded-2xl border border-white/10 bg-[#111827] p-5 shadow-lg"
      aria-label={`${symbol} ${signal.direction} signal`}
    >
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-widest text-slate-500">
            Trading signal
          </p>

          <h3 className="mt-2 text-xl font-extrabold text-white">
            {symbol}
          </h3>
        </div>

        <span
          className={`rounded-full px-4 py-2 text-xs font-extrabold ${style.text} ${style.background}`}
          aria-label={`Signal direction: ${style.label}`}
        >
          {style.label}
        </span>
      </div>

      <div className="mt-5 rounded-xl border border-white/10 bg-black/10 p-4">
        <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          Strategy explanation
        </p>

        <p className="mt-2 text-sm leading-6 text-slate-300">
          {signal.reason}
        </p>
      </div>

      <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Metric
          label="Entry Price"
          value={formatPrice(signal.entry)}
        />

        <Metric
          label="Stop Loss"
          value={formatPrice(signal.stop)}
          valueClass="text-rose-400"
        />

        <Metric
          label="Take Profit"
          value={formatPrice(signal.target)}
          valueClass="text-emerald-400"
        />

        <Metric
          label="Risk / Reward"
          value={calculateRiskReward(signal)}
          valueClass="text-amber-400"
        />
      </div>

      {!hasTradeLevels && (
        <p className="mt-4 text-xs leading-5 text-slate-500">
          Entry, Stop Loss and Take Profit are not provided
          for this signal direction.
        </p>
      )}

      <div className="mt-5 border-t border-white/10 pt-4">
        <p className="text-xs text-slate-500">
          Last closed candle
        </p>

        <p className="mt-1 text-sm font-medium text-slate-300">
          {formatCandleTime(closedAt)}
        </p>
      </div>

      <p className="mt-4 text-xs leading-5 text-slate-500">
        This is an analytical signal, not an executed trade.
        Risk/reward is calculated from the supplied entry,
        stop and target levels. It does not predict actual
        trading results or guarantee profitability.
      </p>
    </article>
  );
    }
  
