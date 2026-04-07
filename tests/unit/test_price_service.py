import pytest
import sys
sys.path.insert(0, "backend")
from app.services.price_service import PriceService, StockPrice

def test_get_stock_price_yfinance():
    service = PriceService()
    result = service.get_stock_price("AAPL", "US")
    assert result is not None
    assert result.symbol == "AAPL"
    assert result.exchange == "US"
