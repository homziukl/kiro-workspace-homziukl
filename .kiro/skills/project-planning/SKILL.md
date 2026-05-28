---
name: "Project Planning"
version: "1.0.0"
description: "WBS, critical path method, Gantt charts, resource allocation, dependency management, and milestone tracking"
tags:
  - project-planning
  - wbs
  - gantt
  - critical-path
  - milestones
  - dependencies
  - project-management
---

# Project Planning

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz plan projektu od zera (scope, timeline, resources)
- Budujesz Work Breakdown Structure (WBS)
- Identyfikujesz critical path i zarządzasz dependencies
- Tworzysz Gantt chart lub timeline projektu
- Alokujesz zasoby i planujesz capacity
- Definiujesz milestones i success criteria

## Instrukcje

### Work Breakdown Structure (WBS)
1. Start from deliverables, not activities — "what" before "how"
2. 100% rule: WBS must capture 100% of project scope — nothing outside, nothing missing
3. Decompose to work packages: 8-80 hour rule (min 1 day, max 2 weeks of effort)
4. Numbering: hierarchical (1.0, 1.1, 1.1.1) — enables traceability
5. Each work package has: owner, estimated effort, dependencies, acceptance criteria
6. WBS dictionary: detailed description of each element — prevents scope ambiguity
7. Validate: review with team and stakeholders — "is anything missing?"

### Critical Path Method (CPM)
1. List all activities with duration estimates and dependencies
2. Forward pass: calculate earliest start (ES) and earliest finish (EF) for each activity
3. Backward pass: calculate latest start (LS) and latest finish (LF) from project end date
4. Float/slack = LS - ES = LF - EF — activities with zero float are on the critical path
5. Critical path = longest path through the network — determines minimum project duration
6. Crashing: add resources to critical path activities to shorten duration (cost trade-off)
7. Fast-tracking: overlap sequential critical path activities (risk trade-off)

### Gantt Charts
1. X-axis: timeline (days/weeks/months), Y-axis: activities/work packages
2. Bars show duration, diamonds show milestones, arrows show dependencies
3. Color coding: on track (green), at risk (yellow), behind (red), completed (blue)
4. Baseline: save original plan as baseline — compare actual vs planned
5. Resource view: show who is assigned to what, identify overallocation
6. Update frequency: weekly for active projects, daily during critical phases

### Resource Allocation
1. Resource calendar: availability per person (vacations, part-time, shared resources)
2. Skill matrix: map required skills to available team members
3. Loading: max 80% allocation per person — leave buffer for meetings, support, unexpected
4. Leveling: resolve overallocation by shifting non-critical activities (use float)
5. Smoothing: reduce resource peaks without extending project duration
6. Shared resources: explicit agreements on allocation %, escalation path for conflicts

### Dependency Management
1. Types: Finish-to-Start (FS, most common), Start-to-Start (SS), Finish-to-Finish (FF), Start-to-Finish (SF)
2. Internal: within team control — manage through planning and communication
3. External: outside team control (other teams, vendors, approvals) — highest risk, track actively
4. Lead: overlap activities (negative lag) — start successor before predecessor finishes
5. Lag: mandatory delay between activities (e.g., curing time, approval wait)
6. Dependency board: visual tracking of all external dependencies with status and owner

### Milestone Planning
1. Milestones are zero-duration checkpoints — they mark completion, not work
2. Types: project milestones (internal), contractual milestones (external), phase gates
3. Each milestone has: date, acceptance criteria, responsible person, verification method
4. Milestone chart: simplified view for executives — dates and status only
5. Buffer: place milestones 10-15% before actual deadlines — absorb delays
6. Review: milestone review meeting with stakeholders — go/no-go decision

## Przykłady

### WBS example
```
## WBS — E-Commerce Platform Redesign

1.0 Project Management
  1.1 Project charter and kickoff
  1.2 Weekly status reporting
  1.3 Risk management
  1.4 Project closure

2.0 Discovery & Design
  2.1 User research (interviews, surveys)
  2.2 Competitive analysis
  2.3 UX wireframes
  2.4 UI design (high-fidelity mockups)
  2.5 Design review and approval

3.0 Backend Development
  3.1 API architecture design
  3.2 Product catalog service
  3.3 Order management service
  3.4 Payment integration
  3.5 Search and filtering

4.0 Frontend Development
  4.1 Component library setup
  4.2 Product listing pages
  4.3 Product detail page
  4.4 Cart and checkout flow
  4.5 User account pages

5.0 Testing & QA
  5.1 Test plan creation
  5.2 Unit and integration testing
  5.3 E2E testing
  5.4 Performance testing
  5.5 UAT with stakeholders

6.0 Deployment & Launch
  6.1 Infrastructure setup
  6.2 Data migration
  6.3 Staged rollout (10% → 50% → 100%)
  6.4 Monitoring and alerting
  6.5 Post-launch review
```

### Milestone chart
```
## Key Milestones — E-Commerce Redesign

| # | Milestone                  | Target Date | Status | Owner   |
|---|---------------------------|-------------|--------|---------|
| M1| Discovery complete         | Mar 15      | ✅ Done | PM      |
| M2| Design approved            | Apr 05      | ✅ Done | Design  |
| M3| API contracts finalized    | Apr 12      | 🟡 Risk | Backend |
| M4| MVP feature complete       | May 20      | ⬜ Open | Dev Lead|
| M5| QA sign-off               | Jun 03      | ⬜ Open | QA Lead |
| M6| Production launch          | Jun 15      | ⬜ Open | PM      |
```

## Anty-wzorce

1. **Planning without team input**: PM creates plan in isolation — fix: collaborative planning with the people doing the work
2. **No WBS**: jumping to Gantt without decomposition — fix: WBS first, then schedule
3. **Ignoring dependencies**: assuming parallel execution — fix: map all dependencies, especially external
4. **100% resource allocation**: no buffer for reality — fix: max 80% allocation, plan for the unexpected
5. **Plan once, never update**: treating the plan as static — fix: replan weekly, compare to baseline
6. **Milestone without criteria**: "Phase 2 complete" with no definition — fix: explicit acceptance criteria per milestone
7. **Critical path ignorance**: not knowing which activities drive the timeline — fix: calculate and monitor critical path
8. **Optimistic estimates only**: no range or contingency — fix: three-point estimates (optimistic, likely, pessimistic)
