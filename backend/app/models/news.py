from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

class NewsArticle(BaseModel):
    id: int | None = None
    title: str
    summary: Optional[str] = None
    url: str
    source: str
    published_at: datetime
    sentiment: Literal["pozitif", "negatif", "nötr"] = "nötr"
    sentiment_score: float = 0.0  # -1.0 to 1.0

class NewsResponse(BaseModel):
    symbol: str
    articles: list[NewsArticle]
    overall_sentiment: str
    sentiment_score: float
