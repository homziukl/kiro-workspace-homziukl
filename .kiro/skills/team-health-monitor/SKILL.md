---
name: "Team Health Monitor"
version: "1.0.0"
description: "Morale assessment, engagement surveys, burnout detection, Tuckman/Lencioni, psychological safety"
tags:
  - team-health
  - engagement
  - burnout
  - psychological-safety
  - tuckman
  - lencioni
  - morale
---

# Team Health Monitor

## Kiedy używać
Aktywuj ten skill gdy:
- Oceniasz zdrowie i morale zespołu
- Projektujesz lub analizujesz engagement survey
- Wykrywasz early warning signs of burnout
- Stosujesz Tuckman stages lub Lencioni's 5 Dysfunctions
- Budujesz psychological safety w zespole
- Przeprowadzasz team health check (`#team-health`)

## Instrukcje

### Team Health Dimensions
```
┌──────────────────────────────────────────────┐
│        Team Health Radar                     │
│                                              │
│  1. Psychological Safety — can I speak up?   │
│  2. Engagement — am I motivated?             │
│  3. Workload — is it sustainable?            │
│  4. Clarity — do I know what's expected?     │
│  5. Growth — am I developing?               │
│  6. Belonging — do I feel included?          │
│  7. Trust — do I trust my team/manager?      │
│  8. Purpose — does my work matter?           │
│                                              │
│  Score each 1-5, track monthly trends        │
└──────────────────────────────────────────────┘
```

### Burnout Detection
Early warning signals (individual):
- Increased cynicism or negativity in meetings
- Declining quality of work or missed deadlines
- Withdrawal from team activities and social interactions
- Increased sick days or late arrivals
- Resistance to new projects or responsibilities

Team-level burnout signals:
- Attrition spike (>20% annualized)
- Overtime consistently >10% of regular hours
- Sprint velocity declining for 3+ sprints
- Increase in "just get it done" shortcuts
- Decrease in voluntary contributions (code reviews, mentoring)

Response framework:
1. **Acknowledge**: name the problem openly
2. **Assess**: 1:1 conversations, anonymous survey
3. **Act**: reduce scope, add resources, eliminate low-value work
4. **Sustain**: monitor workload metrics, enforce sustainable pace

### Tuckman's Stages of Team Development
```
Forming → Storming → Norming → Performing → Adjourning

Forming:  Polite, cautious, dependent on leader
          Action: set clear expectations, build relationships
          
Storming: Conflict, power struggles, frustration
          Action: facilitate healthy conflict, clarify roles
          
Norming:  Cohesion, shared norms, trust building
          Action: reinforce positive behaviors, delegate more
          
Performing: High autonomy, effective collaboration
            Action: remove obstacles, celebrate, stretch goals
            
Adjourning: Project ends, team disbands
            Action: retrospective, celebrate, knowledge transfer
```

### Lencioni's 5 Dysfunctions
```
        ┌─────────────────────┐
        │ Inattention to      │  ← Focus on team results
        │ RESULTS              │     over individual ego
        ├─────────────────────┤
        │ Avoidance of        │  ← Hold each other
        │ ACCOUNTABILITY       │     accountable
        ├─────────────────────┤
        │ Lack of             │  ← Commit to decisions
        │ COMMITMENT           │     even with disagreement
        ├─────────────────────┤
        │ Fear of             │  ← Engage in healthy
        │ CONFLICT             │     debate and disagreement
        ├─────────────────────┤
        │ Absence of          │  ← Foundation: vulnerability
        │ TRUST                │     and psychological safety
        └─────────────────────┘
```

### Psychological Safety Assessment
Questions to assess (anonymous, 1-5 scale):
1. "If I make a mistake on this team, it is held against me" (reverse)
2. "I feel safe to take risks on this team"
3. "It is easy to ask other team members for help"
4. "No one on this team would deliberately undermine my efforts"
5. "My unique skills and talents are valued on this team"
6. "I can bring up problems and tough issues"

Building psychological safety:
- Leader goes first: share own mistakes and learnings
- Respond to vulnerability with curiosity, not judgment
- Frame failures as learning opportunities
- Celebrate speaking up, even when the news is bad
- Blameless postmortems for incidents

### Engagement Survey Design
```markdown
## Pulse Survey (monthly, 5 questions, 2 minutes)
1. "I would recommend this team as a great place to work" (eNPS)
2. "I have the resources I need to do my job well" (enablement)
3. "My workload is sustainable" (burnout risk)
4. "I'm learning and growing in my role" (development)
5. "I feel valued for my contributions" (recognition)

Scale: 1 (Strongly Disagree) to 5 (Strongly Agree)
+ One open text: "What's one thing we could improve?"
```

## Przykłady

### Example: Team health dashboard
```
| Dimension | Score | Trend | Action |
|-----------|-------|-------|--------|
| Psychological Safety | 4.2/5 | → stable | Maintain |
| Engagement | 3.8/5 | ↓ declining | Investigate in 1:1s |
| Workload | 2.9/5 | ↓ declining | 🔴 Reduce scope or add resources |
| Clarity | 4.0/5 | ↑ improving | Continue |
| Growth | 3.5/5 | → stable | Add stretch assignments |
| Belonging | 4.1/5 | → stable | Maintain |
| Trust | 4.3/5 | ↑ improving | Continue |
| Purpose | 3.9/5 | → stable | Connect work to customer impact |
```

## Anty-wzorce

1. **Survey without action**: collecting data but never acting on it — fix: share results + action plan within 2 weeks
2. **Ignoring burnout signals**: "they'll be fine" — fix: proactive 1:1s when signals appear
3. **Forced fun**: mandatory team building when trust is broken — fix: address root cause first
4. **Anonymous survey not anonymous**: small team where answers are identifiable — fix: aggregate results, external tool
5. **Measuring once**: annual survey only — fix: monthly pulse + quarterly deep dive
6. **Manager blind spot**: manager rates team health higher than team does — fix: anonymous data, skip-level 1:1s
7. **Blame culture**: punishing mistakes destroys psychological safety — fix: blameless postmortems, leader vulnerability
8. **All talk no change**: discussing health without changing workload/processes — fix: concrete actions with deadlines
