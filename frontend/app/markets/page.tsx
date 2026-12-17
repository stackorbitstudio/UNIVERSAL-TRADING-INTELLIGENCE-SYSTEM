
import type { Metadata } from "next";
import SiteHeader from "../components/SiteHeader";
import LiveMarket from "../components/LiveMarket";
import MarketFilters from "../components/MarketFilters";

export const metadata: Metadata = {
  title: "Crypto & Forex Markets | UTIS",
  description:
    "Explore cryptocurrency markets and forex exchange rates through the Universal Trading Intelligence System.",
};

export default function MarketsPage() {
  return (
    <main className="min-h-screen bg-[#080b14] text-white">
      <SiteHeader />

      <section className="mx-auto w-full max-w-7xl px-4 pt-8 sm:px-6 lg:px-8">
        <div className="rounded-2xl border border-emerald-400/10 bg-[#111827] p-6 sm:p-8">
          <p className="text-xs font-bold uppercase tracking-[0.2em] text-emerald-400">
            Universal Trading Intelligence System
          </p>

          <h1 className="mt-3 text-3xl font-extrabold sm:text-4xl">
            Crypto & Forex Markets
          </h1>

          <p className="mt-4 max-w-3xl text-sm leading-7 text-slate-400 sm:text-base">
            Explore selected cryptocurrency trading pairs and
            foreign exchange rates. Market information is
            retrieved from external data providers.
          </p>
        </div>
      </section>

      <section className="mx-auto w-full max-w-7xl space-y-8 px-4 py-10 sm:px-6 lg:px-8">
        <div>
          <h2 className="mb-4 text-xl font-bold text-white">
            Find a Market
          </h2>

          <MarketFilters />
        </div>

        <LiveMarket />

        <div className="rounded-xl border border-amber-400/20 bg-amber-400/5 p-5">
          <h2 className="text-sm font-bold text-amber-400">
            Market Data Disclaimer
          </h2>

          <p className="mt-2 text-xs leading-6 text-slate-400">
            External data may be delayed, incomplete or
            unavailable. Forex reference rates are not
            necessarily executable broker prices. Market
            information is for analysis and educational
            purposes only, not financial advice.
          </p>
        </div>
      </section>

      <footer className="border-t border-white/10 px-4 py-6 text-center">
        <p className="text-xs leading-6 text-slate-500">
          UTIS — Universal Trading Intelligence System.
          Always verify market information independently
          before making financial decisions.
        </p>
      </footer>
    </main>
  );
}
