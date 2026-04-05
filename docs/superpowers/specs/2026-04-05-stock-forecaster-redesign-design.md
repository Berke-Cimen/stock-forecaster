# Stock Forecaster Redesign — Design Document

**Date:** 2026-04-05
**Status:** Approved
**Style:** Bloomberg Terminal — Ultra Professional, Data-Dense, Classic Black

---

## 1. Concept & Vision

A professional-grade stock forecasting dashboard inspired by the Bloomberg Terminal — ultra-dense, information-rich, and functionally brutalist. Every pixel earns its place. The interface feels like a trading floor tool: fast, confident, and authoritative. No decorative elements — only data.

---

## 2. Design Language

### Aesthetic Direction
Bloomberg Terminal / Professional Trading Terminal. Dark, data-dense, high-contrast, monospace numbers, green-on-black classic terminal aesthetic.

### Color Palette
| Role | Color | Hex |
|---|---|---|
| Background (primary) | Pure Black | `#000000` |
| Background (secondary) | Near Black | `#0a0a0a` |
| Background (card) | Dark Surface | `#111111` |
| Border/Divider | Subtle Dark | `#1e1e1e` |
| Text (primary) | Off-White | `#e0e0e0` |
| Text (secondary) | Medium Grey | `#888888` |
| Text (muted) | Dark Grey | `#555555` |
| Accent (primary) | Terminal Green | `#00FF00` |
| Accent (dim) | Dark Green | `#00cc00` |
| Buy Signal | Terminal Green | `#00FF00` |
| Sell Signal | Terminal Red | `#FF3333` |
| Neutral/Wait | Amber | `#FFAA00` |
| Positive Change | Terminal Green | `#00FF00` |
| Negative Change | Terminal Red | `#FF3333` |

### Typography
- **Numbers/Prices:** `JetBrains Mono` or `SF Mono` — monospace, for alignment and terminal feel
- **Labels/Headings:** `Inter` or system sans-serif — clean, professional
- **Font sizes:** Compact — 11px labels, 13px body, 15px subheadings, 20px+ for key prices
- **Letter spacing:** Slightly expanded on labels (+0.02em) for readability

### Spatial System
- **Grid:** 12-column fluid, tight gutters (8-12px)
- **Card padding:** 12px (compact mode) / 16px (normal)
- **Spacing between sections:** 8px (very tight, Bloomberg-style)
- **Border radius:** 0px (sharp corners — terminal aesthetic)
- **Borders:** 1px solid #1e1e1e on all cards

### Motion Philosophy
- **Minimal animation** — data apps should feel instant, not animated
- Hover states: instant color shift (no transition), or at most 100ms
- Loading: skeleton with subtle pulse (opacity 0.3→0.7), not spinners
- No page transitions — single-page app feel, instant tab switches

### Visual Assets
- **Icons:** Minimal, text-based or simple geometric shapes (no emoji)
- **Charts:** TradingView-style lightweight-charts or ECharts, minimal chrome
- **Decorative elements:** None — every element is functional

---

## 3. Layout & Structure

### Page Architecture
Single-page dashboard with tabs. No sidebar navigation — top bar only.

```
┌─────────────────────────────────────────────────────────────────┐
│ HEADER: Logo | [BIST] [DÜNYA] tabs | Search Bar | TL/USD       │
├─────────────────────────────────────────────────────────────────┤
│ TABS: Genel Bakış | Sinyaller | AI Analiz | Portföy | Alarmlar│
├──────────────────────────────────┬──────────────────────────────┤
│                                  │                              │
│  MAIN PANEL (2/3 width)         │  SIDE PANEL (1/3 width)    │
│                                  │                              │
│  • Price Header (symbol, price)  │  • ML Predictions           │
│  • Verdict Banner (full width)   │  • Portfolio Summary        │
│  • Price Levels (4 columns)      │  • Active Alerts            │
│  • Chart (60% of main panel)    │  • Recent News              │
│  • Signals Grid (compact)        │                              │
│  • Indicators (compact table)   │                              │
│                                  │                              │
├──────────────────────────────────┴──────────────────────────────┤
│ FOOTER: Last updated timestamp | Data source | Connection status│
└─────────────────────────────────────────────────────────────────┘
```

### Responsive Strategy
- **Desktop (>1200px):** Full 2-column layout
- **Tablet (768-1200px):** Stack side panel below main panel
- **Mobile (<768px):** Single column, collapsible sections

### Dashboard Page (Home)
- Quick search bar (full width at top)
- 3 stat cards: BIST sayısı, Portföy değeri, Aktif alarmlar
- Popüler BIST hisseleri listesi (THYAO, EREGL, ASELS, KCHOL, SAHOL, EREGL, TUPRS, ISCTR)
- Her hisse kartı: sembol, fiyat, değişim%, en son sinyal

### Stock Detail Page
- Full Bloomberg-style layout as above
- 5 tabs: Genel Bakış, Paternler, AI Analiz, Fon Akışı, Ortaklık

### Portfolio Page
- Top: Toplam değer, toplam kar/zarar, günlük değişim
- Holdings table: sembol, adet, alış, güncel, kar/zarar, %
- Add holding form (minimal)

### Exchanges Page
- BIST (Borsa İstanbul) section — highlighted
- Other global exchanges grid
- Each exchange card: name, symbol count, popular stocks

---

## 4. Features & Interactions

### Search
- Symbol input with exchange prefix (e.g., "THYAO" or "AAPL" for auto-detect)
- BIST stocks have `.IS` suffix internally but shown without
- Search suggestions as user types (debounced 300ms)
- Recent searches stored in localStorage

### Real-Time Data
- WebSocket connection for live price updates (backend already has this)
- Price changes flash briefly (100ms green/red background) then settle
- Connection status indicator in footer (green dot = connected, red = disconnected)
- Auto-reconnect on connection loss

### Data Loading States
- **Skeleton loading** — grey bars pulsing where content will appear
- Never show spinners — skeletons only
- Error states: red banner with error message and retry button
- Empty states: "Bu hisse için veri bulunamadı" + suggestion to try different exchange

### Currency Display
- **BIST stocks (exchange=BIST or Turkish symbols):** Show in ₺ (TL)
- **Global stocks:** Show in $ (USD)
- No currency toggle — automatic based on exchange

### Signals Display
- Compact chip-style: [AL] [SAT] [BEKLE] with color coding
- Signal strength shown as bar (1-5 bars)
- Color: green=#00FF00, red=#FF3333, amber=#FFAA00

### Portfolio
- Add holding: symbol + quantity + avg purchase price (in TL)
- Auto-fetch current price from API
- P/L calculated in TL
- Color-coded P/L: green positive, red negative

### Alerts
- Create: symbol + condition (above/below) + target price
- Active alerts list with toggle to enable/disable
- Triggered alerts highlighted in red/green

---

## 5. Component Inventory

### Header Bar
- **Default:** Black bg (#000), logo left, nav center, search right
- **States:** Search focused (green border on input)
- Height: 48px

### Stat Card
- **Default:** #111 bg, 1px #1e1e border, no radius, 12px padding
- **Hover:** #00FF00 left border (2px), instant
- **Content:** Icon (text), label, value, sub-value

### Price Display
- **Large price:** 32px monospace, #00FF00 (green) or #FF3333 (red) based on direction
- **Change:** 16px, colored, with arrow (↑/↓)
- **Currency:** Small (13px) after price

### Verdict Banner
- **Full width bar** above the chart
- **BUY:** #00FF00 left border, green text, dark bg
- **SELL:** #FF3333 left border, red text, dark bg
- **HOLD/WAIT:** #FFAA00 left border, amber text
- Height: ~64px with padding

### Signal Chip
- **Size:** Compact (auto width, 28px height)
- **AL:** #00FF00 bg, black text, bold
- **SAT:** #FF3333 bg, white text, bold
- **BEKLE:** #FFAA00 bg, black text, bold

### Price Level Box
- **Size:** Equal 4 columns, 48px height
- **Label:** 11px grey uppercase
- **Value:** 16px monospace, colored (green for support/target, red for resistance/stop)

### Chart
- **Type:** Candlestick (main) + Line (secondary)
- **Library:** lightweight-charts (TradingView)
- **Style:** Black bg, green/red candles, minimal grid lines (#1e1e1e)
- **Height:** 300-400px on stock detail

### Indicator Table
- **Layout:** 2-column compact table
- **Rows:** indicator name (left, grey) | value (right, monospace, colored)
- **RSI row:** colored based on overbought/oversold

### Sidebar Card
- Same card style as main (#111 bg, #1e1e border, 0 radius)
- **Sections within:** separated by subtle dividers (#1e1e1e)

### Loading Skeleton
- **Color:** #1e1e1e base, pulsing to #2a2a2a
- **Shape:** matches the content it replaces (bars for text, rectangles for cards)

### Error Banner
- **Style:** Red (#FF3333) left border, red text on #111 bg
- **Content:** Error icon (✕ text), message, "Tekrar Dene" button

---

## 6. Technical Approach

### Frontend Stack
- **Framework:** React 18 + TypeScript + Vite (existing)
- **Styling:** TailwindCSS + custom CSS variables for theming
- **Charts:** lightweight-charts (TradingView) for candlestick/line charts
- **State:** Zustand (existing) — no changes needed
- **HTTP:** Axios (existing) — no changes needed

### Data Architecture
```
Frontend (React)
    │
    ├── Proxy: /api → localhost:8000 (vite proxy)
    │
Backend (FastAPI)
    │
    ├── BIST Stocks → borsapy (new dependency)
    │   Symbol format: THYAO, EREGL, ASELS (no .IS in input)
    │   Output: TL prices
    │
    └── Global Stocks → yfinance (existing)
        Symbol format: AAPL, TSLA (auto-detected)
        Output: USD prices
```

### Backend Changes
1. Install `borsapy` package
2. Create new `BistPriceService` in backend
3. Modify `price_service.py` to route BIST symbols to borsapy, others to yfinance
4. Symbol detection: known BIST symbols (THYAO, EREGL, ASELS, etc.) or `.IS` suffix → Borsapy
5. Fix cache bug in `price_service.py` — `_is_cache_valid` uses `timedelta.seconds` incorrectly

### BIST Symbol List (initial)
Turkish stocks to support: THYAO, EREGL, ASELS, KCHOL, SAHOL, TUPRS, ISCTR, TKBNK, GARAN, AKBNK, HALKB, YKBNK, ENKAI, ENJSA, CLEBI, MAVI, BEYAZ, FROTO, TOASO, ASELS, RONESANS, GUBRF, SODA, CIMSA, TRKCM, KMRDY, PGSUS, TUYAP

### Currency Handling
- Backend adds `currency` field to all price responses: `"TL"` or `"USD"`
- Frontend formats price with ₺ or $ based on this field
- No user toggle needed

### Performance Improvements
1. **Fix cache bug** — `_is_cache_valid` should use `(datetime.now() - cached_time).total_seconds() < self._cache_ttl`
2. **Parallel API calls** — use `asyncio.gather` for independent fetches
3. **Reduce polling** — change 5-minute refresh to 1-minute for active stock view
4. **Add request deduplication** — prevent duplicate in-flight requests

### API Response Format (unchanged — backend compatibility)
All existing API endpoints remain the same. Only `current_price` response gains a `currency` field.

---

## 7. File Changes

### Backend
| File | Change |
|---|---|
| `requirements.txt` | Add `borsapy` |
| `app/services/price_service.py` | Fix cache bug, add BIST routing |
| `app/services/bist_service.py` | **NEW** — Borsapy wrapper |
| `.env` | No changes needed |

### Frontend
| File | Change |
|---|---|
| `src/App.tsx` | No changes |
| `src/components/Navigation.tsx` | Restyle: black bg, terminal green text |
| `src/components/PriceChart.tsx` | Enhance with lightweight-charts |
| `src/components/CandlestickChart.tsx` | Enhance with terminal styling |
| `src/pages/Dashboard.tsx` | Complete redesign |
| `src/pages/StockDetail.tsx` | Complete redesign |
| `src/pages/Portfolio.tsx` | Complete redesign |
| `src/pages/Exchanges.tsx` | Add BIST section, highlight it |
| `src/pages/Alerts.tsx` | Refresh styling |
| `src/index.css` | Add Bloomberg CSS variables |
| `tailwind.config.js` | Add terminal color palette |

---

## 8. Implementation Priority

1. **Phase 1:** Backend — borsapy integration + cache fix (enables BIST data)
2. **Phase 2:** Frontend core — CSS variables, typography, terminal theme
3. **Phase 3:** Frontend pages — Dashboard redesign
4. **Phase 4:** Frontend pages — StockDetail redesign
5. **Phase 5:** Polish — loading skeletons, error states, responsive
