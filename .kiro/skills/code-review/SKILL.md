---
name: "Code Review"
version: "1.0.0"
description: "Code review checklist: readability, security, performance, tests, edge cases"
tags:
  - code-review
  - quality
  - best-practices
  - review-checklist
---

# Code Review

## Kiedy używać
Przy przeglądaniu kodu — własnego lub cudzego. Aktywuj ten skill gdy:
- Robisz code review PR/MR
- Sprawdzasz własny kod przed commitem
- Oceniasz jakość istniejącego kodu
- Szukasz potencjalnych problemów w codebase

## Instrukcje
1. **Czytelność**: czy kod jest zrozumiały bez dodatkowych wyjaśnień? Czy nazwy zmiennych/funkcji są opisowe?
2. **Struktura**: czy funkcje są krótkie (<50 linii)? Czy pliki są skupione (<800 linii)? Czy nesting <4 poziomy?
3. **Bezpieczeństwo**: czy input jest walidowany? Czy nie ma hardcoded secrets? Czy SQL jest parametryzowany?
4. **Testy**: czy zmiana ma odpowiadające testy? Czy pokrywają happy path i edge cases?
5. **Edge cases**: co się stanie z null/undefined/empty? Czy obsłużono błędy sieciowe/timeout?
6. **Performance**: czy nie ma N+1 queries? Czy duże listy są paginowane? Czy jest niepotrzebne re-renderowanie?
7. **DRY**: czy nie ma zduplikowanego kodu? Czy można wydzielić wspólną funkcję?
8. **Immutability**: czy obiekty/tablice nie są mutowane? Czy state jest aktualizowany immutably?
9. **Error handling**: czy błędy są obsłużone? Czy user dostaje czytelny komunikat?
10. **Severity levels**: Critical (security/data loss) > Major (bugs/performance) > Minor (style/naming)

## Przykłady

```typescript
// Review comment: CRITICAL — SQL injection
// BAD:
const result = await db.query(`SELECT * FROM users WHERE name = '${name}'`);
// FIX:
const result = await db.query('SELECT * FROM users WHERE name = $1', [name]);
```

```typescript
// Review comment: MAJOR — missing error handling
// BAD:
const data = await fetch('/api/users').then(r => r.json());
// FIX:
const response = await fetch('/api/users');
if (!response.ok) {
  throw new ApiError(`Failed to fetch users: ${response.status}`);
}
const data = await response.json();
```

```typescript
// Review comment: MINOR — unclear naming
// BAD:
const d = users.filter(u => u.a);
// FIX:
const activeUsers = users.filter(user => user.isActive);
```

## Anty-wzorce
- Review tylko stylu kodu (formatowanie) bez sprawdzania logiki
- Zatwierdzanie PR bez uruchomienia testów
- Ignorowanie edge cases ("to nigdy się nie zdarzy")
- Brak komentarzy wyjaśniających DLACZEGO coś jest problemem
- Review >500 linii naraz (podziel na mniejsze PR)
- Nitpicking przy drobnostkach zamiast skupienia na krytycznych problemach
- Zatwierdzanie kodu z TODO/FIXME bez ticketa w trackerze
- Brak sprawdzenia czy testy faktycznie testują nową funkcjonalność
