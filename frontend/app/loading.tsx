
export default function Loading() {
  return (
    <main
      className="min-h-screen flex items-center justify-center px-4"
      role="status"
      aria-live="polite"
      aria-label="Loading UTIS dashboard"
    >
      <div className="w-full max-w-md text-center">
        <div className="mx-auto mb-6 h-14 w-14 rounded-full border-4 border-slate-700 border-t-emerald-400 animate-spin" />

        <h1 className="text-2xl font-bold tracking-wide text-white">
          UTIS
        </h1>

        <p className="mt-3 text-sm text-slate-400">
          Universal Trading Intelligence System
        </p>

        <p className="mt-5 text-sm text-emerald-400">
          Loading dashboard...
        </p>

        <div className="mt-6 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
          <div className="h-full w-1/2 animate-pulse rounded-full bg-emerald-400" />
        </div>

        <p className="mt-4 text-xs text-slate-500">
          Please wait while the page loads.
        </p>
      </div>
    </main>
  );
}
