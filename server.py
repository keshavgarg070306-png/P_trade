from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from bot.orders import OrderManager
from bot.client import BinanceAPIError, BinanceNetworkError, BinanceClientError
from bot.validators import ValidationError

app = FastAPI(title="PrimeTrade Futures Bot UI")

# Check and create static directory if needed
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
os.makedirs(static_dir, exist_ok=True)

class OrderRequest(BaseModel):
    symbol: str = Field(..., description="Trading pair symbol (e.g. BTCUSDT)")
    side: str = Field(..., description="Order side: BUY or SELL")
    order_type: str = Field(..., description="Order type: MARKET or LIMIT")
    quantity: float = Field(..., description="Quantity to order")
    price: float | None = Field(None, description="Price for LIMIT orders, must be null for MARKET")

@app.post("/api/orders")
def api_place_order(order: OrderRequest):
    try:
        manager = OrderManager()
        response = manager.place_order(
            symbol=order.symbol,
            side=order.side,
            order_type=order.order_type,
            quantity=order.quantity,
            price=order.price
        )
        return {"success": True, "data": response}
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except BinanceAPIError as e:
        raise HTTPException(status_code=400, detail=f"Binance API Error: {e.message} (Code {e.code})")
    except BinanceNetworkError as e:
        raise HTTPException(status_code=502, detail=f"Network Connection Failed: {str(e)}")
    except BinanceClientError as e:
        raise HTTPException(status_code=500, detail=f"Client configuration failure: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@app.get("/api/orders/recent")
def api_recent_orders(symbol: str = Query("BTCUSDT")):
    try:
        manager = OrderManager()
        orders = manager.get_recent_orders(symbol=symbol)
        return {"success": True, "orders": orders}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not load recent orders: {str(e)}")

@app.get("/api/orders/open")
def api_open_orders(symbol: str = Query(None)):
    try:
        manager = OrderManager()
        orders = manager.get_open_orders(symbol=symbol)
        return {"success": True, "orders": orders}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not load open orders: {str(e)}")

@app.get("/api/balance")
def api_balance():
    try:
        manager = OrderManager()
        balance = manager.get_balance()
        return {"success": True, "balance": balance}
    except Exception as e:
        return {
            "success": False, 
            "detail": str(e), 
            "balance": {"asset": "USDT", "balance": "0.00", "available": "0.00"}
        }

@app.get("/api/config")
def api_config():
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    masked_key = "Not Configured"
    if api_key:
        masked_key = f"{api_key[:6]}...{api_key[-4:]}" if len(api_key) > 10 else "Configured"
        
    return {
        "api_key_configured": bool(api_key),
        "api_secret_configured": bool(api_secret),
        "api_key_masked": masked_key
    }

# Mount static files. Note: This should be after API routes to avoid overlapping root path rules.
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
