from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class PriceData(BaseModel):
    symbol: str
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    adjusted_close: Optional[float] = None

class CurrentPrice(BaseModel):
    symbol: str
    current_price: float
    change: float
    change_percent: float
    volume: int
    timestamp: datetime

class HistoricalPrices(BaseModel):
    symbol: str
    prices: list[PriceData]
    period: str  # "1d", "1w", "1m", "3m", "1y", "5y"
