from bot.client import BinanceClient
from bot.validators import validate_order_params
from bot.logging_config import logger

class OrderManager:
    def __init__(self, client: BinanceClient = None):
        # Fall back to default client if none provided
        self.client = client or BinanceClient()

    def place_order(self, symbol: str, side: str, order_type: str, quantity, price=None) -> dict:
        """Validates inputs and places a market or limit order on Binance Futures Testnet."""
        # 1. Run parameter validation
        clean_params = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price
        )
        
        # 2. Build Binance API payload
        payload = {
            "symbol": clean_params["symbol"],
            "side": clean_params["side"],
            "type": clean_params["type"],
            "quantity": str(clean_params["quantity"]),
        }
        
        # For LIMIT orders, set price and standard Time In Force (GTC)
        if clean_params["type"] == "LIMIT":
            payload["price"] = str(clean_params["price"])
            payload["timeInForce"] = "GTC"
            
        logger.info(f"Preparing order parameters: {payload}")
        
        # 3. Call REST API endpoint
        response = self.client.post("/fapi/v1/order", params=payload, signed=True)
        
        logger.info(f"Order placed successfully: Order ID {response.get('orderId')} - Status {response.get('status')}")
        return response

    def get_open_orders(self, symbol: str = None) -> list:
        """Fetches active open orders from the exchange."""
        params = {}
        if symbol:
            # Validate symbol if provided
            from bot.validators import validate_symbol
            params["symbol"] = validate_symbol(symbol)
            
        return self.client.get("/fapi/v1/openOrders", params=params, signed=True)

    def get_recent_orders(self, symbol: str, limit: int = 15) -> list:
        """Fetches recent orders (filled, open, canceled) for a specific symbol."""
        from bot.validators import validate_symbol
        clean_sym = validate_symbol(symbol)
        
        params = {
            "symbol": clean_sym,
            "limit": limit
        }
        
        orders = self.client.get("/fapi/v1/allOrders", params=params, signed=True)
        # Sort in reverse chronological order (newest first)
        orders.reverse()
        return orders

    def get_balance(self) -> dict:
        """Fetches the USDT account balance from the futures account."""
        balance_data = self.client.get("/fapi/v2/balance", signed=True)
        
        # Extract USDT asset balance
        usdt_balance = None
        for item in balance_data:
            if item.get("asset") == "USDT":
                usdt_balance = item
                break
                
        if not usdt_balance:
            # Fallback structure if USDT is not present (unlikely on Testnet)
            return {
                "asset": "USDT",
                "balance": "0.0",
                "available": "0.0"
            }
            
        return {
            "asset": "USDT",
            "balance": usdt_balance.get("balance", "0.0"),
            "available": usdt_balance.get("withdrawAvailable", "0.0")
        }
