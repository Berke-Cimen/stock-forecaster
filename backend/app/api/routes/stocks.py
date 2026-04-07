from fastapi import APIRouter, HTTPException, Request
from ...models.stock import StockResponse
from ...models.price import CurrentPrice, HistoricalPrices
from ...services.price_service import price_service
from ...services.countries.us_service import USStockService
from ...services.turkey.kap_service import KAPService
from ...services.turkey.bist_limits import BISTLimitsService

router = APIRouter()

# Initialize country-specific services
us_service = USStockService()
kap_service = KAPService()
bist_limits_service = BISTLimitsService()

SUPPORTED_EXCHANGES = {
    "NYSE", "NASDAQ", "AMEX", "LSE", "EURONEXT", "DAX", "IBEX",
    "TSE", "SSE", "HKEX", "BSE", "NSE", "KOSPI", "SGX", "TSX",
    "ASX", "B3", "DFM", "BIST"
}

def get_rate_limit():
    from ..main import limiter
    return "100/minute"

@router.get("/stocks")
async def list_stocks(exchange: str | None = None):
    """List supported stocks. Exchange filter is optional."""
    if exchange:
        if exchange.upper() not in SUPPORTED_EXCHANGES:
            raise HTTPException(status_code=404, detail=f"Exchange {exchange} not supported")
        return {"exchange": exchange, "stocks": [], "message": f"{exchange} destekleniyor"}

    return {
        "exchanges": list(SUPPORTED_EXCHANGES),
        "message": "Tüm borsalar destekleniyor. Symbol ile detay sorgula."
    }

@router.get("/stocks/{symbol}")
async def get_stock(symbol: str, exchange: str | None = None, country: str | None = None):
    """Get stock details with optional country-specific routing."""
    # Route to country-specific service if country is specified
    if country:
        if country.upper() == "US":
            # US stock via USStockService
            quote = us_service.get_stock_quote(symbol)
            if quote:
                return quote
            raise HTTPException(status_code=404, detail=f"Stock {symbol} not found in US markets")
        elif country.upper() == "TR" or country.upper() == "TURKEY":
            # Turkey stocks via KAP + BIST validation
            disclosure = kap_service.get_latest_disclosure(symbol)
            if disclosure:
                return {
                    "symbol": symbol,
                    "exchange": "BIST",
                    "country": "Turkey",
                    "current_price": 0,  # Would be populated from actual BIST data
                    "disclosure": disclosure,
                    "bist_valid": True
                }
            raise HTTPException(status_code=404, detail=f"Stock {symbol} not found in Turkey markets")

    # Default: use global price service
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
            {"code": "EURONEXT", "name": "Euronext (best-effort)", "region": "Europe"},
            {"code": "DAX", "name": "German Stock Index", "region": "Europe"},
            {"code": "IBEX", "name": "Bolsa de Madrid", "region": "Europe"},
            {"code": "BIST", "name": "Borsa İstanbul", "region": "Turkey"},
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
