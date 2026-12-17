
import type { Metadata } from "next";
import SiteHeader from "../components/SiteHeader";
import BacktestSummary from "../components/BacktestSummary";

export const metadata: Metadata = {
  title: "Backtesting Dashboard | UTIS",
  description:
    "Explore historical strategy backtesting metrics and performance reports for the Universal Trading Intelligence System.",
};

export default function BacktestingPage() {
  return (
    <main className="min-h-screen bg-[#080b14] text-white">
      <SiteHeader />

      <section className="mx-auto w-full max-w-7xl px-4 pt-8 sm:px-6 lg:px-8">
        <div className="rounded-2xl border border-emerald-400/10 bg-[#111827] p-6 sm:p-8">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-emerald-400">
            UTIS Performance Analytics
          </p>

          <h1 className="mt-3 text-3xl font-extrabold sm:text-4xl">
            Backtesting Dashboard
          </h1>

          <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-400 sm:text-base">
            Review historical strategy performance, trade
            statistics, risk metrics and backtesting reports
            for crypto and forex markets.
          </p>
        </div>
      </section>

      <BacktestSummary />

      <section className="mx-auto w-full max-w-6xl px-4 pb-10">
        <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-5">
          <h2 className="text-sm font-bold text-amber-400">
            Report Availability Notice
          </h2>

          <p className="mt-2 text-xs leading-6 text-slate-400">
            The backtesting dashboard is currently a display
            interface. It is not yet connected to a live
            backtesting report API. No actual performance
            results are being claimed here.
          </p>
        </div>
      </section>

      <footer className="border-t border-white/10 px-4 py-6 text-center">
        <p className="text-xs leading-6 text-slate-500">
          UTIS backtesting results are historical simulations.
          They do not guarantee future trading performance
          and are not financial advice.
        </p>
      </footer>
    </main>
  );
}
