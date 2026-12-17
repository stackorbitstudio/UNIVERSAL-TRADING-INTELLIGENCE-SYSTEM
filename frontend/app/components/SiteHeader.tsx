
import Link from "next/link";

const navigation = [
  { label: "Dashboard", href: "/" },
  { label: "Markets", href: "/markets" },
  { label: "Signals", href: "/signals" },
  { label: "Strategies", href: "/strategies" },
  { label: "Backtesting", href: "/backtesting" },
];

export default function SiteHeader() {
  return (
    <header className="sticky top-0 z-50 border-b border-white/10 bg-[#080b14]/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-5 py-4 sm:px-8">
        <Link
          href="/"
          className="flex items-center gap-3"
          aria-label="UTIS homepage"
        >
          <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-400 text-lg font-black text-slate-950">
            U
          </span>

          <span>
            <span className="block text-lg font-extrabold tracking-wide text-white">
              UTIS
            </span>
            <span className="hidden text-[10px] font-medium tracking-wider text-slate-400 sm:block">
              UNIVERSAL TRADING INTELLIGENCE
            </span>
          </span>
        </Link>

        <nav
          aria-label="Main navigation"
          className="flex w-full flex-wrap items-center gap-x-5 gap-y-3 text-sm sm:w-auto"
        >
          {navigation.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="font-medium text-slate-300 transition hover:text-emerald-400"
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </div>
    </header>
  );
}
