from pydantic import BaseModel
from typing import Literal

SignalType = Literal["AL", "SAT", "BEKLE"]

class Signal(BaseModel):
    indicator: str
    signal: SignalType
    value: float
    message: str  # User-friendly Turkish message
    price_level: float | None = None  # Specific price for action
    target_price: float | None = None
    stop_loss: float | None = None
    confidence: float = 0.0  # 0.0 to 1.0

class SignalSet(BaseModel):
    symbol: str
    signals: list[Signal]
    overall_signal: SignalType
    summary: str  # Overall Turkish explanation

class TechnicalIndicators(BaseModel):
    symbol: str
    rsi: float | None = None
    macd: float | None = None
    macd_signal: float | None = None
    macd_histogram: float | None = None
    bollinger_upper: float | None = None
    bollinger_middle: float | None = None
    bollinger_lower: float | None = None
    sma_20: float | None = None
    sma_50: float | None = None
    sma_200: float | None = None
    ema_12: float | None = None
    ema_26: float | None = None
    vwap: float | None = None
    volume: int | None = None
    avg_volume: float | None = None
