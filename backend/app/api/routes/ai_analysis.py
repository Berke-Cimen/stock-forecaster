from fastapi import APIRouter
from ...services.ai_analysis_service import ai_analysis_service
from ...services.price_service import price_service
from ...services.analysis_service import analysis_service

router = APIRouter()


@router.get("/stocks/{symbol}/ai-analysis")
async def get_ai_analysis(symbol: str, exchange: str | None = None):
    """
    Get comprehensive AI-powered stock analysis.

    Includes recommendation, confidence, strengths, risks,
    and summaries from technical and fundamental analysis.
    """
    # Get current price data
    price_data = await price_service.get_current_price(symbol, exchange or "")

    # Get historical data for analysis
    historical = await price_service.get_historical_prices(symbol, exchange or "", period="1y")

    if not historical or len(historical) < 50:
        return {
            "error": "Insufficient data for analysis",
            "symbol": symbol
        }

    # Calculate technical indicators
    tech_indicators = await analysis_service.get_technical_indicators(symbol, exchange or "")

    # Get fundamental score if available
    fundamental_score = None
    try:
        from ...services.fundamental_service import fundamental_service
        fund_data = await fundamental_service.get_fundamental_data(symbol, exchange or "")
        fundamental_score = fund_data.get("overall_score", 0) if fund_data else None
    except Exception:
        pass

    # Get news sentiment if available
    news_sentiment = None
    try:
        from ...services.sentiment_service import sentiment_service
        sentiment_data = await sentiment_service.analyze_sentiment(symbol, exchange or "")
        news_sentiment = sentiment_data.get("overall_sentiment", 0) if sentiment_data else None
    except Exception:
        pass

    # Extract values from price data
    current_price = price_data.get("current_price", 0)
    daily_change = price_data.get("change_percent", 0)
    volume = price_data.get("volume", 0)
    market_cap = price_data.get("market_cap", None)
    pe_ratio = price_data.get("pe_ratio", None)

    # Extract from historical (52-week range)
    prices = [h.get("close", 0) for h in historical]
    week52_high = max(prices) if prices else 0
    week52_low = min(prices) if prices else 0

    # Get average volume
    volumes = [h.get("volume", 0) for h in historical[-20:]]
    avg_volume = sum(volumes) / len(volumes) if volumes else 0

    # Extract technical indicators
    rsi = tech_indicators.get("rsi", [None])[-1] if tech_indicators.get("rsi") else None
    macd = tech_indicators.get("macd", [None])[-1] if tech_indicators.get("macd") else None
    signal = tech_indicators.get("signal", [None])[-1] if tech_indicators.get("signal") else None
    sma_20 = tech_indicators.get("sma_20", [None])[-1] if tech_indicators.get("sma_20") else None
    sma_50 = tech_indicators.get("sma_50", [None])[-1] if tech_indicators.get("sma_50") else None

    # Run AI analysis
    analysis = await ai_analysis_service.analyze(
        symbol=symbol,
        price=current_price,
        change_percent=daily_change,
        volume=volume,
        market_cap=market_cap,
        pe_ratio=pe_ratio,
        week52_high=week52_high,
        week52_low=week52_low,
        avg_volume=avg_volume,
        rsi=rsi,
        macd=macd,
        signal=signal,
        sma_20=sma_20,
        sma_50=sma_50,
        price_history=historical[-30:],  # Last 30 days for context
        news_sentiment=news_sentiment,
        fundamental_score=fundamental_score
    )

    return {
        "symbol": symbol,
        "recommendation": analysis.recommendation,
        "confidence": analysis.confidence,
        "summary": analysis.summary,
        "strengths": analysis.strengths,
        "risks": analysis.risks,
        "technical_summary": analysis.technical_summary,
        "fundamental_summary": analysis.fundamental_summary,
        "sentiment_summary": analysis.sentiment_summary,
        "price_data": {
            "current_price": current_price,
            "daily_change": daily_change,
            "volume": volume,
            "avg_volume": avg_volume,
            "market_cap": market_cap
        },
        "technicals": {
            "rsi": rsi,
            "macd": macd,
            "signal": signal,
            "sma_20": sma_20,
            "sma_50": sma_50
        }
    }


@router.get("/stocks/{symbol}/ai-analysis/quick")
async def get_quick_recommendation(symbol: str, exchange: str | None = None):
    """
    Get a quick buy/sell/hold recommendation without full analysis.
    """
    full_analysis = await get_ai_analysis(symbol, exchange)

    if "error" in full_analysis:
        return full_analysis

    return {
        "symbol": symbol,
        "recommendation": full_analysis["recommendation"],
        "confidence": full_analysis["confidence"],
        "reason": full_analysis["summary"]
    }