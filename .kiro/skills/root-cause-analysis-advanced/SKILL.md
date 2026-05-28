---
name: "Root Cause Analysis Advanced"
version: "1.0.0"
description: "5 Whys, Ishikawa diagrams, fault tree analysis, Pareto analysis, and A3 problem-solving format"
tags:
  - root-cause-analysis
  - 5-whys
  - ishikawa
  - fishbone
  - pareto
  - a3
  - kaizen
---

# Root Cause Analysis Advanced

## Kiedy używać
Aktywuj ten skill gdy:
- Analizujesz root cause problemu (produkcyjnego, procesowego, technicznego)
- Stosujesz 5 Whys do drążenia przyczyn
- Budujesz Ishikawa (fishbone) diagram
- Przeprowadzasz fault tree analysis (FTA)
- Tworzysz Pareto chart do priorytetyzacji przyczyn
- Piszesz A3 problem-solving report

## Instrukcje

### 5 Whys
1. Start with the problem statement — specific, measurable, observable
2. Ask "Why?" — each answer becomes the next question
3. Stop when: you reach a cause you can act on AND preventing it would prevent the problem
4. Typically 3-7 levels deep — "5" is a guideline, not a rule
5. Branch: if multiple causes at any level, follow each branch separately
6. Verify: test each "because" link — is it logically sound? Is there evidence?
7. Pitfall: don't stop at "human error" — ask why the system allowed the error

### Ishikawa (Fishbone) Diagram
1. Head: the problem statement (effect) — specific and measurable
2. Bones (categories): 6M — Man, Machine, Method, Material, Measurement, Mother Nature (Environment)
3. For software: Code, Configuration, Infrastructure, Process, People, External
4. Brainstorm: for each category, list potential causes — no filtering during brainstorm
5. Sub-causes: drill deeper on each cause — why does this cause exist?
6. Prioritize: vote or data-rank the most likely root causes — investigate top 3-5
7. Validate: test hypotheses with data before jumping to solutions

### Fault Tree Analysis (FTA)
1. Top event: the undesired outcome (system failure, defect, incident)
2. Gates: AND (all inputs needed for event) and OR (any input causes event)
3. Basic events: lowest-level causes that can't be decomposed further
4. Build top-down: from top event through intermediate events to basic events
5. Minimal cut sets: smallest combination of basic events that cause the top event
6. Quantitative: assign probabilities to basic events, calculate top event probability
7. Use for: safety-critical systems, complex failures with multiple contributing factors

### Pareto Analysis
1. Principle: 80% of effects come from 20% of causes — focus on the vital few
2. Data: collect frequency/cost/impact data for each cause category
3. Sort: descending order by frequency/impact
4. Cumulative %: calculate running total — identify where 80% threshold falls
5. Chart: bar chart (individual) + line chart (cumulative %) — visual prioritization
6. Action: focus improvement efforts on the top 2-3 categories first
7. Iterate: after fixing top causes, re-Pareto — new causes may emerge

### A3 Problem-Solving Report
1. One page (A3 paper size) — forces conciseness and clarity
2. Left side (problem understanding):
   - Background: why is this important? Business context
   - Current condition: data, process map, metrics showing the problem
   - Goal/Target: specific, measurable target state
   - Root cause analysis: 5 Whys, fishbone, data analysis
3. Right side (solution and plan):
   - Countermeasures: specific actions addressing root causes
   - Implementation plan: who, what, when, resources needed
   - Follow-up: how will you verify results? Check dates, metrics to monitor
4. PDCA cycle: Plan (left side) → Do (implement) → Check (verify) → Act (standardize or adjust)
5. Mentoring tool: A3 is a thinking process, not just a document — mentor guides, author learns

## Przykłady

### 5 Whys example
```
## 5 Whys — Customer Order Delivered Late

Problem: Order #12345 delivered 3 days late to customer.

Why 1: Why was the order late?
→ Because it shipped 2 days after the promised date.

Why 2: Why did it ship late?
→ Because the item was out of stock when the order was picked.

Why 3: Why was the item out of stock?
→ Because the reorder point was set too low for current demand.

Why 4: Why was the reorder point too low?
→ Because it was based on last year's demand, which was 40% lower.

Why 5: Why wasn't the reorder point updated?
→ Because there is no process to review reorder points when demand changes.

Root cause: No mechanism to adjust reorder points based on demand trends.
Countermeasure: Implement monthly reorder point review triggered by
demand variance >20% from forecast.
```

### A3 report structure
```
## A3 — Pack Station Error Rate Increase

BACKGROUND                          | COUNTERMEASURES
Pack error rate increased from       | 1. Update SOP with visual examples
0.3% to 1.2% over 8 weeks,         |    for top 3 error types (Owner: QA)
costing $18K/month in rework.       | 2. Add Poka-Yoke: barcode scan
                                    |    verification before seal (Owner: IT)
CURRENT CONDITION                   | 3. Refresher training for all packers
- 78% of errors are wrong item      |    focusing on look-alike SKUs (Owner: AM)
- 15% are wrong quantity            |
- 7% are damaged packaging          | IMPLEMENTATION PLAN
- Errors concentrated on B-shift    | Week 1: SOP update + training
                                    | Week 2: Barcode scan pilot (2 stations)
GOAL                                | Week 3: Full rollout if pilot successful
Reduce pack error rate from 1.2%    | Week 4: Verify results
to ≤0.3% within 4 weeks.           |
                                    | FOLLOW-UP
ROOT CAUSE                          | Check date: 4 weeks post-implementation
5 Whys → New associates (B-shift)   | Success metric: error rate ≤0.3%
not trained on look-alike SKUs.     | Sustain: monthly error review in
SOP lacks visual examples.          | staff meeting, quarterly SOP audit
No verification step before seal.   |
```

## Anty-wzorce

1. **Stopping at symptoms**: "the server crashed" is not a root cause — fix: keep asking why until you reach a systemic cause
2. **Blame as root cause**: "operator made a mistake" — fix: ask why the system allowed the mistake (Poka-Yoke thinking)
3. **Single cause bias**: assuming one root cause when multiple contribute — fix: use fishbone to explore all categories
4. **Analysis paralysis**: spending weeks analyzing instead of acting — fix: timebox analysis, test hypotheses quickly
5. **Solution before analysis**: jumping to fixes before understanding the problem — fix: complete left side of A3 before right side
6. **No data**: root cause based on opinions — fix: collect data, verify with evidence
7. **A3 as paperwork**: filling out the form without the thinking process — fix: A3 is a mentoring conversation, not a document
8. **No follow-up**: implementing countermeasures without verifying results — fix: check dates are mandatory, measure impact
