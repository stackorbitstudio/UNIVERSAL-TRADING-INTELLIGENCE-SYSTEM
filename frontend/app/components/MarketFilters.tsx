
"use client";

import { useMemo, useState } from "react";

export type MarketType = "all" | "crypto" | "forex";

export type MarketFilterItem = {
  symbol: string;
  name: string;
  category: "crypto" | "forex";
};

type MarketFiltersProps = {
  markets?: MarketFilterItem[];
  onFilterChange?: (filteredMarkets: MarketFilterItem[]) => void;
};

const DEFAULT_MARKETS: MarketFilterItem[] = [
  { symbol: "BTC/USDT", name: "Bitcoin", category: "crypto" },
  { symbol: "ETH/USDT", name: "Ethereum", category: "crypto" },
  { symbol: "BNB/USDT", name: "BNB", category: "crypto" },
  { symbol: "SOL/USDT", name: "Solana", category: "crypto" },
  { symbol: "XRP/USDT", name: "XRP", category: "crypto" },
  { symbol: "EUR/USD", name: "Euro / US Dollar", category: "forex" },
  { symbol: "GBP/USD", name: "British Pound / US Dollar", category: "forex" },
  { symbol: "USD/JPY", name: "US Dollar / Japanese Yen", category: "forex" },
  { symbol: "USD/CHF", name: "US Dollar / Swiss Franc", category: "forex" },
  { symbol: "AUD/USD", name: "Australian Dollar / US Dollar", category: "forex" },
  { symbol: "USD/CAD", name: "US Dollar / Canadian Dollar", category: "forex" },
];

export default function MarketFilters({
  markets = DEFAULT_MARKETS,
  onFilterChange,
}: MarketFiltersProps) {
  const [marketType, setMarketType] = useState<MarketType>("all");
  const [search, setSearch] = useState("");

  const filteredMarkets = useMemo(() => {
    const normalizedSearch = search.trim().toLowerCase();

    return markets.filter((market) => {
      const matchesType =
        marketType === "all" || market.category === marketType;

      const matchesSearch =
        normalizedSearch.length === 0 ||
        market.symbol.toLowerCase().includes(normalizedSearch) ||
        market.name.toLowerCase().includes(normalizedSearch);

      return matchesType && matchesSearch;
    });
  }, [markets, marketType, search]);

  function updateMarketType(value: MarketType) {
    setMarketType(value);
    const normalizedSearch = search.trim().toLowerCase();

    const nextFiltered = markets.filter((market) => {
      const matchesType = value === "all" || market.category === value;
      const matchesSearch =
        normalizedSearch.length === 0 ||
        market.symbol.toLowerCase().includes(normalizedSearch) ||
        market.name.toLowerCase().includes(normalizedSearch);

      return matchesType && matchesSearch;
    });

    onFilterChange?.(nextFiltered);
  }

  function updateSearch(value: string) {
    setSearch(value);
    const normalizedSearch = value.trim().toLowerCase();

    const nextFiltered = markets.filter((market) => {
      const matchesType =
        marketType === "all" || market.category === marketType;
      const matchesSearch =
        normalizedSearch.length === 0 ||
        market.symbol.toLowerCase().includes(normalizedSearch) ||
        market.name.toLowerCase().includes(normalizedSearch);

      return matchesType && matchesSearch;
    });

    onFilterChange?.(nextFiltered);
  }

  function resetFilters() {
    setSearch("");
    setMarketType("all");
    onFilterChange?.(markets);
  }

  return (
    <section
      className="rounded-2xl border border-white/10 bg-gradient-to-br from-[#11152b] to-[#0b0e20] p-5"
      aria-label="Market filters"
    >
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div className="flex-1">
          <label
            htmlFor="market-search"
            className="mb-2 block text-sm font-semibold text-slate-300"
          >
            Search markets
          </label>
          <input
            id="market-search"
            type="search"
            value={search}
            onChange={(event) => updateSearch(event.target.value)}
            placeholder="Search symbol or currency..."
            className="w-full rounded-xl border border-white/10 bg-[#080b1b] px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-cyan-400/60 focus:ring-2 focus:ring-cyan-400/10"
          />
        </div>

        <div>
          <span className="mb-2 block text-sm font-semibold text-slate-300">
            Market category
          </span>
          <div
            className="flex flex-wrap gap-2"
            role="group"
            aria-label="Choose market category"
          >
            {(
              [
                { value: "all", label: "All Markets" },
                { value: "crypto", label: "Crypto" },
                { value: "forex", label: "Forex" },
              ] as const
            ).map((option) => (
              <button
                key={option.value}
                type="button"
                onClick={() => updateMarketType(option.value)}
                aria-pressed={marketType === option.value}
                className={`rounded-lg px-4 py-2 text-sm font-semibold transition ${
                  marketType === option.value
                    ? "bg-gradient-to-r from-violet-500 to-blue-500 text-white shadow-lg shadow-violet-950/30"
                    : "border border-white/10 bg-white/5 text-slate-300 hover:bg-white/10"
                }`}
              >
                {option.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-5 flex items-center justify-between gap-3">
        <p className="text-sm text-slate-400" aria-live="polite">
          {filteredMarkets.length} matching market
          {filteredMarkets.length === 1 ? "" : "s"}
        </p>
        <button
          type="button"
          onClick={resetFilters}
          className="text-sm font-semibold text-cyan-300 transition hover:text-blue-300"
        >
          Reset filters
        </button>
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {filteredMarkets.map((market) => (
          <div
            key={`${market.category}-${market.symbol}`}
            className="rounded-xl border border-white/10 bg-white/[0.03] p-4 transition hover:border-cyan-400/30 hover:bg-cyan-400/[0.04]"
          >
            <div className="flex items-center justify-between gap-3">
              <span className="font-bold text-white">{market.symbol}</span>
              <span className="rounded-full bg-white/5 px-2 py-1 text-[10px] uppercase tracking-wider text-slate-400">
                {market.category}
              </span>
            </div>
            <p className="mt-2 text-sm text-slate-400">{market.name}</p>
          </div>
        ))}

        {filteredMarkets.length === 0 && (
          <p className="col-span-full rounded-xl border border-white/10 p-5 text-center text-sm text-slate-400">
            No markets match your search.
          </p>
        )}
      </div>
    </section>
  );
}
