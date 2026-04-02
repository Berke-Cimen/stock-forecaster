from fastapi import APIRouter, HTTPException
from ...models.signal import SignalSet
from ...services.signal_service import signal_service

router = APIRouter()

@router.get("/stocks/{symbol}/signals", response_model=SignalSet)
async def get_signals(symbol: str, exchange: str | None = None):
    """Get buy/sell/hold signals for a stock."""
    try:
        signals = await signal_service.get_signals(symbol, exchange or "")
        return signals
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
