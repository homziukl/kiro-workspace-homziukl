---
name: "Metrics Deck Builder"
version: "1.0.0"
description: "Amazon-style metrics deck creation: consistent layout, 6-week trailing data, YoY comparisons, andon cord indicators, and exception-based narrative"
tags:
  - amazon
  - metrics-deck
  - 6-week-trailing
  - yoy
  - andon-cord
  - exception-narrative
  - business-review
---

# Metrics Deck Builder

## Kiedy używać
Aktywuj ten skill gdy:
- Budujesz metrics deck do WBR, MBR lub QBR
- Projektujesz consistent layout dla tygodniowego raportowania metryk
- Implementujesz 6-week trailing data views i YoY comparisons
- Konfigurujesz andon cord indicators i alerting thresholds
- Piszesz exception-based narrative do metrics review
- Rozróżniasz input metrics od output metrics w deck layout

## Instrukcje

### Deck Layout Principles
1. Consistency: identical layout every week — reader knows exactly where to find each metric
2. One metric per row: metric name, actual, plan, WoW delta, YoY delta, 6-week trend, status
3. Grouping: organize by category — Safety, Quality, Productivity, Cost, People, Customer
4. Order: Safety first, then Quality, then Productivity — priorities reflected in order
5. Color coding: Green (≥plan), Yellow (within tolerance), Red (miss) — consistent thresholds
6. No chart junk: clean, minimal formatting — data speaks, not decoration
7. Print-friendly: deck must be readable in black & white (use symbols alongside colors)

### 6-Week Trailing Data
1. Purpose: show trend, not just snapshot — one week is noise, six weeks is signal
2. Format: sparkline or mini-table showing last 6 weeks of data per metric
3. Trend detection: is metric improving, stable, or degrading? Visual trend indicator
4. Seasonality: compare to same 6-week period last year for seasonal context
5. Moving average: 4-week moving average smooths noise, reveals true trend
6. Inflection points: mark when significant changes occurred (process change, new hire cohort)
7. Statistical context: show mean and ±1σ band — helps distinguish signal from noise

### YoY Comparisons
1. Same week comparison: Week 12 this year vs Week 12 last year
2. Seasonal adjustment: account for holidays, peak timing, calendar shifts
3. Volume normalization: compare rates (per unit, per hour) not absolutes when volume differs
4. Context notes: "YoY unfavorable due to network expansion (+3 new FCs)" — explain structural changes
5. Multi-year: for mature metrics, show 2-3 year trend for strategic perspective
6. Growth metrics: show both absolute and rate — revenue up 20% but margin down 2pp tells a story

### Andon Cord Indicators
1. Definition: andon cord = metric that has deviated significantly from expected performance
2. Threshold: >2 standard deviations from plan, or >10% miss on critical metric
3. Visual: bright red indicator, impossible to miss — this demands immediate attention
4. Escalation: andon cord metric requires same-day investigation and 24-hour update
5. Categories: Safety andon (any recordable incident), Quality andon (DPMO >2x target), Customer andon (CSAT <threshold)
6. Resolution tracking: andon stays active until metric returns to acceptable range
7. False alarms: if andon triggers frequently on noise, adjust threshold — but err on side of sensitivity

### Exception-Based Narrative
1. Principle: don't narrate every metric — only exceptions (misses, significant changes, risks)
2. Miss narrative: what missed, by how much, why (root cause), what we're doing about it
3. Hit narrative: only for significant outperformance — what mechanism drove it, is it sustainable?
4. Risk narrative: emerging risks that haven't hit metrics yet but could
5. Action item narrative: status of open corrective actions, new actions from this week
6. Length: 1-2 paragraphs per exception — concise, data-driven, action-oriented
7. No "green narrative": if metric is on plan, no narrative needed — silence = good news

### Input vs Output Metric Distinction in Deck
1. Visual separation: clearly label metrics as INPUT or OUTPUT in the deck
2. Input metrics first: show what you're controlling before showing results
3. Causal linking: draw connection between input changes and output impact
4. Actionability: input metric misses get immediate action plans
5. Output metric misses: trace back to which input(s) drove the miss
6. Counter-metrics: show primary metric alongside its counter-metric
7. Examples:
   - INPUT: Training Hours/Associate, Safety Observations/Week, Contacts Per Order
   - OUTPUT: UPH, DPMO, TRIR, CSAT, Revenue, Attrition Rate

## Przykłady

### Metrics deck row format
```
## Weekly Metrics — Week 12 | [Site Name]

SAFETY (Output → Input)
| Metric          | Actual | Plan | WoW Δ  | YoY Δ  | 6-Wk Trend      | Status |
|-----------------|--------|------|--------|--------|------------------|--------|
| TRIR (O)        | 4.2    | 4.0  | +0.3   | -0.9   | ▁▂▂▃▃▄ ↑        | ⚠️ YLW |
| DART (O)        | 2.1    | 2.0  | +0.2   | -0.7   | ▂▂▂▂▂▃ →        | ⚠️ YLW |
| Safety Obs (I)  | 124    | 100  | +14    | +39    | ▃▃▄▄▅▅ ↑        | ✅ GRN |
| Near Misses (I) | 47     | 40   | +9     | +15    | ▂▃▃▃▄▅ ↑        | ✅ GRN |

(I) = Input metric, (O) = Output metric

QUALITY
| Metric          | Actual | Plan  | WoW Δ  | YoY Δ  | 6-Wk Trend      | Status |
|-----------------|--------|-------|--------|--------|------------------|--------|
| DPMO (O)        | 1,450  | 1,200 | +170   | -350   | ▂▂▃▃▄▅ ↑        | 🔴 RED |
| Pick Acc% (I)   | 99.82  | 99.85 | -0.03  | +0.02  | ▅▅▅▄▄▃ ↓        | ⚠️ YLW |
| Pack Acc% (I)   | 99.91  | 99.90 | -0.02  | +0.01  | ▅▅▅▅▅▅ →        | ✅ GRN |
```

### Exception narrative
```
DPMO ANDON — 1,450 vs 1,200 plan (+20.8%, 🔴)

DPMO missed plan for the third consecutive week, trending upward from
1,280 (W10) to 1,450 (W12). Root cause: bin consolidation in Week 10
created 340 multi-ASIN bins without updated scan verification, driving
a 38% increase in wrong-item defects at Pick. Corrective action:
mandatory scan-to-confirm for multi-ASIN bins deployed Wednesday
(AI-2024-W12-Q01, owner: J. Smith). Early data shows 22% defect
reduction at pilot stations. Full rollout expected by Friday.
Counter-metric check: Pick UPH stable at 145 (no productivity impact
from additional scan step).

Expected timeline to return to plan: Week 14 (2 weeks).
```

## Anty-wzorce

1. **Inconsistent layout**: changing deck format every week — fix: lock layout, change only content
2. **Snapshot without trend**: showing only current week — fix: always include 6-week trailing
3. **No andon cord**: all metrics look the same regardless of severity — fix: visual escalation indicators
4. **Narrating green metrics**: writing about metrics that are on plan — fix: exception-based only
5. **Missing YoY context**: comparing to plan only — fix: YoY shows structural progress
6. **Input/output confusion**: mixing controllable and result metrics — fix: clearly label and separate
7. **Chart overload**: complex charts instead of clean tables — fix: tables for WBR, charts for deep-dives
8. **No counter-metrics**: showing speed without quality — fix: always pair primary with counter-metric
