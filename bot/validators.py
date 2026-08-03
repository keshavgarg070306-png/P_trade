import re

class ValidationError(Exception):
    """Custom exception raised for validation errors on order parameters."""
    pass

def validate_symbol(symbol: str) -> str:
    if not symbol:
        raise ValidationError("Symbol cannot be empty.")
    if not isinstance(symbol, str):
        raise ValidationError("Symbol must be a string.")
    
    # Standard format checks: uppercase alphanumeric (e.g., BTCUSDT)
    cleaned = symbol.strip().upper()
    if not re.match(r'^[A-Z0-9]{3,20}$', cleaned):
        raise ValidationError(f"Invalid symbol format: '{symbol}'. Expected uppercase alphanumeric (e.g., BTCUSDT).")
    return cleaned

def validate_side(side: str) -> str:
    if not side:
        raise ValidationError("Side cannot be empty.")
    if not isinstance(side, str):
        raise ValidationError("Side must be a string.")
    
    cleaned = side.strip().upper()
    if cleaned not in ('BUY', 'SELL'):
        raise ValidationError(f"Invalid side: '{side}'. Must be 'BUY' or 'SELL'.")
    return cleaned

def validate_order_type(order_type: str) -> str:
    if not order_type:
        raise ValidationError("Order type cannot be empty.")
    if not isinstance(order_type, str):
        raise ValidationError("Order type must be a string.")
        
    cleaned = order_type.strip().upper()
    if cleaned not in ('LIMIT', 'MARKET'):
        raise ValidationError(f"Invalid order type: '{order_type}'. Must be 'LIMIT' or 'MARKET'.")
    return cleaned

def validate_quantity(quantity) -> float:
    if quantity is None:
        raise ValidationError("Quantity cannot be empty.")
    
    try:
        qty_val = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Quantity must be a number, got '{quantity}'.")
        
    if qty_val <= 0:
        raise ValidationError(f"Quantity must be greater than zero, got {qty_val}.")
    return qty_val

def validate_price(price, order_type: str) -> float | None:
    order_type_clean = validate_order_type(order_type)
    
    if order_type_clean == 'LIMIT':
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            price_val = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Price must be a number, got '{price}'.")
        if price_val <= 0:
            raise ValidationError(f"Price must be greater than zero, got {price_val}.")
        return price_val
        
    elif order_type_clean == 'MARKET':
        if price is not None and str(price).strip() != "" and price != 0:
            raise ValidationError("Price must not be provided for MARKET orders.")
        return None
        
    return None

def validate_order_params(symbol: str, side: str, order_type: str, quantity, price=None) -> dict:
    """Helper to validate all order parameters at once.
    Returns dictionary of cleaned parameters on success.
    """
    clean_sym = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_type = validate_order_type(order_type)
    clean_qty = validate_quantity(quantity)
    clean_price = validate_price(price, clean_type)
    
    return {
        "symbol": clean_sym,
        "side": clean_side,
        "type": clean_type,
        "quantity": clean_qty,
        "price": clean_price
    }
