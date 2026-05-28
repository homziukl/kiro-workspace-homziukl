---
inclusion: auto
description: "Go error wrapping, interface compliance, table-driven tests, linting"
globs:
  - "**/*.go"
  - "**/go.mod"
  - "**/go.sum"
---

# Go Rules — reguły specyficzne dla Go

## Error Wrapping
- Zawsze wrap errors z kontekstem: `fmt.Errorf("failed to fetch user %d: %w", id, err)`
- `errors.Is()` do porównywania z sentinel errors
- `errors.As()` do wyciągania custom error types
- Nigdy nie ignoruj błędów: `_ = fn()` jest anty-wzorcem

## Interface Compliance
- Małe interfejsy (1-3 metody)
- Compile-time check: `var _ Interface = (*Struct)(nil)`
- Accept interfaces, return structs
- Definiuj interfejsy po stronie konsumenta

## Testing
- Table-driven tests — standardowy wzorzec
- `t.Run()` dla subtestów
- `t.Parallel()` dla równoległych testów
- `-race` flag: `go test -race ./...`
- `testify/assert` dla czytelnych asercji

## Linting
- `golangci-lint run` — agregator linterów
- `.golangci.yml` dla konfiguracji
- Minimum: staticcheck, errcheck, gosec, govet
- `go vet ./...` — wbudowany

## Module Management
- `go mod tidy` — usuń nieużywane zależności
- `go mod verify` — weryfikuj integralność
- Pinuj wersje w `go.mod`
- `go mod vendor` dla reproducible builds (opcjonalne)
