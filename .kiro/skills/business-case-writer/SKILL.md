---
name: "Business Case Writer"
version: "1.0.0"
description: "ROI justification, investment proposals, headcount requests, build-vs-buy, TCO"
tags:
  - business-case
  - roi
  - investment
  - build-vs-buy
  - tco
  - headcount-request
  - proposal
---

# Business Case Writer

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz business case dla nowej inicjatywy lub inwestycji
- Uzasadniasz ROI projektu technologicznego
- Przygotowujesz headcount request z uzasadnieniem finansowym
- Analizujesz build vs buy decision
- Obliczasz Total Cost of Ownership (TCO) dla rozwiązania
- Tworzysz investment proposal dla leadership (`#business-case`)

## Instrukcje

### Business Case Structure
```
┌──────────────────────────────────────────────┐
│          Business Case Template              │
│                                              │
│  1. Executive Summary (1 paragraph)          │
│  2. Problem Statement (what pain exists)     │
│  3. Proposed Solution (what we'll do)        │
│  4. Alternatives Considered (why not these)  │
│  5. Financial Analysis (ROI, NPV, payback)   │
│  6. Risk Assessment (what could go wrong)    │
│  7. Implementation Plan (timeline, phases)   │
│  8. Ask (what you need: budget, headcount)   │
└──────────────────────────────────────────────┘
```

### ROI Calculation
```
ROI = (Net Benefit / Total Cost) × 100%

Net Benefit = Total Benefits - Total Costs (over analysis period)

Benefits (quantify ALL):
- Revenue increase (new customers, upsell, expansion)
- Cost reduction (automation, efficiency, fewer incidents)
- Cost avoidance (prevented future spend)
- Productivity gains (hours saved × fully loaded cost)
- Risk reduction (probability × impact of avoided incidents)

Costs (include ALL):
- Development/implementation (people, tools, infrastructure)
- Ongoing operations (maintenance, support, licensing)
- Opportunity cost (what else could this team be doing?)
- Migration/transition costs (data migration, training, downtime)
```

### NPV and Payback Period
```
NPV = Σ (Cash Flow_t / (1 + discount_rate)^t) - Initial Investment

Payback Period = Initial Investment / Annual Net Cash Flow

Example:
  Investment: $500K
  Annual benefit: $200K (starting Year 1)
  Annual cost: $50K (ongoing)
  Discount rate: 10%

  Year 0: -$500K
  Year 1: +$150K / 1.10 = +$136K
  Year 2: +$150K / 1.21 = +$124K
  Year 3: +$150K / 1.33 = +$113K
  NPV (3yr) = -$500K + $136K + $124K + $113K = -$127K (not positive yet)
  Payback: $500K / $150K = 3.3 years
```

### Build vs Buy Analysis

| Dimension | Build | Buy | Weight |
|-----------|-------|-----|--------|
| Upfront cost | High (dev team time) | Medium (license + integration) | 15% |
| Ongoing cost | Medium (maintenance) | Medium-High (license renewal) | 15% |
| Time to value | Slow (months) | Fast (weeks) | 20% |
| Customization | Full control | Limited to vendor capabilities | 15% |
| Competitive advantage | Yes (unique IP) | No (same as competitors) | 15% |
| Maintenance burden | High (your team owns it) | Low (vendor maintains) | 10% |
| Vendor risk | None | Lock-in, price increases, sunset | 10% |

Decision heuristic:
- **Build** when: core differentiator, unique requirements, long-term strategic value
- **Buy** when: commodity capability, speed matters, not core business, proven solutions exist
- **Hybrid**: buy platform, build customizations on top

### TCO (Total Cost of Ownership)
```markdown
## TCO Template — [Solution Name] — 3-Year Analysis

### One-Time Costs
| Item | Year 0 |
|------|--------|
| Software licenses / development | $X |
| Infrastructure setup | $X |
| Data migration | $X |
| Integration development | $X |
| Training | $X |
| **Subtotal** | **$X** |

### Recurring Annual Costs
| Item | Year 1 | Year 2 | Year 3 |
|------|--------|--------|--------|
| License/subscription fees | $X | $X | $X |
| Infrastructure (compute, storage) | $X | $X | $X |
| Support & maintenance | $X | $X | $X |
| Personnel (FTE allocation) | $X | $X | $X |
| Training (ongoing) | $X | $X | $X |
| **Annual Subtotal** | **$X** | **$X** | **$X** |

### 3-Year TCO = One-Time + Σ Annual = $X
```

### Headcount Request Template
```markdown
## Headcount Request — [Role Title]

**Business Justification**: [1-2 sentences on why this role is needed NOW]
**Impact if NOT filled**: [what happens without this hire — quantify]

**Role Details**:
- Level: [L4/L5/L6/etc.]
- Team: [which team]
- Start date: [target]
- Fully loaded cost: $[annual]

**ROI Justification**:
- This role will deliver: [specific output/project/capability]
- Expected value: $[quantified benefit] per year
- Payback period: [X months]

**Alternatives Considered**:
- Contractor: [why not — cost, ramp time, IP concerns]
- Redistribute work: [why not — team already at capacity]
- Automate: [why not — requires human judgment/creativity]
```

## Przykłady

### Example: Business case summary table
```
| Metric | Value |
|--------|-------|
| Total Investment | $750K (Year 0-1) |
| Annual Benefit | $400K (starting Year 2) |
| 3-Year ROI | 87% |
| NPV (10% discount) | $285K |
| Payback Period | 2.1 years |
| Risk Level | Medium |
| Recommendation | PROCEED — strong ROI with acceptable risk |
```

### Example: Alternatives comparison
```
| Criteria | Option A: Build | Option B: Buy Vendor X | Option C: Do Nothing |
|----------|----------------|----------------------|---------------------|
| Cost (3yr TCO) | $1.2M | $800K | $0 (but $500K/yr in lost productivity) |
| Time to value | 9 months | 3 months | N/A |
| Strategic fit | High | Medium | Low (growing pain) |
| Risk | Medium (execution) | Low (proven) | High (competitive disadvantage) |
| Recommendation | — | ✅ Best option | — |
```

## Anty-wzorce

1. **Benefits without numbers**: "will improve efficiency" without quantification — fix: hours saved × cost per hour
2. **Ignoring opportunity cost**: not accounting for what the team could do instead — fix: include in cost analysis
3. **Optimistic bias**: best-case-only projections — fix: show pessimistic, realistic, optimistic scenarios
4. **TCO incomplete**: forgetting ongoing costs (maintenance, training, support) — fix: full 3-5 year TCO
5. **No alternatives**: presenting only one option — fix: always show 3 options including "do nothing"
6. **Sunk cost fallacy**: justifying continued investment because of past spend — fix: evaluate future value only
7. **Headcount without ROI**: "we need more people" without business justification — fix: quantify impact per hire
8. **Build bias**: always wanting to build in-house — fix: honest build vs buy analysis with weighted criteria
