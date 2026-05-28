---
name: "FC Quality Metrics"
version: "1.0.0"
description: "DPMO calculation, defect rate analysis, Pareto charts, control charts, and quality improvement plans"
tags:
  - amazon
  - quality
  - dpmo
  - defect-rate
  - pareto
  - control-charts
  - fulfillment-center
---

# FC Quality Metrics

## Kiedy używać
Aktywuj ten skill gdy:
- Obliczasz i analizujesz DPMO (Defects Per Million Opportunities)
- Śledzisz defect rates per process path (Pick, Pack, Ship, Receive)
- Tworzysz Pareto charts do identyfikacji top defect categories
- Budujesz control charts do monitorowania process stability
- Projektujesz quality improvement plans
- Przygotowujesz quality review dla WBR lub MBR

## Instrukcje

### DPMO Calculation
1. DPMO = (Number of Defects / Number of Opportunities) × 1,000,000
2. Opportunity: each unit processed is one opportunity for defect
3. Defect types: mis-pick, mis-pack, mis-ship, damaged, wrong quantity, wrong item
4. Sigma level: DPMO → sigma conversion (e.g., 3.4 DPMO = 6σ, 6,210 DPMO = 4σ)
5. Target: world-class FC targets <1,000 DPMO (roughly 4.5σ)
6. Granularity: calculate DPMO per process path, per shift, per station — find the source
7. Trending: track weekly — single week spikes need investigation, sustained trends need action

### Defect Rate Analysis
1. Overall defect rate: total defects / total units processed × 100%
2. Process path breakdown: which step introduces most defects? Pick > Pack > Ship typically
3. Defect category: what type of defect? Wrong item > wrong quantity > damaged > missing
4. Shift analysis: day shift vs night shift — training, fatigue, supervision differences
5. Tenure correlation: new associates (<90 days) typically 2-3x higher defect rate
6. Equipment correlation: specific stations or equipment with higher defect rates
7. Volume correlation: does defect rate increase with volume? Capacity stress indicator

### Pareto Analysis
1. 80/20 rule: typically 20% of defect categories cause 80% of total defects
2. Data collection: minimum 2-4 weeks of data for meaningful Pareto
3. Categories: group defects by type, process path, root cause, station, shift
4. Cumulative %: show cumulative percentage line — identify the vital few
5. Action priority: focus improvement efforts on top 2-3 categories first
6. Re-Pareto: after improvement, re-analyze — new top categories emerge
7. Stratification: Pareto within Pareto — drill into top category for sub-causes

### Control Charts
1. X-bar chart: track process mean over time — detect shifts in average performance
2. R chart (Range): track process variability — detect changes in consistency
3. UCL/LCL: Upper/Lower Control Limits = mean ± 3σ — points outside = special cause
4. Rules for out-of-control: point beyond 3σ, 7 consecutive points on one side, trending
5. Common cause variation: inherent to process — reduce by process redesign
6. Special cause variation: assignable cause — investigate and eliminate
7. Baseline: establish control limits from stable period, then monitor
8. Recalculation: update limits after process changes — old limits no longer valid

### Quality Improvement Plans
1. Define: specific quality problem with measurable current state and target
2. Measure: collect data — DPMO, defect rate, Pareto, control charts
3. Analyze: root cause analysis — 5-Why, fishbone diagram, correlation analysis
4. Improve: implement countermeasures — pilot first, then scale
5. Control: sustain improvements — standard work, audits, control charts, training
6. Quick wins: error-proofing (poka-yoke), visual management, standard work updates
7. Structural: process redesign, automation, technology — longer timeline, bigger impact
8. Training: targeted training for top defect categories, especially for new associates

### Quality Reporting
1. Daily: defect count by type, DPMO by process path, top defect station
2. Weekly: WBR quality section — DPMO trend, Pareto update, open corrective actions
3. Monthly: deep-dive — control chart analysis, improvement plan progress, training effectiveness
4. Escalation: DPMO >2x target or sustained upward trend → immediate investigation

## Przykłady

### Quality dashboard
```
## Quality Dashboard — Week 12 | Outbound

| Metric              | Current | Prior Week | 6-Wk Avg | Target | Status |
|---------------------|---------|------------|----------|--------|--------|
| Overall DPMO        | 1,450   | 1,280      | 1,320    | <1,200 | 🔴     |
| Pick Accuracy       | 99.82%  | 99.85%     | 99.84%   | >99.85%| ⚠️     |
| Pack Accuracy       | 99.91%  | 99.93%     | 99.92%   | >99.90%| ✅     |
| Ship Accuracy       | 99.96%  | 99.97%     | 99.96%   | >99.95%| ✅     |

Top Defects (Pareto):
1. Wrong Item — Pick (38% of total defects)
2. Wrong Quantity — Pack (22%)
3. Damaged — Pack (15%)
4. Missing Item — Ship (12%)
5. Other (13%)

Action: Wrong Item at Pick driving DPMO miss. Root cause: bin
consolidation last week created multi-ASIN bins without updated
scan verification. Fix: enable mandatory scan-to-confirm for
multi-ASIN bins (AI-2024-W12-Q01, owner: [Name], due: 03/29).
```

### Control chart interpretation
```
DPMO Control Chart — Pick Process (13 weeks)

UCL: 1,800 | Mean: 1,320 | LCL: 840

Week:  1    2    3    4    5    6    7    8    9   10   11   12   13
DPMO: 1250 1300 1280 1350 1310 1290 1400 1420 1450 1480 1510 1520 1450
                                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                    7 consecutive points above mean
                                    → Special cause detected
                                    → Investigation required

Analysis: Upward trend starting Week 7 coincides with new associate
cohort (45 new hires). Tenure analysis confirms: new hires (<30 days)
have 2.8x DPMO vs tenured associates. Action: enhanced training
program with buddy system for first 30 days.
```

## Anty-wzorce

1. **Overall-only DPMO**: tracking only aggregate without process path breakdown — fix: DPMO per path
2. **No Pareto**: treating all defect types equally — fix: Pareto to focus on vital few
3. **Reacting to noise**: action on every single-week fluctuation — fix: control charts, look for signals
4. **Blame associates**: "they need to be more careful" — fix: error-proof the process (poka-yoke)
5. **No baseline**: improvement without measuring starting point — fix: establish baseline first
6. **Ignoring tenure effect**: same expectations for new and tenured — fix: tenure-adjusted targets
7. **Quality vs speed trade-off ignored**: pushing UPH without quality check — fix: track both as counter-metrics
8. **One-time fix**: corrective action without sustaining mechanism — fix: control phase with audits
