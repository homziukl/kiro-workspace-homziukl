---
trigger: manual
command: "#team-health"
description: "Team health assessment template — engagement, burnout, psychological safety, Tuckman/Lencioni"
globs: []
---

# Team Health Assessment

## Activation
User types `#team-health` to run a team health assessment.

## Step 1: Context
Ask the user:
- Which team is being assessed?
- Team size and tenure distribution?
- Any known concerns? (attrition, burnout, conflict)
- Is this a regular check-in or triggered by an event?

## Step 2: Health Dimensions
Assess each dimension (1-5 scale):
1. Psychological Safety — can people speak up without fear?
2. Engagement — are people motivated and energized?
3. Workload — is the pace sustainable?
4. Clarity — do people know what's expected?
5. Growth — are people learning and developing?
6. Belonging — does everyone feel included?
7. Trust — do team members trust each other and their manager?
8. Purpose — does the work feel meaningful?

## Step 3: Burnout Check
Look for warning signals:
- Overtime trends (>10% consistently)
- Velocity declining for 3+ sprints
- Increased cynicism or withdrawal
- Rising sick days or late arrivals
- Attrition spike or flight risk indicators

## Step 4: Framework Application
Apply relevant framework:
- Tuckman: which stage is the team in? (Forming/Storming/Norming/Performing)
- Lencioni: which dysfunction is most present? (Trust/Conflict/Commitment/Accountability/Results)

## Step 5: Generate Report
Output team health report:
- Health radar (8 dimensions with scores and trends)
- Burnout risk assessment (green/yellow/red)
- Framework diagnosis (Tuckman stage or Lencioni dysfunction)
- Top 3 strengths to maintain
- Top 3 areas for improvement with specific actions
- Recommended follow-up cadence
