---
name: "Risk Management (PM)"
version: "1.0.0"
description: "Risk register, probability/impact matrix, mitigation strategies, contingency plans, and risk burndown charts"
tags:
  - risk-management
  - risk-register
  - mitigation
  - contingency
  - project-management
---

# Risk Management (PM)

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz risk register dla projektu lub programu
- Budujesz probability/impact matrix do priorytetyzacji ryzyk
- Definiujesz mitigation strategies i contingency plans
- Śledzisz risk burndown i trend ryzyk w czasie
- Facilitatujesz risk review meeting
- Identyfikujesz ryzyka na etapie planowania projektu

## Instrukcje

### Risk Identification
1. Techniques: brainstorming, checklists, SWOT, lessons learned, expert interviews
2. Categories: technical, schedule, resource, external, organizational, financial
3. Risk statement format: "IF [event] THEN [impact on project]" — be specific
4. Sources: assumptions log, dependency list, new technology, team experience gaps
5. Continuous: risk identification is ongoing, not a one-time activity
6. Everyone's job: encourage team to raise risks — no blame for identifying problems

### Risk Register
1. Fields: ID, description, category, probability (1-5), impact (1-5), risk score (P×I), owner, mitigation, contingency, status, date identified
2. Risk score: 1-5 Low, 6-12 Medium, 13-19 High, 20-25 Critical
3. Status: Open, Mitigating, Accepted, Closed, Occurred (became issue)
4. Review: weekly during active project, bi-weekly during steady state
5. Top risks: always visible in status reports — never more than 5 "top risks"
6. Trigger: define what event signals the risk is materializing — activates contingency plan

### Probability/Impact Matrix
1. 5×5 grid: probability (Rare/Unlikely/Possible/Likely/Almost Certain) × impact (Negligible/Minor/Moderate/Major/Severe)
2. Color zones: Green (accept), Yellow (mitigate), Orange (mitigate actively), Red (escalate + mitigate)
3. Assess both probability AND impact independently — high impact + low probability still needs attention
4. Qualitative: use descriptions ("delays >2 weeks") not just numbers for impact levels
5. Reassess: probability and impact change over time — review at each risk meeting
6. Residual risk: after mitigation, re-score — is the residual risk acceptable?

### Mitigation Strategies
1. Avoid: eliminate the risk by changing approach (e.g., use proven technology instead of experimental)
2. Transfer: shift risk to third party (insurance, outsourcing, contractual penalties)
3. Mitigate: reduce probability or impact through proactive actions
4. Accept: acknowledge the risk, no action — appropriate for low-score risks
5. Each mitigation has: specific actions, owner, deadline, cost, expected risk reduction
6. Monitor: track mitigation effectiveness — is the risk score actually decreasing?

### Contingency Plans
1. Contingency = "Plan B" — what to do IF the risk materializes despite mitigation
2. Trigger: specific, measurable event that activates the contingency plan
3. Actions: pre-defined steps, pre-approved budget, pre-assigned owner
4. Time-critical: contingency must be executable quickly — no time for planning when crisis hits
5. Test: for critical risks, rehearse the contingency plan (tabletop exercise)
6. Budget reserve: management reserve (5-10% of budget) for contingency execution

### Risk Burndown Chart
1. X-axis: time (sprints/weeks), Y-axis: total risk exposure (sum of risk scores)
2. Trend: should decrease over time as risks are mitigated or closed
3. Spikes: new risks identified — expected early in project, concerning late in project
4. Flat line: risks not being addressed — escalate to management
5. Compare: planned risk burndown vs actual — are we managing risks fast enough?
6. Threshold: define acceptable risk level for go-live — must be below threshold

## Przykłady

### Risk register
```
## Risk Register — Platform Migration Project

| ID | Risk Description | Cat | P | I | Score | Owner | Mitigation | Status |
|----|-----------------|-----|---|---|-------|-------|------------|--------|
| R1 | Legacy API incompatible with new auth | Tech | 4 | 5 | 20 | Marek | Build adapter layer, test early | Mitigating |
| R2 | Key developer leaves mid-project | Resource | 2 | 4 | 8 | PM | Cross-train, document decisions | Open |
| R3 | Vendor delays SDK delivery | External | 3 | 4 | 12 | Anna | Weekly vendor check-ins, Plan B SDK | Mitigating |
| R4 | Data migration exceeds maintenance window | Schedule | 3 | 3 | 9 | Tomek | Incremental migration, rehearsal | Open |
| R5 | Regulatory change affects data handling | External | 2 | 5 | 10 | Legal | Monitor regulatory updates weekly | Accepted |

Top 3 risks: R1 (20), R3 (12), R5 (10)
Total risk exposure: 59 (target: <30 by go-live)
```

### Probability/impact matrix
```
## Risk Matrix — Current State

              | Negligible | Minor | Moderate | Major | Severe |
Almost Certain|            |       |          |       |        |
Likely        |            |       |          | R1    |        |
Possible      |            |       | R4       | R3    |        |
Unlikely      |            |       |          | R2    | R5     |
Rare          |            |       |          |       |        |

🔴 Critical (R1): immediate action required
🟠 High (R3, R5): active mitigation in progress
🟡 Medium (R2, R4): monitored, mitigation planned
```

## Anty-wzorce

1. **Risk register as checkbox**: created at kickoff, never updated — fix: review weekly, update status
2. **Only technical risks**: ignoring people, process, external risks — fix: use risk categories checklist
3. **No owner**: risks without assigned owner — fix: every risk has exactly one owner
4. **Mitigation without action**: "we'll monitor it" is not mitigation — fix: specific actions with deadlines
5. **Risk avoidance culture**: team afraid to raise risks — fix: reward early identification, no blame
6. **Contingency without trigger**: "if things go wrong" — fix: define specific, measurable trigger events
7. **All risks are high**: everything is critical = nothing is critical — fix: honest probability/impact assessment
8. **Risk burndown ignored**: tracking risks but not trending — fix: chart risk exposure over time, set targets
