---
inclusion: always
description: "Fundamenty bezpieczeństwa: auth, walidacja, ataki, nagłówki HTTP, sekrety"
---

# Security Fundamentals

## Zasady
- Defense in depth, least privilege, never trust user input, fail securely, security by design

## Authentication
- Hasła: bcrypt/argon2 z salt. JWT: access 15min, refresh 7d z rotation
- OAuth 2.0 + PKCE. MFA dla adminów. Rate limiting na login (5-10/min/IP)
- Nie ujawniaj czy email istnieje: "Nieprawidłowy email lub hasło"

## Authorization
- RBAC na backendzie. Middleware/guard na każdym chronionym endpoincie
- Waliduj dostęp do KONKRETNEGO zasobu (nie tylko typu)

## Input Validation
- Waliduj frontend (UX) + backend (security). Whitelist > blacklist
- Sanityzacja HTML (DOMPurify). Parametryzowane SQL queries
- Limituj upload size, waliduj MIME type

## Common Attacks
- XSS: escapuj output, CSP header, unikaj dangerouslySetInnerHTML
- CSRF: token + SameSite cookies + Origin/Referer check
- SQL Injection: prepared statements only
- IDOR: sprawdzaj ownership zasobu, UUID > auto-increment

## HTTP Security Headers
```
Strict-Transport-Security: max-age=31536000; includeSubDomains
Content-Security-Policy: default-src 'self'; script-src 'self'
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: strict-origin-when-cross-origin
```

## Secrets
- .env dla credentials, NIGDY w git. Różne per environment
- Secrets manager (AWS SM, Vault) w produkcji. Rotuj regularnie
- HTTPS always. HSTS header. Let's Encrypt

_Zaawansowane: OWASP Top 10, CodeQL, Semgrep, Supply Chain → patrz `security-advanced` steering (auto-loaded)_
