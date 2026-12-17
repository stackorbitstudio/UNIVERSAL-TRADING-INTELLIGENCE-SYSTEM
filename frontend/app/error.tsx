
"use client";

import { useEffect } from "react";

type ErrorPageProps = {
  error: Error & { digest?: string };
  reset: () => void;
};

export default function ErrorPage({
  error,
  reset,
}: ErrorPageProps) {
  useEffect(() => {
    console.error("UTIS application error:", error);
  }, [error]);

  return (
    <main className="min-h-screen flex items-center justify-center px-4 py-12">
      <section
        className="w-full max-w-lg rounded-2xl border border-red-500/20 bg-slate-900 p-8 text-center shadow-xl"
        role="alert"
      >
        <div className="mx-auto mb-5 flex h-14 w-14 items-center justify-center rounded-full bg-red-500/10 text-3xl text-red-400">
          !
        </div>

        <p className="text-sm font-semibold uppercase tracking-widest text-emerald-400">
          UTIS
        </p>

        <h1 className="mt-3 text-2xl font-bold text-white">
          Something went wrong
        </h1>

        <p className="mt-4 text-sm leading-6 text-slate-400">
          The dashboard could not load this page correctly.
          You can try loading it again.
        </p>

        {error.digest && (
          <p className="mt-4 break-all text-xs text-slate-500">
            Error reference: {error.digest}
          </p>
        )}

        <button
          type="button"
          onClick={() => reset()}
          className="mt-7 rounded-lg bg-emerald-500 px-6 py-3 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 focus:outline-none focus:ring-2 focus:ring-emerald-300 focus:ring-offset-2 focus:ring-offset-slate-900"
        >
          Try again
        </button>

        <p className="mt-5 text-xs text-slate-500">
          If the problem continues, please try again later.
        </p>
      </section>
    </main>
  );
        }
