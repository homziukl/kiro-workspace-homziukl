---
name: "Spring Boot TDD"
version: "1.0.0"
description: "JUnit 5, Mockito, MockMvc, @DataJpaTest, @WebMvcTest, Testcontainers"
tags:
  - spring-boot
  - testing
  - junit5
  - mockito
  - testcontainers
---

# Spring Boot TDD

## Kiedy używać
Przy pisaniu testów w Spring Boot. Aktywuj ten skill gdy:
- Piszesz testy jednostkowe z JUnit 5 i Mockito
- Testujesz REST controllers z MockMvc
- Testujesz JPA repositories z @DataJpaTest
- Konfigurujesz Testcontainers dla integration tests
- Implementujesz TDD workflow w Spring Boot

## Instrukcje
1. **Slice tests**: `@WebMvcTest` (controllers), `@DataJpaTest` (repositories), `@JsonTest` (serialization)
2. **MockMvc**: testuj controllers bez uruchamiania serwera, `perform()` + `andExpect()`
3. **Mockito**: `@Mock` + `@InjectMocks` dla unit tests, `when().thenReturn()` dla stubbing
4. **@SpringBootTest**: pełny context — używaj oszczędnie (wolne), preferuj slice tests
5. **Testcontainers**: `@Testcontainers` + `@Container` dla real database w integration tests
6. **Test naming**: `@DisplayName("should return 404 when user not found")`
7. **Assertions**: AssertJ (`assertThat(result).isEqualTo(expected)`) — czytelniejsze niż JUnit assertions
8. **Test data**: `@Sql` dla setup, `@DirtiesContext` gdy test modyfikuje context
9. **Profiles**: `@ActiveProfiles("test")` z `application-test.yml`
10. **Coverage**: JaCoCo plugin, target 80%+

## Przykłady

```java
// Controller test with MockMvc
@WebMvcTest(UserController.class)
class UserControllerTest {
    @Autowired
    private MockMvc mockMvc;

    @MockBean
    private UserService userService;

    @Test
    @DisplayName("should return user when found")
    void getUser_whenExists_returns200() throws Exception {
        when(userService.findById(1L))
            .thenReturn(new UserResponse(1L, "John", "john@test.com", Instant.now()));

        mockMvc.perform(get("/api/v1/users/1"))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.name").value("John"))
            .andExpect(jsonPath("$.email").value("john@test.com"));
    }

    @Test
    @DisplayName("should return 404 when user not found")
    void getUser_whenNotExists_returns404() throws Exception {
        when(userService.findById(1L))
            .thenThrow(new UserNotFoundException(1L));

        mockMvc.perform(get("/api/v1/users/1"))
            .andExpect(status().isNotFound());
    }
}
```

```java
// Repository test with @DataJpaTest
@DataJpaTest
class UserRepositoryTest {
    @Autowired
    private UserRepository userRepository;

    @Test
    @DisplayName("should find user by email")
    void findByEmail_whenExists_returnsUser() {
        User user = new User("John", "john@test.com");
        userRepository.save(user);

        Optional<User> found = userRepository.findByEmail("john@test.com");

        assertThat(found).isPresent();
        assertThat(found.get().getName()).isEqualTo("John");
    }
}
```

```java
// Integration test with Testcontainers
@SpringBootTest
@Testcontainers
class UserIntegrationTest {
    @Container
    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:16-alpine");

    @DynamicPropertySource
    static void configureProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", postgres::getJdbcUrl);
        registry.add("spring.datasource.username", postgres::getUsername);
        registry.add("spring.datasource.password", postgres::getPassword);
    }
}
```

## Anty-wzorce
- `@SpringBootTest` dla każdego testu (wolne, ładuje cały context)
- Brak `@MockBean` w slice tests (testowanie zależności zamiast SUT)
- JUnit assertions zamiast AssertJ (mniej czytelne)
- Brak `@DisplayName` (nazwy testów to nazwy metod Java)
- H2 zamiast Testcontainers (różnice w SQL dialekcie)
- Brak slice tests (tylko unit lub tylko integration)
- Mockowanie repository w integration tests (nie testuje prawdziwego SQL)
