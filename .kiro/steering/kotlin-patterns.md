---
inclusion: auto
description: "Kotlin idioms, coroutines, sealed classes, data classes, extension functions, KMP"
globs: "*.kt, *.kts"
---

# Kotlin Patterns — Auto-loaded Steering

Automatycznie ładowany przy edycji plików `*.kt` i `*.kts`.

## Kluczowe zasady
- Coroutines: structured concurrency, `viewModelScope`/`lifecycleScope`, nigdy `GlobalScope`
- Null safety: `T?` z safe calls `?.`, Elvis `?:`, unikaj `!!` w production
- Sealed classes: exhaustive `when`, modeluj stany i wyniki operacji
- Data classes: `val` properties, `copy()` dla immutable updates
- Extension functions: domain-specific, bez side effects, ograniczony scope
- KMP: `commonMain` dla shared, `expect`/`actual` dla platform-specific

## Powiązane skills
- `kotlin-patterns` — pełna dokumentacja wzorców Kotlin

## Checklist przed commit
1. `ktlint` — formatowanie i linting
2. `./gradlew test` — testy
3. `./gradlew detekt` — static analysis
