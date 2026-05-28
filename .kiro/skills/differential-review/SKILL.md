---
name: "Differential Review"
version: "1.0.0"
description: "Security-focused differential review of code changes with git history analysis. From Trail of Bits."
tags:
  - security
  - code-review
  - differential
  - trail-of-bits
---

# Differential Review (Trail of Bits)

## Kiedy używać
- Review PR/MR z perspektywy bezpieczeństwa
- Analiza zmian przed merge do main
- Identyfikacja nowych attack surfaces wprowadzonych przez zmianę
- Weryfikacja że zmiana nie osłabia istniejących zabezpieczeń

## Instrukcje
1. Pobierz diff: `git diff main...HEAD` lub `git diff base_branch...feature_branch`
2. Zidentyfikuj zmienione pliki i ich kontekst (co robią, jakie dane przetwarzają)
3. Dla każdej zmiany oceń:
   - Czy wprowadza nowy input od użytkownika? → sprawdź walidację
   - Czy zmienia auth/authz logic? → sprawdź bypass scenarios
   - Czy dodaje nowe endpointy? → sprawdź rate limiting, auth
   - Czy modyfikuje queries? → sprawdź SQL injection
   - Czy zmienia error handling? → sprawdź information leakage
4. Sprawdź git history: czy podobne zmiany w przeszłości wprowadzały bugi?
5. Raportuj findings z severity i sugerowanymi fixami

## Przykłady
```bash
# Pobierz diff z kontekstem
git diff main...HEAD --stat
git diff main...HEAD -- src/auth/
# Sprawdź historię zmian w krytycznych plikach
git log --oneline -20 -- src/auth/middleware.ts
```

## Anty-wzorce
- Review tylko dodanych linii (ignorowanie kontekstu usuniętych)
- Ignorowanie zmian w konfiguracji (webpack, nginx, docker)
- Brak sprawdzenia czy testy pokrywają nowe ścieżki
- Review bez zrozumienia business logic
