---
name: "Golang Testing"
version: "1.0.0"
description: "Table-driven tests, benchmarks, fuzzing, testify, httptest, race detection"
tags:
  - golang
  - testing
  - benchmarks
  - fuzzing
  - table-driven
---

# Golang Testing

## Kiedy używać
Przy pisaniu testów w Go. Aktywuj ten skill gdy:
- Piszesz testy jednostkowe lub integracyjne w Go
- Implementujesz table-driven tests
- Konfigurujesz benchmarki wydajności
- Używasz fuzzing do odkrywania edge cases
- Testujesz HTTP handlers z httptest

## Instrukcje
1. **Table-driven tests**: definiuj test cases jako slice of structs, iteruj z `t.Run()`
2. **Subtests**: `t.Run("case name", func(t *testing.T) {...})` dla czytelnych nazw
3. **Testify**: `assert` (kontynuuj po failure) vs `require` (stop po failure)
4. **httptest**: `httptest.NewServer()` dla integration tests, `httptest.NewRecorder()` dla unit tests
5. **Benchmarks**: `func BenchmarkXxx(b *testing.B)` z `b.N` iteracjami
6. **Fuzzing**: `func FuzzXxx(f *testing.F)` z seed corpus i `f.Fuzz()`
7. **Race detection**: `go test -race ./...` — uruchamiaj w CI
8. **Test helpers**: `t.Helper()` w helper functions dla lepszych stack traces
9. **Mocking**: interfejsy + ręczne mocki lub `gomock` / `mockery`
10. **Coverage**: `go test -coverprofile=coverage.out ./...` → `go tool cover -html=coverage.out`

## Przykłady

```go
// Table-driven test
func TestCalculateDiscount(t *testing.T) {
    tests := []struct {
        name     string
        user     User
        expected float64
    }{
        {"premium 3 years", User{Premium: true, Years: 3}, 15.0},
        {"premium 1 year", User{Premium: true, Years: 1}, 5.0},
        {"non-premium", User{Premium: false, Years: 5}, 0.0},
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            got := CalculateDiscount(tt.user)
            assert.Equal(t, tt.expected, got)
        })
    }
}
```

```go
// HTTP handler test with httptest
func TestGetUserHandler(t *testing.T) {
    req := httptest.NewRequest("GET", "/users/123", nil)
    w := httptest.NewRecorder()

    handler := NewUserHandler(mockUserService)
    handler.GetUser(w, req)

    assert.Equal(t, http.StatusOK, w.Code)
    var user User
    require.NoError(t, json.NewDecoder(w.Body).Decode(&user))
    assert.Equal(t, "123", user.ID)
}
```

```go
// Fuzz test
func FuzzParseConfig(f *testing.F) {
    f.Add(`{"key": "value"}`)
    f.Add(`{}`)
    f.Add(``)
    f.Fuzz(func(t *testing.T, input string) {
        _, err := ParseConfig(input)
        if err == nil {
            // If parsing succeeds, result should be valid
        }
        // Should never panic
    })
}
```

## Anty-wzorce
- Testy bez `t.Run()` (trudne do identyfikacji który case failuje)
- Brak `-race` flag w CI (race conditions niewykryte)
- Mockowanie wszystkiego (testy nie testują prawdziwego zachowania)
- Testy zależne od kolejności wykonania
- Brak `t.Helper()` w helper functions (złe stack traces)
- Benchmarki bez `b.ResetTimer()` po setup
- Testy z hardcoded paths lub portami (fail na innej maszynie)
