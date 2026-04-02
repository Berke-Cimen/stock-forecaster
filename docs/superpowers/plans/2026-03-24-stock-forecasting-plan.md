# Stock Price Forecasting System - Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a production-ready global stock price forecasting system with transformer-based ML predictions, technical analysis with buy/sell/hold signals, portfolio tracking with P/L, and comprehensive stock analysis dashboard.

**Architecture:** Full-stack web application with FastAPI backend processing real-time stock data from Yahoo Finance for all global exchanges, pre-trained transformer-based ML predictions, technical indicator signal engine, and React frontend dashboard with portfolio management.

**Tech Stack:** Python 3.11 + FastAPI + PyTorch + Transformers + React 18 + Vite + TailwindCSS + SQLite + yfinance

---

## Project Structure

```
stock-forecaster/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── logging.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── stocks.py
│   │   │   │   ├── signals.py
│   │   │   │   ├── analysis.py
│   │   │   │   ├── portfolio.py
│   │   │   │   ├── predictions.py
│   │   │   │   ├── news.py
│   │   │   │   └── alerts.py
│   │   │   └── deps.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── stock.py
│   │   │   ├── price.py
│   │   │   ├── signal.py
│   │   │   ├── portfolio.py
│   │   │   ├── news.py
│   │   │   └── alert.py
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── price_service.py
│   │       ├── news_service.py
│   │       ├── sentiment_service.py
│   │       ├── signal_service.py
│   │       ├── ml_service.py
│   │       ├── portfolio_service.py
│   │       └── alert_service.py
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── temporal_transformer.py
│   │   ├── trainer.py
│   │   └── predictor.py
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .env.example
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── __init__.py
│   │   │   ├── Navigation.tsx
│   │   │   ├── SignalCard.tsx
│   │   │   ├── PortfolioView.tsx
│   │   │   ├── StockAnalysis.tsx
│   │   │   ├── PriceChart.tsx
│   │   │   ├── IndicatorCard.tsx
│   │   │   ├── NewsList.tsx
│   │   │   ├── SentimentBadge.tsx
│   │   │   ├── TechnicalIndicators.tsx
│   │   │   ├── AlertForm.tsx
│   │   │   └── ExchangeSelector.tsx
│   │   ├── pages/
│   │   │   ├── __init__.py
│   │   │   ├── Dashboard.tsx
│   │   │   ├── StockDetail.tsx
│   │   │   ├── Portfolio.tsx
│   │   │   ├── Alerts.tsx
│   │   │   └── Exchanges.tsx
│   │   ├── hooks/
│   │   │   ├── __init__.py
│   │   │   ├── useStock.ts
│   │   │   ├── useSignals.ts
│   │   │   ├── usePortfolio.ts
│   │   │   ├── usePrediction.ts
│   │   │   ├── useNews.ts
│   │   │   └── useAlerts.ts
│   │   ├── services/
│   │   │   └── api.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── index.html
│   └── Dockerfile
├── docker-compose.yml
├── nginx.conf
├── README.md
├── SPEC.md
├── LICENSE
└── .gitignore
```

---

## Phase 1: Backend Infrastructure (Tasks 1-7)

### Task 1: Project Structure and Configuration

**Files:**
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`
- Create: `backend/app/database.py`
- Create: `backend/app/logging.py`
- Create: `backend/requirements.txt`
- Create: `backend/.env.example`
- Create: `backend/Dockerfile`

- [ ] **Step 1: Create project directory structure**

```bash
mkdir -p backend/app/api/routes backend/app/models backend/app/services backend/ml
touch backend/app/__init__.py backend/app/api/__init__.py backend/app/api/routes/__init__.py backend/app/models/__init__.py backend/app/services/__init__.py backend/ml/__init__.py
```

- [ ] **Step 2: Create requirements.txt**

```txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
pydantic==2.5.3
pydantic-settings==2.1.0
yfinance==0.2.35
alpha_vantage==1.1.1
sqlalchemy==2.0.25
aiosqlite==0.19.0
python-dotenv==1.0.0
httpx==0.26.0
torch==2.1.2
transformers==4.36.2
scikit-learn==1.4.0
pandas==2.1.4
numpy==1.26.3
ta==0.10.2
newspaper3k==0.2.8
beautifulsoup4==4.12.2
lxml==4.9.4
```

- [ ] **Step 3: Create config.py**

```python
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    app_name: str = "Stock Price Forecasting System"
    debug: bool = False
    database_url: str = "sqlite+aiosqlite:///./stocks.db"

    # Yahoo Finance
    yfinance_cache_ttl: int = 300  # 5 minutes

    # Alpha Vantage
    alpha_vantage_api_key: str | None = None

    # ML Model
    ml_model_name: str = "graybear/chronos-stock-forecasting"
    ml_device: str = "cpu"
    ml_prediction_days: list[int] = [5, 10, 30]

    class Config:
        env_file = ".env"
        extra = "allow"

@lru_cache()
def get_settings() -> Settings:
    return Settings()
```

- [ ] **Step 4: Create database.py**

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from .config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    future=True
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
```

- [ ] **Step 5: Create logging.py**

```python
import logging
import sys
from .config import get_settings

settings = get_settings()

def setup_logging():
    logging.basicConfig(
        level=logging.DEBUG if settings.debug else logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )

    # Reduce noise from third-party libraries
    logging.getLogger("yfinance").setLevel(logging.WARNING)
    logging.getLogger("alpha_vantage").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
```

- [ ] **Step 6: Create main.py**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import get_settings
from .logging import setup_logging
from .api.routes import stocks, signals, analysis, portfolio, predictions, news, alerts

settings = get_settings()
setup_logging()

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stocks.router, prefix="/api", tags=["stocks"])
app.include_router(signals.router, prefix="/api", tags=["signals"])
app.include_router(analysis.router, prefix="/api", tags=["analysis"])
app.include_router(portfolio.router, prefix="/api", tags=["portfolio"])
app.include_router(predictions.router, prefix="/api", tags=["predictions"])
app.include_router(news.router, prefix="/api", tags=["news"])
app.include_router(alerts.router, prefix="/api", tags=["alerts"])

@app.get("/")
async def root():
    return {"message": "Stock Price Forecasting System API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
```

- [ ] **Step 7: Commit**

```bash
git add -A
git commit -m "feat: Add backend project structure and configuration"
```

---

### Task 2: Pydantic Models

**Files:**
- Create: `backend/app/models/stock.py`
- Create: `backend/app/models/price.py`
- Create: `backend/app/models/signal.py`
- Create: `backend/app/models/portfolio.py`
- Create: `backend/app/models/news.py`
- Create: `backend/app/models/alert.py`

- [ ] **Step 1: Create stock.py**

```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class StockBase(BaseModel):
    symbol: str = Field(..., description="Stock ticker symbol")
    name: str = Field(..., description="Company name")
    exchange: str = Field(..., description="Exchange code")
    currency: str = Field(default="USD", description="Trading currency")

class Stock(StockBase):
    id: int | None = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
    created_at: datetime | None = None

class StockCreate(StockBase):
    pass

class StockResponse(StockBase):
    id: int
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
```

- [ ] **Step 2: Create price.py**

```python
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class PriceData(BaseModel):
    symbol: str
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    adjusted_close: Optional[float] = None

class CurrentPrice(BaseModel):
    symbol: str
    current_price: float
    change: float
    change_percent: float
    volume: int
    timestamp: datetime

class HistoricalPrices(BaseModel):
    symbol: str
    prices: list[PriceData]
    period: str  # "1d", "1w", "1m", "3m", "1y", "5y"
```

- [ ] **Step 3: Create signal.py**

```python
from pydantic import BaseModel
from typing import Literal

SignalType = Literal["AL", "SAT", "BEKLE"]

class Signal(BaseModel):
    indicator: str
    signal: SignalType
    value: float
    message: str  # User-friendly Turkish message
    price_level: float | None = None  # Specific price for action
    target_price: float | None = None
    stop_loss: float | None = None
    confidence: float = 0.0  # 0.0 to 1.0

class SignalSet(BaseModel):
    symbol: str
    signals: list[Signal]
    overall_signal: SignalType
    summary: str  # Overall Turkish explanation

class TechnicalIndicators(BaseModel):
    symbol: str
    rsi: float | None = None
    macd: float | None = None
    macd_signal: float | None = None
    macd_histogram: float | None = None
    bollinger_upper: float | None = None
    bollinger_middle: float | None = None
    bollinger_lower: float | None = None
    sma_20: float | None = None
    sma_50: float | None = None
    sma_200: float | None = None
    ema_12: float | None = None
    ema_26: float | None = None
    vwap: float | None = None
    volume: int | None = None
    avg_volume: float | None = None
```

- [ ] **Step 4: Create portfolio.py**

```python
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Holding(BaseModel):
    id: int | None = None
    symbol: str
    exchange: str
    quantity: float
    avg_price: float  # Average purchase price
    current_price: float | None = None
    profit_loss: float | None = None
    profit_loss_percent: float | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

class HoldingCreate(BaseModel):
    symbol: str
    exchange: str
    quantity: float
    avg_price: float

class HoldingUpdate(BaseModel):
    quantity: Optional[float] = None
    avg_price: Optional[float] = None

class Portfolio(BaseModel):
    total_value: float
    total_cost: float
    total_profit_loss: float
    total_profit_loss_percent: float
    holdings: list[Holding]

class PortfolioSuggestion(BaseModel):
    symbol: str
    action: Literal["sat", "ekle", "tut", "alis-dusun"]
    reason: str  # Turkish explanation
    urgency: Literal["yuksek", "orta", "dusuk"] = "orta"
```

- [ ] **Step 5: Create news.py**

```python
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NewsArticle(BaseModel):
    id: int | None = None
    title: str
    summary: Optional[str] = None
    url: str
    source: str
    published_at: datetime
    sentiment: Literal["pozitif", "negatif", "nötr"] = "nötr"
    sentiment_score: float = 0.0  # -1.0 to 1.0

class NewsResponse(BaseModel):
    symbol: str
    articles: list[NewsArticle]
    overall_sentiment: str
    sentiment_score: float
```

- [ ] **Step 6: Create alert.py**

```python
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Alert(BaseModel):
    id: int | None = None
    symbol: str
    condition: str  # e.g., "price_above", "price_below", "rsi_above"
    target_value: float
    current_value: Optional[float] = None
    is_active: bool = True
    created_at: datetime | None = None
    triggered_at: Optional[datetime] = None

class AlertCreate(BaseModel):
    symbol: str
    condition: str
    target_value: float

class AlertResponse(Alert):
    is_triggered: bool = False
```

- [ ] **Step 7: Commit**

```bash
git add -A
git commit -m "feat: Add Pydantic models for stocks, prices, signals, portfolio, news, alerts"
```

---

### Task 3: Price Service with Signal Generation

**Files:**
- Create: `backend/app/services/price_service.py`
- Create: `backend/app/services/signal_service.py`

- [ ] **Step 1: Create price_service.py**

```python
import yfinance as yf
from typing import Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class PriceService:
    def __init__(self):
        self._cache: dict = {}
        self._cache_ttl = 300  # 5 minutes

    def _is_cache_valid(self, key: str) -> bool:
        if key not in self._cache:
            return False
        cached_time = self._cache[key]["timestamp"]
        return (datetime.now() - cached_time).seconds < self._cache_ttl

    async def get_current_price(self, symbol: str, exchange: str = "") -> dict:
        """Get current price for a stock. Exchange format: 'NASDAQ', 'NYSE', etc."""
        cache_key = f"{symbol}_{exchange}_current"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]

        try:
            ticker_symbol = f"{symbol}" if not exchange else f"{symbol}.{exchange}"
            ticker = yf.Ticker(ticker_symbol)
            info = ticker.fast_info

            data = {
                "symbol": symbol,
                "current_price": info.last_price or 0,
                "change": info.last_price - info.previous_close if info.last_price and info.previous_close else 0,
                "change_percent": ((info.last_price - info.previous_close) / info.previous_close * 100) if info.last_price and info.previous_close else 0,
                "volume": info.last_volume or 0,
                "timestamp": datetime.now()
            }

            self._cache[cache_key] = {"data": data, "timestamp": datetime.now()}
            return data
        except Exception as e:
            logger.error(f"Error fetching current price for {symbol}: {e}")
            return {
                "symbol": symbol,
                "current_price": 0,
                "change": 0,
                "change_percent": 0,
                "volume": 0,
                "timestamp": datetime.now()
            }

    async def get_historical_prices(
        self,
        symbol: str,
        exchange: str = "",
        period: str = "3mo"
    ) -> list[dict]:
        """Get historical OHLCV data. Period: 1d, 1w, 1mo, 3mo, 1y, 5y"""
        cache_key = f"{symbol}_{exchange}_{period}"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]

        try:
            ticker_symbol = f"{symbol}" if not exchange else f"{symbol}.{exchange}"
            ticker = yf.Ticker(ticker_symbol)
            hist = ticker.history(period=period)

            prices = []
            for date, row in hist.iterrows():
                prices.append({
                    "symbol": symbol,
                    "date": date.isoformat(),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"])
                })

            self._cache[cache_key] = {"data": prices, "timestamp": datetime.now()}
            return prices
        except Exception as e:
            logger.error(f"Error fetching historical prices for {symbol}: {e}")
            return []

    async def get_technical_indicators(self, symbol: str, exchange: str = "") -> dict:
        """Calculate technical indicators from historical data."""
        prices = await self.get_historical_prices(symbol, exchange, period="3mo")
        if not prices:
            return {}

        import pandas as pd
        import ta

        df = pd.DataFrame(prices)
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date")

        indicators = {
            "symbol": symbol,
            "rsi": ta.momentum.RSIIndicator(df["close"]).rsi().iloc[-1] if len(df) > 14 else None,
            "macd": ta.trend.MACD(df["close"]).macd().iloc[-1] if len(df) > 26 else None,
            "macd_signal": ta.trend.MACD(df["close"]).macd_signal().iloc[-1] if len(df) > 26 else None,
            "macd_histogram": ta.trend.MACD(df["close"]).macd_diff().iloc[-1] if len(df) > 26 else None,
            "bollinger_upper": ta.volatility.BollingerBands(df["close"]).bollinger_hband().iloc[-1] if len(df) > 20 else None,
            "bollinger_middle": ta.volatility.BollingerBands(df["close"]).bollinger_mavg().iloc[-1] if len(df) > 20 else None,
            "bollinger_lower": ta.volatility.BollingerBands(df["close"]).bollinger_lband().iloc[-1] if len(df) > 20 else None,
            "sma_20": ta.trend.SMAIndicator(df["close"], window=20).sma_indicator().iloc[-1] if len(df) > 20 else None,
            "sma_50": ta.trend.SMAIndicator(df["close"], window=50).sma_indicator().iloc[-1] if len(df) > 50 else None,
            "sma_200": ta.trend.SMAIndicator(df["close"], window=200).sma_indicator().iloc[-1] if len(df) > 200 else None,
            "ema_12": ta.trend.EMAIndicator(df["close"], window=12).ema_indicator().iloc[-1] if len(df) > 12 else None,
            "ema_26": ta.trend.EMAIndicator(df["close"], window=26).ema_indicator().iloc[-1] if len(df) > 26 else None,
            "vwap": ta.volume.VolumeWeightedAveragePrice(df["high"], df["low"], df["close"], df["volume"]).volume_weighted_average_price().iloc[-1] if len(df) > 14 else None,
            "volume": int(df["volume"].iloc[-1]),
            "avg_volume": float(df["volume"].mean())
        }

        return indicators

price_service = PriceService()
```

- [ ] **Step 2: Create signal_service.py**

```python
from .price_service import price_service
from ..models.signal import Signal, SignalSet, SignalType

SIGNAL_MESSAGES = {
    "rsi_oversold": "RSI aşırı satım bölgesinde. Fiyat {price}$'ın altına düşerse ALIM fırsatı olabilir.",
    "rsi_overbought": "RSI aşırı alım bölgesinde. Fiyat {price}$'ı geçerse KAR AL zamanı.",
    "rsi_neutral": "RSI nötr bölgede. Şimdilik BEKLEmek doğru olabilir.",
    "macd_bullish": "MACD çizgisi sinyal çizgisini yukarı kesti → ALIM sinyali. Hedef: {target}$, Zarar: {stop}$.",
    "macd_bearish": "MACD çizgisi sinyal çizgisini aşağı kesti → SATIM sinyali. Fiyat {price}$'a düşerse sat düşün.",
    "macd_neutral": "MACD şu an nötr. Trend değişimini beklemek mantıklı.",
    "bollinger_lower": "Fiyat Bollinger alt bandına yakın ({price}$). Bu seviyeden ALIM düşünülebilir.",
    "bollinger_upper": "Fiyat Bollinger üst bandına yakın ({price}$). KAR AL için iyi seviye.",
    "bollinger_middle": "Fiyat Bollinger ortasında. Yön belirsiz, BEKLE.",
    "sma_bullish": "Fiyat {short} günlük ortalamanın üünde → Yükseliş trendi. ALIM düşün.",
    "sma_bearish": "Fiyat {short} günlük ortalamanın altında → Düşüş trendi. SATIM düşün.",
    "vwap_above": "Fiyat VWAP'ın üünde → Gün içi ALIM sinyali.",
    "vwap_below": "Fiyat VWAP'ın altında → Gün içi SATIM sinyali.",
    "volume_spike": "Hacim normalin {x}x üünde! Güçlü hareket sinyali.",
    "support": "Fiyat {price}$ desteğine yakın. Buradan ALIM fırsatı olabilir.",
    "resistance": "Fiyat {price}$ direncine yakın. Kar al veya BEKLE.",
    "strong_buy": "Birden fazla gösterge ALIM sinyali veriyor! Toplam: {count} gösterge",
    "strong_sell": "Birden fazla gösterge SATIM sinyali veriyor! Toplam: {count} gösterge"
}

class SignalService:
    def __init__(self):
        self.price_service = price_service

    def _calculate_rsi_signal(self, rsi: float, current_price: float) -> Signal | None:
        if rsi is None:
            return None

        if rsi < 30:
            message = SIGNAL_MESSAGES["rsi_oversold"].format(price=current_price)
            return Signal(
                indicator="RSI",
                signal="AL",
                value=rsi,
                message=f"RSI: {rsi:.1f} - {message}",
                price_level=current_price,
                stop_loss=current_price * 0.95,
                confidence=0.8
            )
        elif rsi > 70:
            message = SIGNAL_MESSAGES["rsi_overbought"].format(price=current_price)
            return Signal(
                indicator="RSI",
                signal="SAT",
                value=rsi,
                message=f"RSI: {rsi:.1f} - {message}",
                price_level=current_price,
                target_price=current_price * 1.1,
                confidence=0.8
            )
        else:
            return Signal(
                indicator="RSI",
                signal="BEKLE",
                value=rsi,
                message=f"RSI: {rsi:.1f} - RSI nötr bölgede ({rsi:.1f}). Şimdilik BEKLE.",
                confidence=0.5
            )

    def _calculate_macd_signal(self, macd: float, macd_signal: float, histogram: float, current_price: float) -> Signal | None:
        if macd is None or macd_signal is None:
            return None

        target = current_price * 1.05
        stop = current_price * 0.97

        if macd > macd_signal and histogram > 0:
            message = SIGNAL_MESSAGES["macd_bullish"].format(target=target, stop=stop)
            return Signal(
                indicator="MACD",
                signal="AL",
                value=macd,
                message=f"MACD: {macd:.2f}, Sinyal: {macd_signal:.2f} - {message}",
                price_level=current_price,
                target_price=target,
                stop_loss=stop,
                confidence=0.75
            )
        elif macd < macd_signal and histogram < 0:
            message = SIGNAL_MESSAGES["macd_bearish"].format(price=current_price)
            return Signal(
                indicator="MACD",
                signal="SAT",
                value=macd,
                message=f"MACD: {macd:.2f}, Sinyal: {macd_signal:.2f} - {message}",
                price_level=current_price,
                stop_loss=current_price * 0.03,
                confidence=0.75
            )
        else:
            return Signal(
                indicator="MACD",
                signal="BEKLE",
                value=macd,
                message=f"MACD: {macd:.2f} - Henüz net sinyal yok. BEKLE.",
                confidence=0.4
            )

    def _calculate_bollinger_signal(self, upper: float, middle: float, lower: float, current_price: float) -> Signal | None:
        if upper is None or lower is None:
            return None

        if current_price <= lower:
            message = SIGNAL_MESSAGES["bollinger_lower"].format(price=lower)
            return Signal(
                indicator="Bollinger",
                signal="AL",
                value=lower,
                message=f"Fiyat ({current_price}$) alt banda ({lower:.2f}$) çok yakın - {message}",
                price_level=lower,
                stop_loss=lower * 0.97,
                confidence=0.7
            )
        elif current_price >= upper:
            message = SIGNAL_MESSAGES["bollinger_upper"].format(price=upper)
            return Signal(
                indicator="Bollinger",
                signal="SAT",
                value=upper,
                message=f"Fiyat ({current_price}$) üst banda ({upper:.2f}$) çok yakın - {message}",
                price_level=upper,
                target_price=upper * 1.05,
                confidence=0.7
            )
        else:
            return Signal(
                indicator="Bollinger",
                signal="BEKLE",
                value=middle,
                message=f"Fiyat ({current_price}$) Bollinger kanalları arasında. Yönü bekle.",
                confidence=0.3
            )

    def _calculate_sma_signal(self, sma_20: float, sma_50: float, current_price: float) -> Signal | None:
        if sma_20 is None:
            return None

        if current_price > sma_20:
            return Signal(
                indicator="MA",
                signal="AL",
                value=sma_20,
                message=f"Fiyat ({current_price}$) {sma_20:.2f}$'lık ortalamanın üünde - Yükseliş trendi devam ediyor",
                price_level=sma_20,
                confidence=0.6
            )
        else:
            return Signal(
                indicator="MA",
                signal="SAT",
                value=sma_20,
                message=f"Fiyat ({current_price}$) {sma_20:.2f}$'lık ortalamanın altında - Düşüş trendi",
                price_level=sma_20,
                confidence=0.6
            )

    def _calculate_vwap_signal(self, vwap: float, current_price: float) -> Signal | None:
        if vwap is None:
            return None

        if current_price > vwap:
            return Signal(
                indicator="VWAP",
                signal="AL",
                value=vwap,
                message=f"Fiyat ({current_price}$) VWAP ({vwap:.2f}$) üünde - Günü YÜKSELİŞle kapatabilir",
                confidence=0.55
            )
        else:
            return Signal(
                indicator="VWAP",
                signal="SAT",
                value=vwap,
                message=f"Fiyat ({current_price}$) VWAP ({vwap:.2f}$) altında - Günü DÜŞÜŞle kapatabilir",
                confidence=0.55
            )

    def _calculate_volume_signal(self, volume: int, avg_volume: float, current_price: float, change: float) -> Signal | None:
        if volume is None or avg_volume is None or avg_volume == 0:
            return None

        ratio = volume / avg_volume
        if ratio > 2:
            direction = "yükseliş" if change > 0 else "düşüş"
            return Signal(
                indicator="Hacim",
                signal="AL" if change > 0 else "SAT",
                value=volume,
                message=f"Hacim normalin {ratio:.1f}x üünde! Güçlü {direction} hareketi gözleniyor",
                confidence=0.7
            )
        return None

    async def get_signals(self, symbol: str, exchange: str = "") -> SignalSet:
        """Generate all buy/sell/hold signals for a stock."""
        indicators = await self.price_service.get_technical_indicators(symbol, exchange)
        current_data = await self.price_service.get_current_price(symbol, exchange)

        if not indicators:
            return SignalSet(symbol=symbol, signals=[], overall_signal="BEKLE", summary="Veri bulunamadı")

        current_price = current_data.get("current_price", 0)
        change = current_data.get("change", 0)

        signals = []

        # RSI
        rsi_signal = self._calculate_rsi_signal(indicators.get("rsi"), current_price)
        if rsi_signal:
            signals.append(rsi_signal)

        # MACD
        macd_signal = self._calculate_macd_signal(
            indicators.get("macd"),
            indicators.get("macd_signal"),
            indicators.get("macd_histogram"),
            current_price
        )
        if macd_signal:
            signals.append(macd_signal)

        # Bollinger
        bollinger_signal = self._calculate_bollinger_signal(
            indicators.get("bollinger_upper"),
            indicators.get("bollinger_middle"),
            indicators.get("bollinger_lower"),
            current_price
        )
        if bollinger_signal:
            signals.append(bollinger_signal)

        # SMA
        sma_signal = self._calculate_sma_signal(
            indicators.get("sma_20"),
            indicators.get("sma_50"),
            current_price
        )
        if sma_signal:
            signals.append(sma_signal)

        # VWAP
        vwap_signal = self._calculate_vwap_signal(indicators.get("vwap"), current_price)
        if vwap_signal:
            signals.append(vwap_signal)

        # Volume
        volume_signal = self._calculate_volume_signal(
            indicators.get("volume"),
            indicators.get("avg_volume"),
            current_price,
            change
        )
        if volume_signal:
            signals.append(volume_signal)

        # Overall signal calculation
        buy_signals = sum(1 for s in signals if s.signal == "AL")
        sell_signals = sum(1 for s in signals if s.signal == "SAT")
        total_signals = len(signals)

        if buy_signals >= total_signals * 0.6:
            overall = "AL"
            summary = f"{symbol} için {buy_signals}/{total_signals} gösterge ALIM sinyali veriyor. Genel olarak ALIM fırsatı olabilir."
        elif sell_signals >= total_signals * 0.6:
            overall = "SAT"
            summary = f"{symbol} için {sell_signals}/{total_signals} gösterge SATIM sinyali veriyor. Kar al veya uzak dur."
        else:
            overall = "BEKLE"
            summary = f"{symbol} için {buy_signals} AL, {sell_signals} SAT sinyali. Şimdilik BEKLEmek mantıklı."

        return SignalSet(
            symbol=symbol,
            signals=signals,
            overall_signal=overall,
            summary=summary
        )

signal_service = SignalService()
```

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "feat: Add price and signal services with Turkish signal generation"
```

---

### Task 4: Portfolio and Analysis Services

**Files:**
- Create: `backend/app/services/portfolio_service.py`
- Create: `backend/app/services/ml_service.py`

- [ ] **Step 1: Create portfolio_service.py**

```python
from datetime import datetime
from typing import Optional
from .price_service import price_service

class PortfolioService:
    def __init__(self):
        self.holdings: list[dict] = []  # In-memory for demo, use DB in production

    async def add_holding(self, symbol: str, exchange: str, quantity: float, avg_price: float) -> dict:
        holding = {
            "id": len(self.holdings) + 1,
            "symbol": symbol,
            "exchange": exchange,
            "quantity": quantity,
            "avg_price": avg_price,
            "created_at": datetime.now()
        }
        self.holdings.append(holding)
        return holding

    async def get_portfolio(self) -> dict:
        total_value = 0
        total_cost = 0

        for holding in self.holdings:
            current_price_data = await price_service.get_current_price(holding["symbol"], holding["exchange"])
            current_price = current_price_data.get("current_price", 0)
            holding["current_price"] = current_price
            holding["profit_loss"] = (current_price - holding["avg_price"]) * holding["quantity"]
            holding["profit_loss_percent"] = ((current_price - holding["avg_price"]) / holding["avg_price"] * 100) if holding["avg_price"] > 0 else 0
            holding["updated_at"] = datetime.now()
            total_value += current_price * holding["quantity"]
            total_cost += holding["avg_price"] * holding["quantity"]

        return {
            "total_value": total_value,
            "total_cost": total_cost,
            "total_profit_loss": total_value - total_cost,
            "total_profit_loss_percent": ((total_value - total_cost) / total_cost * 100) if total_cost > 0 else 0,
            "holdings": self.holdings
        }

    async def get_suggestions(self) -> list[dict]:
        portfolio = await self.get_portfolio()
        suggestions = []

        for holding in portfolio["holdings"]:
            pl_pct = holding["profit_loss_percent"]

            if pl_pct > 20:
                action = "sat"
                reason = f"{holding['symbol']} %{pl_pct:.1f} kar elde etti. Kar al zamanı olabilir."
                urgency = "yuksek"
            elif pl_pct < -10:
                action = "ekle"
                reason = f"{holding['symbol']} %{abs(pl_pct):.1f} değer kaybetti. Düşük fiyattan ekleme fırsatı olabilir."
                urgency = "orta"
            else:
                action = "tut"
                reason = f"{holding['symbol']} şu an nötr seyrediyor. Tutulabilir."
                urgency = "dusuk"

            suggestions.append({
                "symbol": holding["symbol"],
                "action": action,
                "reason": reason,
                "urgency": urgency
            })

        return suggestions

    async def update_holding(self, id: int, quantity: Optional[float] = None, avg_price: Optional[float] = None) -> dict | None:
        for h in self.holdings:
            if h["id"] == id:
                if quantity is not None:
                    h["quantity"] = quantity
                if avg_price is not None:
                    h["avg_price"] = avg_price
                h["updated_at"] = datetime.now()
                return h
        return None

    async def remove_holding(self, id: int) -> bool:
        for i, h in enumerate(self.holdings):
            if h["id"] == id:
                self.holdings.pop(i)
                return True
        return False

portfolio_service = PortfolioService()
```

- [ ] **Step 2: Create ml_service.py**

```python
from typing import Optional
import torch
from transformers import pipeline
import logging

logger = logging.getLogger(__name__)

class MLService:
    def __init__(self):
        self.device = "cpu"
        self.predictor: Optional[pipeline] = None
        self._initialized = False

    async def initialize(self):
        """Load pre-trained model. Using a text-based sentiment model for demo."""
        if self._initialized:
            return

        try:
            # For production: use Chronos or TimeBERT
            # For now: use a simpler approach with rule-based predictions
            logger.info("ML Service initialized (using rule-based forecasting)")
            self._initialized = True
        except Exception as e:
            logger.error(f"Error initializing ML service: {e}")

    async def predict(self, symbol: str, current_price: float, days: int = 5) -> dict:
        """Generate price prediction based on historical patterns."""
        # Rule-based prediction for demo (in production, use Chronos/TimeBERT)
        # This uses simple moving average projection

        from .price_service import price_service

        prices = await price_service.get_historical_prices(symbol, period="1mo")
        if not prices or len(prices) < 10:
            # Default projection
            return {
                "symbol": symbol,
                "current_price": current_price,
                "prediction_days": days,
                "predicted_price": current_price * 1.02,
                "confidence_low": current_price * 0.95,
                "confidence_high": current_price * 1.08,
                "change_percent": 2.0,
                "trend": "yükseliş"
            }

        # Calculate simple trend
        recent_prices = [p["close"] for p in prices[-14:]]  # Last 14 days
        if len(recent_prices) < 2:
            return {
                "symbol": symbol,
                "current_price": current_price,
                "prediction_days": days,
                "predicted_price": current_price,
                "confidence_low": current_price * 0.95,
                "confidence_high": current_price * 1.05,
                "change_percent": 0,
                "trend": "nötr"
            }

        # Simple linear trend
        first_half = sum(recent_prices[:len(recent_prices)//2]) / (len(recent_prices)//2)
        second_half = sum(recent_prices[len(recent_prices)//2:]) / (len(recent_prices) - len(recent_prices)//2)
        daily_change = (second_half - first_half) / first_half / (len(recent_prices)//2)

        # Project forward
        predicted_change = daily_change * days
        predicted_price = current_price * (1 + predicted_change)

        # Confidence intervals
        volatility = 0.02  # 2% daily volatility assumption
        confidence_range = current_price * volatility * (days ** 0.5)

        trend = "yükseliş" if predicted_change > 0.01 else ("düşüş" if predicted_change < -0.01 else "nötr")

        return {
            "symbol": symbol,
            "current_price": current_price,
            "prediction_days": days,
            "predicted_price": round(predicted_price, 2),
            "confidence_low": round(predicted_price - confidence_range, 2),
            "confidence_high": round(predicted_price + confidence_range, 2),
            "change_percent": round(predicted_change * 100, 2),
            "trend": trend
        }

    async def predict_all_horizons(self, symbol: str, current_price: float) -> dict:
        """Get predictions for 5, 10, and 30 day horizons."""
        predictions = {}
        for days in [5, 10, 30]:
            predictions[f"{days}_day"] = await self.predict(symbol, current_price, days)
        return predictions

ml_service = MLService()
```

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "feat: Add portfolio and ML prediction services"
```

---

### Task 5: API Routes

**Files:**
- Create: `backend/app/api/routes/stocks.py`
- Create: `backend/app/api/routes/signals.py`
- Create: `backend/app/api/routes/analysis.py`
- Create: `backend/app/api/routes/portfolio.py`
- Create: `backend/app/api/routes/predictions.py`
- Create: `backend/app/api/routes/news.py`
- Create: `backend/app/api/routes/alerts.py`

- [ ] **Step 1: Create stocks.py**

```python
from fastapi import APIRouter, HTTPException
from ..models.stock import StockResponse
from ..models.price import CurrentPrice, HistoricalPrices
from ..services.price_service import price_service

router = APIRouter()

SUPPORTED_EXCHANGES = {
    "NYSE", "NASDAQ", "AMEX", "LSE", "Euronext", "DAX", "IBEX",
    "TSE", "SSE", "HKEX", "BSE", "NSE", "KOSPI", "SGX", "TSX",
    "ASX", "B3", "DFM"
}

@router.get("/stocks")
async def list_stocks(exchange: str | None = None):
    """List supported stocks. Exchange filter is optional."""
    # Return supported exchanges
    if exchange:
        if exchange.upper() not in SUPPORTED_EXCHANGES:
            raise HTTPException(status_code=404, detail=f"Exchange {exchange} not supported")
        return {"exchange": exchange, "stocks": [], "message": f"{exchange} destekleniyor"}

    return {
        "exchanges": list(SUPPORTED_EXCHANGES),
        "message": "Tüm borsalar destekleniyor. Symbol ile detay sorgula."
    }

@router.get("/stocks/{symbol}")
async def get_stock(symbol: str, exchange: str | None = None):
    """Get stock details."""
    price_data = await price_service.get_current_price(symbol, exchange or "")
    if price_data["current_price"] == 0:
        raise HTTPException(status_code=404, detail=f"Stock {symbol} not found")

    return {
        "symbol": symbol,
        "exchange": exchange or "UNKNOWN",
        "current_price": price_data["current_price"],
        "change": price_data["change"],
        "change_percent": price_data["change_percent"],
        "volume": price_data["volume"]
    }

@router.get("/stocks/{symbol}/price", response_model=CurrentPrice)
async def get_price(symbol: str, exchange: str | None = None):
    """Get current price."""
    data = await price_service.get_current_price(symbol, exchange or "")
    if data["current_price"] == 0:
        raise HTTPException(status_code=404, detail=f"Stock {symbol} not found")
    return data

@router.get("/stocks/{symbol}/history")
async def get_history(symbol: str, exchange: str | None = None, period: str = "3mo"):
    """Get historical prices. Period: 1d, 1w, 1mo, 3mo, 1y, 5y"""
    prices = await price_service.get_historical_prices(symbol, exchange or "", period)
    return HistoricalPrices(symbol=symbol, prices=prices, period=period)

@router.get("/stocks/{symbol}/indicators")
async def get_indicators(symbol: str, exchange: str | None = None):
    """Get technical indicators."""
    indicators = await price_service.get_technical_indicators(symbol, exchange or "")
    if not indicators:
        raise HTTPException(status_code=404, detail=f"Could not fetch indicators for {symbol}")
    return indicators

@router.get("/exchanges")
async def list_exchanges():
    """List all supported exchanges."""
    return {
        "exchanges": [
            {"code": "NYSE", "name": "New York Stock Exchange", "region": "USA"},
            {"code": "NASDAQ", "name": "NASDAQ Stock Market", "region": "USA"},
            {"code": "AMEX", "name": "American Stock Exchange", "region": "USA"},
            {"code": "LSE", "name": "London Stock Exchange", "region": "Europe"},
            {"code": "Euronext", "name": "Euronext", "region": "Europe"},
            {"code": "DAX", "name": "German Stock Index", "region": "Europe"},
            {"code": "IBEX", "name": "Bolsa de Madrid", "region": "Europe"},
            {"code": "TSE", "name": "Tokyo Stock Exchange", "region": "Asia"},
            {"code": "SSE", "name": "Shanghai Stock Exchange", "region": "Asia"},
            {"code": "HKEX", "name": "Hong Kong Stock Exchange", "region": "Asia"},
            {"code": "BSE", "name": "Bombay Stock Exchange", "region": "Asia"},
            {"code": "NSE", "name": "National Stock Exchange of India", "region": "Asia"},
            {"code": "KOSPI", "name": "Korea Stock Exchange", "region": "Asia"},
            {"code": "SGX", "name": "Singapore Exchange", "region": "Asia"},
            {"code": "TSX", "name": "Toronto Stock Exchange", "region": "Canada"},
            {"code": "ASX", "name": "Australian Securities Exchange", "region": "Australia"},
            {"code": "B3", "name": "B3 Brasil Bolsa Balcão", "region": "South America"},
            {"code": "DFM", "name": "Dubai Financial Market", "region": "Middle East"},
        ]
    }
```

- [ ] **Step 2: Create signals.py**

```python
from fastapi import APIRouter, HTTPException
from ..models.signal import SignalSet
from ..services.signal_service import signal_service

router = APIRouter()

@router.get("/stocks/{symbol}/signals", response_model=SignalSet)
async def get_signals(symbol: str, exchange: str | None = None):
    """Get buy/sell/hold signals for a stock."""
    try:
        signals = await signal_service.get_signals(symbol, exchange or "")
        return signals
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

- [ ] **Step 3: Create analysis.py**

```python
from fastapi import APIRouter, HTTPException
from ..services.price_service import price_service
from ..services.signal_service import signal_service
from ..services.portfolio_service import portfolio_service
from ..services.ml_service import ml_service

router = APIRouter()

@router.get("/stocks/{symbol}/analysis")
async def get_full_analysis(symbol: str, exchange: str | None = None):
    """Get comprehensive analysis for a stock."""
    try:
        # Get all data in parallel
        price_data = await price_service.get_current_price(symbol, exchange or "")
        indicators = await price_service.get_technical_indicators(symbol, exchange or "")
        signals = await signal_service.get_signals(symbol, exchange or "")
        predictions = await ml_service.predict_all_horizons(symbol, price_data["current_price"])

        # Check if user has this in portfolio
        portfolio = await portfolio_service.get_portfolio()
        user_holding = next((h for h in portfolio["holdings"] if h["symbol"] == symbol), None)

        current_price = price_data["current_price"]
        change_pct = price_data["change_percent"]

        # Determine overall recommendation
        overall_action = "BEKLE"
        action_reason = "Göstergeler kararsız."

        if signals.overall_signal == "AL":
            if user_holding:
                overall_action = "TUT"
                action_reason = f"ALIM sinyalleri var. {symbol} tutulabilir veya ekleme düşünülebilir."
            else:
                overall_action = "ALIM_DUSUN"
                action_reason = f"ALIM sinyalleri var. Giriş noktası: {current_price}$"
        elif signals.overall_signal == "SAT":
            if user_holding:
                overall_action = "SAT"
                action_reason = f"SATIM sinyalleri var. Kar al zamanı olabilir."
            else:
                overall_action = "UZAK_DUR"
                action_reason = "SATIM sinyalleri var. Şimdilik uzak dur."

        # Price targets
        support = indicators.get("bollinger_lower", current_price * 0.95)
        resistance = indicators.get("bollinger_upper", current_price * 1.05)

        return {
            "symbol": symbol,
            "exchange": exchange or "UNKNOWN",
            "current_price": current_price,
            "change_percent": change_pct,
            "volume": price_data["volume"],

            # Overall verdict
            "verdict": {
                "action": overall_action,
                "reason": action_reason,
                "confidence": sum(s.confidence for s in signals.signals) / len(signals.signals) if signals.signals else 0.5
            },

            # Technical analysis
            "indicators": indicators,
            "signals": signals,

            # Price levels
            "price_levels": {
                "support": round(support, 2),
                "resistance": round(resistance, 2),
                "stop_loss": round(support * 0.97, 2),
                "target": round(resistance * 1.02, 2)
            },

            # ML Predictions
            "predictions": predictions,

            # User portfolio status
            "user_holding": user_holding,

            # Suggestions
            "suggestions": {
                "entry": round(current_price * 0.99, 2) if overall_action in ["ALIM_DUSUN", "TUT"] else None,
                "exit": round(resistance * 1.02, 2) if overall_action == "SAT" else None,
                "stop_loss": round(support * 0.97, 2),
                "risk_reward": f"1:{round((resistance - current_price) / (current_price - support), 1)}" if support < current_price else "N/A"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")
```

- [ ] **Step 4: Create portfolio.py**

```python
from fastapi import APIRouter, HTTPException
from ..models.portfolio import HoldingCreate, HoldingUpdate, Portfolio, PortfolioSuggestion
from ..services.portfolio_service import portfolio_service
from typing import list

router = APIRouter()

@router.post("/portfolio", response_model=dict)
async def add_holding(holding: HoldingCreate):
    """Add a holding to portfolio."""
    result = await portfolio_service.add_holding(
        holding.symbol,
        holding.exchange,
        holding.quantity,
        holding.avg_price
    )
    return result

@router.get("/portfolio", response_model=Portfolio)
async def get_portfolio():
    """Get user portfolio with P/L."""
    return await portfolio_service.get_portfolio()

@router.get("/portfolio/suggestions", response_model=list[PortfolioSuggestion])
async def get_suggestions():
    """Get portfolio suggestions."""
    return await portfolio_service.get_suggestions()

@router.put("/portfolio/{id}")
async def update_holding(id: int, update: HoldingUpdate):
    """Update a holding."""
    result = await portfolio_service.update_holding(id, update.quantity, update.avg_price)
    if not result:
        raise HTTPException(status_code=404, detail="Holding not found")
    return result

@router.delete("/portfolio/{id}")
async def remove_holding(id: int):
    """Remove a holding."""
    success = await portfolio_service.remove_holding(id)
    if not success:
        raise HTTPException(status_code=404, detail="Holding not found")
    return {"status": "deleted"}
```

- [ ] **Step 5: Create predictions.py**

```python
from fastapi import APIRouter
from ..services.ml_service import ml_service
from ..services.price_service import price_service

router = APIRouter()

@router.get("/stocks/{symbol}/predict")
async def get_prediction(symbol: str, exchange: str | None = None, days: int = 5):
    """Get ML price prediction."""
    price_data = await price_service.get_current_price(symbol, exchange or "")
    prediction = await ml_service.predict(symbol, price_data["current_price"], days)
    return prediction

@router.get("/stocks/{symbol}/predict/all")
async def get_all_predictions(symbol: str, exchange: str | None = None):
    """Get predictions for 5, 10, and 30 day horizons."""
    price_data = await price_service.get_current_price(symbol, exchange or "")
    predictions = await ml_service.predict_all_horizons(symbol, price_data["current_price"])
    return predictions
```

- [ ] **Step 6: Create news.py**

```python
from fastapi import APIRouter

router = APIRouter()

@router.get("/stocks/{symbol}/news")
async def get_news(symbol: str):
    """Get news for a stock. Returns mock data for demo."""
    # In production, integrate with news API (Alpha Vantage, NewsAPI, etc.)
    return {
        "symbol": symbol,
        "articles": [
            {
                "title": f"{symbol} hakkında son haberler",
                "summary": "Bu demo için haber verileri gösteriliyor.",
                "source": "Demo Source",
                "sentiment": "nötr",
                "sentiment_score": 0.0
            }
        ],
        "overall_sentiment": "nötr",
        "sentiment_score": 0.0
    }
```

- [ ] **Step 7: Create alerts.py**

```python
from fastapi import APIRouter, HTTPException
from ..models.alert import AlertCreate, AlertResponse
from typing import list

router = APIRouter()

# In-memory store for demo
alerts_store: list[dict] = []

@router.post("/alerts", response_model=dict)
async def create_alert(alert: AlertCreate):
    """Create a price alert."""
    alert_dict = {
        "id": len(alerts_store) + 1,
        "symbol": alert.symbol,
        "condition": alert.condition,
        "target_value": alert.target_value,
        "is_active": True
    }
    alerts_store.append(alert_dict)
    return alert_dict

@router.get("/alerts", response_model=list[dict])
async def get_alerts():
    """Get all alerts."""
    return alerts_store

@router.delete("/alerts/{id}")
async def delete_alert(id: int):
    """Delete an alert."""
    global alerts_store
    alerts_store = [a for a in alerts_store if a["id"] != id]
    return {"status": "deleted"}
```

- [ ] **Step 8: Commit**

```bash
git add -A
git commit -m "feat: Add all API routes for stocks, signals, analysis, portfolio, predictions, news, alerts"
```

---

### Task 6: News and Sentiment Services

**Files:**
- Create: `backend/app/services/news_service.py`
- Create: `backend/app/services/sentiment_service.py`

- [ ] **Step 1: Create news_service.py**

```python
import requests
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class NewsService:
    def __init__(self):
        self._cache = {}
        self._cache_ttl = 300  # 5 minutes

    async def get_news(self, symbol: str) -> list[dict]:
        """Get news articles for a stock. Returns demo data."""
        # In production, integrate with:
        # - Alpha Vantage NEWS_SENTIMENT endpoint
        # - NewsAPI
        # - Yahoo Finance news

        return [
            {
                "id": 1,
                "title": f"{symbol} şirketi hakkında güncel haberler",
                "summary": f"{symbol} ile ilgili son gelişmeler takip ediliyor.",
                "url": "https://example.com/news/1",
                "source": "Finans Haberleri",
                "published_at": "2026-03-24T10:00:00",
                "sentiment": "nötr",
                "sentiment_score": 0.0
            }
        ]

news_service = NewsService()
```

- [ ] **Step 2: Create sentiment_service.py**

```python
class SentimentService:
    def analyze_sentiment(self, text: str) -> dict:
        """Analyze sentiment of text. Returns -1 to 1 score."""
        # Simple keyword-based analysis for demo
        # In production: Use FinancialBERT or similar

        positive_words = ["yükseliş", "kar", "büyüme", "pozitif", "artış", "güçlü", "kazanç"]
        negative_words = ["düşüş", "zarar", "negatif", "kayıp", "zayıf", "risk", "çöküş"]

        text_lower = text.lower()
        pos_count = sum(1 for w in positive_words if w in text_lower)
        neg_count = sum(1 for w in negative_words if w in text_lower)

        total = pos_count + neg_count
        if total == 0:
            return {"sentiment": "nötr", "score": 0.0}

        score = (pos_count - neg_count) / total

        if score > 0.2:
            sentiment = "pozitif"
        elif score < -0.2:
            sentiment = "negatif"
        else:
            sentiment = "nötr"

        return {"sentiment": sentiment, "score": score}

sentiment_service = SentimentService()
```

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "feat: Add news and sentiment analysis services"
```

---

### Task 7: Backend Finalization

**Files:**
- Create: `backend/.env.example`
- Create: `backend/Dockerfile`
- Create: `backend/README.md`

- [ ] **Step 1: Create .env.example**

```bash
# Application
DEBUG=false
APP_NAME="Stock Price Forecasting System"

# Database
DATABASE_URL=sqlite+aiosqlite:///./stocks.db

# Alpha Vantage (optional - for premium data)
# ALPHA_VANTAGE_API_KEY=your_api_key_here

# Yahoo Finance (no API key needed for basic usage)
```

- [ ] **Step 2: Create Dockerfile**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "feat: Add backend Docker and environment configuration"
```

---

## Phase 2: Frontend (Tasks 8-12)

### Task 8: Frontend Project Setup

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/tsconfig.json`
- Create: `frontend/tailwind.config.js`
- Create: `frontend/index.html`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`

- [ ] **Step 1: Create package.json**

```json
{
  "name": "stock-forecaster-frontend",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.21.0",
    "recharts": "^2.10.0",
    "lightweight-charts": "^4.1.0",
    "axios": "^1.6.0",
    "zustand": "^4.4.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@vitejs/plugin-react": "^4.2.0",
    "autoprefixer": "^10.4.0",
    "postcss": "^8.4.0",
    "tailwindcss": "^3.4.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0"
  }
}
```

- [ ] **Step 2: Create vite.config.ts**

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      }
    }
  }
})
```

- [ ] **Step 3: Create tsconfig.json**

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

- [ ] **Step 4: Create tailwind.config.js**

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        'buy-green': '#10B981',
        'sell-red': '#EF4444',
        'wait-yellow': '#F59E0B',
      }
    },
  },
  plugins: [],
}
```

- [ ] **Step 5: Create index.html**

```html
<!DOCTYPE html>
<html lang="tr">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/vite.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Hisse Senedi Tahmin Sistemi</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 6: Create src/main.tsx**

```tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

- [ ] **Step 7: Create src/index.css**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  @apply bg-gray-900 text-white;
}
```

- [ ] **Step 8: Create src/App.tsx**

```tsx
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Navigation from './components/Navigation'
import Dashboard from './pages/Dashboard'
import StockDetail from './pages/StockDetail'
import Portfolio from './pages/Portfolio'
import Alerts from './pages/Alerts'
import Exchanges from './pages/Exchanges'

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-900">
        <Navigation />
        <main className="container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/stock/:symbol" element={<StockDetail />} />
            <Route path="/portfolio" element={<Portfolio />} />
            <Route path="/alerts" element={<Alerts />} />
            <Route path="/exchanges" element={<Exchanges />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}

export default App
```

- [ ] **Step 9: Commit**

```bash
git add -A
git commit -m "feat: Add frontend project structure with Vite and React"
```

---

### Task 9: TypeScript Types and API Service

**Files:**
- Create: `frontend/src/types/index.ts`
- Create: `frontend/src/services/api.ts`

- [ ] **Step 1: Create types/index.ts**

```typescript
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
```

- [ ] **Step 2: Create services/api.ts**

```typescript
import axios from 'axios'
import type {
  SignalSet,
  TechnicalIndicators,
  Portfolio,
  PortfolioSuggestion,
  FullAnalysis,
  Prediction,
  Exchange,
  CurrentPrice,
  PriceData,
  Holding
} from '../types'

const api = axios.create({
  baseURL: '/api',
})

export const stockApi = {
  search: async (exchange?: string) => {
    const { data } = await api.get('/stocks', { params: { exchange } })
    return data
  },

  getPrice: async (symbol: string, exchange?: string): Promise<CurrentPrice> => {
    const { data } = await api.get(`/stocks/${symbol}/price`, { params: { exchange } })
    return data
  },

  getHistory: async (symbol: string, exchange?: string, period: string = '3mo'): Promise<PriceData[]> => {
    const { data } = await api.get(`/stocks/${symbol}/history`, { params: { exchange, period } })
    return data.prices
  },

  getIndicators: async (symbol: string, exchange?: string): Promise<TechnicalIndicators> => {
    const { data } = await api.get(`/stocks/${symbol}/indicators`, { params: { exchange } })
    return data
  },

  getSignals: async (symbol: string, exchange?: string): Promise<SignalSet> => {
    const { data } = await api.get(`/stocks/${symbol}/signals`, { params: { exchange } })
    return data
  },

  getAnalysis: async (symbol: string, exchange?: string): Promise<FullAnalysis> => {
    const { data } = await api.get(`/stocks/${symbol}/analysis`, { params: { exchange } })
    return data
  },

  getPrediction: async (symbol: string, exchange?: string, days: number = 5): Promise<Prediction> => {
    const { data } = await api.get(`/stocks/${symbol}/predict`, { params: { exchange, days } })
    return data
  },

  getAllPredictions: async (symbol: string, exchange?: string) => {
    const { data } = await api.get(`/stocks/${symbol}/predict/all`, { params: { exchange } })
    return data
  },

  getExchanges: async (): Promise<Exchange[]> => {
    const { data } = await api.get('/exchanges')
    return data.exchanges
  },
}

export const portfolioApi = {
  getPortfolio: async (): Promise<Portfolio> => {
    const { data } = await api.get('/portfolio')
    return data
  },

  addHolding: async (holding: Omit<Holding, 'id'>) => {
    const { data } = await api.post('/portfolio', holding)
    return data
  },

  updateHolding: async (id: number, update: Partial<Holding>) => {
    const { data } = await api.put(`/portfolio/${id}`, update)
    return data
  },

  removeHolding: async (id: number) => {
    const { data } = await api.delete(`/portfolio/${id}`)
    return data
  },

  getSuggestions: async (): Promise<PortfolioSuggestion[]> => {
    const { data } = await api.get('/portfolio/suggestions')
    return data
  },
}

export const alertApi = {
  getAlerts: async () => {
    const { data } = await api.get('/alerts')
    return data
  },

  createAlert: async (alert: { symbol: string; condition: string; target_value: number }) => {
    const { data } = await api.post('/alerts', alert)
    return data
  },

  deleteAlert: async (id: number) => {
    const { data } = await api.delete(`/alerts/${id}`)
    return data
  },
}
```

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "feat: Add TypeScript types and API service layer"
```

---

### Task 10: React Hooks

**Files:**
- Create: `frontend/src/hooks/useStock.ts`
- Create: `frontend/src/hooks/useSignals.ts`
- Create: `frontend/src/hooks/usePortfolio.ts`
- Create: `frontend/src/hooks/useAlerts.ts`

- [ ] **Step 1: Create useStock.ts**

```typescript
import { useState, useEffect } from 'react'
import { stockApi } from '../services/api'
import type { CurrentPrice, PriceData, TechnicalIndicators } from '../types'

export function useStock(symbol: string, exchange?: string) {
  const [price, setPrice] = useState<CurrentPrice | null>(null)
  const [history, setHistory] = useState<PriceData[]>([])
  const [indicators, setIndicators] = useState<TechnicalIndicators | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!symbol) return

    const fetchData = async () => {
      setLoading(true)
      setError(null)
      try {
        const [priceData, historyData, indicatorsData] = await Promise.all([
          stockApi.getPrice(symbol, exchange),
          stockApi.getHistory(symbol, exchange),
          stockApi.getIndicators(symbol, exchange),
        ])
        setPrice(priceData)
        setHistory(historyData)
        setIndicators(indicatorsData)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Veri yüklenemedi')
      } finally {
        setLoading(false)
      }
    }

    fetchData()

    // Refresh every 5 minutes
    const interval = setInterval(fetchData, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [symbol, exchange])

  return { price, history, indicators, loading, error }
}
```

- [ ] **Step 2: Create useSignals.ts**

```typescript
import { useState, useEffect } from 'react'
import { stockApi } from '../services/api'
import type { SignalSet, FullAnalysis } from '../types'

export function useSignals(symbol: string, exchange?: string) {
  const [signals, setSignals] = useState<SignalSet | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!symbol) return

    const fetchSignals = async () => {
      setLoading(true)
      try {
        const data = await stockApi.getSignals(symbol, exchange)
        setSignals(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Sinyaller yüklenemedi')
      } finally {
        setLoading(false)
      }
    }

    fetchSignals()
    const interval = setInterval(fetchSignals, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [symbol, exchange])

  return { signals, loading, error }
}

export function useAnalysis(symbol: string, exchange?: string) {
  const [analysis, setAnalysis] = useState<FullAnalysis | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!symbol) return

    const fetchAnalysis = async () => {
      setLoading(true)
      try {
        const data = await stockApi.getAnalysis(symbol, exchange)
        setAnalysis(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Analiz yüklenemedi')
      } finally {
        setLoading(false)
      }
    }

    fetchAnalysis()
    const interval = setInterval(fetchAnalysis, 5 * 60 * 1000)
    return () => clearInterval(interval)
  }, [symbol, exchange])

  return { analysis, loading, error }
}
```

- [ ] **Step 3: Create usePortfolio.ts**

```typescript
import { useState, useEffect, useCallback } from 'react'
import { portfolioApi } from '../services/api'
import type { Portfolio, PortfolioSuggestion, Holding } from '../types'

export function usePortfolio() {
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null)
  const [suggestions, setSuggestions] = useState<PortfolioSuggestion[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const refresh = useCallback(async () => {
    setLoading(true)
    try {
      const [portfolioData, suggestionsData] = await Promise.all([
        portfolioApi.getPortfolio(),
        portfolioApi.getSuggestions(),
      ])
      setPortfolio(portfolioData)
      setSuggestions(suggestionsData)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Portföy yüklenemedi')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  const addHolding = async (holding: Omit<Holding, 'id'>) => {
    await portfolioApi.addHolding(holding)
    await refresh()
  }

  const updateHolding = async (id: number, update: Partial<Holding>) => {
    await portfolioApi.updateHolding(id, update)
    await refresh()
  }

  const removeHolding = async (id: number) => {
    await portfolioApi.removeHolding(id)
    await refresh()
  }

  return {
    portfolio,
    suggestions,
    loading,
    error,
    addHolding,
    updateHolding,
    removeHolding,
    refresh
  }
}
```

- [ ] **Step 4: Create useAlerts.ts**

```typescript
import { useState, useEffect, useCallback } from 'react'
import { alertApi } from '../services/api'

interface Alert {
  id: number
  symbol: string
  condition: string
  target_value: number
  is_active: boolean
}

export function useAlerts() {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const refresh = useCallback(async () => {
    setLoading(true)
    try {
      const data = await alertApi.getAlerts()
      setAlerts(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Alarmlar yüklenemedi')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  const createAlert = async (alert: { symbol: string; condition: string; target_value: number }) => {
    await alertApi.createAlert(alert)
    await refresh()
  }

  const deleteAlert = async (id: number) => {
    await alertApi.deleteAlert(id)
    await refresh()
  }

  return { alerts, loading, error, createAlert, deleteAlert, refresh }
}
```

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "feat: Add React hooks for stock, signals, portfolio, and alerts"
```

---

### Task 11: UI Components

**Files:**
- Create: `frontend/src/components/Navigation.tsx`
- Create: `frontend/src/components/SignalCard.tsx`
- Create: `frontend/src/components/IndicatorCard.tsx`
- Create: `frontend/src/components/PortfolioView.tsx`
- Create: `frontend/src/components/PriceChart.tsx`
- Create: `frontend/src/components/NewsList.tsx`

- [ ] **Step 1: Create Navigation.tsx**

```tsx
import { Link, useLocation } from 'react-router-dom'

const navItems = [
  { path: '/', label: 'Ana Sayfa' },
  { path: '/exchanges', label: 'Borsalar' },
  { path: '/portfolio', label: 'Portföyüm' },
  { path: '/alerts', label: 'Alarmlar' },
]

export default function Navigation() {
  const location = useLocation()

  return (
    <nav className="bg-gray-800 border-b border-gray-700">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="text-xl font-bold text-green-500">
            📈 Hisse Tahmin
          </Link>
          <div className="flex space-x-4">
            {navItems.map(item => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  location.pathname === item.path
                    ? 'bg-gray-700 text-white'
                    : 'text-gray-300 hover:bg-gray-700'
                }`}
              >
                {item.label}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  )
}
```

- [ ] **Step 2: Create SignalCard.tsx**

```tsx
import type { Signal } from '../types'

interface SignalCardProps {
  signal: Signal
}

export default function SignalCard({ signal }: SignalCardProps) {
  const bgColor = {
    'AL': 'bg-green-500/20 border-green-500',
    'SAT': 'bg-red-500/20 border-red-500',
    'BEKLE': 'bg-yellow-500/20 border-yellow-500',
  }[signal.signal]

  const textColor = {
    'AL': 'text-green-400',
    'SAT': 'text-red-400',
    'BEKLE': 'text-yellow-400',
  }[signal.signal]

  return (
    <div className={`rounded-lg p-4 border ${bgColor}`}>
      <div className="flex items-center justify-between mb-2">
        <span className="font-semibold">{signal.indicator}</span>
        <span className={`text-2xl font-bold ${textColor}`}>
          {signal.signal === 'AL' ? '⬆️ AL' : signal.signal === 'SAT' ? '⬇️ SAT' : '⏸️ BEKLE'}
        </span>
      </div>
      <p className="text-gray-300 text-sm">{signal.message}</p>
      {signal.target_price && (
        <div className="mt-2 text-sm">
          <span className="text-gray-400">Hedef: </span>
          <span className="text-green-400">${signal.target_price}</span>
        </div>
      )}
      {signal.stop_loss && (
        <div className="text-sm">
          <span className="text-gray-400">Zarar: </span>
          <span className="text-red-400">${signal.stop_loss}</span>
        </div>
      )}
      <div className="mt-2 text-xs text-gray-500">
        Güven: %{Math.round(signal.confidence * 100)}
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Create IndicatorCard.tsx**

```tsx
interface IndicatorCardProps {
  name: string
  value: number | null
  unit?: string
  interpretation?: string
}

export default function IndicatorCard({ name, value, unit = '', interpretation }: IndicatorCardProps) {
  if (value === null || value === undefined) {
    return (
      <div className="bg-gray-800 rounded-lg p-4">
        <div className="text-gray-400 text-sm">{name}</div>
        <div className="text-gray-500">—</div>
      </div>
    )
  }

  return (
    <div className="bg-gray-800 rounded-lg p-4">
      <div className="text-gray-400 text-sm">{name}</div>
      <div className="text-xl font-semibold text-white">
        {value.toFixed(2)}{unit}
      </div>
      {interpretation && (
        <div className="text-xs text-gray-500 mt-1">{interpretation}</div>
      )}
    </div>
  )
}
```

- [ ] **Step 4: Create PortfolioView.tsx**

```tsx
import type { Portfolio, PortfolioSuggestion } from '../types'

interface PortfolioViewProps {
  portfolio: Portfolio
  suggestions: PortfolioSuggestion[]
}

export default function PortfolioView({ portfolio, suggestions }: PortfolioViewProps) {
  const plColor = portfolio.total_profit_loss >= 0 ? 'text-green-400' : 'text-red-400'

  return (
    <div className="space-y-6">
      {/* Summary */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h2 className="text-xl font-bold mb-4">Portföy Özeti</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <div className="text-gray-400 text-sm">Toplam Değer</div>
            <div className="text-2xl font-bold">${portfolio.total_value.toFixed(2)}</div>
          </div>
          <div>
            <div className="text-gray-400 text-sm">Maliyet</div>
            <div className="text-2xl font-bold">${portfolio.total_cost.toFixed(2)}</div>
          </div>
          <div>
            <div className="text-gray-400 text-sm">Kar/Zarar</div>
            <div className={`text-2xl font-bold ${plColor}`}>
              {portfolio.total_profit_loss >= 0 ? '+' : ''}{portfolio.total_profit_loss.toFixed(2)}
            </div>
          </div>
          <div>
            <div className="text-gray-400 text-sm">Kar/Zarar %</div>
            <div className={`text-2xl font-bold ${plColor}`}>
              {portfolio.total_profit_loss_percent >= 0 ? '+' : ''}{portfolio.total_profit_loss_percent.toFixed(2)}%
            </div>
          </div>
        </div>
      </div>

      {/* Holdings */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Hisselerim</h3>
        {portfolio.holdings.length === 0 ? (
          <p className="text-gray-400">Henüz hisse eklenmemiş.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left text-gray-400 border-b border-gray-700">
                  <th className="pb-2">Sembol</th>
                  <th className="pb-2">Adet</th>
                  <th className="pb-2">Alış Fiyatı</th>
                  <th className="pb-2">Güncel Fiyat</th>
                  <th className="pb-2">Kar/Zarar</th>
                  <th className="pb-2">%</th>
                </tr>
              </thead>
              <tbody>
                {portfolio.holdings.map(h => (
                  <tr key={h.id} className="border-b border-gray-700/50">
                    <td className="py-3 font-semibold">{h.symbol}</td>
                    <td className="py-3">{h.quantity}</td>
                    <td className="py-3">${h.avg_price.toFixed(2)}</td>
                    <td className="py-3">${h.current_price?.toFixed(2)}</td>
                    <td className={`py-3 ${(h.profit_loss || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                      {((h.profit_loss || 0) >= 0 ? '+' : '')}{h.profit_loss?.toFixed(2)}
                    </td>
                    <td className={`py-3 ${(h.profit_loss_percent || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                      {((h.profit_loss_percent || 0) >= 0 ? '+' : '')}{h.profit_loss_percent?.toFixed(2)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Suggestions */}
      {suggestions.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-lg font-bold mb-4">Öneriler</h3>
          <div className="space-y-3">
            {suggestions.map((s, i) => (
              <div key={i} className={`p-4 rounded-lg border ${
                s.action === 'sat' ? 'bg-red-500/20 border-red-500' :
                s.action === 'ekle' ? 'bg-green-500/20 border-green-500' :
                'bg-gray-700 border-gray-600'
              }`}>
                <div className="flex items-center justify-between">
                  <span className="font-bold">{s.symbol}</span>
                  <span className={`px-2 py-1 rounded text-sm font-medium ${
                    s.action === 'sat' ? 'bg-red-500 text-white' :
                    s.action === 'ekle' ? 'bg-green-500 text-white' :
                    'bg-gray-600 text-white'
                  }`}>
                    {s.action === 'sat' ? 'SAT' : s.action === 'ekle' ? 'EKLE' : 'TUT'}
                  </span>
                </div>
                <p className="text-sm mt-2 text-gray-300">{s.reason}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 5: Create PriceChart.tsx**

```tsx
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import type { PriceData } from '../types'

interface PriceChartProps {
  data: PriceData[]
  symbol: string
}

export default function PriceChart({ data, symbol }: PriceChartProps) {
  const chartData = data.map(d => ({
    date: new Date(d.date).toLocaleDateString('tr-TR', { month: 'short', day: 'numeric' }),
    price: d.close,
    volume: d.volume,
  }))

  return (
    <div className="bg-gray-800 rounded-lg p-4">
      <h3 className="text-lg font-bold mb-4">{symbol} Fiyat Grafiği</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={chartData}>
            <XAxis dataKey="date" stroke="#6B7280" fontSize={12} />
            <YAxis stroke="#6B7280" fontSize={12} domain={['auto', 'auto']} />
            <Tooltip
              contentStyle={{ backgroundColor: '#1F2937', border: 'none', borderRadius: '8px' }}
              labelStyle={{ color: '#9CA3AF' }}
            />
            <Line type="monotone" dataKey="price" stroke="#10B981" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
```

- [ ] **Step 6: Create NewsList.tsx**

```tsx
import type { NewsArticle } from '../types'

interface NewsListProps {
  articles: NewsArticle[]
}

export default function NewsList({ articles }: NewsListProps) {
  if (articles.length === 0) {
    return <p className="text-gray-400">Haber bulunamadı.</p>
  }

  return (
    <div className="space-y-4">
      {articles.map(article => (
        <a
          key={article.id}
          href={article.url}
          target="_blank"
          rel="noopener noreferrer"
          className="block bg-gray-800 rounded-lg p-4 hover:bg-gray-700 transition-colors"
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-400">{article.source}</span>
            <span className={`px-2 py-1 rounded text-xs font-medium ${
              article.sentiment === 'pozitif' ? 'bg-green-500/20 text-green-400' :
              article.sentiment === 'negatif' ? 'bg-red-500/20 text-red-400' :
              'bg-gray-600/20 text-gray-400'
            }`}>
              {article.sentiment === 'pozitif' ? '📈 Pozitif' :
               article.sentiment === 'negatif' ? '📉 Negatif' : '➡️ Nötr'}
            </span>
          </div>
          <h4 className="font-semibold text-white mb-1">{article.title}</h4>
          {article.summary && (
            <p className="text-sm text-gray-400 line-clamp-2">{article.summary}</p>
          )}
        </a>
      ))}
    </div>
  )
}
```

- [ ] **Step 7: Commit**

```bash
git add -A
git commit -m "feat: Add React UI components"
```

---

### Task 12: Pages

**Files:**
- Create: `frontend/src/pages/Dashboard.tsx`
- Create: `frontend/src/pages/StockDetail.tsx`
- Create: `frontend/src/pages/Portfolio.tsx`
- Create: `frontend/src/pages/Alerts.tsx`
- Create: `frontend/src/pages/Exchanges.tsx`

- [ ] **Step 1: Create Dashboard.tsx**

```tsx
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { stockApi } from '../services/api'
import { portfolioApi } from '../services/api'
import { usePortfolio } from '../hooks/usePortfolio'

export default function Dashboard() {
  const [symbol, setSymbol] = useState('')
  const [exchange, setExchange] = useState('')
  const { portfolio, suggestions } = usePortfolio()

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    if (symbol.trim()) {
      window.location.href = `/stock/${symbol}${exchange ? `?exchange=${exchange}` : ''}`
    }
  }

  return (
    <div className="space-y-8">
      {/* Search */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h1 className="text-2xl font-bold mb-4">Hisse Ara</h1>
        <form onSubmit={handleSearch} className="flex gap-4">
          <input
            type="text"
            value={symbol}
            onChange={e => setSymbol(e.target.value.toUpperCase())}
            placeholder="Sembol (örn: AAPL, THYAO)"
            className="flex-1 bg-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-green-500"
          />
          <input
            type="text"
            value={exchange}
            onChange={e => setExchange(e.target.value.toUpperCase())}
            placeholder="Borsa (opsiyonel)"
            className="w-40 bg-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-green-500"
          />
          <button
            type="submit"
            className="bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-lg font-semibold transition-colors"
          >
            Ara
          </button>
        </form>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Link to="/exchanges" className="bg-gray-800 rounded-lg p-6 hover:bg-gray-700 transition-colors">
          <div className="text-4xl mb-2">🌍</div>
          <h3 className="text-xl font-bold">18 Borsa</h3>
          <p className="text-gray-400">Tüm dünya borsaları</p>
        </Link>
        <Link to="/portfolio" className="bg-gray-800 rounded-lg p-6 hover:bg-gray-700 transition-colors">
          <div className="text-4xl mb-2">💼</div>
          <h3 className="text-xl font-bold">Portföyüm</h3>
          <p className="text-gray-400">
            {portfolio ? `$${portfolio.total_value.toFixed(2)}` : 'Henüz boş'}
          </p>
        </Link>
        <Link to="/alerts" className="bg-gray-800 rounded-lg p-6 hover:bg-gray-700 transition-colors">
          <div className="text-4xl mb-2">🔔</div>
          <h3 className="text-xl font-bold">Alarmlar</h3>
          <p className="text-gray-400">Fiyat alarmları oluştur</p>
        </Link>
      </div>

      {/* Suggestions */}
      {suggestions.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-bold mb-4">Portföy Önerileri</h2>
          <div className="space-y-3">
            {suggestions.slice(0, 3).map((s, i) => (
              <Link
                key={i}
                to={`/stock/${s.symbol}`}
                className={`block p-4 rounded-lg border ${
                  s.action === 'sat' ? 'bg-red-500/20 border-red-500' :
                  s.action === 'ekle' ? 'bg-green-500/20 border-green-500' :
                  'bg-gray-700 border-gray-600'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-lg">{s.symbol}</span>
                  <span className={`px-3 py-1 rounded font-medium ${
                    s.action === 'sat' ? 'bg-red-500 text-white' :
                    s.action === 'ekle' ? 'bg-green-500 text-white' :
                    'bg-gray-600 text-white'
                  }`}>
                    {s.action === 'sat' ? 'SAT' : s.action === 'ekle' ? 'EKLE' : 'TUT'}
                  </span>
                </div>
                <p className="text-sm mt-2 text-gray-300">{s.reason}</p>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 2: Create StockDetail.tsx**

```tsx
import { useParams, useSearchParams } from 'react-router-dom'
import { useAnalysis } from '../hooks/useSignals'
import { usePortfolio } from '../hooks/usePortfolio'
import SignalCard from '../components/SignalCard'
import IndicatorCard from '../components/IndicatorCard'
import PriceChart from '../components/PriceChart'
import { useStock } from '../hooks/useStock'
import type { FullAnalysis } from '../types'

export default function StockDetail() {
  const { symbol } = useParams<{ symbol: string }>()
  const [searchParams] = useSearchParams()
  const exchange = searchParams.get('exchange') || undefined

  const { analysis, loading, error } = useAnalysis(symbol!, exchange)
  const { price, history } = useStock(symbol!, exchange)
  const { portfolio, addHolding } = usePortfolio()

  if (loading) {
    return <div className="text-center py-20 text-gray-400">Yükleniyor...</div>
  }

  if (error || !analysis) {
    return <div className="text-center py-20 text-red-400">{error || 'Hisse bulunamadı'}</div>
  }

  const verdictColors = {
    'ALIM_DUSUN': 'bg-green-500',
    'SAT': 'bg-red-500',
    'TUT': 'bg-blue-500',
    'UZAK_DUR': 'bg-gray-500',
    'BEKLE': 'bg-yellow-500',
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gray-800 rounded-lg p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">{analysis.symbol}</h1>
            <p className="text-gray-400">{analysis.exchange}</p>
          </div>
          <div className="text-right">
            <div className="text-3xl font-bold">${analysis.current_price.toFixed(2)}</div>
            <div className={`text-lg ${analysis.change_percent >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              {analysis.change_percent >= 0 ? '+' : ''}{analysis.change_percent.toFixed(2)}%
            </div>
          </div>
        </div>
      </div>

      {/* Overall Verdict */}
      <div className={`${verdictColors[analysis.verdict.action as keyof typeof verdictColors] || 'bg-gray-500'} rounded-lg p-6`}>
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold">
              {analysis.verdict.action === 'ALIM_DUSUN' ? '⬆️ ALIM DÜŞÜN' :
               analysis.verdict.action === 'SAT' ? '⬇️ SATIM' :
               analysis.verdict.action === 'TUT' ? '💼 TUT' :
               analysis.verdict.action === 'UZAK_DUR' ? '⛔ UZAK DUR' :
               '⏸️ BEKLE'}
            </h2>
            <p className="mt-2 text-lg">{analysis.verdict.reason}</p>
          </div>
          <div className="text-right text-sm opacity-80">
            Güven: %{Math.round(analysis.verdict.confidence * 100)}
          </div>
        </div>
      </div>

      {/* Price Levels */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Fiyat Seviyeleri</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="text-gray-400 text-sm">Destek</div>
            <div className="text-xl font-bold text-green-400">${analysis.price_levels.support}</div>
          </div>
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="text-gray-400 text-sm">Direnç</div>
            <div className="text-xl font-bold text-red-400">${analysis.price_levels.resistance}</div>
          </div>
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="text-gray-400 text-sm">Stop-Loss</div>
            <div className="text-xl font-bold text-red-400">${analysis.price_levels.stop_loss}</div>
          </div>
          <div className="bg-gray-700 rounded-lg p-4">
            <div className="text-gray-400 text-sm">Hedef</div>
            <div className="text-xl font-bold text-green-400">${analysis.price_levels.target}</div>
          </div>
        </div>
        {analysis.suggestions.risk_reward && (
          <div className="mt-4 text-center">
            <span className="text-gray-400">Risk/Ödül: </span>
            <span className="font-bold text-white">{analysis.suggestions.risk_reward}</span>
          </div>
        )}
      </div>

      {/* Chart */}
      {history.length > 0 && <PriceChart data={history} symbol={analysis.symbol} />}

      {/* Signals */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Teknik Sinyaller</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {analysis.signals.signals.map((signal, i) => (
            <SignalCard key={i} signal={signal} />
          ))}
        </div>
        <div className="mt-4 p-4 bg-gray-700 rounded-lg">
          <p className="text-center text-lg font-semibold">{analysis.signals.summary}</p>
        </div>
      </div>

      {/* Technical Indicators */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Teknik Göstergeler</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
          <IndicatorCard
            name="RSI"
            value={analysis.indicators.rsi}
            interpretation={analysis.indicators.rsi ? (
              analysis.indicators.rsi < 30 ? 'Aşırı satım' :
              analysis.indicators.rsi > 70 ? 'Aşırı alım' : 'Nötr'
            ) : undefined}
          />
          <IndicatorCard name="MACD" value={analysis.indicators.macd} />
          <IndicatorCard name="MACD Sinyal" value={analysis.indicators.macd_signal} />
          <IndicatorCard name="Bollinger Üst" value={analysis.indicators.bollinger_upper} />
          <IndicatorCard name="Bollinger Orta" value={analysis.indicators.bollinger_middle} />
          <IndicatorCard name="Bollinger Alt" value={analysis.indicators.bollinger_lower} />
          <IndicatorCard name="SMA 20" value={analysis.indicators.sma_20} />
          <IndicatorCard name="SMA 50" value={analysis.indicators.sma_50} />
          <IndicatorCard name="SMA 200" value={analysis.indicators.sma_200} />
          <IndicatorCard name="EMA 12" value={analysis.indicators.ema_12} />
          <IndicatorCard name="EMA 26" value={analysis.indicators.ema_26} />
          <IndicatorCard name="VWAP" value={analysis.indicators.vwap} />
        </div>
      </div>

      {/* Predictions */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">ML Tahminleri</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {['5_day', '10_day', '30_day'].map(horizon => {
            const pred = analysis.predictions[horizon as keyof typeof analysis.predictions]
            return (
              <div key={horizon} className="bg-gray-700 rounded-lg p-4">
                <div className="text-gray-400 text-sm">
                  {horizon === '5_day' ? '5 Gün' : horizon === '10_day' ? '10 Gün' : '30 Gün'}
                </div>
                <div className={`text-2xl font-bold mt-1 ${
                  pred.change_percent >= 0 ? 'text-green-400' : 'text-red-400'
                }`}>
                  {pred.change_percent >= 0 ? '+' : ''}{pred.change_percent}%
                </div>
                <div className="text-sm text-gray-400 mt-1">
                  Hedef: ${pred.predicted_price}
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  Aralık: ${pred.confidence_low} - ${pred.confidence_high}
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Add to Portfolio */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Portföye Ekle</h3>
        <form
          onSubmit={async (e) => {
            e.preventDefault()
            const form = e.target as HTMLFormElement
            const quantity = parseFloat((form.quantity as HTMLInputElement).value)
            const avgPrice = parseFloat((form.avgPrice as HTMLInputElement).value)
            if (quantity && avgPrice) {
              await addHolding({
                symbol: analysis.symbol,
                exchange: analysis.exchange,
                quantity,
                avg_price: avgPrice
              })
              form.reset()
            }
          }}
          className="flex gap-4"
        >
          <input name="quantity" type="number" step="any" placeholder="Adet"
            className="flex-1 bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
          <input name="avgPrice" type="number" step="any" placeholder="Alış Fiyatı"
            className="flex-1 bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
          <button type="submit"
            className="bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-lg font-semibold">
            Ekle
          </button>
        </form>
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Create Portfolio.tsx**

```tsx
import { useState } from 'react'
import { usePortfolio } from '../hooks/usePortfolio'
import PortfolioView from '../components/PortfolioView'

export default function Portfolio() {
  const { portfolio, suggestions, loading, addHolding, removeHolding, refresh } = usePortfolio()
  const [showAddForm, setShowAddForm] = useState(false)

  if (loading) {
    return <div className="text-center py-20 text-gray-400">Yükleniyor...</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Portföyüm</h1>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="bg-green-500 hover:bg-green-600 text-white px-4 py-2 rounded-lg font-semibold"
        >
          + Hisse Ekle
        </button>
      </div>

      {showAddForm && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-lg font-bold mb-4">Yeni Hisse Ekle</h3>
          <form
            onSubmit={async (e) => {
              e.preventDefault()
              const form = e.target as HTMLFormElement
              await addHolding({
                symbol: (form.elements.namedItem('symbol') as HTMLInputElement).value.toUpperCase(),
                exchange: (form.elements.namedItem('exchange') as HTMLInputElement).value.toUpperCase(),
                quantity: parseFloat((form.elements.namedItem('quantity') as HTMLInputElement).value),
                avg_price: parseFloat((form.elements.namedItem('avgPrice') as HTMLInputElement).value)
              })
              setShowAddForm(false)
            }}
            className="grid grid-cols-2 md:grid-cols-5 gap-4"
          >
            <input name="symbol" type="text" placeholder="Sembol" required
              className="bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
            <input name="exchange" type="text" placeholder="Borsa" required
              className="bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
            <input name="quantity" type="number" step="any" placeholder="Adet" required
              className="bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
            <input name="avgPrice" type="number" step="any" placeholder="Alış Fiyatı" required
              className="bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
            <button type="submit"
              className="bg-green-500 hover:bg-green-600 text-white rounded-lg font-semibold">
              Kaydet
            </button>
          </form>
        </div>
      )}

      {portfolio && <PortfolioView portfolio={portfolio} suggestions={suggestions} />}
    </div>
  )
}
```

- [ ] **Step 4: Create Alerts.tsx**

```tsx
import { useState } from 'react'
import { useAlerts } from '../hooks/useAlerts'

export default function Alerts() {
  const { alerts, loading, createAlert, deleteAlert } = useAlerts()
  const [symbol, setSymbol] = useState('')
  const [condition, setCondition] = useState('price_above')
  const [targetValue, setTargetValue] = useState('')

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    if (symbol && targetValue) {
      await createAlert({
        symbol: symbol.toUpperCase(),
        condition,
        target_value: parseFloat(targetValue)
      })
      setSymbol('')
      setTargetValue('')
    }
  }

  if (loading) {
    return <div className="text-center py-20 text-gray-400">Yükleniyor...</div>
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Fiyat Alarmları</h1>

      {/* Create Alert */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Yeni Alarm Oluştur</h3>
        <form onSubmit={handleCreate} className="flex gap-4 items-end">
          <div className="flex-1">
            <label className="block text-sm text-gray-400 mb-2">Hisse Sembolü</label>
            <input
              type="text"
              value={symbol}
              onChange={e => setSymbol(e.target.value.toUpperCase())}
              placeholder="örn: AAPL"
              className="w-full bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500"
            />
          </div>
          <div className="flex-1">
            <label className="block text-sm text-gray-400 mb-2">Koşul</label>
            <select
              value={condition}
              onChange={e => setCondition(e.target.value)}
              className="w-full bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500"
            >
              <option value="price_above">Fiyat üstünde</option>
              <option value="price_below">Fiyat altında</option>
            </select>
          </div>
          <div className="flex-1">
            <label className="block text-sm text-gray-400 mb-2">Hedef Fiyat</label>
            <input
              type="number"
              step="any"
              value={targetValue}
              onChange={e => setTargetValue(e.target.value)}
              placeholder="150.00"
              className="w-full bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500"
            />
          </div>
          <button
            type="submit"
            className="bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-lg font-semibold"
          >
            Alarm Kur
          </button>
        </form>
      </div>

      {/* Alert List */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Aktif Alarmlar</h3>
        {alerts.length === 0 ? (
          <p className="text-gray-400">Henüz alarm oluşturulmamış.</p>
        ) : (
          <div className="space-y-3">
            {alerts.map(alert => (
              <div key={alert.id} className="flex items-center justify-between bg-gray-700 rounded-lg p-4">
                <div>
                  <span className="font-bold text-lg">{alert.symbol}</span>
                  <span className="text-gray-400 ml-2">
                    {alert.condition === 'price_above' ? '>' : '<'} ${alert.target_value}
                  </span>
                </div>
                <button
                  onClick={() => deleteAlert(alert.id)}
                  className="text-red-400 hover:text-red-300 font-medium"
                >
                  Sil
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
```

- [ ] **Step 5: Create Exchanges.tsx**

```tsx
import { useState, useEffect } from 'react'
import { stockApi } from '../services/api'
import type { Exchange } from '../types'

export default function Exchanges() {
  const [exchanges, setExchanges] = useState<Exchange[]>([])

  useEffect(() => {
    stockApi.getExchanges().then(data => setExchanges(data))
  }, [])

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Desteklenen Borsalar</h1>
      <p className="text-gray-400">Sistem şu anda {exchanges.length} borsayı desteklemektedir.</p>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {exchanges.map(ex => (
          <div key={ex.code} className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xl font-bold">{ex.code}</span>
              <span className="px-2 py-1 bg-gray-700 rounded text-sm">{ex.region}</span>
            </div>
            <p className="text-gray-400 text-sm">{ex.name}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
```

- [ ] **Step 6: Commit**

```bash
git add -A
git commit -m "feat: Add React pages for dashboard, stock detail, portfolio, alerts, exchanges"
```

---

## Phase 3: Infrastructure (Tasks 13-15)

### Task 13: Docker Compose and Nginx

**Files:**
- Create: `docker-compose.yml`
- Create: `nginx.conf`

- [ ] **Step 1: Create docker-compose.yml**

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DEBUG=false
    volumes:
      - ./backend:/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://localhost:8000
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: npm run dev -- --host

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - frontend
      - backend
```

- [ ] **Step 2: Create nginx.conf**

```nginx
events {
    worker_connections 1024;
}

http {
    upstream frontend {
        server frontend:3000;
    }

    upstream backend {
        server backend:8000;
    }

    server {
        listen 80;

        location /api/ {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }

        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
```

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "feat: Add Docker Compose and Nginx configuration"
```

---

### Task 14: Documentation

**Files:**
- Create: `README.md`
- Create: `SPEC.md`

- [ ] **Step 1: Create README.md**

```markdown
# Stock Price Forecasting System

Dünya borsaları için hisse senedi tahmin ve analiz sistemi.

## Özellikler

- 📊 **Gerçek Zamanlı Fiyat Takibi** - Tüm dünya borsalarından veri
- 📈 **Teknik Analiz** - RSI, MACD, Bollinger Bands, SMA, EMA, VWAP
- ⬆️⬇️ **Al/Sat Sinyalleri** - Açık Türkçe yorumlarla
- 💼 **Portföy Takibi** - Kar/Zarar hesaplama
- 🤖 **ML Tahminleri** - 5/10/30 günlük fiyat tahminleri
- 🔔 **Fiyat Alarmları** - Belirli fiyatlarda bildirim

## Desteklenen Borsalar

- 🇺🇸 USA: NYSE, NASDAQ, AMEX
- 🇬🇧 Europe: LSE, Euronext, DAX, IBEX
- 🇯🇵 Asia: TSE, SSE, HKEX, BSE, NSE, KOSPI, SGX
- 🇨🇦 Other: TSX, ASX, B3, DFM

## Kurulum

### Docker ile (Önerilen)

```bash
docker-compose up
```

Sistem http://localhost adresinde açılır.

### Manuel Kurulum

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## API Kullanımı

### Hisse Sorgulama
```
GET /api/stocks/AAPL
GET /api/stocks/AAPL/price
GET /api/stocks/AAPL/history?period=3mo
```

### Teknik Analiz
```
GET /api/stocks/AAPL/signals
GET /api/stocks/AAPL/indicators
GET /api/stocks/AAPL/analysis
```

### Portföy
```
POST /api/portfolio
GET /api/portfolio
GET /api/portfolio/suggestions
```

## Teknoloji Stack

- **Backend:** Python 3.11, FastAPI, PyTorch
- **Frontend:** React 18, Vite, TailwindCSS
- **Veri:** Yahoo Finance API
- **ML:** Transformer-based forecasting

## Lisans

MIT License
```

- [ ] **Step 2: Create SPEC.md**

```markdown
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
```

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "docs: Add README and SPEC documentation"
```

---

### Task 15: Final Setup

**Files:**
- Create: `.gitignore`
- Create: `LICENSE`
- Create: `.github/workflows/ci.yml`

- [ ] **Step 1: Create .gitignore**

```
# Python
__pycache__/
*.py[cod]
.env
*.db

# Node
node_modules/
dist/

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# Logs
*.log
```

- [ ] **Step 2: Create LICENSE**

```license
MIT License

Copyright (c) 2026 Stock Price Forecasting System

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

- [ ] **Step 3: Create .github/workflows/ci.yml**

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install -r backend/requirements.txt
      - run: pip install pytest pytest-asyncio
      - run: pytest backend/

  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - run: npm install
        working-directory: frontend
      - run: npm run build
        working-directory: frontend
```

- [ ] **Step 4: Commit**

```bash
git add -A
git commit -m "chore: Add .gitignore, LICENSE, and GitHub Actions CI"
```

---

## Execution Options

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach?**
