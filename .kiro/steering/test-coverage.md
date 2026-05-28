---
inclusion: manual
description: "Analiza pokrycia testami: coverage report, brakujące testy"
---

# Test Coverage — analiza pokrycia testami

## Proces

### 1. Uruchom testy z coverage
- TypeScript/JavaScript: `npx vitest --run --coverage` lub `npx jest --coverage`
- Python: `pytest --cov=src --cov-report=html`
- Go: `go test -coverprofile=coverage.out ./... && go tool cover -html=coverage.out`

### 2. Zidentyfikuj niepokryte ścieżki
- Przeanalizuj raport coverage (HTML jest najczytelniejszy)
- Szukaj: uncovered branches, uncovered lines, uncovered functions
- Zwróć uwagę na: error paths, edge cases, conditional logic

### 3. Priorytetyzuj brakujące testy
Kolejność ważności:
1. **Logika biznesowa** — core domain, obliczenia, reguły walidacji
2. **Error handling** — ścieżki błędów, edge cases, boundary values
3. **Integracje** — API calls, database queries, external services
4. **Utility functions** — helpers, formatters, parsers
5. **UI components** — rendering, user interactions

### 4. Zaproponuj brakujące testy
Dla każdej niepokrytej ścieżki:
- Opis testu (co testujemy)
- Input i oczekiwany output
- Typ testu: unit / integration / E2E

### 5. Cel coverage
- **80%+ branch coverage** dla logiki biznesowej
- **60%+ line coverage** dla całego projektu
- 100% coverage NIE jest celem — testuj to co ma sens

### 6. Raport metryki
```
Lines:      XX% (covered/total)
Branches:   XX% (covered/total)
Functions:  XX% (covered/total)
Statements: XX% (covered/total)
```
