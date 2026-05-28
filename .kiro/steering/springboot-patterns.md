---
inclusion: auto
description: "Spring Boot DI, REST controllers, JPA/Hibernate, testing, actuator"
globs:
  - "**/pom.xml"
  - "**/build.gradle"
  - "**/*.java"
  - "**/*.kt"
---

# Spring Boot Patterns

## Struktura projektu
```
src/main/java/com/example/app/
├── config/           # @Configuration classes
├── controller/       # @RestController
├── service/          # @Service (business logic)
├── repository/       # @Repository (data access)
├── model/            # Entity classes
├── dto/              # Data Transfer Objects
├── exception/        # Custom exceptions + @ControllerAdvice
├── security/         # Security configuration
└── Application.java  # @SpringBootApplication
```

## Dependency Injection
- Constructor injection (preferowane) — immutable, testowalne
- `@Autowired` na konstruktorze (opcjonalne dla single constructor)
- `@Qualifier` gdy wiele implementacji interfejsu
- `@Profile` dla environment-specific beans

## REST Controllers
- `@RestController` + `@RequestMapping("/api/v1/users")`
- `@GetMapping`, `@PostMapping`, `@PutMapping`, `@DeleteMapping`
- `@Valid` + `@RequestBody` dla walidacji DTO
- `ResponseEntity<T>` dla kontroli nad status code i headers
- `@ControllerAdvice` + `@ExceptionHandler` dla centralnej obsługi błędów

## JPA/Hibernate
- `@Entity` + `@Table` dla mapowania
- `@Id` + `@GeneratedValue(strategy = GenerationType.IDENTITY)`
- Lazy loading domyślnie — `@ManyToOne(fetch = FetchType.LAZY)`
- `@EntityGraph` lub `JOIN FETCH` dla eager loading gdy potrzebne
- `@Transactional` na service layer, nie na repository

## Testing
- `@SpringBootTest` — pełny context (integration tests)
- `@WebMvcTest` — tylko web layer (controller tests)
- `@DataJpaTest` — tylko JPA layer (repository tests)
- Mockito: `@MockBean`, `@Mock`, `when().thenReturn()`
- Testcontainers dla testów z prawdziwą bazą danych

## Actuator
- `/actuator/health` — health check
- `/actuator/metrics` — metryki aplikacji
- `/actuator/info` — informacje o aplikacji
- Zabezpiecz endpointy actuator w produkcji
