import yfinance as yf
from typing import Dict, Optional

class USStockService:
    """US Stock Market Service - NYSE, NASDAQ, AMEX"""

    EXCHANGES = ["NYSE", "NASDAQ", "AMEX"]

    def get_stock_quote(self, symbol: str) -> Optional[Dict]:
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            price = info.get('regularMarketPrice', 0) or info.get('currentPrice', 0)
            prev_close = info.get('regularMarketPreviousClose', 0) or info.get('previousClose', 0)
            return {
                "symbol": symbol,
                "price": price,
                "change": price - prev_close,
                "change_percent": ((price - prev_close) / prev_close) * 100 if prev_close else 0,
                "volume": info.get('regularMarketVolume', 0) or info.get('volume', 0),
                "exchange": self._detect_exchange(symbol),
                "market_cap": info.get('marketCap', 0)
            }
        except Exception:
            return None

    def _detect_exchange(self, symbol: str) -> str:
        nasdaq_tech = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA"]
        if symbol in nasdaq_tech:
            return "NASDAQ"
        return "NYSE"

    def get_market_overview(self) -> Dict:
        """Get US market indices overview"""
        try:
            indices = {
                "DOW": yf.Ticker("^DJI").fast_info.last_price,
                "NASDAQ": yf.Ticker("^IXIC").fast_info.last_price,
                "S&P500": yf.Ticker("^GSPC").fast_info.last_price
            }
            return indices
        except Exception:
            return {"DOW": 0, "NASDAQ": 0, "S&P500": 0}