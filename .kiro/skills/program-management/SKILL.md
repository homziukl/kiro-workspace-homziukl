---
name: "Program Management"
version: "1.0.0"
description: "Cross-team dependencies, PI planning, milestone tracking, program risk management, and status reporting"
tags:
  - program-management
  - dependencies
  - milestones
  - cross-team
  - coordination
  - project-management
---

# Program Management

## Kiedy używać
Aktywuj ten skill gdy:
- Koordynujesz wiele zespołów pracujących nad wspólnym celem
- Zarządzasz cross-team dependencies i integration points
- Śledzisz program-level milestones i roadmap
- Identyfikujesz i zarządzasz program-level risks
- Tworzysz program status reports dla leadership
- Planujesz Program Increment lub release across teams

## Instrukcje

### Cross-Team Dependency Management
1. Dependency board: visual map of all inter-team dependencies with status
2. Classify: hard (blocking, must resolve) vs soft (nice-to-have, can work around)
3. Each dependency: provider team, consumer team, description, due date, status, risk level
4. Sync cadence: weekly Scrum of Scrums or program sync — focus on dependencies and blockers
5. Early warning: flag dependencies at risk >1 week before due date — time to find alternatives
6. Minimize: reduce dependencies through API contracts, decoupled architecture, clear interfaces
7. Escalation: unresolved dependencies >48h escalate to program manager → sponsor

### Program Milestone Tracking
1. Program milestones: integration points where multiple teams' work must come together
2. Milestone types: technical (API ready), business (feature complete), external (regulatory approval)
3. Tracking: milestone dashboard with planned date, forecast date, actual date, variance, owner
4. Health: Green (on track), Yellow (at risk, <1 week slip), Red (>1 week slip or blocked)
5. Dependency chain: milestones linked to show critical path across teams
6. Buffer: program milestones have 1-2 week buffer before external commitments

### Program Risk Management
1. Program risks: risks that span multiple teams or affect the entire program
2. Sources: cross-team dependencies, shared resources, integration complexity, external factors
3. ROAM: Resolved (no longer a risk), Owned (assigned, being mitigated), Accepted (acknowledged), Mitigated (actions reducing impact)
4. Risk review: dedicated agenda item in every program sync — top 5 risks visible
5. Escalation: program risks that need leadership decision escalated within 24h
6. Aggregate: roll up team-level risks that have program impact

### Program Status Reporting
1. Audience: leadership, sponsors, steering committee — executive-level communication
2. Structure: overall RAG → executive summary → milestone status → risks → dependencies → decisions needed
3. RAG rules: Green = all milestones on track; Yellow = 1+ milestones at risk with mitigation; Red = milestone missed or critical blocker
4. Frequency: weekly during active delivery, bi-weekly during planning phases
5. Decisions needed: clearly state what you need from leadership — don't just inform, request action
6. Metrics: program velocity, milestone hit rate, dependency resolution time, defect trends

### Program Increment Planning
1. Pre-PI: align teams on program vision, priorities, and architecture
2. During PI: teams plan together, negotiate dependencies, commit to objectives
3. Program board: visual representation of features, dependencies, and milestones across teams
4. Integration points: define when and how teams' work comes together — test early
5. Capacity: aggregate team capacities, identify bottlenecks, balance load
6. Confidence vote: program-level confidence in achieving PI objectives

## Przykłady

### Dependency board
```
## Program Dependencies — PI 6

| ID | Provider | Consumer | Description | Due | Status | Risk |
|----|----------|----------|-------------|-----|--------|------|
| D1 | Team Alpha | Team Beta | Auth API v2 endpoints | Apr 15 | 🟢 On track | Low |
| D2 | Team Beta | Team Gamma | Order events schema | Apr 20 | 🟡 At risk | Med |
| D3 | Platform | All teams | K8s cluster upgrade | Apr 10 | 🟢 Done | — |
| D4 | Team Gamma | Team Alpha | Inventory sync API | May 01 | 🔴 Blocked | High |
| D5 | External | Team Beta | Payment gateway cert | Apr 25 | 🟡 Pending | Med |

Blocked: D4 — Gamma team needs architecture decision on sync vs async.
Action: Architecture review scheduled Apr 8, decision by Apr 9.
```

### Program status report
```
## Program Status — Week 14 | Customer Platform v3

Overall: 🟡 AMBER

Executive Summary: 4 of 6 workstreams on track. Order management
delayed 1 week due to dependency on inventory API (resolution in progress).
Payment integration ahead of schedule. Go-live date holds with current mitigation.

| Workstream | Status | Milestone | Forecast | Variance |
|-----------|--------|-----------|----------|----------|
| Auth/SSO | 🟢 | API complete | Apr 15 | On track |
| Orders | 🟡 | Integration | Apr 28 | +5 days |
| Payments | 🟢 | Stripe live | Apr 20 | -3 days |
| Search | 🟢 | Elastic ready | Apr 22 | On track |
| Frontend | 🟡 | Beta release | May 05 | +2 days |
| Data Migration | 🟢 | Rehearsal done | May 10 | On track |

Decision needed: Approve async approach for inventory sync (saves 1 week).
```

## Anty-wzorce

1. **Program manager as bottleneck**: all communication flows through PM — fix: enable direct team-to-team communication
2. **Dependency denial**: "we don't have dependencies" — fix: explicit dependency mapping at PI Planning
3. **Status theater**: green status until suddenly red — fix: honest early warning, yellow before red
4. **Meeting overload**: too many coordination meetings — fix: async updates + focused sync on blockers only
5. **No integration testing**: teams work in isolation until the end — fix: continuous integration, early integration points
6. **Scope creep at program level**: adding features without adjusting timeline — fix: scope changes go through program change control
7. **Ignoring team autonomy**: program dictating how teams work — fix: program defines what and when, teams decide how
8. **No retrospective at program level**: only team retros — fix: program-level I&A after each PI
