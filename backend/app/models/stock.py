from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class StockBase(BaseModel):
    symbol: str = Field(..., description="Stock ticker symbol")
    name: str = Field(..., description="Company name")
    exchange: str = Field(..., description="Exchange code")
    currency: str = Field(default="USD", description="Trading currency")

class Stock(StockBase):
    id: int | None = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
    created_at: datetime | None = None

class StockCreate(StockBase):
    pass

class StockResponse(StockBase):
    id: int
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
