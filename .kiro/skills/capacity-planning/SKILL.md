---
name: "Capacity Planning"
version: "1.0.0"
description: "Team capacity modeling, skill-based allocation, utilization tracking, bench management, and hiring pipeline alignment"
tags:
  - capacity-planning
  - resource-management
  - utilization
  - hiring
  - team-allocation
  - project-management
---

# Capacity Planning

## Kiedy używać
Aktywuj ten skill gdy:
- Modelujesz capacity zespołu na sprint, PI lub kwartał
- Alokujesz zasoby na podstawie wymaganych skills
- Śledzisz utilization i identyfikujesz over/under-allocation
- Zarządzasz bench (dostępni ludzie bez przypisania)
- Planujesz hiring pipeline w kontekście demand
- Balansujesz demand vs supply zasobów

## Instrukcje

### Team Capacity Modeling
1. Available capacity = team size × working days × hours/day × focus factor
2. Focus factor: 0.6-0.8 depending on meetings, support duties, context switching
3. Deductions: holidays, PTO, training, on-call rotation, recurring meetings
4. Sprint capacity: per-person availability × focus factor, summed for team
5. PI capacity: sprint capacity × number of sprints, minus IP sprint (innovation/planning)
6. Buffer: reserve 10-20% for unplanned work — production issues, urgent requests, tech debt

### Skill-Based Allocation
1. Skill matrix: map team members to skills with proficiency levels (1-5)
2. Demand: for each initiative, list required skills and estimated effort per skill
3. Match: allocate people based on skill fit, not just availability
4. T-shaped: prefer people with deep expertise + broad knowledge — more flexible allocation
5. Skill gaps: identify where demand exceeds supply — training plan or hiring trigger
6. Cross-training: plan deliberate skill development to reduce single points of failure

### Utilization Tracking
1. Utilization = allocated hours / available hours × 100%
2. Target: 70-85% — below 70% is underutilized, above 85% risks burnout and no slack
3. Track by: person, team, skill, project — different views for different decisions
4. Trend: monitor utilization over time — sustained >90% predicts quality issues and attrition
5. Types: productive (project work), non-productive (admin, meetings), investment (training, innovation)
6. Reporting: weekly utilization dashboard, monthly trend analysis, quarterly capacity review

### Bench Management
1. Bench = available capacity not allocated to active projects
2. Healthy bench: 5-10% of total capacity — provides flexibility for new opportunities
3. Zero bench: no flexibility, every new request requires trade-offs — risky
4. Large bench: >15% signals over-hiring or poor demand planning — costly
5. Bench activities: training, innovation sprints, tech debt, internal tools, knowledge sharing
6. Bench-to-project: process for quickly deploying bench resources to new or struggling projects

### Hiring Pipeline Alignment
1. Demand forecast: project pipeline → required skills → gap analysis → hiring needs
2. Lead time: typical hiring takes 2-4 months — plan ahead, not reactively
3. Ramp-up: new hires need 1-3 months to reach full productivity — factor into capacity
4. Attrition: plan for 10-15% annual attrition — backfill pipeline should be continuous
5. Contractor vs FTE: contractors for short-term demand spikes, FTE for sustained needs
6. Skill evolution: hire for future needs, not just current gaps — technology changes

## Przykłady

### Sprint capacity calculation
```
## Sprint 15 Capacity — Team Phoenix (2-week sprint)

| Member | Available Days | Focus Factor | Capacity (pts) | Notes |
|--------|---------------|-------------|----------------|-------|
| Anna   | 10            | 0.8         | 8              |       |
| Marek  | 8             | 0.7         | 5.6            | 2d PTO|
| Kasia  | 10            | 0.8         | 8              |       |
| Tomek  | 10            | 0.6         | 6              | On-call|
| Piotr  | 5             | 0.8         | 4              | Shared |

Team capacity: 31.6 story points
Historical velocity: 28-35 (avg 32)
Recommendation: commit to 30 points (conservative due to on-call + shared resource)
```

### Skill gap analysis
```
## Skill Gap Analysis — Q3 Initiatives

| Skill        | Demand (FTE) | Supply (FTE) | Gap  | Action           |
|-------------|-------------|-------------|------|------------------|
| React/TS    | 4.0         | 3.5         | -0.5 | Cross-train Piotr|
| Python/ML   | 2.0         | 0.5         | -1.5 | Hire 1 + train 1 |
| K8s/DevOps  | 1.5         | 1.0         | -0.5 | Contractor Q3    |
| Java/Spring | 2.0         | 3.0         | +1.0 | Reallocate to React|
| QA/Testing  | 1.5         | 1.5         | 0    | OK               |

Priority actions:
1. Post ML Engineer role immediately (2-month lead time)
2. Start React cross-training for Java developers (4-week program)
3. Engage DevOps contractor for Q3 (bridge until internal training completes)
```

## Anty-wzorce

1. **100% utilization target**: no slack for learning, innovation, or unplanned work — fix: target 75-85%
2. **Headcount = capacity**: ignoring skills, experience, and availability — fix: skill-based capacity modeling
3. **Reactive hiring**: hiring only when crisis hits — fix: continuous pipeline aligned to demand forecast
4. **Ignoring ramp-up**: counting new hires at full capacity from day 1 — fix: 1-3 month ramp-up curve
5. **Single point of failure**: one person holds critical knowledge — fix: cross-training, documentation, pair work
6. **Bench as waste**: treating unallocated time as lost — fix: invest bench time in training and innovation
7. **Spreadsheet capacity**: manual tracking in disconnected spreadsheets — fix: single source of truth, automated
8. **No attrition planning**: surprised when people leave — fix: plan for 10-15% annual attrition in capacity model
