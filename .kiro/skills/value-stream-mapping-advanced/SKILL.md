---
name: "Value Stream Mapping Advanced"
version: "1.0.0"
description: "Current/future state maps, information flow analysis, lead time reduction, and takt time calculation"
tags:
  - value-stream-mapping
  - vsm
  - lead-time
  - takt-time
  - lean
  - waste-elimination
  - kaizen
---

# Value Stream Mapping Advanced

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz current state lub future state value stream map
- Analizujesz information flow obok material flow
- Obliczasz takt time i balansujesz linie produkcyjne
- Identyfikujesz waste i opportunities for lead time reduction
- Planujesz transformation od current state do future state
- Stosujesz VSM do procesów usługowych lub software delivery

## Instrukcje

### Current State Mapping
1. Scope: define start and end points — door-to-door or supplier-to-customer
2. Walk the process: physically follow the product/work item from end to start (reverse order)
3. Data boxes per step: cycle time (C/T), changeover time (C/O), uptime, batch size, # operators, quality rate
4. Inventory triangles: count WIP between each step — inventory = waiting = waste
5. Information flow: how does each step know what to do next? Push (schedule) vs pull (signal)
6. Timeline: process time (value-adding) on bottom, wait time on top — sum each
7. Key metrics: total lead time, total process time, % value-adding time (PCE = process time / lead time)
8. Draw by hand first: pencil and paper at the Gemba, not in a conference room

### Future State Design
1. Takt time: available production time / customer demand — sets the pace
2. Continuous flow: connect steps that can flow without interruption — eliminate inventory between them
3. Supermarket pull: where continuous flow isn't possible, use pull system with defined max inventory
4. Pacemaker process: single point in the stream that receives the production schedule — everything else pulls
5. Level the mix (Heijunka): produce every product every day/shift — reduce batch sizes
6. Level the volume: smooth demand variation — avoid peaks and valleys
7. Kaizen bursts: mark improvement opportunities on the map — prioritize by impact
8. Implementation plan: phased approach from current to future state with milestones

### Information Flow Analysis
1. Production control: how are orders received, processed, and communicated to the floor?
2. Scheduling: centralized (MRP push) vs decentralized (Kanban pull) — pull is preferred
3. Forecast vs actual: how accurate is demand forecasting? Bullwhip effect?
4. Electronic vs manual: information delays add to lead time — automate where possible
5. Feedback loops: how quickly does quality/delivery information flow back upstream?
6. Decision points: where are approvals needed? Can they be eliminated or automated?

### Lead Time Reduction
1. PCE (Process Cycle Efficiency) = value-adding time / total lead time — typically 1-5% in most processes
2. Target: improve PCE by eliminating wait time, not by speeding up value-adding steps
3. Batch size reduction: smaller batches = shorter lead time (Little's Law)
4. Queue elimination: FIFO lanes instead of random piles — first in, first out
5. Parallel processing: identify steps that can happen simultaneously instead of sequentially
6. Constraint focus: improve the bottleneck first — everything else is secondary

### Takt Time Calculation
1. Takt time = available time per period / customer demand per period
2. Example: 480 min/shift - 30 min breaks = 450 min available; demand = 450 units → takt = 1 min/unit
3. Cycle time < takt time: process can meet demand (with buffer)
4. Cycle time > takt time: process cannot meet demand — bottleneck
5. Balance: redistribute work so all stations have cycle time ≤ takt time
6. Pitch: takt time × pack quantity — the heartbeat of the value stream

## Przykłady

### Current state VSM data
```
## Current State — Order Fulfillment

Customer demand: 200 orders/day | Takt time: 2.4 min/order

| Step | C/T | C/O | Uptime | Batch | Operators | Quality |
|------|-----|-----|--------|-------|-----------|---------|
| Receive | 0.5 min | — | 95% | 50 | 2 | 99.5% |
| Pick | 3.2 min | — | 90% | 1 | 8 | 98.0% |
| Pack | 1.8 min | 5 min | 92% | 1 | 5 | 99.2% |
| Ship | 0.8 min | — | 98% | 20 | 2 | 99.8% |

WIP between steps: Receive→Pick: 120 orders | Pick→Pack: 45 | Pack→Ship: 30

Lead time: 14.2 hours | Process time: 6.3 min | PCE: 0.7%
⚠️ Pick step C/T (3.2 min) > takt time (2.4 min) — BOTTLENECK
```

### Future state improvements
```
## Future State — Key Changes

1. Pick optimization: zone picking + batch picking → C/T from 3.2 to 2.0 min
2. Continuous flow: Pack→Ship connected (eliminate 30-order WIP buffer)
3. Pull system: Kanban between Receive and Pick (max 40 orders WIP)
4. Heijunka: level order release every 30 min instead of batch release 3x/day

Expected results:
- Lead time: 14.2h → 4.8h (-66%)
- PCE: 0.7% → 2.1% (3x improvement)
- WIP: 195 orders → 65 orders (-67%)
- Pick bottleneck resolved: C/T 2.0 min < takt 2.4 min ✅
```

## Anty-wzorce

1. **Mapping in a conference room**: drawing the map without walking the process — fix: go to Gemba, observe, measure
2. **Current state only**: beautiful map, no future state or action plan — fix: current state is means to an end, future state is the goal
3. **Too much detail**: mapping every sub-process and exception — fix: focus on main flow, 80/20 rule
4. **Ignoring information flow**: mapping only material/work flow — fix: information flow often causes more delay than processing
5. **Takt time ignored**: designing future state without demand-based pacing — fix: takt time is the foundation of future state design
6. **Big bang implementation**: trying to reach future state in one step — fix: phased implementation with intermediate states
7. **VSM as one-time event**: mapping once and filing it away — fix: revisit quarterly, update as process changes
8. **Software VSM without adaptation**: applying manufacturing VSM symbols literally to software — fix: adapt concepts (WIP = tickets, inventory = queues, C/T = lead time per stage)
