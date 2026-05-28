---
name: "Java Coding Standards"
version: "1.0.0"
description: "Java conventions, records, sealed classes, pattern matching, Optional, Stream API"
tags:
  - java
  - coding-standards
  - modern-java
  - records
  - streams
---

# Java Coding Standards

## Kiedy używać
Przy pracy z kodem Java. Aktywuj ten skill gdy:
- Piszesz nowy kod Java (17+)
- Refaktoryzujesz legacy Java do modern Java
- Robisz code review kodu Java
- Projektujesz API z records i sealed classes
- Używasz Stream API i Optional

## Instrukcje
1. **Records**: `record` dla immutable data carriers (DTOs, value objects) — zastępują boilerplate POJO
2. **Sealed classes**: `sealed class` + `permits` dla ograniczonej hierarchii typów
3. **Pattern matching**: `instanceof` z pattern variable, switch expressions z pattern matching
4. **Optional**: `Optional<T>` dla wartości które mogą nie istnieć — NIGDY nie zwracaj `null`
5. **Stream API**: `stream().filter().map().collect()` zamiast pętli z mutacją
6. **Text blocks**: `"""..."""` dla wieloliniowych stringów (SQL, JSON, HTML)
7. **var**: local variable type inference — używaj gdy typ jest oczywisty z kontekstu
8. **Naming**: PascalCase (klasy), camelCase (metody/zmienne), UPPER_SNAKE_CASE (stałe)
9. **Null safety**: `@Nullable` / `@NonNull` annotations, Optional zamiast null
10. **Immutability**: `final` fields, `List.of()` / `Map.of()` dla immutable collections

## Przykłady

```java
// Record — immutable DTO
public record UserResponse(
    Long id,
    String name,
    String email,
    Instant createdAt
) {
    // Compact constructor for validation
    public UserResponse {
        Objects.requireNonNull(name, "name must not be null");
        Objects.requireNonNull(email, "email must not be null");
    }
}
```

```java
// Sealed class hierarchy
public sealed interface Shape permits Circle, Rectangle, Triangle {
    double area();
}

public record Circle(double radius) implements Shape {
    public double area() { return Math.PI * radius * radius; }
}

// Pattern matching with switch
public String describe(Shape shape) {
    return switch (shape) {
        case Circle c -> "Circle with radius " + c.radius();
        case Rectangle r -> "Rectangle %dx%d".formatted(r.width(), r.height());
        case Triangle t -> "Triangle with base " + t.base();
    };
}
```

```java
// Stream API + Optional
public Optional<User> findMostActiveUser(List<User> users) {
    return users.stream()
        .filter(User::isActive)
        .max(Comparator.comparing(User::getLoginCount));
}

// Using Optional safely
String displayName = findMostActiveUser(users)
    .map(User::getName)
    .orElse("No active users");
```

## Anty-wzorce
- POJO z getters/setters gdy `record` wystarczy
- Zwracanie `null` zamiast `Optional.empty()`
- `Optional.get()` bez `isPresent()` check (NoSuchElementException)
- Mutable collections (`new ArrayList<>()`) gdy immutable wystarczy (`List.of()`)
- Raw types (`List` zamiast `List<String>`) — utrata type safety
- Checked exceptions dla flow control (użyj Optional lub Result pattern)
- `instanceof` + cast zamiast pattern matching
- Pętle z mutacją zamiast Stream API
