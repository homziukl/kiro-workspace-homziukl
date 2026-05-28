---
name: "Time Management"
version: "1.0.0"
description: "Eisenhower matrix, time blocking, meeting audit, calendar optimization, delegation, energy management"
tags:
  - time-management
  - eisenhower
  - time-blocking
  - meeting-audit
  - calendar
  - productivity
  - energy-management
---

# Time Management

## Kiedy używać
Aktywuj ten skill gdy:
- Optymalizujesz swój kalendarz i czas pracy
- Stosujesz Eisenhower Matrix do priorytetyzacji zadań
- Przeprowadzasz meeting audit (ile czasu spędzasz na spotkaniach)
- Wdrażasz time blocking dla deep work
- Zarządzasz energią (nie tylko czasem)
- Planujesz tydzień pracy (`#weekly-plan`)

## Instrukcje

### Eisenhower Matrix
```
              URGENT              NOT URGENT
         ┌──────────────────┬──────────────────┐
IMPORTANT│ DO FIRST          │ SCHEDULE          │
         │ Crises, deadlines │ Strategy, planning│
         │ P1 incidents      │ Development, 1:1s │
         │ → Do it NOW       │ → Block time      │
         ├──────────────────┼──────────────────┤
NOT      │ DELEGATE          │ ELIMINATE         │
IMPORTANT│ Most emails       │ Time-wasters      │
         │ Some meetings     │ Unnecessary reports│
         │ → Give to someone │ → Stop doing it   │
         └──────────────────┴──────────────────┘
```

### Time Blocking
```markdown
## Ideal Week Template
| Time | Monday | Tuesday | Wednesday | Thursday | Friday |
|------|--------|---------|-----------|----------|--------|
| 8-9 | Planning | Deep work | Deep work | Deep work | Review |
| 9-10 | Standup | Standup | Standup | Standup | Standup |
| 10-12 | Deep work | 1:1s | Deep work | Meetings | Deep work |
| 12-1 | Lunch | Lunch | Lunch | Lunch | Lunch |
| 1-3 | Meetings | Deep work | Meetings | Deep work | Admin |
| 3-4 | Admin/email | Admin/email | Admin/email | Admin/email | Weekly review |
| 4-5 | Buffer | Buffer | Buffer | Buffer | Planning next week |
```

Rules:
- **Deep work blocks**: minimum 2 hours, no meetings, notifications off
- **Meeting blocks**: cluster meetings together, avoid fragmenting the day
- **Buffer blocks**: 30-60 min daily for unexpected tasks and overflow
- **Admin blocks**: email, Slack, approvals — batch process, don't react all day
- **Protected time**: mark deep work as "busy" in calendar, decline conflicts

### Meeting Audit

Analyze your calendar for the past 2 weeks:
```markdown
## Meeting Audit Results
| Category | Hours/Week | % of Time | Target | Action |
|----------|-----------|----------|--------|--------|
| 1:1s (direct reports) | 4h | 10% | 10% | ✅ Keep |
| Team ceremonies | 3h | 7.5% | 7.5% | ✅ Keep |
| Cross-functional | 6h | 15% | 10% | ⚠️ Reduce |
| Status updates | 5h | 12.5% | 5% | 🔴 Replace with async |
| Ad-hoc/unplanned | 4h | 10% | 5% | 🔴 Add office hours |
| Deep work | 10h | 25% | 35% | 🔴 Increase |
| Admin/email | 8h | 20% | 15% | ⚠️ Batch process |
```

Meeting elimination criteria:
- No clear agenda → decline or request agenda
- No decision needed → convert to async update
- >8 attendees → likely informational, read the notes instead
- Recurring with no value → cancel or reduce frequency
- You're optional → decline, ask for notes

### Energy Management
```
High energy (morning for most):  → Deep work, strategic thinking, hard problems
Medium energy (early afternoon): → Meetings, collaboration, 1:1s
Low energy (late afternoon):     → Admin, email, routine tasks

Tips:
- Protect your peak energy hours for most important work
- Don't schedule creative work after a 2-hour meeting marathon
- Take breaks: 52 min work + 17 min break (research-backed)
- Exercise, sleep, nutrition affect cognitive performance more than any productivity hack
```

### Weekly Planning Ritual
```markdown
## Friday Weekly Review (30 min)
1. Review completed tasks — celebrate wins
2. Review incomplete tasks — reschedule or delegate
3. Check next week's calendar — any conflicts? Prep needed?
4. Identify top 3 priorities for next week
5. Block deep work time for priorities
6. Clear inbox to zero (or near-zero)

## Monday Morning Start (15 min)
1. Review top 3 priorities
2. Check calendar for today
3. Identify the ONE thing that matters most today
4. Start with that ONE thing before checking email
```

## Przykłady

### Example: Before/after calendar optimization
```
BEFORE: 28h meetings/week, 8h deep work, 4h admin
AFTER:  18h meetings/week, 16h deep work, 6h admin

Changes made:
- Converted 3 status meetings to async Slack updates (-3h)
- Combined 2 weekly syncs into 1 (-1h)
- Added "office hours" instead of ad-hoc meetings (-3h)
- Declined optional meetings where notes suffice (-3h)
- Blocked 2h deep work every morning (protected)
```

## Anty-wzorce

1. **Reactive calendar**: letting others fill your calendar — fix: block time proactively, decline by default
2. **No deep work**: entire day fragmented by meetings — fix: minimum 2h uninterrupted blocks daily
3. **Email as task manager**: living in inbox — fix: batch process 2-3 times/day, use task list
4. **Meeting for everything**: defaulting to meetings — fix: async first, meeting only when needed
5. **No weekly review**: starting Monday without a plan — fix: Friday review + Monday planning ritual
6. **Ignoring energy**: scheduling hard work when tired — fix: match task difficulty to energy level
7. **No buffer**: back-to-back meetings all day — fix: 30-60 min buffer blocks daily
8. **Saying yes to everything**: overcommitting — fix: "let me check my priorities" before accepting
