---
inclusion: manual
description: "Workflow planowania projektu: analiza wymagań, dekompozycja, estymacja"
---

# Plan — workflow planowania projektu

## Proces planowania

### 1. Analiza wymagań
- Zrozum feature request kompletnie
- Zadaj pytania wyjaśniające jeśli potrzeba
- Zidentyfikuj kryteria sukcesu
- Wylistuj założenia i ograniczenia

### 2. Przegląd architektury
- Przeanalizuj istniejącą strukturę codebase
- Zidentyfikuj dotknięte komponenty
- Sprawdź podobne implementacje
- Rozważ reusable patterns

### 3. Dekompozycja na kroki
Dla każdego kroku podaj:
- Jasna, konkretna akcja
- Ścieżki plików i lokalizacje
- Zależności między krokami
- Szacowana złożoność (Low/Medium/High)
- Potencjalne ryzyka

### 4. Kolejność implementacji
- Priorytetyzuj po zależnościach
- Grupuj powiązane zmiany
- Minimalizuj context switching
- Umożliw inkrementalne testowanie

### 5. Strategia testowania
- Unit tests: jakie funkcje testować
- Integration tests: jakie flow testować
- E2E tests: jakie user journeys testować

### 6. Ryzyka i mitygacje
- Zidentyfikuj potencjalne problemy
- Zaproponuj mitygacje dla każdego ryzyka
