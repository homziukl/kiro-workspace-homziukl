---
name: "Penetration Testing"
version: "1.0.0"
description: "OWASP methodology, vulnerability assessment, exploit verification, remediation guidance"
tags:
  - security
  - pentest
  - owasp
  - vulnerability
  - exploit
  - remediation
---

# Penetration Testing

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik chce przeprowadzić security assessment aplikacji
- Potrzebna jest analiza podatności według OWASP Top 10
- Planowanie i dokumentowanie testów penetracyjnych
- Weryfikacja poprawek bezpieczeństwa (retest)
- Tworzenie raportów z testów bezpieczeństwa

## Instrukcje

### OWASP Top 10 (2021) Testing Checklist

#### A01: Broken Access Control
- [ ] Horizontal privilege escalation: access other users' data by changing ID
- [ ] Vertical privilege escalation: access admin functions as regular user
- [ ] IDOR: manipulate object references (user_id, order_id) in URLs/API
- [ ] Missing function-level access control: direct access to admin endpoints
- [ ] CORS misconfiguration: overly permissive cross-origin policies
- [ ] Force browsing: access pages not linked in UI (/admin, /debug, /backup)

#### A02: Cryptographic Failures
- [ ] Data in transit: TLS 1.2+ enforced, no mixed content, HSTS header
- [ ] Data at rest: sensitive data encrypted (PII, passwords, tokens)
- [ ] Password storage: bcrypt/argon2 with salt (not MD5/SHA1)
- [ ] Key management: keys not hardcoded, rotated regularly
- [ ] Deprecated algorithms: no DES, RC4, MD5, SHA1 for security

#### A03: Injection
- [ ] SQL injection: parameterized queries, no string concatenation
- [ ] NoSQL injection: sanitize MongoDB queries, avoid $where
- [ ] Command injection: no shell execution with user input, use allowlists
- [ ] LDAP injection: escape special characters in LDAP queries
- [ ] Template injection (SSTI): sandbox template engines, no user-controlled templates

#### A07: Cross-Site Scripting (XSS)
- [ ] Reflected XSS: user input in URL parameters rendered in page
- [ ] Stored XSS: user input saved and displayed to other users
- [ ] DOM XSS: client-side JavaScript manipulating DOM with user input
- [ ] CSP header: Content-Security-Policy restricting script sources
- [ ] Output encoding: HTML entity encoding for all user-controlled output

### Penetration Testing Methodology
```
Phase 1: Reconnaissance
  - Scope definition (in-scope URLs, IPs, APIs)
  - Technology fingerprinting (server, framework, libraries)
  - Endpoint discovery (sitemap, robots.txt, API docs, JS files)
  - Authentication mechanisms identification

Phase 2: Vulnerability Assessment
  - Automated scanning (OWASP ZAP, Burp Suite, Nuclei)
  - Manual testing per OWASP Top 10
  - Business logic testing (workflow bypass, race conditions)
  - API-specific testing (auth, rate limiting, input validation)

Phase 3: Exploitation (with authorization)
  - Verify vulnerabilities are exploitable
  - Document proof-of-concept (PoC) for each finding
  - Assess impact (data exposure, privilege escalation, RCE)
  - Chain vulnerabilities for maximum impact demonstration

Phase 4: Reporting
  - Executive summary (risk level, key findings, recommendations)
  - Technical findings (vulnerability, PoC, impact, remediation)
  - Risk rating per finding (Critical/High/Medium/Low/Info)
  - Remediation priority and timeline
```

### Vulnerability Report Template
```markdown
## Finding: [Title]
**Severity**: Critical / High / Medium / Low
**CVSS Score**: X.X
**CWE**: CWE-XXX

### Description
[What the vulnerability is and where it exists]

### Steps to Reproduce
1. Navigate to [URL]
2. Intercept request with proxy
3. Modify parameter X to Y
4. Observe unauthorized access to Z

### Impact
[What an attacker could achieve — data theft, account takeover, RCE]

### Evidence
[Screenshots, request/response, PoC code]

### Remediation
[Specific fix — code change, configuration, architecture]

### References
- [OWASP link]
- [CWE link]
```

### Common Tools
- **OWASP ZAP**: free, open-source web app scanner
- **Burp Suite**: industry-standard proxy and scanner
- **Nuclei**: template-based vulnerability scanner
- **sqlmap**: automated SQL injection detection and exploitation
- **ffuf**: web fuzzer for directory/parameter discovery
- **nmap**: network scanning and service detection

## Przykłady

### Example: SQL Injection finding
```
## Finding: SQL Injection in Search Endpoint
Severity: Critical | CVSS: 9.8 | CWE-89

Description: The /api/search endpoint concatenates user input
directly into SQL query without parameterization.

Steps to Reproduce:
1. GET /api/search?q=test' OR '1'='1
2. Response returns all records instead of matching results
3. GET /api/search?q=test' UNION SELECT username,password FROM users--
4. Response includes user credentials

Remediation: Use parameterized queries:
  // Before (vulnerable)
  db.query(`SELECT * FROM products WHERE name LIKE '%${q}%'`);
  // After (safe)
  db.query('SELECT * FROM products WHERE name LIKE $1', [`%${q}%`]);
```

## Anty-wzorce

1. **Testing without authorization**: always get written permission before testing
2. **Automated-only testing**: scanners miss business logic flaws — manual testing is essential
3. **No scope definition**: testing systems outside agreed scope is illegal
4. **Severity inflation**: rating everything as "Critical" — use CVSS for objective scoring
5. **No remediation guidance**: finding bugs without explaining how to fix them
6. **One-time testing**: security is continuous — schedule regular assessments
