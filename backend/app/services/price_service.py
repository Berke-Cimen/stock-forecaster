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
