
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

  it("renders the expected UTIS homepage content", () => {
    const page = readFrontendFile("app/page.tsx");

    expect(page).toContain("Universal Trading");
    expect(page).toContain("INTELLIGENCE SYSTEM");
    expect(page).toContain("Trading Intelligence Overview");
    expect(page).toContain("Crypto & Forex Markets");
    expect(page).toContain("Trading Signals");
  });

  it("provides links to the main dashboard sections", () => {
    const page = readFrontendFile("app/page.tsx");

    const requiredRoutes = [
      'href: "/markets"',
      'href: "/signals"',
      'href: "/strategies"',
      'href: "/backtesting"',
    ];

    for (const route of requiredRoutes) {
      expect(page).toContain(route);
    }
  });

  it("includes the live market and signal components", () => {
    const page = readFrontendFile("app/page.tsx");

    expect(page).toContain('import LiveMarket from "./components/LiveMarket"');
    expect(page).toContain('import LiveSignals from "./components/LiveSignals"');
    expect(page).toContain("<LiveMarket />");
    expect(page).toContain("<LiveSignals />");
  });

  it("includes the trading risk disclaimer", () => {
    const page = readFrontendFile("app/page.tsx");

    expect(page).toContain("Risk & Information Disclaimer");
    expect(page).toContain("does not execute trades");
    expect(page).toContain("do not guarantee future performance");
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

    expect(layout).toContain('import SiteHeader from "./components/SiteHeader"');
    expect(layout).toContain("<SiteHeader />");
    expect(layout).toContain("<SiteFooter />");
  });

  it("loads the global stylesheet", () => {
    const layout = readFrontendFile("app/layout.tsx");
    const stylesheet = readFrontendFile("app/globals.css");

    expect(layout).toContain('import "./globals.css"');
    expect(stylesheet).toContain("@tailwind base");
    expect(stylesheet).toContain("@tailwind components");
    expect(stylesheet).toContain("@tailwind utilities");
  });

  it("keeps the production static export configuration", () => {
    const config = readFrontendFile("next.config.mjs");

    expect(config).toContain('output: "export"');
    expect(config).toContain("basePath:");
    expect(config).toContain("images:");
    expect(config).toContain("unoptimized: true");
  });
});
