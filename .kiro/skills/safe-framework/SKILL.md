---
name: "SAFe Framework"
version: "1.0.0"
description: "PI Planning, Agile Release Train, Solution Train, portfolio management, and enterprise value stream mapping"
tags:
  - safe
  - scaled-agile
  - pi-planning
  - art
  - portfolio
  - enterprise
  - project-management
---

# SAFe Framework

## Kiedy używać
Aktywuj ten skill gdy:
- Planujesz lub facilitatujesz PI Planning event
- Koordynujesz Agile Release Train (ART) z wieloma zespołami
- Wdrażasz SAFe na poziomie portfolio lub enterprise
- Stosujesz WSJF do priorytetyzacji backlogu
- Organizujesz Inspect & Adapt workshop
- Zarządzasz Solution Train lub value stream

## Instrukcje

### PI Planning (Program Increment Planning)
1. Cadence: every 8-12 weeks (typically 5 sprints = 1 PI)
2. Duration: 2-day event, all ART teams co-located (or virtual with structure)
3. Day 1: vision, architecture, team breakouts (draft plans), management review
4. Day 2: team adjustments, final plans, program risks (ROAM), confidence vote
5. Outputs: PI objectives per team, program board with dependencies, ROAM'd risks
6. Confidence vote: fist-of-five — if average <3, re-plan; target 3-4 (not 5)
7. Pre-work: backlog refined, architecture runway prepared, vision communicated

### Agile Release Train (ART)
1. ART = 5-12 teams aligned to a value stream, delivering together
2. Roles: Release Train Engineer (RTE), Product Management, System Architect
3. RTE = chief Scrum Master for the ART — facilitates PI Planning, removes cross-team impediments
4. ART sync: weekly cross-team sync (Scrum of Scrums) — dependencies, risks, blockers
5. System demo: every sprint, integrated demo of all teams' work — stakeholder feedback
6. Innovation & Planning (IP) sprint: last sprint of PI — hackathon, planning, tech debt, learning

### Solution Train
1. Solution Train = multiple ARTs coordinated to deliver a large solution
2. Solution Train Engineer (STE) coordinates across ARTs
3. Pre-PI Planning: align ARTs on shared objectives before individual PI Planning
4. Solution demo: integrated demo across all ARTs — quarterly or per PI
5. Capabilities: large features spanning multiple ARTs, decomposed into features per ART

### Portfolio Management (SAFe)
1. Lean Portfolio Management: strategy, funding, governance for value streams
2. Epics: large initiatives requiring Lean Business Case before approval
3. Epic funnel → reviewing → analyzing → portfolio backlog → implementing → done
4. Lean Business Case: problem, solution, MVP, cost, benefit, metrics — lightweight, not 50-page doc
5. Participatory budgeting: allocate budget to value streams, not projects
6. Guardrails: spending limits, investment horizons (invest/extract/watch), capacity allocation

### WSJF Prioritization
1. WSJF = Cost of Delay / Job Size — higher WSJF = do first
2. Cost of Delay = User-Business Value + Time Criticality + Risk Reduction/Opportunity Enablement
3. Use relative sizing (1-20 Fibonacci) for each factor, not absolute values
4. Job Size: estimated effort in story points or T-shirt sizes
5. Recalculate regularly: priorities shift as context changes
6. Tie-breaker: if WSJF is similar, prefer smaller job (faster feedback)

### Inspect & Adapt (I&A)
1. End-of-PI event: PI system demo + quantitative/qualitative review + problem-solving workshop
2. PI system demo: show integrated increment to stakeholders — celebrate achievements
3. Metrics review: PI predictability (planned vs actual objectives), velocity, quality, satisfaction
4. Problem-solving: identify top improvement item, root cause analysis, define improvement backlog item
5. Improvement item goes into next PI backlog — treated as first-class work, not afterthought

## Przykłady

### PI objectives
```
## PI 5 Objectives — Team Phoenix

| # | Objective                              | BV | Committed |
|---|----------------------------------------|----|-----------|
| 1 | Payment gateway migration to Stripe v3 | 8  | Yes       |
| 2 | Real-time inventory sync (3 warehouses)| 10 | Yes       |
| 3 | Customer self-service returns portal    | 7  | Yes       |
| 4 | Performance: checkout <2s p95           | 5  | Stretch   |

Committed velocity: 120 pts | Stretch: 25 pts
Dependencies: Team Atlas (inventory API), Team Hermes (shipping labels)
Risks: Stripe v3 sandbox access (ROAM: Resolved — access granted)
```

### WSJF calculation
```
## WSJF Prioritization — Q2 Features

| Feature              | User Value | Time Crit | Risk/Opp | CoD | Size | WSJF |
|----------------------|-----------|-----------|----------|-----|------|------|
| SSO integration      | 8         | 13        | 8        | 29  | 5    | 5.8  |
| Mobile app v2        | 13        | 5         | 3        | 21  | 13   | 1.6  |
| API rate limiting    | 5         | 8         | 13       | 26  | 3    | 8.7  |
| Dashboard redesign   | 8         | 3         | 2        | 13  | 8    | 1.6  |

Priority order: API rate limiting (8.7) → SSO (5.8) → Mobile/Dashboard (1.6)
```

## Anty-wzorce

1. **SAFe as waterfall**: using PI Planning to create fixed 3-month plans — fix: PI objectives are commitments, not contracts; adapt as you learn
2. **Fake PI Planning**: going through motions without real cross-team collaboration — fix: teams must negotiate dependencies face-to-face
3. **RTE as project manager**: RTE directing teams instead of facilitating — fix: RTE removes impediments, teams self-organize
4. **Skipping I&A**: "no time for retrospective at scale" — fix: I&A is how the ART improves, non-negotiable
5. **WSJF gaming**: inflating scores to get pet features prioritized — fix: calibrate as a group, challenge outliers
6. **No architecture runway**: teams blocked by missing enablers — fix: dedicate 10-20% capacity to architectural enablers
7. **Portfolio as project list**: tracking projects instead of value streams — fix: fund value streams, not projects
8. **Confidence vote theater**: everyone votes 4-5 without honest assessment — fix: anonymous voting, address low scores
