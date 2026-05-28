---
name: "Swift Actor Persistence"
version: "1.0.0"
description: "Thread-safe Swift data persistence with actors"
tags:
  - swift
  - actors
  - persistence
  - coredata
  - swiftdata
---

# Swift Actor Persistence

## Kiedy używać
Przy implementacji thread-safe persistence w Swift z actors. Aktywuj gdy:
- Budujesz warstwę persistence z actor isolation
- Integrujesz CoreData lub SwiftData z Swift Concurrency
- Implementujesz thread-safe cache lub storage
- Projektujesz repository pattern z actors
- Migrujesz z callback-based persistence do async/await

## Instrukcje
1. **Actor-based repository**: opakowuj dostęp do bazy w `actor`. Wszystkie operacje CRUD przez actor — gwarantuje serial access, brak data races
2. **SwiftData + actors**: `ModelContainer` jest thread-safe. `ModelContext` NIE jest — twórz nowy context per actor lub per task. Używaj `@ModelActor` macro
3. **CoreData + actors**: `NSManagedObjectContext` z `perform { }` lub `performAndWait { }`. Twórz background context: `container.newBackgroundContext()`
4. **@ModelActor macro**: automatycznie tworzy actor z własnym `ModelContext`. Idealny dla background operations (import, sync, batch updates)
5. **Batch operations**: dla dużych importów używaj `@ModelActor` z batch insert. Nie ładuj wszystkich obiektów do pamięci — przetwarzaj w chunks (100-500)
6. **Error handling**: persistence operations mogą failować (disk full, migration error, constraint violation). Zawsze `try/catch` z meaningful error messages
7. **Migration**: SwiftData — `VersionedSchema` + `SchemaMigrationPlan`. CoreData — lightweight migration (automatyczna) lub custom `NSMappingModel`
8. **Observation**: SwiftData `@Query` w SwiftUI automatycznie obserwuje zmiany. Dla actors — używaj `AsyncSequence` lub `Combine` publisher
9. **Testing**: mockuj persistence layer przez protocol. Actor conforming to protocol = testable. In-memory store dla testów: `ModelConfiguration(isStoredInMemoryOnly: true)`
10. **Concurrency safety**: nigdy nie przekazuj `NSManagedObject` lub `PersistentModel` między actors. Przekazuj ID (objectID / persistentModelID) i fetch w docelowym context

## Przykłady

```swift
import SwiftData

// Actor-based repository with SwiftData
@ModelActor
actor TaskRepository {
    func fetchAll() throws -> [TaskItem] {
        let descriptor = FetchDescriptor<TaskItem>(
            sortBy: [SortDescriptor(\.createdAt, order: .reverse)]
        )
        return try modelContext.fetch(descriptor)
    }

    func create(title: String, priority: Priority) throws -> PersistentIdentifier {
        let task = TaskItem(title: title, priority: priority)
        modelContext.insert(task)
        try modelContext.save()
        return task.persistentModelID
    }

    func update(id: PersistentIdentifier, title: String) throws {
        guard let task = modelContext.model(for: id) as? TaskItem else {
            throw RepositoryError.notFound
        }
        task.title = title
        try modelContext.save()
    }

    func delete(id: PersistentIdentifier) throws {
        guard let task = modelContext.model(for: id) as? TaskItem else {
            throw RepositoryError.notFound
        }
        modelContext.delete(task)
        try modelContext.save()
    }

    func batchImport(items: [TaskDTO]) throws {
        for chunk in items.chunked(into: 500) {
            for dto in chunk {
                let task = TaskItem(title: dto.title, priority: dto.priority)
                modelContext.insert(task)
            }
            try modelContext.save()
        }
    }
}

// Protocol for testability
protocol TaskRepositoryProtocol: Actor {
    func fetchAll() throws -> [TaskItem]
    func create(title: String, priority: Priority) throws -> PersistentIdentifier
    func delete(id: PersistentIdentifier) throws
}

extension TaskRepository: TaskRepositoryProtocol {}

// Mock for testing
actor MockTaskRepository: TaskRepositoryProtocol {
    var items: [TaskItem] = []

    func fetchAll() throws -> [TaskItem] {
        items
    }

    func create(title: String, priority: Priority) throws -> PersistentIdentifier {
        // Return mock ID
        fatalError("Use in-memory ModelContainer for integration tests")
    }

    func delete(id: PersistentIdentifier) throws {
        // Mock delete
    }
}

// ViewModel using actor repository
@MainActor
class TaskListViewModel: ObservableObject {
    @Published var tasks: [TaskItem] = []
    @Published var error: String?

    private let repository: TaskRepository

    init(repository: TaskRepository) {
        self.repository = repository
    }

    func loadTasks() async {
        do {
            tasks = try await repository.fetchAll()
        } catch {
            self.error = error.localizedDescription
        }
    }
}
```

## Anty-wzorce
- Przekazywanie `NSManagedObject` między threads/actors — undefined behavior, crash. Przekazuj objectID
- Jeden `ModelContext` współdzielony między actors — data race. Każdy actor powinien mieć własny context
- Brak `try modelContext.save()` po zmianach — zmiany giną po zamknięciu aplikacji
- Ładowanie tysięcy obiektów naraz — memory spike. Używaj `fetchLimit` i pagination
- Synchroniczne operacje na main thread — blokuje UI. Używaj `@ModelActor` dla heavy operations
- Brak error handling na persistence — disk full, migration failure, constraint violation = crash
- Testowanie z prawdziwą bazą — wolne i niestabilne. Używaj `isStoredInMemoryOnly: true`
