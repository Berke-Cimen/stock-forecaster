import yfinance as yf
from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class NewsService:
    def __init__(self):
        self._cache = {}
        self._cache_ttl = 300  # 5 minutes

    def _is_cache_valid(self, key: str) -> bool:
        if key not in self._cache:
            return False
        cached_time = self._cache[key]["timestamp"]
        return (datetime.now() - cached_time).seconds < self._cache_ttl

    async def get_news(self, symbol: str, exchange: str = "") -> list[dict]:
        """Get news articles for a stock using yfinance."""
        cache_key = f"{symbol}_{exchange}_news"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]

        try:
            ticker_symbol = f"{symbol}" if not exchange else f"{symbol}.{exchange}"
            ticker = yf.Ticker(ticker_symbol)

            # yfinance provides news via .news property
            news_data = ticker.news

            if not news_data:
                return self._get_fallback_news(symbol)

            articles = []
            for i, article in enumerate(news_data[:10]):  # Limit to 10 articles
                articles.append({
                    "id": i + 1,
                    "title": article.get("title", ""),
                    "summary": article.get("summary", ""),
                    "url": article.get("link", ""),
                    "source": article.get("publisher", ""),
                    "published_at": article.get("pubDate", datetime.now().isoformat()),
                })

            result = articles
            self._cache[cache_key] = {"data": result, "timestamp": datetime.now()}
            return result

        except Exception as e:
            logger.error(f"Error fetching news for {symbol}: {e}")
            return self._get_fallback_news(symbol)

    def _get_fallback_news(self, symbol: str) -> list[dict]:
        """Return fallback news when API fails."""
        return [
            {
                "id": 1,
                "title": f"{symbol} için güncel haber bulunamadı",
                "summary": f"{symbol} hissesi ile ilgili yakın zamanda haber yayınlanmamış.",
                "url": f"https://finance.yahoo.com/quote/{symbol}",
                "source": "Yfinance",
                "published_at": datetime.now().isoformat(),
                "sentiment": "nötr",
                "sentiment_score": 0.0
            }
        ]

    async def get_news_with_sentiment(self, symbol: str, exchange: str = "") -> dict:
        """Get news with sentiment analysis."""
        from .sentiment_service import sentiment_service

        articles = await self.get_news(symbol, exchange)

        # Analyze sentiment for each article
        for article in articles:
            text = f"{article.get('title', '')} {article.get('summary', '')}"
            sentiment_result = sentiment_service.analyze_sentiment(text)
            article["sentiment"] = sentiment_result["sentiment"]
            article["sentiment_score"] = sentiment_result["score"]

        # Calculate overall sentiment
        if articles:
            avg_score = sum(a.get("sentiment_score", 0) for a in articles) / len(articles)
            if avg_score > 0.1:
                overall = "pozitif"
            elif avg_score < -0.1:
                overall = "negatif"
            else:
                overall = "nötr"
        else:
            avg_score = 0.0
            overall = "nötr"

        return {
            "symbol": symbol,
            "articles": articles,
            "overall_sentiment": overall,
            "sentiment_score": round(avg_score, 2)
        }


news_service = NewsService()
