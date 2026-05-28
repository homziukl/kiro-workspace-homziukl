---
inclusion: manual
description: "Naprawa błędów budowania: error log, root cause, weryfikacja"
---

# Build Fix — workflow naprawy błędów budowania

## Proces

### 1. Przeczytaj CAŁY error log
- Nie tylko ostatnią linię — szukaj pierwszego błędu
- Często prawdziwy problem jest wyżej w logu
- Szukaj: `error`, `failed`, `cannot find`, `missing`

### 2. Zidentyfikuj root cause
- Dependency conflict — sprzeczne wersje pakietów
- Syntax error — literówka, brakujący nawias/średnik
- Missing config — brak pliku konfiguracyjnego lub zmiennej środowiskowej
- Type error — niezgodność typów (TypeScript, Java, Go)
- Import error — nieprawidłowa ścieżka, brakujący moduł

### 3. Napraw inkrementalnie
- Jeden fix na raz — nie naprawiaj wszystkiego naraz
- Po każdym fix: uruchom build ponownie
- Jeśli fix nie pomógł — cofnij i spróbuj inaczej

### 4. Weryfikacja
- Build przechodzi bez błędów
- Testy przechodzą
- Aplikacja działa poprawnie (smoke test)

### 5. Regression check
- Czy fix nie zepsuł czegoś innego?
- Uruchom pełny test suite
- Sprawdź inne środowiska (dev, staging)

## Typowe problemy i rozwiązania

### Missing dependencies
- `npm install` / `pip install -r requirements.txt` / `go mod tidy`
- Sprawdź lockfile — czy jest aktualny

### Version conflicts
- Sprawdź `package-lock.json` / `go.sum` / `poetry.lock`
- Pinuj wersje — unikaj `^` i `~` w produkcji
- `npm ls <package>` — sprawdź drzewo zależności

### TypeScript errors
- `tsc --noEmit` — szybkie sprawdzenie typów
- Sprawdź `tsconfig.json` — strict mode, paths, baseUrl

### Import errors
- Sprawdź ścieżki — relatywne vs absolutne
- Sprawdź aliasy w tsconfig/webpack/vite
- Sprawdź barrel exports (`index.ts`) — circular dependencies
