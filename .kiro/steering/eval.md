---
inclusion: manual
description: "Ewaluacja kodu: criteria, grading, detailed feedback"
---

# Eval — ewaluacja kodu

## Proces

### 1. Zdefiniuj kryteria ewaluacji
Wybierz odpowiednie kryteria dla kontekstu:
- **Wydajność** — czas odpowiedzi, zużycie pamięci, złożoność algorytmiczna
- **Czytelność** — nazewnictwo, struktura, komentarze, złożoność cyklomatyczna
- **Bezpieczeństwo** — walidacja inputu, auth/authz, secrets management
- **Testy** — coverage, edge cases, quality of assertions
- **Architektura** — separation of concerns, coupling, cohesion

### 2. Oceń kod pod kątem każdego kryterium
Dla każdego kryterium:
- Przeanalizuj kod
- Zidentyfikuj mocne strony
- Zidentyfikuj problemy

### 3. Grading
Dla każdego kryterium przyznaj ocenę:
- **PASS** — spełnia standardy, brak istotnych problemów
- **PARTIAL** — częściowo spełnia, wymaga poprawek
- **FAIL** — nie spełnia standardów, wymaga znaczących zmian

### 4. Szczegółowy feedback
Dla każdego problemu podaj:
- Lokalizacja (plik, linia)
- Opis problemu
- Sugestia naprawy
- Severity: critical / major / minor

### 5. Priorytetyzacja
Uporządkuj feedback:
1. **Critical** — błędy bezpieczeństwa, data loss, crash — napraw natychmiast
2. **Major** — błędy logiki, brak testów, złe wzorce — napraw przed merge
3. **Minor** — styl kodu, naming, optymalizacje — napraw gdy czas pozwoli
