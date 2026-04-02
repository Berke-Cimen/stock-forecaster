from fastapi import APIRouter, HTTPException
from ...services.price_service import price_service
from ...services.signal_service import signal_service
from ...services.portfolio_service import portfolio_service
from ...services.ml_service import ml_service

router = APIRouter()

@router.get("/stocks/{symbol}/analysis")
async def get_full_analysis(symbol: str, exchange: str | None = None):
    """Get comprehensive analysis for a stock."""
    try:
        # Get all data in parallel
        price_data = await price_service.get_current_price(symbol, exchange or "")
        indicators = await price_service.get_technical_indicators(symbol, exchange or "")
        signals = await signal_service.get_signals(symbol, exchange or "")
        predictions = await ml_service.predict_all_horizons(symbol, price_data["current_price"], indicators)

        # Check if user has this in portfolio
        portfolio = await portfolio_service.get_portfolio()
        user_holding = next((h for h in portfolio["holdings"] if h["symbol"] == symbol), None)

        current_price = price_data["current_price"]
        change_pct = price_data["change_percent"]

        # Determine overall recommendation
        overall_action = "BEKLE"
        action_reason = "Göstergeler kararsız."

        if signals.overall_signal == "AL":
            if user_holding:
                overall_action = "TUT"
                action_reason = f"ALIM sinyalleri var. {symbol} tutulabilir veya ekleme düşünülebilir."
            else:
                overall_action = "ALIM_DUSUN"
                action_reason = f"ALIM sinyalleri var. Giriş noktası: {current_price}$"
        elif signals.overall_signal == "SAT":
            if user_holding:
                overall_action = "SAT"
                action_reason = f"SATIM sinyalleri var. Kar al zamanı olabilir."
            else:
                overall_action = "UZAK_DUR"
                action_reason = "SATIM sinyalleri var. Şimdilik uzak dur."

        # Price targets
        support = indicators.get("bollinger_lower", current_price * 0.95)
        resistance = indicators.get("bollinger_upper", current_price * 1.05)

        return {
            "symbol": symbol,
            "exchange": exchange or "UNKNOWN",
            "current_price": current_price,
            "change_percent": change_pct,
            "volume": price_data["volume"],

            # Overall verdict
            "verdict": {
                "action": overall_action,
                "reason": action_reason,
                "confidence": sum(s.confidence for s in signals.signals) / len(signals.signals) if signals.signals else 0.5
            },

            # Technical analysis
            "indicators": indicators,
            "signals": signals,

            # Price levels
            "price_levels": {
                "support": round(support, 2),
                "resistance": round(resistance, 2),
                "stop_loss": round(support * 0.97, 2),
                "target": round(resistance * 1.02, 2)
            },

            # ML Predictions
            "predictions": predictions,

            # User portfolio status
            "user_holding": user_holding,

            # Suggestions
            "suggestions": {
                "entry": round(current_price * 0.99, 2) if overall_action in ["ALIM_DUSUN", "TUT"] else None,
                "exit": round(resistance * 1.02, 2) if overall_action == "SAT" else None,
                "stop_loss": round(support * 0.97, 2),
                "risk_reward": f"1:{round((resistance - current_price) / (current_price - support), 1)}" if support < current_price else "N/A"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")
