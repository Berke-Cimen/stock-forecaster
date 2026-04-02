from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import logging
from .config import get_settings
from .logging import setup_logging
from .api.routes import stocks, signals, analysis, portfolio, predictions, news, alerts, backtest, prophet_predictions, patterns, ai_analysis, fund_flow, shareholders

# Rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

logger = logging.getLogger(__name__)
settings = get_settings()
setup_logging()

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, symbol: str):
        await websocket.accept()
        if symbol not in self.active_connections:
            self.active_connections[symbol] = []
        self.active_connections[symbol].append(websocket)
        logger.info(f"WebSocket connected for {symbol}. Total: {len(self.active_connections[symbol])}")

    def disconnect(self, websocket: WebSocket, symbol: str):
        if symbol in self.active_connections:
            if websocket in self.active_connections[symbol]:
                self.active_connections[symbol].remove(websocket)
            if not self.active_connections[symbol]:
                del self.active_connections[symbol]
        logger.info(f"WebSocket disconnected for {symbol}")

    async def broadcast(self, symbol: str, message: dict):
        if symbol in self.active_connections:
            disconnected = []
            for connection in self.active_connections[symbol]:
                try:
                    await connection.send_json(message)
                except Exception:
                    disconnected.append(connection)
            # Clean up disconnected
            for conn in disconnected:
                self.disconnect(conn, symbol)

manager = ConnectionManager()

# Price update task
async def price_update_loop():
    """Background task to update prices for connected WebSocket clients."""
    import yfinance as yf
    while True:
        try:
            symbols = list(manager.active_connections.keys())
            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.fast_info
                    price_data = {
                        "type": "price_update",
                        "symbol": symbol,
                        "price": info.last_price or 0,
                        "change": (info.last_price - info.previous_close) if info.last_price and info.previous_close else 0,
                        "change_percent": ((info.last_price - info.previous_close) / info.previous_close * 100) if info.last_price and info.previous_close else 0,
                        "volume": info.last_volume or 0,
                        "timestamp": str(info.last_price_time or "")
                    }
                    await manager.broadcast(symbol, price_data)
                except Exception as e:
                    logger.error(f"Error updating {symbol}: {e}")
            await asyncio.sleep(30)  # Update every 30 seconds
        except Exception as e:
            logger.error(f"Price update loop error: {e}")
            await asyncio.sleep(60)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start background task
    task = asyncio.create_task(price_update_loop())
    yield
    # Cleanup
    task.cancel()

app = FastAPI(title=settings.app_name, lifespan=lifespan)

# Rate limiting setup
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(stocks.router, prefix="/api", tags=["stocks"])
app.include_router(signals.router, prefix="/api", tags=["signals"])
app.include_router(analysis.router, prefix="/api", tags=["analysis"])
app.include_router(portfolio.router, prefix="/api", tags=["portfolio"])
app.include_router(predictions.router, prefix="/api", tags=["predictions"])
app.include_router(prophet_predictions.router, prefix="/api", tags=["prophet_predictions"])
app.include_router(news.router, prefix="/api", tags=["news"])
app.include_router(alerts.router, prefix="/api", tags=["alerts"])
app.include_router(backtest.router, prefix="/api", tags=["backtest"])
app.include_router(patterns.router, prefix="/api", tags=["patterns"])
app.include_router(ai_analysis.router, prefix="/api", tags=["ai_analysis"])
app.include_router(fund_flow.router, prefix="/api", tags=["fund_flow"])
app.include_router(shareholders.router, prefix="/api", tags=["shareholders"])

@app.get("/")
async def root():
    return {"message": "Stock Price Forecasting System API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.websocket("/ws/stocks/{symbol}")
async def websocket_endpoint(websocket: WebSocket, symbol: str):
    """WebSocket endpoint for real-time stock price updates."""
    await manager.connect(websocket, symbol.upper())
    try:
        while True:
            # Keep connection alive, receive any client messages
            data = await websocket.receive_text()
            # Echo back or handle client messages
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(websocket, symbol.upper())
    except Exception as e:
        logger.error(f"WebSocket error for {symbol}: {e}")
        manager.disconnect(websocket, symbol.upper())
