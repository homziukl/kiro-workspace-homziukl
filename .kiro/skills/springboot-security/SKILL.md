---
name: "Spring Boot Security"
version: "1.0.0"
description: "Spring Security, JWT authentication, OAuth2, method-level security, CORS, CSRF"
tags:
  - spring-security
  - jwt
  - oauth2
  - authentication
  - authorization
---

# Spring Boot Security

## Kiedy używać
Przy zabezpieczaniu aplikacji Spring Boot. Aktywuj ten skill gdy:
- Konfigurujesz Spring Security
- Implementujesz JWT authentication
- Konfigurujesz OAuth2 login (Google, GitHub)
- Implementujesz method-level security
- Konfigurujesz CORS i CSRF

## Instrukcje
1. **SecurityFilterChain**: `@Bean SecurityFilterChain` zamiast deprecated `WebSecurityConfigurerAdapter`
2. **JWT**: stateless authentication, Bearer token w header, krótki expiry (15 min access, 7 dni refresh)
3. **OAuth2**: `spring-boot-starter-oauth2-client` dla social login, `spring-boot-starter-oauth2-resource-server` dla API
4. **Method security**: `@PreAuthorize("hasRole('ADMIN')")`, `@Secured`, `@EnableMethodSecurity`
5. **Password encoding**: `BCryptPasswordEncoder` (domyślny), `Argon2PasswordEncoder` (preferowany)
6. **CORS**: `CorsConfigurationSource` bean z whitelist origins, nie `allowAll()`
7. **CSRF**: wyłącz dla stateless API (`csrf.disable()`), włącz dla session-based
8. **Rate limiting**: `bucket4j-spring-boot-starter` lub custom filter
9. **Security headers**: Spring Security dodaje domyślnie, dostosuj przez `headers()` config
10. **Audit**: loguj authentication events (login success/failure, access denied)

## Przykłady

```java
// Security configuration (Spring Boot 3+)
@Configuration
@EnableMethodSecurity
public class SecurityConfig {

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        return http
            .csrf(csrf -> csrf.disable()) // stateless API
            .cors(cors -> cors.configurationSource(corsConfig()))
            .sessionManagement(session ->
                session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/auth/**").permitAll()
                .requestMatchers("/actuator/health").permitAll()
                .requestMatchers("/api/admin/**").hasRole("ADMIN")
                .anyRequest().authenticated())
            .addFilterBefore(jwtFilter, UsernamePasswordAuthenticationFilter.class)
            .build();
    }

    @Bean
    public CorsConfigurationSource corsConfig() {
        CorsConfiguration config = new CorsConfiguration();
        config.setAllowedOrigins(List.of("https://myapp.com"));
        config.setAllowedMethods(List.of("GET", "POST", "PUT", "DELETE"));
        config.setAllowedHeaders(List.of("Authorization", "Content-Type"));
        UrlBasedCorsConfigurationSource source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/api/**", config);
        return source;
    }

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new BCryptPasswordEncoder();
    }
}
```

```java
// Method-level security
@Service
public class UserService {
    @PreAuthorize("hasRole('ADMIN') or #id == authentication.principal.id")
    public UserResponse getUser(Long id) {
        // only admin or the user themselves can access
    }
}
```

## Anty-wzorce
- `WebSecurityConfigurerAdapter` (deprecated w Spring Boot 3)
- `cors().allowAll()` na produkcji
- JWT bez expiry lub z bardzo długim expiry
- Brak `@EnableMethodSecurity` (tylko URL-based security)
- Hardcoded JWT secret w kodzie źródłowym
- Brak rate limiting na auth endpoints
- `permitAll()` na zbyt wielu endpointach
- Brak logowania authentication events
