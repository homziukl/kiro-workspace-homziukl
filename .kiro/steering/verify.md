---
inclusion: manual
description: "Verification loop: testy, linting, typy, bezpieczeństwo"
---

# Verify — verification loop

## Pipeline weryfikacji

Uruchom poniższe kroki w kolejności. Zatrzymaj się przy pierwszym błędzie i napraw go.

### 1. Testy
- `npm test` / `pytest` / `go test ./...`
- Sprawdź czy wszystkie testy przechodzą
- Jeśli test failuje — napraw KOD, nie test (chyba że test jest błędny)

### 2. Linting
- `npx eslint .` / `ruff check .` / `golangci-lint run`
- Napraw wszystkie errors (warnings opcjonalnie)
- Auto-fix gdzie możliwe: `eslint --fix` / `ruff check --fix`

### 3. Type checking
- `npx tsc --noEmit` / `mypy .` / `go vet ./...`
- Napraw wszystkie błędy typów
- Nie używaj `any` / `# type: ignore` jako obejścia

### 4. Security scan
- Sprawdź brak hardcoded secrets (API keys, passwords, tokens)
- Sprawdź brak `console.log` z wrażliwymi danymi
- Sprawdź walidację inputu na granicach systemu
- `npm audit` / `pip-audit` / `govulncheck`

### 5. Build
- `npm run build` / `go build ./...` / `python -m py_compile`
- Sprawdź czy build przechodzi bez błędów
- Sprawdź rozmiar bundle (jeśli frontend)

### 6. Raport
Podsumuj wyniki:
- ✅ Testy: X/Y passed
- ✅/❌ Linting: X errors, Y warnings
- ✅/❌ Types: X errors
- ✅/❌ Security: X issues found
- ✅/❌ Build: success/failure
