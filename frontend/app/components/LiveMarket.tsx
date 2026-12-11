"use client";
import { useEffect, useState } from "react";

type Crypto = { symbol: string; lastPrice: string; priceChangePercent: string; quoteVolume: string };
type Forex = { symbol: string; price: number; base: string };

export default function LiveMarket() {
  const [crypto, setCrypto] = useState<Crypto[]>([]);
  const [forex, setForex] = useState<Forex[]>([]);
  const [tab, setTab] = useState<"crypto" | "forex">("crypto");
  const [search, setSearch] = useState("");

  async function loadCrypto() {
    try {
      const res = await fetch("https://api.binance.com/api/v3/ticker/24hr");
      const data = await res.json();
      const filtered = data.filter((c: Crypto) => c.symbol.endsWith("USDT"))
        .sort((a: Crypto, b: Crypto) => parseFloat(b.quoteVolume) - parseFloat(a.quoteVolume));
      setCrypto(filtered);
    } catch {}
  }
  async function loadForex() {
    try {
      const res = await fetch("https://api.exchangerate.host/latest?base=USD");
      const data = await res.json();
      setForex(Object.keys(data.rates).map((k) => ({ symbol: "USD/" + k, price: data.rates[k], base: k })));
    } catch {}
  }

  useEffect(() => {
    loadCrypto(); loadForex();
    const t = setInterval(() => { loadCrypto(); loadForex(); }, 15000);
    return () => clearInterval(t);
  }, []);

  const q = search.toUpperCase();
  const cryptoList = crypto.filter(c => c.symbol.includes(q)).slice(0, 200);
  const forexList = forex.filter(f => f.symbol.includes(q));

  return (
    <section style={{ padding: "30px 16px", maxWidth: 900, margin: "0 auto" }}>
      <h2 style={{ fontSize: 26, fontWeight: 800, textAlign: "center" }}>🔴 LIVE MARKET - Poori Market</h2>
      <p style={{ textAlign: "center", opacity: 0.7 }}>Crypto: {crypto.length} Pairs | Forex: {forex.length} Pairs | Har 15 sec me update</p>
      <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search karo... BTC, ETH, EUR, PKR..."
        style={{ width: "100%", padding: 12, borderRadius: 10, background: "#1a1a1a", color: "#fff", border: "none", margin: "12px 0" }} />
      <div style={{ display: "flex", gap: 8, justifyContent: "center" }}>
        <button onClick={() => setTab("crypto")} style={{ padding: "10px 22px", borderRadius: 20, background: tab === "crypto" ? "#f0b90b" : "#222", color: tab === "crypto" ? "#000" : "#fff", border: "none", fontWeight: "bold" }}>CRYPTO</button>
        <button onClick={() => setTab("forex")} style={{ padding: "10px 22px", borderRadius: 20, background: tab === "forex" ? "#f0b90b" : "#222", color: tab === "forex" ? "#000" : "#fff", border: "none", fontWeight: "bold" }}>FOREX</button>
      </div>
      <div style={{ marginTop: 16 }}>
        {tab === "crypto" ? cryptoList.map((c) => {
          const ch = parseFloat(c.priceChangePercent);
          return (
            <div key={c.symbol} style={{ background: "#1a1a1a", padding: 12, margin: "6px 0", borderRadius: 10, display: "flex", justifyContent: "space-between" }}>
              <span><b>{c.symbol.replace("USDT", " / USDT")}</b><br /><small style={{ opacity: 0.6 }}>24h: {ch.toFixed(2)}%</small></span>
              <span style={{ color: ch >= 0 ? "#00ff88" : "#ff4444", fontWeight: "bold" }}>${parseFloat(c.lastPrice).toLocaleString()}</span>
            </div>
          );
        }) : forexList.map((f) => (
          <div key={f.symbol} style={{ background: "#1a1a1a", padding: 12, margin: "6px 0", borderRadius: 10, display: "flex", justifyContent: "space-between" }}>
            <span><b>{f.symbol}</b></span><span style={{ color: "#00ff88", fontWeight: "bold" }}>{f.price.toFixed(4)} {f.base}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
