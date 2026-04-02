from fastapi import APIRouter, HTTPException
from ...services.backtest_service import backtest_service

router = APIRouter()


@router.get("/backtest/{symbol}")
async def run_backtest(
    symbol: str,
    strategy: str = "sma_crossover",
    initial_capital: float = 100000,
    period: str = "1y"
):
    """
    Run backtest for a trading strategy.

    Strategies:
    - sma_crossover: SMA 20/50 crossover
    - rsi: RSI oversold/overbought (30/70)
    - macd: MACD crossover
    """
    valid_strategies = ["sma_crossover", "rsi", "macd"]
    if strategy not in valid_strategies:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid strategy. Must be one of: {valid_strategies}"
        )

    result = await backtest_service.backtest(
        symbol,
        strategy,
        initial_capital,
        period
    )

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return result


@router.get("/backtest/strategies")
async def list_strategies():
    """List available backtesting strategies."""
    return {
        "strategies": [
            {
                "name": "sma_crossover",
                "description": "SMA 20/50 crossover - alim SMA20 SMA50'yi yukari kestiginde, satis asagi kestiginde"
            },
            {
                "name": "rsi",
                "description": "RSI - alim RSI 30 altina dustugunde, satis RSI 70 ustune ciktiginda"
            },
            {
                "name": "macd",
                "description": "MACD - alim MACD sinyali yukarı kestiginde, satis asagi kestiginde"
            }
        ]
    }
