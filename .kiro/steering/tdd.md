---
inclusion: manual
description: "Test-Driven Development: Red-Green-Refactor cycle"
---

# TDD — Test-Driven Development workflow

## Obowiązkowy cykl Red-Green-Refactor

### 1. RED — Napisz failing test
- Test opisuje oczekiwane zachowanie
- Uruchom test — MUSI się nie powieść
- Jeśli test przechodzi od razu — test jest zły

### 2. GREEN — Minimalna implementacja
- Napisz TYLKO tyle kodu ile potrzeba aby test przeszedł
- Nie optymalizuj, nie refaktoruj
- Uruchom test — MUSI przejść

### 3. REFACTOR — Popraw kod
- Usuń duplikację
- Popraw nazwy
- Uprość logikę
- Testy MUSZĄ nadal przechodzić

### 4. Powtórz
- Następny test dla następnego zachowania
- Małe kroki — jeden test na raz

## Edge cases do przetestowania
1. Null/undefined input
2. Puste tablice/stringi
3. Nieprawidłowe typy
4. Wartości graniczne (min/max)
5. Ścieżki błędów (network failures, DB errors)
6. Race conditions
7. Duże dane (10k+ items)
8. Znaki specjalne (Unicode, emoji, SQL chars)

## Coverage target: 80%+
