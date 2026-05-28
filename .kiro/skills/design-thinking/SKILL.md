---
name: "Design Thinking"
version: "1.0.0"
description: "Empathy mapping, problem definition, ideation (SCAMPER, Crazy 8s), prototyping, user testing"
tags:
  - design-thinking
  - empathy-mapping
  - ideation
  - prototyping
  - user-testing
  - scamper
---

# Design Thinking

## Kiedy używać
Aktywuj ten skill gdy:
- Rozwiązywanie złożonych problemów z perspektywy użytkownika
- Empathy mapping i user research synthesis
- Ideation sessions (SCAMPER, Crazy 8s, How Might We)
- Rapid prototyping i user testing
- Definiowanie problemu (problem statement, Point of View)

## Instrukcje

### Design Thinking Process (5 Phases)
```
1. EMPATHIZE → 2. DEFINE → 3. IDEATE → 4. PROTOTYPE → 5. TEST
     ↑                                                      │
     └──────────────── iterate ─────────────────────────────┘
```

### Phase 1: Empathize
```markdown
## Empathy Map — [User Persona]

### Says
- Direct quotes from interviews
- "I wish I could..."
- "The hardest part is..."

### Thinks
- What are they really thinking?
- Concerns they don't voice
- Assumptions and beliefs

### Does
- Observable behaviors
- Workarounds they use
- Steps in their current process

### Feels
- Emotions: frustrated, anxious, excited
- Pain points and delights
- What motivates them
```

### Phase 2: Define (Problem Statement)
```
Point of View (POV) format:
  [User] needs [need] because [insight]

Example:
  "A busy parent needs a way to quickly find healthy recipes
   because they feel guilty about feeding their kids fast food
   but don't have time to browse cookbooks."

How Might We (HMW) questions:
  - "How might we make healthy cooking feel effortless?"
  - "How might we help parents plan meals in under 5 minutes?"
  - "How might we make kids excited about healthy food?"
```

### Phase 3: Ideate

**SCAMPER Technique:**
| Letter | Question | Example |
|--------|----------|---------|
| S — Substitute | What can we replace? | Replace manual input with voice |
| C — Combine | What can we merge? | Combine recipe + shopping list |
| A — Adapt | What can we borrow from elsewhere? | Adapt Tinder swipe for recipe selection |
| M — Modify | What can we change? | Modify portions for family size |
| P — Put to other use | What else can it do? | Use meal data for nutrition tracking |
| E — Eliminate | What can we remove? | Remove registration requirement |
| R — Reverse | What if we flip it? | Let kids choose meals for parents |

**Crazy 8s (rapid sketching):**
```
1. Fold paper into 8 sections
2. Set timer: 8 minutes (1 minute per section)
3. Sketch one idea per section — rough is fine
4. No judgment, no erasing — quantity over quality
5. Share and discuss — vote on top 3
```

**Dot Voting:**
- Each participant gets 3 dots
- Place dots on favorite ideas (can stack on one)
- Top-voted ideas move to prototyping

### Phase 4: Prototype
```
Prototype fidelity levels:
  Paper sketch → Wireframe → Clickable mockup → Functional prototype

Rules:
  - Build the minimum needed to test the hypothesis
  - Prototype should take hours, not weeks
  - It's disposable — don't get attached
  - Focus on the core interaction, not polish
```

### Phase 5: Test
```markdown
## User Test Script

### Introduction (2 min)
"We're testing the design, not you. There are no wrong answers."

### Tasks (15-20 min)
1. "Show me how you would [primary task]"
2. "What do you expect to happen when you tap [element]?"
3. "How would you [secondary task]?"

### Debrief (5 min)
- "What was the easiest part?"
- "What was confusing?"
- "Would you use this? Why/why not?"

### Observer Notes
| Task | Success? | Time | Observations | Quotes |
|------|----------|------|-------------|--------|
| 1 | ✅/❌ | Xs | [notes] | "[quote]" |
```

### Design Sprint (5-day compressed DT)
```
Monday:    Map — understand the problem, pick a target
Tuesday:   Sketch — individual solutions (Crazy 8s)
Wednesday: Decide — vote, storyboard the winner
Thursday:  Prototype — build a realistic facade
Friday:    Test — 5 user interviews
```

## Przykłady

### Example: HMW brainstorm for onboarding
```
Problem: 60% of users drop off during onboarding

HMW questions:
1. How might we make onboarding feel like a game?
2. How might we show value before asking for setup?
3. How might we let users skip and come back later?
4. How might we personalize onboarding to their role?
5. How might we reduce onboarding from 10 steps to 3?

Top voted: #2 and #5 → prototype "value-first" onboarding
```

## Anty-wzorce

1. **Skipping empathy**: jumping to solutions without understanding users — always start with research
2. **Falling in love with first idea**: anchoring on one solution — generate many, then converge
3. **Over-polished prototypes**: spending weeks on prototype — keep it rough and fast
4. **Testing with colleagues**: internal feedback ≠ user feedback — test with real target users
5. **No iteration**: one round of testing and done — iterate based on findings
6. **Too broad problem statement**: "improve the app" is not actionable — narrow to specific user need
7. **Groupthink in ideation**: loudest voice wins — use silent brainstorming first, then share
8. **Ignoring test results**: users struggled but "they'll figure it out" — if 3/5 users fail, redesign
