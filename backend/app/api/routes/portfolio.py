from fastapi import APIRouter, HTTPException
from ...models.portfolio import HoldingCreate, HoldingUpdate, Portfolio, PortfolioSuggestion
from ...services.portfolio_service import portfolio_service
from typing import List

router = APIRouter()

@router.post("/portfolio", response_model=dict)
async def add_holding(holding: HoldingCreate):
    """Add a holding to portfolio."""
    result = await portfolio_service.add_holding(
        holding.symbol,
        holding.exchange,
        holding.quantity,
        holding.avg_price
    )
    return result

@router.get("/portfolio", response_model=Portfolio)
async def get_portfolio():
    """Get user portfolio with P/L."""
    return await portfolio_service.get_portfolio()

@router.get("/portfolio/suggestions", response_model=List[PortfolioSuggestion])
async def get_suggestions():
    """Get portfolio suggestions."""
    return await portfolio_service.get_suggestions()

@router.put("/portfolio/{id}")
async def update_holding(id: int, update: HoldingUpdate):
    """Update a holding."""
    result = await portfolio_service.update_holding(id, update.quantity, update.avg_price)
    if not result:
        raise HTTPException(status_code=404, detail="Holding not found")
    return result

@router.delete("/portfolio/{id}")
async def remove_holding(id: int):
    """Remove a holding."""
    success = await portfolio_service.remove_holding(id)
    if not success:
        raise HTTPException(status_code=404, detail="Holding not found")
    return {"status": "deleted"}
