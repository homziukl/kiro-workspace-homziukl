---
name: "Vendor Management"
version: "1.0.0"
description: "Vendor evaluation, scorecard, SLA monitoring, vendor risk, relationship management"
tags:
  - vendor-management
  - sla
  - vendor-risk
  - scorecard
  - procurement
  - supplier
  - relationship-management
---

# Vendor Management

## Kiedy używać
Aktywuj ten skill gdy:
- Oceniasz nowego vendora (evaluation scorecard)
- Monitorujesz SLA compliance istniejących vendorów
- Zarządzasz vendor risk (concentration, financial, operational)
- Prowadzisz Quarterly Business Review (QBR) z vendorem
- Negocjujesz renewal lub renegocjację kontraktu
- Tworzysz vendor management framework

## Instrukcje

### Vendor Lifecycle
```
┌──────────────────────────────────────────────┐
│         Vendor Management Lifecycle          │
│                                              │
│  1. Identify need → requirements definition  │
│  2. Evaluate → RFP, scoring, shortlist       │
│  3. Select → negotiate, contract, onboard    │
│  4. Manage → SLA monitoring, QBRs, issues    │
│  5. Review → annual assessment, benchmark    │
│  6. Renew/Replace → renegotiate or exit      │
└──────────────────────────────────────────────┘
```

### Vendor Evaluation Scorecard
| Criteria | Weight | Vendor A | Vendor B | Vendor C |
|----------|--------|----------|----------|----------|
| Functionality fit | 25% | 4/5 | 5/5 | 3/5 |
| Price / TCO | 20% | 3/5 | 4/5 | 5/5 |
| Security & compliance | 15% | 5/5 | 4/5 | 3/5 |
| Support quality | 15% | 4/5 | 3/5 | 4/5 |
| Integration ease | 10% | 3/5 | 4/5 | 4/5 |
| Financial stability | 10% | 5/5 | 4/5 | 2/5 |
| References | 5% | 4/5 | 4/5 | 3/5 |
| **Weighted Score** | **100%** | **3.95** | **4.10** | **3.55** |

### SLA Monitoring

```markdown
## SLA Dashboard — [Vendor Name]
| SLA Metric | Target | Actual (MTD) | Status | Trend |
|-----------|--------|-------------|--------|-------|
| Uptime | 99.95% | 99.97% | 🟢 | → stable |
| Response time (P95) | <200ms | 185ms | 🟢 | ↓ improving |
| Support response (P1) | <1 hour | 45 min | 🟢 | → stable |
| Support response (P2) | <4 hours | 6.2 hours | 🔴 | ↑ worsening |
| Data processing SLA | <30 min | 22 min | 🟢 | → stable |

SLA breach consequences (per contract):
- 1 breach/quarter: warning + root cause report
- 2 breaches/quarter: service credit (5-10% of monthly fee)
- 3+ breaches/quarter: right to terminate without penalty
```

### Vendor Risk Assessment
| Risk Category | Assessment | Mitigation |
|--------------|-----------|-----------|
| Concentration | Single vendor for critical service | Identify backup vendor, maintain exit plan |
| Financial | Vendor startup, limited funding | Monitor funding rounds, require escrow |
| Operational | Vendor has had 3 outages in 6 months | SLA penalties, redundancy plan |
| Security | Vendor handles PII | SOC 2 report, annual security review |
| Compliance | Vendor in different jurisdiction | Data processing agreement, legal review |
| Lock-in | Proprietary format, no data export | Contractual data portability clause |

### Quarterly Business Review (QBR) Agenda
```markdown
## QBR — [Vendor Name] — [Quarter]
1. SLA performance review (15 min)
   - Dashboard review, breach analysis, trend
2. Incident review (10 min)
   - Major incidents, root causes, preventive actions
3. Roadmap alignment (15 min)
   - Vendor product roadmap, our feature requests
4. Commercial review (10 min)
   - Usage trends, cost optimization, upcoming renewal
5. Risk and compliance (5 min)
   - Security updates, compliance certifications
6. Action items (5 min)
   - Open items from last QBR, new action items
```

### Vendor Exit Strategy
Every critical vendor should have a documented exit plan:
1. **Data extraction**: how to export all data in standard format
2. **Migration timeline**: estimated time to migrate to alternative
3. **Alternative vendors**: pre-identified, evaluated alternatives
4. **Contract terms**: notice period, termination clauses, data retention
5. **Knowledge transfer**: documentation of integrations and configurations
6. **Communication**: plan for notifying internal stakeholders and customers

## Przykłady

### Example: Vendor portfolio summary
```
| Vendor | Category | Annual Spend | Contract End | Risk | Status |
|--------|----------|-------------|-------------|------|--------|
| AWS | Cloud infra | $1.2M | EDP 2025 | Low | 🟢 Healthy |
| Datadog | Monitoring | $180K | Dec 2024 | Low | 🟢 Healthy |
| Vendor X | CRM | $95K | Mar 2025 | Medium | 🟡 SLA issues |
| Vendor Y | Auth | $45K | Jun 2024 | High | 🔴 Evaluate alternatives |
```

## Anty-wzorce

1. **No SLA monitoring**: trusting vendor without measuring — fix: automated SLA tracking dashboard
2. **Single vendor dependency**: one vendor for critical path — fix: backup vendor identified, exit plan ready
3. **Auto-renewal trap**: contract auto-renews without review — fix: calendar reminders 90 days before renewal
4. **No QBRs**: set-and-forget vendor relationship — fix: quarterly reviews for strategic vendors
5. **Price-only selection**: cheapest vendor wins — fix: weighted scorecard including quality, security, support
6. **No exit plan**: locked in without migration path — fix: contractual data portability, documented exit strategy
7. **Vendor sprawl**: 5 tools doing the same thing — fix: annual vendor rationalization review
8. **Missing security review**: vendor handles data without SOC 2 — fix: annual security assessment requirement
