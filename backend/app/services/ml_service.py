import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
import joblib
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class MLService:
    def __init__(self):
        self.model: GradientBoostingRegressor | None = None
        self.scaler: StandardScaler | None = None
        self._initialized = False
        self._model_dir = Path(__file__).parent.parent / "models"
        self._model_dir.mkdir(exist_ok=True)

    async def initialize(self):
        """Initialize ML model for price prediction."""
        if self._initialized:
            return

        try:
            model_path = self._model_dir / "price_predictor.joblib"
            scaler_path = self._model_dir / "scaler.joblib"

            if model_path.exists() and scaler_path.exists():
                self.model = joblib.load(model_path)
                self.scaler = joblib.load(scaler_path)
                logger.info("ML model loaded from disk")
            else:
                self.model = self._create_model()
                self.scaler = StandardScaler()
                logger.info("ML model initialized (new model)")

            self._initialized = True
        except Exception as e:
            logger.error(f"Error initializing ML service: {e}")
            self._initialized = True

    def _create_model(self) -> GradientBoostingRegressor:
        """Create a GradientBoostingRegressor for price prediction."""
        return GradientBoostingRegressor(
            n_estimators=100,
            max_depth=4,
            learning_rate=0.1,
            loss="squared_error",
            random_state=42
        )

    def _create_features(self, prices: list[dict], indicators: dict | None = None) -> np.ndarray:
        """Create feature vector from historical prices and indicators."""
        if len(prices) < 20:
            return np.zeros(12)

        closes = np.array([p["close"] for p in prices[-30:]])
        volumes = np.array([p["volume"] for p in prices[-30:]])

        # Price returns
        returns = np.diff(closes) / closes[:-1]
        returns = returns[~np.isnan(returns)]

        if len(returns) < 5:
            return np.zeros(12)

        features = [
            # Return statistics
            np.mean(returns[-5:]) if len(returns) >= 5 else 0,
            np.mean(returns[-10:]) if len(returns) >= 10 else 0,
            np.std(returns[-10:]) if len(returns) >= 10 else 0,

            # Recent price momentum
            (closes[-1] - closes[-5]) / closes[-5] if len(closes) >= 5 else 0,
            (closes[-1] - closes[-10]) / closes[-10] if len(closes) >= 10 else 0,

            # Volatility
            np.std(returns[-10:]) if len(returns) >= 10 else np.std(returns),

            # Volume change
            np.mean(volumes[-5:]) / np.mean(volumes[-10:]) if len(volumes) >= 10 else 1,

            # Current price relative to moving averages
            closes[-1] / np.mean(closes[-20:]) if len(closes) >= 20 else 1,
            closes[-1] / np.mean(closes[-10:]) if len(closes) >= 10 else 1,

            # Technical indicators from provided data
            indicators.get("rsi", 50) / 100 if indicators else 0.5,
            indicators.get("macd", 0) / closes[-1] if closes[-1] != 0 else 0,
            (closes[-1] - indicators.get("sma_20", closes[-1])) / closes[-1] if indicators else 0,
        ]

        return np.array(features, dtype=float)

    def _predict_direction(self, features: np.ndarray) -> float:
        """Predict price direction probability (-1 to 1)."""
        if self.model is None or self.scaler is None:
            return 0.0

        try:
            features_scaled = self.scaler.transform(features.reshape(1, -1))
            prediction = self.model.predict(features_scaled)[0]
            # Bound prediction to reasonable range
            return max(-1, min(1, prediction))
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return 0.0

    async def predict(self, symbol: str, current_price: float, days: int = 5, indicators: dict | None = None) -> dict:
        """Generate price prediction using ML model."""
        from .price_service import price_service

        prices = await price_service.get_historical_prices(symbol, period="1mo")
        if not prices or len(prices) < 20:
            return self._default_prediction(symbol, current_price, days)

        features = self._create_features(prices, indicators)
        direction = self._predict_direction(features)

        # Apply prediction to current price
        daily_change = direction * 0.02  # 2% max daily change assumption
        predicted_change = daily_change * days
        predicted_price = current_price * (1 + predicted_change)

        # Confidence intervals based on historical volatility
        closes = [p["close"] for p in prices[-30:]]
        volatility = np.std(np.diff(closes) / closes[:-1]) if len(closes) > 1 else 0.02
        confidence_range = current_price * volatility * (days ** 0.5)

        trend_map = {
            (0.3, float('inf')): "güçlü yükseliş",
            (0.1, 0.3): "yükseliş",
            (-0.1, 0.1): "nötr",
            (-0.3, -0.1): "düşüş",
            (float('-inf'), -0.3): "güçlü düşüş"
        }

        trend = "nötr"
        for (low, high), t in trend_map.items():
            if low < direction <= high:
                trend = t
                break

        return {
            "symbol": symbol,
            "current_price": current_price,
            "prediction_days": days,
            "predicted_price": round(predicted_price, 2),
            "confidence_low": round(predicted_price - confidence_range, 2),
            "confidence_high": round(predicted_price + confidence_range, 2),
            "change_percent": round(predicted_change * 100, 2),
            "trend": trend,
            "model_confidence": round(abs(direction) * 100, 1)
        }

    def _default_prediction(self, symbol: str, current_price: float, days: int) -> dict:
        """Return default prediction when insufficient data."""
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
            "model_confidence": 0.0
        }

    async def predict_all_horizons(self, symbol: str, current_price: float, indicators: dict | None = None) -> dict:
        """Get predictions for 5, 10, and 30 day horizons."""
        predictions = {}
        for days in [5, 10, 30]:
            predictions[f"{days}_day"] = await self.predict(symbol, current_price, days, indicators)
        return predictions

    def train_model(self, X: np.ndarray, y: np.ndarray):
        """Train the model with historical data."""
        if len(X) < 50:
            logger.warning("Insufficient training data")
            return

        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)

        # Save model
        joblib.dump(self.model, self._model_dir / "price_predictor.joblib")
        joblib.dump(self.scaler, self._model_dir / "scaler.joblib")
        logger.info("Model trained and saved")


ml_service = MLService()
