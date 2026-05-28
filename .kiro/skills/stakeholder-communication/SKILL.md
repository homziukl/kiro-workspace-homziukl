---
name: "Stakeholder Communication"
version: "1.0.0"
description: "Komunikacja ze stakeholderami: executive briefings, status updates, escalation protocols, RACI matrix, decision documents"
tags:
  - communication
  - stakeholders
  - corporate
  - amazon
  - raci
---

# Stakeholder Communication

## Kiedy używać
- Executive briefings i board presentations
- Project status updates do stakeholderów
- Escalation protocols i crisis communication
- RACI matrix creation i role clarification
- Decision documents (1-pager, 6-pager Amazon style)
- Meeting facilitation i agenda preparation
- Cross-functional alignment communication

## Instrukcje

### Stakeholder Mapping
| Stakeholder | Role | Interest | Influence | Communication |
|-------------|------|----------|-----------|---------------|
| CEO | Sponsor | High | High | Monthly 1-pager |
| VP Eng | Decision maker | High | High | Weekly sync |
| Product | Collaborator | High | Medium | Daily standup |
| Legal | Advisor | Medium | Medium | As needed |
| Finance | Informed | Low | Medium | Quarterly report |

### RACI Matrix
| Activity | PM | Eng Lead | Designer | QA | VP |
|----------|-----|----------|----------|-----|-----|
| Requirements | A | C | C | I | I |
| Architecture | C | R/A | I | C | I |
| Design | C | C | R/A | I | I |
| Implementation | I | R/A | C | C | I |
| Testing | C | C | I | R/A | I |
| Launch Decision | R | C | C | C | A |

- **R** = Responsible (does the work)
- **A** = Accountable (final decision maker, only ONE per activity)
- **C** = Consulted (provides input before decision)
- **I** = Informed (notified after decision)

### Executive Briefing Format (1-pager)
```markdown
# [Topic] — Executive Brief
Date: [Date] | Author: [Name] | Decision needed by: [Date]

## TL;DR
[2-3 sentences: situation, recommendation, expected outcome]

## Context
[Why this matters now — customer impact, business impact]

## Options
| Option | Pros | Cons | Cost | Timeline |
|--------|------|------|------|----------|
| A: [Name] | [1-2] | [1-2] | $X | N weeks |
| B: [Name] | [1-2] | [1-2] | $Y | M weeks |
| C: Do nothing | No cost | [Risks] | $0 | N/A |

## Recommendation
Option [A/B] because [data-driven justification].
Expected outcome: [specific, measurable result].

## Ask
[Specific decision or approval needed]
```

### Amazon 6-Pager Format
```markdown
# [Title]
Author: [Name] | Date: [Date] | Status: Draft/Review/Final

## Introduction
[Problem statement — start with customer]

## Tenets
1. [Principle 1] — over [trade-off]
2. [Principle 2] — over [trade-off]

## Current State
[Data-driven description of today's situation]

## Proposed Solution
[Detailed description with architecture/process]

## Alternatives Considered
[Min. 2 alternatives with pros/cons]

## Risks & Mitigations
[Key risks with mitigation plans]

## Metrics & Success Criteria
[How we'll know this worked]

## Timeline & Resources
[Milestones, dependencies, team needs]

## FAQ
[Anticipated questions from reviewers]
```

### Escalation Protocol
```
Level 1: Team Lead (response: 4h)
  Trigger: blocker affecting sprint goal
  Format: Slack message with context + ask

Level 2: Director (response: 2h)
  Trigger: blocker affecting milestone, cross-team dependency
  Format: Email with BLUF + impact + options

Level 3: VP (response: 1h)
  Trigger: customer-facing impact, SLA breach risk
  Format: Email + phone call, include: impact in $, customers affected, ETA

Level 4: C-Suite (response: 30min)
  Trigger: major incident, PR risk, regulatory issue
  Format: War room, real-time updates every 30min
```

### Meeting Communication
#### Before Meeting
- Send agenda 24h in advance
- Include pre-read materials (max 2 pages)
- State meeting goal: Decision / Information / Brainstorm
- List required attendees vs optional

#### During Meeting
- Start with goal and time check
- Amazon style: silent reading of document (first 10-15 min)
- Capture decisions and action items in real-time
- End 5 min early for summary and next steps

#### After Meeting
- Send notes within 2h: decisions, action items (owner + deadline), next meeting
- Format:
```markdown
## Meeting Notes — [Topic] — [Date]
Attendees: [Names]

### Decisions Made
1. [Decision with rationale]

### Action Items
| # | Action | Owner | Due |
|---|--------|-------|-----|
| 1 | [Action] | @name | [Date] |

### Open Questions
- [Question for follow-up]

### Next Meeting
[Date, time, agenda preview]
```

### Communication Frequency Guide
| Stakeholder Level | Frequency | Format | Depth |
|-------------------|-----------|--------|-------|
| C-Suite | Monthly / As needed | 1-pager, brief | High-level, $ impact |
| VP/Director | Weekly | Status report, sync | Trends, risks, decisions |
| Manager | Daily/Weekly | Standup, Slack | Detailed, tactical |
| Team | Daily | Standup, PR reviews | Technical, granular |
| External | Per contract/SLA | Formal report | Agreed format |

## Przykłady
See templates above for 1-pager, 6-pager, RACI, and escalation protocols.

## Anty-wzorce
- Sending same update to all stakeholders (tailor depth to audience)
- No BLUF: burying the key message in paragraph 3
- RACI with multiple Accountables per activity (only ONE A allowed)
- Escalation without context (just "it's broken" — include impact, timeline, ask)
- Meeting without agenda (wastes everyone's time)
- Meeting notes sent days later (decisions forgotten, actions delayed)
- Over-communicating: daily emails to VP about minor progress
- Under-communicating: surprising stakeholders with bad news at review
- Decision documents without alternatives (looks like you didn't think it through)
- No follow-up on action items (accountability gap)
