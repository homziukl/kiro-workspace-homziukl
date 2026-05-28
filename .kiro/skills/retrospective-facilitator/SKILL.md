---
name: "Retrospective Facilitator"
version: "1.0.0"
description: "Start/Stop/Continue, 4Ls, Sailboat, action items, improvement metrics"
tags:
  - retrospective
  - agile
  - continuous-improvement
  - start-stop-continue
  - team-health
  - action-items
---

# Retrospective Facilitator

## Kiedy używać
Aktywuj ten skill gdy:
- Facylitacja retrospektywy sprintu lub projektu
- Wybór formatu retro (Start/Stop/Continue, 4Ls, Sailboat, Mad/Sad/Glad)
- Generowanie action items z retro
- Tracking improvement metrics między retro
- Review previous action items (accountability loop)

## Instrukcje

### Retro Formats

**Start/Stop/Continue** (classic, simple):
```
START: things we should begin doing
  - "Start pair programming on complex features"
  - "Start writing acceptance criteria before sprint"

STOP: things we should stop doing
  - "Stop skipping code reviews for 'small' changes"
  - "Stop scheduling meetings during focus time"

CONTINUE: things that work well, keep doing
  - "Continue daily standups at 9:15"
  - "Continue mob programming for onboarding"
```

**4Ls** (Liked, Learned, Lacked, Longed for):
```
LIKED: what went well, what we enjoyed
LEARNED: new insights, skills, discoveries
LACKED: what was missing, what we needed but didn't have
LONGED FOR: what we wish we had, future improvements
```

**Sailboat** (visual metaphor):
```
        🏝️ Island = Goal (where we want to go)
        
        ⛵ Boat = Team
        
  💨 Wind = What propels us forward (strengths, tailwinds)
  ⚓ Anchor = What holds us back (blockers, drag)
  🪨 Rocks = Risks ahead (potential problems)
  ☀️ Sun = What makes us happy (team morale boosters)
```

**Mad/Sad/Glad** (emotion-based):
```
MAD 😡: things that frustrated or angered us
SAD 😢: things that disappointed us or we wish were different
GLAD 😊: things that made us happy or proud
```

### Retro Facilitation Flow (60 min)
```
1. OPENING (5 min)
   - Safety check: "On a scale of 1-5, how safe do you feel speaking up?"
   - Review previous action items: completed? still open?
   - Set the stage: "What's the goal of today's retro?"

2. GATHER DATA (15 min)
   - Silent brainstorming: everyone writes sticky notes (3 min)
   - Share and group: read aloud, cluster similar items
   - Dot vote: 3 dots per person on most important topics

3. GENERATE INSIGHTS (20 min)
   - Discuss top 3 voted topics
   - For each: "Why is this happening?" (root cause)
   - "What can we do about it?" (brainstorm solutions)

4. DECIDE ACTIONS (15 min)
   - Select max 3 action items (more = nothing gets done)
   - Each action: WHO does WHAT by WHEN
   - Assign owner for each action
   - Add to sprint backlog or action board

5. CLOSE (5 min)
   - "What was the most valuable part of this retro?"
   - Thank the team
   - Schedule next retro
```

### Action Item Template
```markdown
## Retro Action Items — Sprint [X] — [Date]

### New Actions
| # | Action | Owner | Due | Status |
|---|--------|-------|-----|--------|
| 1 | [specific action] | [name] | [date] | ⬜ Open |
| 2 | [specific action] | [name] | [date] | ⬜ Open |
| 3 | [specific action] | [name] | [date] | ⬜ Open |

### Carry-Forward (from previous retros)
| # | Action | Owner | Due | Status | Age |
|---|--------|-------|-----|--------|-----|
| 1 | [action] | [name] | [date] | 🔄 In Progress | 2 sprints |

### Completed This Sprint
| # | Action | Owner | Completed | Impact |
|---|--------|-------|-----------|--------|
| 1 | [action] | [name] | [date] | [result] |
```

### Improvement Metrics
```
Track across retros:
  - Action item completion rate (target: >80%)
  - Recurring themes (same issue appearing 3+ times = systemic)
  - Team satisfaction trend (safety check scores over time)
  - Velocity trend (is improvement reflected in delivery?)
  - Cycle time trend (are we getting faster?)

Red flags:
  - Same action item open for 3+ sprints → escalate or drop
  - Safety check score < 3 → address psychological safety first
  - No actions completed → retro is theater, not improvement
```

### Safety Check
```
Before retro starts, anonymous poll:

"How safe do you feel sharing honest feedback in this retro?"
  5 = Completely safe, I'll share anything
  4 = Safe, I'll share most things
  3 = Somewhat safe, I'll be careful what I say
  2 = Not very safe, I'll keep quiet on sensitive topics
  1 = Not safe at all, I won't share honestly

If average < 3: address safety before proceeding with retro
  - Switch to anonymous format (written, not verbal)
  - Have 1:1 conversations instead
  - Investigate root cause of low safety
```

## Przykłady

### Example: Sprint retro output
```
Sprint 12 Retro — Team Alpha — 2024-01-15

Top 3 Topics (by votes):
1. Deployments are too slow (8 votes)
2. Unclear acceptance criteria (6 votes)
3. Great collaboration on auth feature (5 votes — celebrate!)

Actions:
1. Set up parallel CI pipeline — Owner: Dave — Due: Jan 22
2. AC template in Jira — Owner: Alice — Due: Jan 19
3. Team lunch to celebrate auth launch — Owner: Bob — Due: Jan 17

Previous actions review:
✅ Added pre-commit hooks (completed, reduced lint issues by 70%)
🔄 Pair programming schedule (in progress, 2/4 pairs active)
❌ Update onboarding docs (dropped — not prioritized, will revisit)
```

## Anty-wzorce

1. **No safety check**: people don't share real issues → retro is superficial — check safety first
2. **More than 3 actions**: too many actions = nothing gets done — focus on top 3 max
3. **No owners on actions**: "the team will do X" means nobody does X — assign specific person
4. **Skipping previous action review**: no accountability → actions forgotten — always review first
5. **Blame culture**: "who caused this?" instead of "what can we improve?" — focus on systems, not people
6. **Same format every time**: retro fatigue → disengagement — rotate formats every 3-4 sprints
7. **Manager dominates**: team stays quiet when boss talks too much — manager speaks last or not at all
8. **No celebration**: only discussing problems → demoralizing — always acknowledge what went well
