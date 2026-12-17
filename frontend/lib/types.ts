
// ==========================================
// UTIS — SHARED FRONTEND TYPES
// ==========================================

// ------------------------------------------
// MARKET TYPES
// ------------------------------------------

export type MarketType = "CRYPTO" | "FOREX";

export type MarketDataStatus =
  | "loading"
  | "success"
  | "error"
  | "unavailable";

export interface CryptoTicker {
  symbol: string;
  lastPrice: string;
  priceChangePercent: string;
  quoteVolume: string;
}

export interface ForexRates {
  base: string;
  rates: Record<string, number>;
  date?: string;
  timestamp?: number;
}

export interface MarketPair {
  symbol: string;
  baseAsset: string;
  quoteAsset: string;
  marketType: MarketType;
}

export interface MarketQuote {
  symbol: string;
  price: number;
  changePercent?: number;
  volume?: number;
  timestamp: number;
}

export interface MarketProviderStatus {
  provider: string;
  status: MarketDataStatus;
  lastUpdated: string | null;
  error?: string;
}

// ------------------------------------------
// CANDLE / PRICE HISTORY TYPES
// ------------------------------------------

export interface OHLCVCandle {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume?: number;
}

// ------------------------------------------
// TRADING SIGNAL TYPES
// ------------------------------------------

export type SignalDirection =
  | "BUY"
  | "SELL"
  | "WAIT"
  | "NO_TRADE";

export type SignalStatus =
  | "ACTIVE"
  | "TRIGGERED"
  | "CLOSED"
  | "EXPIRED"
  | "INVALIDATED"
  | "CANCELLED";

export interface TradingSignal {
  id?: string;
  symbol: string;
  market: MarketType;
  timeframe: string;
  direction: SignalDirection;
  status?: SignalStatus;
  strategyName: string;
  reason: string;

  entry?: number;
  stop?: number;
  target?: number;

  riskReward?: number;
  createdAt?: string;
  updatedAt?: string;
  expiresAt?: string;
  closedAt?: string;
}

export interface SignalProviderStatus {
  status: MarketDataStatus;
  lastUpdated: string | null;
  provider?: string;
  error?: string;
}

// ------------------------------------------
// STRATEGY TYPES
// ------------------------------------------

export type StrategyStatus =
  | "ACTIVE"
  | "EXPERIMENTAL"
  | "PLANNED"
  | "DISABLED";

export interface StrategyInfo {
  id: string;
  name: string;
  description: string;
  markets: MarketType[];
  timeframes: string[];
  status: StrategyStatus;
}

// ------------------------------------------
// BACKTESTING TYPES
// ------------------------------------------

export interface BacktestTrade {
  id: string;
  symbol: string;
  direction: "BUY" | "SELL";

  entryPrice: number;
  exitPrice: number;

  quantity: number;
  profitLoss: number;
  profitLossPercent: number;

  riskMultiple: number;
  entryTime: string;
  exitTime: string;

  exitReason?: string;
}

export interface BacktestReport {
  id?: string;

  strategyName: string;
  market: string;
  period: string;

  totalTrades: number;
  winningTrades: number;
  losingTrades: number;

  winRate: number;
  profitFactor: number | null;
  expectancyR: number;

  maxDrawdownPercent: number;
  netReturnPercent: number;

  isSample: boolean;

  createdAt?: string;
}

export interface EquityPoint {
  timestamp: string;
  equity: number;
  drawdownPercent?: number;
}

export interface BacktestRequest {
  strategyName: string;
  symbol: string;
  market: MarketType;
  timeframe: string;

  startDate: string;
  endDate: string;

  initialCapital: number;
}

// ------------------------------------------
// API RESPONSE TYPES
// ------------------------------------------

export interface ApiResponse<T> {
  data: T;
  message?: string;
}

export interface ApiErrorResponse {
  detail?: string;
  message?: string;
  status?: number;
}

export interface HealthStatus {
  status: string;
  [key: string]: unknown;
}

// ------------------------------------------
// DASHBOARD TYPES
// ------------------------------------------

export interface DashboardMetric {
  label: string;
  value: number | string;
  description?: string;
  changePercent?: number;
}

export interface DashboardSummary {
  cryptoMarkets: number;
  forexMarkets: number;
  activeSignals: number;
  availableStrategies: number;
  lastUpdated: string | null;
}

// ------------------------------------------
// COMMON TYPES
// ------------------------------------------

export type SortDirection = "asc" | "desc";

export type LoadingState =
  | "idle"
  | "loading"
  | "success"
  | "error";

export interface DateRange {
  startDate: string;
  endDate: string;
}

export interface Pagination {
  page: number;
  pageSize: number;
  total: number;
  totalPages: number;
}
