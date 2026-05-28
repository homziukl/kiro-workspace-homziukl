---
name: "Theory of Constraints"
version: "1.0.0"
description: "Bottleneck identification, Drum-Buffer-Rope, throughput accounting, and Five Focusing Steps"
tags:
  - theory-of-constraints
  - toc
  - bottleneck
  - drum-buffer-rope
  - throughput
  - goldratt
  - kaizen
---

# Theory of Constraints

## Kiedy używać
Aktywuj ten skill gdy:
- Identyfikujesz bottleneck (constraint) w procesie lub systemie
- Stosujesz Drum-Buffer-Rope scheduling
- Analizujesz throughput accounting (T, I, OE)
- Wdrażasz Five Focusing Steps do ciągłego doskonalenia
- Optymalizujesz flow w produkcji, software delivery lub usługach
- Podejmujesz decyzje o inwestycjach w capacity

## Instrukcje

### Five Focusing Steps
1. **IDENTIFY** the constraint: find the bottleneck — the resource or process step that limits overall throughput
   - Signs: highest WIP before this step, longest queue, most overtime, most complaints
   - Data: measure throughput at each step — the lowest is the constraint
   - Types: physical (machine, person), policy (rules, procedures), market (demand < capacity)
2. **EXPLOIT** the constraint: maximize output of the bottleneck without spending money
   - Ensure constraint never sits idle — buffer work in front of it
   - Remove non-value-adding tasks from the constraint — offload to non-constraints
   - Improve quality before the constraint — don't waste constraint time on defective items
   - Stagger breaks — constraint should run during other workers' breaks
3. **SUBORDINATE** everything else to the constraint: non-bottleneck resources pace to the constraint
   - Don't optimize non-constraints — it creates excess WIP without increasing throughput
   - Release work at the pace of the constraint (Drum-Buffer-Rope)
   - Non-constraints should have spare capacity — that's by design, not waste
4. **ELEVATE** the constraint: invest to increase constraint capacity
   - Add capacity: more machines, more people, overtime, outsourcing
   - Improve: faster equipment, better tools, training, automation
   - This step costs money — only after steps 2-3 are exhausted
5. **REPEAT**: once the constraint is broken, a new constraint emerges — go back to step 1
   - Warning: don't let inertia become the constraint — policies from old constraints may persist

### Drum-Buffer-Rope (DBR)
1. Drum: the constraint sets the pace for the entire system — production schedule based on constraint capacity
2. Buffer: time buffer before the constraint — protects it from upstream variability
3. Rope: signal from constraint back to material release — pull work into the system at constraint pace
4. Buffer management: monitor buffer consumption — if buffer is often empty, increase it; if always full, decrease it
5. Shipping buffer: time buffer before due date — protects customer delivery from system variability
6. Software DBR: constraint = code review? Deploy pipeline? Testing? — pace work release to the bottleneck

### Throughput Accounting
1. Throughput (T): rate at which the system generates money through sales — revenue minus truly variable costs
2. Inventory (I): money invested in things the system intends to sell — includes WIP, raw materials, finished goods
3. Operating Expense (OE): money spent to turn inventory into throughput — salaries, rent, utilities
4. Net Profit = T - OE | ROI = (T - OE) / I
5. Decision rule: a good decision increases T and/or decreases I and/or decreases OE
6. Priority: T first (grow revenue), then I (reduce inventory/WIP), then OE (reduce costs) — in that order
7. Contrast with cost accounting: TOC focuses on throughput, not cost reduction — you can't cut your way to growth

### Bottleneck Identification Techniques
1. WIP accumulation: where does work pile up? The step before the bottleneck has the most WIP
2. Utilization: the constraint runs at or near 100% — non-constraints should have spare capacity
3. Wait time: longest wait time in the system is before the constraint
4. Overtime: the constraint often requires overtime to keep up
5. Complaints: people at the constraint are stressed, overworked, or frequently asked "when will it be done?"
6. Throughput test: temporarily increase capacity at suspected bottleneck — if system throughput increases, it was the constraint

## Przykłady

### Five Focusing Steps applied
```
## TOC Analysis — Software Delivery Pipeline

Step 1 — IDENTIFY: Code review is the constraint
- Average 3.2 days in review queue (longest wait in pipeline)
- 2 senior devs do all reviews, both at 95%+ utilization
- WIP in "Awaiting Review": 12 items (highest in pipeline)

Step 2 — EXPLOIT: Maximize reviewer throughput
- Dedicated review blocks (no meetings during 9-11am, 2-4pm)
- Smaller PRs (<300 lines) — faster to review, fewer iterations
- PR template with checklist — reduce back-and-forth
- Result: review throughput +40% (from 5/day to 7/day)

Step 3 — SUBORDINATE: Pace development to review capacity
- WIP limit on "In Development": max 7 items (matches review capacity)
- Developers help with reviews when at WIP limit
- Don't start new work if review queue > 8 items

Step 4 — ELEVATE: Add review capacity
- Train 2 mid-level devs as reviewers (4-week mentoring program)
- Implement automated code quality checks (reduce manual review scope)
- Result: review capacity from 7/day to 12/day

Step 5 — REPEAT: New constraint = QA testing
- With faster reviews, QA queue is now growing → apply Five Focusing Steps to QA
```

### Throughput accounting decision
```
## Investment Decision — Throughput Accounting

Option A: New automated testing tool ($50K/year)
- T impact: +$200K/year (faster releases → more features → more revenue)
- I impact: -$30K (less WIP in testing queue)
- OE impact: +$50K (tool cost)
- Net: T-OE = +$150K/year, ROI = $150K/$30K = 500%

Option B: Hire additional QA engineer ($120K/year)
- T impact: +$150K/year (faster testing throughput)
- I impact: -$20K (less WIP)
- OE impact: +$120K (salary)
- Net: T-OE = +$30K/year, ROI = $30K/$20K = 150%

Decision: Option A — higher throughput impact, better ROI
```

## Anty-wzorce

1. **Optimizing non-constraints**: improving a step that isn't the bottleneck — fix: identify the constraint first, only improve that
2. **Local optimization**: each department optimizes independently — fix: system-level thinking, subordinate to the constraint
3. **Cost-world thinking**: cutting costs everywhere instead of increasing throughput — fix: T > I > OE priority
4. **Ignoring policy constraints**: only looking for physical bottlenecks — fix: policies, rules, and habits can be the real constraint
5. **100% utilization everywhere**: trying to keep everyone busy — fix: non-constraints SHOULD have spare capacity
6. **Elevate before exploit**: spending money before maximizing existing capacity — fix: exploit and subordinate first, elevate last
7. **Constraint inertia**: keeping old policies after the constraint moves — fix: repeat the Five Focusing Steps, update policies
8. **Batch thinking**: large batches to "keep the constraint busy" — fix: smaller batches flow faster through the system
