---
name: "Golang Patterns"
version: "1.0.0"
description: "Go idioms, error handling, project layout, interface design, dependency injection"
tags:
  - golang
  - go
  - error-handling
  - concurrency
  - interfaces
---

# Golang Patterns

## Kiedy używać
Przy pracy z kodem Go. Aktywuj ten skill gdy:
- Piszesz nowy kod w Go
- Projektujesz strukturę projektu Go
- Implementujesz error handling, concurrency, interfejsy
- Robisz code review kodu Go
- Refaktoryzujesz istniejący kod Go

## Instrukcje
1. **Project layout**: `cmd/` (entrypoints), `internal/` (private packages), `pkg/` (public packages)
2. **Error handling**: zawsze sprawdzaj errors, wrap z kontekstem (`fmt.Errorf("fetch user: %w", err)`)
3. **Interfaces**: małe interfejsy (1-3 metody), definiuj w pakiecie konsumenta, nie producenta
4. **Concurrency**: goroutines + channels, `sync.WaitGroup` dla fan-out, `context.Context` dla cancellation
5. **Naming**: krótkie nazwy w małym scope (`r` dla reader), opisowe w dużym scope (`userRepository`)
6. **Error types**: `errors.Is()` / `errors.As()` do sprawdzania typów błędów, custom error types
7. **Dependency injection**: interfejsy jako parametry konstruktora, nie globalne zmienne
8. **Zero values**: wykorzystuj zero values (empty string, 0, nil, false) — nie inicjalizuj niepotrzebnie
9. **Defer**: `defer` dla cleanup (close files, unlock mutexes), pamiętaj o kolejności (LIFO)
10. **Linting**: `golangci-lint run` z konfiguracją `.golangci.yml`

## Przykłady

```go
// Error handling with wrapping
func GetUser(ctx context.Context, id string) (*User, error) {
    user, err := db.FindUser(ctx, id)
    if err != nil {
        return nil, fmt.Errorf("get user %s: %w", id, err)
    }
    if user == nil {
        return nil, ErrUserNotFound
    }
    return user, nil
}

// Check error type
if errors.Is(err, ErrUserNotFound) {
    http.Error(w, "User not found", http.StatusNotFound)
    return
}
```

```go
// Small interface, defined by consumer
type UserFinder interface {
    FindByID(ctx context.Context, id string) (*User, error)
}

// Constructor with dependency injection
func NewUserService(finder UserFinder, logger *slog.Logger) *UserService {
    return &UserService{finder: finder, logger: logger}
}
```

```go
// Concurrency with WaitGroup and channels
func FetchAll(ctx context.Context, urls []string) []Result {
    results := make(chan Result, len(urls))
    var wg sync.WaitGroup
    for _, url := range urls {
        wg.Add(1)
        go func(u string) {
            defer wg.Done()
            results <- fetch(ctx, u)
        }(url)
    }
    go func() { wg.Wait(); close(results) }()

    var out []Result
    for r := range results {
        out = append(out, r)
    }
    return out
}
```

## Anty-wzorce
- Ignorowanie errors (`_ = doSomething()`) — zawsze sprawdzaj
- Duże interfejsy (>5 metod) — rozbij na mniejsze
- Globalne zmienne zamiast dependency injection
- Naked goroutines bez recovery (panic = crash)
- `init()` z side effects (trudne do testowania)
- Nadużywanie `interface{}` / `any` (utrata type safety)
- Brak `context.Context` w funkcjach I/O
- Error strings zaczynające się wielką literą lub kończące kropką
