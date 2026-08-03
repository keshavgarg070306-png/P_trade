# PrimeTrade | Binance Futures Testnet Trading Bot

A clean, modular, production-ready Python application for placing **Market** and **Limit** orders on the **Binance Futures Testnet (USDT-M)**. It features strict input validation, central structured logging, a robust command-line interface (CLI), and a **premium visual Web UI** as a bonus feature.

## 🚀 Key Features

1. **Modular Code Separation**: Clean boundaries between request signing (`bot/client.py`), ordering operations (`bot/orders.py`), parameters validation (`bot/validators.py`), and configuration.
2. **Robust CLI**: Quick terminal ordering with beautiful structured transaction receipt templates.
3. **Bonus Premium Web UI**: Responsive dark dashboard utilizing Inter typography, neon HSL side markers (Vivid Green for BUY, Hot Pink for SELL), monospace figures, live balance updates, checkmark animations, and animated trade grids.
4. **Mock Simulator Fallback**: Auto-detects empty environment variables to initiate a localized simulated exchange server, allowing full execution of order flows and table rendering under regional geoblocks (e.g., US, India).
5. **High-Signal Central Logs**: centralized log tracking in `binance_bot.log` recording all HTTP requests, status parameters, and execution events without verbose stack trace leaks.

---

## 🛠️ Project Directory Structure

```
PrimeTrade/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST client, signature hashing & Mock Engine
│   ├── orders.py          # High-level orders, open listings & margin balances
│   ├── validators.py      # Condition constraints (symbol, sides, types, prices)
│   └── logging_config.py  # Centralized file logging configuration
├── static/                # Single Page App resources for Web UI
│   ├── index.html         # Workspace dashboard template
│   ├── style.css          # Slate dark styles, transitions, SVG checkmark animations
│   └── app.js             # Client fetches, side state color controllers, and tabs
├── cli.py                 # CLI interface entry point
├── server.py              # FastAPI server serving API routes and static pages
├── requirements.txt       # Python dependencies
├── .env.example           # Example environment template
└── binance_bot.log        # Automatically generated Central Log Database
```

---

## 💻 Installation & Setup

### 1. Clone & Set Up Workspace
Navigate to the directory and ensure Python 3.8+ is installed:
```powershell
pip install -r requirements.txt
```

### 2. Configure Credentials
Duplicate `.env.example` to create a `.env` file:
```powershell
cp .env.example .env
```
Open `.env` and fill in your Binance Futures Testnet API keys:
```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

*Note: If you leave the credentials blank or do not configure them, the application will automatically enable **Mock Simulator Mode** so you can test all features immediately.*

---

## ⌨️ Command-Line Interface (CLI) Usage

The CLI is run via `cli.py` and supports parameters validation checks.

### 1. Place a MARKET BUY Order
Places a market order which executes immediately at the current ticker rate.
```powershell
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.005
```

### 2. Place a LIMIT SELL Order
Places a limit order which sits in the book until the specified price is reached.
```powershell
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 63500.00
```

### 3. Graceful Parameter Error Handling
Providing invalid parameter combinations (e.g. setting a price on a MARKET order, or omitting price on LIMIT orders) will output clear, user-friendly validation reports:
```powershell
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.002
# Output:
# ❌ VALIDATION ERROR
# Details: Price is required for LIMIT orders.
```

---

## 🌐 Bonus Web UI Usage (FastAPI)

To run the lightweight visual dashboard:

### 1. Start the Server
Launch the backend application server using `uvicorn`:
```powershell
uvicorn server:app --host 127.0.0.1 --port 8000
```

### 2. Access the Dashboard
Open your web browser and navigate to:
👉 **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

### 3. Interactive Web Features
- **Dynamic Color Themes**: Clicking **BUY** transitions the submit button to electric green (`#00ff9d`), while **SELL** shifts elements to hot pink (`#ff3366`).
- **Live Updates**: Margin availability and balances update automatically.
- **Tabs Selection**: Instantly switch between "Order History" and "Open Orders" lists.
- **Success Confirmations**: Successful trades invoke an overlay popup with a checkmark draw-in animation, which updates the background list tables smoothly.

---

## 📝 Assumptions & Implementation Notes

1. **Choice of client wrapper**: We implemented direct REST API requests via the `requests` library in [client.py](file:///c:/Users/asus/OneDrive/Desktop/whycoding/PrimeTrade/bot/client.py) rather than `python-binance`. This gives complete transparency over signature generation (`HMAC-SHA256`) and maps JSON response bodies directly to python exception types without bloated wrappers.
2. **Time In Force**: LIMIT orders default to `GTC` (Good 'Til Cancelled), which is standard for testnet positioning.
3. **USDT-M Perpetual**: Symbols are validated as standard perpetual assets settled in USDT (e.g., `BTCUSDT`, `ETHUSDT`).
4. **Mock Simulator Fallback**: If no keys are specified in `.env`, the bot creates a local `mock_exchange_db.json` database. It keeps track of orders and accounts locally so you can demo the application anywhere, even in restricted geographical jurisdictions.
