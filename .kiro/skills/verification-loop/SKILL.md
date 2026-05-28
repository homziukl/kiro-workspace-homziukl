---
name: "Verification Loop"
version: "1.0.0"
description: "Test execution, lint, type check, security scan, build verification, regression detection"
tags:
  - verification
  - testing
  - linting
  - type-checking
  - ci
---

# Verification Loop

## Kiedy używać
Po każdej znaczącej zmianie w kodzie. Aktywuj ten skill gdy:
- Zakończyłeś implementację nowej funkcjonalności
- Naprawiłeś buga i chcesz zweryfikować fix
- Refaktoryzujesz kod i chcesz upewnić się że nic nie zepsułeś
- Przygotowujesz kod do code review lub merge
- Chcesz uruchomić pełny pipeline weryfikacji

## Instrukcje
1. **Unit tests**: uruchom testy jednostkowe (`npm test`, `pytest`, `go test ./...`)
2. **Linting**: sprawdź styl kodu (`eslint`, `ruff`, `golangci-lint`)
3. **Type checking**: weryfikuj typy (`tsc --noEmit`, `mypy`, `go vet`)
4. **Security scan**: sprawdź brak hardcoded secrets, dependency vulnerabilities
5. **Build verification**: upewnij się że projekt się kompiluje (`npm run build`, `go build`)
6. **Regression detection**: porównaj wyniki z poprzednim uruchomieniem — czy coś się zepsuło?
7. **Report**: podsumuj wyniki — ile testów passed/failed, ile warnings, ile errors
8. **Fix or escalate**: napraw proste problemy, eskaluj złożone do użytkownika

## Przykłady

```bash
# Full verification loop — TypeScript project
npm run lint          # ESLint
npm run typecheck     # tsc --noEmit
npm run test          # vitest --run
npm run build         # production build
npm audit             # dependency vulnerabilities
```

```bash
# Full verification loop — Python project
ruff check .          # linting
mypy src/             # type checking
pytest                # unit + integration tests
bandit -r src/        # security scan
pip-audit             # dependency vulnerabilities
```

```bash
# Full verification loop — Go project
golangci-lint run     # linting (includes vet, staticcheck)
go test ./...         # all tests
go test -race ./...   # race condition detection
go build ./...        # build verification
```

```markdown
# Verification report format
## Verification Loop Results — 2024-12-15
- ✅ Lint: 0 errors, 2 warnings (unused import in utils.ts)
- ✅ Types: no errors
- ✅ Tests: 47/47 passed (coverage: 82%)
- ✅ Build: success (2.3s)
- ⚠️ Security: 1 low severity in lodash (update recommended)
- **Status: PASS** (1 non-blocking warning)
```

## Anty-wzorce
- Pomijanie kroków weryfikacji ("testy przejdą, nie muszę uruchamiać")
- Uruchamianie tylko testów bez lintingu i type checking
- Ignorowanie warnings ("to tylko warning, nie error")
- Brak security scan przy zmianach w dependencies
- Ręczne testowanie zamiast automatycznego pipeline
- Brak raportu z wynikami (nie wiadomo co zostało sprawdzone)
