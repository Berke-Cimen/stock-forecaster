from fastapi import APIRouter, Query

router = APIRouter()


@router.get("/stocks/{symbol}/news")
async def get_news(symbol: str, exchange: str | None = Query(None)):
    """Get news for a stock with sentiment analysis."""
    from ...services.news_service import news_service

    result = await news_service.get_news_with_sentiment(symbol, exchange or "")
    return result
