---
inclusion: manual
description: "Audyt bezpieczeństwa: OWASP, dependency scan, secrets scan"
---

# Security Audit — workflow audytu bezpieczeństwa

## Checklist OWASP Top 10
- [ ] A01: Broken Access Control — weryfikacja uprawnień na każdym endpoincie
- [ ] A02: Cryptographic Failures — szyfrowanie danych wrażliwych (at rest i in transit)
- [ ] A03: Injection (SQL, XSS, Command) — parametryzowane zapytania, sanityzacja
- [ ] A04: Insecure Design — threat modeling, secure design patterns
- [ ] A05: Security Misconfiguration — hardening, usunięcie domyślnych credentials
- [ ] A06: Vulnerable Components — aktualizacja zależności, audit
- [ ] A07: Authentication Failures — MFA, rate limiting, bezpieczne sesje
- [ ] A08: Software and Data Integrity — weryfikacja CI/CD pipeline
- [ ] A09: Security Logging Failures — logowanie zdarzeń bezpieczeństwa
- [ ] A10: SSRF — walidacja URL, whitelist dozwolonych domen

## Dependency Scan
- `npm audit` / `pip-audit` / `govulncheck` — uruchom i przeanalizuj wyniki
- Sprawdź outdated dependencies — `npm outdated` / `pip list --outdated`
- Zweryfikuj licencje — czy są kompatybilne z projektem

## Secrets Scan
- Szukaj hardcoded: API keys, passwords, tokens, connection strings
- Wzorce do wykrycia: `sk-`, `ghp_`, `AKIA`, `password=`, `secret=`, `token=`
- Sprawdź że `.env` nie jest w git — `git ls-files .env`
- Sprawdź `.gitignore` — czy zawiera `.env`, `*.pem`, `*.key`

## Code Patterns Review
- Parametryzowane zapytania SQL (nie string concatenation)
- Input validation na granicach systemu (API endpoints, form handlers)
- Output encoding (XSS prevention) — escapowanie HTML
- Auth/authz sprawdzane na backendzie (nie tylko ukrywanie UI)
- CORS konfiguracja — czy nie jest zbyt permisywna
- Rate limiting na wrażliwych endpointach (login, reset password)

## Raport
- Severity: Critical / High / Medium / Low / Info
- Dla każdego znaleziska: opis, lokalizacja, rekomendacja naprawy
