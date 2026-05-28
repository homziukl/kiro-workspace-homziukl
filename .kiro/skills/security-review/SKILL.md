---
name: "Security Review"
version: "1.0.0"
description: "Security review: OWASP Top 10, input validation, auth patterns, secrets management"
tags:
  - security
  - owasp
  - authentication
  - authorization
  - vulnerability
---

# Security Review

## Kiedy używać
Przy review kodu pod kątem bezpieczeństwa. Aktywuj ten skill gdy:
- Robisz code review kodu obsługującego dane użytkownika
- Implementujesz autentykację lub autoryzację
- Pracujesz z API endpoints, formularzami, uploadem plików
- Dodajesz nowe zależności do projektu
- Konfigurujesz deployment lub infrastrukturę

## Instrukcje
1. **Input validation**: waliduj WSZYSTKIE dane od użytkownika na backendzie (frontend to UX, nie security)
2. **SQL Injection**: używaj parametryzowanych zapytań (prepared statements) — NIGDY nie składaj SQL ze stringów
3. **XSS**: escapuj output HTML, używaj CSP headers, unikaj `dangerouslySetInnerHTML`
4. **CSRF**: CSRF token w formularzach, SameSite=Strict/Lax na cookies
5. **Authentication**: bcrypt/argon2 dla haseł, krótki JWT access token (15 min), rate limiting na login
6. **Authorization**: sprawdzaj uprawnienia na backendzie, weryfikuj ownership zasobu (nie tylko rolę)
7. **Secrets**: zmienne środowiskowe (.env), NIGDY w git, rotacja kluczy, ${VAR_NAME} w konfiguracji
8. **Dependencies**: regularny audit (npm audit, pip-audit), pinuj wersje, sprawdzaj licencje
9. **Headers**: Strict-Transport-Security, Content-Security-Policy, X-Content-Type-Options: nosniff
10. **Logging**: loguj zdarzenia bezpieczeństwa, NIGDY nie loguj haseł, tokenów, PII

## Przykłady

```typescript
// GOOD: parameterized query
const user = await db.query('SELECT * FROM users WHERE id = $1', [userId]);

// BAD: SQL injection vulnerability
const user = await db.query(`SELECT * FROM users WHERE id = ${userId}`);
```

```typescript
// GOOD: input validation with Zod
const CreateUserSchema = z.object({
  email: z.string().email().max(255),
  name: z.string().min(1).max(100),
  age: z.number().int().min(0).max(150),
});

// BAD: no validation
app.post('/users', (req, res) => {
  db.insert('users', req.body); // anything goes
});
```

```python
# GOOD: password hashing
from passlib.hash import argon2
hashed = argon2.hash(password)

# BAD: plain text or weak hash
hashed = hashlib.md5(password.encode()).hexdigest()
```

## Anty-wzorce
- Walidacja tylko na frontendzie (łatwo ominąć)
- Składanie zapytań SQL ze stringów (SQL injection)
- Przechowywanie haseł w plain text lub z MD5/SHA bez salt
- Hardcoded API keys, tokeny, hasła w kodzie źródłowym
- Ujawnianie czy email istnieje w bazie przy logowaniu
- Brak rate limiting na endpointach autentykacji
- Używanie `eval()` lub `exec()` z danymi użytkownika
- Logowanie wrażliwych danych (hasła, tokeny, numery kart)
- Brak HTTPS na produkcji
- Ignorowanie wyników `npm audit` / `pip-audit`
