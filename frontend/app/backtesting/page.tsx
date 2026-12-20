
"use client";

import { useMemo, useState } from "react";
import Link from "next/link";

type MarketType = "CRYPTO" | "FOREX";

const STRATEGIES = [
  {
    id: "trend-pullback",
    name: "Trend Pullback",
    status: "Experimental",
    markets: ["CRYPTO"],
  },
  {
    id: "moving-average-crossover",
    name: "Moving Average Crossover",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
  {
    id: "rsi-reversal",
    name: "RSI Reversal",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
  {
    id: "macd-momentum",
    name: "MACD Momentum",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
  {
    id: "bollinger-breakout",
    name: "Bollinger Breakout",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
  {
    id: "atr-volatility",
    name: "ATR Volatility Analysis",
    status: "Planned",
    markets: ["CRYPTO", "FOREX"],
  },
];

const TIMEFRAMES = ["15M", "1H", "4H", "1D", "1W"];

const CRYPTO_ASSETS = [
  "BTCUSDT",
  "ETHUSDT",
  "BNBUSDT",
  "SOLUSDT",
  "XRPUSDT",
];

const FOREX_ASSETS = [
  "EURUSD",
  "GBPUSD",
  "USDJPY",
  "AUDUSD",
  "USDCAD",
  "USDCHF",
];

export default function BacktestingPage() {
  const [market, setMarket] = useState<MarketType>("CRYPTO");
  const [strategyId, setStrategyId] = useState("trend-pullback");
  const [symbol, setSymbol] = useState("BTCUSDT");
  const [timeframe, setTimeframe] = useState("4H");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [capital, setCapital] = useState("10000");
  const [riskPercent, setRiskPercent] = useState("1");
  const [commission, setCommission] = useState("0.1");
  const [slippage, setSlippage] = useState("0.05");
  const [message, setMessage] = useState("");
  const [messageType, setMessageType] = useState<
    "error" | "info"
  >("info");

  const availableAssets =
    market === "CRYPTO" ? CRYPTO_ASSETS : FOREX_ASSETS;

  const availableStrategies = useMemo(
    () =>
      STRATEGIES.filter((strategy) =>
        strategy.markets.includes(market)
      ),
    [market]
  );

  const selectedStrategy =
    availableStrategies.find(
      (strategy) => strategy.id === strategyId
    ) ?? availableStrategies[0];

  function changeMarket(nextMarket: MarketType) {
    setMarket(nextMarket);
    setSymbol(
      nextMarket === "CRYPTO" ? "BTCUSDT" : "EURUSD"
    );

    const firstStrategy = STRATEGIES.find((strategy) =>
      strategy.markets.includes(nextMarket)
    );

    setStrategyId(firstStrategy?.id ?? "");
    setMessage("");
  }

  function validateConfiguration(): boolean {
    const initialCapital = Number(capital);
    const risk = Number(riskPercent);
    const fee = Number(commission);
    const slippageValue = Number(slippage);

    if (!strategyId || !symbol || !timeframe) {
      setMessage("Please complete all required selections.");
      setMessageType("error");
      return false;
    }

    if (!startDate || !endDate) {
      setMessage("Select both a start date and an end date.");
      setMessageType("error");
      return false;
    }

    if (new Date(startDate) >= new Date(endDate)) {
      setMessage("The end date must be later than the start date.");
      setMessageType("error");
      return false;
    }

    if (!Number.isFinite(initialCapital) || initialCapital <= 0) {
      setMessage("Initial capital must be greater than zero.");
      setMessageType("error");
      return false;
    }

    if (!Number.isFinite(risk) || risk <= 0 || risk > 100) {
      setMessage("Risk per trade must be between 0 and 100 percent.");
      setMessageType("error");
      return false;
    }

    if (!Number.isFinite(fee) || fee < 0 || fee > 100) {
      setMessage("Commission must be between 0 and 100 percent.");
      setMessageType("error");
      return false;
    }

    if (
      !Number.isFinite(slippageValue) ||
      slippageValue < 0 ||
      slippageValue > 100
    ) {
      setMessage("Slippage must be between 0 and 100 percent.");
      setMessageType("error");
      return false;
    }

    return true;
  }

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!validateConfiguration()) {
      return;
    }

    setMessage(
      "Configuration validated. The backtesting engine and historical data API are not connected yet, so no simulation has been started and no performance results have been generated."
    );
    setMessageType("info");
  }

  return (
    <main className="min-h-screen bg-[#080b14] px-4 py-8 text-white sm:px-6 lg:px-8">
      <div className="mx-auto w-full max-w-7xl">

        <section className="relative overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-[#1a2940] via-[#111827] to-[#0c1220] p-6 sm:p-10">
          <div className="pointer-events-none absolute -right-16 -top-20 h-72 w-72 rounded-full bg-emerald-400/10 blur-3xl" />

          <div className="relative">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-emerald-300">
                Research Environment
              </span>

              <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1 text-[10px] font-bold uppercase tracking-wider text-amber-300">
                Engine Integration Pending
              </span>
            </div>

            <h1 className="mt-5 text-3xl font-black tracking-tight sm:text-5xl">
              Backtesting Lab
            </h1>

            <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
              Configure historical strategy tests across crypto
              and forex markets. Prepare testing parameters,
              define risk settings and review the research
              workflow before simulation integration.
            </p>

            <div className="mt-7 flex flex-wrap gap-3">
              <Link
                href="/strategies"
                className="rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
              >
                Strategy Library
              </Link>

              <Link
                href="/performance-reports"
                className="rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
              >
                Performance Reports
              </Link>
            </div>
          </div>
        </section>

        <section className="mt-6 grid gap-4 sm:grid-cols-3">
          <article className="rounded-2xl border border-white/10 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Supported Markets
            </p>
            <p className="mt-3 text-2xl font-black">02</p>
            <p className="mt-2 text-xs text-slate-500">
              Crypto and Forex
            </p>
          </article>

          <article className="rounded-2xl border border-white/10 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Strategy Catalogue
            </p>
            <p className="mt-3 text-2xl font-black">
              {STRATEGIES.length}
            </p>
            <p className="mt-2 text-xs text-slate-500">
              Listed strategy configurations
            </p>
          </article>

          <article className="rounded-2xl border border-amber-400/20 bg-[#111827] p-5">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Completed Simulations
            </p>
            <p className="mt-3 text-2xl font-black text-amber-300">
              —
            </p>
            <p className="mt-2 text-xs text-slate-500">
              No verified simulation records connected
            </p>
          </article>
        </section>

        <section className="mt-8 grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">

          <div className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-7">
            <div className="border-b border-white/10 pb-5">
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-400">
                Test Configuration
              </p>

              <h2 className="mt-2 text-2xl font-black">
                Configure Your Backtest
              </h2>

              <p className="mt-2 text-sm leading-6 text-slate-500">
                Define the market, strategy, testing period
                and risk parameters.
              </p>
            </div>

            <form onSubmit={handleSubmit} className="mt-6 space-y-6">

              <div>
                <label className="mb-3 block text-xs font-bold uppercase tracking-wider text-slate-400">
                  Select Market
                </label>

                <div className="grid grid-cols-2 gap-3">
                  {(["CRYPTO", "FOREX"] as MarketType[]).map(
                    (item) => (
                      <button
                        key={item}
                        type="button"
                        onClick={() => changeMarket(item)}
                        aria-pressed={market === item}
                        className={`rounded-xl border p-4 text-sm font-bold transition ${
                          market === item
                            ? "border-emerald-400/40 bg-emerald-400/10 text-emerald-300"
                            : "border-white/10 bg-white/[0.03] text-slate-400 hover:bg-white/[0.06]"
                        }`}
                      >
                        {item === "CRYPTO" ? "Crypto Market" : "Forex Market"}
                      </button>
                    )
                  )}
                </div>
              </div>

              <div className="grid gap-5 sm:grid-cols-2">
                <div>
                  <label htmlFor="strategy" className="mb-2 block text-xs font-bold uppercase tracking-wider text-slate-400">
                    Strategy
                  </label>

                  <select
                    id="strategy"
                    value={strategyId}
                    onChange={(event) => setStrategyId(event.target.value)}
                    className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                  >
                    {availableStrategies.map((strategy) => (
                      <option key={strategy.id} value={strategy.id}>
                        {strategy.name}
                      </option>
                    ))}
                  </select>

                  <p className="mt-2 text-xs text-slate-500">
                    Status: {selectedStrategy?.status ?? "Unavailable"}
                  </p>
                </div>

                <div>
                  <label htmlFor="asset" className="mb-2 block text-xs font-bold uppercase tracking-wider text-slate-400">
                    Trading Instrument
                  </label>

                  <select
                    id="asset"
                    value={symbol}
                    onChange={(event) => setSymbol(event.target.value)}
                    className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                  >
                    {availableAssets.map((asset) => (
                      <option key={asset} value={asset}>
                        {asset}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor="timeframe" className="mb-2 block text-xs font-bold uppercase tracking-wider text-slate-400">
                    Timeframe
                  </label>

                  <select
                    id="timeframe"
                    value={timeframe}
                    onChange={(event) => setTimeframe(event.target.value)}
                    className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                  >
                    {TIMEFRAMES.map((item) => (
                      <option key={item} value={item}>
                        {item}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor="capital" className="mb-2 block text-xs font-bold uppercase tracking-wider text-slate-400">
                    Initial Capital (USD)
                  </label>

                  <input
                    id="capital"
                    type="number"
                    min="1"
                    step="any"
                    value={capital}
                    onChange={(event) => setCapital(event.target.value)}
                    className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                  />
                </div>

                <div>
                  <label htmlFor="start-date" className="mb-2 block text-xs font-bold uppercase tracking-wider text-slate-400">
                    Start Date
                  </label>

                  <input
                    id="start-date"
                    type="date"
                    value={startDate}
                    onChange={(event) => setStartDate(event.target.value)}
                    className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                  />
                </div>

                <div>
                  <label htmlFor="end-date" className="mb-2 block text-xs font-bold uppercase tracking-wider text-slate-400">
                    End Date
                  </label>

                  <input
                    id="end-date"
                    type="date"
                    value={endDate}
                    onChange={(event) => setEndDate(event.target.value)}
                    className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                  />
                </div>
              </div>

              <div className="border-t border-white/10 pt-6">
                <h3 className="text-sm font-bold text-white">
                  Risk and Execution Settings
                </h3>

                <p className="mt-2 text-xs leading-5 text-slate-500">
                  These values are configuration inputs only.
                  They are not yet applied to a simulation engine.
                </p>

                <div className="mt-5 grid gap-5 sm:grid-cols-3">
                  <div>
                    <label htmlFor="risk" className="mb-2 block text-xs font-semibold text-slate-400">
                      Risk Per Trade (%)
                    </label>

                    <input
                      id="risk"
                      type="number"
                      min="0.01"
                      max="100"
                      step="any"
                      value={riskPercent}
                      onChange={(event) => setRiskPercent(event.target.value)}
                      className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                    />
                  </div>

                  <div>
                    <label htmlFor="commission" className="mb-2 block text-xs font-semibold text-slate-400">
                      Commission (%)
                    </label>

                    <input
                      id="commission"
                      type="number"
                      min="0"
                      max="100"
                      step="any"
                      value={commission}
                      onChange={(event) => setCommission(event.target.value)}
                      className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                    />
                  </div>

                  <div>
                    <label htmlFor="slippage" className="mb-2 block text-xs font-semibold text-slate-400">
                      Slippage (%)
                    </label>

                    <input
                      id="slippage"
                      type="number"
                      min="0"
                      max="100"
                      step="any"
                      value={slippage}
                      onChange={(event) => setSlippage(event.target.value)}
                      className="w-full rounded-xl border border-white/10 bg-[#0b1220] p-3 text-sm text-white outline-none focus:border-emerald-400/50"
                    />
                  </div>
                </div>
              </div>

              {message && (
                <div
                  role="status"
                  className={`rounded-xl border p-4 text-sm leading-6 ${
                    messageType === "error"
                      ? "border-red-400/20 bg-red-400/5 text-red-300"
                      : "border-amber-400/20 bg-amber-400/5 text-amber-200"
                  }`}
                >
                  {message}
                </div>
              )}

              <button
                type="submit"
                className="w-full rounded-xl bg-emerald-400 px-5 py-4 text-sm font-black text-slate-950 transition hover:bg-emerald-300"
              >
                Validate Backtest Configuration
              </button>

              <p className="text-center text-xs leading-5 text-slate-500">
                Validation checks configuration only. It does not
                execute a historical simulation.
              </p>
            </form>
          </div>

          <aside className="space-y-5">
            <section className="rounded-2xl border border-white/10 bg-[#111827] p-5">
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-400">
                Selected Strategy
              </p>

              <h3 className="mt-3 text-lg font-black">
                {selectedStrategy?.name ?? "No strategy selected"}
              </h3>

              <span className="mt-3 inline-flex rounded-full bg-amber-400/10 px-3 py-1 text-xs font-bold text-amber-300">
                {selectedStrategy?.status ?? "Unavailable"}
              </span>

              <div className="mt-5 border-t border-white/10 pt-4">
                <p className="text-xs text-slate-500">
                  Market
                </p>
                <p className="mt-1 text-sm font-semibold">
                  {market}
                </p>

                <p className="mt-4 text-xs text-slate-500">
                  Instrument
                </p>
                <p className="mt-1 text-sm font-semibold">
                  {symbol}
                </p>

                <p className="mt-4 text-xs text-slate-500">
                  Timeframe
                </p>
                <p className="mt-1 text-sm font-semibold">
                  {timeframe}
                </p>
              </div>
            </section>

            <section className="rounded-2xl border border-white/10 bg-[#111827] p-5">
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-400">
                Research Workflow
              </p>

              <div className="mt-5 space-y-4">
                {[
                  ["01", "Configure test parameters"],
                  ["02", "Load historical market data"],
                  ["03", "Execute strategy simulation"],
                  ["04", "Calculate performance metrics"],
                  ["05", "Review and validate results"],
                ].map(([number, label]) => (
                  <div key={number} className="flex gap-3">
                    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-white/5 text-xs font-bold text-emerald-300">
                      {number}
                    </span>

                    <p className="pt-1 text-xs leading-5 text-slate-400">
                      {label}
                    </p>
                  </div>
                ))}
              </div>
            </section>
            
            <section className="rounded-2xl border border-amber-400/20 bg-amber-400/5 p-5">
              <h3 className="text-sm font-bold text-amber-300">
                Engine Integration Notice
              </h3>

              <p className="mt-3 text-xs leading-6 text-slate-400">
                The configuration interface is available, but
                historical data loading, simulation execution,
                trade-level records and verified performance
                reporting still require backend integration.
              </p>
            </section>
          </aside>
        </section>

        <section className="mt-8 rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-7">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-400">
                Results Workspace
              </p>

              <h2 className="mt-2 text-xl font-black">
                Backtest Results
              </h2>
            </div>

            <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-2 text-xs font-bold text-amber-300">
              Awaiting Engine Integration
            </span>
          </div>

          <div className="mt-6 rounded-xl border border-dashed border-white/15 bg-white/[0.02] p-8 text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-white/5 text-2xl text-slate-400">
              ↗
            </div>

            <h3 className="mt-4 text-lg font-bold">
              No Simulation Results Yet
            </h3>

            <p className="mx-auto mt-3 max-w-xl text-sm leading-6 text-slate-500">
              Completed simulations, equity curves, drawdown
              analysis, trade breakdowns and performance metrics
              will appear here after the backtesting engine
              and report API are integrated.
            </p>
          </div>

          </section>

        <footer className="mt-8 border-t border-white/10 py-6 text-center">
          <p className="text-xs leading-6 text-slate-500">
            Backtesting involves historical simulations and
            assumptions about market data, fees, spreads,
            execution and slippage. Historical results do not
            guarantee future performance. UTIS is an analytical
            platform and does not execute trades.
          </p>
        </footer>
      </div>
    </main>
  );
}
        
