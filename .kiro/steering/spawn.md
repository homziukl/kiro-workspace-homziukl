---
inclusion: manual
description: "Parallel task execution: dispatch, monitor, merge results"
---

# Spawn — parallel task execution

## Workflow
1. Przeanalizuj zadanie i zidentyfikuj niezależne podzadania
2. Dla każdego podzadania:
   - Zdefiniuj jasny scope i expected output
   - Wybierz odpowiedniego agenta
   - Określ timeout
3. Uruchom podzadania równolegle (gdzie to możliwe)
4. Monitoruj postęp
5. Zbierz wyniki i merge
6. Rozwiąż konflikty (jeśli są)

## Kiedy używać parallel execution
- Code review wielu plików jednocześnie
- Security scan + lint + type check równolegle
- Generowanie testów dla wielu modułów
- Multi-language analysis (Go + Python + TS)

## Kiedy NIE używać
- Zadania z zależnościami (A musi być przed B)
- Edycja tego samego pliku przez wielu agentów
- Zadania wymagające kontekstu z poprzedniego kroku
