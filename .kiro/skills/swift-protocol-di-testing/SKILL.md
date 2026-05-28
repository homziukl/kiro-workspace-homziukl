---
name: "Swift Protocol DI Testing"
version: "1.0.0"
description: "Protocol-based dependency injection for testable Swift code"
tags:
  - swift
  - testing
  - dependency-injection
  - protocols
  - mocking
---

# Swift Protocol DI Testing

## Kiedy używać
Przy projektowaniu testowalnej architektury Swift z protocol-based DI. Aktywuj gdy:
- Projektujesz dependency injection bez frameworków
- Tworzysz mocki i stuby przez protokoły
- Budujesz testowalną architekturę (MVVM, Clean Architecture)
- Implementujesz DI container w Swift
- Piszesz unit testy z izolowanymi zależnościami

## Instrukcje
1. **Protocol-first**: definiuj protokół ZANIM napiszesz implementację. Protokół = kontrakt, implementacja = szczegół
2. **Constructor injection**: wstrzykuj zależności przez init. Nie używaj singletonów ani service locator. `init(service: MyServiceProtocol)`
3. **Protocol naming**: `protocol UserServiceProtocol` lub `protocol UserServicing`. Nie `IUserService` (to konwencja C#, nie Swift)
4. **Mock generation**: dla każdego protokołu twórz `MockXxx` w testach. Zapisuj wywołania (spy pattern) dla weryfikacji
5. **DI Container**: prosty container jako struct z factory closures. Nie potrzebujesz Swinject — Swift protocols + init injection wystarczą
6. **Environment-based DI**: `#if DEBUG` dla test/preview dependencies. `@Environment` w SwiftUI dla wstrzykiwania przez view hierarchy
7. **Async protocols**: `protocol DataFetching { func fetch() async throws -> [Item] }` — async w protokole, mock może zwracać natychmiast
8. **Actor protocols**: `protocol CacheManaging: Actor { }` — actor conformance w protokole dla thread-safe mocking
9. **Minimal protocols**: jeden protokół = jedna odpowiedzialność. Nie twórz "god protocols" z 20 metodami. Interface Segregation Principle
10. **Test doubles**: Stub (zwraca predefiniowane dane), Mock (weryfikuje wywołania), Spy (zapisuje wywołania), Fake (uproszczona implementacja)

## Przykłady

```swift
// 1. Define protocol
protocol UserServiceProtocol {
    func fetchUser(id: String) async throws -> User
    func updateUser(_ user: User) async throws
}

// 2. Real implementation
final class UserService: UserServiceProtocol {
    private let apiClient: APIClientProtocol
    private let cache: CacheProtocol

    init(apiClient: APIClientProtocol, cache: CacheProtocol) {
        self.apiClient = apiClient
        self.cache = cache
    }

    func fetchUser(id: String) async throws -> User {
        if let cached: User = await cache.get(key: "user-\(id)") {
            return cached
        }
        let user = try await apiClient.get("/users/\(id)", as: User.self)
        await cache.set(key: "user-\(id)", value: user)
        return user
    }

    func updateUser(_ user: User) async throws {
        try await apiClient.put("/users/\(user.id)", body: user)
        await cache.invalidate(key: "user-\(user.id)")
    }
}

// 3. Mock for testing
final class MockUserService: UserServiceProtocol {
    // Spy — track calls
    var fetchUserCallCount = 0
    var fetchUserLastId: String?
    var updateUserCallCount = 0

    // Stub — predefined responses
    var fetchUserResult: Result<User, Error> = .success(User.mock)
    var updateUserError: Error?

    func fetchUser(id: String) async throws -> User {
        fetchUserCallCount += 1
        fetchUserLastId = id
        return try fetchUserResult.get()
    }

    func updateUser(_ user: User) async throws {
        updateUserCallCount += 1
        if let error = updateUserError {
            throw error
        }
    }
}

// 4. Simple DI Container
struct AppDependencies {
    let userService: UserServiceProtocol
    let authService: AuthServiceProtocol
    let analytics: AnalyticsProtocol

    static func live() -> AppDependencies {
        let apiClient = APIClient(baseURL: Config.apiURL)
        let cache = InMemoryCache()
        return AppDependencies(
            userService: UserService(apiClient: apiClient, cache: cache),
            authService: AuthService(apiClient: apiClient),
            analytics: FirebaseAnalytics()
        )
    }

    static func mock() -> AppDependencies {
        AppDependencies(
            userService: MockUserService(),
            authService: MockAuthService(),
            analytics: MockAnalytics()
        )
    }
}

// 5. Unit test
import XCTest

final class UserViewModelTests: XCTestCase {
    var sut: UserViewModel!
    var mockService: MockUserService!

    override func setUp() {
        mockService = MockUserService()
        sut = UserViewModel(userService: mockService)
    }

    func testLoadUser_success() async {
        // Given
        let expectedUser = User(id: "1", name: "Jan")
        mockService.fetchUserResult = .success(expectedUser)

        // When
        await sut.loadUser(id: "1")

        // Then
        XCTAssertEqual(sut.user?.name, "Jan")
        XCTAssertEqual(mockService.fetchUserCallCount, 1)
        XCTAssertEqual(mockService.fetchUserLastId, "1")
        XCTAssertFalse(sut.isLoading)
    }

    func testLoadUser_failure_showsError() async {
        // Given
        mockService.fetchUserResult = .failure(APIError.notFound)

        // When
        await sut.loadUser(id: "999")

        // Then
        XCTAssertNil(sut.user)
        XCTAssertNotNil(sut.errorMessage)
        XCTAssertEqual(mockService.fetchUserCallCount, 1)
    }
}
```

## Anty-wzorce
- Singleton jako dependency — `UserService.shared` nie jest testowalny. Wstrzykuj przez init
- God protocol z 20+ metodami — łamie Interface Segregation. Rozbij na mniejsze protokoły
- Mock z prawdziwą logiką — mock powinien być prosty. Jeśli ma logikę, to Fake (i powinien mieć własne testy)
- `@testable import` jako jedyna strategia testowania — łamie enkapsulację. Testuj przez public API
- DI framework dla prostego projektu — Swinject/Needle to overhead. Swift protocols + init injection wystarczą
- Brak weryfikacji wywołań w testach — sprawdzaj nie tylko wynik, ale czy mock został wywołany poprawnie (spy pattern)
- Concrete types w init zamiast protocols — `init(service: UserService)` zamiast `init(service: UserServiceProtocol)` = nietestowalny
