---
trigger: manual
command: "#budget"
description: "Budget template per type — annual, project, headcount, CapEx with variance analysis"
globs: []
---

# Budget Template

## Activation
User types `#budget` to generate a budget template.

## Step 1: Budget Type
Ask the user:
- Which type? (annual operating, project, headcount, CapEx)
- Which organization/team?
- What fiscal year or project period?
- Is this a new budget or revision of existing?

## Step 2: Budget Construction
Based on type:

### Annual Operating Budget
- Compensation (headcount × fully loaded cost)
- Infrastructure (cloud, hosting, tools)
- Software licenses and subscriptions
- Travel and events
- Training and development
- Contingency (5-10%)

### Project Budget
- Personnel costs (FTE allocation × duration)
- Technology costs (licenses, infrastructure)
- External costs (contractors, vendors)
- Implementation costs (migration, training)
- Contingency (10-15%)

### Headcount Budget
- Current headcount with fully loaded costs
- Planned hires by quarter (with ramp model)
- Backfill assumptions (attrition rate)
- Compensation adjustments (merit, promotion)

### CapEx Budget
- Equipment and hardware
- Software licenses (perpetual)
- Infrastructure buildout
- Depreciation schedule

## Step 3: Variance Framework
Set up variance tracking:
- Monthly actual vs plan comparison
- Variance thresholds (5%, 10%, 20%)
- Explanation requirements per threshold
- Reforecast triggers

## Step 4: Generate Budget
Output formatted budget with:
- Summary table (categories, amounts, % of total)
- Monthly/quarterly breakdown
- YoY comparison (if applicable)
- Assumptions documented
- Cut scenarios (-10%, -20%, -30%)
