from fastapi import APIRouter
from ...services.fund_flow_service import fund_flow_service

router = APIRouter()


@router.get("/stocks/{symbol}/fund-flow")
async def get_fund_flow(symbol: str, period: str = "5d"):
    """
    Get fund flow analysis for a stock.

    Shows main/retail fund inflows and outflows, flow intensity,
    and interpretation.
    """
    flow_data = await fund_flow_service.get_fund_flow(symbol, period)

    return {
        "symbol": symbol,
        "period": period,
        "main_inflow": flow_data.main_inflow,
        "main_outflow": flow_data.main_outflow,
        "retail_inflow": flow_data.retail_inflow,
        "retail_outflow": flow_data.retail_outflow,
        "net_main_flow": flow_data.net_main_flow,
        "net_retail_flow": flow_data.net_retail_flow,
        "flow_intensity": flow_data.flow_intensity,
        "direction": flow_data.direction,
        "interpretation": flow_data.interpretation
    }


@router.get("/stocks/{symbol}/cost-distribution")
async def get_cost_distribution(symbol: str):
    """
    Get cost distribution (chip analysis) for a stock.

    Shows price levels with highest volume concentration,
    support and resistance levels based on cost distribution.
    """
    cost_data = await fund_flow_service.get_cost_distribution(symbol)

    return {
        "symbol": symbol,
        "avg_cost": cost_data.avg_cost,
        "cost_levels": cost_data.cost_levels,
        "dominant_cost_area": cost_data.dominant_cost_area,
        "support_level": cost_data.support_level,
        "resistance_level": cost_data.resistance_level
    }


@router.get("/stocks/{symbol}/money-flow")
async def get_money_flow(symbol: str):
    """
    Get money flow indicators (Chaikin Money Flow).

    Combines price and volume to show accumulation/distribution.
    """
    fund_flow = await fund_flow_service.get_fund_flow(symbol, "1mo")

    # Simple money flow interpretation
    if fund_flow.flow_intensity > 70:
        interpretation = "Güçlü para girişi - kurumsal birikim"
    elif fund_flow.flow_intensity > 50:
        interpretation = "Orta düzey para girişi"
    elif fund_flow.flow_intensity < 30:
        interpretation = "Güçlü para çıkışı - dağıtım"
    elif fund_flow.flow_intensity < 50:
        interpretation = "Orta düzey para çıkışı"
    else:
        interpretation = "Nötr para akışı"

    return {
        "symbol": symbol,
        "flow_intensity": fund_flow.flow_intensity,
        "direction": fund_flow.direction,
        "interpretation": interpretation,
        "net_main_flow": fund_flow.net_main_flow,
        "net_retail_flow": fund_flow.net_retail_flow
    }