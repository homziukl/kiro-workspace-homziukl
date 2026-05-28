---
name: "Dashboard Builder"
version: "1.0.0"
description: "Interactive dashboards with Chart.js, Recharts, ECharts, Plotly — layout, real-time updates, responsive design, KPI cards"
tags:
  - dashboard
  - charts
  - chartjs
  - recharts
  - echarts
  - plotly
  - data-visualization
  - kpi
---

# Dashboard Builder

## Kiedy używać
Aktywuj ten skill gdy:
- Building interactive dashboards with charts and KPI cards
- Choosing a charting library (Chart.js, Recharts, ECharts, Plotly)
- Designing dashboard layouts (grid, responsive, drag-and-drop)
- Implementing real-time data updates (WebSocket, polling, SSE)
- Creating KPI cards with trend indicators and sparklines
- Building filter/drill-down interactions between charts

## Instrukcje

### Library Selection
```
Chart.js:
  Best for: simple charts, small bundle (~60KB), Canvas-based
  Strengths: easy API, good defaults, plugin ecosystem
  Weakness: limited interactivity, no built-in drill-down

Recharts:
  Best for: React apps, declarative API, SVG-based
  Strengths: composable components, responsive, good TypeScript
  Weakness: performance with large datasets (>10K points)

ECharts:
  Best for: complex dashboards, large datasets, Canvas+SVG
  Strengths: 50+ chart types, animations, toolbox, themes
  Weakness: larger bundle (~400KB), imperative API

Plotly:
  Best for: scientific/analytical dashboards, 3D charts
  Strengths: statistical charts, export, Dash integration
  Weakness: largest bundle, complex API
```

### Dashboard Layout Patterns
```
Grid layout (CSS Grid or react-grid-layout):
  - 12-column grid, cards snap to grid
  - Responsive breakpoints: 1 col (mobile), 2 col (tablet), 3-4 col (desktop)
  - KPI cards: 1/4 width, charts: 1/2 or full width

KPI Card anatomy:
  ┌─────────────────────┐
  │ Label          ↑12% │  ← trend indicator (green/red arrow + %)
  │ 1,234              │  ← primary value (large, bold)
  │ ▁▂▃▅▇▅▃▂▁         │  ← sparkline (7-30 day trend)
  │ vs target: 1,200   │  ← comparison (target, prior period)
  └─────────────────────┘

Status colors:
  Green (#27ae60): on target or above
  Yellow (#f39c12): 5-15% below target
  Red (#e74c3c): >15% below target
```

### Real-Time Updates
```typescript
// SSE (Server-Sent Events) — simplest for dashboards
const source = new EventSource('/api/dashboard/stream');
source.onmessage = (event) => {
  const data = JSON.parse(event.data);
  setMetrics(prev => ({ ...prev, ...data }));
};

// Polling — fallback, configurable interval
useEffect(() => {
  const interval = setInterval(async () => {
    const data = await fetch('/api/dashboard/metrics').then(r => r.json());
    setMetrics(data);
  }, 30_000); // 30 seconds
  return () => clearInterval(interval);
}, []);
```

### Filter and Drill-Down
```
Global filters: date range, site/region, team — affect all charts
Local filters: per-chart filter (e.g., metric selector dropdown)
Drill-down: click bar → navigate to detail view or expand chart
Cross-filtering: click segment in one chart → filter other charts

Implementation: shared state (context/store) for global filters,
  each chart subscribes to relevant filter changes
```

## Przykłady

### Example: React + Recharts KPI dashboard
```tsx
function KPICard({ label, value, target, trend }: KPIProps) {
  const isPositive = trend >= 0;
  return (
    <div className="kpi-card">
      <span className="kpi-label">{label}</span>
      <span className="kpi-value">{value.toLocaleString()}</span>
      <span className={isPositive ? 'trend-up' : 'trend-down'}>
        {isPositive ? '↑' : '↓'} {Math.abs(trend)}%
      </span>
      <span className="kpi-target">Target: {target.toLocaleString()}</span>
    </div>
  );
}
```

## Anty-wzorce

1. **Too many charts on one page**: 6-8 max — cognitive overload reduces insight
2. **No loading states**: dashboards with slow queries need skeleton loaders
3. **Pie charts for comparison**: use bar charts — humans compare lengths better than angles
4. **Real-time for everything**: most business metrics don't need sub-second updates — 30s-5min is fine
5. **No responsive design**: dashboards must work on tablets (common in FC/warehouse)
6. **Ignoring color accessibility**: use patterns/shapes in addition to color for colorblind users
7. **No data freshness indicator**: always show "Last updated: X minutes ago"
