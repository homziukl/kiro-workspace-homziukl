---
name: "Business Continuity"
version: "1.0.0"
description: "BCP, DRP, RTO/RPO, failover procedures, tabletop exercises"
tags:
  - business-continuity
  - bcp
  - disaster-recovery
  - drp
  - rto-rpo
  - failover
  - tabletop-exercise
---

# Business Continuity

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz Business Continuity Plan (BCP)
- Projektujesz Disaster Recovery Plan (DRP)
- Definiujesz RTO/RPO dla krytycznych systemów
- Dokumentujesz failover procedures
- Planujesz lub prowadzisz tabletop exercises
- Oceniasz business continuity readiness

## Instrukcje

### BCP vs DRP
```
┌──────────────────────────────────────────────┐
│  BCP (Business Continuity Plan)              │
│  → How the BUSINESS continues operating      │
│  → People, processes, facilities, vendors    │
│  → Broader scope: entire organization        │
│                                              │
│  DRP (Disaster Recovery Plan)                │
│  → How IT SYSTEMS are restored               │
│  → Infrastructure, data, applications        │
│  → Narrower scope: technology recovery       │
│                                              │
│  BCP includes DRP as a component             │
└──────────────────────────────────────────────┘
```

### RTO and RPO
```
RPO ←──────────────── DISASTER ──────────────────→ RTO
(Recovery Point Objective)              (Recovery Time Objective)
How much data can we lose?              How long until we're back?

RPO = 0:     No data loss (synchronous replication)
RPO = 1h:    Max 1 hour of data loss (hourly backups)
RPO = 24h:   Max 1 day of data loss (daily backups)

RTO = 0:     No downtime (active-active failover)
RTO = 1h:    Back online within 1 hour (warm standby)
RTO = 4h:    Back online within 4 hours (cold standby)
RTO = 24h:   Back online within 1 day (restore from backup)
```

### Business Impact Analysis (BIA)

```markdown
## Business Impact Analysis
| System/Process | Business Impact | Revenue Impact | RTO | RPO | Recovery Strategy |
|---------------|----------------|---------------|-----|-----|------------------|
| Payment processing | Critical | $50K/hour | 15 min | 0 | Active-active |
| Customer portal | High | $10K/hour | 1 hour | 1 hour | Warm standby |
| Internal tools | Medium | Productivity loss | 4 hours | 4 hours | Cold standby |
| Analytics/BI | Low | No direct revenue | 24 hours | 24 hours | Restore from backup |
| Dev/test environments | Low | None | 48 hours | 24 hours | Rebuild from IaC |
```

### Disaster Recovery Strategies
| Strategy | RTO | RPO | Cost | Use For |
|----------|-----|-----|------|---------|
| Active-Active | ~0 | 0 | $$$$$ | Mission-critical, zero tolerance |
| Hot Standby | Minutes | Near-zero | $$$$ | Critical systems |
| Warm Standby | 1-4 hours | Hours | $$$ | Important systems |
| Cold Standby | 4-24 hours | Hours-days | $$ | Non-critical systems |
| Backup/Restore | 24-72 hours | Last backup | $ | Low-priority systems |

### Failover Procedures
```markdown
## Failover Runbook — [System Name]

### Pre-conditions
- [ ] DR environment is healthy (last health check: [date])
- [ ] Data replication is current (lag: [X minutes])
- [ ] DNS TTL is set to [X seconds]

### Failover Steps
1. Confirm primary is down (not a false alarm)
2. Notify stakeholders: "Initiating failover for [system]"
3. Promote DR database to primary
4. Update DNS/load balancer to point to DR
5. Verify application health checks pass
6. Run smoke tests against DR environment
7. Confirm customer-facing functionality works
8. Send "failover complete" notification

### Failback Steps (return to primary)
1. Repair primary environment
2. Resync data from DR to primary
3. Verify data consistency
4. Switch traffic back to primary (during maintenance window)
5. Verify primary is healthy
6. Demote DR back to standby
7. Send "failback complete" notification

### Contacts
| Role | Name | Phone | Backup |
|------|------|-------|--------|
| DR Commander | [Name] | [Phone] | [Backup] |
| DBA | [Name] | [Phone] | [Backup] |
| Network | [Name] | [Phone] | [Backup] |
```

### Tabletop Exercise
```markdown
## Tabletop Exercise Plan

### Scenario: [e.g., "Primary data center loses power for 48 hours"]

### Participants: [list of roles/names]

### Exercise Flow (2 hours)
1. Scenario presentation (10 min)
2. Initial response: what do we do first? (20 min)
3. Inject 1: [complication, e.g., "backup also affected"] (20 min)
4. Inject 2: [escalation, e.g., "customer data at risk"] (20 min)
5. Communication: who do we tell, what do we say? (15 min)
6. Recovery: how do we get back to normal? (15 min)
7. Debrief: what worked, what didn't, action items (20 min)

### Evaluation Criteria
- [ ] Team knew their roles and responsibilities
- [ ] Communication plan was followed
- [ ] Failover procedures were understood
- [ ] Decision-making was effective under pressure
- [ ] Gaps in plan were identified
```

## Przykłady

### Example: BCP maturity assessment
```
| Dimension | Score | Evidence | Action |
|-----------|-------|----------|--------|
| BIA completed | ✅ | All critical systems assessed | Annual review |
| DRP documented | ✅ | Runbooks for all critical systems | Update quarterly |
| Backups tested | ⚠️ | Last test 6 months ago | Schedule monthly test |
| Failover tested | 🔴 | Never tested end-to-end | Plan tabletop exercise |
| Tabletop exercise | 🔴 | None conducted | Schedule within 30 days |
| Communication plan | ✅ | Contact tree updated | Quarterly review |
| Third-party DR | ⚠️ | 2 of 5 vendors have DR plans | Request from remaining 3 |
```

## Anty-wzorce

1. **Plan without testing**: BCP exists but never tested — fix: annual tabletop + semi-annual failover test
2. **RTO/RPO undefined**: no recovery targets for critical systems — fix: BIA for all systems
3. **Backup not tested**: "we have backups" but never restored — fix: monthly restore test
4. **Single point of failure**: one person knows the DR procedure — fix: documented runbooks, cross-training
5. **Outdated plan**: BCP written 3 years ago, never updated — fix: annual review, update after every change
6. **No communication plan**: who to call during disaster is unclear — fix: contact tree, tested quarterly
7. **DR environment drift**: DR doesn't match production — fix: IaC, automated DR environment sync
8. **Vendor DR ignored**: critical vendor has no DR plan — fix: require DR plan in vendor contracts
