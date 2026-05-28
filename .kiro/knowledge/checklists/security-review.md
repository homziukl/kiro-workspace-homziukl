# Security Review Checklist

## Authentication & Authorization
- [ ] Authentication required for all protected endpoints
- [ ] Authorization checks at resource level (not just role)
- [ ] Password hashing with bcrypt/argon2 (not MD5/SHA)
- [ ] JWT tokens have short expiry (15 min access, 7d refresh)
- [ ] Rate limiting on login endpoints
- [ ] MFA available for admin accounts

## Input Validation
- [ ] All user input validated on backend (not just frontend)
- [ ] Parameterized queries (no string concatenation in SQL)
- [ ] HTML output escaped (XSS prevention)
- [ ] File upload: size limits, MIME type validation
- [ ] URL parameters validated and sanitized

## Data Protection
- [ ] Sensitive data encrypted at rest
- [ ] HTTPS enforced (HSTS header)
- [ ] No secrets in source code or logs
- [ ] PII handling compliant with GDPR/CCPA
- [ ] Database connections use TLS

## HTTP Security Headers
- [ ] Content-Security-Policy configured
- [ ] X-Content-Type-Options: nosniff
- [ ] X-Frame-Options: DENY
- [ ] Strict-Transport-Security set
- [ ] Referrer-Policy configured

## Dependencies
- [ ] No known critical vulnerabilities (npm audit / pip-audit)
- [ ] Dependencies from trusted sources
- [ ] Lock files committed (package-lock.json, poetry.lock)
- [ ] No unnecessary permissions in dependencies

## Logging & Monitoring
- [ ] Security events logged (login, failed auth, permission denied)
- [ ] No sensitive data in logs (passwords, tokens, PII)
- [ ] Alerting on suspicious patterns (brute force, unusual access)
