---
name: "Test Strategy"
version: "1.0.0"
description: "Test pyramid, risk-based testing, test data management, environments, quality gates"
tags:
  - test-strategy
  - test-pyramid
  - quality-gates
  - risk-based-testing
  - test-planning
  - qa
---

# Test Strategy

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie strategii testowania dla nowego projektu lub zespołu
- Definiowanie test pyramid i proporcji testów (unit/integration/e2e)
- Implementacja quality gates w CI/CD pipeline
- Planowanie test data management i test environments
- Risk-based testing — priorytetyzacja testów wg ryzyka biznesowego
- Definiowanie Definition of Done z perspektywy QA
- Komenda `#qa-plan` aktywuje ten skill jako główny framework

## Instrukcje

### Test Pyramid
```
        /  E2E  \          ~5-10% — slow, expensive, high confidence
       / Integration \     ~20-30% — medium speed, real dependencies
      /    Unit Tests   \  ~60-70% — fast, isolated, high coverage
```

| Layer | Speed | Scope | When to Use |
|-------|-------|-------|-------------|
| Unit | <10ms | Single function/class | Business logic, algorithms, transformations |
| Integration | <1s | Multiple components, DB, API | Service boundaries, data access, external APIs |
| E2E | <30s | Full user flow | Critical user journeys, smoke tests |
| Contract | <1s | API interface | Microservice communication |
| Visual | <5s | UI appearance | Design system, responsive layouts |
| Performance | minutes | System under load | Before releases, after infrastructure changes |

### Risk-Based Testing
Prioritize testing effort by business risk:

```
Risk Score = Probability of Failure × Business Impact
```

| Risk Level | Testing Approach |
|------------|-----------------|
| Critical (payment, auth, data) | Unit + integration + E2E + contract + load + security |
| High (core features) | Unit + integration + E2E for happy path |
| Medium (secondary features) | Unit + integration |
| Low (admin tools, internal) | Unit tests only |

### Quality Gates in CI/CD
```yaml
# Pipeline quality gates — each must pass before next stage
stages:
  - name: Build
    gates: [compilation, lint, type-check]

  - name: Unit Tests
    gates:
      - coverage >= 80%
      - all tests pass
      - mutation score >= 70% (critical modules)

  - name: Integration Tests
    gates:
      - all contract tests pass
      - API response time < 500ms (p95)
      - no security vulnerabilities (critical/high)

  - name: E2E Tests
    gates:
      - critical user journeys pass
      - visual regression approved
      - accessibility audit score >= 90

  - name: Performance
    gates:
      - load test thresholds met
      - no performance regression vs baseline

  - name: Deploy
    gates:
      - all previous gates green
      - manual approval (production only)
```

### Test Data Management
```
Strategies:
1. Factory pattern — generate test data programmatically (factory_boy, Faker)
2. Fixtures — predefined datasets for known scenarios
3. Snapshots — anonymized production data subsets
4. Synthetic — AI-generated realistic data
```

```typescript
// Factory pattern example (TypeScript)
const createUser = (overrides?: Partial<User>): User => ({
  id: faker.string.uuid(),
  name: faker.person.fullName(),
  email: faker.internet.email(),
  role: 'user',
  ...overrides,
});

// Usage in tests
const admin = createUser({ role: 'admin' });
const users = Array.from({ length: 10 }, () => createUser());
```

### Test Environment Strategy
| Environment | Purpose | Data | Refresh |
|-------------|---------|------|---------|
| Local | Developer testing | Factories + in-memory DB | On demand |
| CI | Automated pipeline | Factories + test containers | Per build |
| Staging | Pre-production validation | Anonymized prod snapshot | Weekly |
| Production | Smoke tests, monitoring | Real data (read-only tests) | N/A |

### Coverage Strategy
- **Line coverage**: minimum 80% overall, 90%+ for critical modules
- **Branch coverage**: ensure all if/else paths tested
- **Mutation coverage**: 70%+ for business-critical code
- **Requirement coverage**: every acceptance criterion has at least one test

### Flaky Test Management
```
Detection: track test pass rate over last 30 runs
Quarantine: move flaky tests to separate suite, don't block pipeline
Fix: investigate root cause (timing, shared state, external dependency)
SLA: fix quarantined tests within 1 sprint or delete them
```

### Definition of Done (QA perspective)
- [ ] Unit tests written and passing (coverage >= 80%)
- [ ] Integration tests for new API endpoints
- [ ] E2E test for affected user journeys
- [ ] No new lint/type errors
- [ ] Security scan clean (no critical/high)
- [ ] Performance baseline not regressed
- [ ] Documentation updated
- [ ] Code reviewed and approved

## Przykłady

### Example: Microservices test strategy
- Each service: unit tests (80%+) + contract tests (consumer + provider)
- Cross-service: integration tests in staging with real dependencies
- System: E2E tests for 5 critical user journeys
- Performance: weekly load tests against staging
- Security: SAST on every PR, DAST weekly

### Example: Frontend application test strategy
- Components: unit tests with Testing Library (render, interact, assert)
- Visual: Chromatic for Storybook stories (every PR)
- Integration: MSW for API mocking in component tests
- E2E: Playwright for 10 critical user flows
- Accessibility: axe-core in unit tests + Lighthouse in CI
- Performance: Lighthouse CI with budgets

### Example: Risk matrix for e-commerce
| Feature | Probability | Impact | Risk | Test Level |
|---------|------------|--------|------|------------|
| Checkout | Medium | Critical | High | Full pyramid + load |
| Search | High | High | High | Unit + integration + E2E |
| Product page | Low | Medium | Low | Unit + visual |
| Admin panel | Low | Low | Low | Unit only |

## Anty-wzorce

1. **Ice cream cone**: more E2E than unit tests — inverted pyramid is slow and fragile
2. **Testing only happy path**: edge cases and error scenarios cause production incidents
3. **No test data strategy**: tests sharing mutable data cause flaky failures
4. **Coverage as only metric**: 100% line coverage with no assertions is worthless — check mutation score
5. **No quality gates**: tests exist but don't block deployment — failures are ignored
6. **Testing in production only**: "we'll catch it in prod" is not a strategy — shift left
7. **One environment for everything**: dev, QA, and staging sharing data causes conflicts
8. **Ignoring flaky tests**: flaky tests erode trust — quarantine and fix within SLA
