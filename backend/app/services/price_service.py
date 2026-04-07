import yfinance as yf
from typing import Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class StockPrice:
    symbol: str
    price: float
    change: float
    change_percent: float
    volume: int
    exchange: str
    timestamp: str

class PriceService:
    def __init__(self):
        self._cache: dict = {}
        self._cache_ttl = 300  # 5 minutes

    def get_stock_price(self, symbol: str, country: str = "US") -> Optional[StockPrice]:
        """Get current stock price using yfinance. Returns StockPrice dataclass."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            price = info.get('regularMarketPrice', 0) or info.get('currentPrice', 0)
            prev_close = info.get('regularMarketPreviousClose', 0) or info.get('previousClose', 0)
            return StockPrice(
                symbol=symbol,
                price=price,
                change=price - prev_close,
                change_percent=((price - prev_close) / prev_close) * 100 if prev_close else 0,
                volume=info.get('regularMarketVolume', 0) or info.get('volume', 0),
                exchange=country,
                timestamp=str(info.get('marketCap', ''))
            )
        except Exception:
            # Return fallback with market closed data structure
            return StockPrice(
                symbol=symbol,
                price=0.0,
                change=0.0,
                change_percent=0.0,
                volume=0,
                exchange=country,
                timestamp=""
            )

    def _is_cache_valid(self, key: str) -> bool:
        if key not in self._cache:
            return False
        cached_time = self._cache[key]["timestamp"]
        return (datetime.now() - cached_time).total_seconds() < self._cache_ttl

    async def get_current_price(self, symbol: str, exchange: str = "") -> dict:
        """Get current price for a stock. Exchange format: 'NASDAQ', 'NYSE', etc."""
        from .symbol_resolver import resolve_symbol, is_bist

        resolved = resolve_symbol(symbol, exchange or None)
        cache_key = f"{resolved.ticker}_current"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]

        try:
            # Prefer a dedicated BIST provider when possible (fallbacks to Yahoo if unavailable)
            if is_bist(resolved.exchange, resolved.ticker):
                data = await self._get_bist_current_price(resolved.symbol)
            else:
                data = await self._get_yahoo_current_price(resolved)

            self._cache[cache_key] = {"data": data, "timestamp": datetime.now()}
            return data
        except Exception as e:
            logger.error(f"Error fetching current price for {symbol}: {e}")
            return {
                "symbol": resolved.symbol if "resolved" in locals() else symbol,
                "current_price": 0,
                "change": 0,
                "change_percent": 0,
                "volume": 0,
                "timestamp": datetime.now()
            }

    async def _get_yahoo_current_price(self, resolved) -> dict:
        ticker = yf.Ticker(resolved.ticker)
        info = ticker.fast_info

        last_price = getattr(info, "last_price", None) or 0
        prev_close = getattr(info, "previous_close", None) or 0
        last_volume = getattr(info, "last_volume", None) or 0

        # Some fields may not exist on every instrument
        market_cap = getattr(info, "market_cap", None)

        change = (last_price - prev_close) if last_price and prev_close else 0
        change_pct = ((last_price - prev_close) / prev_close * 100) if last_price and prev_close else 0

        return {
            "symbol": resolved.symbol,
            "exchange": resolved.exchange or "",
            "ticker": resolved.ticker,
            "current_price": float(last_price) if last_price else 0,
            "change": float(change) if change else 0,
            "change_percent": float(change_pct) if change_pct else 0,
            "volume": int(last_volume) if last_volume else 0,
            "market_cap": float(market_cap) if market_cap else None,
            "timestamp": datetime.now()
        }

    async def _get_bist_current_price(self, symbol: str) -> dict:
        """
        Best-effort BIST current price.

        Tries borsapy if installed; otherwise falls back to Yahoo (.IS).
        """
        try:
            import borsapy as bp  # type: ignore

            base_symbol = symbol.upper().split(".")[0]
            ticker = bp.Ticker(base_symbol)

            fast_info = getattr(ticker, "fast_info", {}) or {}
            info = getattr(ticker, "info", {}) or {}

            price = fast_info.get("last_price") or info.get("last") or info.get("price") or 0
            prev_close = fast_info.get("previous_close") or info.get("previous_close") or 0
            volume = fast_info.get("volume") or info.get("volume") or 0
            market_cap = fast_info.get("market_cap") or None

            change = (price - prev_close) if price and prev_close else 0
            change_pct = (change / prev_close * 100) if price and prev_close else 0

            return {
                "symbol": base_symbol,
                "exchange": "BIST",
                "ticker": f"{base_symbol}.IS",
                "current_price": float(price) if price else 0,
                "change": float(change) if change else 0,
                "change_percent": float(change_pct) if change_pct else 0,
                "volume": int(volume) if volume else 0,
                "market_cap": float(market_cap) if market_cap else None,
                "timestamp": datetime.now()
            }
        except Exception:
            # Yahoo fallback
            from .symbol_resolver import resolve_symbol
            return await self._get_yahoo_current_price(resolve_symbol(symbol, "BIST"))

    async def get_historical_prices(
        self,
        symbol: str,
        exchange: str = "",
        period: str = "3mo"
    ) -> list[dict]:
        """Get historical OHLCV data. Period: 1d, 1w, 1mo, 3mo, 1y, 5y"""
        from .symbol_resolver import resolve_symbol

        resolved = resolve_symbol(symbol, exchange or None)
        cache_key = f"{resolved.ticker}_{period}"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]

        try:
            ticker = yf.Ticker(resolved.ticker)
            hist = ticker.history(period=period)

            prices = []
            for date, row in hist.iterrows():
                prices.append({
                    "symbol": resolved.symbol,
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
