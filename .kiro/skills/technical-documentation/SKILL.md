---
name: "Technical Documentation"
version: "1.0.0"
description: "Tworzenie dokumentacji technicznej: design docs, runbooks, postmortems, architecture docs, API docs, onboarding guides"
tags:
  - documentation
  - technical
  - corporate
  - design-doc
  - runbook
---

# Technical Documentation

## Kiedy używać
- Design documents (przed implementacją)
- Runbooks (operational procedures)
- Postmortems / Incident Reports (po incydentach)
- Architecture Decision Records (ADR)
- API documentation
- Onboarding guides dla nowych członków zespołu
- System documentation i architecture overviews

## Instrukcje

### Design Document (Amazon Style)
```markdown
# [Title] — Design Document
Author: [Name] | Date: [Date] | Status: Draft/Review/Approved
Reviewers: [Names]

## 1. Problem Statement
[What problem are we solving? Start with customer impact.]

## 2. Tenets
1. [Principle 1] — over [trade-off]
2. [Principle 2] — over [trade-off]
(Tenets guide decisions when trade-offs arise)

## 3. Background
[Context needed to understand the problem]

## 4. Proposed Solution
### Architecture
[Diagram + description of components and data flow]

### API Design
[Key endpoints, request/response formats]

### Data Model
[Schema, relationships, storage decisions]

## 5. Alternatives Considered
| Approach | Pros | Cons | Why not chosen |
|----------|------|------|---------------|
| Alt A | [+] | [-] | [Reason] |
| Alt B | [+] | [-] | [Reason] |

## 6. Operational Excellence
- Monitoring: [What metrics, what alerts]
- Logging: [What to log, retention policy]
- Rollback: [How to revert if something goes wrong]
- Scaling: [How system handles 10x load]

## 7. Security
- Threat model: [Key threats and mitigations]
- Data classification: [PII, confidential, public]
- Access control: [Who can access what]
- Encryption: [At rest, in transit]

## 8. Cost Estimate
| Resource | Monthly Cost | Annual Cost |
|----------|-------------|-------------|
| Compute | $X | $Y |
| Storage | $X | $Y |
| Network | $X | $Y |
| **Total** | **$X** | **$Y** |

## 9. Timeline
| Milestone | Date | Dependencies |
|-----------|------|-------------|
| Design approved | W1 | Reviewers available |
| MVP complete | W4 | API contracts finalized |
| Testing complete | W6 | Test environment ready |
| Launch | W8 | Security review passed |

## 10. FAQ
Q: [Anticipated question]
A: [Answer]
```

### Runbook Template
```markdown
# Runbook: [Service Name] — [Procedure Name]
Last updated: [Date] | Owner: [Team]

## When to Use
[Trigger conditions — what alert/situation triggers this runbook]

## Prerequisites
- [ ] Access to [system/tool]
- [ ] Permissions: [specific roles needed]
- [ ] Tools: [CLI, dashboard URLs]

## Steps
### Step 1: [Action Name]
```bash
# Command to execute
kubectl get pods -n production | grep [service-name]
```
Expected output: [What you should see]
If unexpected: [What to do]

### Step 2: [Action Name]
[Instructions with exact commands]

### Step 3: Verify
[How to confirm the procedure worked]

## Rollback
If something goes wrong:
1. [Rollback step 1]
2. [Rollback step 2]
3. Verify: [How to confirm rollback worked]

## Escalation
- First: [Team Slack channel]
- If no response in 15 min: [On-call engineer phone]
- If critical: [VP/Director contact]

## Related Runbooks
- [Link to related runbook 1]
- [Link to related runbook 2]
```

### Postmortem Template (Blameless)
```markdown
# Postmortem: [Incident Title]
Date: [Date] | Severity: [SEV1/SEV2/SEV3] | Duration: [Xh Ym]
Author: [Name] | Status: Draft/Review/Final

## Summary
[1-2 sentences: what happened, how long, who was affected]

## Impact
- Customers affected: [Number]
- Revenue impact: [$Amount]
- SLA breach: [Yes/No, which SLA]
- Data loss: [Yes/No, details]

## Timeline (UTC)
| Time | Event |
|------|-------|
| 14:00 | Config change deployed |
| 14:05 | Error rate spike detected by monitoring |
| 14:10 | On-call paged |
| 14:15 | Investigation started |
| 14:30 | Root cause identified |
| 14:35 | Rollback initiated |
| 14:45 | Service restored |
| 15:00 | All-clear confirmed |

## Root Cause (5 Whys)
1. Why did the service fail? → Connection pool exhausted
2. Why was the pool exhausted? → New config reduced pool size from 100 to 10
3. Why was pool size reduced? → Config change didn't account for production load
4. Why wasn't it caught? → No load test in staging for config changes
5. Why no load test? → Config changes bypass standard deployment pipeline

Root cause: Config changes lack the same validation as code changes.

## What Went Well
- Monitoring detected the issue within 5 minutes
- On-call responded within 10 minutes
- Rollback procedure worked as documented

## What Went Wrong
- Config change bypassed deployment pipeline
- No automated validation for config changes
- Staging environment doesn't match production load

## Action Items
| # | Action | Owner | Priority | Due | Status |
|---|--------|-------|----------|-----|--------|
| 1 | Add config changes to deployment pipeline | @alice | P1 | W14 | Not Started |
| 2 | Load test for config changes | @bob | P1 | W15 | Not Started |
| 3 | Staging load generator | @carol | P2 | W16 | Not Started |

## Lessons Learned
[What we'll do differently going forward]
```

### Architecture Decision Record (ADR)
```markdown
# ADR-[NNN]: [Decision Title]
Date: [Date] | Status: Proposed/Accepted/Deprecated/Superseded
Deciders: [Names]

## Context
[What is the issue that we're seeing that is motivating this decision?]

## Decision
[What is the change that we're proposing and/or doing?]

## Consequences
### Positive
- [Benefit 1]
- [Benefit 2]

### Negative
- [Trade-off 1]
- [Trade-off 2]

### Neutral
- [Side effect that's neither good nor bad]

## Alternatives Considered
[What other options were evaluated and why they were rejected]
```

### Onboarding Guide Template
```markdown
# Onboarding Guide: [Team/Project Name]
Last updated: [Date]

## Welcome!
[Brief team mission and what we build]

## Day 1
- [ ] Get access: [List of systems, how to request]
- [ ] Set up dev environment: [Link to setup guide]
- [ ] Read: [Architecture overview doc]
- [ ] Meet: [Key people and their roles]

## Week 1
- [ ] Complete: [First small task/PR]
- [ ] Read: [Design docs for current project]
- [ ] Shadow: [On-call rotation, deployment]
- [ ] Attend: [Key meetings]

## Month 1
- [ ] Own: [First feature end-to-end]
- [ ] Present: [Tech talk or demo]
- [ ] Contribute: [Update documentation you found confusing]

## Key Resources
| Resource | Link | Description |
|----------|------|-------------|
| Architecture | [Link] | System overview |
| Runbooks | [Link] | Operational procedures |
| On-call | [Link] | Rotation and escalation |
| Style guide | [Link] | Coding standards |
```

## Przykłady
See templates above.

## Anty-wzorce
- Design doc po implementacji (powinien być PRZED)
- Runbook bez rollback steps (what if it goes wrong?)
- Postmortem z blame (focus na systemy, nie ludzi)
- Dokumentacja bez daty (nie wiadomo czy aktualna)
- Brak reviewers na design doc (echo chamber)
- Copy-paste documentation (outdated within weeks)
- No ownership (who maintains this doc?)
- Too much detail in design doc (implementation details change — focus on WHY and WHAT, not HOW)
- Onboarding guide that assumes knowledge (explain acronyms, link to context)
