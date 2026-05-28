---
name: "Kotlin Patterns"
version: "1.0.0"
description: "Coroutines, sealed classes, data classes, extension functions, and Kotlin Multiplatform patterns"
tags:
  - kotlin
  - coroutines
  - kmp
  - sealed-classes
  - android
---

# Kotlin Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz lub przeglądasz kod Kotlin (`.kt`, `.kts`)
- Implementujesz coroutines i structured concurrency
- Projektujesz domain models z sealed classes / data classes
- Tworzysz extension functions i DSL
- Pracujesz z Kotlin Multiplatform (KMP)
- Konfigurujesz Gradle build scripts (`.kts`)

## Instrukcje

### Coroutines i Structured Concurrency
1. `suspend fun` dla asynchronicznych operacji — nie blokuj wątku
2. `CoroutineScope` definiuje lifecycle — `viewModelScope`, `lifecycleScope`, custom scope
3. `launch` dla fire-and-forget, `async/await` dla concurrent results
4. `withContext(Dispatchers.IO)` dla I/O, `Dispatchers.Default` dla CPU, `Dispatchers.Main` dla UI
5. Structured concurrency: child coroutines cancelowane gdy parent jest cancelled
6. `Flow<T>` dla reactive streams — cold by default, `StateFlow`/`SharedFlow` dla hot streams
7. Exception handling: `CoroutineExceptionHandler`, `supervisorScope` dla izolacji failures
8. `Channel` dla communication między coroutines — preferuj `Flow` gdy możliwe

### Sealed Classes i Hierarchie
1. `sealed class` / `sealed interface` — ograniczona hierarchia, exhaustive `when`
2. Modeluj stany: `sealed class UiState { data class Success(...), data class Error(...), object Loading }`
3. `when` expression z sealed class nie wymaga `else` — kompilator sprawdza exhaustiveness
4. Sealed interfaces pozwalają na multi-inheritance w hierarchii
5. Nested sealed classes dla złożonych state machines

### Data Classes
1. `data class` automatycznie generuje: `equals()`, `hashCode()`, `toString()`, `copy()`, `componentN()`
2. Używaj dla value objects, DTOs, event payloads
3. Properties w primary constructor — dodatkowe properties w body nie wchodzą do generated methods
4. `copy()` z named arguments dla immutable updates: `user.copy(name = "New")`
5. Destructuring: `val (name, age) = user`

### Extension Functions
1. Dodają metody do istniejących typów bez dziedziczenia
2. Scope functions: `let`, `run`, `with`, `apply`, `also` — każda ma swój use case
3. `let` z `?.let {}` dla null-safe operations
4. `apply` dla object configuration: `StringBuilder().apply { append("a"); append("b") }`
5. Twórz domain-specific extensions: `fun String.toEmail(): Email`
6. Unikaj extension functions które modyfikują global state

### Kotlin Multiplatform (KMP)
1. `commonMain` dla shared code, `androidMain`/`iosMain`/`jvmMain` dla platform-specific
2. `expect`/`actual` declarations dla platform abstractions
3. Ktor dla networking, SQLDelight dla database, Koin/Kodein dla DI
4. Kotlin/Native memory model: new memory manager (default od 1.7.20) — no freezing needed
5. Compose Multiplatform dla shared UI (Android, iOS, Desktop, Web)

### Null Safety
1. `T?` dla nullable, `T` dla non-null — kompilator wymusza
2. Safe call `?.`, Elvis `?:`, not-null assertion `!!` (unikaj w production)
3. `requireNotNull()` / `checkNotNull()` z meaningful message
4. Platform types (`T!`) z Java interop — traktuj jako nullable

## Przykłady

### Coroutines z Flow
```kotlin
class UserRepository(private val api: UserApi, private val db: UserDao) {
    fun getUsers(): Flow<List<User>> = flow {
        // Emit cached data first
        emit(db.getAllUsers())
        // Then fetch fresh data
        val fresh = api.fetchUsers()
        db.insertAll(fresh)
        emit(fresh)
    }.flowOn(Dispatchers.IO)
        .catch { e -> emit(db.getAllUsers()) } // fallback to cache
}
```

### Sealed class state machine
```kotlin
sealed interface NetworkResult<out T> {
    data class Success<T>(val data: T) : NetworkResult<T>
    data class Error(val code: Int, val message: String) : NetworkResult<Nothing>
    data object Loading : NetworkResult<Nothing>
}

fun <T> NetworkResult<T>.getOrNull(): T? = when (this) {
    is NetworkResult.Success -> data
    is NetworkResult.Error -> null
    NetworkResult.Loading -> null
}
```

### Extension function DSL
```kotlin
class HtmlBuilder {
    private val elements = mutableListOf<String>()
    fun div(block: HtmlBuilder.() -> Unit) { /* ... */ }
    fun p(text: String) { elements.add("<p>$text</p>") }
}

fun html(block: HtmlBuilder.() -> Unit): String =
    HtmlBuilder().apply(block).build()

// Usage
val page = html {
    div {
        p("Hello, Kotlin DSL!")
    }
}
```

## Anty-wzorce

1. **`GlobalScope.launch`**: brak structured concurrency, memory leaks — fix: użyj scoped coroutine (viewModelScope, custom scope)
2. **`!!` operator w production**: crash zamiast graceful handling — fix: `?.let {}`, `?:`, `requireNotNull()`
3. **Mutable data classes**: `data class User(var name: String)` — fix: `val` properties, `copy()` dla updates
4. **God sealed class**: 20+ wariantów w jednej sealed class — fix: decompose na mniejsze hierarchie
5. **Extension function abuse**: extension functions z side effects lub na generic types — fix: ogranicz scope, preferuj member functions dla core behavior
6. **Blocking w coroutine**: `Thread.sleep()`, blocking I/O bez `withContext(Dispatchers.IO)` — fix: zawsze switch dispatcher dla blocking ops
7. **Ignoring cancellation**: nie sprawdzanie `isActive` w long-running loops — fix: `ensureActive()`, `yield()`
8. **Java-style Kotlin**: getters/setters, static utils, null checks zamiast idiomatic Kotlin — fix: properties, extension functions, null safety operators
