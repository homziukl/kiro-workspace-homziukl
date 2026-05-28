---
name: "Spring Boot Patterns"
version: "1.0.0"
description: "Spring Boot project structure, DI, REST controllers, service layer, repository pattern"
tags:
  - spring-boot
  - java
  - dependency-injection
  - rest-api
  - jpa
---

# Spring Boot Patterns

## Kiedy używać
Przy pracy z Spring Boot. Aktywuj ten skill gdy:
- Tworzysz nowy projekt Spring Boot
- Projektujesz architekturę warstwową (Controller → Service → Repository)
- Implementujesz REST API z Spring MVC
- Konfigurujesz dependency injection
- Pracujesz z JPA/Hibernate entities

## Instrukcje
1. **Layered architecture**: Controller (HTTP) → Service (business logic) → Repository (data access)
2. **Dependency injection**: constructor injection (preferowane), `@Autowired` na konstruktorze (opcjonalne dla single constructor)
3. **REST controllers**: `@RestController`, `@GetMapping`/`@PostMapping`, `ResponseEntity<T>` dla response
4. **Service layer**: `@Service`, logika biznesowa, transakcje (`@Transactional`)
5. **Repository**: `@Repository`, `JpaRepository<Entity, ID>` z custom query methods
6. **DTOs**: oddziel entity od API response/request — `record` classes dla DTOs
7. **Validation**: `@Valid` + Bean Validation (`@NotNull`, `@Size`, `@Email`)
8. **Exception handling**: `@ControllerAdvice` + `@ExceptionHandler` dla globalnego error handling
9. **Configuration**: `application.yml` z profilami (dev, prod), `@ConfigurationProperties`
10. **Actuator**: `/actuator/health`, `/actuator/info` dla monitoring

## Przykłady

```java
// Controller
@RestController
@RequestMapping("/api/v1/users")
@RequiredArgsConstructor
public class UserController {
    private final UserService userService;

    @GetMapping
    public ResponseEntity<List<UserResponse>> getAll() {
        return ResponseEntity.ok(userService.findAll());
    }

    @PostMapping
    public ResponseEntity<UserResponse> create(@Valid @RequestBody CreateUserRequest request) {
        UserResponse user = userService.create(request);
        return ResponseEntity.status(HttpStatus.CREATED).body(user);
    }
}

// Service
@Service
@RequiredArgsConstructor
public class UserService {
    private final UserRepository userRepository;

    @Transactional(readOnly = true)
    public List<UserResponse> findAll() {
        return userRepository.findAll().stream()
            .map(UserResponse::from)
            .toList();
    }

    @Transactional
    public UserResponse create(CreateUserRequest request) {
        User user = new User(request.name(), request.email());
        return UserResponse.from(userRepository.save(user));
    }
}

// DTO as record
public record CreateUserRequest(
    @NotBlank @Size(max = 100) String name,
    @NotBlank @Email String email
) {}

public record UserResponse(Long id, String name, String email, Instant createdAt) {
    public static UserResponse from(User user) {
        return new UserResponse(user.getId(), user.getName(), user.getEmail(), user.getCreatedAt());
    }
}
```

## Anty-wzorce
- Logika biznesowa w kontrolerach (fat controllers)
- Field injection (`@Autowired` na polach) zamiast constructor injection
- Entity jako response DTO (ujawnia wewnętrzną strukturę DB)
- Brak `@Transactional` na service methods (brak atomowości)
- Brak `@ControllerAdvice` (niespójne error responses)
- Brak Bean Validation na request DTOs
- `@Autowired` na wielu konstruktorach (ambiguity)
