---
name: "Spring Boot Verification"
version: "1.0.0"
description: "Spring Boot verification loops, actuator health checks, Gradle/Maven build, Checkstyle, SpotBugs"
tags:
  - spring-boot
  - verification
  - actuator
  - build
  - quality
---

# Spring Boot Verification

## Kiedy używać
Przy weryfikacji aplikacji Spring Boot. Aktywuj ten skill gdy:
- Przygotowujesz aplikację do deploymentu
- Konfigurujesz health checks z Actuator
- Uruchamiasz pełny verification loop
- Konfigurujesz static analysis (Checkstyle, SpotBugs)
- Weryfikujesz build z Gradle/Maven

## Instrukcje
1. **Build**: `./gradlew build` lub `./mvnw verify` — kompilacja + testy + packaging
2. **Tests**: `./gradlew test` z JaCoCo coverage report
3. **Actuator health**: `/actuator/health` (liveness), `/actuator/health/readiness` (readiness)
4. **Checkstyle**: `./gradlew checkstyleMain` — code style verification
5. **SpotBugs**: `./gradlew spotbugsMain` — bug pattern detection
6. **Dependency check**: `./gradlew dependencyCheckAnalyze` (OWASP dependency-check)
7. **Docker build**: `./gradlew bootBuildImage` — Spring Boot native Docker image
8. **Profile check**: upewnij się że `application-prod.yml` ma poprawne settings
9. **Flyway/Liquibase**: sprawdź czy migracje są spójne i backward-compatible
10. **Startup check**: `./gradlew bootRun` — czy aplikacja startuje bez błędów

## Przykłady

```bash
# Full Spring Boot verification loop
#!/bin/bash
set -e

echo "=== Spring Boot Verification Loop ==="

echo "1. Clean build..."
./gradlew clean build

echo "2. Tests with coverage..."
./gradlew test jacocoTestReport

echo "3. Checkstyle..."
./gradlew checkstyleMain checkstyleTest

echo "4. SpotBugs..."
./gradlew spotbugsMain

echo "5. Dependency security check..."
./gradlew dependencyCheckAnalyze

echo "6. Docker image build..."
./gradlew bootBuildImage

echo "=== All checks passed! ==="
```

```yaml
# application.yml — actuator configuration
management:
  endpoints:
    web:
      exposure:
        include: health, info, metrics, prometheus
  endpoint:
    health:
      show-details: when-authorized
      probes:
        enabled: true
  health:
    db:
      enabled: true
    redis:
      enabled: true
```

```java
// Custom health indicator
@Component
public class ExternalApiHealthIndicator implements HealthIndicator {
    private final ExternalApiClient client;

    @Override
    public Health health() {
        try {
            client.ping();
            return Health.up().withDetail("api", "reachable").build();
        } catch (Exception e) {
            return Health.down().withException(e).build();
        }
    }
}
```

## Anty-wzorce
- Deploy bez `./gradlew build` (brak kompilacji i testów)
- Brak Actuator health checks (orchestrator nie wie o stanie serwisu)
- Brak JaCoCo coverage (nie wiadomo ile kodu jest pokryte testami)
- Ignorowanie SpotBugs/Checkstyle warnings
- Brak dependency security check (znane podatności w dependencies)
- Actuator endpoints bez autoryzacji na produkcji
- Brak custom health indicators dla external dependencies
