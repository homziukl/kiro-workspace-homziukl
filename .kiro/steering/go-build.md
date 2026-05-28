---
inclusion: manual
description: "Go build fix: module resolution, dependency conflicts, CGO"
---

# Go Build — naprawa błędów budowania Go

## Workflow
1. Przeczytaj komunikat błędu — Go errors są zazwyczaj jasne
2. Sprawdź `go mod tidy` — czy zależności są aktualne?
3. Sprawdź `go vet ./...` — czy nie ma podejrzanych konstrukcji?
4. Jeśli dependency conflict: `go mod graph` aby zobaczyć drzewo zależności
5. Jeśli CGO issue: sprawdź czy wymagane biblioteki C są zainstalowane
6. Jeśli cross-compilation: ustaw `GOOS` i `GOARCH`
7. Po naprawie: `go build ./...` i `go test ./...`

## Częste problemy
- `cannot find module` → `go mod tidy`
- `ambiguous import` → explicit module path w `go.mod`
- `cgo: C compiler not found` → zainstaluj gcc/clang
- `undefined: xxx` → sprawdź build tags i GOOS/GOARCH
