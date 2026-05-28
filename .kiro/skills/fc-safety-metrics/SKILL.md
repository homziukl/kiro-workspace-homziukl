---
name: "FC Safety Metrics"
version: "1.0.0"
description: "Safety incident tracking, OSHA metrics, near-miss analysis, safety culture assessment, and corrective action plans"
tags:
  - amazon
  - safety
  - osha
  - incident-tracking
  - near-miss
  - corrective-action
  - fulfillment-center
---

# FC Safety Metrics

## Kiedy używać
Aktywuj ten skill gdy:
- Śledzisz safety incidents i near-misses w fulfillment center
- Obliczasz i raportujesz OSHA metrics (TRIR, DART, LTIR)
- Analizujesz near-miss data i identyfikujesz trendy
- Oceniasz safety culture i behavioral safety
- Tworzysz corrective action plans po incydentach
- Przygotowujesz safety review dla leadership

## Instrukcje

### OSHA Metrics
1. TRIR (Total Recordable Incident Rate): (recordable incidents × 200,000) / total hours worked
2. DART (Days Away, Restricted, Transferred): (DART cases × 200,000) / total hours worked
3. LTIR (Lost Time Incident Rate): (lost time cases × 200,000) / total hours worked
4. Severity Rate: (lost workdays × 200,000) / total hours worked
5. 200,000 = equivalent of 100 full-time workers for one year (baseline)
6. Benchmark: compare vs industry average, prior year, org targets
7. Trending: track weekly/monthly — single incident can spike rate, look at rolling average

### Incident Classification
1. First Aid: minor treatment, no lost time, no restriction — track but not OSHA recordable
2. Recordable: medical treatment beyond first aid, or restricted work, or days away
3. Lost Time: employee cannot work next scheduled shift — most severe category
4. Near Miss: event that could have resulted in injury but didn't — leading indicator
5. Property Damage: equipment/facility damage without injury — investigate for safety risk
6. Severity: classify 1-5 scale — determines investigation depth and response urgency
7. Body part mapping: track injury location (back, hands, feet) — identifies ergonomic issues

### Near-Miss Analysis
1. Near-miss ratio: for every serious injury, there are ~300 near-misses (Heinrich's Triangle)
2. Reporting culture: high near-miss reporting = good safety culture (people feel safe reporting)
3. Low reporting: <5 near-misses per 100 associates/month = under-reporting, not safe workplace
4. Categories: ergonomic, slip/trip/fall, struck-by, caught-in, electrical, chemical
5. Heat mapping: map near-misses by location — identify high-risk zones
6. Time analysis: when do near-misses occur? Start of shift, end of shift, post-break patterns
7. Root cause: every near-miss gets basic investigation — it's a free lesson before someone gets hurt

### Safety Culture Assessment
1. Leading indicators: near-miss reporting rate, safety observation rate, training completion
2. Lagging indicators: TRIR, DART, LTIR — these tell you what already happened
3. Safety observations: managers doing floor walks, observing behaviors, coaching in real-time
4. Safety committee: associate-led, meets weekly, reviews incidents, proposes improvements
5. Stop Work Authority: every associate empowered to stop unsafe work — measure usage
6. Training: new hire safety orientation, role-specific training, refresher cadence
7. Behavioral safety: observe safe vs at-risk behaviors, coach in the moment, track trends

### Corrective Action Plans
1. Immediate: secure the scene, provide medical care, preserve evidence
2. Investigation: 5-Why root cause analysis within 24 hours of incident
3. Corrective actions: address root cause, not just symptom — engineering > administrative > PPE
4. Hierarchy of controls: elimination > substitution > engineering > administrative > PPE
5. Timeline: immediate actions (24h), short-term (1 week), long-term (30 days)
6. Verification: confirm corrective action is effective — re-inspect, re-measure
7. Communication: share lessons learned across shifts and similar operations
8. Tracking: corrective actions in system with owner, due date, status — review weekly

### Safety Reporting
1. Daily: incident count, near-miss count, safety observations completed
2. Weekly: TRIR/DART trending, open corrective actions, near-miss analysis
3. Monthly: full safety review — metrics, trends, culture indicators, action plan progress
4. Quarterly: deep-dive — ergonomic assessment, process hazard analysis, training gaps
5. Annually: safety culture survey, comprehensive risk assessment, goal setting

## Przykłady

### Safety dashboard
```
## Safety Dashboard — Week 12 | [FC Name]

| Metric          | Current Week | 4-Week Avg | YoY    | Target | Status |
|-----------------|-------------|------------|--------|--------|--------|
| TRIR            | 4.2         | 3.8        | 5.1    | <4.0   | ⚠️     |
| DART            | 2.1         | 1.9        | 2.8    | <2.0   | ⚠️     |
| Near-Misses     | 47          | 38         | 32     | >40    | ✅     |
| Safety Obs.     | 124         | 110        | 85     | >100   | ✅     |
| Training Comp.  | 96%         | 94%        | 91%    | >95%   | ✅     |

Incidents This Week: 3 recordable (2 ergonomic, 1 slip/fall)
Open Corrective Actions: 7 (2 overdue)
```

### 5-Why for safety incident
```
Incident: Associate strained lower back lifting tote at Pack station
Why 1: Tote weight exceeded 35 lbs (actual: 42 lbs)
Why 2: Heavy items not flagged for team lift in system
Why 3: Weight threshold alert disabled during system update
Why 4: No verification step after system updates for safety parameters
Why 5: Change management process doesn't include safety parameter check

Root cause: Missing safety parameter verification in change management
Corrective: Add safety parameter checklist to change management (30 days)
Immediate: Re-enable weight alerts, audit all safety parameters (24h)
```

## Anty-wzorce

1. **Lagging-only focus**: tracking only TRIR/DART without leading indicators — fix: track near-misses, observations
2. **Under-reporting culture**: low near-miss numbers celebrated as "safe" — fix: encourage reporting, set targets
3. **PPE-first solutions**: jumping to PPE instead of engineering controls — fix: hierarchy of controls
4. **Blame culture**: "associate didn't follow procedure" — fix: investigate system/process failures
5. **Delayed investigation**: incident investigation after 48+ hours — fix: 24-hour investigation standard
6. **No verification**: corrective action "done" without effectiveness check — fix: verify and measure
7. **Siloed learning**: lessons learned not shared across shifts/sites — fix: cross-site communication
8. **Ignoring near-misses**: "nothing happened, no action needed" — fix: every near-miss is a free lesson
