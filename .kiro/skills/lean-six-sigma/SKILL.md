---
name: "Lean Six Sigma"
version: "1.0.0"
description: "DMAIC methodology, statistical process control, process capability (Cp, Cpk), and belt-level project templates"
tags:
  - lean
  - six-sigma
  - dmaic
  - spc
  - process-capability
  - continuous-improvement
  - kaizen
---

# Lean Six Sigma

## Kiedy używać
Aktywuj ten skill gdy:
- Prowadzisz projekt DMAIC (Define, Measure, Analyze, Improve, Control)
- Analizujesz process capability (Cp, Cpk, Pp, Ppk)
- Stosujesz Statistical Process Control (SPC) z control charts
- Tworzysz belt-level project charter (Yellow/Green/Black Belt)
- Identyfikujesz i eliminujesz variation w procesie
- Obliczasz DPMO, sigma level, yield

## Instrukcje

### DMAIC Methodology
1. **Define**: problem statement, project charter, SIPOC, VOC, CTQ tree
   - Problem statement: specific, measurable, time-bound — "what, where, when, how much"
   - SIPOC: Suppliers, Inputs, Process, Outputs, Customers — high-level process view
   - VOC → CTQ: Voice of Customer translated to Critical-to-Quality measurable requirements
   - Project charter: business case, goal, scope, timeline, team, sponsor
2. **Measure**: baseline data collection, measurement system analysis (MSA), process mapping
   - Operational definitions: exactly how each metric is measured — no ambiguity
   - Data collection plan: what, where, when, who, how many samples
   - MSA/Gage R&R: verify measurement system is reliable before trusting data
   - Process map: detailed step-by-step with decision points, rework loops, wait times
3. **Analyze**: root cause identification, hypothesis testing, regression, correlation
   - Fishbone (Ishikawa): brainstorm potential causes by category (Man, Machine, Method, Material, Measurement, Environment)
   - 5 Whys: drill to root cause — stop when you reach a cause you can act on
   - Data analysis: hypothesis tests (t-test, chi-square, ANOVA), correlation, regression
   - Vital few: Pareto principle — 20% of causes drive 80% of defects
4. **Improve**: solution design, pilot testing, implementation planning
   - Generate solutions for validated root causes — not symptoms
   - Pilot: test solution on small scale before full deployment
   - FMEA: Failure Mode and Effects Analysis — anticipate what could go wrong
   - Implementation plan: who, what, when, resources, communication, training
5. **Control**: sustain improvements, control plans, monitoring, handoff
   - Control plan: what to monitor, how, frequency, response plan for out-of-control
   - SPC charts: ongoing monitoring of key metrics — detect shifts early
   - Standard work: document the new process as the standard
   - Handoff: transfer ownership to process owner with training and documentation

### Statistical Process Control (SPC)
1. Control charts: X-bar/R (continuous data, subgroups), I-MR (individual measurements), p-chart (proportion defective), c-chart (count of defects)
2. Control limits: UCL/LCL = mean ± 3σ — calculated from data, NOT specification limits
3. In control: all points within limits, no patterns — process is stable and predictable
4. Out of control signals: point beyond limits, 7+ points on one side, 6+ trending, 2 of 3 beyond 2σ
5. Common cause variation: inherent to the process — reduce by changing the process
6. Special cause variation: assignable to specific event — investigate and eliminate

### Process Capability (Cp, Cpk)
1. Cp = (USL - LSL) / 6σ — potential capability (centered process)
2. Cpk = min((USL - μ) / 3σ, (μ - LSL) / 3σ) — actual capability (accounts for centering)
3. Cp ≥ 1.33: capable process; Cpk ≥ 1.33: capable AND centered
4. Cp > Cpk: process is capable but not centered — shift the mean
5. Cp < 1: process spread exceeds specification — reduce variation
6. Pp/Ppk: same formulas but using overall σ (long-term) vs within-subgroup σ (short-term)

### Belt-Level Templates
1. Yellow Belt: small scope, single process, 1-2 month project, basic tools (SIPOC, fishbone, Pareto)
2. Green Belt: medium scope, cross-functional, 3-4 month project, statistical tools (hypothesis testing, SPC)
3. Black Belt: large scope, strategic impact, 4-6 month project, advanced statistics (DOE, regression, ANOVA)
4. Master Black Belt: mentoring belts, methodology deployment, organizational transformation

## Przykłady

### DMAIC project charter
```
## Green Belt Project Charter — Reduce Order Processing Errors

Business Case: Order errors cost $45K/month in rework and customer credits.
Reducing errors by 50% saves $270K annually.

Problem Statement: Order processing error rate increased from 1.2% to 3.8%
(+217%) between Jan-Jun 2024, affecting 380 orders/month.

Goal: Reduce order processing error rate from 3.8% to ≤1.5% by Oct 2024.
Metric: DPMO for order processing (defects per million opportunities)

Scope: Order entry through fulfillment confirmation
Out of scope: Returns processing, shipping carrier errors

Team: PM (Green Belt), 2 order processors, IT analyst, QA lead
Sponsor: VP Operations | Champion: Director Order Management
Timeline: Define (2w) → Measure (3w) → Analyze (3w) → Improve (4w) → Control (2w)
```

### Control chart interpretation
```
## SPC Analysis — Pack Station Cycle Time

X-bar chart (subgroup size = 5):
Mean: 47.2 seconds | UCL: 54.8 | LCL: 39.6

Observations:
- Points 1-15: in control, stable process ✅
- Point 16: 56.1s — above UCL ⚠️ (new associate, training gap)
- Points 17-23: 7 consecutive points above mean — upward shift detected ⚠️
- Root cause: conveyor belt tension changed after maintenance

Action: Recalibrate conveyor, add tension check to PM checklist
Result: Process returned to control after intervention
```

## Anty-wzorce

1. **DMAIC without data**: jumping to Improve without measuring — fix: no solution without root cause analysis backed by data
2. **Tool worship**: using advanced statistics when simple Pareto suffices — fix: simplest tool that answers the question
3. **Specification limits as control limits**: confusing customer requirements with process behavior — fix: control limits calculated from process data
4. **Capability without stability**: calculating Cpk on out-of-control process — fix: achieve statistical control first
5. **Project without sponsor**: no leadership support — fix: no charter without active sponsor commitment
6. **Control plan on paper only**: documented but not followed — fix: integrate into daily management, audit regularly
7. **Belt as title, not practice**: collecting belts without applying methodology — fix: belts must lead real projects with measurable results
8. **Ignoring the people**: optimizing process without involving operators — fix: respect for people is foundational to Lean Six Sigma
