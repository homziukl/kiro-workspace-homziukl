---
name: "GDPR/CCPA Compliance"
version: "1.0.0"
description: "Data flow mapping, consent management, retention policies, DPIA, breach notification procedures"
tags:
  - gdpr
  - ccpa
  - privacy
  - compliance
  - data-protection
  - dpia
---

# GDPR/CCPA Compliance

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik buduje aplikację przetwarzającą dane osobowe (PII)
- Potrzebna jest ocena zgodności z GDPR lub CCPA/CPRA
- Tworzenie Data Protection Impact Assessment (DPIA)
- Projektowanie mechanizmów consent management
- Planowanie procedury breach notification
- Mapowanie przepływów danych (data flow mapping)

## Instrukcje

### GDPR Core Principles (Art. 5)
1. **Lawfulness, fairness, transparency**: legal basis for processing, clear privacy notice
2. **Purpose limitation**: collect for specified purposes, don't repurpose without consent
3. **Data minimization**: collect only what's necessary — no "just in case" data
4. **Accuracy**: keep data up-to-date, allow corrections
5. **Storage limitation**: define retention periods, delete when no longer needed
6. **Integrity and confidentiality**: encryption, access controls, security measures
7. **Accountability**: document compliance, maintain records of processing

### Legal Bases for Processing (Art. 6)
- **Consent**: freely given, specific, informed, unambiguous — must be as easy to withdraw as to give
- **Contract**: necessary to perform a contract with the data subject
- **Legal obligation**: required by law (tax records, employment law)
- **Vital interests**: protecting someone's life (emergency situations)
- **Public interest**: official authority or public interest task
- **Legitimate interest**: business need that doesn't override individual rights (requires balancing test)

### Data Flow Mapping Template
```
| Data Category    | Source        | Processing Purpose | Legal Basis | Storage    | Retention | Recipients    |
|-----------------|---------------|-------------------|-------------|------------|-----------|---------------|
| Email address   | Registration  | Account creation  | Contract    | PostgreSQL | Account life + 30d | Internal only |
| IP address      | Web server    | Security logging  | Legit. int. | CloudWatch | 90 days   | Internal only |
| Payment info    | Checkout      | Payment processing| Contract    | Stripe     | 7 years (tax) | Stripe (DPA) |
| Cookie data     | Website visit | Analytics         | Consent     | GA4        | 14 months | Google (DPA)  |
```

### DPIA (Data Protection Impact Assessment)
Required when processing is "likely to result in high risk":
1. **Description**: what data, what processing, what purpose
2. **Necessity assessment**: is this processing necessary and proportionate?
3. **Risk assessment**: what could go wrong? (unauthorized access, data loss, discrimination)
4. **Risk mitigation**: what controls reduce the risk? (encryption, access control, pseudonymization)
5. **Residual risk**: is the remaining risk acceptable?
6. **DPO consultation**: document DPO's opinion

### Consent Management Implementation
```
Requirements:
- Granular: separate consent per purpose (marketing ≠ analytics ≠ profiling)
- Pre-unchecked: no pre-ticked boxes
- Withdrawable: easy mechanism to withdraw (same effort as giving)
- Recorded: store consent timestamp, version, and scope
- Refreshable: re-consent when purposes change

Technical implementation:
- Cookie banner with granular options (not just "Accept All")
- Consent database: user_id, purpose, granted_at, withdrawn_at, version
- API endpoint: GET /consent (check), POST /consent (grant), DELETE /consent (withdraw)
- Audit trail: every consent change logged with timestamp
```

### CCPA/CPRA Specifics
- **Right to know**: what personal info is collected and how it's used
- **Right to delete**: request deletion of personal information
- **Right to opt-out**: "Do Not Sell or Share My Personal Information" link required
- **Right to non-discrimination**: can't penalize consumers who exercise rights
- **Sensitive personal info**: additional protections (SSN, financial, health, precise geolocation)
- **Applies to**: businesses with >$25M revenue, or >100K consumers' data, or >50% revenue from selling data

### Breach Notification Procedures
```
GDPR (Art. 33-34):
- Supervisory authority: within 72 hours of becoming aware
- Data subjects: "without undue delay" if high risk to rights
- Content: nature of breach, categories of data, likely consequences, measures taken

CCPA:
- California AG: if >500 residents affected
- Affected individuals: "in the most expedient time possible"
- Content: what happened, what info involved, what you're doing about it
```

## Przykłady

### Example: Privacy compliance checklist for a SaaS app
```
## GDPR Compliance Checklist — [App Name]

### Data Collection
- [x] Privacy policy published and accessible
- [x] Cookie consent banner with granular options
- [ ] Data flow map documented
- [ ] Legal basis identified for each processing activity

### Data Subject Rights
- [x] Right to access (data export feature)
- [x] Right to deletion (account deletion)
- [ ] Right to portability (machine-readable export)
- [ ] Right to rectification (profile editing)

### Security
- [x] Data encrypted at rest and in transit
- [x] Access controls with least privilege
- [ ] Breach notification procedure documented
- [ ] DPIA completed for high-risk processing
```

## Anty-wzorce

1. **"We don't have EU users"**: if your app is accessible from EU, GDPR may apply
2. **Consent wall**: blocking access unless all cookies accepted — not freely given consent
3. **Dark patterns**: making "Accept All" prominent and "Reject" hidden
4. **No retention policy**: keeping data forever "just in case" — define and enforce retention
5. **Ignoring sub-processors**: using third-party services without DPAs
6. **Security as afterthought**: GDPR requires "appropriate technical measures" from day one
