// Global variables to track client-side state
let currentSide = 'BUY';
let currentSymbol = 'BTCUSDT';
let currentTab = 'history';

// On document load
document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

// Initialize application listeners and polling
function initApp() {
    // 1. Order Side Buttons (BUY/SELL toggle)
    const buyBtn = document.querySelector('.side-btn.buy');
    const sellBtn = document.querySelector('.side-btn.sell');
    
    buyBtn.addEventListener('click', () => setSide('BUY'));
    sellBtn.addEventListener('click', () => setSide('SELL'));

    // 2. Order Type Select Change Listener
    const orderTypeSelect = document.getElementById('order-type');
    const priceGroup = document.getElementById('price-group');
    const priceInput = document.getElementById('price');
    
    orderTypeSelect.addEventListener('change', (e) => {
        if (e.target.value === 'LIMIT') {
            priceGroup.style.display = 'flex';
            priceInput.required = true;
        } else {
            priceGroup.style.display = 'none';
            priceInput.required = false;
            priceInput.value = '';
        }
    });

    // 3. Tab Buttons Click Listener
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const targetTab = e.target.getAttribute('data-tab');
            switchTab(targetTab);
        });
    });

    // 4. Form Submit Listener
    const orderForm = document.getElementById('order-form');
    orderForm.addEventListener('submit', handleOrderSubmit);

    // 5. Initial Data Load
    checkConfig();
    updateBalance();
    loadTableData();

    // 6. Set up simple interval polling (every 10s)
    setInterval(updateBalance, 10000);
    setInterval(loadTableData, 10000);
}

// Check if credentials are set on server
async function checkConfig() {
    const indicator = document.getElementById('api-status-indicator');
    const dot = indicator.querySelector('.status-dot');
    const text = indicator.querySelector('.status-text');
    
    try {
        const response = await fetch('/api/config');
        const data = await response.json();
        
        if (data.api_key_configured && data.api_secret_configured) {
            dot.className = 'status-dot success';
            text.textContent = `Connected: ${data.api_key_masked}`;
        } else {
            dot.className = 'status-dot warning';
            text.textContent = 'Demo Mode (No Credentials)';
        }
    } catch (e) {
        dot.className = 'status-dot danger';
        text.textContent = 'API Connection Error';
    }
}

// Update USDT Balance card
async function updateBalance() {
    try {
        const response = await fetch('/api/balance');
        const data = await response.json();
        
        const balanceTotal = document.getElementById('balance-total');
        const balanceAvailable = document.getElementById('balance-available');
        
        // Use monospace values
        const total = parseFloat(data.balance.balance).toFixed(2);
        const avail = parseFloat(data.balance.available).toFixed(2);
        
        balanceTotal.innerHTML = `${total} <span class="unit">USDT</span>`;
        balanceAvailable.innerHTML = `${avail} <span class="unit">USDT</span>`;
    } catch (e) {
        console.error("Failed to fetch balance details", e);
    }
}

// Handle Order Side Switch
function setSide(side) {
    currentSide = side;
    
    const buyBtn = document.querySelector('.side-btn.buy');
    const sellBtn = document.querySelector('.side-btn.sell');
    const submitBtn = document.getElementById('submit-btn');
    const submitBtnText = submitBtn.querySelector('.btn-text');
    
    if (side === 'BUY') {
        buyBtn.classList.add('active');
        sellBtn.classList.remove('active');
        submitBtnText.textContent = 'Execute BUY Order';
        
        // Update root variables to Green
        document.documentElement.style.setProperty('--accent-theme', 'var(--accent-buy)');
        document.documentElement.style.setProperty('--accent-theme-glow', 'var(--accent-buy-glow)');
        document.documentElement.style.setProperty('--accent-theme-dim', 'var(--accent-buy-dim)');
    } else {
        buyBtn.classList.remove('active');
        sellBtn.classList.add('active');
        submitBtnText.textContent = 'Execute SELL Order';
        
        // Update root variables to Pink/Red
        document.documentElement.style.setProperty('--accent-theme', 'var(--accent-sell)');
        document.documentElement.style.setProperty('--accent-theme-glow', 'var(--accent-sell-glow)');
        document.documentElement.style.setProperty('--accent-theme-dim', 'var(--accent-sell-dim)');
    }
}

// Select quick symbol chips
function selectSymbol(sym) {
    currentSymbol = sym;
    document.getElementById('symbol').value = sym;
    
    // Update active chip UI
    const chips = document.querySelectorAll('.symbol-chips .chip');
    chips.forEach(chip => {
        if (chip.textContent === sym) {
            chip.classList.add('active');
        } else {
            chip.classList.remove('active');
        }
    });

    // Update quantity unit placeholder
    const qtyUnit = document.getElementById('qty-unit');
    qtyUnit.textContent = sym.replace('USDT', '');
    
    // Reload lists for this specific symbol
    loadTableData();
}

// Tab Switching (Recent vs Open Orders)
function switchTab(tab) {
    currentTab = tab;
    
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        if (btn.getAttribute('data-tab') === tab) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });

    document.getElementById('tab-history').classList.toggle('active', tab === 'history');
    document.getElementById('tab-open').classList.toggle('active', tab === 'open');
    
    loadTableData();
}

// Load tables details from API
async function loadTableData() {
    if (currentTab === 'history') {
        loadHistoryTable();
    } else {
        loadOpenOrdersTable();
    }
}

// Load Historical Trades
async function loadHistoryTable() {
    const tbody = document.getElementById('history-tbody');
    try {
        const response = await fetch(`/api/orders/recent?symbol=${currentSymbol}`);
        const data = await response.json();
        
        if (!data.success) {
            tbody.innerHTML = `<tr><td colspan="7" class="placeholder-row">Error: ${data.detail || 'Could not fetch history'}</td></tr>`;
            return;
        }
        
        const orders = data.orders || [];
        if (orders.length === 0) {
            tbody.innerHTML = `<tr><td colspan="7" class="placeholder-row">No trade history available for ${currentSymbol}</td></tr>`;
            return;
        }
        
        let html = '';
        orders.forEach(order => {
            const time = new Date(order.time).toLocaleTimeString();
            const sideClass = order.side === 'BUY' ? 'buy' : 'sell';
            const price = order.avgPrice && parseFloat(order.avgPrice) > 0 ? parseFloat(order.avgPrice).toFixed(2) : parseFloat(order.price).toFixed(2);
            const statusClass = order.status.toLowerCase();
            
            html += `
                <tr>
                    <td class="font-mono" style="color: var(--text-dim); font-size: 0.75rem;">${time}</td>
                    <td style="font-weight: 500;">${order.symbol}</td>
                    <td style="font-size: 0.75rem; color: var(--text-muted);">${order.type}</td>
                    <td><span class="badge-side ${sideClass}">${order.side}</span></td>
                    <td class="align-right font-mono">${parseFloat(order.origQty)}</td>
                    <td class="align-right font-mono">${price}</td>
                    <td class="align-center"><span class="status-pill ${statusClass}">${order.status}</span></td>
                </tr>
            `;
        });
        tbody.innerHTML = html;
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="7" class="placeholder-row">Failed to fetch order history from backend.</td></tr>`;
    }
}

// Load Open Orders
async function loadOpenOrdersTable() {
    const tbody = document.getElementById('open-orders-tbody');
    try {
        const response = await fetch(`/api/orders/open?symbol=${currentSymbol}`);
        const data = await response.json();
        
        if (!data.success) {
            tbody.innerHTML = `<tr><td colspan="6" class="placeholder-row">Error: ${data.detail || 'Could not fetch open orders'}</td></tr>`;
            return;
        }
        
        const orders = data.orders || [];
        if (orders.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" class="placeholder-row">No active open orders for ${currentSymbol}</td></tr>`;
            return;
        }
        
        let html = '';
        orders.forEach(order => {
            const time = new Date(order.time).toLocaleTimeString();
            const sideClass = order.side === 'BUY' ? 'buy' : 'sell';
            
            html += `
                <tr>
                    <td class="font-mono" style="color: var(--text-dim); font-size: 0.75rem;">${time}</td>
                    <td style="font-weight: 500;">${order.symbol}</td>
                    <td><span class="badge-side ${sideClass}">${order.side}</span></td>
                    <td class="align-right font-mono">${parseFloat(order.origQty)}</td>
                    <td class="align-right font-mono">${parseFloat(order.price).toFixed(2)}</td>
                    <td class="align-center">
                        <button class="status-pill canceled" style="cursor: not-allowed; opacity: 0.6; font-size: 0.65rem;">ACTIVE</button>
                    </td>
                </tr>
            `;
        });
        tbody.innerHTML = html;
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" class="placeholder-row">Failed to fetch open orders from backend.</td></tr>`;
    }
}

// Handle Order Submit form action
async function handleOrderSubmit(e) {
    e.preventDefault();
    
    const submitBtn = document.getElementById('submit-btn');
    const symbolInput = document.getElementById('symbol');
    const orderTypeSelect = document.getElementById('order-type');
    const quantityInput = document.getElementById('quantity');
    const priceInput = document.getElementById('price');
    
    // Parse values
    const symbol = symbolInput.value.trim().toUpperCase();
    const type = orderTypeSelect.value;
    const quantity = parseFloat(quantityInput.value);
    const price = type === 'LIMIT' ? parseFloat(priceInput.value) : null;
    
    // Visual submit button loading state
    submitBtn.classList.add('loading');
    
    try {
        const payload = {
            symbol,
            side: currentSide,
            order_type: type,
            quantity,
            price
        };
        
        const response = await fetch('/api/orders', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            const receipt = data.data;
            showFeedback(
                true, 
                "Order Executed Successfully", 
                `ID: ${receipt.orderId} | Status: ${receipt.status} | Qty: ${receipt.executedQty || quantity}`
            );
            
            // Clear inputs
            quantityInput.value = '';
            priceInput.value = '';
            
            // Update tables and balance
            updateBalance();
            loadTableData();
        } else {
            let errMsg = "Exchange order execution rejected.";
            if (data.detail) {
                if (typeof data.detail === 'string') {
                    errMsg = data.detail;
                } else if (Array.isArray(data.detail)) {
                    errMsg = data.detail.map(err => `${err.loc.join('.')}: ${err.msg}`).join(', ');
                } else if (typeof data.detail === 'object') {
                    errMsg = JSON.stringify(data.detail);
                }
            }
            showFeedback(false, "Order Failed", errMsg);
        }
    } catch (err) {
        showFeedback(false, "Network Error", "Could not reach the server API. Check connection.");
    } finally {
        submitBtn.classList.remove('loading');
    }
}

// Show Overlay Feedback Module
function showFeedback(isSuccess, title, message) {
    const overlay = document.getElementById('feedback-overlay');
    const titleEl = document.getElementById('feedback-title');
    const msgEl = document.getElementById('feedback-message');
    
    titleEl.textContent = title;
    msgEl.textContent = message;
    
    if (isSuccess) {
        overlay.className = 'feedback-overlay active success';
    } else {
        overlay.className = 'feedback-overlay active error';
    }
}

// Close Overlay Feedback
function closeFeedback() {
    const overlay = document.getElementById('feedback-overlay');
    overlay.className = 'feedback-overlay';
}
