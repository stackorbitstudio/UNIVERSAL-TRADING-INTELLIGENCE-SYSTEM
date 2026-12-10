
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "UTIS | Trading Intelligence",
  description:
    "Crypto and Forex market analysis and trading signals.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
