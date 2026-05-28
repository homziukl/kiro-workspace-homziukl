---
name: "Swift Concurrency"
version: "1.0.0"
description: "Swift 6.2 Approachable Concurrency patterns"
tags:
  - swift
  - concurrency
  - async-await
  - actors
  - sendable
---

# Swift Concurrency

## Kiedy używać
Przy implementacji współbieżności w Swift 6.2. Aktywuj gdy:
- Piszesz async/await kod w Swift
- Implementujesz structured concurrency (TaskGroup, async let)
- Projektujesz actors dla thread-safe state
- Rozwiązujesz problemy z Sendable conformance
- Migrujesz z GCD/completion handlers do async/await

## Instrukcje
1. **async/await**: oznacz funkcje `async` gdy wykonują operacje I/O lub czekają na inne async funkcje. Wywołuj z `await`. Nigdy nie blokuj — zawsze `await`
2. **Structured concurrency**: `async let` dla równoległych operacji z automatycznym cancellation. `TaskGroup` gdy liczba zadań jest dynamiczna
3. **Actors**: `actor MyActor { }` — compiler-enforced thread safety. Dostęp do properties i methods wymaga `await`. Używaj dla shared mutable state
4. **@MainActor**: oznacz UI code jako `@MainActor`. SwiftUI Views są automatycznie `@MainActor`. Nie wywołuj heavy computation na MainActor
5. **Sendable**: typy przekazywane między isolation domains muszą być `Sendable`. Value types (struct, enum) są automatycznie Sendable. Reference types wymagają jawnej conformance
6. **Task**: `Task { }` dla unstructured concurrency (fire-and-forget). `Task.detached { }` gdy nie chcesz dziedziczyć actor context. Preferuj structured concurrency
7. **Cancellation**: sprawdzaj `Task.isCancelled` lub `try Task.checkCancellation()` w długich operacjach. Cooperative cancellation — task musi sam sprawdzić
8. **AsyncSequence**: `for await item in stream` — async iteracja. Używaj dla streamów danych (WebSocket, file reading, notifications)
9. **Swift 6.2 defaults**: nowy default isolation `@MainActor` dla typów UI. `nonisolated` explicite gdy potrzebujesz off-main-thread
10. **Error handling**: async functions mogą być `throws`. Używaj `try await`. `TaskGroup` zbiera errory z child tasks

## Przykłady

```swift
// async let — parallel fetching
func loadDashboard() async throws -> Dashboard {
    async let user = fetchUser()
    async let posts = fetchPosts()
    async let notifications = fetchNotifications()

    // All three run in parallel, await all results
    return try await Dashboard(
        user: user,
        posts: posts,
        notifications: notifications
    )
}

// TaskGroup — dynamic number of tasks
func fetchAllImages(urls: [URL]) async throws -> [UIImage] {
    try await withThrowingTaskGroup(of: (Int, UIImage).self) { group in
        for (index, url) in urls.enumerated() {
            group.addTask {
                let (data, _) = try await URLSession.shared.data(from: url)
                guard let image = UIImage(data: data) else {
                    throw ImageError.invalidData
                }
                return (index, image)
            }
        }

        var images = [Int: UIImage]()
        for try await (index, image) in group {
            images[index] = image
        }

        return urls.indices.compactMap { images[$0] }
    }
}

// Actor for thread-safe state
actor CacheManager {
    private var cache: [String: Data] = [:]

    func get(_ key: String) -> Data? {
        cache[key]
    }

    func set(_ key: String, data: Data) {
        cache[key] = data
    }

    func clear() {
        cache.removeAll()
    }
}

// Usage — await required for actor access
let cache = CacheManager()
await cache.set("user", data: userData)
if let cached = await cache.get("user") {
    // Use cached data
}

// AsyncSequence — streaming
func processNotifications() async {
    let center = NotificationCenter.default
    let stream = center.notifications(named: .dataDidChange)

    for await notification in stream {
        guard !Task.isCancelled else { break }
        await handleNotification(notification)
    }
}

// @MainActor for UI updates
@MainActor
class ViewModel: ObservableObject {
    @Published var items: [Item] = []
    @Published var isLoading = false

    func loadItems() async {
        isLoading = true
        defer { isLoading = false }

        do {
            // Fetch runs off main actor automatically
            let fetched = try await api.fetchItems()
            items = fetched // Back on MainActor — safe UI update
        } catch {
            // Handle error
        }
    }
}
```

## Anty-wzorce
- `Task { await something() }` w pętli — tworzy niezarządzane taski. Używaj `TaskGroup`
- Blokowanie z `Thread.sleep` w async context — używaj `Task.sleep(nanoseconds:)` lub `try await Task.sleep(for:)`
- Ignorowanie cancellation — długie operacje bez `Task.checkCancellation()` nie reagują na cancel
- `@Sendable` closure capturing mutable state — data race. Używaj actors lub let bindings
- Heavy computation na `@MainActor` — blokuje UI. Przenieś do `Task.detached` lub nonisolated function
- `DispatchQueue.main.async` w async code — mieszanie GCD z Swift Concurrency. Używaj `@MainActor`
- Nadużywanie `Task.detached` — traci structured concurrency benefits (cancellation, priority inheritance)
