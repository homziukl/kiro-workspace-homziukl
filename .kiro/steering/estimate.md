---
inclusion: manual
description: "Szacowanie czasu i złożoności: optimistic/realistic/pessimistic"
---

# Estimate — szacowanie czasu i złożoności

## Workflow
1. Rozbij zadanie na podzadania (max 4h każde)
2. Dla każdego podzadania oceń:
   - Complexity: Simple (1-2h) / Medium (2-4h) / Complex (4-8h) / Very Complex (8-16h)
   - Uncertainty: Low (±20%) / Medium (±50%) / High (±100%)
   - Dependencies: None / Internal / External
3. Dodaj buffer: 20% dla known unknowns, 30% dla unknown unknowns
4. Przedstaw estimate jako range (optimistic → realistic → pessimistic)

## Formuła
- Optimistic = suma podzadań × 0.8
- Realistic = suma podzadań × 1.2
- Pessimistic = suma podzadań × 1.8

## Wskazówki
- Nie szacuj zadań >16h — rozbij na mniejsze
- Uwzględnij: code review, testing, deployment, documentation
- Historyczne dane > intuicja
