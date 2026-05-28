---
inclusion: auto
description: "Go idiomy, error handling, concurrency, project layout, testing"
globs:
  - "**/*.go"
  - "**/go.mod"
---

# Go Patterns — idiomy i best practices

## Struktura projektu Go
```
projekt/
├── cmd/                    # Entry points (main packages)
│   └── server/
│       └── main.go
├── internal/               # Private packages (nie importowalne z zewnątrz)
│   ├── handler/
│   ├── service/
│   ├── repository/
│   └── model/
├── pkg/                    # Public packages (importowalne)
├── api/                    # OpenAPI/Swagger specs, protobuf
├── configs/
├── go.mod
├── go.sum
└── Makefile
```

## Error Handling
- Zawsze sprawdzaj błędy: `if err != nil { return fmt.Errorf("context: %w", err) }`
- Wrap errors z kontekstem: `fmt.Errorf("failed to create user: %w", err)`
- Używaj `errors.Is()` i `errors.As()` do sprawdzania typów błędów
- Custom error types dla domain-specific errors
- Sentinel errors (`var ErrNotFound = errors.New("not found")`) dla znanych przypadków
- Nigdy nie ignoruj błędów: `_ = doSomething()` jest anty-wzorcem

## Concurrency (goroutines i channels)
- Goroutines są tanie — używaj ich swobodnie, ale kontroluj lifecycle
- `sync.WaitGroup` do czekania na grupę goroutines
- `context.Context` do cancelacji i timeoutów — przekazuj jako pierwszy argument
- Channels do komunikacji między goroutines — preferuj nad shared memory
- `select` do multiplexowania channels
- `sync.Mutex` / `sync.RWMutex` gdy channels są overkill
- Unikaj goroutine leaks — zawsze zapewnij że goroutine się zakończy

## Interface Design
- Małe interfejsy (1-3 metody) — `io.Reader`, `io.Writer` jako wzorzec
- Definiuj interfejsy po stronie konsumenta, nie producenta
- Accept interfaces, return structs
- Composition over inheritance — embedding interfejsów

## Testing
- Table-driven tests — standardowy wzorzec w Go
- `testing.T` dla unit testów, `testing.B` dla benchmarków
- `testify/assert` i `testify/require` dla czytelnych asercji
- `httptest.NewServer()` dla testowania HTTP handlers
- `-race` flag do wykrywania race conditions
- `go test -cover` dla coverage

## Linting
- `golangci-lint` — agregator linterów (staticcheck, errcheck, gosec, govet)
- `go vet` — wbudowany, wykrywa podejrzane konstrukcje
- `gofmt` / `goimports` — formatowanie kodu (obowiązkowe)
