
"use client";

export type MarketConnectionStatus =
  | "loading"
  | "connected"
  | "delayed"
  | "error"
  | "offline";

type MarketStatusProps = {
  status: MarketConnectionStatus;
  lastUpdated?: string | null;
  provider?: string;
  message?: string;
};

const STATUS_DETAILS: Record<
  MarketConnectionStatus,
  { label: string; color: string; description: string }
> = {
  loading: {
    label: "Connecting",
    color: "text-amber-400",
    description: "Waiting for market data...",
  },
  connected: {
    label: "Connected",
    color: "text-emerald-400",
    description: "Market data was received successfully.",
  },
  delayed: {
    label: "Delayed",
    color: "text-amber-400",
    description: "Market data may not be current.",
  },
  error: {
    label: "Error",
    color: "text-rose-400",
    description: "The market data request failed.",
  },
  offline: {
    label: "Offline",
    color: "text-slate-400",
    description: "No active market data connection.",
  },
};

function formatTimestamp(value?: string | null) {
  if (!value) return "No successful update recorded";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Update time unavailable";
  }

  return date.toLocaleString();
}

export default function MarketStatus({
  status,
  lastUpdated = null,
  provider = "External market provider",
  message,
}: MarketStatusProps) {
  const details = STATUS_DETAILS[status];

  return (
    <section
      aria-label="Market data connection status"
      className="rounded-2xl border border-white/10 bg-[#111827] p-5"
    >
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-widest text-slate-500">
            Data connection
          </p>

          <h3 className={`mt-2 text-lg font-bold ${details.color}`}>
            {details.label}
          </h3>

          <p className="mt-2 text-sm leading-6 text-slate-400">
            {message || details.description}
          </p>
        </div>

        <span
          className={`rounded-full border border-white/10 bg-white/5 px-3 py-1 text-xs font-semibold ${details.color}`}
        >
          {status.toUpperCase()}
        </span>
      </div>

      <div className="mt-5 grid gap-4 border-t border-white/10 pt-4 sm:grid-cols-2">
        <div>
          <p className="text-xs text-slate-500">Data provider</p>
          <p className="mt-1 text-sm font-medium text-slate-200">
            {provider}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Last successful update</p>
          <p className="mt-1 text-sm font-medium text-slate-200">
            {formatTimestamp(lastUpdated)}
          </p>
        </div>
      </div>

      <p className="mt-4 text-xs leading-5 text-slate-500">
        Connection status indicates data retrieval only. It does not
        guarantee that prices are real-time, complete or suitable for
        executing trades.
      </p>
    </section>
  );
    }
            
