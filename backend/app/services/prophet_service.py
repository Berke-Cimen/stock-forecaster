import logging
from datetime import datetime, timedelta
from typing import Optional
import pandas as pd

logger = logging.getLogger(__name__)


class ProphetService:
    """Prophet-based time series forecasting service."""

    def __init__(self):
        self._initialized = False
        self._model = None
        self._future = None

    async def initialize(self):
        """Initialize Prophet model."""
        if self._initialized:
            return

        try:
            from prophet import Prophet
            import warnings
            warnings.filterwarnings('ignore')

            self._model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=True,
                changepoint_prior_scale=0.05,
                seasonality_prior_scale=10.0
            )
            self._initialized = True
            logger.info("Prophet model initialized")
        except ImportError as e:
            logger.error(f"Prophet not installed: {e}")
            self._initialized = True  # Mark as done to avoid re-trying

    async def predict(
        self,
        symbol: str,
        current_price: float,
        days: int = 30,
        historical_prices: Optional[list[dict]] = None
    ) -> dict:
        """Generate price forecast using Prophet."""
        await self.initialize()

        # If no historical data, use default prediction
        if not historical_prices or len(historical_prices) < 30:
            return self._default_prediction(symbol, current_price, days)

        try:
            from prophet import Prophet
            import warnings
            warnings.filterwarnings('ignore')

            # Prepare DataFrame for Prophet
            df = pd.DataFrame(historical_prices)
            df = df.rename(columns={'date': 'ds', 'close': 'y'})
            df['ds'] = pd.to_datetime(df['ds'])
            df = df.sort_values('ds').tail(365)  # Use last year

            if len(df) < 30:
                return self._default_prediction(symbol, current_price, days)

            # Create and fit model
            model = Prophet(
                daily_seasonality=False,
                weekly_seasonality=True,
                yearly_seasonality=True,
                changepoint_prior_scale=0.1
            )
            model.fit(df)

            # Create future dataframe
            future = model.make_future_dataframe(periods=days)
            forecast = model.predict(future)

            # Get last prediction
            last_forecast = forecast.tail(days).iloc[-1]

            predicted_price = float(last_forecast['yhat'])
            confidence_low = float(last_forecast['yhat_lower'])
            confidence_high = float(last_forecast['yhat_upper'])

            # Calculate change
            change_percent = ((predicted_price - current_price) / current_price) * 100

            # Determine trend
            if change_percent > 5:
                trend = "güçlü yükseliş"
            elif change_percent > 2:
                trend = "yükseliş"
            elif change_percent < -5:
                trend = "güçlü düşüş"
            elif change_percent < -2:
                trend = "düşüş"
            else:
                trend = "nötr"

            return {
                "symbol": symbol,
                "current_price": current_price,
                "prediction_days": days,
                "predicted_price": round(predicted_price, 2),
                "confidence_low": round(confidence_low, 2),
                "confidence_high": round(confidence_high, 2),
                "change_percent": round(change_percent, 2),
                "trend": trend,
                "model": "Prophet",
                "model_confidence": round(min(abs(change_percent) / 10 * 100, 95), 1)
            }

        except Exception as e:
            logger.error(f"Prophet prediction error for {symbol}: {e}")
            return self._default_prediction(symbol, current_price, days)

    def _default_prediction(self, symbol: str, current_price: float, days: int) -> dict:
        """Return default prediction when Prophet fails."""
        predicted_price = current_price * 1.01
        return {
            "symbol": symbol,
            "current_price": current_price,
            "prediction_days": days,
            "predicted_price": round(predicted_price, 2),
            "confidence_low": round(current_price * 0.95, 2),
            "confidence_high": round(current_price * 1.08, 2),
            "change_percent": 1.0,
            "trend": "nötr",
            "model": "Prophet",
            "model_confidence": 0.0
        }

    async def predict_all_horizons(
        self,
        symbol: str,
        current_price: float,
        historical_prices: Optional[list[dict]] = None
    ) -> dict:
        """Get predictions for 5, 10, and 30 day horizons."""
        predictions = {}
        for days in [5, 10, 30]:
            predictions[f"{days}_day"] = await self.predict(
                symbol, current_price, days, historical_prices
            )
        return predictions


prophet_service = ProphetService()
