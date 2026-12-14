"use client";
import { useEffect, useState } from "react";
import { Candle, Signal, evaluate } from "../../lib/strategy";

const SYMBOLS = ["BTCUSDT", "ETHUSDT"];
type Row = { symbol: string; signal?: Signal; closedAt?: number; error?: string };

async function load(symbol: string): Promise<Row> {
  try {
    const res = await fetch(`https://api.binance.com/api/v3/klines?symbol=${symbol}&interval=4h&limit=301`);
    if (!res.ok) throw new Error(`Binance error ${res.status}`);
    const data: (string | number)[][] = await res.json();
    const closed = data.filter((k) => Number(k[6]) < Date.now());
    const candles: Candle[] = closed.map((k) => ({
      time: Number(k[0]), open: Number(k[1]), high: Number(k[2]), low: Number(k[3]), close: Number(k[4]),
    }));
    const closedAt = Number(closed[closed.length - 1]?.[6]);
    if (!closedAt || Date.now() - closedAt > 5 * 60 * 60 * 1000) throw new Error("Data purana hai");
    return { symbol, signal: evaluate(candles), closedAt };
  } catch (e) {
    return { symbol, error: e instanceof Error ? e.message : "Data nahi mila" };
  }
}

const COLORS = { BUY: "#00ff88", SELL: "#ff4444", WAIT: "#f0b90b", NO_TRADE: "#999" };
const price = (n: number) => n.toLocaleString(undefined, { maximumFractionDigits: 2 });

export default function LiveSignals() {
  const [rows, setRows] = useState<Row[]>([]);

  useEffect(() => {
    const refresh = () => Promise.all(SYMBOLS.map(load)).then(setRows);
    refresh();
    const timer = setInterval(refresh, 60000);
    return () => clearInterval(timer);
  }, []);

  return (
    <section style={{ padding: "30px 16px", maxWidth: 900, margin: "0 auto" }}>
      <h2 style={{ fontSize: 24, fontWeight: 800, textAlign: "center" }}>SIGNALS (4 ghante)</h2>
      {rows.length === 0 && <p style={{ textAlign: "center" }}>Load ho raha hai...</p>}
      {rows.map((r) => (
        <div key={r.symbol} style={{ background: "#1a1a1a", color: "#fff", padding: 14, margin: "8px 0", borderRadius: 10 }}>
          <b>{r.symbol.replace("USDT", " / USDT")}</b>
          {r.error && <p style={{ color: "#ff4444" }}>{r.error}</p>}
          {r.signal && (
            <>
              <p style={{ color: COLORS[r.signal.direction], fontWeight: 800, margin: "6px 0" }}>
                {r.signal.direction}: {r.signal.reason}
              </p>
              {r.signal.entry !== undefined && (
                <p style={{ margin: "6px 0" }}>
                  Entry {price(r.signal.entry)} | Stop {price(r.signal.stop!)} | Target {price(r.signal.target!)}
                </p>
              )}
              <small style={{ opacity: 0.6 }}>Candle close: {new Date(r.closedAt!).toLocaleString()}</small>
            </>
          )}
        </div>
      ))}
      <p style={{ opacity: 0.7, fontSize: 13 }}>
        Yeh test strategy hai, munafa sabit nahi hua. Entry candle close ki qeemat hai; abhi ka rate mukhtalif ho sakta hai. Spot par SELL ka matlab exit hai.
      </p>
    </section>
  );
}
