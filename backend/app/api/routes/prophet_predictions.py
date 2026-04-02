from fastapi import APIRouter
from ...services.prophet_service import prophet_service
from ...services.price_service import price_service

router = APIRouter()


@router.get("/stocks/{symbol}/predict/prophet")
async def get_prophet_prediction(symbol: str, exchange: str | None = None, days: int = 30):
    """Get Prophet-based price prediction."""
    price_data = await price_service.get_current_price(symbol, exchange or "")
    historical = await price_service.get_historical_prices(symbol, exchange or "", period="1y")

    prediction = await prophet_service.predict(
        symbol,
        price_data["current_price"],
        days,
        historical
    )
    return prediction


@router.get("/stocks/{symbol}/predict/prophet/all")
async def get_all_prophet_predictions(symbol: str, exchange: str | None = None):
    """Get Prophet predictions for 5, 10, and 30 day horizons."""
    price_data = await price_service.get_current_price(symbol, exchange or "")
    historical = await price_service.get_historical_prices(symbol, exchange or "", period="1y")

    predictions = await prophet_service.predict_all_horizons(
        symbol,
        price_data["current_price"],
        historical
    )
    return predictions
