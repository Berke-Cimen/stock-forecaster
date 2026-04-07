import os
import requests
from typing import List, Dict, Optional

class GlobalDataService:
    def __init__(self):
        self.finnhub_key = os.getenv("FINNHUB_API_KEY", "")
        self.alpha_key = os.getenv("ALPHA_VANTAGE_API_KEY", "")
        self.base_url = "https://finnhub.io/api/v1"

    def search_symbols(self, query: str, exchange: str = "") -> List[Dict]:
        if not self.finnhub_key:
            return []
        url = f"{self.base_url}/search"
        params = {"q": query, "token": self.finnhub_key}
        try:
            resp = requests.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                return data.get("result", [])
        except Exception:
            pass
        return []

    def get_quote(self, symbol: str) -> Optional[Dict]:
        if not self.finnhub_key:
            return None
        url = f"{self.base_url}/quote"
        params = {"symbol": symbol, "token": self.finnhub_key}
        try:
            resp = requests.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                return resp.json()
        except Exception:
            pass
        return None
