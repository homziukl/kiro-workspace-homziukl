---
name: "Labor Planning"
version: "1.0.0"
description: "Headcount forecasting, shift optimization, overtime analysis, attrition modeling, and capacity planning"
tags:
  - amazon
  - labor-planning
  - headcount
  - shift-optimization
  - overtime
  - attrition
  - capacity-planning
---

# Labor Planning

## Kiedy używać
Aktywuj ten skill gdy:
- Planujesz headcount na nadchodzący tydzień/miesiąc/kwartał
- Optymalizujesz shift patterns i scheduling
- Analizujesz overtime costs i trends
- Modelujesz attrition i planowanie zastępstw
- Budujesz capacity plan dla peak season lub nowej operacji
- Balansujesz labor supply z demand forecast

## Instrukcje

### Headcount Forecasting
1. Demand signal: zacznij od volume forecast (units, orders, contacts) — nie od headcount
2. Productivity assumption: UPH (Units Per Hour) per process path — use trailing 4-week avg
3. Headcount formula: Required HC = Volume / (UPH × Hours Available × Utilization)
4. Utilization factor: typically 80-85% — accounts for breaks, training, meetings, downtime
5. Buffer: add 5-10% buffer for absenteeism and variability
6. Skill mix: nie wszyscy associates mogą pracować na każdym stanowisku — plan per skill
7. Ramp curve: new hires reach full productivity in 2-6 weeks — factor learning curve
8. Seasonal adjustment: peak (Q4) may require 2-3x base headcount — plan hiring 8-12 weeks ahead

### Shift Optimization
1. Demand curve: map hourly/daily volume pattern — match shifts to demand peaks
2. Shift types: fixed (predictable), flex (variable), on-call (surge) — mix per demand variability
3. Overlap: plan 15-30 min overlap between shifts for handoff and communication
4. Fatigue management: max 10-hour shifts, mandatory breaks, rotate heavy tasks
5. Weekend/holiday: premium pay considerations — optimize for cost vs coverage
6. Flexibility: cross-train associates for multiple roles — enables dynamic rebalancing
7. Constraints: labor law compliance (max hours, rest periods, overtime rules per jurisdiction)

### Overtime Analysis
1. Planned OT: budgeted overtime for known demand spikes — cost-effective vs hiring
2. Unplanned OT: signal of poor planning or unexpected demand — investigate root cause
3. OT threshold: >10% of total hours as OT = investigate, >15% = action required
4. Cost comparison: OT cost (1.5x-2x) vs temp hiring vs permanent hiring — break-even analysis
5. Fatigue impact: excessive OT → safety incidents ↑, quality ↓, attrition ↑ — track correlation
6. Distribution: is OT concentrated on few people or spread evenly? Concentrated = burnout risk
7. Trending: track OT% weekly — rising trend requires structural solution, not more OT

### Attrition Modeling
1. Attrition rate: annualized = (separations in period / avg headcount) × (12 / months in period)
2. Types: voluntary (resignation), involuntary (termination), regrettable vs non-regrettable
3. Tenure analysis: highest attrition typically in first 90 days — focus on onboarding
4. Predictors: Connections scores, overtime hours, tenure, commute distance, pay competitiveness
5. Cost of attrition: recruiting + training + lost productivity = typically 50-200% of annual salary
6. Replacement timeline: time-to-fill + ramp time = total productivity gap
7. Retention levers: compensation, career development, manager quality, work-life balance, culture
8. Seasonal patterns: attrition spikes post-peak and post-bonus — plan accordingly

### Capacity Planning
1. Capacity = Headcount × Productive Hours × Productivity Rate
2. Bottleneck analysis: identify constraining process path — capacity = weakest link
3. Scenario planning: base case, upside (+20%), downside (-20%) — plan for each
4. Lead time: hiring (4-8 weeks), training (2-6 weeks), equipment (varies) — start early
5. Flex capacity: temp agencies, VTO (Voluntary Time Off), MET (Mandatory Extra Time)
6. Space constraints: physical capacity limits (stations, parking, break rooms) — often overlooked
7. Technology capacity: system throughput, scanner availability, network bandwidth

## Przykłady

### Weekly headcount plan
```
## Week 12 Labor Plan — Outbound

Volume Forecast: 185,000 units
Process Path: Pick → Pack → Ship

| Process | Volume  | UPH | Hours Needed | Utilization | HC Needed | HC Available | Gap |
|---------|---------|-----|-------------|-------------|-----------|-------------|-----|
| Pick    | 185,000 | 145 | 1,276       | 82%         | 156       | 148         | -8  |
| Pack    | 185,000 | 120 | 1,542       | 80%         | 193       | 195         | +2  |
| Ship    | 185,000 | 200 | 925         | 85%         | 109       | 112         | +3  |

Action: Request 8 flex associates for Pick (VET posting by Tuesday)
Contingency: If flex unavailable, redistribute 3 from Ship (cross-trained)
```

### Attrition dashboard
```
## Attrition Report — March 2024

| Metric                    | Current | Prior Month | YoY    | Target |
|---------------------------|---------|-------------|--------|--------|
| Overall Attrition (ann.)  | 42%     | 38%         | 45%    | <40%   |
| 0-90 Day Attrition        | 28%     | 25%         | 30%    | <20%   |
| Voluntary Attrition       | 31%     | 28%         | 33%    | <25%   |
| Regrettable Attrition     | 12%     | 10%         | 14%    | <10%   |

Top Drivers (exit survey):
1. Compensation (34%) — market adjustment pending Q2
2. Career growth (28%) — launching mentorship program
3. Commute (19%) — exploring shift time flexibility
```

## Anty-wzorce

1. **Headcount-first planning**: "I need 200 people" bez volume justification — fix: start from demand
2. **Ignoring ramp curve**: counting new hires at full productivity — fix: 2-6 week ramp factor
3. **OT as strategy**: chronic overtime instead of proper staffing — fix: break-even analysis
4. **Ignoring attrition in planning**: planning to exact headcount — fix: add attrition buffer
5. **One-size shifts**: same shift pattern regardless of demand curve — fix: match shifts to demand
6. **Reactive hiring**: starting hiring when gap appears — fix: 8-12 week lead time planning
7. **Ignoring fatigue**: maximizing hours without safety/quality check — fix: track OT-safety correlation
8. **No skill mix planning**: treating all associates as interchangeable — fix: plan per skill/certification
