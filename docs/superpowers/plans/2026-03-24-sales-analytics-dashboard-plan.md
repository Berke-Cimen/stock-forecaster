# Sales Analytics Dashboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Production-ready Sales Analytics Dashboard with React frontend, Node.js/Express backend, Socket.io real-time updates, comprehensive charts, and GitHub-ready CI/CD.

**Architecture:** Full-stack monorepo with separate backend (Node.js/Express) and frontend (React/Vite) containers. Real-time WebSocket communication via Socket.io. Simulated data layer for realistic demo data.

**Tech Stack:** React 18, Vite, TailwindCSS, Tremor, Recharts, Socket.io Client, Express.js, Socket.io, TypeScript, Zod, Docker, Nginx

---

## File Structure

```
sales-analytics-dashboard/
├── backend/
│   ├── src/
│   │   ├── routes/dashboard.ts
│   │   ├── routes/reports.ts
│   │   ├── routes/settings.ts
│   │   ├── services/dataGenerator.ts
│   │   ├── services/aggregator.ts
│   │   ├── stream/socketHandler.ts
│   │   ├── middleware/errorHandler.ts
│   │   ├── middleware/validator.ts
│   │   ├── types/index.ts
│   │   └── app.ts
│   ├── package.json
│   ├── tsconfig.json
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── dashboard/
│   │   │   │   ├── KPICard.tsx
│   │   │   │   ├── RevenueChart.tsx
│   │   │   │   ├── CandlestickChart.tsx
│   │   │   │   ├── CategoryFunnel.tsx
│   │   │   │   ├── RegionalHeatmap.tsx
│   │   │   │   ├── ProfitGauge.tsx
│   │   │   │   ├── BudgetComparisonChart.tsx
│   │   │   │   ├── CashFlowChart.tsx
│   │   │   │   └── OrdersTable.tsx
│   │   │   ├── layout/
│   │   │   │   ├── Header.tsx
│   │   │   │   ├── Sidebar.tsx
│   │   │   │   └── ThemeToggle.tsx
│   │   │   └── ui/
│   │   │       ├── Card.tsx
│   │   │       └── Button.tsx
│   │   ├── context/
│   │   │   └── ThemeContext.tsx
│   │   ├── hooks/
│   │   │   ├── useDashboard.ts
│   │   │   ├── useSocket.ts
│   │   │   ├── useTheme.ts
│   │   │   └── useSWRCustom.ts
│   │   ├── services/api.ts
│   │   ├── pages/Dashboard.tsx
│   │   ├── pages/Reports.tsx
│   │   ├── pages/Settings.tsx
│   │   ├── types/index.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── tsconfig.json
├── docker-compose.yml
├── .env.example
├── .gitignore
├── README.md
├── SPEC.md
└── .github/workflows/ci.yml
```

---

## Task 1: Project Scaffolding

**Files:**
- Create: `backend/package.json` (Express, Socket.io, TypeScript, Zod, cors, dotenv)
- Create: `backend/tsconfig.json`
- Create: `backend/.env.example`
- Create: `frontend/package.json` (React, Vite, TailwindCSS, Tremor, Recharts, Socket.io-client, SWR, React Router, React Context)
- Create: `frontend/vite.config.ts`
- Create: `frontend/tailwind.config.js`
- Create: `frontend/postcss.config.js`
- Create: `frontend/tsconfig.json`
- Create: `frontend/index.html`
- Create: `docker-compose.yml`
- Create: `.env.example`
- Create: `.gitignore`
- Create: `README.md`
- Create: `SPEC.md` (copy from design doc)
- Create: `.github/workflows/ci.yml`
- Create: `.github/workflows/docker.yml`

---

## Task 2: Backend Core Infrastructure

**Files:**
- Create: `backend/src/types/index.ts` (KPISummary, CandlestickData, CashFlowData, BudgetComparisonData, ChartDataPoint interfaces)
- Create: `backend/src/middleware/errorHandler.ts` (returns `{ error: string, details?: any }` format)
- Create: `backend/src/middleware/validator.ts` (Zod schemas for all request validation)
- Create: `backend/src/services/dataGenerator.ts` (generates realistic patterns: daily/weekly/monthly seasonality, seeded random variation, growth trends, regional variation)
- Create: `backend/src/services/aggregator.ts` (aggregates data by granularity: year/quarter/month/week/day)
- Create: `backend/src/stream/socketHandler.ts` (handles 3 events: `kpi-update` every 30s, `chart-update` every 60s, `realtime-order` on new orders)
- Create: `backend/src/app.ts`
- Modify: `backend/package.json` (add scripts: dev, build, start, test)
- Modify: `backend/tsconfig.json`

---

## Task 3: Backend API Routes

**Files:**
- Create: `backend/src/routes/dashboard.ts`
- Create: `backend/src/routes/reports.ts`
- Create: `backend/src/routes/settings.ts`
- Modify: `backend/src/app.ts` (register routes)

---

## Task 4: Frontend Core Setup

**Files:**
- Create: `frontend/src/types/index.ts`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/index.css`
- Create: `frontend/src/services/api.ts`

---

## Task 5: Frontend Custom Hooks

**Files:**
- Create: `frontend/src/hooks/useTheme.ts` (reads/writes theme preference from localStorage)
- Create: `frontend/src/hooks/useSocket.ts` (Socket.io client hook for real-time events: kpi-update, chart-update, realtime-order)
- Create: `frontend/src/hooks/useDashboard.ts` (SWR-based hook for dashboard data fetching with automatic revalidation)
- Create: `frontend/src/hooks/useSWRCustom.ts` (SWR configuration hook with polling interval, retry logic)

---

## Task 6: Frontend UI Components

**Files:**
- Create: `frontend/src/components/ui/Card.tsx`
- Create: `frontend/src/components/ui/Button.tsx`
- Create: `frontend/src/components/layout/Header.tsx`
- Create: `frontend/src/components/layout/Sidebar.tsx`
- Create: `frontend/src/components/layout/ThemeToggle.tsx`

---

## Task 7: Frontend Dashboard Components

**10 KPI Cards (KPICard.tsx renders dynamic metric):**
1. Total Revenue - with trend indicator
2. Total Orders - with comparison
3. Average Order Value - revenue/orders ratio
4. Conversion Rate - visitors to customers %
5. Cart Abandonment Rate - carts vs completed orders
6. Gross Margin - (revenue - COGS) / revenue %
7. Net Profit - revenue minus all expenses
8. Cash Flow - net cash movement
9. Budget Variance - actual vs planned %
10. Customer LTV - lifetime value per customer

**Chart Components:**
- Create: `frontend/src/components/dashboard/KPICard.tsx` (reusable, renders any KPI metric)
- Create: `frontend/src/components/dashboard/RevenueChart.tsx` (Line chart with Tremor/Recharts)
- Create: `frontend/src/components/dashboard/CandlestickChart.tsx` (OHLC visualization)
- Create: `frontend/src/components/dashboard/CategoryFunnel.tsx` (Funnel chart)
- Create: `frontend/src/components/dashboard/RegionalHeatmap.tsx` (Heatmap visualization)
- Create: `frontend/src/components/dashboard/ProfitGauge.tsx` (Gauge chart)
- Create: `frontend/src/components/dashboard/BudgetComparisonChart.tsx` (Waterfall chart)
- Create: `frontend/src/components/dashboard/CashFlowChart.tsx` (Waterfall - inflows/outflows/net)
- Create: `frontend/src/components/dashboard/OrdersTable.tsx` (sortable, paginated table with export)

---

## Task 8: Frontend Pages

**Dashboard Page:**
- Create: `frontend/src/pages/Dashboard.tsx` (main dashboard with time period selector, date range picker, KPI row, primary charts, secondary charts, data table)

**Reports Page:**
- Create: `frontend/src/pages/Reports.tsx` (detailed tables with export [CSV/Excel], filtering, sorting, pagination)
- Reports: Orders list, Customer analytics

**Settings Page:**
- Create: `frontend/src/pages/Settings.tsx` (theme preference [Dark/Light/Auto], notification preferences, data refresh interval slider)

**Navigation:**
- Modify: `frontend/src/App.tsx` (add React Router routes: /, /reports, /settings)

---

## Task 9: Docker & Infrastructure

**Files:**
- Create: `frontend/Dockerfile`
- Create: `backend/Dockerfile`
- Create: `frontend/nginx.conf`
- Modify: `docker-compose.yml`

---

## Task 10: GitHub Actions CI/CD

**Files:**
- Create: `.github/workflows/ci.yml`
- Create: `.github/workflows/docker.yml`

---

## Task 11: Final Integration & Testing

**Files:**
- Verify all endpoints work
- Verify Socket.io connection
- Verify frontend builds without errors
- Run end-to-end verification

---

## Execution Order

1. **Task 1:** Project Scaffolding (backend + frontend base files)
2. **Task 2:** Backend Core Infrastructure
3. **Task 3:** Backend API Routes
4. **Task 4:** Frontend Core Setup
5. **Task 5:** Frontend Custom Hooks
6. **Task 6:** Frontend UI Components
7. **Task 7:** Frontend Dashboard Components
8. **Task 8:** Frontend Pages
9. **Task 9:** Docker & Infrastructure
10. **Task 10:** GitHub Actions CI/CD
11. **Task 11:** Final Integration & Testing
