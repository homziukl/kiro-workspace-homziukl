---
name: "Headcount Planning"
version: "1.0.0"
description: "Headcount justification, role leveling, compensation benchmarking, hiring timeline, attrition impact"
tags:
  - headcount
  - hiring
  - role-leveling
  - compensation
  - workforce-planning
  - attrition
  - talent-acquisition
---

# Headcount Planning

## Kiedy używać
Aktywuj ten skill gdy:
- Planujesz headcount na kolejny rok (OP1/OP2)
- Uzasadniasz nowe role z ROI i business impact
- Definiujesz role leveling i compensation bands
- Modelujesz wpływ attrition na capacity
- Tworzysz hiring timeline z ramp-up assumptions
- Analizujesz team composition i skill gaps

## Instrukcje

### Headcount Planning Framework
```
┌──────────────────────────────────────────────┐
│       Headcount Planning Process             │
│                                              │
│  1. Strategic needs → what goals require     │
│  2. Current capacity → what we have today    │
│  3. Gap analysis → what's missing            │
│  4. Attrition model → expected departures    │
│  5. Hiring plan → new hires + backfills      │
│  6. Budget impact → fully loaded costs       │
│  7. Timeline → when each hire starts         │
└──────────────────────────────────────────────┘
```

### Headcount Justification Template
```markdown
## New Headcount Request — [Role Title] × [Count]

**Strategic Alignment**: connects to Pillar [X]: [pillar name]
**Business Case**: [2-3 sentences on why this role is critical]

| Dimension | Detail |
|-----------|--------|
| Role | [Title, e.g., Senior Software Engineer] |
| Level | [L5/L6/etc.] |
| Team | [Target team] |
| Count | [Number of positions] |
| Start date | [Target quarter] |
| Fully loaded cost | $[annual per person] |
| Total annual cost | $[count × annual] |

**Impact if NOT filled**:
- [Specific project delayed by X months]
- [Revenue impact: $X at risk]
- [Team burnout: current team at 120% capacity]

**Alternatives considered**:
- Contractor: [why not suitable — ramp time, IP, cost]
- Redistribute: [why not — team already overloaded]
- Automate: [why not — requires human judgment]
```

### Role Leveling Framework

| Level | Title | Scope | Autonomy | Impact |
|-------|-------|-------|----------|--------|
| L4 | Engineer | Task-level | Guided, needs direction | Team deliverables |
| L5 | Senior Engineer | Feature/project | Independent, owns delivery | Team/project outcomes |
| L6 | Staff Engineer | System/domain | Sets direction for others | Org-level impact |
| L7 | Principal Engineer | Multiple systems | Defines strategy | Multi-org/company impact |

Leveling criteria:
1. **Scope**: how broad is their area of responsibility?
2. **Autonomy**: how much direction do they need?
3. **Impact**: what level of business impact do they drive?
4. **Influence**: who do they influence? (team, org, company)
5. **Complexity**: how complex are the problems they solve?

### Compensation Benchmarking
```
Compensation = Base Salary + Bonus + Equity + Benefits

Market positioning:
- P25: below market (risk of attrition)
- P50: market median (competitive)
- P75: above market (attract top talent)
- P90: premium (critical roles, scarce skills)

Benchmark sources:
- Levels.fyi, Glassdoor, Payscale (public)
- Radford, Mercer, Culpepper (paid surveys)
- Recruiter market intelligence
- Offer data from recent hires
```

### Attrition Modeling
```
Effective Headcount = Current HC - Expected Attrition + Planned Hires

Attrition model:
  Current headcount:        50
  Annual attrition rate:    15% (industry average for tech)
  Expected departures:      7.5 → plan for 8
  Backfill positions:       8
  New growth positions:     5
  Total hiring need:        13
  
  Hiring success rate:      75% (offers accepted / offers made)
  Offers needed:            13 / 0.75 = 18
  Pipeline needed:          18 / 0.15 (offer rate) = 120 candidates
  
  Ramp time:                3-6 months to full productivity
  Effective new capacity:   ~60% in Year 1
```

### Hiring Timeline
```markdown
## Hiring Timeline — FY25
| Role | Level | Q1 | Q2 | Q3 | Q4 | Total |
|------|-------|----|----|----|----|-------|
| Backend Engineer | L5 | 1 | 1 | — | — | 2 |
| Frontend Engineer | L5 | — | 1 | 1 | — | 2 |
| Staff Engineer | L6 | 1 | — | — | — | 1 |
| Engineering Manager | M1 | — | 1 | — | — | 1 |
| Backfills (estimated) | Mixed | 2 | 2 | 2 | 2 | 8 |
| **Total** | | **4** | **5** | **3** | **2** | **14** |

Cost ramp (prorated):
  Q1 hire: 100% annual cost
  Q2 hire: 75% annual cost
  Q3 hire: 50% annual cost
  Q4 hire: 25% annual cost
```

## Przykłady

### Example: Team capacity model
```
| Metric | Current | After Hiring | Delta |
|--------|---------|-------------|-------|
| Total headcount | 12 | 16 | +4 |
| Effective FTE (after ramp) | 12 | 14.4 | +2.4 |
| Sprint velocity (story points) | 48 | 58 | +21% |
| Projects supportable | 3 | 4 | +1 |
| On-call rotation | 1:4 (stressful) | 1:5 (sustainable) | improved |
| Bus factor (critical systems) | 1 person | 2 people | reduced risk |
```

### Example: Headcount plan summary for leadership
```
| Category | Current | Backfills | Growth | FY25 Target | Cost Impact |
|----------|---------|-----------|--------|-------------|-------------|
| Engineering | 35 | 5 | 8 | 43 | +$1.7M |
| Product | 6 | 1 | 2 | 8 | +$450K |
| Design | 4 | 1 | 1 | 5 | +$280K |
| QA | 3 | 0 | 1 | 4 | +$180K |
| **Total** | **48** | **7** | **12** | **60** | **+$2.6M** |
```

## Anty-wzorce

1. **Headcount without justification**: "we need 5 more engineers" — fix: ROI per hire, strategic alignment
2. **Ignoring attrition**: planning only growth, not backfills — fix: model 10-20% annual attrition
3. **Salary-only budgeting**: forgetting benefits, taxes, equipment — fix: fully loaded cost (1.3-1.5x base)
4. **No ramp model**: assuming Day 1 productivity — fix: 3-6 month ramp, 50-60% Year 1 effectiveness
5. **Hiring all at once**: 10 hires in Q1 overwhelms onboarding — fix: stagger across quarters
6. **Level inflation**: hiring L6 for L5 work to attract candidates — fix: honest leveling, competitive comp
7. **No pipeline math**: expecting 13 hires without calculating funnel — fix: work backwards from acceptance rate
8. **Ignoring team composition**: all senior or all junior — fix: balanced team with mentorship capacity
