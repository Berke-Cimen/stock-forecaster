# Stock Forecaster Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Redesign stock forecaster with Bloomberg Terminal aesthetic — BIST data via borsapy, yfinance for global stocks, complete frontend overhaul.

**Architecture:**
- Backend: Add borsapy for BIST data, fix cache bug in price_service, route symbols by exchange
- Frontend: Complete redesign with Bloomberg Terminal styling — pure black (#000000), terminal green (#00FF00), monospace numbers, zero border-radius, data-dense compact layout

**Tech Stack:** React 18 + TypeScript + Vite + TailwindCSS, FastAPI, borsapy, yfinance, lightweight-charts

---

## Phase 1: Backend — BIST Data & Bug Fixes

### Task 1: Add borsapy dependency

**Files:**
- Modify: `backend/requirements.txt`

- [ ] **Step 1: Add borsapy to requirements.txt**

Add this line at the end of `backend/requirements.txt`:
```
borsapy>=1.0.0
```

- [ ] **Step 2: Install the new dependency**

```bash
"C:/Program Files/Python312/python.exe" -m pip install borsapy
```

Expected: Successfully installed borsapy

- [ ] **Step 3: Commit**

```bash
git add backend/requirements.txt
git commit -m "deps: add borsapy for BIST stock data

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 2: Fix cache bug in price_service

**Files:**
- Modify: `backend/app/services/price_service.py:13-17`

**The bug:** `_is_cache_valid` uses `(datetime.now() - cached_time).seconds` which always returns 0 for timedelta objects because `timedelta.seconds` returns only the seconds component (0-59), not the total elapsed seconds. Should use `.total_seconds()`.

- [ ] **Step 1: Read the bug location**

The bug is on line 17 of `price_service.py`:
```python
return (datetime.now() - cached_time).seconds < self._cache_ttl
```

- [ ] **Step 2: Fix the bug**

Change line 17 from:
```python
return (datetime.now() - cached_time).seconds < self._cache_ttl
```
to:
```python
return (datetime.now() - cached_time).total_seconds() < self._cache_ttl
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/services/price_service.py
git commit -m "fix: use total_seconds() instead of seconds in cache TTL check

The timedelta.seconds property only returns the 0-59 second component,
not total elapsed time. Using total_seconds() properly checks if cache
is still valid.

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 3: Create BIST service (borsapy wrapper)

**Files:**
- Create: `backend/app/services/bist_service.py`

- [ ] **Step 1: Write the BIST service**

Create `backend/app/services/bist_service.py` with this content:

```python
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Known BIST symbols - we'll use these to detect BIST requests
BIST_SYMBOLS = {
    "THYAO", "EREGL", "ASELS", "KCHOL", "SAHOL", "TUPRS", "ISCTR",
    "TKBNK", "GARAN", "AKBNK", "HALKB", "YKBNK", "ENKAI", "ENJSA",
    "CLEBI", "MAVI", "BEYAZ", "FROTO", "TOASO", "RONESANS", "GUBRF",
    "SODA", "CIMSA", "TRKCM", "KMRDY", "PGSUS", "TUYAP", "SEKUR",
    "DOAS", "BAGFS", "KARTN", "VAKBN", "QNBFB", "QNBFL", "HALKB",
    "TSKB", "ICBC", "SKBNK", "NUGYO", "PEGYO", "ISFIN", "CLEBI",
    "DESPC", "DOAS", "DOHOL", "ECZYT", "EFOR", "ENJSA", "ERBOS",
    "FROTO", "GARAN", "GSDHO", "GUBRF", "HALKBNK", "INFO", "ISCTR",
    "KCHOL", "KONYA", "MAVI", "METRO", "NTHOL", "NTMAS", "Pars row
}
# Additional well-known BIST stocks
BIST_SYMBOLS.update({
    "KENT", "LOGO", "MIHAS", "ODAS", "SARKY", "SEKUR", "SILVR", "SNT",
    "TEKN", "TKFEN", "TMPRO", "TUPRS", "ULKER", "UNYEO", "VERTU",
    "YEOTK", "YYAPI", "ZOREN", "AGHOL", "AKBNK", "AKCNS", "AKGRT",
    "AKSA", "AKSEN", "ALARK", "ALBRK", "ALKIM", "ALTNY", "ANTKY",
    "ARCLK", "ASELS", "AYGAZ", "BAGFS", "BASGZ", "BIMAS", "BORDR",
})

# Borsapy Ticker format uses .IS suffix for BIST stocks
BIST_SUFFIX = ".IS"


def is_bist_symbol(symbol: str) -> bool:
    """Check if a symbol is a BIST stock."""
    symbol = symbol.upper().strip()
    if symbol.endswith(BIST_SUFFIX):
        return True
    if symbol in BIST_SYMBOLS:
        return True
    return False


def to_bist_symbol(symbol: str) -> str:
    """Convert symbol to Borsapy format (adds .IS suffix if needed)."""
    symbol = symbol.upper().strip()
    if not symbol.endswith(BIST_SUFFIX):
        return symbol + BIST_SUFFIX
    return symbol


class BistService:
    """Service for fetching BIST (Borsa Istanbul) stock data using borsapy."""

    def __init__(self):
        self._cache: dict = {}
        self._cache_ttl = 300  # 5 minutes

    def _is_cache_valid(self, key: str) -> bool:
        from datetime import datetime
        if key not in self._cache:
            return False
        cached_time = self._cache[key]["timestamp"]
        return (datetime.now() - cached_time).total_seconds() < self._cache_ttl

    async def get_current_price(self, symbol: str) -> dict:
        """Get current price for a BIST stock."""
        cache_key = f"bist_{symbol}_current"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]

        try:
            from borsapy import Ticker
            bist_symbol = to_bist_symbol(symbol)
            ticker = Ticker(bist_symbol)

            info = ticker.info
            price = info.get("price", 0) or info.get("last_price", 0)
            prev_close = info.get("previous_close", 0) or price
            change = price - prev_close if price and prev_close else 0
            change_pct = (change / prev_close * 100) if prev_close and price else 0

            data = {
                "symbol": symbol.upper(),
                "current_price": float(price) if price else 0,
                "change": float(change) if change else 0,
                "change_percent": float(change_pct) if change_pct else 0,
                "volume": int(info.get("volume", 0) or 0),
                "currency": "TL",
                "timestamp": info.get("timestamp", ""),
            }

            from datetime import datetime
            self._cache[cache_key] = {"data": data, "timestamp": datetime.now()}
            return data

        except Exception as e:
            logger.error(f"BIST price error for {symbol}: {e}")
            return {
                "symbol": symbol.upper(),
                "current_price": 0,
                "change": 0,
                "change_percent": 0,
                "volume": 0,
                "currency": "TL",
                "timestamp": "",
            }

    async def get_historical_prices(self, symbol: str, period: str = "3mo") -> list[dict]:
        """Get historical OHLCV data for a BIST stock."""
        cache_key = f"bist_{symbol}_{period}"
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key]["data"]

        try:
            from borsapy import Ticker
            bist_symbol = to_bist_symbol(symbol)
            ticker = Ticker(bist_symbol)

            # period mapping for borsapy
            period_map = {"1d": "1D", "1w": "1W", "1mo": "1M", "3mo": "3M", "1y": "1Y", "5y": "5Y"}
            bp_period = period_map.get(period, "3M")

            hist = ticker.history(period=bp_period)

            prices = []
            if hasattr(hist, "iterrows"):
                for date, row in hist.iterrows():
                    prices.append({
                        "symbol": symbol.upper(),
                        "date": date.isoformat() if hasattr(date, "isoformat") else str(date),
                        "open": float(row.get("Open", 0) or row.get("open", 0)),
                        "high": float(row.get("High", 0) or row.get("high", 0)),
                        "low": float(row.get("Low", 0) or row.get("low", 0)),
                        "close": float(row.get("Close", 0) or row.get("close", 0)),
                        "volume": int(row.get("Volume", 0) or row.get("volume", 0)),
                    })
            elif isinstance(hist, list):
                prices = hist

            from datetime import datetime
            self._cache[cache_key] = {"data": prices, "timestamp": datetime.now()}
            return prices

        except Exception as e:
            logger.error(f"BIST history error for {symbol}: {e}")
            return []

    async def get_info(self, symbol: str) -> dict:
        """Get stock info for a BIST stock."""
        try:
            from borsapy import Ticker
            bist_symbol = to_bist_symbol(symbol)
            ticker = Ticker(bist_symbol)
            info = ticker.info
            return {
                "symbol": symbol.upper(),
                "name": info.get("company_name", info.get("name", symbol)),
                "exchange": "BIST",
                "currency": "TL",
                "sector": info.get("sector", ""),
                "market_cap": info.get("market_cap", 0),
                "pe_ratio": info.get("pe_ratio", info.get("trailing_pe", None)),
            }
        except Exception as e:
            logger.error(f"BIST info error for {symbol}: {e}")
            return {"symbol": symbol.upper(), "exchange": "BIST", "currency": "TL"}


bist_service = BistService()
```

- [ ] **Step 2: Test the BIST service (manual)**

Start the backend and test:
```bash
curl http://localhost:8000/api/stocks/THYAO?exchange=BIST
```
Expected: JSON with THYAO price in TL

- [ ] **Step 3: Commit**

```bash
git add backend/app/services/bist_service.py
git commit -m "feat: add BistService using borsapy for BIST stock data

- Borsapy Ticker wrapper for Turkish stocks
- .IS suffix handling for Borsapy format
- Cache with proper total_seconds() TTL
- get_current_price, get_historical_prices, get_info methods
- Currency always TL for BIST stocks

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 4: Integrate BIST service into price_service

**Files:**
- Modify: `backend/app/services/price_service.py`

- [ ] **Step 1: Read the current price_service.py**

Focus on `get_current_price` and `get_historical_prices` methods.

- [ ] **Step 2: Add BIST detection to get_current_price**

At the start of `get_current_price`, add BIST detection:

```python
# Check if this is a BIST symbol
from .bist_service import bist_service, is_bist_symbol

async def get_current_price(self, symbol: str, exchange: str = "") -> dict:
    # Route BIST symbols to borsapy
    if is_bist_symbol(symbol) or exchange.upper() == "BIST":
        return await bist_service.get_current_price(symbol)

    # ... rest of existing code ...
```

- [ ] **Step 3: Add BIST detection to get_historical_prices**

At the start of `get_historical_prices`:

```python
async def get_historical_prices(
    self,
    symbol: str,
    exchange: str = "",
    period: str = "3mo"
) -> list[dict]:
    # Route BIST symbols to borsapy
    if is_bist_symbol(symbol) or exchange.upper() == "BIST":
        return await bist_service.get_historical_prices(symbol, period)

    # ... rest of existing code ...
```

- [ ] **Step 4: Add currency field to existing price response**

In the existing `get_current_price` (non-BIST path), add `currency` field:
```python
"currency": "USD",  # yfinance returns USD by default
```

And change the return type comment if needed.

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/price_service.py
git commit -m "feat: route BIST symbols to BistService in price_service

- Detect BIST symbols via is_bist_symbol() or exchange=BIST
- BIST stocks served by borsapy (bist_service)
- Global stocks continue via yfinance
- Add currency field to price responses (TL for BIST, USD for others)

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

## Phase 2: Frontend — Terminal Theme Setup

### Task 5: Setup Bloomberg Terminal CSS variables and theme

**Files:**
- Modify: `frontend/tailwind.config.js`
- Modify: `frontend/src/index.css`

- [ ] **Step 1: Update tailwind.config.js**

Replace the content of `tailwind.config.js` with:

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        // Bloomberg Terminal palette
        'terminal-bg': '#000000',
        'terminal-surface': '#111111',
        'terminal-border': '#1e1e1e',
        'terminal-green': '#00FF00',
        'terminal-green-dim': '#00cc00',
        'terminal-red': '#FF3333',
        'terminal-amber': '#FFAA00',
        'terminal-text': '#e0e0e0',
        'terminal-muted': '#555555',
        'terminal-secondary': '#888888',
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'SF Mono', 'Consolas', 'monospace'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      borderRadius: {
        none: '0px',
      },
      spacing: {
        '0.5': '2px',
        '1': '4px',
        '2': '8px',
        '3': '12px',
        '4': '16px',
        '5': '20px',
        '6': '24px',
      },
    },
  },
  plugins: [],
}
```

- [ ] **Step 2: Update index.css**

Add Bloomberg Terminal CSS variables to `frontend/src/index.css`. Add at the very top:

```css
:root {
  /* Bloomberg Terminal Theme */
  --bg-primary: #000000;
  --bg-secondary: #0a0a0a;
  --bg-card: #111111;
  --border-color: #1e1e1e;
  --text-primary: #e0e0e0;
  --text-secondary: #888888;
  --text-muted: #555555;
  --accent: #00FF00;
  --accent-dim: #00cc00;
  --positive: #00FF00;
  --negative: #FF3333;
  --neutral: #FFAA00;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  background-color: var(--bg-primary);
  color: var(--text-primary);
  font-family: 'Inter', system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
}

/* Monospace numbers for prices */
.price, .value, [data-price] {
  font-family: 'JetBrains Mono', 'SF Mono', 'Consolas', monospace;
  font-variant-numeric: tabular-nums;
}

/* Terminal green text */
.text-terminal-green { color: #00FF00; }
.text-terminal-red { color: #FF3333; }
.text-terminal-amber { color: #FFAA00; }

/* Card base */
.card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 0px;
}

/* Signal chips */
.signal-buy { background: #00FF00; color: #000; font-weight: 700; }
.signal-sell { background: #FF3333; color: #fff; font-weight: 700; }
.signal-wait { background: #FFAA00; color: #000; font-weight: 700; }

/* Skeleton loading */
@keyframes skeleton-pulse {
  0%, 100% { opacity: 0.3; }
  50% { opacity: 0.6; }
}
.skeleton {
  background: #1e1e1e;
  animation: skeleton-pulse 1.5s ease-in-out infinite;
}

/* Custom scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #000; }
::-webkit-scrollbar-thumb { background: #1e1e1e; }
::-webkit-scrollbar-thumb:hover { background: #2e2e2e; }
```

- [ ] **Step 3: Commit**

```bash
git add frontend/tailwind.config.js frontend/src/index.css
git commit -m "style: add Bloomberg Terminal theme CSS variables

- Pure black (#000000) background
- Terminal green (#00FF00) accent
- Zero border-radius (sharp terminal aesthetic)
- Monospace font for prices (JetBrains Mono)
- Custom skeleton loading animation
- Terminal-style scrollbar

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

## Phase 3: Frontend — Components

### Task 6: Restyle Navigation component

**Files:**
- Modify: `frontend/src/components/Navigation.tsx`

- [ ] **Step 1: Read the current Navigation.tsx**

- [ ] **Step 2: Rewrite with Bloomberg Terminal style**

Replace the entire content of `Navigation.tsx`:

```tsx
import { Link, useLocation } from 'react-router-dom'

const navItems = [
  { path: '/', label: 'ANA SAYFA' },
  { path: '/exchanges', label: 'BORSALAR' },
  { path: '/portfolio', label: 'PORTFÖY' },
  { path: '/alerts', label: 'ALARMLAR' },
]

export default function Navigation() {
  const location = useLocation()

  return (
    <nav style={{ background: '#000', borderBottom: '1px solid #1e1e1e', height: '48px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: '100%', padding: '0 16px' }}>
        {/* Logo */}
        <Link to="/" style={{
          textDecoration: 'none',
          color: '#00FF00',
          fontSize: '14px',
          fontFamily: 'JetBrains Mono, monospace',
          fontWeight: 700,
          letterSpacing: '0.05em'
        }}>
          STOCK//TERMINAL
        </Link>

        {/* Nav Links */}
        <div style={{ display: 'flex', gap: '0' }}>
          {navItems.map(item => (
            <Link
              key={item.path}
              to={item.path}
              style={{
                textDecoration: 'none',
                padding: '0 16px',
                height: '48px',
                display: 'flex',
                alignItems: 'center',
                fontSize: '11px',
                fontFamily: 'JetBrains Mono, monospace',
                fontWeight: 600,
                letterSpacing: '0.08em',
                color: location.pathname === item.path ? '#00FF00' : '#555555',
                borderBottom: location.pathname === item.path ? '2px solid #00FF00' : '2px solid transparent',
                transition: 'none',
              }}
            >
              {item.label}
            </Link>
          ))}
        </div>

        {/* Right side - connection status */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '10px', color: '#555555', fontFamily: 'JetBrains Mono, monospace' }}>
          <div style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#00FF00' }} />
          LIVE
        </div>
      </div>
    </nav>
  )
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/components/Navigation.tsx
git commit -m "style: restyle Navigation as Bloomberg terminal bar

- Pure black bg, terminal green logo text
- ALL CAPS nav labels in monospace
- Active tab: green text + green bottom border
- Connection status indicator (green dot + LIVE text)

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 7: Create reusable UI components

**Files:**
- Create: `frontend/src/components/SkeletonCard.tsx`
- Create: `frontend/src/components/TerminalCard.tsx`

- [ ] **Step 1: Create TerminalCard component**

Create `frontend/src/components/TerminalCard.tsx`:

```tsx
interface TerminalCardProps {
  children: React.ReactNode
  style?: React.CSSProperties
  onHover?: boolean
}

export default function TerminalCard({ children, style, onHover = true }: TerminalCardProps) {
  return (
    <div
      style={{
        background: '#111111',
        border: '1px solid #1e1e1e',
        borderRadius: '0px',
        padding: '16px',
        ...style,
      }}
      onMouseEnter={onHover ? (e) => {
        (e.currentTarget as HTMLElement).style.borderLeftColor = '#00FF00'
        ;(e.currentTarget as HTMLElement).style.borderLeftWidth = '2px'
      } : undefined}
      onMouseLeave={onHover ? (e) => {
        ;(e.currentTarget as HTMLElement).style.borderLeftColor = '#1e1e1e'
        ;(e.currentTarget as HTMLElement).style.borderLeftWidth = '1px'
      } : undefined}
    >
      {children}
    </div>
  )
}
```

- [ ] **Step 2: Create SkeletonCard component**

Create `frontend/src/components/SkeletonCard.tsx`:

```tsx
interface SkeletonCardProps {
  height?: number
  lines?: number
}

export default function SkeletonCard({ height = 120, lines = 3 }: SkeletonCardProps) {
  return (
    <div
      className="skeleton"
      style={{
        height: `${height}px`,
        borderRadius: '0px',
        padding: '16px',
        display: 'flex',
        flexDirection: 'column',
        gap: '8px',
      }}
    >
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          style={{
            height: i === 0 ? '20px' : '14px',
            width: i === 0 ? '40%' : `${70 + Math.random() * 30}%`,
            background: '#1e1e1e',
            borderRadius: '0px',
          }}
        />
      ))}
    </div>
  )
}
```

- [ ] **Step 3: Create ErrorBanner component**

Create `frontend/src/components/ErrorBanner.tsx`:

```tsx
interface ErrorBannerProps {
  message: string
  onRetry?: () => void
}

export default function ErrorBanner({ message, onRetry }: ErrorBannerProps) {
  return (
    <div
      style={{
        background: '#111111',
        border: '1px solid #1e1e1e',
        borderLeft: '3px solid #FF3333',
        padding: '12px 16px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '16px',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <span style={{ color: '#FF3333', fontSize: '16px', fontWeight: 700 }}>✕</span>
        <span style={{ color: '#e0e0e0', fontSize: '13px' }}>{message}</span>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          style={{
            background: 'transparent',
            border: '1px solid #FF3333',
            color: '#FF3333',
            padding: '6px 12px',
            fontSize: '11px',
            fontFamily: 'JetBrains Mono, monospace',
            cursor: 'pointer',
            borderRadius: '0px',
          }}
        >
          TEKRAR DENE
        </button>
      )}
    </div>
  )
}
```

- [ ] **Step 4: Commit**

```bash
git add frontend/src/components/TerminalCard.tsx frontend/src/components/SkeletonCard.tsx frontend/src/components/ErrorBanner.tsx
git commit -m "feat: add reusable Bloomberg-style UI components

- TerminalCard: #111 bg, #1e1e1e border, green left border on hover
- SkeletonCard: animated skeleton loading placeholder
- ErrorBanner: red left border with retry button

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

## Phase 4: Frontend — Pages

### Task 8: Redesign Dashboard page

**Files:**
- Modify: `frontend/src/pages/Dashboard.tsx`

- [ ] **Step 1: Read the current Dashboard.tsx**

- [ ] **Step 2: Rewrite Dashboard with Bloomberg Terminal layout**

Replace the entire content of `Dashboard.tsx`:

```tsx
import { useState } from 'react'
import { Link } from 'react-router-dom'
import TerminalCard from '../components/TerminalCard'
import { usePortfolio } from '../hooks/usePortfolio'

const POPULAR_BIST = [
  { symbol: 'THYAO', name: 'Türk Hava Yolları' },
  { symbol: 'EREGL', name: 'Ereğli Demir' },
  { symbol: 'ASELS', name: 'Aselsan' },
  { symbol: 'KCHOL', name: 'Koç Holding' },
  { symbol: 'SAHOL', name: 'Sabancı Holding' },
  { symbol: 'TUPRS', name: 'Tüpraş' },
  { symbol: 'GARAN', name: 'Garanti BBVA' },
  { symbol: 'ISCTR', name: 'İş Bankası' },
]

const POPULAR_GLOBAL = [
  { symbol: 'AAPL', name: 'Apple Inc.' },
  { symbol: 'TSLA', name: 'Tesla Inc.' },
  { symbol: 'NVDA', name: 'NVIDIA Corp.' },
  { symbol: 'MSFT', name: 'Microsoft Corp.' },
]

export default function Dashboard() {
  const [symbol, setSymbol] = useState('')
  const { portfolio } = usePortfolio()

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    if (symbol.trim()) {
      window.location.href = `/stock/${symbol.trim().toUpperCase()}`
    }
  }

  return (
    <div style={{ padding: '0' }}>
      {/* Search Bar - Full Width */}
      <div style={{ background: '#000', borderBottom: '1px solid #1e1e1e', padding: '16px 0' }}>
        <form onSubmit={handleSearch} style={{ display: 'flex', gap: '0', maxWidth: '900px', margin: '0 auto', padding: '0 16px' }}>
          <input
            type="text"
            value={symbol}
            onChange={e => setSymbol(e.target.value.toUpperCase())}
            placeholder="Hisse sembolu ara... (örn: THYAO, AAPL)"
            style={{
              flex: 1,
              background: '#111111',
              border: '1px solid #1e1e1e',
              borderRight: 'none',
              color: '#e0e0e0',
              padding: '10px 14px',
              fontSize: '14px',
              fontFamily: 'JetBrains Mono, monospace',
              outline: 'none',
              borderRadius: '0px',
            }}
            onFocus={e => e.target.style.borderColor = '#00FF00'}
            onBlur={e => e.target.style.borderColor = '#1e1e1e'}
          />
          <button
            type="submit"
            style={{
              background: '#00FF00',
              color: '#000',
              border: 'none',
              padding: '10px 24px',
              fontSize: '12px',
              fontFamily: 'JetBrains Mono, monospace',
              fontWeight: 700,
              cursor: 'pointer',
              letterSpacing: '0.1em',
              borderRadius: '0px',
            }}
          >
            ARA [ENTER]
          </button>
        </form>
      </div>

      <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '16px' }}>
        {/* Quick Stats Row */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '8px', marginBottom: '16px' }}>
          <Link to="/exchanges" style={{ textDecoration: 'none' }}>
            <TerminalCard>
              <div style={{ fontSize: '10px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.1em', marginBottom: '8px' }}>VERİ KAYNAKLARI</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <span style={{ fontSize: '28px', fontWeight: 700, color: '#00FF00', fontFamily: 'JetBrains Mono, monospace' }}>19</span>
                <div>
                  <div style={{ fontSize: '13px', color: '#e0e0e0', fontWeight: 600 }}>Borsa</div>
                  <div style={{ fontSize: '11px', color: '#555555' }}>BIST + Global</div>
                </div>
              </div>
            </TerminalCard>
          </Link>

          <Link to="/portfolio" style={{ textDecoration: 'none' }}>
            <TerminalCard>
              <div style={{ fontSize: '10px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.1em', marginBottom: '8px' }}>PORTFÖYÜM</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <span style={{ fontSize: '28px', fontWeight: 700, color: '#00FF00', fontFamily: 'JetBrains Mono, monospace' }}>
                  {portfolio ? `₺${portfolio.total_value.toLocaleString('tr-TR', { minimumFractionDigits: 0 })}` : '—'}
                </span>
                {portfolio && (
                  <span style={{ fontSize: '12px', color: portfolio.total_profit_loss >= 0 ? '#00FF00' : '#FF3333', fontFamily: 'JetBrains Mono, monospace' }}>
                    {portfolio.total_profit_loss >= 0 ? '+' : ''}{portfolio.total_profit_loss_percent.toFixed(1)}%
                  </span>
                )}
              </div>
              <div style={{ fontSize: '11px', color: '#555555', marginTop: '4px' }}>{portfolio ? 'Toplam değer' : 'Henüz portföy yok'}</div>
            </TerminalCard>
          </Link>

          <Link to="/alerts" style={{ textDecoration: 'none' }}>
            <TerminalCard>
              <div style={{ fontSize: '10px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.1em', marginBottom: '8px' }}>ALARMLAR</div>
              <div style={{ fontSize: '11px', color: '#888888' }}>Fiyat alarmları oluştur</div>
            </TerminalCard>
          </Link>
        </div>

        {/* Popular BIST Stocks */}
        <div style={{ marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <div style={{ width: '3px', height: '14px', background: '#00FF00' }} />
            <span style={{ fontSize: '11px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.1em' }}>BORSADA İSTANBUL — POPÜLER HİSSELER</span>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '8px' }}>
            {POPULAR_BIST.map(stock => (
              <Link key={stock.symbol} to={`/stock/${stock.symbol}?exchange=BIST`} style={{ textDecoration: 'none' }}>
                <TerminalCard style={{ padding: '12px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <div>
                      <div style={{ fontSize: '14px', fontWeight: 700, color: '#00FF00', fontFamily: 'JetBrains Mono, monospace' }}>{stock.symbol}</div>
                      <div style={{ fontSize: '10px', color: '#555555', marginTop: '2px' }}>{stock.name}</div>
                    </div>
                    <span style={{ fontSize: '12px', color: '#888888' }}>→</span>
                  </div>
                </TerminalCard>
              </Link>
            ))}
          </div>
        </div>

        {/* Popular Global Stocks */}
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
            <div style={{ width: '3px', height: '14px', background: '#2196F3' }} />
            <span style={{ fontSize: '11px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.1em' }}>Global Piyasalar — POPÜLER HİSSELER</span>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '8px' }}>
            {POPULAR_GLOBAL.map(stock => (
              <Link key={stock.symbol} to={`/stock/${stock.symbol}`} style={{ textDecoration: 'none' }}>
                <TerminalCard style={{ padding: '12px' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <div>
                      <div style={{ fontSize: '14px', fontWeight: 700, color: '#2196F3', fontFamily: 'JetBrains Mono, monospace' }}>{stock.symbol}</div>
                      <div style={{ fontSize: '10px', color: '#555555', marginTop: '2px' }}>{stock.name}</div>
                    </div>
                    <span style={{ fontSize: '12px', color: '#888888' }}>→</span>
                  </div>
                </TerminalCard>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/Dashboard.tsx
git commit -m "feat: complete Dashboard redesign — Bloomberg Terminal style

- Full-width terminal search bar with monospace font
- 3-column compact stat cards with green accent
- BIST popular stocks grid (4 columns, green symbol text)
- Global stocks grid (4 columns, blue symbol text)
- ALL CAPS labels, zero border-radius, dense layout

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 9: Redesign StockDetail page

**Files:**
- Modify: `frontend/src/pages/StockDetail.tsx`

This is the most complex page. Key changes:
- Bloomberg-style header with symbol + price
- Verdict banner (full-width, colored left border)
- Price levels (4-column compact)
- Signals as compact chips
- Sidebar with predictions + portfolio
- New tab bar styling

- [ ] **Step 1: Read the current StockDetail.tsx fully**

Focus on the structure — it has tabs: overview, patterns, ai, flow, shareholders.

- [ ] **Step 2: Rewrite StockDetail with Bloomberg Terminal layout**

This is a large rewrite. Key sections:

**Header section** — symbol, name, exchange badge, large price:
```tsx
<div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid #1e1e1e', paddingBottom: '16px', marginBottom: '16px' }}>
  <div>
    <div style={{ fontSize: '28px', fontWeight: 700, color: '#e0e0e0', fontFamily: 'JetBrains Mono, monospace' }}>
      {analysis.symbol}
    </div>
    <div style={{ fontSize: '11px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', marginTop: '4px' }}>
      {analysis.exchange === 'BIST' ? 'BORSADA İSTANBUL' : analysis.exchange} • {currency}
    </div>
  </div>
  <div style={{ textAlign: 'right' }}>
    <div style={{ fontSize: '32px', fontWeight: 700, color: analysis.change_percent >= 0 ? '#00FF00' : '#FF3333', fontFamily: 'JetBrains Mono, monospace' }}>
      {formatPrice(analysis.current_price, currency)}
    </div>
    <div style={{ fontSize: '14px', color: analysis.change_percent >= 0 ? '#00FF00' : '#FF3333', fontFamily: 'JetBrains Mono, monospace', marginTop: '4px' }}>
      {analysis.change_percent >= 0 ? '+' : ''}{analysis.change_percent.toFixed(2)}%
    </div>
  </div>
</div>
```

**Price levels (4 columns)** — compact, colored values:
```tsx
<div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1px', background: '#1e1e1e', border: '1px solid #1e1e1e', marginBottom: '16px' }}>
  {[
    { label: 'DESTEK', value: analysis.price_levels.support, color: '#00FF00' },
    { label: 'DİRENÇ', value: analysis.price_levels.resistance, color: '#FF3333' },
    { label: 'STOP-LOSS', value: analysis.price_levels.stop_loss, color: '#FF3333' },
    { label: 'HEDEF', value: analysis.price_levels.target, color: '#00FF00' },
  ].map(item => (
    <div key={item.label} style={{ background: '#111111', padding: '12px', textAlign: 'center' }}>
      <div style={{ fontSize: '10px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.05em' }}>{item.label}</div>
      <div style={{ fontSize: '16px', fontWeight: 700, color: item.color, fontFamily: 'JetBrains Mono, monospace', marginTop: '4px' }}>
        {formatPrice(item.value, currency)}
      </div>
    </div>
  ))}
</div>
```

**Verdict banner** — colored left border, large action text:
```tsx
const verdictColors: Record<string, { bg: string; border: string; text: string }> = {
  'ALIM_DUSUN': { bg: '#0a1a0a', border: '#00FF00', text: '#00FF00' },
  'SAT': { bg: '#1a0a0a', border: '#FF3333', text: '#FF3333' },
  'TUT': { bg: '#1a1a0a', border: '#FFAA00', text: '#FFAA00' },
  'UZAK_DUR': { bg: '#1a0a0a', border: '#FF3333', text: '#888888' },
  'BEKLE': { bg: '#1a1a0a', border: '#FFAA00', text: '#FFAA00' },
}
const v = verdictColors[analysis.verdict.action] || verdictColors['BEKLE']
```

**Signal chips** — compact inline chips:
```tsx
<div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginBottom: '16px' }}>
  {analysis.signals.signals.map((sig, i) => (
    <div
      key={i}
      className={
        sig.signal === 'AL' ? 'signal-buy' :
        sig.signal === 'SAT' ? 'signal-sell' : 'signal-wait'
      }
      style={{
        padding: '4px 8px',
        fontSize: '11px',
        fontFamily: 'JetBrains Mono, monospace',
        fontWeight: 700,
        borderRadius: '0px',
        display: 'inline-block',
      }}
    >
      {sig.indicator}: {sig.signal}
    </div>
  ))}
</div>
```

**New tab bar styling** — monospace, uppercase, green active:
```tsx
<div style={{ display: 'flex', borderBottom: '1px solid #1e1e1e', marginBottom: '16px' }}>
  {tabs.map(tab => (
    <button
      key={tab.id}
      onClick={() => setActiveTab(tab.id)}
      style={{
        padding: '10px 16px',
        background: 'transparent',
        border: 'none',
        borderBottom: activeTab === tab.id ? '2px solid #00FF00' : '2px solid transparent',
        color: activeTab === tab.id ? '#00FF00' : '#555555',
        fontSize: '11px',
        fontFamily: 'JetBrains Mono, monospace',
        fontWeight: 600,
        letterSpacing: '0.08em',
        cursor: 'pointer',
      }}
    >
      {tab.label}
    </button>
  ))}
</div>
```

**Sidebar** — compact predictions:
```tsx
<div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
  <TerminalCard>
    <div style={{ fontSize: '10px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.1em', marginBottom: '12px' }}>ML TAHMİNLERİ</div>
    {(['5_day', '10_day', '30_day'] as const).map(horizon => {
      const pred = analysis.predictions[horizon]
      return (
        <div key={horizon} style={{ display: 'flex', justifyContent: 'space-between', padding: '8px 0', borderBottom: '1px solid #1e1e1e' }}>
          <span style={{ fontSize: '12px', color: '#888888' }}>
            {horizon === '5_day' ? '5 GÜN' : horizon === '10_day' ? '10 GÜN' : '30 GÜN'}
          </span>
          <span style={{ fontSize: '12px', fontWeight: 700, color: pred.change_percent >= 0 ? '#00FF00' : '#FF3333', fontFamily: 'JetBrains Mono, monospace' }}>
            {pred.change_percent >= 0 ? '+' : ''}{pred.change_percent.toFixed(1)}%
          </span>
        </div>
      )
    })}
  </TerminalCard>
</div>
```

**Helper function for price formatting with currency:**
```tsx
const formatPrice = (price: number, curr: string) => {
  if (curr === 'TL') return `₺${price.toFixed(2)}`
  return `$${price.toFixed(2)}`
}
```

**Currency detection:**
```tsx
const currency = analysis.exchange === 'BIST' ? 'TL' : 'USD'
// Update throughout the component wherever prices are shown
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/StockDetail.tsx
git commit -m "feat: complete StockDetail redesign — Bloomberg Terminal style

- Large monospace price display with colored change
- 4-column compact price levels (support/resistance/stop/target)
- Signal chips with terminal color coding (green/red/amber)
- Verdict banner with colored left border
- Monospace uppercase tab navigation
- ML predictions sidebar in compact table format
- Currency-aware price formatting (TL for BIST, USD for global)

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 10: Update API base URL and currency handling

**Files:**
- Modify: `frontend/src/services/api.ts`

- [ ] **Step 1: Update api.ts proxy configuration**

The vite proxy is already configured to forward `/api` to `localhost:8000`. No changes needed to api.ts itself. However, ensure the axios baseURL is correct.

Verify `baseURL: '/api'` in `api.ts` — it should already be correct. The Vite proxy in `vite.config.ts` handles the forwarding.

- [ ] **Step 2: Add currency formatting utility**

Create `frontend/src/utils/formatters.ts`:

```ts
export function formatPrice(price: number, currency: 'TL' | 'USD'): string {
  if (currency === 'TL') {
    return `₺${price.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
  }
  return `$${price.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export function formatChange(change: number, currency: 'TL' | 'USD'): string {
  const prefix = change >= 0 ? '+' : ''
  if (currency === 'TL') {
    return `${prefix}₺${change.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
  }
  return `${prefix}$${change.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export function formatPercent(percent: number): string {
  const prefix = percent >= 0 ? '+' : ''
  return `${prefix}${percent.toFixed(2)}%`
}

export function getCurrency(exchange: string): 'TL' | 'USD' {
  return exchange === 'BIST' || exchange === 'XIST' ? 'TL' : 'USD'
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/utils/formatters.ts
git commit -m "feat: add currency formatting utilities

- formatPrice: TL/USD with correct locale formatting
- formatChange: signed change with currency symbol
- formatPercent: signed percentage
- getCurrency: exchange to currency mapping (BIST=TL, others=USD)

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 11: Redesign Exchanges page

**Files:**
- Modify: `frontend/src/pages/Exchanges.tsx`

- [ ] **Step 1: Read the current Exchanges.tsx**

- [ ] **Step 2: Rewrite Exchanges with BIST highlighted**

```tsx
import { Link } from 'react-router-dom'
import TerminalCard from '../components/TerminalCard'

const exchanges = [
  { code: 'BIST', name: 'Borsa İstanbul', region: 'Türkiye', highlight: true },
  { code: 'NASDAQ', name: 'NASDAQ', region: 'ABD', highlight: false },
  { code: 'NYSE', name: 'New York Stock Exchange', region: 'ABD', highlight: false },
  { code: 'AMEX', name: 'American Stock Exchange', region: 'ABD', highlight: false },
  { code: 'LSE', name: 'London Stock Exchange', region: 'İngiltere', highlight: false },
  { code: 'EURONEXT', name: 'Euronext', region: 'Avrupa', highlight: false },
  { code: 'DAX', name: 'DAX Index', region: 'Almanya', highlight: false },
  { code: 'TSE', name: 'Tokyo Stock Exchange', region: 'Japonya', highlight: false },
  { code: 'HKEX', name: 'Hong Kong Exchange', region: 'Çin', highlight: false },
  { code: 'SSE', name: 'Shanghai Exchange', region: 'Çin', highlight: false },
  { code: 'NSE', name: 'National Stock Exchange', region: 'Hindistan', highlight: false },
  { code: 'KOSPI', name: 'Korea Exchange', region: 'Güney Kore', highlight: false },
]

export default function Exchanges() {
  return (
    <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '16px' }}>
      <div style={{ marginBottom: '24px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
          <div style={{ width: '3px', height: '14px', background: '#00FF00' }} />
          <span style={{ fontSize: '11px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.1em' }}>VERİ KAYNAKLARI</span>
        </div>
        <h1 style={{ fontSize: '20px', fontWeight: 700, color: '#e0e0e0' }}>Desteklenen Borsalar</h1>
        <p style={{ fontSize: '12px', color: '#555555', marginTop: '4px' }}>Toplam {exchanges.length} borsa destekleniyor</p>
      </div>

      {/* BIST Highlighted */}
      <div style={{ marginBottom: '24px' }}>
        <TerminalCard style={{ border: '1px solid #00FF00', padding: '20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                <span style={{ fontSize: '16px', fontWeight: 700, color: '#00FF00', fontFamily: 'JetBrains Mono, monospace' }}>BIST</span>
                <span style={{ fontSize: '10px', background: '#00FF00', color: '#000', padding: '2px 6px', fontFamily: 'JetBrains Mono, monospace', fontWeight: 700 }}>ÖNERİLEN</span>
              </div>
              <div style={{ fontSize: '14px', color: '#e0e0e0' }}>Borsa İstanbul</div>
              <div style={{ fontSize: '11px', color: '#555555', marginTop: '2px' }}>Türkiye • Borsapy veri kaynağı</div>
            </div>
            <Link
              to="/stock/THYAO?exchange=BIST"
              style={{
                background: '#00FF00',
                color: '#000',
                padding: '10px 20px',
                textDecoration: 'none',
                fontSize: '12px',
                fontFamily: 'JetBrains Mono, monospace',
                fontWeight: 700,
                borderRadius: '0px',
              }}
            >
              THYAO DENE →
            </Link>
          </div>
        </TerminalCard>
      </div>

      {/* Other Exchanges Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '8px' }}>
        {exchanges.filter(e => !e.highlight).map(ex => (
          <TerminalCard key={ex.code} style={{ padding: '14px' }}>
            <div style={{ fontSize: '14px', fontWeight: 700, color: '#e0e0e0', fontFamily: 'JetBrains Mono, monospace', marginBottom: '4px' }}>{ex.code}</div>
            <div style={{ fontSize: '12px', color: '#888888', marginBottom: '2px' }}>{ex.name}</div>
            <div style={{ fontSize: '10px', color: '#555555' }}>{ex.region}</div>
          </TerminalCard>
        ))}
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/pages/Exchanges.tsx
git commit -m "feat: redesign Exchanges page — BIST highlighted

- BIST card prominent with green border and "ÖNERİLEN" badge
- BIST card has direct CTA to try THYAO
- Other exchanges in 4-column grid
- ALL CAPS section labels, terminal styling

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

### Task 12: Refresh Portfolio and Alerts pages

**Files:**
- Modify: `frontend/src/pages/Portfolio.tsx`
- Modify: `frontend/src/pages/Alerts.tsx`

- [ ] **Step 1: Read both files**

- [ ] **Step 2: Apply terminal styling to Portfolio.tsx**

Key changes:
- Table with monospace font for numbers
- Green/red coloring for P/L
- TerminalCard wrapper around sections
- Header with ALL CAPS labels

```tsx
// At top of Portfolio page:
import TerminalCard from '../components/TerminalCard'

// Summary section:
<TerminalCard style={{ marginBottom: '16px' }}>
  <div style={{ fontSize: '10px', color: '#555555', fontFamily: 'JetBrains Mono, monospace', letterSpacing: '0.1em', marginBottom: '12px' }}>PORTFÖY ÖZETİ</div>
  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' }}>
    <div>
      <div style={{ fontSize: '11px', color: '#555555' }}>Toplam Değer</div>
      <div style={{ fontSize: '20px', fontWeight: 700, color: '#00FF00', fontFamily: 'JetBrains Mono, monospace' }}>₺{portfolio.total_value.toLocaleString('tr-TR')}</div>
    </div>
    <div>
      <div style={{ fontSize: '11px', color: '#555555' }}>Toplam Kar/Zarar</div>
      <div style={{ fontSize: '20px', fontWeight: 700, color: portfolio.total_profit_loss >= 0 ? '#00FF00' : '#FF3333', fontFamily: 'JetBrains Mono, monospace' }}>
        {portfolio.total_profit_loss >= 0 ? '+' : ''}₺{portfolio.total_profit_loss.toLocaleString('tr-TR')}
      </div>
    </div>
    <div>
      <div style={{ fontSize: '11px', color: '#555555' }}>Değişim</div>
      <div style={{ fontSize: '20px', fontWeight: 700, color: portfolio.total_profit_loss_percent >= 0 ? '#00FF00' : '#FF3333', fontFamily: 'JetBrains Mono, monospace' }}>
        {portfolio.total_profit_loss_percent >= 0 ? '+' : ''}{portfolio.total_profit_loss_percent.toFixed(2)}%
      </div>
    </div>
  </div>
</TerminalCard>
```

- [ ] **Step 3: Apply terminal styling to Alerts.tsx**

Key changes:
- Monospace font throughout
- Green/red status indicators
- Compact list layout

- [ ] **Step 4: Commit**

```bash
git add frontend/src/pages/Portfolio.tsx frontend/src/pages/Alerts.tsx
git commit -m "style: refresh Portfolio and Alerts pages — terminal styling

- Portfolio: monospace numbers, green/red P/L coloring
- Alerts: compact list with status indicators
- ALL CAPS labels, TerminalCard wrappers

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

## Phase 5: Polish & Testing

### Task 13: End-to-end testing

- [ ] **Step 1: Start backend**

```bash
cd C:/Users/Berke/Desktop/stock-forecaster/backend
"C:/Program Files/Python312/python.exe" -m uvicorn app.main:app --reload --port 8000
```

- [ ] **Step 2: Start frontend**

```bash
cd C:/Users/Berke/Desktop/stock-forecaster/frontend
npm run dev
```

- [ ] **Step 3: Test BIST data**

Open http://localhost:3000
- Search for THYAO → should show BIST price in TL (₺)
- Should NOT show $0.00 or 0% anymore

- [ ] **Step 4: Test global stock**

Search for AAPL → should show USD price ($)

- [ ] **Step 5: Test Portfolio**

Go to Portfolio → add a holding → should show P/L in TL

- [ ] **Step 6: Test Exchanges page**

Go to Exchanges → BIST should be highlighted at top

### Task 14: Final commit

- [ ] **Commit all remaining changes**

```bash
git add -A
git commit -m "feat: complete Bloomberg Terminal redesign — phase 5

Stock Forecaster fully redesigned with Bloomberg Terminal aesthetic:
- BIST support via borsapy (THYAO, EREGL, ASELS, etc.)
- yfinance for global stocks
- Cache bug fixed in price_service
- Terminal green (#00FF00) on pure black (#000000)
- Monospace numbers, zero border-radius, data-dense layout
- Currency-aware pricing (TL for BIST, USD for global)
- Loading skeletons, error banners, hover states

Co-Authored-By: Claude <noreply@anthropic.com>"
```

---

## Self-Review Checklist

- [ ] **Spec coverage:** All sections of the design spec have corresponding tasks
- [ ] **Placeholder scan:** No TBD/TODO in implementation steps
- [ ] **Type consistency:** `formatPrice()`, `getCurrency()`, `TerminalCard` used consistently across all pages
- [ ] **BIST routing:** `is_bist_symbol()` used in both `get_current_price` and `get_historical_prices`
- [ ] **Cache fix:** `.total_seconds()` used (not `.seconds`)
- [ ] **Currency field:** Added to all price responses
