import hmac
import hashlib
import time
import requests
import os
import json
import random
from urllib.parse import urlencode
from bot.logging_config import logger

class BinanceClientError(Exception):
    """Base exception class for Binance Client errors."""
    pass

class BinanceNetworkError(BinanceClientError):
    """Exception raised when a network level error occurs."""
    pass

class BinanceAPIError(BinanceClientError):
    """Exception raised when Binance API returns an error response (non-200)."""
    def __init__(self, code: int, message: str, status_code: int = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(f"Binance API Error Code {code}: {message} (HTTP {status_code})")

class BinanceClient:
    def __init__(self, api_key: str = None, api_secret: str = None, base_url: str = None):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")
        self.base_url = (base_url or os.getenv("BINANCE_BASE_URL") or "https://testnet.binancefuture.com").rstrip("/")
        
        # Check if Mock Mode should be activated
        self.mock_mode = os.getenv("MOCK_MODE", "false").lower() == "true"
        
        # Fall back to Mock Mode if keys are not set or are empty
        if not self.api_key or not self.api_secret or self.api_key.strip() == "" or self.api_secret.strip() == "":
            if not self.mock_mode:
                logger.info("Credentials missing. Automatically activating Mock Simulator Mode.")
                self.mock_mode = True
                
        if self.mock_mode:
            logger.info("--- BINANCE BOT IS RUNNING IN MOCK SIMULATOR MODE ---")
            self._init_mock_db()

    def _init_mock_db(self):
        """Initializes a local JSON file to act as the mock database for order history."""
        self.mock_db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mock_exchange_db.json")
        if not os.path.exists(self.mock_db_path):
            initial_data = {
                "balance": 15000.0,
                "orders": []
            }
            with open(self.mock_db_path, "w") as f:
                json.dump(initial_data, f, indent=4)

    def _read_mock_db(self) -> dict:
        with open(self.mock_db_path, "r") as f:
            return json.load(f)

    def _write_mock_db(self, data: dict):
        with open(self.mock_db_path, "w") as f:
            json.dump(data, f, indent=4)

    def _sign_parameters(self, params: dict) -> str:
        """Generates HMAC-SHA256 signature and returns the query string."""
        if not self.api_secret:
            raise BinanceClientError("API Secret Key is missing. Unable to generate signature.")
        if 'timestamp' not in params:
            params['timestamp'] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return f"{query_string}&signature={signature}"

    def request(self, method: str, path: str, params: dict = None, signed: bool = True) -> dict:
        """Sends a request to Binance Futures (or delegates to the local mock simulator)."""
        if params is None:
            params = {}

        if self.mock_mode:
            return self._handle_mock_request(method, path, params)

        url = f"{self.base_url}{path}"
        headers = {
            "Content-Type": "application/json"
        }
        
        logger.info(f"API Request: {method} {path} (Signed: {signed})")
        request_params = params.copy()
        
        if signed:
            if not self.api_key:
                raise BinanceClientError("API Key is missing. Cannot proceed with signed request.")
            headers["X-MBX-APIKEY"] = self.api_key
            query_string = self._sign_parameters(request_params)
            full_url = f"{url}?{query_string}"
        else:
            if request_params:
                full_url = f"{url}?{urlencode(request_params)}"
            else:
                full_url = url

        try:
            response = requests.request(
                method=method,
                url=full_url,
                headers=headers,
                timeout=15
            )
            logger.info(f"API Response: {method} {path} - Status Code: {response.status_code}")
        except requests.exceptions.RequestException as e:
            err_msg = f"Network request to Binance failed: {str(e)}"
            logger.error(err_msg)
            raise BinanceNetworkError(err_msg) from e

        if response.status_code != 200:
            try:
                err_json = response.json()
                code = err_json.get("code", -1)
                msg = err_json.get("msg", "Unknown error response")
                logger.error(f"Binance API Error: Code {code} - {msg} (HTTP {response.status_code})")
                raise BinanceAPIError(code, msg, response.status_code)
            except ValueError:
                logger.error(f"Binance API Non-JSON Error: HTTP {response.status_code} - {response.text}")
                raise BinanceAPIError(-1, f"HTTP Error {response.status_code}: {response.text}", response.status_code)

        try:
            return response.json()
        except ValueError as e:
            err_msg = f"Failed to parse Binance JSON response: {response.text}"
            logger.error(err_msg)
            raise BinanceClientError(err_msg) from e

    def _handle_mock_request(self, method: str, path: str, params: dict) -> dict:
        """Simulates response handling for Binance USD-M Futures endpoints."""
        logger.info(f"[MOCK ENGINE] API Request: {method} {path} - Params: {params}")
        time.sleep(0.3) # Simulate latency
        
        # 1. Place order simulation
        if path == "/fapi/v1/order" and method == "POST":
            db = self._read_mock_db()
            symbol = params.get("symbol", "BTCUSDT")
            side = params.get("side", "BUY")
            order_type = params.get("type", "MARKET")
            qty = float(params.get("quantity", "0.0"))
            
            # Generate realistic current market price
            ref_prices = {"BTCUSDT": 62500.0, "ETHUSDT": 1850.0, "SOLUSDT": 110.0}
            base_price = ref_prices.get(symbol, 100.0)
            market_price = round(base_price + random.uniform(-10.0, 10.0), 2)
            
            order_id = random.randint(10000000, 99999999)
            timestamp = int(time.time() * 1000)
            
            if order_type == "LIMIT":
                price = float(params.get("price"))
                status = "NEW"
                executed_qty = 0.0
                avg_price = 0.0
            else: # MARKET
                price = market_price
                status = "FILLED"
                executed_qty = qty
                avg_price = market_price
                
                # Update mock balance
                order_cost = price * qty
                if side == "BUY":
                    db["balance"] = max(0.0, db["balance"] - order_cost)
                else:
                    db["balance"] = db["balance"] + order_cost
            
            new_order = {
                "orderId": order_id,
                "symbol": symbol,
                "status": status,
                "clientOrderId": f"mock_{random.randint(100000, 999999)}",
                "price": f"{price:.2f}",
                "avgPrice": f"{avg_price:.2f}",
                "origQty": f"{qty:.3f}",
                "executedQty": f"{executed_qty:.3f}",
                "cumQty": f"{executed_qty:.3f}",
                "timeInForce": "GTC",
                "type": order_type,
                "side": side,
                "time": timestamp,
                "updateTime": timestamp
            }
            
            db["orders"].append(new_order)
            self._write_mock_db(db)
            
            logger.info(f"[MOCK ENGINE] API Response: 200 OK (Placed Order {order_id})")
            return new_order
            
        # 2. Get open orders simulation
        elif path == "/fapi/v1/openOrders":
            db = self._read_mock_db()
            symbol = params.get("symbol")
            open_orders = [o for o in db["orders"] if o["status"] == "NEW"]
            if symbol:
                open_orders = [o for o in open_orders if o["symbol"] == symbol]
            logger.info(f"[MOCK ENGINE] API Response: 200 OK - Returning {len(open_orders)} open orders")
            return open_orders

        # 3. Get all orders (history) simulation
        elif path == "/fapi/v1/allOrders":
            db = self._read_mock_db()
            symbol = params.get("symbol")
            orders = [o for o in db["orders"] if o["symbol"] == symbol]
            limit = int(params.get("limit", 15))
            # Slice last limit orders
            orders = orders[-limit:]
            # Reverse for display ordering if not already handled
            logger.info(f"[MOCK ENGINE] API Response: 200 OK - Returning {len(orders)} historical orders")
            return orders

        # 4. Get balance simulation
        elif path == "/fapi/v2/balance":
            db = self._read_mock_db()
            logger.info("[MOCK ENGINE] API Response: 200 OK")
            return [
                {
                    "accountAlias": "mock_alias",
                    "asset": "USDT",
                    "balance": f"{db['balance']:.4f}",
                    "withdrawAvailable": f"{db['balance'] * 0.95:.4f}", # 95% available
                    "updateTime": int(time.time() * 1000)
                }
            ]

        # Unknown endpoint mapping
        logger.error(f"[MOCK ENGINE] Route {path} not found")
        raise BinanceAPIError(-404, "Mock Endpoint Not Found", 404)

    def get(self, path: str, params: dict = None, signed: bool = True) -> dict:
        return self.request("GET", path, params, signed)
        
    def post(self, path: str, params: dict = None, signed: bool = True) -> dict:
        return self.request("POST", path, params, signed)
        
    def delete(self, path: str, params: dict = None, signed: bool = True) -> dict:
        return self.request("DELETE", path, params, signed)
