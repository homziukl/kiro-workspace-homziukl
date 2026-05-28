---
inclusion: manual
description: "Multi-agent coordination: dekompozycja, delegacja, agregacja"
---

# Orchestrate — multi-agent coordination

## Workflow
1. Przeanalizuj złożone zadanie i zidentyfikuj niezależne podzadania
2. Dla każdego podzadania wybierz najlepszego agenta specjalistycznego
3. Deleguj podzadania do agentów równolegle (gdy to możliwe)
4. Monitoruj postęp każdego agenta
5. Agreguj wyniki z wszystkich agentów
6. Rozwiąż konflikty między wynikami (jeśli występują)
7. Waliduj spójność całości
8. Przedstaw użytkownikowi kompletny wynik

## Kiedy używać
- Zadanie wymaga ekspertyzy z wielu domen (frontend + backend + DB)
- Refaktoryzacja wpływająca na wiele warstw aplikacji
- Code review wymagający sprawdzenia bezpieczeństwa, wydajności i jakości
- Planowanie nowej funkcjonalności z wieloma komponentami

## Dostępni agenci
- planner — planowanie i dekompozycja
- architect — architektura i design
- tdd-guide — testy i TDD
- code-reviewer — jakość kodu
- security-reviewer — bezpieczeństwo
- build-error-resolver — błędy budowania
- refactor-cleaner — refaktoryzacja
- doc-updater — dokumentacja
- database-reviewer — bazy danych
- devops-engineer — DevOps/Docker/CI
- e2e-runner — testy E2E
