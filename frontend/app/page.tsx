import LiveMarket from "./components/LiveMarket";
import LiveSignals from "./components/LiveSignals";

const marketCategories = [
  {
    name: "Cryptocurrency",
    description: "Digital asset market analysis",
    status: "Foundation ready",
  },
  {
    name: "Forex",
    description: "Currency market analysis",
    status: "Foundation ready",
  },
];

const systemModules = [
  "Historical Market Data",
  "Live Market Data",
  "Technical Analysis",
  "Fundamental Analysis",
  "Multi-Strategy Engine",
  "Risk Management",
  "Signal Intelligence",
  "Performance Analytics",
];

export default function Home() {
  return (
    <main className="dashboard">
      <header className="topbar">
        <div className="brand">
          <span className="brand-icon">U</span>
          <span>UTIS</span>
        </div>
        <span className="status">
          <span className="status-dot" /> Development Mode
        </span>
      </header>

      <section className="hero">
        <p className="eyebrow">
          UNIVERSAL TRADING INTELLIGENCE SYSTEM
        </p>
        <h1>
          Understand Markets. <br />
          <span>Analyze Smarter.</span>
        </h1>
        <p className="hero-description">
          An intelligent research platform for cryptocurrency and forex markets.
        </p>
        <div className="hero-label">
          <span className="status-dot" /> Phase 1 — Foundation
        </div>
      </section>

      <LiveSignals />

      <LiveMarket />

      <section className="section">
        <div className="section-heading">
          <div>
            <p className="eyebrow">MARKET COVERAGE</p>
            <h2>Supported Markets</h2>
          </div>
        </div>
        <div className="market-grid">
          {marketCategories.map((market) => (
            <article className="panel" key={market.name}>
              <h3>{market.name}</h3>
              <p>{market.description}</p>
              <span className="module-status">
                {market.status}
              </span>
            </article>
          ))}
        </div>
      </section>

      <section className="section">
        <p className="eyebrow">SYSTEM DEVELOPMENT</p>
        <h2>Intelligence Modules</h2>
        <div className="module-grid">
          {systemModules.map((module) => (
            <div className="module-card" key={module}>
              <span className="module-dot" />
              {module}
            </div>
          ))}
        </div>
      </section>

      <section className="panel notice">
        <h3>Research First. Risk Always.</h3>
        <p>
          UTIS is currently under development. Trading signals will be published only after market data validation and risk checks. No real-money trade execution is enabled.
        </p>
      </section>

      <footer>
        <p> © {new Date().getFullYear()} UTIS. Trading research and educational platform. </p>
      </footer>
    </main>
  );
                                }
