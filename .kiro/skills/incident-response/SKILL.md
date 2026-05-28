---
name: "Incident Response"
version: "1.0.0"
description: "Runbooks, escalation procedures, postmortem templates, blameless retrospectives, on-call rotation"
tags:
  - incident
  - response
  - postmortem
  - on-call
  - runbook
  - sre
---

# Incident Response

## Kiedy używać
Aktywuj ten skill gdy:
- Wykryto incydent produkcyjny wymagający natychmiastowej reakcji
- Tworzenie runbooków dla znanych scenariuszy awarii
- Pisanie postmortem po incydencie
- Projektowanie procesu on-call i eskalacji
- Przeprowadzanie blameless retrospective

## Instrukcje

### Incident Severity Levels
| Level | Name     | Impact                          | Response Time | Example                    |
|-------|----------|---------------------------------|---------------|----------------------------|
| SEV1  | Critical | Service down, data loss, security breach | 15 min | Production database down   |
| SEV2  | Major    | Significant degradation, partial outage | 30 min | Payment processing failing |
| SEV3  | Minor    | Limited impact, workaround exists | 2 hours | Slow dashboard loading     |
| SEV4  | Low      | Cosmetic, no user impact        | Next business day | Typo in error message |

### Incident Response Roles
- **Incident Commander (IC)**: owns the incident, coordinates response, makes decisions
- **Technical Lead**: drives investigation and fix, delegates technical tasks
- **Communications Lead**: updates stakeholders, status page, customers
- **Scribe**: documents timeline, decisions, actions in real-time

### Incident Response Flow
```
1. DETECT → Alert fires or user reports issue
2. TRIAGE → Assess severity, assign IC, open incident channel
3. COMMUNICATE → Update status page, notify stakeholders
4. INVESTIGATE → Identify root cause, check recent changes
5. MITIGATE → Stop the bleeding (rollback, scale, failover)
6. RESOLVE → Fix the root cause, verify resolution
7. COMMUNICATE → Confirm resolution, update status page
8. POSTMORTEM → Blameless review within 48 hours
```

### Runbook Template
```markdown
# Runbook: [Alert Name]

## Overview
What this alert means and why it matters.

## Severity: SEV[X]

## Quick Check (< 2 minutes)
1. Check [dashboard URL] — is the metric actually elevated?
2. Check [deployment log] — was there a recent deploy?
3. Check [dependency status] — are external services healthy?

## Investigation Steps
1. [Step 1 with exact command or URL]
2. [Step 2]
3. [Step 3]

## Mitigation Options
- **Option A (fastest)**: Rollback last deployment
  ```bash
  kubectl rollout undo deployment/myapp -n production
  ```
- **Option B**: Scale up to handle load
  ```bash
  kubectl scale deployment/myapp --replicas=10 -n production
  ```
- **Option C**: Enable circuit breaker for failing dependency

## Escalation
If not resolved in 30 minutes:
- Page [Team Lead] via PagerDuty
- Escalate to [VP Engineering] if customer-facing impact > 1 hour

## Post-Resolution
- [ ] Verify metrics returned to normal
- [ ] Update status page
- [ ] Schedule postmortem within 48 hours
```

### Postmortem Template
```markdown
# Postmortem: [Incident Title]
Date: [Date] | Duration: [X hours] | Severity: SEV[X]
Author: [Name] | Reviewers: [Names]

## Summary
[2-3 sentences: what happened, impact, resolution]

## Impact
- Duration: [start time] to [end time] ([X] hours)
- Users affected: [number or percentage]
- Revenue impact: [if applicable]
- Data impact: [any data loss or corruption]

## Timeline (UTC)
| Time  | Event                                    |
|-------|------------------------------------------|
| 14:00 | Deploy v2.3.1 to production              |
| 14:05 | Error rate increases from 0.1% to 15%    |
| 14:08 | PagerDuty alert fires, IC assigned       |
| 14:15 | Root cause identified: DB migration bug   |
| 14:20 | Rollback initiated                       |
| 14:25 | Service restored, error rate normal      |

## Root Cause
[Technical explanation of what went wrong and why]

## What Went Well
- Alert fired within 3 minutes of issue
- Rollback procedure worked as documented

## What Went Wrong
- Migration wasn't tested against production data volume
- No canary deployment for database changes

## Action Items
| # | Action                              | Owner  | Deadline   | Status |
|---|-------------------------------------|--------|------------|--------|
| 1 | Add migration dry-run to CI pipeline| DevOps | 2024-02-01 | Open   |
| 2 | Implement canary for DB migrations  | SRE    | 2024-02-15 | Open   |
| 3 | Add runbook for migration failures  | SRE    | 2024-01-25 | Open   |

## Lessons Learned
[Key takeaways for the team and organization]
```

### On-Call Best Practices
- Rotation: weekly, with handoff meeting (open issues, context)
- Compensation: on-call pay or time off in lieu
- Escalation: clear path if primary can't respond in 15 minutes
- Tooling: PagerDuty/OpsGenie with phone + SMS + app notification
- Load: max 2 pages per on-call shift (otherwise fix the alerts)
- Runbooks: every alert has a runbook — no guessing at 3 AM

## Przykłady

### Example: Incident communication template
```
🔴 INCIDENT — [Title]
Severity: SEV2 | IC: [Name] | Channel: #incident-2024-01-15

Status: INVESTIGATING
Impact: [Description of user impact]
Started: 14:00 UTC
Next update: 14:30 UTC

What we know:
- Error rate spiked to 15% at 14:00
- Correlated with deploy v2.3.1
- Investigating rollback

Actions:
- [Name] is rolling back deployment
- [Name] is monitoring metrics
```

## Anty-wzorce

1. **Blame culture**: "who broke it?" → focus on "what broke and how do we prevent it?"
2. **No incident commander**: everyone investigating independently — assign clear roles
3. **Silent incidents**: fixing without communicating — always update stakeholders
4. **No postmortem**: "we fixed it, let's move on" — you'll have the same incident again
5. **Action items without owners**: "we should improve X" — assign owner and deadline
6. **Alert fatigue**: 50 alerts per shift — fix noisy alerts, they mask real problems
