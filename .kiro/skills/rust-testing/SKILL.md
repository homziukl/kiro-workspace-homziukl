---
name: "Rust Testing"
version: "1.0.0"
description: "Unit tests, integration tests, property-based testing with proptest, fuzzing, and benchmarks in Rust"
tags:
  - rust
  - testing
  - proptest
  - fuzzing
  - benchmarks
---

# Rust Testing

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz testy dla kodu Rust
- Konfigurujesz test infrastructure (unit, integration, E2E)
- Implementujesz property-based testing z proptest
- Ustawiasz fuzzing z cargo-fuzz / AFL
- Tworzysz benchmarki z criterion
- Robisz code review testów Rust

## Instrukcje

### Unit Tests
1. Testy w tym samym pliku co kod, w module `#[cfg(test)] mod tests`
2. `#[test]` attribute na każdej test function
3. `assert!`, `assert_eq!`, `assert_ne!` — z custom messages: `assert_eq!(a, b, "expected {a} == {b}")`
4. `#[should_panic(expected = "message")]` dla testów które powinny panikować
5. `Result<(), Error>` jako return type testu — pozwala na `?` operator w testach
6. `#[ignore]` dla slow tests — uruchamiaj z `cargo test -- --ignored`
7. Test helpers: private functions w `mod tests`, shared fixtures w osobnym module

### Integration Tests
1. Pliki w `tests/` directory — każdy plik to osobny crate
2. `tests/common/mod.rs` dla shared helpers (nie `tests/common.rs` — to byłby osobny test)
3. Integration tests widzą tylko public API crate'a
4. `#[test]` attribute jak w unit tests
5. Organizuj w subdirectories: `tests/api/`, `tests/db/` z `mod.rs`

### Property-Based Testing (proptest)
1. Dodaj `proptest` do `[dev-dependencies]` w Cargo.toml
2. `proptest!` macro generuje random inputs i sprawdza invarianty
3. Strategie: `any::<T>()`, `0..100i32`, `"[a-z]{1,10}"`, `prop::collection::vec()`
4. Custom strategies z `prop_compose!` dla złożonych typów
5. Shrinking: proptest automatycznie minimalizuje failing input
6. `ProptestConfig::with_cases(1000)` dla więcej iteracji
7. Seed persistence: `.proptest-regressions/` — commituj do git

### Fuzzing
1. `cargo-fuzz` (libFuzzer backend): `cargo fuzz init`, `cargo fuzz add target_name`
2. Fuzz target w `fuzz/fuzz_targets/target_name.rs`
3. `fuzz_target!(|data: &[u8]| { ... })` — parser, deserializer, codec
4. Structured fuzzing z `arbitrary` crate: `fuzz_target!(|input: MyStruct| { ... })`
5. Corpus: `fuzz/corpus/target_name/` — seed inputs dla lepszego coverage
6. Run: `cargo fuzz run target_name -- -max_total_time=300`
7. AFL alternative: `cargo-afl` dla AFL++ backend

### Benchmarks (criterion)
1. Dodaj `criterion` do `[dev-dependencies]`, skonfiguruj `[[bench]]` w Cargo.toml
2. `criterion_group!` i `criterion_main!` macros
3. `b.iter(|| function_under_test())` — criterion mierzy czas automatycznie
4. `black_box()` zapobiega optymalizacji away benchmarked code
5. Parametryczne benchmarki: `BenchmarkGroup` z `bench_with_input()`
6. HTML reports w `target/criterion/` — porównanie z poprzednim run
7. CI integration: `cargo bench -- --output-format bencher` dla machine-readable output

### Test Organization
1. `cargo test` uruchamia unit + integration tests
2. `cargo test --lib` — tylko unit tests
3. `cargo test --test integration_name` — konkretny integration test
4. `cargo test -- --test-threads=1` — sequential execution (dla testów z shared state)
5. Feature flags: `#[cfg(feature = "test-utils")]` dla test helpers w library
6. Test fixtures: `tempfile` crate dla temporary files/dirs, `mockall` dla mocks

## Przykłady

### Unit test z Result
```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parse_valid_config() -> Result<(), ConfigError> {
        let input = r#"{"port": 8080, "host": "localhost"}"#;
        let config = Config::parse(input)?;
        assert_eq!(config.port, 8080);
        assert_eq!(config.host, "localhost");
        Ok(())
    }

    #[test]
    fn parse_invalid_json_returns_error() {
        let result = Config::parse("not json");
        assert!(result.is_err());
        assert!(matches!(result, Err(ConfigError::ParseError(_))));
    }
}
```

### Property-based test
```rust
use proptest::prelude::*;

proptest! {
    #[test]
    fn roundtrip_serialization(value in any::<MyStruct>()) {
        let bytes = value.serialize();
        let decoded = MyStruct::deserialize(&bytes).unwrap();
        prop_assert_eq!(value, decoded);
    }

    #[test]
    fn sort_is_idempotent(mut vec in prop::collection::vec(any::<i32>(), 0..100)) {
        vec.sort();
        let sorted = vec.clone();
        vec.sort();
        prop_assert_eq!(vec, sorted);
    }
}
```

### Criterion benchmark
```rust
use criterion::{black_box, criterion_group, criterion_main, Criterion};

fn bench_parser(c: &mut Criterion) {
    let input = include_str!("../testdata/large.json");
    c.bench_function("parse_large_json", |b| {
        b.iter(|| parse(black_box(input)))
    });
}

criterion_group!(benches, bench_parser);
criterion_main!(benches);
```

## Anty-wzorce

1. **Brak testów dla error paths**: testowanie tylko happy path — fix: testuj każdy wariant Error enum
2. **Hardcoded test data**: magic numbers bez kontekstu — fix: named constants, builder pattern dla test data
3. **Test coupling**: testy zależne od kolejności wykonania — fix: każdy test niezależny, own setup/teardown
4. **Mockowanie wszystkiego**: mockall na każdym trait — fix: preferuj real implementations, mock tylko external I/O
5. **Ignorowanie proptest regressions**: nie commitowanie `.proptest-regressions/` — fix: dodaj do git
6. **Benchmarki bez baseline**: brak porównania z poprzednim wynikiem — fix: criterion automatycznie porównuje
7. **`#[ignore]` bez powodu**: zakomentowane/ignorowane testy — fix: napraw lub usuń, nigdy nie zostawiaj martwych testów
8. **Testowanie private internals**: testy zależne od implementacji — fix: testuj public API, refactor-proof tests
