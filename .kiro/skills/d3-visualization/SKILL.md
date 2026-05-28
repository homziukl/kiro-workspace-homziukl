---
name: "D3.js Visualization"
version: "1.0.0"
description: "Create D3.js charts and interactive data visualizations"
tags:
  - visualization
  - d3
  - charts
  - data
---

# D3.js Visualization

## Kiedy używać
- Tworzenie interaktywnych wykresów (bar, line, scatter, pie)
- Wizualizacja złożonych danych (tree, network, geographic)
- Custom visualizations nie dostępne w Chart.js/Recharts
- Dashboard z wieloma powiązanymi wykresami

## Instrukcje
1. Podstawy: select → data → enter → append → attr/style
2. Skale: `d3.scaleLinear()`, `d3.scaleBand()`, `d3.scaleTime()`
3. Osie: `d3.axisBottom()`, `d3.axisLeft()`
4. Transitions: `selection.transition().duration(500)`
5. Layouts: `d3.treemap()`, `d3.pack()`, `d3.force()`
6. Responsive: viewBox + preserveAspectRatio na SVG

## Przykłady
```javascript
const svg = d3.select('#chart').append('svg')
  .attr('viewBox', '0 0 800 400');
const x = d3.scaleBand().domain(data.map(d => d.name)).range([0, 800]);
const y = d3.scaleLinear().domain([0, d3.max(data, d => d.value)]).range([400, 0]);
svg.selectAll('rect').data(data).enter().append('rect')
  .attr('x', d => x(d.name)).attr('y', d => y(d.value))
  .attr('width', x.bandwidth()).attr('height', d => 400 - y(d.value));
```

## Anty-wzorce
- Używanie D3 do prostych wykresów (Chart.js/Recharts wystarczy)
- Brak responsive design (fixed width/height)
- Manipulacja DOM bez data binding
