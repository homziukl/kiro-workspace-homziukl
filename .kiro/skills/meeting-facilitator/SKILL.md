---
name: "Meeting Facilitator"
version: "1.0.0"
description: "Agenda design, timeboxing, decision frameworks, action items, notes templates, follow-up"
tags:
  - meetings
  - facilitation
  - agenda
  - action-items
  - decision-making
  - timeboxing
---

# Meeting Facilitator

## Kiedy używać
Aktywuj ten skill gdy:
- Przygotowanie agendy na spotkanie (1:1, team sync, stakeholder, brainstorm, retro)
- Facylitacja spotkań z timeboxingiem i decision frameworks
- Tworzenie notatek ze spotkania z action items
- Projektowanie formatu spotkania pod cel (informacyjne, decyzyjne, kreatywne)
- Follow-up po spotkaniu (podsumowanie, tracking action items)
- Komenda `#meeting-prep` aktywuje guided workflow

## Instrukcje

### Meeting Types & Formats

| Type | Duration | Format | Output |
|------|----------|--------|--------|
| 1:1 | 30 min | Agenda: their topics → your topics → development | Notes + action items |
| Team Sync | 15-30 min | Round-robin: blockers → progress → asks | Updated board + blockers list |
| Decision Meeting | 45-60 min | Context → options → discussion → decision | Decision record + rationale |
| Brainstorm | 60-90 min | Diverge (ideas) → Converge (group + vote) | Prioritized idea list |
| Stakeholder Update | 30 min | Status → risks → asks → Q&A | Status report + decisions needed |
| Retrospective | 60 min | Format → collect → discuss → action items | Max 3 improvement actions |

### Agenda Template
```markdown
## [Meeting Name] — [Date]
**Attendees:** [names]
**Duration:** [X] min
**Goal:** [One sentence — what does success look like?]

### Agenda
| # | Topic | Owner | Time | Type |
|---|-------|-------|------|------|
| 1 | [Topic] | [Name] | 10 min | Inform / Discuss / Decide |
| 2 | [Topic] | [Name] | 15 min | Discuss / Decide |
| 3 | [Topic] | [Name] | 5 min | Decide |

### Pre-read (if any)
- [Link to document or context]

### Notes
[Captured during meeting]

### Decisions Made
- [ ] Decision 1: [what was decided] — Owner: [name]

### Action Items
- [ ] [Action] — Owner: [name] — Due: [date]
```

### Timeboxing Rules
1. Set timer for each agenda item — visible to all
2. At 80% of time: "2 minutes remaining — let's wrap up or park"
3. If not resolved: move to "parking lot" for follow-up
4. Never extend meeting beyond scheduled time — schedule follow-up instead
5. Reserve last 5 minutes for action items and next steps

### Decision Frameworks for Meetings

**DACI** (for group decisions):
- **D**river: owns the process, schedules, facilitates
- **A**pprover: makes the final call (one person)
- **C**ontributors: provide input and expertise
- **I**nformed: notified of the decision

**Fist of Five** (quick consensus):
- 5 fingers: strongly agree
- 3 fingers: can live with it
- 1 finger: strongly disagree — must discuss
- If anyone shows 1-2: hear their concern before proceeding

**2x2 Matrix** (prioritization):
```
High Impact │ Quick Win    │ Major Project
            │ (do first)   │ (plan carefully)
────────────┼──────────────┼───────────────
Low Impact  │ Fill-in      │ Don't Do
            │ (delegate)   │ (eliminate)
            └──────────────┴───────────────
              Low Effort      High Effort
```

### Meeting Notes Best Practices
- Capture decisions verbatim — "We decided to X because Y"
- Action items: WHO does WHAT by WHEN
- Note dissenting opinions — they matter for context
- Share notes within 24 hours
- Use consistent format across all meetings

### Follow-Up Protocol
```markdown
## Meeting Follow-Up — [Meeting Name] [Date]

### Summary (2-3 sentences)
[What was discussed and decided]

### Decisions
1. [Decision]: [rationale]

### Action Items
| Action | Owner | Due Date | Status |
|--------|-------|----------|--------|
| [task] | [name] | [date] | ⬜ Open |

### Parking Lot (deferred topics)
- [Topic] — to be discussed at [next meeting/async]

### Next Meeting
- Date: [date]
- Focus: [topic]
```

### Anti-Meeting Checklist
Before scheduling, ask: "Could this be an email/Slack message/async doc?"
- **Yes → async** if: status update, FYI, simple question, document review
- **No → meeting** if: complex discussion, real-time brainstorm, sensitive topic, decision with debate

## Przykłady

### Example: 1:1 agenda
```markdown
## 1:1 — Alice & Bob — 2024-01-15
**Duration:** 30 min

### Alice's Topics (15 min)
- Project X blocker: need access to staging DB
- PTO request: Feb 10-14

### Bob's Topics (10 min)
- Q1 goals check-in
- Feedback on last sprint demo

### Development (5 min)
- Progress on AWS certification
```

### Example: Decision meeting
```markdown
## Decision: API Authentication Strategy — 2024-01-15
**DACI:** Driver: Alice, Approver: Bob, Contributors: Carol, Dave
**Goal:** Choose auth strategy for public API

### Options
| Option | Pros | Cons | Effort |
|--------|------|------|--------|
| API Keys | Simple, fast | No user context | Low |
| OAuth2 + JWT | Standard, secure | Complex setup | High |
| API Keys + JWT | Flexible | Two systems | Medium |

### Decision: OAuth2 + JWT
**Rationale:** Enterprise customers require OAuth2. Investment justified by security requirements.
```

## Anty-wzorce

1. **No agenda**: meetings without agenda waste everyone's time — always share agenda 24h before
2. **No timeboxing**: discussions expand to fill available time — set and enforce time limits
3. **No decision owner**: group discussions without a clear approver lead to no decision — assign DACI
4. **Action items without owners**: "someone should do X" means nobody does X — always assign WHO and WHEN
5. **Meeting for everything**: async-first culture is more productive — default to async, meet only when needed
6. **No follow-up**: decisions and actions forgotten after meeting — send notes within 24h, track AIs
7. **Too many attendees**: more than 7 people = inefficient — invite only essential participants
8. **Recurring meetings on autopilot**: meetings that outlive their purpose — review and cancel quarterly
