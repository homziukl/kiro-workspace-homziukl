---
name: "Dashboard Narrative"
version: "1.0.0"
description: "Executive storytelling, metric commentary (what/why/so what/now what), exception-based reporting, trend narrative"
tags:
  - dashboard
  - narrative
  - metric-commentary
  - executive-reporting
  - exception-based
  - data-storytelling
---

# Dashboard Narrative

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz komentarz do metryk w WBR/MBR/QBR
- Tworzysz executive dashboard z narrative overlay
- Stosujesz exception-based reporting (komentuj tylko odchylenia)
- Budujesz trend narrative (co się zmienia i dlaczego)
- Przygotowujesz metric commentary dla leadership (`#metric-narrative`)

## Instrukcje

### Narrative Framework: What → Why → So What → Now What
```
For every metric that needs commentary:

WHAT:   "DPMO increased from 1,200 to 1,850 WoW (+54%)"
WHY:    "Root cause: new product launch with insufficient training"
SO WHAT: "At this rate, Q2 quality target of <1,000 DPMO is at risk"
NOW WHAT: "Corrective action: intensive training program starting Monday,
          expected to reduce DPMO to <1,200 within 2 weeks"
```

### Exception-Based Reporting
Only narrate metrics that need attention:

```
Status thresholds:
🟢 GREEN: metric within 5% of target — no commentary needed
🟡 YELLOW: metric 5-15% off target — brief explanation + action
🔴 RED: metric >15% off target — full What/Why/So What/Now What
⬆️ OUTPERFORM: metric >10% above target — brief highlight + sustainability
```

Rules:
- Do NOT narrate green metrics (waste of leadership time)
- Start with RED metrics (most critical)
- Then YELLOW, then notable outperformance
- Keep each narrative to 2-4 sentences maximum

### Trend Narrative
Look beyond single data points:
```
Trend patterns to identify:
- Sustained improvement (3+ weeks trending positive)
- Sustained degradation (3+ weeks trending negative)
- Seasonal pattern (same period last year showed similar)
- Step change (sudden shift, likely caused by specific event)
- Regression to mean (spike/dip returning to normal)

Narrative: "DPMO has trended downward for 4 consecutive weeks
(1,850 → 1,600 → 1,350 → 1,100), driven by the training program
launched on [date]. At this trajectory, we expect to hit our
Q2 target of <1,000 by Week 22."
```

### Executive Dashboard Layout
```markdown
## [Organization] Dashboard — Week [XX]

### Executive Summary (2-3 sentences)
[Overall health statement. Key wins. Key risks.]

### Metrics at a Glance
| Category | Metric | Actual | Target | Status | Trend |
|----------|--------|--------|--------|--------|-------|
| Safety | TRIR | 0.8 | 1.0 | 🟢 | ↓ improving |
| Quality | DPMO | 1,100 | 1,000 | 🟡 | ↓ improving |
| Delivery | On-time | 94% | 98% | 🔴 | → flat |
| People | Attrition | 12% | 10% | 🟡 | ↑ worsening |

### Exception Narratives
**🔴 On-time Delivery (94% vs 98% target)**
What: On-time delivery missed target by 4pp for the third consecutive week.
Why: Supplier delays on component X affecting 3 product lines.
So What: Risk of customer escalation; 2 enterprise accounts flagged concern.
Now What: Dual-sourcing initiated; backup supplier onboarded by Week 24.
Owner: [Name] | Due: [Date]

**🟡 DPMO (1,100 vs 1,000 target)**
Trending positive — 4-week improvement from 1,850. Training program
showing results. On track to hit target by Week 22.
```

### Andon Cord Items
Flag items requiring immediate leadership attention:
```markdown
### 🚨 Andon Cord
- [Critical issue requiring immediate decision or resource allocation]
- Format: Issue → Impact → Ask (what do you need from leadership?)
```

## Przykłady

### Example: WBR metric commentary
```
"Deployment frequency increased from 3 to 7 per week (+133% WoW),
driven by the new CI/CD pipeline launched in Week 18. This is the
highest deployment rate in 6 months. Counter-metric check: change
failure rate remained stable at 4.2% (target: <5%), confirming
that increased velocity is not compromising quality."
```

### Example: Bad vs good narrative
```
BAD: "Revenue was $2.1M this month."
(So what? Is that good or bad? Why? What's next?)

GOOD: "Revenue reached $2.1M, missing the $2.3M target by 8.7%.
The shortfall is attributed to delayed enterprise deal closure
(2 deals slipped from June to July, combined value $280K).
Both deals are in final legal review with expected close by July 15.
July forecast adjusted to $2.5M to absorb the slip."
```

## Anty-wzorce

1. **Narrate everything**: commenting on every green metric — fix: exception-based, only RED/YELLOW
2. **What without Why**: "metric went up" without root cause — fix: always include Why and Now What
3. **Data dump**: tables without interpretation — fix: narrative overlay on every dashboard
4. **No trend context**: single data point without history — fix: show 6-week trailing, WoW, YoY
5. **Passive voice**: "it was observed that..." — fix: direct, active voice with owner
6. **No action items**: identifying problems without corrective actions — fix: every RED has owner + due date
7. **Burying bad news**: hiding misses in footnotes — fix: lead with RED metrics, be transparent
8. **Vanity narrative**: celebrating easy wins, ignoring hard misses — fix: balanced, honest commentary
