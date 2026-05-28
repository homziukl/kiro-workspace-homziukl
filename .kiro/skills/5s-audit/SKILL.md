---
name: "5S Audit"
version: "1.0.0"
description: "Sort/Set in Order/Shine/Standardize/Sustain, scoring rubrics, photo documentation templates, and tracking"
tags:
  - 5s
  - workplace-organization
  - audit
  - lean
  - visual-management
  - kaizen
---

# 5S Audit

## Kiedy używać
Aktywuj ten skill gdy:
- Przeprowadzasz 5S audit w obszarze pracy (fizycznym lub cyfrowym)
- Wdrażasz 5S program od zera
- Tworzysz scoring rubrics i audit templates
- Śledzisz 5S scores over time i planujesz improvements
- Szkolisz zespół z 5S methodology
- Stosujesz 5S do digital workspace (code repos, file systems, tools)

## Instrukcje

### Sort (Seiri) — Eliminate the unnecessary
1. Red tag: mark every item that doesn't belong or isn't needed in the area
2. Decision: use daily → keep at workstation; use weekly → store nearby; use monthly → store in warehouse; never use → dispose
3. Red tag area: designated holding zone for tagged items — 30-day review period
4. Digital 5S Sort: remove unused dependencies, dead code, obsolete documentation, stale branches
5. Metrics: # items removed, space freed, cost of disposed items

### Set in Order (Seiton) — A place for everything
1. Frequency-based placement: most used items closest, least used furthest
2. Visual cues: labels, color coding, floor markings, shadow boards for tools
3. Ergonomics: heavy items at waist height, frequently used at arm's reach
4. FIFO: first-in-first-out for consumables — prevent expiration and waste
5. Digital 5S Set: consistent folder structure, naming conventions, clear README files, organized repos
6. Metrics: time to find any item (target: <30 seconds)

### Shine (Seiso) — Clean and inspect
1. Clean to inspect: cleaning reveals problems — leaks, wear, damage, loose connections
2. Ownership: each area has a designated owner responsible for cleanliness
3. Schedule: daily quick clean (5 min), weekly deep clean (30 min), monthly thorough inspection
4. Root cause: if area gets dirty repeatedly, fix the source — don't just clean symptoms
5. Digital 5S Shine: regular code cleanup, dependency updates, log rotation, monitoring alerts review
6. Metrics: # issues found during cleaning, time between cleaning cycles

### Standardize (Seiketsu) — Make it visual and repeatable
1. Photo standards: "before" and "after" photos posted at each area — this is what good looks like
2. Checklists: standardized audit checklist for each area — consistent evaluation
3. Color coding: consistent across facility — green (safe/go), red (danger/stop), yellow (caution)
4. Standard work: documented procedures for maintaining 5S in each area
5. Digital 5S Standardize: linting rules, code formatting, PR templates, CI/CD checks
6. Metrics: % areas with posted standards, audit score consistency

### Sustain (Shitsuke) — Maintain discipline
1. Regular audits: weekly quick (15 min), monthly detailed (1 hour), quarterly comprehensive
2. Accountability: scores posted publicly, area owners responsible for improvement
3. Recognition: celebrate high scores and improvements — positive reinforcement
4. Training: new team members trained on 5S as part of onboarding
5. Leadership: managers participate in audits — shows commitment, not just delegation
6. Digital 5S Sustain: automated linting, scheduled dependency audits, regular architecture reviews

### Scoring Rubric
1. Score 1-5 per S, per area:
   - 1 = Not implemented, no evidence of effort
   - 2 = Started but inconsistent, major gaps
   - 3 = Implemented in most areas, some gaps remain
   - 4 = Well implemented, minor improvements possible
   - 5 = Exemplary, could be used as benchmark for others
2. Total per area: /25 (5 categories × 5 max)
3. Targets: initial 15/25, 6-month 20/25, 12-month 22+/25
4. Trend tracking: plot scores over time — improvement trajectory matters more than absolute score

## Przykłady

### 5S audit scorecard
```
## 5S Audit — Engineering Team Digital Workspace | Q2 2024

| Area              | Sort | Set | Shine | Standard | Sustain | Total | Trend |
|-------------------|------|-----|-------|----------|---------|-------|-------|
| Code Repository   | 4    | 4   | 3     | 5        | 4       | 20/25 | ↑     |
| Documentation     | 3    | 3   | 2     | 3        | 2       | 13/25 | →     |
| CI/CD Pipeline    | 5    | 4   | 4     | 4        | 4       | 21/25 | ↑     |
| Dev Environment   | 3    | 2   | 3     | 2        | 2       | 12/25 | ↓     |
| Shared Tools      | 4    | 3   | 3     | 3        | 3       | 16/25 | →     |

Overall: 82/125 (65.6%) | Prior: 76/125 (60.8%) | Target: 100/125 (80%)

Top action: Dev Environment — standardize setup scripts, create onboarding checklist
```

### Red tag log
```
## Red Tag Log — Sprint Cleanup

| Item | Location | Last Used | Decision | Action Date |
|------|----------|-----------|----------|-------------|
| Legacy API v1 code | /src/api/v1/ | 6 months ago | Remove after migration verification | Mar 15 |
| Unused npm packages (12) | package.json | Never imported | Remove | Mar 10 |
| Draft docs (8 files) | /docs/drafts/ | 3+ months | Review: keep 2, archive 6 | Mar 12 |
| Stale feature branches (15) | git | >60 days | Delete after team review | Mar 11 |
| Deprecated env vars (5) | .env.example | Replaced | Remove with migration | Mar 15 |
```

## Anty-wzorce

1. **5S = cleaning day**: treating 5S as janitorial work — fix: 5S is a management system for workplace organization
2. **Sort without criteria**: removing things based on opinion — fix: data-driven decisions (frequency of use)
3. **Beautiful but unused standards**: posted photos nobody follows — fix: audit against standards, hold accountable
4. **Sustain without leadership**: expecting teams to self-sustain without management support — fix: leaders audit, recognize, participate
5. **One-time event**: doing 5S once and declaring victory — fix: regular cadence of audits and improvements
6. **Scoring without action**: tracking scores but not acting on low areas — fix: every audit produces action items with owners
7. **Physical only**: applying 5S only to physical spaces — fix: digital workspaces benefit equally from 5S principles
8. **Punishment for low scores**: using scores to blame — fix: scores identify improvement opportunities, not failures
