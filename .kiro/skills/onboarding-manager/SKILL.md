---
name: "Onboarding Manager"
version: "1.0.0"
description: "30/60/90 day plans, buddy system, ramp-up tracking, onboarding checklist, first-week experience"
tags:
  - onboarding
  - 30-60-90
  - buddy-system
  - ramp-up
  - new-hire
  - first-week
---

# Onboarding Manager

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz onboarding plan dla nowego pracownika
- Projektujesz 30/60/90 day plan z milestones
- Wdrażasz buddy system dla nowych członków zespołu
- Śledzisz ramp-up progress i time-to-productivity
- Optymalizujesz first-week experience
- Generujesz role-specific onboarding checklist (`#onboard`)

## Instrukcje

### 30/60/90 Day Framework
```
┌──────────────────────────────────────────────┐
│        Onboarding Phases                     │
│                                              │
│  Day 1-30: LEARN — absorb, observe, ask      │
│  Day 31-60: CONTRIBUTE — deliver small wins  │
│  Day 61-90: OWN — take ownership of area     │
│                                              │
│  Each phase: goals, activities, milestones   │
│  Weekly 1:1 with manager throughout          │
│  Buddy check-in: daily (week 1), then weekly │
└──────────────────────────────────────────────┘
```

### 30/60/90 Day Plan Template
```markdown
## 30/60/90 Day Plan — [Name] — [Role]

### Days 1-30: Learn
Goals: understand team, codebase, processes, culture
- [ ] Complete all IT/HR onboarding tasks
- [ ] Meet all team members 1:1 (15 min each)
- [ ] Read team documentation and architecture docs
- [ ] Shadow 3 different team members for a day each
- [ ] Complete first small task (bug fix or small feature)
- [ ] Attend all team ceremonies (standup, retro, planning)
Milestone: can explain team's mission, tech stack, and key processes

### Days 31-60: Contribute
Goals: deliver independently, build relationships cross-team
- [ ] Own and deliver 2-3 medium-sized tasks independently
- [ ] Participate in code reviews (both giving and receiving)
- [ ] Meet 5 cross-functional partners (PM, design, QA, ops)
- [ ] Present something in team meeting (demo, learning, proposal)
- [ ] Identify one improvement opportunity
Milestone: delivering at ~70% of expected velocity

### Days 61-90: Own
Goals: take ownership, drive initiatives, mentor others
- [ ] Own a feature or system area end-to-end
- [ ] Lead a project or initiative
- [ ] Contribute to on-call rotation (with buddy support)
- [ ] Document something that was tribal knowledge
- [ ] Provide feedback on onboarding process (improve for next hire)
Milestone: fully productive, operating independently
```

### First Week Experience

```markdown
## First Week Checklist
### Before Day 1 (manager prep)
- [ ] Laptop/equipment ordered and configured
- [ ] Accounts created (email, Slack, GitHub, AWS, etc.)
- [ ] Buddy assigned and briefed
- [ ] Welcome message sent with Day 1 logistics
- [ ] 30/60/90 plan drafted
- [ ] First week calendar pre-populated with key meetings

### Day 1
- [ ] Welcome meeting with manager (30 min): team overview, expectations
- [ ] Buddy lunch/coffee (informal, relationship building)
- [ ] IT setup: verify all tools and access work
- [ ] Team introduction (standup or dedicated welcome)
- [ ] First task assigned (small, achievable, confidence-building)

### Day 2-5
- [ ] 1:1 meetings with each team member
- [ ] Architecture walkthrough with tech lead
- [ ] Product demo with PM
- [ ] Development environment fully working
- [ ] First PR submitted (even if tiny)
- [ ] End-of-week check-in with manager
```

### Buddy System
Buddy responsibilities:
1. **Daily check-in** (Week 1): "How's it going? Any questions?"
2. **Weekly check-in** (Week 2-12): informal, non-managerial support
3. **Cultural guide**: explain unwritten norms, team dynamics
4. **Technical guide**: help navigate codebase, tools, processes
5. **Safe space**: someone to ask "dumb questions" without judgment

Buddy selection criteria:
- Same team, similar role (can answer technical questions)
- Tenured enough to know the ropes (6+ months)
- Good communicator, patient, approachable
- NOT the new hire's manager (different dynamic)

### Ramp-Up Tracking
```markdown
## Ramp-Up Metrics — [Name]
| Week | Tasks Completed | PR Velocity | Independence (1-5) | Manager Notes |
|------|----------------|-------------|-------------------|---------------|
| 1 | 1 (guided) | 1 PR | 1 — fully guided | Good questions, engaged |
| 2 | 2 (guided) | 2 PRs | 2 — some guidance | Dev env issues resolved |
| 4 | 3 (semi-independent) | 4 PRs | 3 — mostly independent | First solo feature |
| 8 | 4 (independent) | 6 PRs | 4 — independent | On-call shadow started |
| 12 | 5 (full velocity) | 8 PRs | 5 — fully autonomous | Onboarding complete |
```

## Przykłady

### Example: Role-specific onboarding additions
```
Backend Engineer: + API architecture review, database schema walkthrough, deployment pipeline
Frontend Engineer: + design system tour, component library, browser testing setup
Engineering Manager: + skip-level 1:1s, team health data, budget overview, HR processes
Product Manager: + customer interviews, analytics dashboard, roadmap review
```

### Example: Onboarding feedback survey (sent at Day 30)
```
1. "I had the tools and access I needed on Day 1" (1-5)
2. "My buddy was helpful and available" (1-5)
3. "I understood what was expected of me" (1-5)
4. "I felt welcomed by the team" (1-5)
5. "The onboarding process was well-organized" (1-5)
6. "What would you improve about the onboarding experience?" (open text)
```

## Anty-wzorce

1. **Sink or swim**: no structured onboarding, "figure it out" — fix: 30/60/90 plan with buddy
2. **Information firehose**: 8 hours of presentations on Day 1 — fix: spread learning over weeks
3. **No buddy**: new hire has no go-to person — fix: assign buddy before Day 1
4. **Broken Day 1**: laptop not ready, accounts not created — fix: pre-Day 1 checklist for manager
5. **No milestones**: unclear when onboarding is "done" — fix: explicit milestones per phase
6. **Manager absent**: manager traveling during new hire's first week — fix: never schedule hire during manager absence
7. **One-size-fits-all**: same onboarding for junior and senior — fix: role-specific and level-specific plans
8. **No feedback loop**: never asking new hires about the experience — fix: Day 30 survey, iterate
