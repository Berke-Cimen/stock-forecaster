from fastapi import APIRouter
from ...services.shareholder_service import shareholder_service

router = APIRouter()


@router.get("/stocks/{symbol}/shareholders")
async def get_shareholder_info(symbol: str):
    """
    Get comprehensive shareholder information.

    Includes major shareholders, institutional vs public ownership,
    insider transactions, and ownership summary.
    """
    shareholder_data = await shareholder_service.get_shareholder_info(symbol)

    return {
        "symbol": symbol,
        "major_shareholders": shareholder_data.major_shareholders,
        "insider_transactions": shareholder_data.insider_transactions,
        "institutional_holding_percent": shareholder_data.institutional_holding_percent,
        "public_shares_percent": shareholder_data.public_shares_percent,
        "float_shares": shareholder_data.float_shares,
        "ownership_summary": shareholder_data.ownership_summary,
        "insider_sentiment": shareholder_data.insider_sentiment
    }


@router.get("/stocks/{symbol}/ownership")
async def get_ownership_changes(symbol: str):
    """
    Get historical ownership changes.

    Shows changes in institutional vs public ownership over time.
    """
    changes = await shareholder_service.get_ownership_changes(symbol)

    return {
        "symbol": symbol,
        "changes": [
            {
                "period": c.period,
                "institutional_shares": c.institutional_shares,
                "public_shares": c.public_shares,
                "change_type": c.change_type,
                "change_amount": c.change_amount,
                "interpretation": c.interpretation
            }
            for c in changes
        ]
    }


@router.get("/stocks/{symbol}/insider-trading")
async def get_insider_trading(symbol: str):
    """
    Get insider trading activity.

    Shows recent insider buy/sell transactions.
    """
    shareholder_data = await shareholder_service.get_shareholder_info(symbol)

    return {
        "symbol": symbol,
        "transactions": shareholder_data.insider_transactions,
        "insider_sentiment": shareholder_data.insider_sentiment,
        "summary": f"{len([t for t in shareholder_data.insider_transactions if t.get('type') == 'BUY'])} alım, "
                   f"{len([t for t in shareholder_data.insider_transactions if t.get('type') == 'SELL'])} satım işlemi tespit edildi."
    }