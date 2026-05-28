---
inclusion: manual
description: "Code review checklist: czytelność, bezpieczeństwo, wydajność, testy"
---

# Code Review — checklist przeglądu kodu

## Checklist

### Czytelność
- [ ] Nazwy zmiennych i funkcji jasno opisują co robią
- [ ] Funkcje są małe (<50 linii)
- [ ] Pliki są skupione (<800 linii)
- [ ] Brak głębokiego zagnieżdżenia (>4 poziomy)
- [ ] Komentarze wyjaśniają DLACZEGO, nie CO

### Bezpieczeństwo
- [ ] Brak hardcoded secrets (API keys, hasła, tokeny)
- [ ] Walidacja inputu na granicach systemu
- [ ] Parametryzowane zapytania SQL
- [ ] Sanityzacja HTML output (XSS prevention)
- [ ] Sprawdzanie uprawnień na backendzie

### Wydajność
- [ ] Brak N+1 queries
- [ ] Odpowiednie indeksy na bazie
- [ ] Lazy loading gdzie potrzebne
- [ ] Brak niepotrzebnych re-renderów (React)

### Testy
- [ ] Testy pokrywają happy path
- [ ] Testy pokrywają edge cases
- [ ] Testy pokrywają error paths
- [ ] Coverage 80%+

### Ogólne
- [ ] Brak console.log/print w produkcji
- [ ] Brak TODO bez issue/ticket
- [ ] Brak zakomentowanego kodu
- [ ] Immutable patterns (brak mutacji)
