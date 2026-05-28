---
name: "Kanban Flow"
version: "1.0.0"
description: "WIP limits, lead/cycle time optimization, cumulative flow diagrams, bottleneck identification, and pull-based flow"
tags:
  - kanban
  - agile
  - wip-limits
  - cycle-time
  - flow
  - project-management
---

# Kanban Flow

## Kiedy używać
Aktywuj ten skill gdy:
- Wdrażasz lub optymalizujesz Kanban board dla zespołu
- Analizujesz flow metrics (lead time, cycle time, throughput)
- Identyfikujesz bottlenecks w procesie delivery
- Ustawiasz lub dostrajasz WIP limits
- Tworzysz cumulative flow diagrams (CFD)
- Przechodzisz z Scrum na Kanban lub wdrażasz Scrumban

## Instrukcje

### Kanban Board Design
1. Columns represent workflow stages: Backlog → Ready → In Progress → Review → Testing → Done
2. Each column has explicit WIP limit — total items allowed at that stage
3. Swimlanes for work types: expedite (top), standard, maintenance (bottom)
4. Card design: title, assignee, class of service, age indicator, blocked flag
5. Policies: explicit entry/exit criteria for each column — written on the board
6. Pull system: work is pulled from left when capacity opens, never pushed right

### WIP Limits
1. Start with: team size × 1.5 for "In Progress" column (e.g., 5 devs → WIP 7-8)
2. Total system WIP: sum of all column limits — lower = faster flow
3. Adjust based on data: if items age in a column, WIP is too high; if column is often empty, WIP may be too low
4. WIP limit includes blocked items — blocked work still consumes capacity
5. Expedite lane: 1 item max, bypasses WIP limits, reserved for true emergencies
6. "Stop starting, start finishing" — when at WIP limit, help finish existing work before pulling new

### Flow Metrics
1. Lead time: calendar time from request to delivery (customer perspective)
2. Cycle time: calendar time from work started to work done (team perspective)
3. Throughput: number of items completed per time period (items/week)
4. Little's Law: Avg Lead Time = WIP / Throughput — fundamental relationship
5. Track percentiles (50th, 85th, 95th) not averages — averages hide variability
6. Service Level Expectation (SLE): "85% of items completed within 12 days"

### Cumulative Flow Diagram (CFD)
1. X-axis: time (days/weeks), Y-axis: cumulative count of items per stage
2. Band width = WIP at that stage — widening band = growing WIP = problem
3. Horizontal distance between bands = approximate lead time
4. Flat top band = no new items entering — starvation
5. Converging bands = items completing faster than entering — healthy
6. Diverging bands = items entering faster than completing — unsustainable

### Bottleneck Identification
1. Bottleneck = stage with highest WIP relative to throughput
2. Symptoms: items queuing before the stage, downstream stages starved
3. Theory of Constraints: improve the bottleneck first — improving non-bottlenecks is waste
4. Common bottlenecks: code review (too few reviewers), testing (manual), deployment (complex)
5. Resolution: add capacity, reduce batch size, automate, simplify, or split the stage
6. After fixing one bottleneck, the next slowest stage becomes the new bottleneck — continuous improvement

### Classes of Service
1. Expedite: critical business impact, bypass WIP, immediate attention (max 1 at a time)
2. Fixed date: external deadline, schedule backwards, monitor closely
3. Standard: normal priority, FIFO within class, bulk of work
4. Intangible: technical debt, improvements — allocate capacity (e.g., 20%), don't let it starve

## Przykłady

### Kanban board with WIP limits
```
| Backlog | Ready [3] | Dev [4] | Review [2] | Test [2] | Done |
|---------|-----------|---------|------------|----------|------|
| Story A | Story D   | Story F | Story H    | Story J  | ...  |
| Story B | Story E   | Story G | Story I    |          |      |
| Story C |           | Story K |            |          |      |
|         |           | Story L |            |          |      |

⚠️ Dev column at WIP limit (4/4) — pull from Review/Test before starting new work
```

### Flow metrics dashboard
```
## Kanban Metrics — Week 12

| Metric              | This Week | Last Week | Trend | Target |
|---------------------|-----------|-----------|-------|--------|
| Throughput           | 8 items   | 6 items   | ↑     | 7/week |
| Avg Cycle Time       | 4.2 days  | 5.1 days  | ↑     | <5 days|
| 85th % Cycle Time    | 8 days    | 9 days    | ↑     | <10 d  |
| WIP (avg)            | 9         | 11        | ↑     | <10    |
| Blocked items        | 1         | 3         | ↑     | 0      |
| Items > SLE (12 days)| 0         | 2         | ↑     | 0      |
```

## Anty-wzorce

1. **Kanban = no rules**: treating Kanban as "do whatever" — fix: Kanban has explicit policies, WIP limits, and metrics
2. **Ignoring WIP limits**: "just this one exception" repeatedly — fix: WIP limits are non-negotiable, fix the system instead
3. **Push not pull**: managers assigning work instead of team pulling — fix: team pulls when capacity opens
4. **No metrics**: running Kanban without tracking flow — fix: measure lead time, cycle time, throughput weekly
5. **Cherry-picking**: skipping hard items for easy wins — fix: FIFO within class of service, address aging items
6. **Infinite backlog**: backlog growing without pruning — fix: regular backlog grooming, archive stale items
7. **Blocked and forgotten**: items blocked for days without action — fix: daily blocker review, escalation after 24h
8. **One-size WIP**: same WIP limit regardless of team changes — fix: adjust WIP when team size or composition changes
