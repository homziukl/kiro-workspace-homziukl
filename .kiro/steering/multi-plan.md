---
inclusion: manual
description: "Multi-agent task decomposition: podział, przypisanie, synchronizacja"
---

# Multi-Plan — multi-agent task decomposition

## Workflow
1. Przeanalizuj złożone zadanie pod kątem niezależnych komponentów
2. Zidentyfikuj zależności między komponentami
3. Podziel na podzadania które mogą być wykonane równolegle
4. Przypisz każde podzadanie do odpowiedniego agenta
5. Zdefiniuj interfejsy między podzadaniami (API contracts, shared types)
6. Ustal kolejność wykonania z uwzględnieniem zależności
7. Zaplanuj punkty synchronizacji
8. Przedstaw plan użytkownikowi do akceptacji

## Dekompozycja
- Identyfikuj natural boundaries: frontend/backend, read/write, sync/async
- Każde podzadanie powinno być testowalne niezależnie
- Minimalizuj coupling między podzadaniami
- Definiuj jasne acceptance criteria per podzadanie
