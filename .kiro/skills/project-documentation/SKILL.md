---
name: "Project Documentation"
version: "1.0.0"
description: "Dokumentacja projektowa: project charter, scope document, requirements spec, test plan, deployment plan, lessons learned, handoff documentation"
tags:
  - project
  - documentation
  - pmo
  - corporate
  - planning
---

# Project Documentation

## Kiedy używać
- Project initiation (charter, scope, stakeholder register)
- Requirements documentation (BRD, FRD, user stories)
- Test planning i test strategy
- Deployment planning i release management
- Project closure i lessons learned
- Handoff documentation (team transition)
- Change request documentation

## Instrukcje

### Project Charter
```markdown
# Project Charter: [Project Name]
Sponsor: [Name] | PM: [Name] | Date: [Date]
Status: Draft/Approved

## Business Case
[Why are we doing this? Customer/business problem]

## Objectives
1. [SMART objective 1]
2. [SMART objective 2]

## Scope
### In Scope
- [Deliverable 1]
- [Deliverable 2]

### Out of Scope
- [Explicitly excluded 1]
- [Explicitly excluded 2]

## Success Criteria
| Criterion | Metric | Target |
|-----------|--------|--------|
| [Criterion 1] | [How measured] | [Target value] |

## Timeline
| Phase | Start | End | Deliverable |
|-------|-------|-----|-------------|
| Discovery | W1 | W2 | Requirements doc |
| Design | W3 | W5 | Design doc approved |
| Build | W6 | W12 | Working software |
| Test | W10 | W14 | Test report |
| Launch | W15 | W16 | Production deployment |

## Budget
| Category | Estimate | Notes |
|----------|----------|-------|
| Engineering | $X | N engineers × M weeks |
| Infrastructure | $Y | Cloud resources |
| External | $Z | Vendors, licenses |
| **Total** | **$T** | |

## Risks
| Risk | Probability | Impact | Mitigation |
|------|------------|--------|------------|
| [Risk 1] | Medium | High | [Mitigation] |

## Team
| Role | Name | Allocation |
|------|------|-----------|
| PM | @name | 100% |
| Tech Lead | @name | 100% |
| Engineer | @name | 50% |

## Approvals
| Role | Name | Date | Signature |
|------|------|------|-----------|
| Sponsor | | | |
| PM | | | |
| Tech Lead | | | |
```

### Requirements Specification
```markdown
# Requirements: [Feature/Project Name]
Version: [N] | Author: [Name] | Date: [Date]
Status: Draft/Review/Approved

## Overview
[What we're building and why]

## User Stories
### US-001: [Story Title]
As a [role], I want to [action], so that [benefit].

**Acceptance Criteria:**
- [ ] Given [context], when [action], then [result]
- [ ] Given [context], when [action], then [result]

**Priority:** Must Have / Should Have / Could Have / Won't Have (MoSCoW)

## Non-Functional Requirements
| ID | Requirement | Target | Priority |
|----|------------|--------|----------|
| NFR-001 | Response time | <200ms P95 | Must Have |
| NFR-002 | Availability | 99.9% uptime | Must Have |
| NFR-003 | Scalability | 10K concurrent users | Should Have |
| NFR-004 | Accessibility | WCAG 2.1 AA | Must Have |

## Dependencies
| ID | Dependency | Owner | Status | Impact if delayed |
|----|-----------|-------|--------|-------------------|
| D-001 | API from Team X | @name | In Progress | Blocks US-003 |

## Assumptions & Constraints
### Assumptions
- [Assumption 1]

### Constraints
- [Constraint 1: budget, timeline, technology]
```

### Test Plan
```markdown
# Test Plan: [Project/Feature Name]
Version: [N] | Author: [Name] | Date: [Date]

## Test Strategy
| Level | Scope | Tools | Responsibility |
|-------|-------|-------|---------------|
| Unit | Functions, classes | Jest/pytest | Developers |
| Integration | API, DB | Supertest/pytest | Developers |
| E2E | User flows | Playwright/Cypress | QA |
| Performance | Load, stress | k6/JMeter | DevOps |
| Security | OWASP Top 10 | ZAP/Burp | Security |

## Test Scenarios
| ID | Scenario | Type | Priority | Status |
|----|----------|------|----------|--------|
| TC-001 | Happy path: user registration | E2E | P1 | Not Started |
| TC-002 | Invalid email format | Unit | P1 | Not Started |
| TC-003 | Concurrent user limit | Performance | P2 | Not Started |

## Entry/Exit Criteria
### Entry Criteria
- [ ] Code complete and merged to develop
- [ ] Unit test coverage >80%
- [ ] Test environment provisioned

### Exit Criteria
- [ ] All P1 test cases passed
- [ ] No Critical/High bugs open
- [ ] Performance targets met
- [ ] Security scan clean

## Test Environment
| Environment | URL | Data | Purpose |
|-------------|-----|------|---------|
| Dev | dev.example.com | Synthetic | Developer testing |
| Staging | staging.example.com | Anonymized prod | Integration testing |
| Pre-prod | preprod.example.com | Prod mirror | Final validation |

## Bug Severity Classification
| Severity | Description | SLA |
|----------|-------------|-----|
| Critical | System down, data loss | Fix immediately |
| High | Major feature broken, no workaround | Fix before release |
| Medium | Feature broken, workaround exists | Fix in next sprint |
| Low | Cosmetic, minor UX issue | Backlog |
```

### Deployment Plan
```markdown
# Deployment Plan: [Release Name/Version]
Date: [Planned Date] | Owner: [Name]
Rollback deadline: [Date/Time]

## Pre-Deployment Checklist
- [ ] All tests passed in staging
- [ ] Security review completed
- [ ] Performance benchmarks met
- [ ] Database migrations tested
- [ ] Rollback procedure tested
- [ ] Monitoring/alerts configured
- [ ] Communication sent to stakeholders
- [ ] On-call engineer assigned

## Deployment Steps
| # | Step | Command/Action | Expected Result | Rollback |
|---|------|---------------|-----------------|----------|
| 1 | Database migration | `migrate up` | Schema updated | `migrate down` |
| 2 | Deploy backend | `deploy v2.1` | Health check green | `deploy v2.0` |
| 3 | Deploy frontend | `deploy-fe v2.1` | Smoke test pass | `deploy-fe v2.0` |
| 4 | Enable feature flag | Toggle ON | Feature visible | Toggle OFF |
| 5 | Verify | Check dashboards | All metrics normal | — |

## Rollback Plan
Trigger: [Conditions that trigger rollback]
1. [Rollback step 1]
2. [Rollback step 2]
3. [Verification step]

## Post-Deployment
- [ ] Monitor error rates for 1 hour
- [ ] Verify key user flows
- [ ] Update status page
- [ ] Send deployment confirmation
```

### Lessons Learned Template
```markdown
# Lessons Learned: [Project Name]
Date: [Date] | Facilitator: [Name]
Participants: [Names]

## What Went Well
| # | Item | Impact | Repeat? |
|---|------|--------|---------|
| 1 | [Success] | [Positive outcome] | Yes — standardize |

## What Didn't Go Well
| # | Item | Impact | Prevention |
|---|------|--------|-----------|
| 1 | [Problem] | [Negative outcome] | [How to prevent] |

## What We'd Do Differently
1. [Change 1 with rationale]
2. [Change 2 with rationale]

## Action Items
| # | Action | Owner | Due |
|---|--------|-------|-----|
| 1 | [Improvement action] | @name | [Date] |

## Metrics
| Metric | Planned | Actual | Variance |
|--------|---------|--------|----------|
| Timeline | 12 weeks | 14 weeks | +2 weeks |
| Budget | $100K | $95K | -$5K |
| Scope | 20 stories | 18 stories | -2 stories |
```

## Przykłady
See templates above.

## Anty-wzorce
- Project charter without sponsor approval (no authority)
- Requirements without acceptance criteria (untestable)
- Test plan without exit criteria (when are we done?)
- Deployment without rollback plan (no safety net)
- Lessons learned session skipped (repeat same mistakes)
- Scope document without "out of scope" (scope creep)
- Handoff without knowledge transfer sessions (tribal knowledge lost)
- Documentation created but never updated (stale within weeks)
