from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    app_name: str = "Stock Price Forecasting System"
    debug: bool = False
    database_url: str = "sqlite+aiosqlite:///./stocks.db"

    # Yahoo Finance
    yfinance_cache_ttl: int = 300  # 5 minutes

    # Alpha Vantage
    alpha_vantage_api_key: str | None = None

    # ML Model
    ml_model_name: str = "graybear/chronos-stock-forecasting"
    ml_device: str = "cpu"
    ml_prediction_days: list[int] = [5, 10, 30]

    class Config:
        env_file = ".env"
        extra = "allow"

@lru_cache()
def get_settings() -> Settings:
    return Settings()
