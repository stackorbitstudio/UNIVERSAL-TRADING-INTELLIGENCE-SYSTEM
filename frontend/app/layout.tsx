
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "UTIS | Universal Trading Intelligence System",
    template: "%s | UTIS",
  },
  description:
    "Universal Trading Intelligence System — cryptocurrency and forex market intelligence, technical analysis, trading signals, strategy research and backtesting.",
  applicationName: "Universal Trading Intelligence System",
  keywords: [
    "UTIS",
    "Universal Trading Intelligence System",
    "Crypto Analysis",
    "Forex Analysis",
    "Trading Signals",
    "Technical Analysis",
    "Backtesting",
    "Risk Management",
  ],
  authors: [
    {
      name: "Universal Trading Intelligence System",
    },
  ],
  openGraph: {
    title: "UTIS | Universal Trading Intelligence System",
    description:
      "Explore cryptocurrency and forex market intelligence, analytical signals, strategies and historical testing.",
    siteName: "Universal Trading Intelligence System",
    type: "website",
  },
  robots: {
    index: true,
    follow: true,
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-[#080b14] text-white antialiased">
        {children}
      </body>
    </html>
  );
}
