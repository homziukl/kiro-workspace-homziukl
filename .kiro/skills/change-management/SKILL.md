---
name: "Change Management"
version: "1.0.0"
description: "Change management documentation: impact assessment, communication plan, training plan, rollback plan, stakeholder analysis, ADKAR model"
tags:
  - change-management
  - corporate
  - communication
  - transformation
  - adkar
---

# Change Management

## Kiedy używać
- Major system migrations (monolith → microservices, cloud migration)
- Process changes affecting multiple teams
- Organizational restructuring
- Tool/platform changes (new CI/CD, new IDE, new framework)
- Policy changes (security, compliance, workflow)
- Mergers and acquisitions integration
- Cultural transformation initiatives

## Instrukcje

### ADKAR Model
| Phase | Question | Activities |
|-------|----------|-----------|
| **A**wareness | Why is change needed? | Communication, data sharing, town halls |
| **D**esire | Do people want to change? | WIIFM (What's In It For Me), champions, incentives |
| **K**nowledge | Do people know HOW to change? | Training, documentation, workshops |
| **A**bility | Can people actually do it? | Practice, coaching, support, tools |
| **R**einforcement | Will the change stick? | Metrics, recognition, feedback loops |

### Change Impact Assessment
```markdown
# Change Impact Assessment: [Change Name]
Date: [Date] | Author: [Name] | Sponsor: [Name]

## Change Description
[What is changing and why]

## Impact Analysis
| Area | Current State | Future State | Impact Level | Affected Groups |
|------|--------------|-------------|-------------|----------------|
| Process | [How it works now] | [How it will work] | High/Med/Low | [Teams] |
| Technology | [Current tools] | [New tools] | High/Med/Low | [Teams] |
| People | [Current roles] | [New roles/skills] | High/Med/Low | [Teams] |
| Culture | [Current norms] | [New expectations] | High/Med/Low | [Everyone] |

## Stakeholder Impact Matrix
| Stakeholder | Impact | Resistance Risk | Strategy |
|-------------|--------|----------------|----------|
| Engineering | High | Medium | Early involvement, training |
| Operations | High | High | Champions program, gradual rollout |
| Management | Medium | Low | Executive briefings, metrics |
| Customers | Low | Low | Communication, support |

## Risk Assessment
| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| Adoption resistance | High | High | Champions, incentives, gradual rollout |
| Productivity dip | Medium | Medium | Training, parallel running, support |
| Knowledge loss | Medium | High | Documentation, knowledge transfer sessions |
```

### Communication Plan
```markdown
# Communication Plan: [Change Name]

## Key Messages
1. WHY: [Business reason for change — customer/data driven]
2. WHAT: [What specifically is changing]
3. WHEN: [Timeline with key dates]
4. HOW: [How it affects each group]
5. SUPPORT: [Where to get help]

## Communication Schedule
| Date | Audience | Channel | Message | Owner |
|------|----------|---------|---------|-------|
| W-4 | Leadership | Meeting | Strategic rationale | Sponsor |
| W-3 | All staff | Email | Announcement + FAQ | PM |
| W-2 | Affected teams | Workshop | Detailed walkthrough | Change Lead |
| W-1 | All staff | Town hall | Q&A session | Sponsor + Team |
| W0 | All staff | Email | Go-live confirmation | PM |
| W+1 | Affected teams | Slack | Daily tips + support | Champions |
| W+4 | All staff | Survey | Feedback collection | Change Lead |

## FAQ
Q: [Anticipated question 1]
A: [Clear, honest answer]

Q: [Anticipated question 2]
A: [Clear, honest answer]
```

### Training Plan
```markdown
# Training Plan: [Change Name]

## Training Needs Analysis
| Group | Current Skills | Required Skills | Gap | Training Type |
|-------|---------------|----------------|-----|--------------|
| Engineers | [Current] | [Required] | [Gap] | Workshop + hands-on |
| Managers | [Current] | [Required] | [Gap] | Briefing + guide |
| Support | [Current] | [Required] | [Gap] | Training + shadowing |

## Training Schedule
| Session | Audience | Format | Duration | Date | Trainer |
|---------|----------|--------|----------|------|---------|
| Overview | All | Webinar | 1h | [Date] | @name |
| Hands-on | Engineers | Workshop | 4h | [Date] | @name |
| Admin | Managers | Guide + Q&A | 2h | [Date] | @name |

## Training Materials
- [ ] Slide deck for overview session
- [ ] Hands-on lab environment
- [ ] Quick reference guide (1-page)
- [ ] Video recordings of sessions
- [ ] FAQ document
- [ ] Support channel (Slack/Teams)

## Success Metrics
| Metric | Target | Measurement |
|--------|--------|-------------|
| Training completion | 95% | LMS tracking |
| Knowledge assessment | >80% pass | Quiz scores |
| Adoption rate | >90% by W+4 | Usage metrics |
| Support tickets | <20/week by W+4 | Ticket system |
```

### Rollout Strategy Options
| Strategy | Description | Risk | Best For |
|----------|------------|------|----------|
| Big Bang | Everyone at once | High | Simple changes, small org |
| Phased | Group by group | Medium | Large org, complex changes |
| Pilot | Small group first, then expand | Low | High-risk changes, new tech |
| Parallel | Old and new run simultaneously | Low (costly) | Critical systems, zero tolerance |

### Resistance Management
| Resistance Type | Signs | Response |
|----------------|-------|----------|
| Awareness | "I didn't know about this" | More communication, multiple channels |
| Understanding | "I don't get why" | Data, customer stories, business case |
| Willingness | "I don't want to" | WIIFM, champions, leadership support |
| Ability | "I can't do it" | Training, coaching, practice time |
| Reinforcement | "We tried, went back to old way" | Metrics, recognition, remove old option |

### Change Readiness Assessment
```markdown
## Readiness Scorecard
| Factor | Score (1-5) | Notes |
|--------|------------|-------|
| Sponsor commitment | 4 | VP actively championing |
| Team awareness | 2 | Need more communication |
| Training readiness | 3 | Materials in progress |
| Technical readiness | 4 | Infrastructure ready |
| Cultural readiness | 2 | Some resistance expected |
| **Overall** | **3.0** | **Proceed with caution** |

Threshold: ≥3.5 = Go, 2.5-3.5 = Go with mitigations, <2.5 = Delay
```

## Przykłady
See templates above.

## Anty-wzorce
- Change without sponsor (no authority to drive adoption)
- Big bang rollout for complex changes (too risky)
- No communication plan (people learn from rumors)
- Training after go-live (too late, frustration)
- Ignoring resistance (it doesn't go away, it goes underground)
- No metrics for adoption (can't manage what you don't measure)
- One-size-fits-all communication (tailor to audience)
- No rollback plan (what if it fails?)
- Declaring victory too early (reinforcement phase is critical)
- Change fatigue: too many changes at once (prioritize, sequence)
