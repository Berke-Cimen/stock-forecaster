export interface Stock {
  symbol: string
  name: string
  exchange: string
  currency: string
  sector?: string
  industry?: string
}

export interface CurrentPrice {
  symbol: string
  current_price: number
  change: number
  change_percent: number
  volume: number
  timestamp: string
}

export interface PriceData {
  symbol: string
  date: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface Signal {
  indicator: string
  signal: 'AL' | 'SAT' | 'BEKLE'
  value: number
  message: string
  price_level?: number
  target_price?: number
  stop_loss?: number
  confidence: number
}

export interface SignalSet {
  symbol: string
  signals: Signal[]
  overall_signal: 'AL' | 'SAT' | 'BEKLE'
  summary: string
}

export interface TechnicalIndicators {
  symbol: string
  rsi?: number
  macd?: number
  macd_signal?: number
  macd_histogram?: number
  bollinger_upper?: number
  bollinger_middle?: number
  bollinger_lower?: number
  sma_20?: number
  sma_50?: number
  sma_200?: number
  ema_12?: number
  ema_26?: number
  vwap?: number
  volume?: number
  avg_volume?: number
}

export interface Holding {
  id?: number
  symbol: string
  exchange: string
  quantity: number
  avg_price: number
  current_price?: number
  profit_loss?: number
  profit_loss_percent?: number
}

export interface Portfolio {
  total_value: number
  total_cost: number
  total_profit_loss: number
  total_profit_loss_percent: number
  holdings: Holding[]
}

export interface PortfolioSuggestion {
  symbol: string
  action: 'sat' | 'ekle' | 'tut' | 'alis-dusun'
  reason: string
  urgency: 'yuksek' | 'orta' | 'dusuk'
}

export interface Prediction {
  symbol: string
  current_price: number
  prediction_days: number
  predicted_price: number
  confidence_low: number
  confidence_high: number
  change_percent: number
  trend: string
}

export interface FullAnalysis {
  symbol: string
  exchange: string
  current_price: number
  change_percent: number
  volume: number
  verdict: {
    action: string
    reason: string
    confidence: number
  }
  indicators: TechnicalIndicators
  signals: SignalSet
  price_levels: {
    support: number
    resistance: number
    stop_loss: number
    target: number
  }
  predictions: {
    '5_day': Prediction
    '10_day': Prediction
    '30_day': Prediction
  }
  user_holding?: Holding
  suggestions: {
    entry?: number
    exit?: number
    stop_loss: number
    risk_reward: string
  }
}

export interface Exchange {
  code: string
  name: string
  region: string
}

export interface NewsArticle {
  id: number
  title: string
  summary?: string
  url: string
  source: string
  published_at: string
  sentiment: 'pozitif' | 'negatif' | 'nötr'
  sentiment_score: number
}
