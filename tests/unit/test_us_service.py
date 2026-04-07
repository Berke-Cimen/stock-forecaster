import pytest
from unittest.mock import MagicMock, patch
import sys
sys.path.insert(0, "backend")
from app.services.countries.us_service import USStockService

@patch('yfinance.Ticker')
def test_get_us_stock_quote(mock_ticker):
    mock_info = {
        'regularMarketPrice': 175.50,
        'regularMarketPreviousClose': 174.00,
        'regularMarketVolume': 50000000,
        'marketCap': 2800000000000
    }
    mock_ticker.return_value.info = mock_info

    service = USStockService()
    result = service.get_stock_quote("AAPL")
    assert result is not None
    assert result["symbol"] == "AAPL"
    assert result["exchange"] == "NASDAQ"
    assert result["price"] == 175.50
    assert result["change"] == 1.50
