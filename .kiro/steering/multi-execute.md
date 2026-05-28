---
inclusion: manual
description: "Orchestrated multi-agent execution: parallel, merge, walidacja"
---

# Multi-Execute — orchestrated multi-agent execution

## Workflow
1. Załaduj plan z multi-plan (lub utwórz nowy)
2. Uruchom agentów dla niezależnych podzadań
3. Monitoruj postęp każdego agenta
4. Gdy agent zakończy — waliduj wynik
5. Merge wyników z wielu agentów
6. Rozwiąż konflikty (np. dwa agenty zmodyfikowały ten sam plik)
7. Uruchom verification loop na całości
8. Raportuj status: ukończone, w toku, zablokowane

## Conflict Resolution
- Jeśli dwa agenty zmodyfikowały ten sam plik — porównaj zmiany
- Preferuj zmiany agenta z wyższym priorytetem (security > performance > style)
- Przy nierozwiązywalnym konflikcie — zapytaj użytkownika
