
import Link from "next/link";

const primaryNavigation = [
  { label: "Dashboard", href: "/" },
];

const navigationGroups = [
  {
    label: "Markets",
    links: [
      { label: "Markets Overview", href: "/markets" },
      { label: "Market Screener", href: "/market-screener" },
      { label: "Asset Details", href: "/asset-details" },
    ],
  },
  {
    label: "Analysis",
    links: [
      { label: "Technical Analysis", href: "/technical-analysis" },
      { label: "Trading Signals", href: "/signals" },
      { label: "Signal History", href: "/signal-history" },
      { label: "Risk Analytics", href: "/risk-analytics" },
    ],
  },
  {
    label: "Research",
    links: [
      { label: "Strategy Library", href: "/strategies" },
      { label: "Strategy Details", href: "/strategy-details" },
      { label: "Backtesting Lab", href: "/backtesting" },
      { label: "Performance Reports", href: "/performance-reports" },
    ],
  },
];

function NavigationDropdown({
  label,
  links,
}: {
  label: string;
  links: { label: string; href: string }[];
}) {
  return (
    <details className="group relative">
      <summary className="flex cursor-pointer list-none items-center gap-2 rounded-lg px-3 py-2 text-sm font-semibold text-slate-300 transition hover:bg-white/[0.05] hover:text-emerald-300 [&::-webkit-details-marker]:hidden">
        {label}
        <span
          aria-hidden="true"
          className="text-[10px] text-slate-500 transition group-open:rotate-180"
        >
          ▼
        </span>
      </summary>

      <div className="absolute left-0 top-full z-50 mt-2 min-w-56 rounded-xl border border-white/10 bg-[#111827] p-2 shadow-2xl shadow-black/40">
        {links.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            className="block rounded-lg px-4 py-3 text-sm font-medium text-slate-300 transition hover:bg-emerald-400/10 hover:text-emerald-300"
          >
            {item.label}
          </Link>
        ))}
      </div>
    </details>
  );
}

export default function SiteHeader() {
  return (
    <header className="sticky top-0 z-50 border-b border-white/[0.08] bg-[#080b14]/95 shadow-lg shadow-black/10 backdrop-blur-xl">
      <div className="mx-auto flex max-w-[1600px] flex-col gap-3 px-4 py-3 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between gap-4">
          <Link
            href="/"
            className="flex shrink-0 items-center gap-3"
            aria-label="UTIS homepage"
          >
            <span className="flex h-11 w-11 items-center justify-center rounded-xl border border-emerald-300/20 bg-gradient-to-br from-emerald-300 to-emerald-500 text-xl font-black text-[#080b14] shadow-lg shadow-emerald-500/10">
              U
            </span>

            <span>
              <span className="block text-lg font-black tracking-[0.16em] text-white">
                UTIS
              </span>
              <span className="hidden text-[9px] font-semibold tracking-[0.14em] text-slate-500 sm:block">
                UNIVERSAL TRADING INTELLIGENCE
              </span>
            </span>
          </Link>

          <div className="hidden items-center gap-2 rounded-full border border-emerald-400/15 bg-emerald-400/[0.05] px-3 py-2 md:flex">
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
            <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-300">
              Intelligence Workspace
            </span>
          </div>

          <details className="group relative md:hidden">
            <summary className="flex cursor-pointer list-none items-center gap-2 rounded-xl border border-white/10 bg-white/[0.04] px-4 py-3 text-sm font-semibold text-white [&::-webkit-details-marker]:hidden">
              <span className="text-lg">☰</span>
              <span>Menu</span>
            </summary>

            <div className="absolute right-0 top-full z-50 mt-3 max-h-[75vh] w-[min(88vw,340px)] overflow-y-auto rounded-2xl border border-white/10 bg-[#111827] p-3 shadow-2xl shadow-black/50">
              {primaryNavigation.map((item) => (
                <Link
                  key={item.href}
                  href={item.href}
                  className="mb-2 block rounded-xl bg-emerald-400/10 px-4 py-3 text-sm font-bold text-emerald-300"
                >
                  {item.label}
                </Link>
              ))}

              {navigationGroups.map((group) => (
                <div
                  key={group.label}
                  className="border-t border-white/[0.07] py-3"
                >
                  <p className="px-3 pb-2 text-[10px] font-bold uppercase tracking-[0.18em] text-emerald-400">
                    {group.label}
                  </p>

                  {group.links.map((item) => (
                    <Link
                      key={item.href}
                      href={item.href}
                      className="block rounded-lg px-3 py-3 text-sm font-medium text-slate-300 transition hover:bg-white/[0.05] hover:text-emerald-300"
                    >
                      {item.label}
                    </Link>
                  ))}
                </div>
              ))}
            </div>
          </details>
        </div>

        <nav
          aria-label="Main navigation"
          className="hidden items-center gap-2 border-t border-white/[0.06] pt-2 md:flex"
        >
          {primaryNavigation.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="rounded-lg px-3 py-2 text-sm font-semibold text-emerald-300 transition hover:bg-emerald-400/10"
            >
              {item.label}
            </Link>
          ))}

          {navigationGroups.map((group) => (
            <NavigationDropdown
              key={group.label}
              label={group.label}
              links={group.links}
            />
          ))}

          <div className="ml-auto hidden text-[10px] font-medium tracking-wider text-slate-600 xl:block">
            CRYPTO • FOREX • MARKET INTELLIGENCE
          </div>
        </nav>
      </div>
    </header>
  );
}
