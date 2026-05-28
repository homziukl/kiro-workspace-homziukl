---
trigger: manual
command: "#meeting-audit"
description: "Calendar analysis and optimization — meeting time, fragmentation, deep work recovery"
globs: []
---

# Meeting Audit

## Activation
User types `#meeting-audit` to analyze and optimize their calendar.

## Step 1: Data Collection
Ask the user:
- What period to analyze? (last 2 weeks recommended)
- Typical work hours? (e.g., 8am-5pm)
- What is your role? (IC, manager, director — affects meeting targets)

## Step 2: Meeting Categorization
Categorize all meetings:
- 1:1s (direct reports, manager, peers)
- Team ceremonies (standup, retro, planning)
- Cross-functional (collaboration with other teams)
- Status updates (could these be async?)
- Ad-hoc / unplanned
- External (customers, vendors)

## Step 3: Analysis
Calculate key metrics:
- Total meeting hours per week
- % of work time in meetings (target: IC <30%, manager <50%)
- Longest meeting-free block (target: >2 hours)
- Number of context switches per day
- Meetings without agenda (candidates for elimination)
- Recurring meetings with low value (candidates for reduction)

## Step 4: Optimization Recommendations
For each category, recommend:
- Eliminate: meetings with no clear purpose or decision
- Convert to async: status updates → Slack/email
- Shorten: 60min → 30min, 30min → 15min
- Consolidate: combine related meetings
- Reschedule: cluster meetings, protect deep work blocks
- Decline: meetings where you're optional

## Step 5: Generate Report
Output meeting audit report:
- Current state metrics (hours, %, fragmentation)
- Category breakdown with time allocation
- Specific recommendations (eliminate, shorten, convert)
- Target state metrics (projected improvement)
- Implementation plan (which changes to make first)
