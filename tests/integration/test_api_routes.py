import pytest
import sys
sys.path.insert(0, "backend")

def test_get_turkish_stock_with_turkey_modules():
    from app.services.turkey.kap_service import KAPService
    from app.services.turkey.bist_limits import BISTLimitsService

    kap = KAPService()
    bist = BISTLimitsService()

    # Test THYAO disclosure from KAP
    disclosure = kap.get_latest_disclosure("THYAO")
    assert disclosure is not None

    # Test BIST price validation
    assert bist.is_valid_bist_price(100, 95) == True
    assert bist.is_valid_bist_price(106, 95) == False