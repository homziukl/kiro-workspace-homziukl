---
name: "Rust Patterns"
version: "1.0.0"
description: "Ownership, borrowing, lifetimes, Result/Option, async/Tokio, and macro patterns in Rust"
tags:
  - rust
  - ownership
  - lifetimes
  - async
  - tokio
  - macros
---

# Rust Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz lub przeglądasz kod Rust (`.rs` files, `Cargo.toml`)
- Projektujesz API z ownership/borrowing semantics
- Implementujesz async code z Tokio runtime
- Tworzysz lub modyfikujesz makra (declarative lub procedural)
- Obsługujesz błędy z Result/Option
- Optymalizujesz performance z zero-cost abstractions

## Instrukcje

### Ownership i Borrowing
1. Każda wartość ma dokładnie jednego ownera — gdy owner wychodzi z scope, wartość jest dropowana
2. Preferuj borrowing (`&T`, `&mut T`) nad przenoszeniem ownership gdy to możliwe
3. Unikaj niepotrzebnych `.clone()` — to sygnał że ownership model wymaga przemyślenia
4. Używaj `Cow<'_, T>` gdy funkcja czasem potrzebuje owned value, a czasem borrowed
5. Dla shared ownership: `Rc<T>` (single-thread) lub `Arc<T>` (multi-thread)
6. Interior mutability: `Cell<T>` (Copy types), `RefCell<T>` (runtime borrow check), `Mutex<T>` (threads)

### Lifetimes
1. Kompilator inferuje lifetimes w większości przypadków — dodawaj adnotacje tylko gdy wymagane
2. Lifetime elision rules: single input → output gets same lifetime; `&self` → output gets self's lifetime
3. `'static` oznacza "żyje do końca programu" — nie nadużywaj, preferuj bounded lifetimes
4. Lifetime bounds na generics: `T: 'a` oznacza "T żyje co najmniej tak długo jak 'a"
5. Unikaj self-referential structs — użyj indeksów, `Pin`, lub crate jak `ouroboros`

### Error Handling (Result/Option)
1. Używaj `Result<T, E>` dla operacji które mogą się nie powieść — nigdy `panic!` w library code
2. `?` operator do propagacji błędów — czytelniejszy niż match/unwrap
3. `thiserror` dla library errors (derive Error), `anyhow` dla application errors (context chaining)
4. Nigdy `unwrap()` w production code — użyj `expect("reason")` tylko gdy failure = bug
5. Konwertuj między typami błędów z `From` trait lub `map_err()`
6. `Option<T>` dla wartości które mogą nie istnieć — `None` to nie error, to brak wartości

### Async/Tokio
1. `async fn` zwraca `impl Future` — nie wykonuje się dopóki nie jest `.await`-owany
2. Tokio runtime: `#[tokio::main]` dla main, `#[tokio::test]` dla testów
3. Nigdy nie blokuj async context — `tokio::task::spawn_blocking()` dla CPU-intensive work
4. `tokio::select!` dla concurrent operations z cancellation
5. `tokio::sync::Mutex` (nie `std::sync::Mutex`) w async context
6. Structured concurrency: `JoinSet` do zarządzania grupą tasków
7. Cancellation safety: upewnij się że `.await` points nie zostawiają stanu w niespójności

### Macros
1. Declarative macros (`macro_rules!`): preferuj dla prostych pattern-matching transformacji
2. Procedural macros: derive, attribute, function-like — dla complex code generation
3. Hygiene: declarative macros są hygienic (nie leakują nazw), proc macros nie
4. Testuj makra z `cargo expand` do inspekcji wygenerowanego kodu
5. Dokumentuj makra z przykładami — ich API jest mniej oczywiste niż funkcji

### Patterns ogólne
1. Newtype pattern: `struct UserId(u64)` — type safety bez runtime cost
2. Builder pattern: dla structs z wieloma opcjonalnymi polami
3. Typestate pattern: encode state machine w type system (compile-time guarantees)
4. Iterator chains: `.iter().filter().map().collect()` — zero-cost, lazy evaluation
5. `impl Trait` w return position dla ukrycia konkretnego typu

## Przykłady

### Ownership i borrowing
```rust
// Good: borrowing instead of cloning
fn process(data: &[u8]) -> Result<Summary, Error> {
    let header = parse_header(data)?;
    Ok(Summary::from(header))
}

// Good: Cow for flexible ownership
fn normalize(input: &str) -> Cow<'_, str> {
    if input.contains(' ') {
        Cow::Owned(input.replace(' ', "_"))
    } else {
        Cow::Borrowed(input)
    }
}
```

### Error handling
```rust
use thiserror::Error;

#[derive(Error, Debug)]
enum AppError {
    #[error("database error: {0}")]
    Database(#[from] sqlx::Error),
    #[error("user {id} not found")]
    UserNotFound { id: u64 },
}

fn find_user(id: u64) -> Result<User, AppError> {
    db.query_user(id)?
        .ok_or(AppError::UserNotFound { id })
}
```

### Async with Tokio
```rust
use tokio::sync::Semaphore;

async fn fetch_all(urls: Vec<String>) -> Vec<Result<Response, Error>> {
    let semaphore = Arc::new(Semaphore::new(10)); // max 10 concurrent
    let mut set = JoinSet::new();
    for url in urls {
        let permit = semaphore.clone().acquire_owned().await.unwrap();
        set.spawn(async move {
            let result = reqwest::get(&url).await;
            drop(permit);
            result
        });
    }
    let mut results = Vec::new();
    while let Some(res) = set.join_next().await {
        results.push(res.unwrap());
    }
    results
}
```

## Anty-wzorce

1. **Nadmiarowe klonowanie**: `.clone()` wszędzie zamiast poprawnego borrowing — fix: przemyśl ownership flow
2. **`unwrap()` w production**: panic zamiast error handling — fix: użyj `?`, `expect()`, lub `unwrap_or_default()`
3. **Blokowanie w async**: `std::thread::sleep()` lub `std::sync::Mutex` w async fn — fix: `tokio::time::sleep()`, `tokio::sync::Mutex`
4. **God structs**: jeden struct z 20+ polami — fix: decompose, builder pattern, newtype
5. **Stringly-typed**: `String` zamiast enum/newtype — fix: `enum Status { Active, Inactive }`, `struct Email(String)`
6. **Ignoring lifetimes**: `'static` wszędzie — fix: proper lifetime annotations, bounded lifetimes
7. **Unsafe bez dokumentacji**: `unsafe {}` bez komentarza dlaczego jest safe — fix: `// SAFETY: ...` comment
8. **Over-engineering z macros**: macro gdzie zwykła funkcja wystarczy — fix: macros tylko gdy generics/traits nie wystarczają
