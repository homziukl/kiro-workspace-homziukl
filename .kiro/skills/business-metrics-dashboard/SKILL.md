---
name: "Business Metrics Dashboard"
version: "1.0.0"
description: "Tworzenie dashboardów biznesowych: KPI tracking, OKR progress, WBR/MBR reports, executive summaries"
tags:
  - dashboard
  - kpi
  - okr
  - business-review
  - corporate
---

# Business Metrics Dashboard

## Kiedy używać
- Weekly/Monthly Business Review (WBR/MBR) preparation
- OKR progress tracking i reporting
- Executive summary dashboards
- Operational health monitoring
- Team performance scorecards
- Board meeting data preparation

## Instrukcje

### Dashboard Structure (Amazon WBR Style)
1. **Header**: okres, zespół/org, owner, data ostatniej aktualizacji
2. **Executive Summary**: 3-5 zdań, key takeaways, action items
3. **KPI Scorecard**: tabela z traffic lights (🟢🟡🔴)
4. **Trend Charts**: top 3-5 metryk z trendem WoW/MoM
5. **Deep Dives**: szczegółowa analiza problemów (red/yellow KPIs)
6. **Action Items**: owner, deadline, status
7. **Appendix**: raw data, methodology notes

### KPI Scorecard Format
| KPI | Target | Actual | Trend | Status |
|-----|--------|--------|-------|--------|
| Throughput | 10K/day | 9.8K | ↑ +5% WoW | 🟢 |
| Defect Rate | <2% | 3.1% | ↓ -0.5% WoW | 🔴 |
| MTTR | <4h | 3.2h | → flat | 🟢 |
| Customer Sat | >4.5 | 4.3 | ↑ +0.1 MoM | 🟡 |

### Traffic Light Rules
- 🟢 Green: actual meets or exceeds target
- 🟡 Yellow: actual within 10% of target (at risk)
- 🔴 Red: actual >10% below target (off track)
- ↑↓→: trend direction vs previous period
- Percentage: change vs previous period (WoW, MoM, QoQ, YoY)

### OKR Progress Format
| Objective | Key Result | Progress | Confidence | Owner |
|-----------|-----------|----------|------------|-------|
| Improve quality | Reduce defects to <1% | 65% | 🟡 Medium | @alice |
| Scale operations | 15K units/day capacity | 80% | 🟢 High | @bob |
| Customer delight | NPS >70 | 45% | 🔴 Low | @carol |

### Confidence Scoring
- 🟢 High (>70%): on track, no blockers, clear path to completion
- 🟡 Medium (40-70%): some risk, mitigation needed, dependencies unclear
- 🔴 Low (<40%): significant risk, major blockers, may need scope change

### Narrative Format (Amazon 6-pager style)
- Start with customer impact
- Data-driven: every claim backed by metric
- Root cause analysis for misses
- Forward-looking: what will we do differently
- No bullet points in narrative sections — full sentences
- Appendix for supporting data and charts

### Metric Categories
- **Input Metrics**: things we control (headcount, spend, features shipped)
- **Output Metrics**: results (revenue, customer satisfaction, defect rate)
- **Leading Indicators**: predict future performance (pipeline, backlog)
- **Lagging Indicators**: confirm past performance (revenue, churn)
- **Guardrail Metrics**: things that shouldn't get worse (latency, error rate)

### Dashboard Layout Principles
- Most important KPIs at top-left (F-pattern reading)
- Group related metrics together
- Consistent color coding across all dashboards
- Mobile-friendly: stack vertically for narrow screens
- Print-friendly: fit on A4/Letter with readable font size

## Przykłady
```markdown
# WBR — Operations Team — Week 12, 2026

## Executive Summary
Throughput increased 5% WoW to 9.8K units/day, approaching Q1 target of 10K.
Defect rate remains elevated at 3.1% (target <2%) due to supplier quality issue
identified on Tuesday. Corrective action in progress — expected resolution by W14.

## KPI Scorecard
| KPI | Target | Actual | vs Last Week | Status |
|-----|--------|--------|-------------|--------|
| Throughput | 10K/day | 9.8K | ↑ +5% | 🟢 |
| Defect Rate | <2% | 3.1% | ↓ -0.5pp | 🔴 |
| Cycle Time | <24h | 22h | ↓ -8% | 🟢 |
| On-Time Delivery | >95% | 93% | ↑ +2pp | 🟡 |

## Deep Dive: Defect Rate (🔴)
Root cause: Supplier X batch #4521 had 15% defect rate (normal: 1%).
Timeline: Detected Tuesday 10:00, contained by 14:00, supplier notified.
Mitigation: Incoming inspection doubled, alternative supplier qualified by W14.

## Action Items
| # | Action | Owner | Deadline | Status |
|---|--------|-------|----------|--------|
| 1 | Supplier quality audit | @alice | W13 | In Progress |
| 2 | Automated defect detection POC | @bob | W14 | Not Started |
| 3 | Alternative supplier qualification | @carol | W14 | In Progress |
```

## Anty-wzorce
- Dashboard bez narrative (dane bez interpretacji)
- Zbyt wiele KPIs (max 7 na jednym dashboardzie)
- Brak trend (tylko snapshot — nie widać kierunku)
- Brak action items dla red/yellow KPIs
- Vanity metrics (metrics that look good but don't drive decisions)
- Inconsistent time periods (mixing WoW and MoM in same table)
- No owner on action items (accountability gap)
- Stale data without "last updated" timestamp
