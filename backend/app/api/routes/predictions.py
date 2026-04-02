from fastapi import APIRouter
from ...services.ml_service import ml_service
from ...services.price_service import price_service

router = APIRouter()

@router.get("/stocks/{symbol}/predict")
async def get_prediction(symbol: str, exchange: str | None = None, days: int = 5):
    """Get ML price prediction."""
    price_data = await price_service.get_current_price(symbol, exchange or "")
    indicators = await price_service.get_technical_indicators(symbol, exchange or "")
    prediction = await ml_service.predict(symbol, price_data["current_price"], days, indicators)
    return prediction

@router.get("/stocks/{symbol}/predict/all")
async def get_all_predictions(symbol: str, exchange: str | None = None):
    """Get predictions for 5, 10, and 30 day horizons."""
    price_data = await price_service.get_current_price(symbol, exchange or "")
    indicators = await price_service.get_technical_indicators(symbol, exchange or "")
    predictions = await ml_service.predict_all_horizons(symbol, price_data["current_price"], indicators)
    return predictions
