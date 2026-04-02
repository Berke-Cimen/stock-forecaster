from fastapi import APIRouter, HTTPException
from ...models.alert import AlertCreate, AlertResponse
from typing import List

router = APIRouter()

# In-memory store for demo
alerts_store: List[dict] = []

@router.post("/alerts", response_model=dict)
async def create_alert(alert: AlertCreate):
    """Create a price alert."""
    alert_dict = {
        "id": len(alerts_store) + 1,
        "symbol": alert.symbol,
        "condition": alert.condition,
        "target_value": alert.target_value,
        "is_active": True
    }
    alerts_store.append(alert_dict)
    return alert_dict

@router.get("/alerts", response_model=List[dict])
async def get_alerts():
    """Get all alerts."""
    return alerts_store

@router.delete("/alerts/{id}")
async def delete_alert(id: int):
    """Delete an alert."""
    global alerts_store
    alerts_store = [a for a in alerts_store if a["id"] != id]
    return {"status": "deleted"}
