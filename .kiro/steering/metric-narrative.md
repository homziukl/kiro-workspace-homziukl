---
trigger: manual
command: "#metric-narrative"
description: "Metric narrative generation — What/Why/So What/Now What commentary for dashboards and reviews"
globs: []
---

# Metric Narrative

## Activation
User types `#metric-narrative` to generate metric commentary.

## Step 1: Data Input
Ask the user:
- Which metrics need commentary?
- Provide: metric name, actual value, target, prior period, trend
- Which review is this for? (WBR, MBR, QBR, board)

## Step 2: Status Classification
For each metric, classify:
- GREEN (within 5% of target): no commentary needed
- YELLOW (5-15% off target): brief explanation + action
- RED (>15% off target): full What/Why/So What/Now What
- OUTPERFORM (>10% above target): brief highlight

## Step 3: Generate Narratives
For RED metrics, write full narrative:
- WHAT: state the metric, actual vs target, delta
- WHY: root cause analysis (data-driven, not speculation)
- SO WHAT: business impact if trend continues
- NOW WHAT: corrective action with owner and deadline

For YELLOW metrics: 2-sentence explanation + planned action
For OUTPERFORM: 1-2 sentences on what drove the result

## Step 4: Executive Summary
Generate 2-3 sentence executive summary:
- Overall health statement
- Key risk (biggest RED metric)
- Key win (biggest outperformance)

## Step 5: Assemble Dashboard Narrative
Output formatted narrative overlay:
- Executive summary
- Metrics at a glance table (status, trend)
- Exception narratives (RED first, then YELLOW)
- Andon cord items (if any require leadership decision)
- Action item summary with owners and dates
