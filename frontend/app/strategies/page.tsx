import SiteHeader from "../components/SiteHeader";
import StrategyLibrary from "../components/StrategyLibrary";

export const metadata = {
  title: "Strategy Library | UTIS",
  description:
    "Explore the trading strategy library of the Universal Trading Intelligence System for crypto and forex markets.",
};

export default function StrategiesPage() {
  return (
    <main className="min-h-screen bg-[#080b14] text-white">
      <SiteHeader />

      <section className="mx-auto w-full max-w-7xl px-4 pt-8 sm:px-6 lg:px-8">
        <div className="rounded-2xl border border-cyan-400/10 bg-gradient-to-br from-[#151a35] via-[#111827] to-[#111827] p-6 shadow-xl shadow-blue-950/10 sm:p-8">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-cyan-400">
            Universal Trading Intelligence System
          </p>

          <h1 className="mt-3 text-3xl font-extrabold sm:text-4xl">
            Trading Strategies
          </h1>

          <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-400 sm:text-base">
            Explore the strategy families designed for crypto
            and forex market analysis. Review each strategy's
            methodology and implementation status.
          </p>
        </div>
      </section>

      <StrategyLibrary />

      <footer className="border-t border-white/10 px-4 py-6 text-center">
        <p className="text-xs leading-6 text-slate-500">
          UTIS provides analytical information and experimental
          trading signals. Nothing on this page is financial
          advice or a guarantee of future results.
        </p>
      </footer>
    </main>
  );
}
