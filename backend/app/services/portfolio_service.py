from datetime import datetime
from typing import Optional
from .price_service import price_service

class PortfolioService:
    def __init__(self):
        self.holdings: list[dict] = []  # In-memory for demo, use DB in production

    async def add_holding(self, symbol: str, exchange: str, quantity: float, avg_price: float) -> dict:
        holding = {
            "id": len(self.holdings) + 1,
            "symbol": symbol,
            "exchange": exchange,
            "quantity": quantity,
            "avg_price": avg_price,
            "created_at": datetime.now()
        }
        self.holdings.append(holding)
        return holding

    async def get_portfolio(self) -> dict:
        total_value = 0
        total_cost = 0

        for holding in self.holdings:
            current_price_data = await price_service.get_current_price(holding["symbol"], holding["exchange"])
            current_price = current_price_data.get("current_price", 0)
            holding["current_price"] = current_price
            holding["profit_loss"] = (current_price - holding["avg_price"]) * holding["quantity"]
            holding["profit_loss_percent"] = ((current_price - holding["avg_price"]) / holding["avg_price"] * 100) if holding["avg_price"] > 0 else 0
            holding["updated_at"] = datetime.now()
            total_value += current_price * holding["quantity"]
            total_cost += holding["avg_price"] * holding["quantity"]

        return {
            "total_value": total_value,
            "total_cost": total_cost,
            "total_profit_loss": total_value - total_cost,
            "total_profit_loss_percent": ((total_value - total_cost) / total_cost * 100) if total_cost > 0 else 0,
            "holdings": self.holdings
        }

    async def get_suggestions(self) -> list[dict]:
        portfolio = await self.get_portfolio()
        suggestions = []

        for holding in portfolio["holdings"]:
            pl_pct = holding["profit_loss_percent"]

            if pl_pct > 20:
                action = "sat"
                reason = f"{holding['symbol']} %{pl_pct:.1f} kar elde etti. Kar al zamanı olabilir."
                urgency = "yuksek"
            elif pl_pct < -10:
                action = "ekle"
                reason = f"{holding['symbol']} %{abs(pl_pct):.1f} değer kaybetti. Düşük fiyattan ekleme fırsatı olabilir."
                urgency = "orta"
            else:
                action = "tut"
                reason = f"{holding['symbol']} şu an nötr seyrediyor. Tutulabilir."
                urgency = "dusuk"

            suggestions.append({
                "symbol": holding["symbol"],
                "action": action,
                "reason": reason,
                "urgency": urgency
            })

        return suggestions

    async def update_holding(self, id: int, quantity: Optional[float] = None, avg_price: Optional[float] = None) -> dict | None:
        for h in self.holdings:
            if h["id"] == id:
                if quantity is not None:
                    h["quantity"] = quantity
                if avg_price is not None:
                    h["avg_price"] = avg_price
                h["updated_at"] = datetime.now()
                return h
        return None

    async def remove_holding(self, id: int) -> bool:
        for i, h in enumerate(self.holdings):
            if h["id"] == id:
                self.holdings.pop(i)
                return True
        return False

portfolio_service = PortfolioService()
