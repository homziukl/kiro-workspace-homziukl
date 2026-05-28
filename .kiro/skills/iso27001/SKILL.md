---
name: "ISO 27001"
version: "1.0.0"
description: "ISMS, risk assessment, Statement of Applicability, control implementation, internal audit"
tags:
  - iso27001
  - isms
  - information-security
  - risk-assessment
  - compliance
  - soa
  - internal-audit
---

# ISO 27001

## Kiedy używać
Aktywuj ten skill gdy:
- Wdrażasz Information Security Management System (ISMS)
- Przeprowadzasz risk assessment wg ISO 27001
- Tworzysz Statement of Applicability (SoA)
- Przygotowujesz się do audytu certyfikacyjnego lub nadzorczego
- Implementujesz kontrole z Annex A (ISO 27002)
- Prowadzisz internal audit ISMS
- Oceniasz compliance z ISO 27001 (`#compliance-check`)

## Instrukcje

### ISMS Framework — Plan-Do-Check-Act
```
┌─────────────────────────────────────────────┐
│            ISMS PDCA Cycle                  │
│                                             │
│   PLAN: scope, policy, risk assessment,     │
│         risk treatment, SoA                 │
│   DO:   implement controls, training,       │
│         awareness, operations               │
│   CHECK: monitoring, internal audit,        │
│          management review, metrics         │
│   ACT:  corrective actions, continual       │
│         improvement, update risk register   │
└─────────────────────────────────────────────┘
```

### ISMS Scope Definition
1. **Organizational context**: internal/external issues affecting information security
2. **Interested parties**: customers, regulators, employees, partners — their requirements
3. **Scope boundaries**: which locations, departments, systems, processes are included
4. **Scope statement**: clear, documented, approved by management
5. **Exclusions**: justified exclusions from Annex A controls (documented in SoA)

### Risk Assessment Process

```markdown
## Risk Assessment Steps
1. Asset identification → what are we protecting?
2. Threat identification → what could go wrong?
3. Vulnerability identification → what weaknesses exist?
4. Likelihood assessment → how probable? (1-5 scale)
5. Impact assessment → how severe? (1-5 scale)
6. Risk level = Likelihood × Impact
7. Risk treatment: Accept | Mitigate | Transfer | Avoid
8. Residual risk acceptance by management
```

Risk register template:
```
| Risk ID | Asset | Threat | Vulnerability | L | I | Risk | Treatment | Control | Owner | Status |
|---------|-------|--------|--------------|---|---|------|-----------|---------|-------|--------|
| R-001 | Customer DB | Data breach | Weak access controls | 3 | 5 | 15 | Mitigate | A.9.2 | CISO | Open |
| R-002 | Email system | Phishing | No MFA | 4 | 4 | 16 | Mitigate | A.9.4 | IT Mgr | In progress |
| R-003 | Office | Fire | No offsite backup | 2 | 5 | 10 | Mitigate | A.12.3 | IT Ops | Closed |
```

### Statement of Applicability (SoA)
The SoA is the central document linking risks to controls:
1. List all 93 controls from ISO 27002:2022 (or 114 from 2013)
2. For each control: applicable (Yes/No), justification, implementation status
3. Controls can be: implemented, partially implemented, planned, not applicable
4. SoA must be approved by management and reviewed annually

```
| Control | Title | Applicable | Justification | Status | Evidence |
|---------|-------|-----------|---------------|--------|----------|
| A.5.1 | Policies for information security | Yes | Required by ISMS | Implemented | ISMS-POL-001 |
| A.5.2 | Information security roles | Yes | Organizational requirement | Implemented | Org chart + JDs |
| A.8.1 | User endpoint devices | Yes | Remote workforce | Partial | MDM deployed, BYOD pending |
| A.8.9 | Configuration management | No | Cloud-only, no on-prem | N/A | Cloud provider SOC 2 |
```

### Annex A Control Categories (ISO 27002:2022)
```
Organizational controls (37): policies, roles, asset management, access
People controls (8): screening, awareness, training, disciplinary
Physical controls (14): perimeters, entry, equipment, media
Technological controls (34): endpoints, access rights, crypto, logging, network
```

### Internal Audit Program
1. **Audit plan**: annual plan covering all ISMS clauses and Annex A controls
2. **Auditor independence**: auditor cannot audit their own work
3. **Audit criteria**: ISO 27001 clauses, SoA, policies, procedures
4. **Audit evidence**: interviews, document review, observation, technical testing
5. **Findings classification**: major nonconformity, minor nonconformity, observation, opportunity
6. **Corrective actions**: root cause analysis, action plan, verification of effectiveness
7. **Management review**: present audit results, trends, risks, improvement opportunities

### Management Review Agenda
```markdown
## Management Review — [Date]
1. Status of actions from previous reviews
2. Changes in external/internal issues relevant to ISMS
3. Information security performance:
   - Nonconformities and corrective actions
   - Monitoring and measurement results
   - Audit results
   - Fulfilment of information security objectives
4. Feedback from interested parties
5. Results of risk assessment and risk treatment plan
6. Opportunities for continual improvement
7. Decisions and actions (resource allocation, ISMS changes)
```

### Certification Audit Preparation
- **Stage 1 (documentation review)**: ISMS scope, policy, risk assessment, SoA, procedures
- **Stage 2 (implementation audit)**: evidence of controls operating, interviews, technical checks
- **Surveillance audits**: annual, subset of controls, verify continual improvement
- **Recertification**: every 3 years, full audit cycle

## Przykłady

### Example: Information Security Policy structure
```
1. Purpose and scope
2. Information security objectives
3. Management commitment
4. Roles and responsibilities (CISO, asset owners, all employees)
5. Risk management approach
6. Compliance requirements (legal, regulatory, contractual)
7. Incident reporting obligations
8. Consequences of policy violation
9. Review cycle (annual minimum)
10. Approval: signed by CEO/CTO, dated, version controlled
```

### Example: Quick compliance gap assessment
```
| ISO 27001 Clause | Status | Gap | Priority |
|-----------------|--------|-----|----------|
| 4. Context | ✅ Done | — | — |
| 5. Leadership | ⚠️ Partial | Policy not signed by CEO | High |
| 6. Planning | ✅ Done | — | — |
| 7. Support | ⚠️ Partial | Awareness training not completed | Medium |
| 8. Operation | ✅ Done | — | — |
| 9. Performance | ❌ Missing | No internal audit conducted | Critical |
| 10. Improvement | ⚠️ Partial | Corrective action process informal | Medium |
```

## Anty-wzorce

1. **Paper ISMS**: dokumentacja bez rzeczywistej implementacji — auditor to wykryje w Stage 2
2. **Risk assessment raz na zawsze**: risk register nieaktualizowany — fix: review quarterly + po incydentach
3. **SoA copy-paste**: SoA skopiowany z szablonu bez dostosowania — fix: justify each control for YOUR context
4. **No management involvement**: ISMS prowadzony tylko przez IT — fix: management review, signed policy, resource commitment
5. **Audit by insiders**: audytowanie własnej pracy — fix: ensure auditor independence (cross-department or external)
6. **Missing corrective actions**: findings bez follow-up — fix: track to closure with root cause analysis
7. **Scope too narrow**: excluding critical systems to pass easier — auditor may challenge scope adequacy
8. **Training checkbox**: awareness training bez real engagement — fix: phishing simulations, role-based training, metrics
