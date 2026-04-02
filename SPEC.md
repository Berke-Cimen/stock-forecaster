# Stock Price Forecasting System - Specification

## Overview
Global stock price forecasting system with technical analysis, buy/sell signals, and portfolio tracking.

## Architecture
- Backend: FastAPI (Python 3.11)
- Frontend: React 18 + Vite + TailwindCSS
- Data: Yahoo Finance API (free tier)
- ML: Chronos/TimeBERT pre-trained model

## Features
1. Real-time stock data for 18 global exchanges
2. Technical indicators (RSI, MACD, Bollinger, SMA, EMA, VWAP)
3. Buy/Sell/Hold signals with Turkish explanations
4. Portfolio tracking with P/L calculation
5. ML price predictions (5/10/30 days)
6. Price alerts
7. News sentiment analysis

## API Endpoints
- `/api/stocks/{symbol}` - Stock details
- `/api/stocks/{symbol}/signals` - Trading signals
- `/api/stocks/{symbol}/analysis` - Full analysis
- `/api/portfolio` - Portfolio management
- `/api/alerts` - Price alerts

## Supported Exchanges
NYSE, NASDAQ, AMEX, LSE, Euronext, DAX, TSE, SSE, HKEX, BSE, NSE, KOSPI, SGX, TSX, ASX, B3, DFM
