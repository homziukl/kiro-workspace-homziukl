---
inclusion: manual
description: "Projektowanie architektury: wzorce, diagramy, interfejsy, plan"
---

# Architect — projektowanie architektury

## Proces

### 1. Zbieranie wymagań
- Functional requirements — co system ma robić
- Non-functional requirements — wydajność, skalowalność, dostępność, bezpieczeństwo
- Ograniczenia — budżet, czas, zespół, istniejąca infrastruktura
- Integracje — zewnętrzne systemy, API, bazy danych

### 2. Analiza istniejącej architektury
- Przeanalizuj obecną strukturę codebase
- Zidentyfikuj komponenty i ich zależności
- Znajdź bottlenecks i technical debt
- Oceń co można reużyć

### 3. Propozycja designu
- Diagram komponentów (high-level)
- Zdefiniuj interfejsy między komponentami
- Wybierz wzorce projektowe (Repository, CQRS, Event Sourcing, etc.)
- Zaplanuj data flow

### 4. Analiza trade-offs
Dla każdej decyzji architektonicznej:
- Pros — zalety podejścia
- Cons — wady i ryzyka
- Alternatives — co jeszcze rozważaliśmy
- Decision — co wybraliśmy i dlaczego

### 5. Plan implementacji
- Fazy wdrożenia (incremental, nie big bang)
- Zależności między fazami
- Milestones i kryteria sukcesu
- Strategia migracji (jeśli refaktor istniejącego systemu)

## Architecture Decision Record (ADR)

Dla każdej znaczącej decyzji zapisz ADR:

```markdown
# ADR-XXX: [Tytuł decyzji]

## Status
Accepted / Rejected / Superseded by ADR-YYY

## Context
Dlaczego ta decyzja jest potrzebna? Jaki problem rozwiązujemy?

## Decision
Co zdecydowaliśmy? Jakie podejście wybraliśmy?

## Consequences
### Pozytywne
- ...
### Negatywne
- ...

## Alternatives Considered
- Alternatywa 1 — odrzucona bo...
- Alternatywa 2 — odrzucona bo...
```
