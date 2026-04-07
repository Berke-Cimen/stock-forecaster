import pytest
import sys
sys.path.insert(0, "backend")
from app.services.global_data_service import GlobalDataService

def test_get_global_stock_symbols():
    service = GlobalDataService()
    result = service.search_symbols("AAPL", "US")
    assert result is not None
    assert isinstance(result, list)
