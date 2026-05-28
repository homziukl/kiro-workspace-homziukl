---
inclusion: auto
description: "Rust idioms, ownership, borrowing, lifetimes, async/Tokio, error handling, macros"
globs: "*.rs, Cargo.toml"
---

# Rust Patterns — Auto-loaded Steering

Automatycznie ładowany przy edycji plików `*.rs` i `Cargo.toml`.

## Kluczowe zasady
- Ownership: każda wartość ma jednego ownera, preferuj borrowing nad cloning
- Error handling: `Result<T, E>` z `?` operator, `thiserror` dla library, `anyhow` dla app
- Async: Tokio runtime, nigdy nie blokuj async context, `spawn_blocking` dla CPU work
- Lifetimes: pozwól kompilatorowi inferować, adnotuj tylko gdy wymagane
- Unsafe: minimalizuj, dokumentuj safety invariants z `// SAFETY:` comment
- Macros: `macro_rules!` dla prostych transformacji, proc macros dla code generation

## Powiązane skills
- `rust-patterns` — pełna dokumentacja wzorców Rust
- `rust-testing` — unit tests, proptest, fuzzing, benchmarks

## Checklist przed commit
1. `cargo fmt` — formatowanie
2. `cargo clippy -- -D warnings` — linting
3. `cargo test` — testy
4. `cargo audit` — security audit dependencies
