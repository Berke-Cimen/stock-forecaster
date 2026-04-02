from fastapi import APIRouter
from ...services.pattern_service import pattern_service
from ...services.price_service import price_service

router = APIRouter()


@router.get("/stocks/{symbol}/patterns")
async def get_candlestick_patterns(
    symbol: str,
    exchange: str | None = None,
    period: str = "3mo"
):
    """
    Detect candlestick patterns in stock price history.

    Returns bullish, bearish, and neutral patterns found in the data.
    """
    historical = await price_service.get_historical_prices(symbol, exchange or "", period=period)

    if not historical or len(historical) < 30:
        return {
            "error": "Insufficient historical data for pattern detection",
            "symbol": symbol,
            "period": period
        }

    patterns = await pattern_service.analyze(historical)

    return {
        "symbol": symbol,
        "period": period,
        "data_points": len(historical),
        **patterns
    }


@router.get("/stocks/{symbol}/patterns/recent")
async def get_recent_patterns(
    symbol: str,
    exchange: str | None = None,
    days: int = 30
):
    """
    Get the most recent candlestick patterns (last N days).
    """
    historical = await price_service.get_historical_prices(symbol, exchange or "", period="3mo")

    if not historical or len(historical) < 30:
        return {
            "error": "Insufficient historical data",
            "symbol": symbol
        }

    patterns = await pattern_service.analyze(historical)

    # Filter to recent patterns only
    recent_bullish = patterns.get("bullish_signals", [])[-5:]
    recent_bearish = patterns.get("bearish_signals", [])[-5:]
    recent_neutral = patterns.get("neutral_signals", [])[-5:]

    return {
        "symbol": symbol,
        "days": days,
        "recent_bullish": recent_bullish,
        "recent_bearish": recent_bearish,
        "recent_neutral": recent_neutral,
        "summary": {
            "total_bullish": len(patterns.get("bullish_signals", [])),
            "total_bearish": len(patterns.get("bearish_signals", [])),
            "total_neutral": len(patterns.get("neutral_signals", []))
        }
    }


@router.get("/stocks/{symbol}/patterns/summary")
async def get_pattern_summary(symbol: str, exchange: str | None = None):
    """
    Get a quick summary of pattern signals.
    """
    historical = await price_service.get_historical_prices(symbol, exchange or "", period="3mo")

    if not historical or len(historical) < 30:
        return {
            "error": "Insufficient historical data",
            "symbol": symbol
        }

    patterns = await pattern_service.analyze(historical)

    bullish_count = len(patterns.get("bullish_signals", []))
    bearish_count = len(patterns.get("bearish_signals", []))
    neutral_count = len(patterns.get("neutral_signals", []))

    # Overall signal
    if bullish_count > bearish_count * 1.5:
        overall = "BULLISH"
    elif bearish_count > bullish_count * 1.5:
        overall = "BEARISH"
    elif bullish_count > bearish_count:
        overall = "SLIGHTLY_BULLISH"
    elif bearish_count > bullish_count:
        overall = "SLIGHTLY_BEARISH"
    else:
        overall = "NEUTRAL"

    return {
        "symbol": symbol,
        "overall_signal": overall,
        "bullish_count": bullish_count,
        "bearish_count": bearish_count,
        "neutral_count": neutral_count,
        "latest_pattern": patterns.get("bullish_signals", [{}])[-1] if patterns.get("bullish_signals") else None
    }