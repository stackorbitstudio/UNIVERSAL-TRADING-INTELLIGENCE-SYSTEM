
import { describe, expect, it } from "vitest";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const frontendRoot = process.cwd();

function readFrontendFile(relativePath: string): string {
  const filePath = join(frontendRoot, relativePath);

  if (!existsSync(filePath)) {
    throw new Error(`Required frontend file is missing: ${relativePath}`);
  }

  return readFileSync(filePath, "utf-8");
}

describe("UTIS frontend smoke tests", () => {
  it("contains the required Next.js application files", () => {
    const requiredFiles = [
      "app/page.tsx",
      "app/layout.tsx",
      "app/globals.css",
      "next.config.mjs",
    ];

    for (const file of requiredFiles) {
      expect(existsSync(join(frontendRoot, file))).toBe(true);
    }
  });

  it("renders the expected UTIS dashboard content", () => {
    const page = readFrontendFile("app/page.tsx");

    expect(page).toContain("Universal Trading Intelligence System");
    expect(page).toContain("See the market.");
    expect(page).toContain("Understand the risk.");
    expect(page).toContain("Intelligence at a glance");
    expect(page).toContain("Two markets. One intelligence workspace.");
    expect(page).toContain("Live Market Overview");
    expect(page).toContain("Signal Intelligence");
    expect(page).toContain("Your Intelligence Workspace");
    expect(page).toContain("System Modules");
  });

  it("provides links to the main dashboard sections", () => {
    const page = readFrontendFile("app/page.tsx");

    const requiredRoutes = [
      'href: "/markets"',
      'href: "/market-screener"',
      'href: "/asset-details"',
      'href: "/technical-analysis"',
      'href: "/signals"',
      'href: "/signal-history"',
      'href: "/strategies"',
      'href: "/strategy-details"',
      'href: "/backtesting"',
      'href: "/performance-reports"',
      'href: "/risk-analytics"',
    ];

    for (const route of requiredRoutes) {
      expect(page).toContain(route);
    }
  });

  it("includes the live market and signal components", () => {
    const page = readFrontendFile("app/page.tsx");

    expect(page).toContain(
      'import LiveMarket from "./components/LiveMarket"'
    );
    expect(page).toContain(
      'import LiveSignals from "./components/LiveSignals"'
    );
    expect(page).toContain("<LiveMarket />");
    expect(page).toContain("<LiveSignals />");
  });

  it("includes the trading risk and research disclaimer", () => {
    const page = readFrontendFile("app/page.tsx");

    expect(page).toContain("Risk, Data and Research Disclaimer");
    expect(page).toMatch(/does not\s+execute trades/);
    expect(page).toContain("Nothing on");
    expect(page).toContain("guarantees profitability");
  });

  it("defines valid English-language page metadata and viewport", () => {
    const layout = readFrontendFile("app/layout.tsx");

    expect(layout).toMatch(
      /import\s+type\s*\{\s*Metadata\s*,\s*Viewport\s*\}\s*from\s*["']next["']/
    );
    expect(layout).toContain("export const metadata: Metadata");
    expect(layout).toContain("export const viewport: Viewport");
    expect(layout).toContain("Universal Trading Intelligence System");
    expect(layout).toContain('<html lang="en">');
    expect(layout).toContain("{children}");
  });

  it("includes the shared site header and footer", () => {
    const layout = readFrontendFile("app/layout.tsx");

    expect(layout).toContain(
      'import SiteHeader from "./components/SiteHeader"'
    );
    expect(layout).toContain("<SiteHeader />");
    expect(layout).toContain("<SiteFooter />");
  });

  it("loads the global stylesheet and Tailwind layers", () => {
    const layout = readFrontendFile("app/layout.tsx");
    const stylesheet = readFrontendFile("app/globals.css");

    expect(layout).toContain('import "./globals.css"');
    expect(stylesheet).toContain("@tailwind base");
    expect(stylesheet).toContain("@tailwind components");
    expect(stylesheet).toContain("@tailwind utilities");
  });

  it("uses the Vercel-compatible Next.js configuration", () => {
    const config = readFrontendFile("next.config.mjs");

    expect(config).toContain("reactStrictMode: true");
    expect(config).toContain("images:");
    expect(config).toContain("unoptimized: true");

    // Vercel serves the application from the domain root.
    // GitHub Pages static-export settings must not be present.
    expect(config).not.toMatch(/^\s*output\s*:/m);
    expect(config).not.toMatch(/^\s*basePath\s*:/m);
  });

  it("includes the frontend application in Tailwind scanning paths", () => {
    const config = readFrontendFile("tailwind.config.ts");

    expect(config).toContain("./app/**/*.{js,ts,jsx,tsx,mdx}");
  });
});
