import argparse
import sys
import os
from dotenv import load_dotenv
from bot.orders import OrderManager
from bot.validators import ValidationError
from bot.client import BinanceClientError

# Load environment variables from .env if present
load_dotenv()

# Prevent UnicodeEncodeError on Windows terminals with emojis
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

def main():
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot CLI")
    parser.add_argument("--symbol", required=True, help="Trading symbol (e.g. BTCUSDT)")
    parser.add_argument("--side", required=True, help="Order side (BUY or SELL)")
    parser.add_argument("--type", required=True, help="Order type (MARKET or LIMIT)")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", default=None, help="Order price (required for LIMIT orders, must be omitted for MARKET)")
    
    args = parser.parse_args()
    
    # Pre-parse price as float/None if possible (or let validator check)
    price_val = None
    if args.price is not None:
        try:
            price_val = float(args.price)
        except ValueError:
            price_val = args.price # pass exact string to validator for clear error message
            
    # Print Order Request Summary
    print("=" * 50)
    print("ORDER REQUEST SUMMARY (PENDING SENT)")
    print("-" * 50)
    print(f"Symbol:    {args.symbol.strip().upper()}")
    print(f"Side:      {args.side.strip().upper() if isinstance(args.side, str) else args.side}")
    print(f"Type:      {args.type.strip().upper() if isinstance(args.type, str) else args.type}")
    print(f"Quantity:  {args.quantity}")
    if args.price is not None:
        print(f"Price:     {args.price}")
    print("=" * 50)
    print("Connecting to Binance Futures Testnet...")
    
    # Simple warning if credentials are not in environment
    if not os.getenv("BINANCE_API_KEY") or not os.getenv("BINANCE_API_SECRET"):
        print("\n⚠️  WARNING: BINANCE_API_KEY or BINANCE_API_SECRET not set in .env or environment.")
        print("Please check your .env configuration.")
    
    try:
        # Create order manager
        manager = OrderManager()
        
        # Place order
        response = manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=price_val
        )
        
        # Success output
        print("\n" + "=" * 50)
        print("🎉 SUCCESS: ORDER PLACED")
        print("-" * 50)
        print(f"Order ID:      {response.get('orderId')}")
        print(f"Status:        {response.get('status')}")
        print(f"Executed Qty:  {response.get('executedQty')}")
        print(f"Avg Price:     {response.get('avgPrice') or response.get('price') or 'Market Price'}")
        print(f"Symbol:        {response.get('symbol')}")
        print("=" * 50)
        
    except ValidationError as e:
        print("\n❌ VALIDATION ERROR")
        print(f"Details: {str(e)}")
        sys.exit(1)
        
    except BinanceClientError as e:
        print("\n❌ EXCHANGE / API ERROR")
        print(f"Details: {str(e)}")
        sys.exit(1)
        
    except Exception as e:
        print("\n❌ UNEXPECTED ERROR")
        print(f"Details: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
