# Stock Price Forecasting System - Design Specification

## Overview

Global stock price forecasting system for individual investors with real-time data, transformer-based ML predictions, technical analysis with buy/sell/hold signals, news sentiment, portfolio tracking with P/L, and comprehensive stock analysis dashboard.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                 Web Dashboard (React + Vite)                │
│  - Signal Cards, Portfolio View, Stock Analysis Panel       │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTP/REST + WebSocket
┌─────────────────────────▼───────────────────────────────────┐
│                  FastAPI Backend (Python)                   │
│  - Price Service, News Service, Alert Service              │
│  - Signal Engine, Portfolio Service, ML Service            │
│  - Technical Analysis with Buy/Sell/Hold Signals           │
└─────────────────────────┬───────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────┐
│             Transformer ML Engine (PyTorch)                 │
│  - TimeBERT/Chronos Based Model                            │
│  - News Sentiment Analysis (FinancialBERT)                 │
│  - Technical Indicator Calculator + Signal Generator       │
└─────────────────────────────────────────────────────────────┘
```

## Supported Exchanges

| Region | Exchanges |
|--------|-----------|
| **USA** | NYSE, NASDAQ, AMEX, Dow Jones |
| **Europe** | LSE, Euronext, DAX, IBEX, FTSE MIB |
| **Asia** | TSE (Tokyo), SSE (Shanghai), HKEX, BSE/NSE, KOSPI, SGX |
| **Other** | TSX (Canada), ASX (Australia), B3 (Brazil), DFM (Dubai) |

## Data Sources

### Primary (Free)
- **Yahoo Finance** (yfinance) - Historical and current price data for all global exchanges
- **Alpha Vantage** (free tier) - Technical indicators

### Signal Generation
Technical indicators generate clear buy/sell/hold signals with specific price levels:

| Indicator | Signal Logic |
|-----------|-------------|
| **RSI** | <30 Al, >70 Sat, 30-70 Bekle |
| **MACD** | MACD > Signal → Al, MACD < Signal → Sat |
| **Bollinger Bands** | Price < Lower Band → Al, Price > Upper Band → Sat |
| **Moving Averages** | Price > MA → Al (uptrend), Price < MA → Sat (downtrend) |
| **Support/Resistance** | Price near support → Al, Near resistance → Sat |
| **Volume** | Volume spike + price up → Strong Al signal |
| **VWAP** | Price > VWAP → Al, Price < VWAP → Sat |

## Database Schema (SQLite)

```
stocks.db       - Stock metadata (symbol, name, exchange, sector)
prices.db       - Historical OHLCV data
news.db         - Financial news articles
predictions.db  - ML model predictions
signals.db      - Generated buy/sell/hold signals
portfolio.db    - User holdings (symbol, quantity, avg_price, exchange)
alerts.db       - User-configured alerts
```

## Portfolio Tracking

### User Holdings
```
{
  "symbol": "AAPL",
  "exchange": "NASDAQ",
  "quantity": 100,
  "avg_price": 150.00,
  "current_price": 175.00,
  "profit_loss": 2500.00,
  "profit_loss_pct": 16.67%
}
```

### Portfolio Dashboard
- Total portfolio value
- Total profit/loss (amount and percentage)
- Per-holding profit/loss
- Allocation by sector/exchange
- Suggestions: "Sell X%", "Add more Y", "Take profit on Z"

## Signal Engine

Each technical indicator produces:

```
RSI: 28.5 → [AL] "Aşırı satım bölgesinde, alım fırsatı"
         → Specific price level for entry
         → Stop-loss recommendation

RSI: 72.3 → [SAT] "Aşırı alım bölgesinde, kar al"
         → Specific price level for exit
         → Target price

MACD: Bullish Cross → [AL] "MACD sinyali alım verdi"
                    → Confirmed by volume increase
                    → Target: $X

Bollinger: Price at lower band → [AL] "Bollinger alt bandında
           → Support level identified
           → Stop-loss: $X
```

## Comprehensive Stock Analysis Panel

For any stock, user gets:

1. **Summary Card**
   - Current price, change %, volume
   - Overall signal: "AL" / "SAT" / "BEKLE"

2. **All Signals Section**
   - Every indicator with its signal
   - "Neden?" açıklaması
   - Confidence score for each signal

3. **Technical Verdict**
   - "Bu hissede şu an ALIM fırsatı mı?" → Yes/No with explanation
   - "En iyi giriş noktası: $X"
   - "Stop-loss: $Y"
   - "Hedef fiyat: $Z"

4. **ML Prediction Section**
   - 5/10/30 day forecast with confidence intervals
   - Compared to current price

5. **News Sentiment**
   - Latest news with sentiment scores
   - Overall sentiment: "Pozitif" / "Negatif" / "Nötr"

6. **Portfolio Suggestions**
   - If user holds: "Bu hisseyi tut / sat / ekle"
   - If user doesn't hold: "Alınabilir / Beklenebilir / Uzak dur"

## ML Pipeline

```
Data Collection → Preprocessing → Feature Engineering → Transformer → Prediction
                        │
                        └── TimeBERT/Chronos Based Model (Pre-trained)
```

**Model Configuration:**
- Architecture: Temporal Transformer with Multi-head Attention
- Input: 60 days historical data
- Output: 5/10/30 day price predictions
- Confidence intervals: 95% prediction intervals

## Features

| Feature | Description |
|---------|-------------|
| Price Display | Real-time intraday, daily, weekly charts |
| Technical Indicators | RSI, MACD, Bollinger Bands, SMA, EMA, VWAP, Volume |
| Signal Generation | Buy/Sell/Hold signals with price levels and explanations |
| Portfolio Tracking | Add holdings, track P/L, allocation analysis |
| Price Prediction | Transformer-based 5/10/30 day forecasts |
| News Aggregation | Real-time financial news per stock |
| Sentiment Analysis | Positive/Negative/Neutral scoring |
| Price Alerts | Configurable price change notifications |
| Comprehensive Analysis | One-click full stock analysis with all signals |
| Portfolio Suggestions | AI-powered recommendations for user's holdings |

## Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18 + Vite + TailwindCSS |
| Backend | Python 3.11 + FastAPI |
| ML | PyTorch + Transformers (TimeBERT, Chronos) |
| Database | SQLite |
| Charts | Recharts + Lightweight Charts |
| HTTP Client | yfinance, Alpha Vantage SDK |
| WebSocket | Socket.io for real-time updates |

## API Endpoints

```
GET  /api/stocks                    - List all stocks
GET  /api/stocks/{symbol}           - Get stock details
GET  /api/stocks/{symbol}/price     - Current price
GET  /api/stocks/{symbol}/history   - Historical data
GET  /api/stocks/{symbol}/indicators- Technical indicators + signals
GET  /api/stocks/{symbol}/signals    - Buy/Sell/Hold signals with explanations
GET  /api/stocks/{symbol}/analysis  - Full comprehensive analysis
GET  /api/stocks/{symbol}/predict   - ML prediction
GET  /api/stocks/{symbol}/news      - Related news
GET  /api/exchanges                 - List exchanges
POST /api/portfolio                 - Add holding
GET  /api/portfolio                 - Get user portfolio
PUT  /api/portfolio/{id}            - Update holding
DELETE /api/portfolio/{id}          - Remove holding
GET  /api/portfolio/suggestions     - Portfolio recommendations
POST /api/alerts                    - Create alert
GET  /api/alerts                    - List alerts
DELETE /api/alerts/{id}             - Delete alert
```

## Project Structure

```
stock-forecaster/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── stocks.py
│   │   │   │   ├── signals.py
│   │   │   │   ├── analysis.py
│   │   │   │   ├── portfolio.py
│   │   │   │   ├── predictions.py
│   │   │   │   ├── news.py
│   │   │   │   └── alerts.py
│   │   │   └── deps.py
│   │   ├── services/
│   │   │   ├── price_service.py
│   │   │   ├── news_service.py
│   │   │   ├── sentiment_service.py
│   │   │   ├── signal_service.py
│   │   │   ├── ml_service.py
│   │   │   ├── portfolio_service.py
│   │   │   └── alert_service.py
│   │   ├── models/
│   │   │   ├── stock.py
│   │   │   ├── price.py
│   │   │   ├── signal.py
│   │   │   ├── portfolio.py
│   │   │   ├── news.py
│   │   │   └── alert.py
│   │   └── core/
│   │       ├── config.py
│   │       ├── database.py
│   │       └── logging.py
│   ├── ml/
│   │   ├── models/
│   │   │   └── temporal_transformer.py
│   │   ├── training/
│   │   │   └── trainer.py
│   │   └── inference/
│   │       └── predictor.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── SignalCard.tsx
│   │   │   ├── PortfolioView.tsx
│   │   │   ├── StockAnalysis.tsx
│   │   │   ├── PriceChart.tsx
│   │   │   ├── IndicatorCard.tsx
│   │   │   └── ...
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── StockDetail.tsx
│   │   │   ├── Portfolio.tsx
│   │   │   ├── Alerts.tsx
│   │   │   └── Exchanges.tsx
│   │   ├── hooks/
│   │   │   ├── useStock.ts
│   │   │   ├── useSignals.ts
│   │   │   ├── usePortfolio.ts
│   │   │   └── useAlerts.ts
│   │   ├── services/
│   │   │   └── api.ts
│   │   └── types/
│   │       └── index.ts
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Quality Requirements

- **Production-ready**: No bugs, clean code, comprehensive error handling
- **GitHub-ready**: Full documentation, CI/CD setup, license
- **A-grade**: TypeScript strict mode, Python type hints, comprehensive tests
