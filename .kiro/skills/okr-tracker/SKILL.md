---
name: "OKR Tracker"
version: "1.0.0"
description: "OKR management: definiowanie Objectives i Key Results, progress tracking, confidence scoring, check-in format, quarterly review"
tags:
  - okr
  - goals
  - tracking
  - corporate
  - strategy
---

# OKR Tracker

## Kiedy używać
- Quarterly OKR planning i goal setting
- Weekly/bi-weekly OKR check-ins
- Mid-quarter OKR review i recalibration
- End-of-quarter OKR scoring i retrospective
- Cascade alignment: company → team → individual
- OKR coaching i best practices

## Instrukcje

### OKR Fundamentals
- **Objective**: qualitative, inspirational, time-bound (what we want to achieve)
- **Key Result**: quantitative, measurable, specific (how we know we achieved it)
- Rule of thumb: 3-5 Objectives per quarter, 2-4 Key Results per Objective
- Stretch goals: 70% completion = success (if you hit 100%, goals weren't ambitious enough)
- OKRs are NOT performance reviews — they're alignment and focus tools

### OKR Quality Checklist
- [ ] Objective is inspirational and qualitative (no numbers in Objective)
- [ ] Key Results are measurable with specific numbers
- [ ] Key Results have clear start and end values
- [ ] Mix of output KRs (results) and input KRs (activities)
- [ ] Achievable but stretchy (60-70% confidence at start)
- [ ] Aligned with team/company OKRs (cascade)
- [ ] No more than 5 Objectives total

### OKR Template
```markdown
## Objective 1: [Inspirational statement]
Owner: @name | Quarter: Q[N] [Year]

| # | Key Result | Start | Target | Current | Progress | Confidence |
|---|-----------|-------|--------|---------|----------|------------|
| 1.1 | [Measurable outcome] | 0 | 100 | 45 | 45% | 🟡 |
| 1.2 | [Measurable outcome] | 5% | 2% | 3.1% | 63% | 🟡 |
| 1.3 | [Measurable outcome] | 0 | 10 | 8 | 80% | 🟢 |

Overall Objective Progress: 63% | Confidence: 🟡 Medium
```

### Cascade Alignment
```
Company OKR:
  O: Become market leader in enterprise segment
  KR: Increase enterprise revenue to $10M ARR

    ↓ cascades to ↓

Team OKR (Sales):
  O: Win enterprise customers at scale
  KR: Close 20 new enterprise deals (>$100K ACV)

    ↓ cascades to ↓

Individual OKR (AE):
  O: Build strong enterprise pipeline
  KR: Generate 50 qualified enterprise opportunities
```

### Weekly Check-in Format
```markdown
## OKR Check-in — [Name] — Week [N]

### Progress Updates
| KR | Last Week | This Week | Delta | On Track? |
|----|-----------|-----------|-------|-----------|
| 1.1 | 40% | 45% | +5% | 🟢 Yes |
| 1.2 | 55% | 63% | +8% | 🟡 At risk |
| 1.3 | 75% | 80% | +5% | 🟢 Yes |

### Blockers
- [Blocker 1]: [What's needed to unblock]

### Focus This Week
- [Priority 1 to move KRs forward]

### Confidence Change
- KR 1.2: 🟢→🟡 (supplier delay impacting timeline)
```

### Confidence Scoring
- 🟢 High (>70%): on track, clear path, no major blockers
- 🟡 Medium (40-70%): some risk, needs attention, dependencies unclear
- 🔴 Low (<40%): significant risk, major blockers, may need scope change
- Update confidence weekly — early warning system for misses

### Quarterly Scoring
| Score | Meaning | Action |
|-------|---------|--------|
| 0.0-0.3 | Failed to make real progress | Retrospective: why? Carry forward or drop? |
| 0.4-0.6 | Made progress but fell short | Good effort, learn and adjust |
| 0.7 | Sweet spot — stretched and delivered | Ideal outcome for stretch goals |
| 0.8-1.0 | Exceeded expectations | Were goals ambitious enough? |

### Quarterly Review Template
```markdown
# OKR Review — Q[N] [Year] — [Team]

## Summary
| Objective | Score | Verdict |
|-----------|-------|---------|
| O1: [Name] | 0.65 | 🟡 Partial |
| O2: [Name] | 0.80 | 🟢 Achieved |
| O3: [Name] | 0.35 | 🔴 Missed |

## Detailed Scoring
### O1: [Objective Name] — Score: 0.65
| KR | Target | Actual | Score | Notes |
|----|--------|--------|-------|-------|
| 1.1 | 100 | 70 | 0.70 | On track until W10, then blocked by X |
| 1.2 | 2% | 3.1% | 0.50 | Supplier issue, partially mitigated |
| 1.3 | 10 | 8 | 0.80 | Strong execution |

## Learnings
- What worked: [1-2 points]
- What didn't: [1-2 points]
- What we'll do differently: [1-2 points]

## Next Quarter Draft OKRs
[Initial proposals based on learnings]
```

### Common OKR Patterns
- **Moonshot OKR**: very ambitious (10x), expect 60-70% completion
- **Roofshot OKR**: achievable stretch, expect 80-100% completion
- **Committed OKR**: must-do (compliance, SLA), expect 100% completion
- **Learning OKR**: explore new area, success = validated learning

## Przykłady
```markdown
## Objective: Deliver world-class customer experience
Owner: @product_lead | Q2 2026

| # | Key Result | Start | Target | Current | Progress | Confidence |
|---|-----------|-------|--------|---------|----------|------------|
| 1 | Increase NPS from 45 to 65 | 45 | 65 | 52 | 35% | 🟡 |
| 2 | Reduce avg support response time from 4h to 1h | 4h | 1h | 2.5h | 50% | 🟢 |
| 3 | Achieve 99.9% uptime (from 99.5%) | 99.5% | 99.9% | 99.7% | 50% | 🟢 |
```

## Anty-wzorce
- Too many OKRs (>5 objectives = no focus)
- Key Results that are tasks, not outcomes ("Launch feature X" → "Increase adoption to Y%")
- Binary KRs (done/not done) — use measurable scale instead
- No baseline: "Improve customer satisfaction" (from what? to what?)
- Setting OKRs and forgetting them until end of quarter
- Using OKRs as performance evaluation (kills ambition)
- Sandbagging: setting easy goals to guarantee 100% (defeats purpose)
- No cascade alignment (team OKRs disconnected from company OKRs)
- Changing OKRs mid-quarter without formal review (scope creep)
