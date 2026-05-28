---
name: "Corporate Data Analyzer"
version: "2.0.0"
description: "Zaawansowana analiza danych korporacyjnych: CSV/Excel/JSON, KPI dashboards, trend analysis, forecasting, anomaly detection"
tags:
  - data-analysis
  - corporate
  - kpi
  - dashboard
  - amazon
---

# Corporate Data Analyzer

## Kiedy używać
- Analiza danych operacyjnych (throughput, defect rate, cycle time)
- KPI tracking i dashboard creation
- Trend analysis i forecasting
- Anomaly detection w danych produkcyjnych
- Weekly/Monthly Business Review (WBR/MBR) data preparation
- Six Sigma / Lean data analysis

## Instrukcje

### 1. Data Ingestion & Cleaning
- Wczytaj dane: CSV, Excel, JSON, SQL query results
- Identyfikuj: brakujące wartości, outliers, duplikaty, inconsistencies
- Data types: automatyczna detekcja i konwersja
- Normalizacja: standaryzuj formaty dat, walut, jednostek
- Encoding: automatyczna detekcja (UTF-8, Latin-1, CP1250 dla polskich danych)
- Large files: chunked reading dla plików >100MB (pd.read_csv z chunksize)

### 2. Exploratory Data Analysis (EDA)
- Statystyki opisowe: mean, median, std, percentyle (P50, P90, P99)
- Rozkłady: histogram, box plot, violin plot per zmienna
- Korelacje: macierz korelacji, scatter plots
- Segmentacja: grupowanie po wymiarach (region, team, product)
- Time series: trend, sezonowość, cykliczność
- Missing data patterns: MCAR, MAR, MNAR — wybierz strategię imputacji
- Cardinality check: ile unikalnych wartości per kolumna (high cardinality = potential grouping needed)

### 3. KPI Dashboard Creation
- Definiuj KPIs: target vs actual, trend, YoY/MoM/WoW comparison
- Traffic light system: green (on target), yellow (at risk), red (off target)
- Sparklines: mini-wykresy inline w tabelach
- Drill-down: od high-level summary do szczegółów
- Format: Markdown tables, HTML dashboards, lub Excel
- Thresholds: green = ≤target, yellow = target+10%, red = >target+10% (konfigurowalne)

### 4. Advanced Analytics
- Forecasting: moving average, exponential smoothing, linear regression
- Anomaly detection: Z-score (>3σ), IQR method (1.5×IQR), isolation forest
- Pareto analysis: 80/20 rule — które 20% przyczyn powoduje 80% problemów
- Cohort analysis: jak zachowują się grupy w czasie
- Funnel analysis: conversion rates per step
- Decomposition: trend + sezonowość + residual (STL decomposition)
- Control charts: X-bar, R-chart, p-chart dla SPC (Statistical Process Control)

### 5. Amazon-Specific Patterns
- Working Backwards: start from customer, trace metrics back
- DMAIC (Define, Measure, Analyze, Improve, Control)
- Andon metrics: real-time operational health
- WBR format: narrative + data tables + action items
- Bar Raiser metrics: quality gates per process
- Input vs Output metrics: focus on controllable inputs that drive outputs
- Flywheel metrics: identify reinforcing loops in business model

### 6. Visualization Best Practices
- Choose right chart: bar (comparison), line (trend), scatter (correlation), pie (composition max 5 slices)
- Color: max 5-7 colors, colorblind-safe palette (viridis, cividis)
- Labels: always label axes, include units
- Context: always show target/benchmark line
- Annotation: highlight key events on timeline
- Data-ink ratio: maximize data, minimize chartjunk (Tufte principle)
- Small multiples: zamiast jednego skomplikowanego wykresu, wiele prostych

### 7. Output Formats
- Markdown: tabele z emoji statusami, inline sparklines (text-based)
- HTML: interactive dashboards z Chart.js lub Plotly
- Excel: formatted workbook z conditional formatting i pivot tables
- PDF: print-ready reports z matplotlib/seaborn
- Slack/Teams: formatted messages z key metrics

## Przykłady
```python
import pandas as pd
import matplotlib.pyplot as plt

# KPI Dashboard
df = pd.read_csv('operations.csv')
kpis = {
    'Throughput': {'actual': df['units'].sum(), 'target': 10000, 'unit': 'units/day'},
    'Defect Rate': {'actual': df['defects'].mean(), 'target': 0.02, 'unit': '%'},
    'Cycle Time': {'actual': df['cycle_time'].median(), 'target': 24, 'unit': 'hours'},
}
for name, kpi in kpis.items():
    status = '🟢' if kpi['actual'] <= kpi['target'] else '🔴'
    print(f"{status} {name}: {kpi['actual']:.2f} {kpi['unit']} (target: {kpi['target']})")
```

```python
# Anomaly Detection
from scipy import stats
z_scores = stats.zscore(df['metric'])
anomalies = df[abs(z_scores) > 3]
print(f"Found {len(anomalies)} anomalies out of {len(df)} records")
```

```python
# Pareto Analysis
defects = df.groupby('cause')['count'].sum().sort_values(ascending=False)
defects_pct = defects.cumsum() / defects.sum() * 100
pareto_causes = defects_pct[defects_pct <= 80].index.tolist()
print(f"Top causes (80% of defects): {pareto_causes}")
```

## Anty-wzorce
- Prezentowanie danych bez kontekstu (brak target/benchmark)
- Zbyt wiele metryk na jednym dashboardzie (max 5-7 KPIs)
- Correlation ≠ causation — nie wyciągaj wniosków przyczynowych z korelacji
- Ignorowanie sezonowości w trend analysis
- Pie charts z >5 kategoriami (użyj bar chart)
- Brak action items — dane bez rekomendacji są bezużyteczne
- Średnia bez mediany — mean jest wrażliwa na outliers, zawsze podawaj obie
- Brak confidence intervals — point estimate bez uncertainty jest misleading
- Ignorowanie sample size — małe próbki = duża niepewność
