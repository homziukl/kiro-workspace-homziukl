---
trigger: manual
command: "#wbr-prep"
description: "WBR preparation template — generates a structured Weekly Business Review preparation document"
globs: []
---

# WBR Preparation Template

## Activation
User types `#wbr-prep` to generate a WBR preparation template.

## Step 1: Context
Ask the user:
- Which week/period is this WBR for?
- Which organization/site/team?
- What are the key metrics tracked? (or use standard FC metrics)

## Step 2: Metric Collection
For each key metric, gather:
- Actual value this week
- Plan/target value
- Prior week value (for WoW delta)
- Prior year same week value (for YoY delta)
- 6-week trailing data if available

## Step 3: Generate Metrics Table
Build the standard metrics deck format:

```
## WBR Metrics — Week [XX] | [Organization]

### Safety
| Metric          | Actual | Plan | WoW Δ | YoY Δ | Trend | Status |
|-----------------|--------|------|-------|-------|-------|--------|
| TRIR            |        |      |       |       |       |        |
| DART            |        |      |       |       |       |        |
| Near Misses     |        |      |       |       |       |        |

### Quality
| Metric          | Actual | Plan | WoW Δ | YoY Δ | Trend | Status |
|-----------------|--------|------|-------|-------|-------|--------|
| DPMO            |        |      |       |       |       |        |
| Pick Accuracy   |        |      |       |       |       |        |

### Productivity
| Metric          | Actual | Plan | WoW Δ | YoY Δ | Trend | Status |
|-----------------|--------|------|-------|-------|-------|--------|
| UPH             |        |      |       |       |       |        |
| CPU             |        |      |       |       |       |        |

### People
| Metric          | Actual | Plan | WoW Δ | YoY Δ | Trend | Status |
|-----------------|--------|------|-------|-------|-------|--------|
| Headcount       |        |      |       |       |       |        |
| Attrition       |        |      |       |       |       |        |
| Overtime %      |        |      |       |       |       |        |
```

## Step 4: Miss Identification
For each RED or YELLOW metric:
- Prompt for root cause (5-Why analysis)
- Generate corrective action template
- Assign owner and due date
- Check for counter-metric impact

## Step 5: Action Item Review
Review carry-forward action items:
- List open AIs from previous weeks
- Flag overdue items (>2 weeks old)
- Prompt for status updates

## Step 6: Narrative Draft
Generate exception-based narrative:
- Executive summary (2-3 sentences)
- Miss narratives with root cause and corrective action
- Hit narratives for significant outperformance
- Risks and escalations
- Updated action item table

## Step 7: Review Checklist
- [ ] All metrics populated with actual, plan, WoW, YoY
- [ ] Every RED metric has 5-Why root cause
- [ ] Every miss has corrective action with owner and date
- [ ] Carry-forward AIs reviewed and updated
- [ ] Counter-metrics checked for unintended consequences
- [ ] Narrative is prose (not bullets)
- [ ] Andon cord items clearly flagged
