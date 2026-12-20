"use client";

import Link from "next/link";
import { useMemo, useState } from "react";

type MarketScope = "ALL" | "CRYPTO" | "FOREX";
type RiskTab = "overview" | "exposure" | "scenarios" | "controls";

const riskAreas = [
  {
    title: "Portfolio Risk",
    description: "Aggregate portfolio risk and capital preservation metrics.",
    metric: "Portfolio risk score",
    value: "—",
    status: "Awaiting portfolio data",
  },
  {
    title: "Drawdown Analysis",
    description: "Peak-to-trough equity decline and recovery monitoring.",
    metric: "Current drawdown",
    value: "—",
    status: "Awaiting equity history",
  },
  {
    title: "Exposure Analysis",
    description: "Capital exposure grouped by asset, market and direction.",
    metric: "Net exposure",
    value: "—",
    status: "Awaiting position data",
  },
  {
    title: "Volatility Risk",
    description: "Volatility-based portfolio and instrument risk assessment.",
    metric: "Portfolio volatility",
    value: "—",
    status: "Awaiting volatility data",
  },
];

const riskMetrics = [
  ["Value at Risk (VaR)", "—", "Requires validated return series"],
  ["Expected Shortfall", "—", "Requires validated return series"],
  ["Maximum Drawdown", "—", "Requires equity curve"],
  ["Risk per Position", "—", "Requires open position data"],
  ["Concentration Risk", "—", "Requires allocation data"],
  ["Portfolio Correlation", "—", "Requires synchronized price history"],
];

const exposureRows = [
  { asset: "Crypto assets", market: "Crypto", allocation: "—", exposure: "—" },
  { asset: "Forex pairs", market: "Forex", allocation: "—", exposure: "—" },
  { asset: "Long positions", market: "All markets", allocation: "—", exposure: "—" },
  { asset: "Short positions", market: "All markets", allocation: "—", exposure: "—" },
];

const scenarioRows = [
  {
    title: "Market-wide decline",
    detail: "Evaluate portfolio sensitivity to a broad market sell-off.",
    shock: "Not configured",
  },
  {
    title: "Volatility expansion",
    detail: "Assess risk under elevated market volatility.",
    shock: "Not configured",
  },
  {
    title: "Currency strength shift",
    detail: "Review sensitivity to major currency movements.",
    shock: "Not configured",
  },
  {
    title: "Correlation breakdown",
    detail: "Assess concentration when normally diversified assets move together.",
    shock: "Not configured",
  },
];

function MetricCard({
  label,
  value,
  detail,
}: {
  label: string;
  value: string;
  detail: string;
}) {
  return (
    <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
      <p className="text-xs font-medium uppercase tracking-wider text-slate-400">
        {label}
      </p>
      <p className="mt-3 text-3xl font-bold tracking-tight text-white">
        {value}
      </p>
      <p className="mt-2 text-xs leading-5 text-slate-500">{detail}</p>
    </div>
  );
}

export default function RiskAnalyticsPage() {
  const [marketScope, setMarketScope] = useState<MarketScope>("ALL");
  const [activeTab, setActiveTab] = useState<RiskTab>("overview");
  const [riskLimit, setRiskLimit] = useState("1");
  const [maxPositions, setMaxPositions] = useState("5");
  const [drawdownLimit, setDrawdownLimit] = useState("10");
  const [settingsSaved, setSettingsSaved] = useState(false);

  const tabs = useMemo(
    () => [
      { id: "overview" as const, label: "Risk Overview" },
      { id: "exposure" as const, label: "Exposure" },
      { id: "scenarios" as const, label: "Scenario Analysis" },
      { id: "controls" as const, label: "Risk Controls" },
    ],
    []
  );

  const visibleExposure = exposureRows.filter((row) => {
    if (marketScope === "ALL") return true;
    return row.market === marketScope || row.market === "All markets";
  });

  function saveLocalSettings() {
    setSettingsSaved(true);
  }

  function updateSetting(
    setter: (value: string) => void,
    value: string
  ) {
    setter(value);
    setSettingsSaved(false);
  }

  return (
    <main className="min-h-screen bg-[#080b14] text-slate-200">
      <div className="mx-auto max-w-7xl space-y-8 px-5 py-10 sm:px-8 lg:py-14">
        <section className="relative overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-[#172238] via-[#111827] to-[#101323] p-6 sm:p-9">
          <div className="pointer-events-none absolute -right-16 -top-24 h-72 w-72 rounded-full bg-violet-500/10 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-24 left-1/3 h-64 w-64 rounded-full bg-emerald-400/10 blur-3xl" />

          <div className="relative">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full border border-emerald-400/20 bg-emerald-400/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-wider text-emerald-300">
                UTIS Intelligence Suite
              </span>
              <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1 text-[11px] font-semibold text-amber-300">
                Integration Pending
              </span>
            </div>

            <div className="mt-6 grid gap-8 lg:grid-cols-[1fr_auto] lg:items-end">
              <div className="max-w-3xl">
                <p className="text-sm font-semibold uppercase tracking-[0.22em] text-emerald-300">
                  Capital Protection
                </p>
                <h1 className="mt-3 text-4xl font-black tracking-tight text-white sm:text-5xl">
                  Risk Analytics
                </h1>
                <p className="mt-4 max-w-2xl text-sm leading-7 text-slate-400 sm:text-base">
                  Understand portfolio exposure, monitor downside risk and
                  evaluate market scenarios through one structured risk
                  intelligence workspace.
                </p>
              </div>

              <div className="rounded-2xl border border-white/10 bg-black/20 p-5 lg:min-w-52">
                <p className="text-xs uppercase tracking-wider text-slate-400">
                  Risk engine
                </p>
                <p className="mt-2 text-lg font-bold text-white">
                  Not connected
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  No portfolio calculations available
                </p>
              </div>
            </div>

            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                href="/performance-reports"
                className="rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
              >
                View Performance Reports
              </Link>
              <Link
                href="/backtesting"
                className="rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
              >
                Open Backtesting Lab
              </Link>
            </div>
          </div>
        </section>

        <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <MetricCard
            label="Portfolio Risk Score"
            value="—"
            detail="Requires portfolio positions and risk engine."
          />
          <MetricCard
            label="Current Drawdown"
            value="—"
            detail="Requires a verified portfolio equity curve."
          />
          <MetricCard
            label="Total Exposure"
            value="—"
            detail="Requires connected position and allocation data."
          />
          <MetricCard
            label="Available Risk Budget"
            value="—"
            detail="Requires capital and configured risk limits."
          />
        </section>

        <section className="rounded-2xl border border-amber-400/20 bg-amber-400/[0.06] p-5">
          <div className="flex items-start gap-3">
            <span className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-amber-400/10 text-amber-300">
              !
            </span>
            <div>
              <h2 className="font-semibold text-amber-200">
                Portfolio data is not connected
              </h2>
              <p className="mt-1 text-sm leading-6 text-slate-400">
                This page is the risk analytics interface. Live portfolio
                positions, account balances, equity history and risk
                calculations have not yet been integrated. No risk values
                or scenario outcomes are being simulated or presented as
                real results.
              </p>
            </div>
          </div>
        </section>

        <section className="space-y-4">
          <div>
            <h2 className="text-xl font-bold text-white">
              Risk Intelligence Workspace
            </h2>
            <p className="mt-1 text-sm text-slate-400">
              Explore portfolio risk, exposure, stress scenarios and
              configurable risk parameters.
            </p>
          </div>

          <div className="flex flex-wrap gap-2 rounded-2xl border border-white/10 bg-[#111827] p-2">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`rounded-xl px-4 py-2.5 text-sm font-semibold transition ${
                  activeTab === tab.id
                    ? "bg-emerald-400 text-slate-950"
                    : "text-slate-400 hover:bg-white/5 hover:text-white"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {activeTab === "overview" && (
            <div className="space-y-5">
              <div className="grid gap-4 md:grid-cols-2">
                {riskAreas.map((area) => (
                  <div
                    key={area.title}
                    className="rounded-2xl border border-white/10 bg-[#111827] p-5"
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div>
                        <h3 className="font-bold text-white">
                          {area.title}
                        </h3>
                        <p className="mt-2 text-sm leading-6 text-slate-400">
                          {area.description}
                        </p>
                      </div>
                      <span className="rounded-lg border border-white/10 bg-white/5 px-2 py-1 text-[10px] font-semibold text-slate-400">
                        PENDING
                      </span>
                    </div>
                    <div className="mt-6 flex items-end justify-between border-t border-white/10 pt-4">
                      <div>
                        <p className="text-xs text-slate-500">
                          {area.metric}
                        </p>
                        <p className="mt-1 text-2xl font-bold text-white">
                          {area.value}
                        </p>
                      </div>
                      <p className="text-right text-[11px] text-slate-500">
                        {area.status}
                      </p>
                    </div>
                  </div>
                ))}
              </div>

              <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
                <h3 className="font-bold text-white">
                  Core Risk Metrics
                </h3>
                <p className="mt-1 text-sm text-slate-400">
                  Key measurements planned for the connected risk engine.
                </p>
                <div className="mt-5 overflow-x-auto">
                  <table className="w-full min-w-[520px] text-left text-sm">
                    <thead>
                      <tr className="border-b border-white/10 text-xs uppercase tracking-wider text-slate-500">
                        <th className="pb-3 pr-4 font-semibold">Metric</th>
                        <th className="pb-3 pr-4 font-semibold">Value</th>
                        <th className="pb-3 font-semibold">Data requirement</th>
                      </tr>
                    </thead>
                    <tbody>
                      {riskMetrics.map(([metric, value, requirement]) => (
                        <tr
                          key={metric}
                          className="border-b border-white/5 last:border-0"
                        >
                          <td className="py-4 pr-4 font-medium text-slate-200">
                            {metric}
                          </td>
                          <td className="py-4 pr-4 font-bold text-white">
                            {value}
                          </td>
                          <td className="py-4 text-xs text-slate-500">
                            {requirement}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}
                    {activeTab === "exposure" && (
            <div className="space-y-5">
              <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
                <div className="flex flex-wrap items-center justify-between gap-4">
                  <div>
                    <h3 className="font-bold text-white">
                      Portfolio Exposure Breakdown
                    </h3>
                    <p className="mt-1 text-sm text-slate-400">
                      Exposure by market and position direction.
                    </p>
                  </div>

                  <select
                    value={marketScope}
                    onChange={(event) =>
                      setMarketScope(event.target.value as MarketScope)
                    }
                    className="rounded-xl border border-white/10 bg-[#080b14] px-4 py-2.5 text-sm text-white outline-none focus:border-emerald-400"
                    aria-label="Filter exposure by market"
                  >
                    <option value="ALL">All Markets</option>
                    <option value="CRYPTO">Crypto</option>
                    <option value="FOREX">Forex</option>
                  </select>
                </div>

                <div className="mt-6 overflow-x-auto">
                  <table className="w-full min-w-[540px] text-left text-sm">
                    <thead>
                      <tr className="border-b border-white/10 text-xs uppercase tracking-wider text-slate-500">
                        <th className="pb-3 pr-4">Exposure Category</th>
                        <th className="pb-3 pr-4">Market</th>
                        <th className="pb-3 pr-4">Allocation</th>
                        <th className="pb-3">Exposure</th>
                      </tr>
                    </thead>
                    <tbody>
                      {visibleExposure.map((row) => (
                        <tr
                          key={row.asset}
                          className="border-b border-white/5 last:border-0"
                        >
                          <td className="py-4 pr-4 font-semibold text-white">
                            {row.asset}
                          </td>
                          <td className="py-4 pr-4 text-slate-400">
                            {row.market}
                          </td>
                          <td className="py-4 pr-4 text-slate-300">
                            {row.allocation}
                          </td>
                          <td className="py-4 text-slate-300">
                            {row.exposure}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <p className="mt-4 text-xs text-slate-500">
                  Exposure figures will appear after portfolio and
                  position data integration.
                </p>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
                  <h3 className="font-bold text-white">
                    Asset Concentration
                  </h3>
                  <div className="mt-5 flex min-h-36 items-center justify-center rounded-xl border border-dashed border-white/10 bg-white/[0.02] p-5 text-center">
                    <div>
                      <p className="text-sm font-semibold text-slate-300">
                        Allocation chart unavailable
                      </p>
                      <p className="mt-2 text-xs text-slate-500">
                        Portfolio holdings are required to calculate
                        concentration.
                      </p>
                    </div>
                  </div>
                </div>

                <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
                  <h3 className="font-bold text-white">
                    Long / Short Balance
                  </h3>
                  <div className="mt-5 flex min-h-36 items-center justify-center rounded-xl border border-dashed border-white/10 bg-white/[0.02] p-5 text-center">
                    <div>
                      <p className="text-sm font-semibold text-slate-300">
                        Position distribution unavailable
                      </p>
                      <p className="mt-2 text-xs text-slate-500">
                        Open position data is required for this analysis.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === "scenarios" && (
            <div className="space-y-5">
              <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
                <h3 className="font-bold text-white">
                  Portfolio Stress Testing
                </h3>
                <p className="mt-2 text-sm leading-6 text-slate-400">
                  Stress testing is designed to examine how a portfolio
                  could respond to adverse market conditions. These
                  scenarios are templates only; no simulation has been
                  executed.
                </p>
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                {scenarioRows.map((scenario, index) => (
                  <div
                    key={scenario.title}
                    className="rounded-2xl border border-white/10 bg-[#111827] p-5"
                  >
                    <div className="flex items-center justify-between gap-3">
                      <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-violet-400/10 text-sm font-bold text-violet-300">
                        0{index + 1}
                      </span>
                      <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1 text-[10px] font-semibold text-amber-300">
                        NOT RUN
                      </span>
                    </div>

                    <h3 className="mt-5 font-bold text-white">
                      {scenario.title}
                    </h3>
                    <p className="mt-2 min-h-12 text-sm leading-6 text-slate-400">
                      {scenario.detail}
                    </p>

                    <div className="mt-5 flex items-center justify-between border-t border-white/10 pt-4">
                      <span className="text-xs text-slate-500">
                        Scenario configuration
                      </span>
                      <span className="text-xs font-semibold text-slate-300">
                        {scenario.shock}
                      </span>
                    </div>
                  </div>
                ))}
              </div>

              <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
                <h3 className="font-bold text-white">
                  Stress Test Results
                </h3>
                <div className="mt-5 flex min-h-40 items-center justify-center rounded-xl border border-dashed border-white/10 bg-white/[0.02] p-6 text-center">
                  <div>
                    <p className="font-semibold text-slate-300">
                      No stress test results
                    </p>
                    <p className="mt-2 max-w-lg text-xs leading-6 text-slate-500">
                      A validated portfolio, historical market data and
                      scenario calculation engine must be connected
                      before results can be generated.
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === "controls" && (
            <div className="space-y-5">
              <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <h3 className="font-bold text-white">
                      Risk Parameter Configuration
                    </h3>
                    <p className="mt-2 text-sm leading-6 text-slate-400">
                      Adjust proposed risk parameters for the future
                      risk management engine.
                    </p>
                  </div>
                  <span className="rounded-full border border-amber-400/20 bg-amber-400/10 px-3 py-1 text-[10px] font-semibold text-amber-300">
                    LOCAL PREVIEW ONLY
                  </span>
                </div>

                <div className="mt-6 grid gap-5 md:grid-cols-3">
                  <label className="block">
                    <span className="text-sm font-semibold text-slate-200">
                      Risk per Position (%)
                    </span>
                    <input
                      type="number"
                      min="0.1"
                      max="10"
                      step="0.1"
                      value={riskLimit}
                      onChange={(event) =>
                        updateSetting(setRiskLimit, event.target.value)
                      }
                      className="mt-2 w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400"
                    />
                    <span className="mt-2 block text-xs text-slate-500">
                      Proposed maximum risk allocation.
                    </span>
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-slate-200">
                      Maximum Open Positions
                    </span>
                    <input
                      type="number"
                      min="1"
                      max="100"
                      step="1"
                      value={maxPositions}
                      onChange={(event) =>
                        updateSetting(setMaxPositions, event.target.value)
                      }
                      className="mt-2 w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400"
                    />
                    <span className="mt-2 block text-xs text-slate-500">
                      Proposed position-count limit.
                    </span>
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-slate-200">
                      Drawdown Alert Limit (%)
                    </span>
                    <input
                      type="number"
                      min="1"
                      max="100"
                      step="1"
                      value={drawdownLimit}
                      onChange={(event) =>
                        updateSetting(setDrawdownLimit, event.target.value)
                      }
                      className="mt-2 w-full rounded-xl border border-white/10 bg-[#080b14] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400"
                    />
                    <span className="mt-2 block text-xs text-slate-500">
                      Proposed drawdown alert threshold.
                    </span>
                  </label>
                </div>

                <div className="mt-6 flex flex-wrap items-center gap-4">
                  <button
                    type="button"
                    onClick={saveLocalSettings}
                    className="rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-emerald-300"
                  >
                    Save Local Preview
                  </button>

                  {settingsSaved && (
                    <span
                      role="status"
                      className="text-sm font-medium text-emerald-300"
                    >
                      Preview settings updated in this page.
                    </span>
                  )}
                </div>

                <p className="mt-5 text-xs leading-6 text-slate-500">
                  These values are temporary browser-page settings.
                  They are not saved to an account, database or backend
                  and do not enforce trading restrictions.
                </p>
              </div>

              <div className="rounded-2xl border border-white/10 bg-[#111827] p-5">
                <h3 className="font-bold text-white">
                  Risk Protection Modules
                </h3>

                <div className="mt-4 divide-y divide-white/5">
                  {[
                    ["Position size validation", "Planned"],
                    ["Maximum portfolio drawdown alerts", "Planned"],
                    ["Exposure limit monitoring", "Planned"],
                    ["Correlation risk warnings", "Planned"],
                    ["Capital preservation checks", "Planned"],
                  ].map(([name, status]) => (
                    <div
                      key={name}
                      className="flex flex-wrap items-center justify-between gap-3 py-4"
                    >
                      <span className="text-sm font-medium text-slate-300">
                        {name}
                      </span>
                      <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-[10px] font-semibold text-slate-400">
                        {status}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </section>

        <section className="rounded-2xl border border-white/10 bg-[#111827] p-5 sm:p-6">
          <h2 className="font-bold text-white">
            Risk Management Principles
          </h2>
          <div className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {[
              {
                title: "Capital Preservation",
                text: "Prioritize protection of trading capital.",
              },
              {
                title: "Measured Exposure",
                text: "Monitor concentration across instruments and markets.",
              },
              {
                title: "Downside Awareness",
                text: "Understand potential losses before taking risk.",
              },
              {
                title: "Validated Decisions",
                text: "Use verified data and tested calculations.",
              },
            ].map((item) => (
              <div key={item.title}>
                <h3 className="text-sm font-bold text-emerald-300">
                  {item.title}
                </h3>
                <p className="mt-2 text-xs leading-6 text-slate-400">
                  {item.text}
                </p>
              </div>
            ))}
          </div>
        </section>

        <footer className="border-t border-white/10 pt-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <p className="max-w-2xl text-xs leading-6 text-slate-500">
              UTIS provides analytical tools for research and education.
              Risk measurements depend on data quality, calculation
              methodology and configuration. This interface does not
              provide guaranteed outcomes or execute trades.
            </p>
            <Link
              href="/markets"
              className="text-sm font-semibold text-emerald-300 transition hover:text-emerald-200"
            >
              Explore Markets →
            </Link>
          </div>
        </footer>
      </div>
    </main>
  );
}
