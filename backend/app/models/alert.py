from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Alert(BaseModel):
    id: int | None = None
    symbol: str
    condition: str  # e.g., "price_above", "price_below", "rsi_above"
    target_value: float
    current_value: Optional[float] = None
    is_active: bool = True
    created_at: datetime | None = None
    triggered_at: Optional[datetime] = None

class AlertCreate(BaseModel):
    symbol: str
    condition: str
    target_value: float

class AlertResponse(Alert):
    is_triggered: bool = False
