from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

class Holding(BaseModel):
    id: int | None = None
    symbol: str
    exchange: str
    quantity: float
    avg_price: float  # Average purchase price
    current_price: float | None = None
    profit_loss: float | None = None
    profit_loss_percent: float | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

class HoldingCreate(BaseModel):
    symbol: str
    exchange: str
    quantity: float
    avg_price: float

class HoldingUpdate(BaseModel):
    quantity: Optional[float] = None
    avg_price: Optional[float] = None

class Portfolio(BaseModel):
    total_value: float
    total_cost: float
    total_profit_loss: float
    total_profit_loss_percent: float
    holdings: list[Holding]

class PortfolioSuggestion(BaseModel):
    symbol: str
    action: Literal["sat", "ekle", "tut", "alis-dusun"]
    reason: str  # Turkish explanation
    urgency: Literal["yuksek", "orta", "dusuk"] = "orta"
