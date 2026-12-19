import type { Metadata, Viewport } from "next";
import SiteHeader from "./components/SiteHeader";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "UTIS | Universal Trading Intelligence System",
    template: "%s | UTIS",
  },
  description:
    "A premium multi-market trading intelligence platform for cryptocurrency and forex market analysis, technical indicators, trading signals, strategy research, backtesting and risk analytics.",
  applicationName: "Universal Trading Intelligence System",
  keywords: [
    "UTIS",
    "Crypto Market Intelligence",
    "Forex Market Intelligence",
    "Trading Analysis",
    "Technical Indicators",
    "Trading Signals",
    "Strategy Research",
    "Backtesting",
    "Risk Analytics",
  ],
  authors: [
    {
      name: "Universal Trading Intelligence System",
    },
  ],
  openGraph: {
    title: "UTIS | Universal Trading Intelligence System",
    description:
      "Explore cryptocurrency and forex markets with advanced analytics, strategy research and risk intelligence.",
    siteName: "Universal Trading Intelligence System",
    type: "website",
  },
  robots: {
    index: true,
    follow: true,
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#080B14",
  colorScheme: "dark",
};

function SiteFooter() {
  return (
    <footer className="border-t border-white/10 bg-[#080b14]">
      <div className="mx-auto flex max-w-[1600px] flex-col gap-5 px-5 py-8 sm:px-8 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <p className="text-sm font-bold tracking-[0.18em] text-white">
            UTIS
          </p>
          <p className="mt-1 text-xs text-slate-500">
            Universal Trading Intelligence System
          </p>
        </div>

        <p className="max-w-2xl text-xs leading-6 text-slate-500">
          UTIS provides market research and analytical information.
          Data may be delayed or unavailable. Signals and historical
          results are experimental and do not guarantee future
          performance. UTIS does not execute trades.
        </p>

        <p className="shrink-0 text-xs text-slate-500">
          © {new Date().getFullYear()} UTIS. All rights reserved.
        </p>
      </div>
    </footer>
  );
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-[#080b14] text-white antialiased">
        <div className="flex min-h-screen flex-col">
          <SiteHeader />

          <div className="min-w-0 flex-1">{children}</div>

          <SiteFooter />
        </div>
      </body>
    </html>
  );
}
