---
trigger: manual
command: "#kpi-define"
description: "KPI definition guide per business area — metric trees, input/output, counter-metrics, definition templates"
globs: []
---

# KPI Definition

## Activation
User types `#kpi-define` to define KPIs for a business area.

## Step 1: Context
Ask the user:
- Which business area? (engineering, product, sales, operations, support)
- What level? (company, department, team)
- What is the primary business objective these KPIs support?
- How many KPIs do you need? (recommend 5-7 max)

## Step 2: Metric Tree
Build the metric tree from top down:
- North Star metric (1 company-level outcome)
- Output metrics (results, lagging — 2-3 per area)
- Input metrics (actions, leading — 2-3 per output)
- Counter-metrics (guardrails — 1 per primary metric)

## Step 3: Metric Definition
For each KPI, complete the definition template:
- Name, owner, type (input/output)
- Formula (exact calculation)
- Data source (system, table, API)
- Frequency (daily/weekly/monthly)
- Target and thresholds (green/yellow/red)
- Counter-metric (what prevents gaming)
- Review forum (WBR, team standup, MBR)

## Step 4: Validation
Check each KPI against quality criteria:
- Is it actionable? (team can influence it)
- Is it measurable? (data source exists and is reliable)
- Does it have a counter-metric? (prevents gaming)
- Is it understood? (team knows the formula)
- Is it connected? (traces to strategic goal)

## Step 5: Generate KPI Sheet
Output formatted KPI definition document:
- Metric tree visualization
- Definition table for each KPI
- Dashboard mockup (metric, target, actual, trend, status)
- Review cadence and escalation thresholds
