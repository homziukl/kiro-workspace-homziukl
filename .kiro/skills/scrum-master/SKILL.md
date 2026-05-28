---
name: "Scrum Master"
version: "1.0.0"
description: "Sprint ceremonies, velocity tracking, burndown/burnup charts, impediment removal, and team health monitoring"
tags:
  - scrum
  - agile
  - sprint
  - velocity
  - burndown
  - retrospective
  - project-management
---

# Scrum Master

## Kiedy używać
Aktywuj ten skill gdy:
- Planujesz lub facilitatujesz sprint ceremonies (planning, daily, review, retro)
- Śledzisz velocity i tworzysz burndown/burnup charts
- Identyfikujesz i usuwasz impediments blokujące zespół
- Monitorujesz team health i dynamics
- Coachujesz zespół w Scrum practices
- Przygotowujesz sprint review lub retrospective

## Instrukcje

### Sprint Planning
1. Input: refined backlog with estimated stories, team capacity, sprint goal
2. Capacity: available days × focus factor (typically 0.6-0.8) = sprint capacity in story points
3. Sprint goal: one clear, measurable objective — not a list of stories
4. Story selection: pull from top of backlog until capacity reached, ensure sprint goal alignment
5. Task breakdown: each story decomposed into tasks (2-8 hours each), identify dependencies
6. Definition of Done: review DoD before committing — every story must meet DoD to count
7. Commitment: team commits to sprint goal, not individual stories — goal > scope
8. Timebox: 2 hours per sprint week (e.g., 4h for 2-week sprint)

### Daily Standup
1. Timebox: 15 minutes, same time/place daily, standing preferred
2. Three questions: What did I complete? What will I work on? Any blockers?
3. Focus: synchronization, not status reporting — talk to each other, not to Scrum Master
4. Blockers: capture immediately, assign owner, resolve within 24 hours
5. Parking lot: detailed discussions after standup, not during
6. Walking the board: alternative format — go through board right-to-left, focus on flow

### Sprint Review
1. Purpose: inspect the increment, gather feedback, adapt the backlog
2. Demo: show working software, not slides — stakeholders interact with the product
3. Metrics: velocity achieved vs planned, stories completed vs committed, sprint goal met?
4. Feedback: structured feedback from stakeholders, capture as backlog items
5. Backlog update: reprioritize based on feedback, add new items discovered
6. Timebox: 1 hour per sprint week

### Sprint Retrospective
1. Purpose: inspect the process, identify improvements, create action items
2. Formats: Start/Stop/Continue, 4Ls (Liked/Learned/Lacked/Longed for), Sailboat, Mad/Sad/Glad
3. Safety check: anonymous 1-5 rating — if below 3, address psychological safety first
4. Action items: max 3 per retro, each with owner and deadline, track in next sprint
5. Follow-up: review previous retro actions at start — did we actually improve?
6. Timebox: 45 min per sprint week

### Velocity Tracking
1. Velocity = sum of story points completed (meeting DoD) per sprint
2. Track last 6-8 sprints for reliable average — ignore first 2-3 sprints of new team
3. Use range (low/avg/high) for forecasting, not single number
4. Velocity is a planning tool, NOT a performance metric — never compare teams
5. Trends matter more than absolutes — declining velocity signals problems
6. Normalize for team changes: velocity per person is meaningless, track team velocity

### Burndown / Burnup Charts
1. Burndown: remaining work (story points) vs time — shows if on track to complete sprint
2. Burnup: completed work vs total scope — shows both progress AND scope changes
3. Ideal line: straight line from total to zero — actual should track close to ideal
4. Red flags: flat line (blocked), sudden drop (story splitting), scope increase mid-sprint
5. Update daily after standup — visible to entire team on information radiator

### Impediment Removal
1. Capture: any blocker preventing team from delivering — technical, organizational, external
2. Classify: team-solvable (resolve in standup) vs external (escalate immediately)
3. Track: impediment backlog with owner, date raised, status, resolution date
4. Escalate: if not resolved within 24h, escalate to management with impact assessment
5. Patterns: recurring impediments signal systemic issues — address root cause, not symptoms
6. Metrics: average impediment resolution time, # open impediments, aging

### Team Health
1. Team health check: regular assessment of team dynamics (monthly or quarterly)
2. Dimensions: psychological safety, collaboration, technical practices, fun, learning, mission
3. Spotify model: traffic light (green/yellow/red) + trend arrow (up/flat/down) per dimension
4. Happiness index: simple 1-5 anonymous survey at end of each sprint
5. Action: low scores trigger focused improvement — don't ignore signals
6. Celebrate: recognize improvements and achievements — positive reinforcement

## Przykłady

### Sprint planning output
```
## Sprint 14 — "Payment Flow Optimization"

Sprint Goal: Reduce checkout abandonment by 15% through payment UX improvements

Capacity: 5 devs × 10 days × 0.7 focus = 35 story points
Committed: 32 story points (8 stories)

| # | Story | Points | Owner | Dependencies |
|---|-------|--------|-------|-------------|
| 1 | One-click checkout for returning users | 8 | Anna | Auth service API |
| 2 | Apple Pay integration | 5 | Marek | Payment gateway config |
| 3 | Error message improvements | 3 | Kasia | UX designs (ready) |
| 4 | Loading skeleton for payment form | 2 | Tomek | None |
| 5 | Payment retry with exponential backoff | 5 | Anna | None |
| 6 | A/B test framework for checkout | 5 | Marek | Feature flag service |
| 7 | Analytics events for payment funnel | 2 | Kasia | None |
| 8 | Accessibility audit fixes (payment) | 2 | Tomek | Audit report (ready) |

Risks: Apple Pay sandbox access (Marek to verify Day 1)
```

### Retrospective action items
```
## Sprint 13 Retro — Action Items

1. [PROCESS] Code reviews taking >2 days → implement 4-hour SLA for first review
   Owner: Tech Lead | Deadline: Sprint 14 Day 1 | Measure: avg review time

2. [TECHNICAL] Flaky tests blocking deployments → dedicate 3 points next sprint to fix top 5
   Owner: Anna | Deadline: Sprint 14 | Measure: # flaky test failures/week

3. [COMMUNICATION] Unclear acceptance criteria → PO to add examples to every story before planning
   Owner: Product Owner | Deadline: ongoing | Measure: # stories returned in review
```

## Anty-wzorce

1. **Velocity as KPI**: using velocity to measure team performance or compare teams — fix: velocity is for planning only
2. **Sprint scope creep**: adding stories mid-sprint — fix: protect sprint commitment, new items go to backlog
3. **Zombie standup**: going through motions without real communication — fix: walk the board, focus on blockers
4. **Retro without action**: great discussion, no follow-through — fix: max 3 actions with owners and deadlines
5. **Story point inflation**: teams inflating estimates to look productive — fix: focus on outcomes, not velocity
6. **Scrum Master as project manager**: SM directing work instead of facilitating — fix: team self-organizes, SM removes impediments
7. **Skipping retrospectives**: "we're too busy to improve" — fix: retro is the most important ceremony
8. **Individual velocity tracking**: measuring individual story points — fix: Scrum is a team sport
