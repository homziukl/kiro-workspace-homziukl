---
trigger: manual
command: "#cost-review"
description: "Infrastructure cost analysis and optimization — identify savings opportunities"
globs: []
---

# Cost Review Workflow

## Activation
User types `#cost-review` to analyze and optimize infrastructure costs.

## Step 1: Scope
Ask the user:
- Which cloud provider(s)? (AWS, GCP, Azure, multi-cloud)
- Which accounts/projects?
- What time period? (last month, last quarter)
- Current monthly spend (approximate)?

## Step 2: Cost Breakdown
Guide through cost analysis:
- Top 10 services by spend
- Cost by team/project (via tags)
- Month-over-month trend
- Unexpected cost spikes

## Step 3: Quick Wins
Check for immediate savings:
- [ ] Unused resources (unattached volumes, idle instances, old snapshots)
- [ ] Over-provisioned instances (CPU < 20%)
- [ ] Missing lifecycle policies (S3, logs)
- [ ] Dev/test environments running 24/7
- [ ] gp2 → gp3 EBS migration
- [ ] Graviton/ARM instance availability

## Step 4: Commitment Analysis
Evaluate commitment options:
- Current RI/Savings Plan coverage
- Steady-state baseline (suitable for commitment)
- Recommended commitment level and term
- Expected savings vs current on-demand

## Step 5: Generate Report
Create cost optimization report:
- Executive summary (current spend, savings potential)
- Quick wins with estimated savings
- Medium-term optimizations (architecture changes)
- Commitment recommendations
- Action items with owners and timelines
