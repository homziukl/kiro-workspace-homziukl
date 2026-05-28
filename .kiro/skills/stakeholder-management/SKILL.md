---
name: "Stakeholder Management"
version: "1.0.0"
description: "RACI matrices, communication plans, status reports, executive summaries, and escalation protocols"
tags:
  - stakeholder
  - raci
  - communication
  - status-reports
  - escalation
  - project-management
---

# Stakeholder Management

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz RACI matrix dla projektu lub procesu
- Budujesz communication plan dla stakeholderów
- Piszesz status report lub executive summary
- Planujesz escalation path dla ryzyk i issues
- Mapujesz stakeholderów (power/interest grid)
- Zarządzasz oczekiwaniami interesariuszy

## Instrukcje

### Stakeholder Mapping
1. Identify: list all people/groups affected by or influencing the project
2. Power/Interest grid: High Power + High Interest = Manage Closely; High Power + Low Interest = Keep Satisfied; Low Power + High Interest = Keep Informed; Low Power + Low Interest = Monitor
3. Assess: for each stakeholder — what do they care about? What's their influence? Supportive or resistant?
4. Strategy: tailor communication frequency, depth, and channel per quadrant
5. Update: stakeholder map is living document — review monthly or at phase transitions

### RACI Matrix
1. R = Responsible: does the work (at least one per task)
2. A = Accountable: approves/owns the outcome (exactly one per task)
3. C = Consulted: provides input before decision (two-way communication)
4. I = Informed: notified after decision (one-way communication)
5. Rules: every row has exactly one A; minimize C's (too many = bottleneck); R can equal A
6. Validate: review with all stakeholders — "do you agree with your role?"
7. Living document: update when scope, team, or responsibilities change

### Communication Plan
1. For each stakeholder group define: what, when, how, who, feedback mechanism
2. Executives: monthly summary, email + dashboard, focus on milestones/risks/decisions needed
3. Sponsors: bi-weekly detailed update, meeting + written summary, focus on progress/blockers/budget
4. Team: daily standup + weekly team meeting, focus on tasks/dependencies/impediments
5. External partners: per contract cadence, formal reports, focus on deliverables/SLAs
6. Escalation: define when and how to escalate — don't surprise stakeholders with bad news

### Status Reports
1. Structure: executive summary (3 sentences) → overall status (RAG) → key accomplishments → risks/issues → next steps → metrics
2. RAG status: Green (on track), Amber (at risk, mitigation in place), Red (off track, needs intervention)
3. Executive summary: what happened, what's the impact, what do you need — in that order
4. Metrics: planned vs actual (scope, timeline, budget), trend indicators
5. Risks: top 3 with probability, impact, mitigation, owner — don't bury bad news
6. Frequency: weekly for active projects, bi-weekly for steady-state, daily during crisis

### Executive Summaries
1. Lead with the ask: what decision or action do you need from the reader?
2. Context: 2-3 sentences of background — assume the reader has limited context
3. Current state: data-driven, RAG status, key metrics
4. Options: if decision needed, present 2-3 options with pros/cons and recommendation
5. One page max: executives scan, they don't read — every word must earn its place
6. So what: end with clear next steps, owners, and timeline

### Escalation Protocols
1. Define escalation triggers: timeline slip >X days, budget overrun >Y%, critical blocker >Z hours
2. Escalation path: team lead → project manager → sponsor → steering committee
3. Each level has: response time SLA, decision authority, communication template
4. Escalation is not failure: it's a mechanism for getting help — normalize it
5. Document: every escalation logged with trigger, action taken, resolution, lessons learned
6. De-escalation: define criteria for returning to normal management

## Przykłady

### RACI matrix
```
## RACI — Payment System Migration

| Activity              | PM  | Tech Lead | Backend | Frontend | QA  | Sponsor |
|-----------------------|-----|-----------|---------|----------|-----|---------|
| Project charter       | A,R | C         | I       | I        | I   | A       |
| Architecture design   | I   | A,R       | C       | C        | I   | I       |
| API development       | I   | A         | R       | I        | I   | I       |
| UI implementation     | I   | A         | C       | R        | I   | I       |
| Test plan             | C   | C         | C       | C        | A,R | I       |
| Go/No-Go decision     | R   | C         | I       | I        | C   | A       |
| Stakeholder comms     | A,R | I         | I       | I        | I   | C       |
```

### Weekly status report
```
## Project Status — Week 14 | Payment Migration

Overall Status: 🟡 AMBER

Executive Summary: Backend API migration 85% complete (on track).
Frontend integration delayed 3 days due to design change request.
Mitigation: parallel workstreams activated, revised target holds.

Key Accomplishments:
- Stripe v3 API integration tested in staging (12/14 endpoints passing)
- Data migration script validated on 100K records (0 errors)

Risks & Issues:
| # | Risk/Issue          | P  | I  | Mitigation              | Owner    | Due    |
|---|--------------------|----|----|-----------------------|----------|--------|
| 1 | Design change delay | H  | M  | Parallel frontend work | Anna     | Apr 12 |
| 2 | Sandbox rate limits | M  | H  | Request limit increase | Marek    | Apr 10 |

Next Steps:
- Complete remaining 2 API endpoints (Marek, Apr 11)
- Frontend integration sprint (Anna + Kasia, Apr 8-12)
- Load testing in staging (QA, Apr 15)
```

## Anty-wzorce

1. **No stakeholder map**: assuming you know who matters — fix: formal mapping at project start
2. **RACI with multiple A's**: shared accountability = no accountability — fix: exactly one A per row
3. **Status report as novel**: 5-page reports nobody reads — fix: 1 page, lead with summary and RAG
4. **Hiding bad news**: burying risks in footnotes — fix: risks front and center, escalate early
5. **One-size communication**: same update for executives and developers — fix: tailor depth and focus per audience
6. **Escalation as blame**: punishing people who escalate — fix: reward early escalation, punish surprises
7. **Stale RACI**: created at kickoff, never updated — fix: review at every phase transition
8. **Over-consulting**: too many C's slowing decisions — fix: minimize consulted roles, trust the accountable person
