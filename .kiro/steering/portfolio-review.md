---
trigger: manual
command: "#portfolio-review"
description: "Portfolio health report generation — prioritization, resource allocation, investment mix, rebalancing"
globs: []
---

# Portfolio Review Workflow

## Activation
User types `#portfolio-review` to generate a portfolio health report.

## Step 1: Portfolio Context
Ask the user:
- Which portfolio/organization is this for?
- What time period? (quarterly review, annual planning, ad-hoc)
- How many active initiatives?
- What is the strategic focus? (growth, efficiency, transformation)

## Step 2: Initiative Inventory
For each active initiative, gather:
- Name, owner, status (RAG)
- Investment category: Run / Grow / Transform
- Current progress vs plan (% complete, milestone status)
- Resource allocation (FTE or % of capacity)
- Expected business value / ROI

## Step 3: Portfolio Health Assessment
Generate health dashboard:
- Status distribution: % Green / Yellow / Red
- Investment mix: actual vs target (Run/Grow/Transform)
- Resource utilization: allocated vs available
- Aging: initiatives in progress > expected duration
- Value delivery: cumulative value vs plan

## Step 4: Prioritization Review
Apply prioritization framework:
- WSJF scoring for pending initiatives
- Stack rank active initiatives by strategic value
- Identify candidates for acceleration, continuation, or termination
- Flag initiatives with declining ROI or strategic misalignment

## Step 5: Rebalancing Recommendations
Based on analysis:
- Initiatives to stop (with rationale and transition plan)
- Initiatives to accelerate (with resource requirements)
- New initiatives to start (from pipeline)
- Resource reallocation proposals
- Investment mix adjustments

## Step 6: Report Generation
Assemble portfolio health report:
- Executive summary (3 sentences)
- Portfolio dashboard (status, investment mix, utilization)
- Initiative-level status table
- Top risks across portfolio
- Rebalancing recommendations with impact analysis
- Decisions needed from leadership
