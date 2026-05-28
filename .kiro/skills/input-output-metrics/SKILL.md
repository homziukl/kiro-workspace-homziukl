---
name: "Input/Output Metrics"
version: "1.0.0"
description: "Input vs output metrics, metric trees, counter-metrics design, and DMAIC approach to metric management"
tags:
  - amazon
  - metrics
  - input-metrics
  - output-metrics
  - metric-trees
  - counter-metrics
  - dmaic
---

# Input/Output Metrics

## Kiedy używać
Aktywuj ten skill gdy:
- Definiujesz metryki dla nowego procesu, programu lub organizacji
- Budujesz metric tree (drzewo metryk) łączące input z output
- Projektujesz counter-metrics zapobiegające niezamierzonym konsekwencjom
- Stosujesz DMAIC do systematycznego zarządzania metrykami
- Analizujesz relacje przyczynowe między metrykami
- Przygotowujesz metrics framework do WBR, MBR lub OP1

## Instrukcje

### Input vs Output Metrics
1. Input metrics (leading, controllable): actions you take that influence outcomes
   - Examples: training hours per associate, safety observations per week, contacts per order
   - Characteristics: controllable, leading indicator, actionable, process-focused
   - Why important: you can directly influence inputs — they drive outputs
2. Output metrics (lagging, results): outcomes that result from inputs
   - Examples: revenue, customer satisfaction (CSAT), TRIR, attrition rate
   - Characteristics: lagging indicator, result of multiple inputs, harder to directly control
   - Why important: they measure what ultimately matters to customer/business
3. Relationship: inputs → process → outputs — manage inputs to drive desired outputs
4. Balance: track both — inputs tell you what to do, outputs tell you if it's working
5. Attribution: one output often has multiple inputs — understand the causal chain
6. Time lag: input changes take time to show in output — don't expect instant results

### Metric Trees
1. Start from output: what's the ultimate outcome you want to improve?
2. Decompose: what inputs drive this output? Break into components
3. Example tree: Revenue = Orders × Average Order Value
   - Orders = Traffic × Conversion Rate
   - Traffic = Organic + Paid + Direct
   - Conversion Rate = f(page load time, selection, price, reviews)
4. Depth: typically 3-4 levels deep — enough to find actionable inputs
5. Ownership: assign each leaf metric to a specific team/owner
6. Visualization: tree diagram or indented list — make relationships visible
7. Validation: test causal assumptions — does improving input X actually improve output Y?
8. Completeness: are there missing inputs? Use brainstorming and data analysis to find gaps

### Counter-Metrics
1. Purpose: prevent unintended consequences of optimizing a primary metric
2. Design principle: for every metric you optimize, identify what could go wrong
3. Examples:
   - Primary: Units Per Hour (UPH) → Counter: Defect Rate (quality)
   - Primary: Cost Per Unit (CPU) → Counter: Customer Satisfaction (CSAT)
   - Primary: Hiring Speed → Counter: Quality of Hire (90-day retention)
   - Primary: Pick Rate → Counter: Safety Incidents (TRIR)
4. Threshold: counter-metric must stay within acceptable range while optimizing primary
5. Alerting: set alerts when counter-metric degrades beyond threshold
6. WBR integration: always present primary and counter-metric together
7. Trade-off documentation: explicitly document acceptable trade-off ranges

### DMAIC for Metrics
1. Define: what metric are you managing? What's the problem? What's the goal?
   - Problem statement: "DPMO increased from 1,200 to 1,800 over 6 weeks"
   - Goal: "Return DPMO to ≤1,200 within 4 weeks"
   - Scope: which process, which site, which time period
2. Measure: establish baseline, collect data, validate measurement system
   - Current performance: mean, standard deviation, trend
   - Data quality: is measurement consistent? Any gaps?
   - Stratification: break down by shift, station, tenure, product type
3. Analyze: identify root causes using data
   - Pareto analysis: which defect types contribute most?
   - Correlation: which inputs correlate with the output change?
   - 5-Why: drill to root cause, not just symptoms
   - Fishbone diagram: categorize potential causes (People, Process, Equipment, Material)
4. Improve: implement solutions targeting root causes
   - Pilot: test solution on small scale first
   - Measure impact: did the metric improve?
   - Scale: roll out to full scope if pilot successful
   - Quick wins + structural changes: both matter
5. Control: sustain improvements
   - Control charts: monitor metric for stability
   - Standard work: document new process
   - Audits: regular checks for compliance
   - Training: ensure everyone knows the new process
   - Handoff: transition from project to BAU ownership

### Metric Hygiene
1. Definition: every metric needs a clear, unambiguous definition document
2. Calculation: formula, data source, refresh frequency, owner
3. Targets: how is the target set? Historical, benchmark, aspirational?
4. Review cadence: daily, weekly, monthly — match to metric volatility
5. Data quality: who validates data accuracy? What's the error rate?
6. Retirement: metrics that no longer drive decisions should be retired
7. Proliferation: resist adding metrics without removing — max 15-20 per WBR

## Przykłady

### Metric tree for FC operations
```
## Metric Tree — Outbound Operations

Cost Per Unit (CPU) ← OUTPUT
├── Labor Cost Per Unit
│   ├── Units Per Hour (UPH) ← INPUT
│   │   ├── Pick Rate
│   │   ├── Pack Rate
│   │   └── Ship Rate
│   ├── Hourly Rate (avg)
│   └── Overtime % ← INPUT
├── Defect Cost Per Unit
│   ├── DPMO ← INPUT
│   └── Cost Per Defect
└── Fixed Cost Per Unit
    ├── Facility Cost
    └── Equipment Cost / Volume

Counter-metrics:
- UPH ↔ DPMO (speed vs quality)
- UPH ↔ TRIR (speed vs safety)
- CPU ↔ CSAT (cost vs customer experience)
```

### DMAIC project charter
```
## DMAIC Project — Reduce Pack DPMO

DEFINE:
- Problem: Pack DPMO increased from 800 to 1,400 (+75%) over 8 weeks
- Goal: Reduce Pack DPMO to ≤900 within 6 weeks
- Scope: All Pack stations, Day and Night shifts
- Business impact: Current defect rate costs ~$45K/month in rework

MEASURE:
- Baseline: 1,400 DPMO (8-week average)
- Top defect types: Wrong item in box (42%), Wrong box size (28%),
  Missing item (18%), Damaged (12%)
- Data source: Quality Management System, validated weekly

ANALYZE:
- Pareto: Wrong item + Wrong box size = 70% of defects
- Root cause (Wrong item): Multi-ASIN totes without scan verification
- Root cause (Wrong box size): Outdated box selection guide

IMPROVE:
- Solution 1: Mandatory scan-to-confirm for multi-ASIN totes
- Solution 2: Updated box selection algorithm with visual guides
- Pilot: 6 stations for 2 weeks → DPMO dropped to 750

CONTROL:
- Control chart monitoring weekly
- Standard work updated, training completed
- Monthly audit of scan compliance and guide accuracy
```

## Anty-wzorce

1. **Output-only focus**: tracking only revenue/CSAT without input metrics — fix: build metric tree
2. **No counter-metrics**: optimizing speed without quality check — fix: pair every primary with counter
3. **Metric overload**: 50+ metrics in WBR — fix: max 15-20, retire unused metrics
4. **Undefined metrics**: "quality" without specific calculation — fix: metric definition document
5. **Vanity metrics**: tracking activity (emails sent) not impact (issues resolved) — fix: focus on outcomes
6. **Ignoring time lag**: expecting instant output change from input improvement — fix: understand lag
7. **Correlation as causation**: "X and Y moved together" — fix: validate causal mechanism
8. **DMAIC without Control**: improving then abandoning — fix: always complete Control phase
