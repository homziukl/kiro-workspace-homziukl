---
inclusion: manual
description: "Go TDD: table-driven tests, benchmarks, race detection"
---

# Go Test — Go TDD workflow

## Workflow
1. Napisz table-driven test z test cases
2. Uruchom: `go test -v -race ./...` — test MUSI failować
3. Implementuj minimalny kod
4. Uruchom test — MUSI przejść
5. Refaktoruj zachowując zielone testy
6. Dodaj benchmarki: `func BenchmarkXxx(b *testing.B)`
7. Sprawdź coverage: `go test -cover ./...`
8. Uruchom race detector: `go test -race ./...`

## Edge cases do przetestowania
- nil input, empty slices, zero values
- Context cancellation i timeouts
- Concurrent access (goroutine safety)
- Large data sets (performance)
- Error paths (network failures, DB errors)
