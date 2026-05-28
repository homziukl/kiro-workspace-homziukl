---
name: "Procurement Patterns"
version: "1.0.0"
description: "RFP creation, RFI templates, bid evaluation, cost negotiation, contract terms"
tags:
  - procurement
  - rfp
  - rfi
  - bid-evaluation
  - negotiation
  - contract
  - sourcing
---

# Procurement Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz RFP (Request for Proposal) lub RFI (Request for Information)
- Oceniasz oferty vendorów (bid evaluation matrix)
- Negocjujesz warunki cenowe i kontraktowe
- Definiujesz contract terms dla nowego vendora
- Prowadzisz competitive sourcing process (`#rfp`)

## Instrukcje

### Procurement Process
```
┌──────────────────────────────────────────────┐
│         Procurement Workflow                 │
│                                              │
│  1. Need identification → business case      │
│  2. RFI → market research, shortlist         │
│  3. RFP → detailed requirements, evaluation  │
│  4. Evaluation → scoring, demos, references  │
│  5. Negotiation → price, terms, SLAs         │
│  6. Contract → legal review, sign            │
│  7. Onboarding → implementation, training    │
└──────────────────────────────────────────────┘
```

### RFP Template
```markdown
## Request for Proposal — [Project Name]

### 1. Company Overview
Brief description of your organization and context.

### 2. Project Scope
- Business problem to solve
- Key requirements (must-have vs nice-to-have)
- Users and scale (number of users, data volume)
- Integration requirements (existing systems)
- Timeline expectations

### 3. Technical Requirements
| Requirement | Priority | Description |
|------------|----------|-------------|
| REQ-01 | Must-have | [description] |
| REQ-02 | Must-have | [description] |
| REQ-03 | Nice-to-have | [description] |

### 4. Security & Compliance
- Data classification requirements
- Compliance certifications needed (SOC 2, ISO 27001)
- Data residency requirements
- Encryption requirements (at rest, in transit)

### 5. Commercial
- Pricing model preference (per user, per usage, flat fee)
- Contract term preference (1 year, 3 year)
- Budget range (optional — can omit to avoid anchoring)
- Payment terms

### 6. Evaluation Criteria
| Criteria | Weight |
|----------|--------|
| Functional fit | 30% |
| Technical architecture | 20% |
| Price / TCO | 20% |
| Security & compliance | 15% |
| Support & SLA | 10% |
| References | 5% |

### 7. Submission Instructions
- Deadline: [date]
- Format: [PDF, max pages]
- Questions deadline: [date]
- Contact: [procurement lead]
```

### Bid Evaluation Matrix

```
| Criteria (weight) | Vendor A | Vendor B | Vendor C |
|-------------------|----------|----------|----------|
| Functional fit (30%) | 4×0.30=1.20 | 5×0.30=1.50 | 3×0.30=0.90 |
| Technical (20%) | 4×0.20=0.80 | 4×0.20=0.80 | 5×0.20=1.00 |
| Price/TCO (20%) | 3×0.20=0.60 | 4×0.20=0.80 | 5×0.20=1.00 |
| Security (15%) | 5×0.15=0.75 | 4×0.15=0.60 | 3×0.15=0.45 |
| Support/SLA (10%) | 4×0.10=0.40 | 3×0.10=0.30 | 4×0.10=0.40 |
| References (5%) | 4×0.05=0.20 | 4×0.05=0.20 | 3×0.05=0.15 |
| **Total** | **3.95** | **4.20** | **3.90** |
| **Rank** | **2nd** | **1st** | **3rd** |
```

### Negotiation Tactics
1. **Anchor with data**: use benchmark pricing, competitor quotes
2. **Multi-year discount**: commit to longer term for better pricing (15-30% off)
3. **Volume tiers**: negotiate price breaks at usage thresholds
4. **Payment terms**: annual upfront for discount vs monthly for flexibility
5. **Scope bundling**: combine multiple products/services for package discount
6. **Competitive leverage**: maintain 2 finalists until contract signed
7. **Walk-away point**: know your BATNA (best alternative) before negotiating

### Key Contract Terms
```markdown
## Contract Terms Checklist
- [ ] Pricing: fixed, per-unit, tiered — with annual cap on increases
- [ ] Term: length, auto-renewal clause, notice period for non-renewal
- [ ] SLA: uptime, response time, resolution time — with penalties
- [ ] Data: ownership, portability, deletion upon termination
- [ ] Security: SOC 2 requirement, breach notification timeline
- [ ] Liability: limitation of liability, indemnification
- [ ] Termination: for cause, for convenience, notice period
- [ ] IP: who owns customizations, integrations
- [ ] Escrow: source code escrow for critical vendors
- [ ] Audit rights: right to audit vendor's security and compliance
```

## Przykłady

### Example: RFI vs RFP decision
```
Use RFI when:
- Exploring the market, don't know what's available
- Need to understand vendor landscape before defining requirements
- Early stage, no budget approved yet

Use RFP when:
- Requirements are well-defined
- Budget is approved
- Ready to evaluate and select within 2-3 months
- Need formal, comparable proposals from vendors
```

### Example: Negotiation preparation
```
| Element | Our Position | Their Likely Position | ZOPA |
|---------|-------------|---------------------|------|
| Price/user/month | $8-12 | $15-20 | $10-15 |
| Contract term | 1 year | 3 years | 2 years |
| SLA uptime | 99.99% | 99.9% | 99.95% |
| Payment | Monthly | Annual upfront | Quarterly |
| Support | 24/7 included | 24/7 at premium | 24/7 for P1 only |
```

## Anty-wzorce

1. **RFP without requirements**: vague RFP gets vague proposals — fix: detailed requirements with priorities
2. **Price-only decision**: cheapest wins regardless of quality — fix: weighted evaluation matrix
3. **Single bidder**: only one vendor evaluated — fix: minimum 3 vendors for competitive process
4. **No negotiation**: accepting first offer — fix: always negotiate, use competitive leverage
5. **Missing contract terms**: no SLA penalties, no data portability — fix: contract terms checklist
6. **Rushed evaluation**: selecting vendor in 1 week — fix: structured process with demos and references
7. **Stakeholder exclusion**: IT selects without business input — fix: cross-functional evaluation team
8. **No TCO analysis**: comparing license cost only — fix: full 3-year TCO including implementation and support
