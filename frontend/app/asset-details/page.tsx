
"use client";

import { useMemo, useState } from "react";
import Link from "next/link";

type AssetCategory = "crypto" | "forex";

type Asset = {
  symbol: string;
  name: string;
  category: AssetCategory;
  quote: string;
  description: string;
  market: string;
};

const assets: Asset[] = [
  {
    symbol: "BTC/USDT",
    name: "Bitcoin",
    category: "crypto",
    quote: "USDT",
    description: "The largest cryptocurrency by market presence.",
    market: "Cryptocurrency",
  },
  {
    symbol: "ETH/USDT",
    name: "Ethereum",
    category: "crypto",
    quote: "USDT",
    description: "A programmable blockchain ecosystem asset.",
    market: "Cryptocurrency",
  },
  {
    symbol: "BNB/USDT",
    name: "BNB",
    category: "crypto",
    quote: "USDT",
    description: "The native ecosystem asset of BNB Chain.",
    market: "Cryptocurrency",
  },
  {
    symbol: "SOL/USDT",
    name: "Solana",
    category: "crypto",
    quote: "USDT",
    description: "A high-performance blockchain network asset.",
    market: "Cryptocurrency",
  },
  {
    symbol: "XRP/USDT",
    name: "XRP",
    category: "crypto",
    quote: "USDT",
    description: "A digital asset associated with payment infrastructure.",
    market: "Cryptocurrency",
  },
  {
    symbol: "EUR/USD",
    name: "Euro / US Dollar",
    category: "forex",
    quote: "USD",
    description: "Euro quoted against the US Dollar.",
    market: "Foreign Exchange",
  },
  {
    symbol: "GBP/USD",
    name: "British Pound / US Dollar",
    category: "forex",
    quote: "USD",
    description: "British Pound quoted against the US Dollar.",
    market: "Foreign Exchange",
  },
  {
    symbol: "USD/JPY",
    name: "US Dollar / Japanese Yen",
    category: "forex",
    quote: "JPY",
    description: "US Dollar quoted against the Japanese Yen.",
    market: "Foreign Exchange",
  },
  {
    symbol: "USD/CHF",
    name: "US Dollar / Swiss Franc",
    category: "forex",
    quote: "CHF",
    description: "US Dollar quoted against the Swiss Franc.",
    market: "Foreign Exchange",
  },
  {
    symbol: "AUD/USD",
    name: "Australian Dollar / US Dollar",
    category: "forex",
    quote: "USD",
    description: "Australian Dollar quoted against the US Dollar.",
    market: "Foreign Exchange",
  },
  {
    symbol: "USD/CAD",
    name: "US Dollar / Canadian Dollar",
    category: "forex",
    quote: "CAD",
    description: "US Dollar quoted against the Canadian Dollar.",
    market: "Foreign Exchange",
  },
];

const analysisModules = [
  {
    number: "01",
    title: "Price Structure",
    description:
      "Review price action, market structure, swing levels and trend direction.",
    status: "Awaiting asset data",
  },
  {
    number: "02",
    title: "Technical Indicators",
    description:
      "Combine moving averages, momentum and volatility indicators.",
    status: "Analysis integration pending",
  },
  {
    number: "03",
    title: "Support & Resistance",
    description:
      "Identify important price zones and potential reaction areas.",
    status: "Awaiting historical candles",
  },
  {
    number: "04",
    title: "Market Momentum",
    description:
      "Evaluate directional strength and momentum conditions.",
    status: "Awaiting calculated values",
  },
];

const timeframes = ["15m", "1h", "4h", "1D", "1W"];

export default function AssetDetailsPage() {
  const [selectedSymbol, setSelectedSymbol] = useState("BTC/USDT");
  const [timeframe, setTimeframe] = useState("1D");

  const selectedAsset = useMemo(
    () =>
      assets.find((asset) => asset.symbol === selectedSymbol) ??
      assets[0],
    [selectedSymbol]
  );

  const isCrypto = selectedAsset.category === "crypto";

  return (
    <main className="min-h-screen bg-[#050510] text-white">
      <div className="mx-auto w-full max-w-[1600px] px-4 pb-16 pt-8 sm:px-6 lg:px-10 lg:pt-12">
        <section className="relative isolate overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-[#151333] via-[#10152d] to-[#090b1c] p-6 sm:p-9 lg:p-12">
          <div className="pointer-events-none absolute -right-20 -top-24 h-80 w-80 rounded-full bg-violet-500/20 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-28 left-1/3 h-64 w-64 rounded-full bg-cyan-400/10 blur-3xl" />

          <div className="relative z-10 max-w-4xl">
            <span className="inline-flex items-center gap-2 rounded-full border border-cyan-400/20 bg-cyan-400/10 px-3 py-1.5 text-[11px] font-bold uppercase tracking-[0.18em] text-cyan-200">
              <span className="h-1.5 w-1.5 rounded-full bg-cyan-300" />
              Individual Market Intelligence
            </span>

            <h1 className="mt-6 text-4xl font-black tracking-tight sm:text-5xl lg:text-6xl">
              Asset
              <span className="block bg-gradient-to-r from-violet-300 via-blue-300 to-cyan-300 bg-clip-text text-transparent">
                Details.
              </span>
            </h1>

            <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-300 sm:text-base">
              Explore an individual market instrument through a
              structured intelligence workspace. Review asset
              information, analysis modules, market context and
              available research coverage.
            </p>

            <div className="mt-7 flex flex-wrap gap-3">
              <Link
                href="/markets"
                className="inline-flex items-center justify-center rounded-xl bg-gradient-to-r from-violet-500 to-blue-500 px-5 py-3 text-sm font-bold text-white shadow-lg shadow-violet-950/30 transition hover:brightness-110"
              >
                Explore Markets
              </Link>

              <Link
                href="/market-screener"
                className="inline-flex items-center justify-center rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
              >
                Open Market Screener
              </Link>
            </div>
          </div>
        </section>

        <section className="mt-8 rounded-2xl border border-white/10 bg-gradient-to-br from-[#11152b] to-[#0b0e20] p-5 sm:p-7">
          <div className="mb-5">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
              Asset Selection
            </p>
            <h2 className="mt-2 text-2xl font-bold tracking-tight">
              Choose an Instrument
            </h2>
            <p className="mt-2 text-sm leading-6 text-slate-400">
              Select an instrument from the currently configured UTIS directory.
            </p>
          </div>

          <div className="grid gap-5 md:grid-cols-2">
            <div>
              <label
                htmlFor="asset-selector"
                className="mb-2 block text-sm font-semibold text-slate-300"
              >
                Market instrument
              </label>

              <select
                id="asset-selector"
                value={selectedSymbol}
                onChange={(event) => setSelectedSymbol(event.target.value)}
                className="min-h-12 w-full rounded-xl border border-white/10 bg-[#080b1b] px-4 py-3 text-sm text-white outline-none transition focus:border-cyan-400/60"
              >
                <optgroup label="Cryptocurrency">
                  {assets
                    .filter((asset) => asset.category === "crypto")
                    .map((asset) => (
                      <option key={asset.symbol} value={asset.symbol}>
                        {asset.symbol} — {asset.name}
                      </option>
                    ))}
                </optgroup>

                <optgroup label="Foreign Exchange">
                  {assets
                    .filter((asset) => asset.category === "forex")
                    .map((asset) => (
                      <option key={asset.symbol} value={asset.symbol}>
                        {asset.symbol} — {asset.name}
                      </option>
                    ))}
                </optgroup>
              </select>
            </div>

            <div>
              <label
                htmlFor="asset-timeframe"
                className="mb-2 block text-sm font-semibold text-slate-300"
              >
                Analysis timeframe
              </label>

              <select
                id="asset-timeframe"
                value={timeframe}
                onChange={(event) => setTimeframe(event.target.value)}
                className="min-h-12 w-full rounded-xl border border-white/10 bg-[#080b1b] px-4 py-3 text-sm text-white outline-none transition focus:border-cyan-400/60"
              >
                {timeframes.map((period) => (
                  <option key={period} value={period}>
                    {period}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </section>

        <section className="mt-8 grid gap-4 lg:grid-cols-[1.5fr_1fr]">
          <div className="rounded-2xl border border-violet-400/20 bg-gradient-to-br from-[#171637] to-[#11152b] p-6 sm:p-8">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
                  Selected Asset
                </p>

                <h2 className="mt-3 text-3xl font-black tracking-tight sm:text-4xl">
                  {selectedAsset.symbol}
                </h2>

                <p className="mt-2 text-sm text-slate-300">
                  {selectedAsset.name}
                </p>
              </div>

              <span
                className={`rounded-full px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider ${
                  isCrypto
                    ? "bg-violet-400/10 text-violet-300"
                    : "bg-cyan-400/10 text-cyan-300"
                }`}
              >
                {selectedAsset.market}
              </span>
            </div>

            <p className="mt-6 max-w-2xl text-sm leading-7 text-slate-300">
              {selectedAsset.description}
            </p>

            <div className="mt-7 grid gap-3 sm:grid-cols-3">
              <div className="rounded-xl border border-white/10 bg-black/10 p-4">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                  Instrument
                </p>
                <p className="mt-2 text-sm font-bold text-white">
                  {selectedAsset.symbol}
                </p>
              </div>

              <div className="rounded-xl border border-white/10 bg-black/10 p-4">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                  Asset Class
                </p>
                <p className="mt-2 text-sm font-bold text-white">
                  {isCrypto ? "Crypto" : "Forex"}
                </p>
              </div>

              <div className="rounded-xl border border-white/10 bg-black/10 p-4">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                  Quote Currency
                </p>
                <p className="mt-2 text-sm font-bold text-white">
                  {selectedAsset.quote}
                </p>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-gradient-to-br from-[#11152b] to-[#0b0e20] p-6">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-slate-500">
              Data Availability
            </p>

            <div className="mt-5 flex items-center gap-3">
              <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
              <span className="text-sm font-bold text-amber-300">
                Asset-specific analysis pending
              </span>
            </div>

            <p className="mt-4 text-sm leading-7 text-slate-400">
              This workspace currently displays the selected
              instrument profile. Live asset-specific candles,
              calculated indicators and analytical results are
              not yet connected to this page.
            </p>

            <div className="mt-6 border-t border-white/10 pt-5">
              <p className="text-xs text-slate-500">
                Selected timeframe
              </p>
              <p className="mt-1 text-lg font-bold text-white">
                {timeframe}
              </p>
            </div>
          </div>
        </section>

        <section className="mt-10">
          <div className="mb-5">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
              Market Visualization
            </p>
            <h2 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">
              Price Chart Workspace
            </h2>
            <p className="mt-2 text-sm leading-6 text-slate-400">
              A dedicated space for historical price data and chart studies.
            </p>
          </div>

          <div className="rounded-2xl border border-white/10 bg-gradient-to-br from-[#11152b] to-[#0b0e20] p-5 sm:p-8">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-lg font-bold text-white">
                  {selectedAsset.symbol}
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  Timeframe: {timeframe}
                </p>
              </div>

              <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-amber-300">
                Chart data unavailable
              </span>
            </div>

            <div className="mt-6 flex min-h-[260px] flex-col items-center justify-center rounded-xl border border-dashed border-white/10 bg-[#080b1b] px-5 text-center">
              <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-white/10 bg-white/5 text-2xl text-slate-400">
                ◫
              </div>

              <h3 className="mt-5 text-lg font-bold text-white">
                Historical Chart Integration
              </h3>

              <p className="mt-2 max-w-lg text-sm leading-7 text-slate-500">
                The chart will appear here when historical candle
                data is connected for this instrument and timeframe.
                No simulated price history is displayed.
              </p>
            </div>

            <div className="mt-5 flex flex-wrap gap-2">
              {timeframes.map((period) => (
                <button
                  key={period}
                  type="button"
                  onClick={() => setTimeframe(period)}
                  aria-pressed={timeframe === period}
                  className={`rounded-lg px-4 py-2 text-xs font-bold transition ${
                    timeframe === period
                      ? "bg-gradient-to-r from-violet-500 to-blue-500 text-white"
                      : "border border-white/10 bg-white/5 text-slate-400 hover:bg-white/10"
                  }`}
                >
                  {period}
                </button>
              ))}
            </div>
          </div>
        </section>

        <section className="mt-10">
          <div className="mb-5">
            <p className="text-xs font-bold uppercase tracking-[0.18em] text-cyan-300">
              Analysis Framework
            </p>
            <h2 className="mt-2 text-2xl font-bold tracking-tight sm:text-3xl">
              Asset Intelligence Modules
            </h2>
            <p className="mt-2 text-sm leading-6 text-slate-400">
              Core analytical areas planned for each supported instrument.
            </p>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            {analysisModules.map((module) => (
              <article
                key={module.number}
                className="rounded-2xl border border-white/10 bg-gradient-to-br from-[#11152b] to-[#0b0e20] p-6 transition hover:border-cyan-400/20"
              >
                <div className="flex items-center justify-between gap-3">
                  <span className="text-xs font-bold tracking-[0.2em] text-slate-600">
                    {module.number}
                  </span>

                  <span className="rounded-full border border-amber-400/15 bg-amber-400/[0.06] px-3 py-1 text-[10px] font-semibold text-amber-300">
                    {module.status}
                  </span>
                </div>

                <h3 className="mt-5 text-lg font-bold text-white">
                  {module.title}
                </h3>

                <p className="mt-2 text-sm leading-7 text-slate-400">
                  {module.description}
                </p>
              </article>
            ))}
          </div>
        </section>

        <section className="mt-10 rounded-2xl border border-violet-400/20 bg-violet-400/[0.04] p-5 sm:p-6">
          <h2 className="text-sm font-bold text-violet-300">
            Continue Your Analysis
          </h2>

          <p className="mt-2 text-sm leading-7 text-slate-400">
            Explore the dedicated technical analysis and signal
            workspaces. Their results depend on supported data
            sources and completed analytical integrations.
          </p>

          <div className="mt-5 flex flex-wrap gap-3">
            <Link
              href="/signals"
              className="rounded-xl border border-white/10 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
            >
              Trading Signals
            </Link>

            <Link
              href="/markets"
              className="rounded-xl border border-white/10 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
            >
              Market Overview
            </Link>
          </div>
        </section>

        <div className="mt-10 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-6 text-xs text-slate-500">
          <span>UTIS · Asset Intelligence</span>

          <Link
            href="/"
            className="font-semibold text-cyan-300 transition hover:text-blue-300"
          >
            Back to Dashboard ↑
          </Link>
        </div>
      </div>
    </main>
  );
}
