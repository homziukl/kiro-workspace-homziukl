---
name: "Audit Report Writer"
version: "1.0.0"
description: "Pisanie raportów audytowych: findings, severity classification, evidence documentation, remediation recommendations, compliance mapping"
tags:
  - audit
  - compliance
  - report
  - corporate
  - security
---

# Audit Report Writer

## Kiedy używać
- Security audit reports (penetration testing, code review)
- Compliance audit reports (SOC2, ISO 27001, GDPR, HIPAA)
- Internal audit findings documentation
- Vendor/third-party assessment reports
- Risk assessment reports
- Remediation tracking i follow-up audits

## Instrukcje

### Audit Report Structure
```markdown
# [Audit Type] Audit Report
Organization: [Name] | Scope: [Systems/Processes]
Period: [Start Date] — [End Date]
Auditor: [Name/Firm] | Classification: Confidential

## Executive Summary
[1 page: scope, methodology, key findings, overall risk rating]

Overall Risk Rating: [Critical/High/Medium/Low]
Total Findings: [N] (Critical: X, High: Y, Medium: Z, Low: W)

## Scope & Methodology
### In Scope
- [System/Process 1]
- [System/Process 2]

### Out of Scope
- [Explicitly excluded items]

### Methodology
- [Standards used: OWASP, NIST, CIS, ISO 27001]
- [Tools used]
- [Testing approach: black box, white box, gray box]

## Findings Summary
| ID | Finding | Severity | Status | Compliance |
|----|---------|----------|--------|------------|
| F-001 | [Title] | Critical | Open | SOC2 CC6.1 |
| F-002 | [Title] | High | Open | ISO A.12.6 |
| F-003 | [Title] | Medium | Remediated | GDPR Art.32 |

## Detailed Findings
[See Finding Template below]

## Remediation Plan
| ID | Finding | Remediation | Owner | Due | Status |
|----|---------|------------|-------|-----|--------|
| F-001 | [Title] | [Action] | @name | [Date] | Open |

## Appendix
- Evidence screenshots
- Tool output
- Compliance mapping matrix
```

### Finding Template
```markdown
### F-[NNN]: [Finding Title]
Severity: [Critical/High/Medium/Low/Informational]
Status: [Open/In Progress/Remediated/Accepted Risk]
Compliance: [SOC2 CC6.1, ISO A.12.6, GDPR Art.32]

#### Description
[What was found — factual, specific, reproducible]

#### Evidence
[Screenshots, logs, code snippets, tool output]
Location: [File path, URL, system name]
Date observed: [Date]

#### Impact
[What could happen if exploited/not addressed]
- Confidentiality: [High/Medium/Low/None]
- Integrity: [High/Medium/Low/None]
- Availability: [High/Medium/Low/None]

#### Remediation
**Recommended:**
[Specific steps to fix the issue]

**Alternative:**
[If primary fix is not feasible]

#### References
- [CWE-XXX: Weakness Name]
- [OWASP: Category]
- [CVE-YYYY-NNNNN if applicable]
```

### Severity Classification
| Severity | CVSS | Description | SLA |
|----------|------|-------------|-----|
| Critical | 9.0-10.0 | Immediate exploitation possible, major data breach risk | Fix within 24h |
| High | 7.0-8.9 | Exploitation likely, significant impact | Fix within 7 days |
| Medium | 4.0-6.9 | Exploitation possible with conditions | Fix within 30 days |
| Low | 0.1-3.9 | Minor impact, difficult to exploit | Fix within 90 days |
| Informational | N/A | Best practice recommendation, no direct risk | Next release |

### Compliance Mapping
| Framework | Control | Finding | Status |
|-----------|---------|---------|--------|
| SOC2 | CC6.1 Logical Access | F-001: Weak password policy | Non-compliant |
| SOC2 | CC6.6 System Boundaries | F-002: Missing WAF | Non-compliant |
| ISO 27001 | A.12.6 Vulnerability Mgmt | F-003: Unpatched servers | Non-compliant |
| GDPR | Art.32 Security of Processing | F-004: Unencrypted PII | Non-compliant |
| HIPAA | §164.312(a) Access Control | F-005: No MFA | Non-compliant |

### Writing Guidelines for Audit Reports
- **Factual**: state what was observed, not what you think
- **Reproducible**: another auditor should be able to verify
- **Specific**: exact file paths, URLs, timestamps
- **Risk-focused**: always explain impact, not just the finding
- **Actionable**: remediation must be specific and implementable
- **Professional**: no emotional language, no blame
- **Evidence-based**: every finding backed by screenshot/log/code

### Remediation Verification
```markdown
## Re-test Results — [Date]
| ID | Original Finding | Remediation Applied | Re-test Result |
|----|-----------------|--------------------|-----------------| 
| F-001 | Weak passwords | Enforced 12+ chars + MFA | ✅ Remediated |
| F-002 | Missing WAF | CloudFront WAF deployed | ✅ Remediated |
| F-003 | Unpatched servers | Patched to latest | ✅ Remediated |
| F-004 | Unencrypted PII | AES-256 encryption added | ⚠️ Partial — backup DB still unencrypted |
```

## Przykłady
See templates above.

## Anty-wzorce
- Findings without evidence (unverifiable claims)
- Severity inflation (everything is "Critical" — loses meaning)
- Generic remediation ("fix the vulnerability" — be specific)
- No compliance mapping (findings disconnected from frameworks)
- Report without executive summary (leadership won't read 50 pages)
- Blame language ("the developer failed to..." → "the system lacks...")
- No remediation timeline (findings without deadlines = no action)
- Copy-paste findings from tools without analysis (scanner output ≠ audit report)
- Missing scope definition (unclear what was and wasn't tested)
