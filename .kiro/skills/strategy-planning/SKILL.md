---
name: "Strategy Planning"
version: "1.0.0"
description: "3-year vision, strategic pillars, goal cascading, Balanced Scorecard, initiative prioritization"
tags:
  - strategy
  - vision
  - balanced-scorecard
  - goal-cascading
  - strategic-planning
  - initiative-prioritization
---

# Strategy Planning

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz 3-year strategic vision dla organizacji
- Definiujesz strategic pillars i goal cascading
- Stosujesz Balanced Scorecard do pomiaru strategii
- Priorytetyzujesz inicjatywy strategiczne (WSJF, ICE, RICE)
- Przygotowujesz strategy document lub OP1/OP2 narrative
- Prowadzisz strategic planning session (`#strategy`)

## Instrukcje

### Strategic Planning Framework
```
┌──────────────────────────────────────────────┐
│         Strategic Planning Hierarchy         │
│                                              │
│  Mission (why we exist) — timeless           │
│    ↓                                         │
│  Vision (where we're going) — 3-5 years      │
│    ↓                                         │
│  Strategic Pillars (how we get there) — 3-4  │
│    ↓                                         │
│  Goals (what we achieve) — annual, SMART     │
│    ↓                                         │
│  Initiatives (what we do) — quarterly        │
│    ↓                                         │
│  KPIs (how we measure) — weekly/monthly      │
└──────────────────────────────────────────────┘
```

### Vision Statement
A compelling vision answers:
1. **Who** are our customers in 3 years?
2. **What** value do we deliver that we don't today?
3. **How** is the world different because of us?
4. **Scale**: what size/impact have we achieved?

Template: "By [year], [organization] will [achievement] for [customers], resulting in [measurable impact]."

### Strategic Pillars
3-4 major themes that organize all strategic work:
- Each pillar has a clear owner (VP/Director level)
- Each pillar has 2-4 annual goals with input AND output metrics
- Pillars should be MECE (mutually exclusive, collectively exhaustive)
- Common pillars: Customer Experience, Operational Excellence, Growth, People/Culture, Technology

### Goal Cascading
```
Company Goal: Increase revenue 40% YoY
  ↓
VP Sales Goal: Expand enterprise segment by 25 new logos
  ↓
Director Goal: Build enterprise sales team (hire 5 AEs by Q2)
  ↓
Manager Goal: Develop enterprise playbook and training program
  ↓
IC Goal: Complete 3 enterprise POCs this quarter
```

Rules:
- Every goal at every level connects upward to a strategic pillar
- Input metrics (actions) at lower levels drive output metrics (results) at higher levels
- No orphan goals — if it doesn't connect to strategy, question its priority

### Balanced Scorecard

Four perspectives ensuring balanced strategy execution:

| Perspective | Question | Example Metrics |
|------------|----------|----------------|
| Financial | How do we look to shareholders? | Revenue growth, margin, ROIC, cash flow |
| Customer | How do customers see us? | NPS, retention, CSAT, market share |
| Internal Process | What must we excel at? | Cycle time, defect rate, deployment frequency |
| Learning & Growth | Can we continue to improve? | Employee engagement, training hours, innovation pipeline |

Each perspective: 2-3 objectives → 1-2 metrics per objective → targets → initiatives

### Initiative Prioritization

**WSJF (Weighted Shortest Job First)**:
```
WSJF = Cost of Delay / Job Duration

Cost of Delay = User/Business Value + Time Criticality + Risk Reduction
```

**RICE scoring**:
```
RICE = (Reach × Impact × Confidence) / Effort
- Reach: how many users/customers affected per quarter
- Impact: 3 (massive), 2 (high), 1 (medium), 0.5 (low), 0.25 (minimal)
- Confidence: 100%, 80%, 50% (how sure are you?)
- Effort: person-months
```

**ICE scoring** (simpler):
```
ICE = Impact × Confidence × Ease (each 1-10)
```

### Strategy Review Cadence
- **Weekly**: KPI tracking, initiative progress, blockers
- **Monthly**: goal progress, resource allocation adjustments
- **Quarterly**: strategic pillar review, initiative reprioritization
- **Annual**: vision refresh, new strategic pillars, OP1/OP2

## Przykłady

### Example: Strategy on a page
```
VISION: By 2027, become the #1 developer platform in EMEA with 500K active users

PILLARS:
1. Product Excellence — best-in-class developer experience
   Goal: Reduce time-to-first-value from 30min to 5min
   KPI: Activation rate (target: 60%), NPS (target: 70)

2. Growth Engine — scalable acquisition and expansion
   Goal: 3x user base (150K → 500K)
   KPI: Monthly signups, expansion revenue, CAC payback

3. Operational Scale — infrastructure for 10x growth
   Goal: 99.99% uptime, <100ms p99 latency
   KPI: Availability, latency, cost per user

4. Talent & Culture — attract and retain top engineers
   Goal: <10% attrition, 85% engagement score
   KPI: Attrition rate, eNPS, time-to-hire
```

### Example: Initiative prioritization matrix
```
| Initiative | RICE Score | Pillar | Quarter | Owner | Status |
|-----------|-----------|--------|---------|-------|--------|
| Self-serve onboarding | 840 | Product | Q1 | PM Lead | In Progress |
| Enterprise SSO | 720 | Growth | Q1 | Auth Team | Planning |
| Auto-scaling infra | 600 | Ops | Q2 | Platform | Backlog |
| Developer blog | 320 | Growth | Q2 | Marketing | Backlog |
```

## Anty-wzorce

1. **Vision without metrics**: inspiring words but no measurable targets — fix: every vision element has a KPI
2. **Too many pillars**: 7+ pillars = no focus — fix: max 4 pillars, ruthlessly prioritize
3. **Goal cascade broken**: team goals disconnected from company strategy — fix: trace every goal upward
4. **Strategy as document**: written once, filed away — fix: weekly KPI review, quarterly strategy review
5. **HiPPO prioritization**: highest-paid person's opinion decides — fix: data-driven frameworks (WSJF, RICE)
6. **All output metrics**: measuring only results, not inputs — fix: balanced input/output metrics at every level
7. **Annual strategy only**: no adaptation between annual cycles — fix: quarterly reprioritization
8. **Balanced Scorecard imbalance**: 90% financial metrics — fix: equal weight across all 4 perspectives
