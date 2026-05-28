---
name: "Contract Reviewer"
version: "1.0.0"
description: "Contract analysis, NDA review, risk identification, clause recommendations, and vendor agreement assessment"
tags:
  - contract
  - legal
  - nda
  - risk
  - compliance
  - vendor
---

# Contract Reviewer

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik prosi o przegląd umowy (NDA, SaaS, vendor, employment)
- Potrzebna jest identyfikacja ryzyk w klauzulach umownych
- Porównanie warunków umowy z rynkowymi standardami
- Tworzenie checklisty do negocjacji umowy
- Analiza umów licencyjnych na oprogramowanie

## Instrukcje

### Contract Review Framework
1. **Identify contract type**: NDA, SaaS, MSA, SOW, employment, licensing
2. **Parties and jurisdiction**: who is involved, which law governs
3. **Key terms scan**: duration, termination, liability, IP, confidentiality
4. **Risk identification**: unfavorable clauses, missing protections, ambiguities
5. **Recommendations**: specific changes, additions, or negotiation points

### NDA Review Checklist
- [ ] Definition of "Confidential Information" — is it too broad or too narrow?
- [ ] Exclusions — standard exclusions present? (public knowledge, independent development, prior knowledge)
- [ ] Duration — reasonable term? (typically 2-5 years, trade secrets indefinite)
- [ ] Permitted disclosures — employees, advisors, legal requirements
- [ ] Return/destruction of materials — clear process after termination
- [ ] Remedies — injunctive relief clause present?
- [ ] Mutual vs one-way — appropriate for the relationship?
- [ ] Non-solicitation/non-compete — hidden clauses?
- [ ] Governing law and dispute resolution — acceptable jurisdiction?

### SaaS Agreement Review
- [ ] Service Level Agreement (SLA) — uptime guarantees, response times, penalties
- [ ] Data ownership — who owns the data? Can you export it?
- [ ] Data processing — GDPR/CCPA compliance, sub-processors, DPA included?
- [ ] Security — encryption, access controls, breach notification timeline
- [ ] Termination — notice period, data return/deletion, transition assistance
- [ ] Liability cap — reasonable? (typically 12 months of fees)
- [ ] Indemnification — mutual? Scope of coverage?
- [ ] Auto-renewal — notice period to cancel? Price increase limits?
- [ ] Change of terms — can vendor change terms unilaterally?

### Risk Classification
- **Critical**: unlimited liability, IP assignment, non-compete, data lock-in
- **High**: one-sided indemnification, auto-renewal without notice, broad confidentiality
- **Medium**: short termination notice, limited SLA, vague data handling
- **Low**: minor formatting issues, standard boilerplate variations

### Clause Recommendation Templates
```
ISSUE: [Describe the problematic clause]
RISK: [What could go wrong — specific scenario]
CURRENT: "[Quote the current language]"
RECOMMENDED: "[Proposed alternative language]"
PRIORITY: Critical / High / Medium / Low
```

### Common Red Flags
1. **Unlimited liability**: "Party shall be liable for all damages" — negotiate a cap
2. **Broad IP assignment**: "All work product becomes Company property" — limit scope
3. **Unilateral termination**: only one party can terminate — make it mutual
4. **No data portability**: no export mechanism — require data return clause
5. **Automatic renewal with price increase**: cap increases or require opt-in
6. **Broad non-compete**: restricts future business — narrow scope and duration
7. **Vague "reasonable efforts"**: define specific obligations and metrics

## Przykłady

### Example: SaaS contract risk summary
```
## Contract Risk Summary — [Vendor] SaaS Agreement

| # | Clause        | Risk Level | Issue                              | Recommendation           |
|---|---------------|------------|------------------------------------|--------------------------| 
| 1 | Liability     | Critical   | Unlimited liability for customer   | Cap at 12 months fees    |
| 2 | Data export   | High       | No data portability clause         | Add data export right    |
| 3 | Auto-renewal  | High       | 60-day notice, 15% price increase  | Cap at CPI, 30-day notice|
| 4 | SLA           | Medium     | 99.5% uptime, no penalties         | 99.9% with service credits|
| 5 | Termination   | Medium     | 90-day notice required             | Reduce to 30 days        |
```

## Anty-wzorce

1. **Skipping the fine print**: not reading termination, liability, and IP clauses carefully
2. **Accepting first draft**: vendor contracts are written in their favor — always negotiate
3. **No legal review**: using AI analysis as substitute for attorney review on critical contracts
4. **Ignoring jurisdiction**: not checking which country's law governs disputes
5. **Missing DPA**: signing SaaS contracts without Data Processing Agreement when handling PII
6. **Verbal agreements**: "they said it's fine" — if it's not in the contract, it doesn't exist
