---
inclusion: manual
description: "Workflow refaktoryzacji: code smells, plan zmian, weryfikacja"
---

# Refactor — workflow refaktoryzacji

## Proces

### 1. Identyfikacja code smells
- Duże funkcje (>50 linii)
- Duplikacja kodu
- Deep nesting (>3 poziomy)
- God classes / God functions
- Primitive obsession (za dużo prymitywów zamiast obiektów)
- Feature envy (metoda używa więcej danych z innej klasy niż z własnej)

### 2. Zabezpieczenie testami
- Napisz testy dla istniejącego zachowania (jeśli brakuje)
- Upewnij się że testy przechodzą PRZED refaktoryzacją
- Testy to Twoja siatka bezpieczeństwa — bez nich nie refaktoruj

### 3. Plan zmian
- Małe, atomowe kroki — jedna zmiana na raz
- Każdy krok musi zachować działanie systemu
- Zidentyfikuj zależności między zmianami
- Priorytetyzuj: critical smells > major > minor

### 4. Refaktoryzacja krok po kroku
- Extract Method — wydziel logikę do osobnej funkcji
- Extract Class — wydziel odpowiedzialność do osobnej klasy
- Rename — popraw nazwy (zmienne, funkcje, klasy)
- Simplify Conditionals — uprość warunki (early return, guard clauses)
- Remove Duplication — wydziel wspólny kod

### 5. Weryfikacja po każdym kroku
- Uruchom testy — MUSZĄ przechodzić
- Sprawdź że zachowanie się nie zmieniło
- Sprawdź linting i type checking
- Jeśli test się nie powiedzie — cofnij ostatnią zmianę
