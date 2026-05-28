---
name: "Vision Document"
version: "1.0.0"
description: "Amazon-style vision document — press release format, tenets, non-goals, success metrics, timeline"
tags:
  - vision
  - press-release
  - tenets
  - working-backwards
  - strategy
  - non-goals
---

# Vision Document

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz vision document dla nowego produktu, zespołu lub organizacji
- Stosujesz Working Backwards approach (press release format)
- Definiujesz tenets (guiding principles z trade-offs)
- Określasz non-goals (co świadomie NIE robimy)
- Definiujesz success metrics i timeline dla wizji
- Przygotowujesz strategy narrative dla leadership review

## Instrukcje

### Vision Document Structure
```
┌──────────────────────────────────────────────┐
│        Vision Document Template              │
│                                              │
│  1. Press Release (future state, 1 page)     │
│  2. Tenets (3-5 guiding principles)          │
│  3. Current State (where we are today)       │
│  4. Non-Goals (what we won't do)             │
│  5. Success Metrics (how we measure)         │
│  6. Key Milestones (timeline to vision)      │
│  7. Risks & Dependencies                     │
│  8. Resource Requirements                    │
└──────────────────────────────────────────────┘
```

### Press Release Format (Working Backwards)
Write as if the vision is already achieved:
```markdown
## [Product/Initiative Name] — Press Release

**[City, Date]** — [Organization] today announced [achievement],
enabling [customers] to [benefit]. Previously, [customers] struggled
with [pain point], which resulted in [negative impact].

With [solution], customers can now [key capability 1], [key capability 2],
and [key capability 3]. "[Customer quote about the impact]," said
[customer name, title].

[Solution] works by [brief technical/process description]. Key features
include [feature 1], [feature 2], and [feature 3].

"[Internal leader quote about why this matters]," said [leader name, title].

To get started, [call to action]. For more information, visit [link].
```

### Tenets
Rules for good tenets:
1. Each tenet is a **trade-off**: "We prioritize X even when it means Y"
2. Someone reasonable could **disagree** with the tenet
3. Tenets are **ordered by priority** — when they conflict, higher wins
4. 3-5 tenets maximum — more = no real prioritization
5. Tenets guide **daily decisions**, not just strategy documents

```markdown
## Tenets (in priority order)
1. **Customer trust over speed**: We will never ship a feature that
   compromises customer data security, even if it delays our roadmap.
2. **Simplicity over completeness**: We prefer a simple solution that
   covers 80% of use cases over a complex one that covers 100%.
3. **Operational excellence over new features**: We invest in reliability
   and observability before building new capabilities.
```

Anti-tenets (NOT real tenets):
- "We value quality" — no one disagrees, not a trade-off
- "Customer first" — too generic, doesn't guide decisions
- "Move fast" — without specifying what you sacrifice

### Non-Goals
Explicitly state what you will NOT do:
```markdown
## Non-Goals
- We will NOT support on-premise deployment in this phase
- We will NOT build a mobile app (web-responsive is sufficient)
- We will NOT target enterprise customers (focus on SMB first)
- We will NOT build custom integrations (API-first, partners build)
```

Why non-goals matter:
- Prevents scope creep by making exclusions explicit
- Aligns stakeholders on what's out of scope
- Reduces "why didn't you think of X?" in reviews
- Can become goals in future phases

### Success Metrics
Define input AND output metrics:
```markdown
## Success Metrics
| Metric | Type | Baseline | 6-Month Target | 12-Month Target |
|--------|------|----------|---------------|----------------|
| Monthly active users | Output | 10K | 50K | 150K |
| Activation rate | Output | 25% | 45% | 60% |
| Time to first value | Input | 30 min | 10 min | 5 min |
| Weekly feature releases | Input | 1 | 2 | 3 |
| Customer NPS | Output | 35 | 50 | 65 |
| P99 latency | Input | 500ms | 200ms | 100ms |
```

### Key Milestones
```markdown
## Milestones
| Phase | Timeline | Milestone | Success Criteria |
|-------|----------|-----------|-----------------|
| Foundation | Q1 | MVP launched | 100 beta users, core flow working |
| Growth | Q2 | Public launch | 10K users, 99.9% uptime |
| Scale | Q3-Q4 | Market expansion | 50K users, 3 enterprise customers |
| Maturity | Year 2 | Market leader | 150K users, positive unit economics |
```

## Przykłady

### Example: Vision on a page
```
VISION: By 2027, every developer can deploy production-ready
infrastructure in under 5 minutes, without cloud expertise.

TENETS:
1. Developer experience over operational flexibility
2. Safe defaults over maximum configurability
3. Speed of iteration over feature completeness

NON-GOALS: Enterprise compliance features, multi-cloud support, custom networking

SUCCESS: 150K MAU, 60% activation, NPS 65+, <5min time-to-deploy
```

### Example: Tenet conflict resolution
```
Situation: Customer requests custom SSO integration (enterprise feature)
Tenet 1: "Developer experience over operational flexibility"
Tenet 2: "Speed of iteration over feature completeness"

Decision: Decline custom SSO. Instead, ship standard OAuth2 support
(covers 80% of cases) and add SSO to future enterprise phase.
Rationale: Both tenets point to simplicity and speed over completeness.
```

## Anty-wzorce

1. **Vision without press release**: abstract strategy without concrete customer benefit — fix: write the PR first
2. **Truism tenets**: "we value quality and speed" — fix: every tenet must be a trade-off someone could disagree with
3. **No non-goals**: everything is in scope — fix: explicitly list 3-5 things you will NOT do
4. **Output metrics only**: measuring results without tracking inputs — fix: pair every output with an input metric
5. **Milestone without criteria**: "launch in Q2" without definition of done — fix: specific success criteria per milestone
6. **Vision too safe**: incremental improvement disguised as vision — fix: vision should be ambitious, 3-5 year horizon
7. **Tenets not ordered**: all tenets equal priority — fix: number them, higher wins in conflict
8. **Vision document filed away**: written once, never referenced — fix: review tenets in every planning session
