---
name: "TPS Principles"
version: "1.0.0"
description: "JIT, Jidoka, Heijunka, Andon, Poka-Yoke — Toyota Production System fundamentals"
tags:
  - tps
  - toyota
  - jit
  - jidoka
  - heijunka
  - andon
  - poka-yoke
  - lean
  - kaizen
---

# TPS Principles

## Kiedy używać
Aktywuj ten skill gdy:
- Wdrażasz Just-in-Time (JIT) production lub delivery
- Stosujesz Jidoka (autonomation) — quality built into the process
- Implementujesz Heijunka (production leveling)
- Projektujesz Andon system (visual alerts and escalation)
- Tworzysz Poka-Yoke (error-proofing) mechanisms
- Uczysz zespół fundamentów Toyota Production System

## Instrukcje

### Just-in-Time (JIT)
1. Principle: produce only what is needed, when needed, in the amount needed
2. Pull system: downstream process signals upstream when it needs more — Kanban cards
3. Takt time: pace of production matched to customer demand — heartbeat of the system
4. Continuous flow: eliminate batching, process one piece at a time where possible
5. Quick changeover (SMED): reduce setup time to enable small batches — target <10 minutes
6. Supplier integration: JIT delivery from suppliers — reduce incoming inventory
7. Software JIT: deploy small changes frequently, feature flags, trunk-based development

### Jidoka (Autonomation — Automation with Human Intelligence)
1. Principle: machines detect abnormalities and stop automatically — quality at the source
2. Stop and fix: when a defect is detected, stop the line immediately — don't pass defects downstream
3. Separate human work from machine work: people don't watch machines — machines signal when they need attention
4. Built-in quality: every step checks its own output — no separate inspection step needed
5. Andon: visual signal system to alert when a problem occurs — anyone can pull the cord
6. Software Jidoka: automated tests, CI/CD gates, linting, type checking — stop the pipeline on failure

### Heijunka (Production Leveling)
1. Principle: level both volume and mix of production over time — avoid peaks and valleys
2. Volume leveling: produce consistent quantity each day/shift — smooth demand variation
3. Mix leveling: produce every product type every day — AABBCC not AAABBBCCC
4. Heijunka box: visual scheduling tool — time slots × product types
5. Benefits: reduces inventory, smooths workload, enables JIT from suppliers
6. Prerequisite: quick changeover (SMED) — can't level mix with long setup times
7. Software Heijunka: balanced sprint planning, even distribution of work types (features, bugs, tech debt)

### Andon (Visual Management and Escalation)
1. Principle: make problems visible immediately so they can be addressed quickly
2. Andon cord/button: any worker can signal a problem — triggers visual and audio alert
3. Response: team leader responds within takt time — help solve or escalate
4. Escalation: if not resolved within defined time, automatically escalates to next level
5. Colors: Green (normal), Yellow (attention needed), Red (line stopped)
6. Metrics: # Andon pulls per shift, response time, resolution time, root causes
7. Culture: pulling Andon is encouraged, not punished — it's a sign of quality commitment
8. Software Andon: monitoring dashboards, alerting (PagerDuty), incident severity levels, SLA timers

### Poka-Yoke (Error-Proofing)
1. Principle: design the process so errors are impossible or immediately detected
2. Prevention: make it physically impossible to do wrong (USB plug only fits one way)
3. Detection: if error occurs, detect immediately before it becomes a defect
4. Types: contact (physical shape), fixed-value (counting), motion-step (sequence enforcement)
5. Levels: Level 1 (warning — alert but don't stop), Level 2 (control — prevent the error), Level 3 (shutdown — stop if error detected)
6. Design: for every defect type, ask "how can we make this error impossible?"
7. Software Poka-Yoke: type systems, input validation, required fields, confirmation dialogs, idempotency keys

### Standard Work
1. Foundation: you cannot improve what is not standardized — standard work is the baseline
2. Three elements: takt time, work sequence, standard WIP
3. Standard work sheet: visual document showing each step, time, quality checks, safety points
4. Posted at workstation: visible to operator and auditor — this is how we do it
5. Living document: updated when a better way is found — standard work evolves through Kaizen
6. Audit: regular verification that standard work is followed — deviations signal problems or improvements

## Przykłady

### Poka-Yoke examples
```
## Poka-Yoke Catalog — Common Error-Proofing Techniques

Physical:
- Asymmetric connectors (USB-C, SIM card tray) — can't insert wrong way
- Color-coded cables/ports — visual matching prevents wrong connections
- Weight check before shipping — detects missing items

Process:
- Barcode scan verification — system confirms correct item before proceeding
- Checklist with forced sequence — can't skip steps
- Two-person verification for critical operations

Software:
- Type system (TypeScript strict) — prevents type errors at compile time
- Required fields in forms — can't submit incomplete data
- Idempotency keys in APIs — prevents duplicate processing
- Database constraints (NOT NULL, UNIQUE, FK) — prevents invalid data
- Feature flags with gradual rollout — limits blast radius of errors
```

### Andon board
```
## Andon Board — Pack Department | Current Status

| Station | Status | Issue | Duration | Response |
|---------|--------|-------|----------|----------|
| Pack 1  | 🟢 Green | — | — | — |
| Pack 2  | 🟡 Yellow | Low tape supply | 3 min | Water spider en route |
| Pack 3  | 🟢 Green | — | — | — |
| Pack 4  | 🔴 Red | Scanner malfunction | 8 min | IT dispatched |
| Pack 5  | 🟢 Green | — | — | — |

Shift totals: 12 Andon pulls | Avg response: 2.1 min | Avg resolution: 6.4 min
Top issue: Scanner problems (5 pulls) → Root cause investigation scheduled
```

## Anty-wzorce

1. **JIT without stability**: implementing pull before process is stable — fix: stabilize first (standard work, quality), then implement JIT
2. **Andon without response**: cord exists but nobody comes — fix: defined response protocol with time SLA
3. **Poka-Yoke as afterthought**: adding error-proofing after defects occur — fix: design Poka-Yoke into the process from the start
4. **Heijunka without SMED**: trying to level mix with long changeover times — fix: reduce setup time first
5. **Jidoka = automation**: confusing autonomation with full automation — fix: Jidoka is automation WITH human judgment
6. **Standard work as control**: using standard work to micromanage — fix: standard work is a baseline for improvement, not a cage
7. **Punishing Andon pulls**: discouraging problem reporting — fix: celebrate Andon pulls as quality commitment
8. **Cherry-picking TPS tools**: using Kanban without understanding the system — fix: TPS is a system, tools work together
