# Implementation Plan: Kiro Power Agent

## Overview

Kiro Power Agent to kompleksowa konfiguracja multi-skill dla Kiro IDE obejmująca 100+ plików konfiguracyjnych. Plan implementacji jest podzielony na logiczne grupy: struktura katalogów, rozszerzenie istniejących plików steering, nowe pliki steering (always/auto/manual), agenci, skills, hooks, MCP, knowledge, dokumentacja i testy. Język implementacji testów: TypeScript (vitest + fast-check).

## Tasks

- [-] 1. Utworzenie struktury katalogów i konfiguracji testów
  - [x] 1.1 Utworzenie wszystkich wymaganych katalogów w `.kiro/`
    - Utwórz katalogi: `agents/`, `skills/`, `hooks/`, `settings/`, `knowledge/`
    - Utwórz 45 podkatalogów w `skills/` (po jednym na każdy skill)
    - _Requirements: 1.1, 1.2_

  - [ ] 1.2 Konfiguracja środowiska testowego (vitest + fast-check)
    - Utwórz `package.json` z zależnościami: vitest, fast-check, js-yaml, glob
    - Utwórz `vitest.config.ts`
    - Utwórz strukturę katalogów testów: `tests/properties/`, `tests/unit/`, `tests/helpers/`
    - Utwórz `tests/helpers/validators.ts` z funkcjami walidacji frontmatter, YAML, JSON, semver
    - Utwórz `tests/helpers/generators.ts` z generatorami fast-check dla steering, agent, skill, hook
    - _Requirements: 1.3, 1.4, 1.5, 1.6, 1.7_

- [x] 2. Rozszerzenie istniejących plików steering (11 plików)
  - [x] 2.1 Rozszerzenie `coding-standards.md` — dodanie frontmatter (`inclusion: always`) + sekcje: git workflow, code review checklist, performance patterns, hooks patterns
    - Zachowaj CAŁĄ istniejącą zawartość, dodaj frontmatter na początku i nowe sekcje na końcu
    - _Requirements: 2.1, 2.2, 2.3_

  - [x] 2.2 Rozszerzenie `security.md` — dodanie frontmatter (`inclusion: always`) + sekcje: OWASP Top 10 checklist, CodeQL patterns, Semgrep rules, supply chain security, secrets scanning
    - Zachowaj CAŁĄ istniejącą zawartość
    - _Requirements: 2.1, 2.2, 2.4_

  - [x] 2.3 Rozszerzenie `style.md` — dodanie frontmatter (`inclusion: always`)
    - Zachowaj CAŁĄ istniejącą zawartość, dodaj frontmatter YAML na początku
    - _Requirements: 2.1, 2.2_

  - [x] 2.4 Rozszerzenie `testing.md` — dodanie frontmatter (`inclusion: auto`, globs: `["**/*.test.*", "**/*.spec.*", "**/tests/**", "**/__tests__/**"]`) + sekcje: TDD workflow, property-based testing, mutation testing, test doubles hierarchy, E2E patterns
    - Zachowaj CAŁĄ istniejącą zawartość
    - _Requirements: 2.1, 2.2, 2.5_

  - [x] 2.5 Rozszerzenie `python-development.md` — dodanie frontmatter (`inclusion: auto`, globs: `["**/*.py", "**/pyproject.toml", "**/requirements*.txt"]`) + sekcje: Django patterns, FastAPI advanced, async patterns, type checking, packaging
    - Zachowaj CAŁĄ istniejącą zawartość
    - _Requirements: 2.1, 2.2, 2.6_

  - [x] 2.6 Rozszerzenie `web-development.md` — dodanie frontmatter (`inclusion: auto`, globs: `["**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx", "**/*.html", "**/*.css"]`) + sekcje: React Server Components, Next.js App Router advanced, state management comparison, Core Web Vitals
    - Zachowaj CAŁĄ istniejącą zawartość
    - _Requirements: 2.1, 2.2, 2.7_

  - [x] 2.7 Rozszerzenie `databases.md` — dodanie frontmatter (`inclusion: auto`, globs: `["**/*.sql", "**/prisma/**", "**/migrations/**", "**/models/**"]`) + sekcje: migration strategies, query optimization, connection pooling, replication, backup/recovery
    - Zachowaj CAŁĄ istniejącą zawartość
    - _Requirements: 2.1, 2.2, 2.8_

  - [x] 2.8 Dodanie frontmatter do pozostałych 4 istniejących plików steering
    - `innovation.md` — `inclusion: auto`, globs: `["**/README.md", "**/CONTRIBUTING.md", "**/docs/**"]`
    - `mobile-development.md` — `inclusion: auto`, globs: `["**/app.json", "**/expo/**", "**/*.swift", "**/*.kt"]`
    - `networking.md` — `inclusion: auto`, globs: `["**/docker-compose*.yml", "**/nginx*.conf", "**/*.tf"]`
    - `tampermonkey.md` — `inclusion: auto`, globs: `["**/*.user.js", "**/tampermonkey/**"]`
    - Zachowaj CAŁĄ istniejącą zawartość każdego pliku
    - _Requirements: 2.1, 2.2_

  - [ ]* 2.9 Testy property-based: walidacja zachowania oryginalnej zawartości (Property 5)
    - **Property 5: Enhanced steering files preserve original content**
    - **Validates: Requirements 2.1**

- [x] 3. Nowe pliki steering — always inclusion (5 plików)
  - [x] 3.1 Utworzenie `rules-common.md` — reguły wspólne dla wszystkich języków: immutability preference, file organization, skeleton-first approach, design patterns
    - Frontmatter: `inclusion: always`
    - _Requirements: 19.1_

  - [x] 3.2 Utworzenie `agent-patterns.md` — wzorce agentowe: RIPER workflow, verification loop, orkiestracja, introspection, checkpoint, fail-fast
    - Frontmatter: `inclusion: always`
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 18.8_

  - [x] 3.3 Utworzenie `context-strategy.md` — strategia zarządzania kontekstem: priorytetyzacja plików, lazy loading, kompaktowanie, session persistence
    - Frontmatter: `inclusion: always`
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

  - [x] 3.4 Utworzenie `continuous-learning.md` — mechanizm uczenia: ekstrakcja wzorców, lessons learned format, aktualizacja steering files, session persistence
    - Frontmatter: `inclusion: always`
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5_

  - [x] 3.5 Utworzenie `skill-activation-map.md` — mapowanie wzorców plików na rekomendowane skills
    - Frontmatter: `inclusion: always`
    - Zawiera mapowania: *.go → golang-patterns/testing, *.py+manage.py → django-*, *.java+pom.xml → springboot-*, Dockerfile → docker-patterns, itd.
    - _Requirements: 17.6_

- [x] 4. Checkpoint — weryfikacja struktury i istniejących plików
  - Upewnij się że wszystkie katalogi istnieją, istniejące pliki steering mają frontmatter, nowe pliki always są poprawne. Zapytaj użytkownika jeśli są wątpliwości.

- [x] 5. Nowe pliki steering — auto inclusion (10 plików)
  - [x] 5.1 Utworzenie `golang-patterns.md` — idiomy Go, error handling, concurrency, project layout, testing, linting
    - Frontmatter: `inclusion: auto`, globs: `["**/*.go", "**/go.mod"]`
    - _Requirements: 3.1_

  - [x] 5.2 Utworzenie `typescript-advanced.md` — zaawansowane typy, strict mode, monorepo, build optimization
    - Frontmatter: `inclusion: auto`, globs: `["**/*.ts", "**/*.tsx", "**/tsconfig.json"]`
    - _Requirements: 3.2_

  - [x] 5.3 Utworzenie `docker-patterns.md` — multi-stage builds, security hardening, compose, health checks, layer optimization
    - Frontmatter: `inclusion: auto`, globs: `["**/Dockerfile*", "**/docker-compose*.yml", "**/.dockerignore"]`
    - _Requirements: 3.3_

  - [x] 5.4 Utworzenie `api-design.md` — REST conventions, GraphQL, gRPC, versioning, pagination, error formats, rate limiting, OpenAPI
    - Frontmatter: `inclusion: auto`, globs: `["**/routes/**", "**/api/**", "**/controllers/**", "**/resolvers/**"]`
    - _Requirements: 3.4_

  - [x] 5.5 Utworzenie `ci-cd-patterns.md` — GitHub Actions, pipeline design, deployment strategies, environment management, secrets, artifacts
    - Frontmatter: `inclusion: auto`, globs: `["**/.github/workflows/**", "**/Jenkinsfile", "**/.gitlab-ci.yml"]`
    - _Requirements: 3.5_

  - [x] 5.6 Utworzenie `terraform-iac.md` — module structure, state management, provider patterns, resource naming, security groups, drift detection
    - Frontmatter: `inclusion: auto`, globs: `["**/*.tf", "**/*.tfvars", "**/terraform/**"]`
    - _Requirements: 3.6_

  - [x] 5.7 Utworzenie `springboot-patterns.md` — project structure, DI, REST controllers, JPA/Hibernate, security, testing, actuator
    - Frontmatter: `inclusion: auto`, globs: `["**/pom.xml", "**/build.gradle", "**/*.java", "**/*.kt"]`
    - _Requirements: 3.7_

  - [x] 5.8 Utworzenie `security-advanced.md` — CodeQL patterns, Semgrep rules, variant analysis, differential review, supply chain security, fix verification
    - Frontmatter: `inclusion: auto`, globs: `["**/*.ts", "**/*.js", "**/*.py", "**/*.java", "**/*.go"]`
    - _Requirements: 11.1, 11.2, 11.3, 11.4, 11.5, 11.6_

  - [x] 5.9 Utworzenie `rules-typescript.md` — strict mode, no-any, barrel exports, path aliases, ESM, Zod validation
    - Frontmatter: `inclusion: auto`, globs: `["**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx"]`
    - _Requirements: 19.2_

  - [x] 5.10 Utworzenie `rules-python.md` i `rules-golang.md`
    - `rules-python.md`: type hints, ruff, black, pytest, venv, pyproject.toml — globs: `["**/*.py", "**/pyproject.toml", "**/requirements*.txt"]`
    - `rules-golang.md`: error wrapping, interface compliance, table-driven tests, golangci-lint, go mod tidy — globs: `["**/*.go", "**/go.mod", "**/go.sum"]`
    - _Requirements: 19.3, 19.4_

  - [ ]* 5.11 Testy property-based: walidacja frontmatter steering files (Property 1)
    - **Property 1: Steering file frontmatter validation**
    - **Validates: Requirements 1.3, 1.4**

- [x] 6. Komendy manualne — Grupa A: Core Workflow (8 plików)
  - [x] 6.1 Utworzenie `plan.md` — workflow planowania: analiza wymagań, dekompozycja na zadania, estymacja, identyfikacja ryzyk
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.1_

  - [x] 6.2 Utworzenie `tdd.md` — workflow TDD: napisz failing test, implementuj minimalny kod, refaktoruj, powtórz
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.2_

  - [x] 6.3 Utworzenie `code-review.md` — checklist code review: czytelność, bezpieczeństwo, wydajność, testy, edge cases, nazewnictwo
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.3_

  - [x] 6.4 Utworzenie `refactor.md`, `security-audit.md`, `e2e-test.md`, `debug.md`, `build-fix.md`
    - Każdy z frontmatter: `inclusion: manual`
    - `refactor.md` — identyfikacja code smells, plan zmian, refaktor z zachowaniem testów
    - `security-audit.md` — OWASP checklist, dependency scan, secrets scan, code patterns review
    - `e2e-test.md` — krytyczne ścieżki, Page Object Model, stabilne selektory, retry logic
    - `debug.md` — reprodukcja, izolacja, root cause, fix, weryfikacja, regression test
    - `build-fix.md` — analiza error log, root cause, fix, weryfikacja build, regression check
    - _Requirements: 4.4, 4.5, 4.6, 4.7, 4.8_

- [x] 7. Komendy manualne — Grupa B: Agent Lifecycle (5 plików)
  - [x] 7.1 Utworzenie `learn.md` i `learn-eval.md`
    - `learn.md` — continuous learning: analiza wzorców, ekstrakcja lessons learned, aktualizacja steering files
    - `learn-eval.md` — ekstrakcja i ewaluacja wzorców: extract, evaluate quality, save high-confidence
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.9, 4.10_

  - [x] 7.2 Utworzenie `verify.md`, `checkpoint.md`, `eval.md`
    - `verify.md` — verification loop: testy, linting, typy, bezpieczeństwo, raport
    - `checkpoint.md` — podsumowanie stanu, zapisanie kontekstu, lista TODO, następne kroki
    - `eval.md` — ewaluacja kodu: criteria, grading (pass/fail/partial), detailed feedback
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.11, 4.12, 4.13_

- [x] 8. Komendy manualne — Grupa C: Architecture & Docs (4 pliki)
  - [x] 8.1 Utworzenie `architect.md`, `optimize.md`, `doc-update.md`, `test-coverage.md`
    - `architect.md` — projektowanie architektury: analiza wymagań, wzorce, diagram komponentów, interfejsy, plan
    - `optimize.md` — optymalizacja wydajności: profiling, bottlenecks, plan, implementacja, benchmarking
    - `doc-update.md` — aktualizacja dokumentacji: outdated docs, synchronizacja z kodem, API docs, README
    - `test-coverage.md` — analiza pokrycia: uruchom testy z coverage, niepokryte ścieżki, brakujące testy, metryki
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.14, 4.15, 4.16, 4.17_

- [x] 9. Komendy manualne — Grupa D: Multi-Agent Orchestration (5 plików)
  - [x] 9.1 Utworzenie `orchestrate.md`, `multi-plan.md`, `multi-execute.md`, `multi-backend.md`, `multi-frontend.md`
    - `orchestrate.md` — multi-agent coordination: dekompozycja, delegacja, agregacja, conflict resolution
    - `multi-plan.md` — task decomposition: analiza złożonego zadania, podział, przypisanie, synchronizacja
    - `multi-execute.md` — orchestrated execution: równoległa praca, monitoring, merge, walidacja spójności
    - `multi-backend.md` — backend orchestration: API + database + cache + queue, integration testing
    - `multi-frontend.md` — frontend orchestration: components + state + API + E2E, visual regression
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.18, 4.19, 4.20, 4.21, 4.22_

- [x] 10. Komendy manualne — Grupa E: Language-Specific (4 pliki)
  - [x] 10.1 Utworzenie `go-review.md`, `go-test.md`, `go-build.md`, `python-review.md`
    - `go-review.md` — Go code review: idioms, error handling, goroutine safety, interface compliance, linting
    - `go-test.md` — Go TDD: table-driven tests, benchmarks, race detection, coverage
    - `go-build.md` — Go build fix: module resolution, dependency conflicts, CGO issues
    - `python-review.md` — Python code review: PEP 8, type hints, async, security (bandit), Django/FastAPI
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.23, 4.24, 4.25, 4.26_

- [x] 11. Komendy manualne — Grupa F: Knowledge Management (6 plików)
  - [x] 11.1 Utworzenie `skill-create.md`, `instinct-status.md`, `instinct-import.md`, `instinct-export.md`, `evolve.md`, `sessions.md`
    - `skill-create.md` — generowanie skills z git history: analiza commitów, ekstrakcja wzorców, generowanie SKILL.md
    - `instinct-status.md` — wyświetlanie learned instincts: lista z confidence score, kategorie, data aktualizacji
    - `instinct-import.md` — import instynktów: import z pliku, merge, conflict resolution, walidacja
    - `instinct-export.md` — eksport instynktów: export, filtrowanie po confidence, format sharing
    - `evolve.md` — ewolucja instynktów w skills: clustering, generowanie SKILL.md, walidacja jakości
    - `sessions.md` — zarządzanie sesjami: historia, przywracanie kontekstu, porównanie, cleanup
    - Frontmatter: `inclusion: manual`
    - _Requirements: 4.27, 4.28, 4.29, 4.30, 4.31, 4.32_

- [x] 12. Komendy manualne — Cognitive Personas (7 plików) + Utility (1 plik)
  - [x] 12.1 Utworzenie `context-dev.md`, `context-review.md`, `context-research.md`, `context-debug.md`
    - `context-dev.md` — kontekst development: focus na implementację, szybkie iteracje, działający kod
    - `context-review.md` — kontekst review: focus na jakość, bezpieczeństwo, czytelność, edge cases
    - `context-research.md` — kontekst research: eksploracja, porównanie alternatyw, prototypowanie
    - `context-debug.md` — kontekst debug: reprodukcja, izolacja, root cause, systematyczne podejście
    - Frontmatter: `inclusion: manual`
    - _Requirements: 18.1, 18.2, 18.3, 18.4_

  - [x] 12.2 Utworzenie `persona-senior-architect.md`, `persona-security-auditor.md`, `persona-performance-engineer.md`
    - `persona-senior-architect.md` — myśl systemowo, skalowalnośc, trade-offs, long-term maintainability
    - `persona-security-auditor.md` — myśl jak atakujący, attack surfaces, zero trust
    - `persona-performance-engineer.md` — mierz przed optymalizacją, bottlenecks, profiling-driven
    - Frontmatter: `inclusion: manual`
    - _Requirements: 18.5, 18.6, 18.7_

  - [x] 12.3 Utworzenie `index.md` — spis treści wszystkich steering files z krótkim opisem każdego
    - Frontmatter: `inclusion: manual`
    - Pogrupuj pliki: always, auto, manual (z podgrupami A-F + personas)
    - _Requirements: 14.5_

  - [ ]* 12.4 Testy property-based: walidacja niezależności steering files (Property 9)
    - **Property 9: Steering file independence (no cross-references)**
    - **Validates: Requirements 15.1**

- [x] 13. Checkpoint — weryfikacja wszystkich plików steering
  - Upewnij się że wszystkie 56 plików steering istnieją z poprawnym frontmatter. Zapytaj użytkownika jeśli są wątpliwości.

- [x] 14. Agenci specjalistyczni (14 plików YAML)
  - [x] 14.1 Utworzenie agentów planowania i architektury: `planner.yaml`, `architect.yaml`
    - `planner.yaml` — dekompozycja zadań, estymacja, zależności, roadmapa, priorytetyzacja; tools: file_read, file_write, search
    - `architect.yaml` — wzorce projektowe, trade-offs, interfejsy, diagramy, skalowalnośc; tools: file_read, file_write, search
    - _Requirements: 5.1, 5.2_

  - [x] 14.2 Utworzenie agentów jakości kodu: `tdd-guide.yaml`, `code-reviewer.yaml`, `refactor-cleaner.yaml`
    - `tdd-guide.yaml` — Red-Green-Refactor, test-first, test doubles, coverage, property-based testing; tools: file_read, file_write, search, terminal
    - `code-reviewer.yaml` — checklist jakości, code smells, sugestie refaktoryzacji, edge cases; tools: file_read, search
    - `refactor-cleaner.yaml` — dead code, uproszczenie złożoności, ekstrakcja funkcji, nazewnictwo, duplikacja; tools: file_read, file_write, search
    - _Requirements: 5.3, 5.4, 5.7_

  - [x] 14.3 Utworzenie agentów bezpieczeństwa i budowania: `security-reviewer.yaml`, `build-error-resolver.yaml`
    - `security-reviewer.yaml` — OWASP Top 10, podatności, secrets detection, dependency audit, CodeQL, Semgrep; tools: file_read, search, terminal
    - `build-error-resolver.yaml` — stack trace, dependency conflicts, compilation errors, configuration; tools: file_read, file_write, search, terminal
    - _Requirements: 5.5, 5.6_

  - [x] 14.4 Utworzenie agentów dokumentacji i baz danych: `doc-updater.yaml`, `database-reviewer.yaml`
    - `doc-updater.yaml` — synchronizacja docs, docstringi, README, API reference, changelog; tools: file_read, file_write, search
    - `database-reviewer.yaml` — query optimization, schema review, migration safety, index analysis, N+1; tools: file_read, search
    - _Requirements: 5.8, 5.9_

  - [x] 14.5 Utworzenie agentów DevOps i E2E: `devops-engineer.yaml`, `e2e-runner.yaml`
    - `devops-engineer.yaml` — Docker, CI/CD, IaC, monitoring, deployment strategies; tools: file_read, file_write, search, terminal
    - `e2e-runner.yaml` — Playwright/Cypress, Page Object Model, stability, visual regression, accessibility; tools: file_read, file_write, search, terminal
    - _Requirements: 5.10, 5.11_

  - [x] 14.6 Utworzenie agentów językowo-specyficznych: `go-reviewer.yaml`, `go-build-resolver.yaml`, `python-reviewer.yaml`
    - `go-reviewer.yaml` — Go idioms, error handling, goroutine safety, interface design, golangci-lint; tools: file_read, search, terminal
    - `go-build-resolver.yaml` — module resolution, dependency conflicts, CGO, cross-compilation; tools: file_read, file_write, search, terminal
    - `python-reviewer.yaml` — PEP 8, type hints, async, Django/FastAPI, bandit; tools: file_read, search, terminal
    - _Requirements: 5.12, 5.13, 5.14_

  - [ ]* 14.7 Testy property-based: walidacja schematu Agent YAML (Property 2)
    - **Property 2: Agent YAML schema validation**
    - **Validates: Requirements 1.5, 15.3**

- [x] 15. Skills — Grupa A: Core Engineering (13 skills)
  - [x] 15.1 Utworzenie skills: `coding-standards`, `tdd-workflow`, `security-review`, `code-review`
    - Każdy skill to katalog z plikiem SKILL.md w formacie agentskills.io
    - Frontmatter: name, version (1.0.0), description, tags
    - Sekcje: Kiedy używać, Instrukcje, Przykłady, Anty-wzorce
    - _Requirements: 6.1, 6.2, 6.3, 6.4_

  - [x] 15.2 Utworzenie skills: `api-design`, `database-patterns`, `docker-patterns`, `frontend-patterns`, `backend-patterns`
    - Format jak w 15.1
    - _Requirements: 6.5, 6.6, 6.7, 6.8, 6.9_

  - [x] 15.3 Utworzenie skills: `git-workflow`, `performance-optimization`, `e2e-testing`, `deployment-patterns`
    - Format jak w 15.1
    - _Requirements: 6.10, 6.11, 6.12, 6.13_

- [x] 16. Skills — Grupa B: Agent Workflow (8 skills)
  - [x] 16.1 Utworzenie skills: `continuous-learning`, `continuous-learning-v2`, `verification-loop`, `eval-harness`
    - `continuous-learning` — pattern extraction, lessons learned, steering updates, knowledge base
    - `continuous-learning-v2` — instinct-based learning, confidence scoring, import/export, ewolucja
    - `verification-loop` — test execution, lint, type check, security scan, build, regression
    - `eval-harness` — eval-driven development, checkpoint vs continuous evals, grader types, pass@k
    - _Requirements: 6.14, 6.15, 6.16, 6.17_

  - [x] 16.2 Utworzenie skills: `strategic-compact`, `iterative-retrieval`, `search-first`, `skill-stocktake`
    - `strategic-compact` — kiedy kompaktować kontekst, kiedy NIE, decision guide
    - `iterative-retrieval` — progressive context refinement, wieloetapowe pobieranie, priorytetyzacja
    - `search-first` — research-before-coding, przeszukaj codebase, istniejące wzorce, unikaj duplikacji
    - `skill-stocktake` — audyt jakości skills, outdated/redundant, walidacja formatu, raport
    - _Requirements: 6.18, 6.19, 6.20, 6.21_

- [x] 17. Skills — Grupa C: Security (3 skills)
  - [x] 17.1 Utworzenie skills: `codeql-analysis`, `semgrep-rules`, `security-scan`
    - `codeql-analysis` — CodeQL query writing, variant analysis, taint tracking, custom queries (Trail of Bits)
    - `semgrep-rules` — custom rule writing, pattern matching, autofix, CI integration, rule testing (Trail of Bits)
    - `security-scan` — kompleksowy audit, secrets detection (14 patterns), permission auditing, hook injection, MCP risk
    - _Requirements: 6.22, 6.23, 6.24_

- [x] 18. Skills — Grupa D: Language-Specific (6 skills)
  - [x] 18.1 Utworzenie skills: `golang-patterns`, `golang-testing`, `python-patterns`, `python-testing`
    - `golang-patterns` — Go idioms, error handling, project layout, interface design, DI
    - `golang-testing` — table-driven tests, benchmarks, fuzzing, testify, httptest, race detection
    - `python-patterns` — Python idioms, type hints, dataclasses/pydantic, async/await, context managers
    - `python-testing` — pytest fixtures, parametrize, conftest, pytest-cov, hypothesis, factory_boy
    - _Requirements: 6.25, 6.26, 6.27, 6.28_

  - [x] 18.2 Utworzenie skills: `cpp-coding-standards`, `cpp-testing`
    - `cpp-coding-standards` — C++ Core Guidelines, RAII, smart pointers, move semantics, const correctness
    - `cpp-testing` — GoogleTest, CMake/CTest, gmock, Google Benchmark, sanitizers (ASan, TSan, UBSan)
    - _Requirements: 6.29, 6.30_

- [x] 19. Skills — Grupa E: Framework-Specific (8 skills)
  - [x] 19.1 Utworzenie skills Django: `django-patterns`, `django-security`, `django-tdd`, `django-verification`
    - `django-patterns` — models, views (CBV/FBV), serializers (DRF), signals, middleware, admin, management commands
    - `django-security` — CSRF, XSS prevention, SQL injection prevention, auth backends, permissions
    - `django-tdd` — TestCase vs TransactionTestCase, factory_boy, API testing z DRF, fixtures
    - `django-verification` — manage.py check, migration check, collectstatic, security check, deployment checklist
    - _Requirements: 6.31, 6.32, 6.33, 6.34_

  - [x] 19.2 Utworzenie skills Spring Boot: `springboot-patterns`, `springboot-security`, `springboot-tdd`, `springboot-verification`
    - `springboot-patterns` — project structure, DI, REST controllers, service layer, repository pattern
    - `springboot-security` — Spring Security, JWT, OAuth2, method-level security, CORS, CSRF
    - `springboot-tdd` — JUnit 5, Mockito, MockMvc, @DataJpaTest, @WebMvcTest, Testcontainers
    - `springboot-verification` — actuator health checks, Gradle/Maven build, Checkstyle, SpotBugs
    - _Requirements: 6.35, 6.36, 6.37, 6.38_

- [x] 20. Skills — Grupa F: Database & Infrastructure (4 skills) + Grupa G: Advanced Patterns (3 skills)
  - [x] 20.1 Utworzenie skills DB/Infra: `java-coding-standards`, `jpa-patterns`, `postgres-patterns`, `database-migrations`
    - `java-coding-standards` — Java conventions, records, sealed classes, pattern matching, Optional, Stream API
    - `jpa-patterns` — entity mapping, lazy vs eager, N+1 prevention, criteria queries, second-level cache
    - `postgres-patterns` — EXPLAIN ANALYZE, index types, partitioning, CTEs, window functions, JSONB
    - `database-migrations` — Prisma, Drizzle, Django, golang-migrate, Flyway — safe migrations, zero-downtime, rollback
    - _Requirements: 6.39, 6.40, 6.41, 6.42_

  - [x] 20.2 Utworzenie skills Advanced: `content-hash-cache-pattern`, `cost-aware-llm-pipeline`, `regex-vs-llm-structured-text`
    - `content-hash-cache-pattern` — SHA-256 caching, cache invalidation, deduplication, incremental processing
    - `cost-aware-llm-pipeline` — model routing, budget tracking, token counting, batch processing
    - `regex-vs-llm-structured-text` — decision framework regex vs LLM, hybrid approaches, performance, cost
    - _Requirements: 6.43, 6.44, 6.45_

  - [ ]* 20.3 Testy property-based: walidacja schematu Skill SKILL.md (Property 3)
    - **Property 3: Skill SKILL.md schema validation**
    - **Validates: Requirements 1.6, 6.1–6.45**

  - [ ]* 20.4 Testy property-based: walidacja samowystarczalności skills (Property 10)
    - **Property 10: Skill self-containment**
    - **Validates: Requirements 15.2**

- [x] 21. Checkpoint — weryfikacja wszystkich skills i agentów
  - Upewnij się że wszystkie 45 katalogów skills mają poprawne SKILL.md i wszystkie 14 agentów mają poprawne YAML. Zapytaj użytkownika jeśli są wątpliwości.

- [x] 22. Hooks — automatyczne guardrails (11 plików JSON)
  - [x] 22.1 Utworzenie hooks bezpieczeństwa: `security-prewrite-check.json`, `env-file-protection.json`
    - `security-prewrite-check.json` — preToolUse, toolTypes: ["write"], askAgent: sprawdź brak hardcoded credentials, SQL injection, walidacja inputu
    - `env-file-protection.json` — preToolUse, toolTypes: ["write", "terminal"], askAgent: blokuj dodawanie .env do git
    - _Requirements: 7.1, 7.9_

  - [x] 22.2 Utworzenie hooks lintingu i typów: `lint-on-save.json`, `type-check-on-save.json`, `dockerfile-lint.json`
    - `lint-on-save.json` — fileEdited, patterns: ["*.ts", "*.tsx", "*.js", "*.jsx", "*.py"], runCommand: linter
    - `type-check-on-save.json` — fileEdited, patterns: ["*.ts", "*.tsx"], runCommand: tsc
    - `dockerfile-lint.json` — fileEdited, patterns: ["**/Dockerfile*"], runCommand: hadolint
    - Każdy hook z instrukcją instalacji narzędzia w description
    - _Requirements: 7.2, 7.4, 7.5, 14.2, 16.5_

  - [x] 22.3 Utworzenie hooks jakości i zależności: `tdd-guard.json`, `migration-safety.json`, `dependency-audit.json`
    - `tdd-guard.json` — fileEdited, patterns: ["src/**/*.ts", "src/**/*.tsx", "src/**/*.py", "src/**/*.go"], askAgent: sprawdź czy jest test
    - `migration-safety.json` — fileCreated, patterns: ["**/migrations/**", "**/migrate/**"], askAgent: sprawdź bezpieczeństwo migracji
    - `dependency-audit.json` — fileEdited, patterns: ["**/package.json", "**/requirements*.txt", "**/go.mod", "**/pyproject.toml"], askAgent: sprawdź bezpieczeństwo zależności
    - _Requirements: 7.3, 7.6, 7.7_

  - [x] 22.4 Utworzenie hooks workflow: `commit-message-check.json`, `post-task-summary.json`, `skill-auto-activate.json`
    - `commit-message-check.json` — preToolUse, toolTypes: ["terminal"], askAgent: weryfikuj conventional commits
    - `post-task-summary.json` — postTaskExecution, askAgent: generuj podsumowanie zadania
    - `skill-auto-activate.json` — fileEdited, patterns: ["**/*"], askAgent: sugeruj aktywację odpowiedniego skilla
    - _Requirements: 7.8, 7.10, 17.1_

  - [ ]* 22.5 Testy property-based: walidacja schematu Hook JSON (Property 4)
    - **Property 4: Hook JSON schema validation**
    - **Validates: Requirements 1.7, 7.1–7.10**

  - [ ]* 22.6 Testy property-based: walidacja niezależności hooks (Property 11)
    - **Property 11: Hook independence**
    - **Validates: Requirements 15.4**

  - [ ]* 22.7 Testy property-based: walidacja instrukcji instalacji w runCommand hooks (Property 8)
    - **Property 8: runCommand hooks include installation instructions**
    - **Validates: Requirements 14.2, 16.5**

- [x] 23. Konfiguracja MCP i Knowledge
  - [x] 23.1 Utworzenie `.kiro/settings/mcp.json` — konfiguracja serwerów MCP
    - Aktywne serwery: github, filesystem, memory, sequential-thinking, context7
    - Opcjonalne (zakomentowane z instrukcją): postgres, docker, supabase, vercel, railway
    - Credentials przez zmienne środowiskowe `${VAR_NAME}`, nigdy hardcoded
    - Komentarz ostrzegawczy: max 10 aktywnych serwerów, max 80 narzędzi
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5, 8.6, 8.7, 8.8, 20.1, 20.2, 20.3, 20.4, 20.5, 20.6_

  - [x] 23.2 Utworzenie plików knowledge: `lessons.md`, `session-context.md`
    - `.kiro/knowledge/lessons.md` — szablon lessons learned: data, kontekst, problem, rozwiązanie, wniosek
    - `.kiro/knowledge/session-context.md` — szablon session context: aktywny projekt, decyzje architektoniczne, TODO, następne kroki
    - _Requirements: 12.2, 12.4_

  - [ ]* 23.3 Testy property-based: walidacja bezpieczeństwa credentials MCP (Property 7)
    - **Property 7: MCP credential safety**
    - **Validates: Requirements 8.8**

- [x] 24. Dokumentacja
  - [x] 24.1 Utworzenie `.kiro/README.md` — opis struktury konfiguracji
    - Lista dostępnych agentów (14), skills (45), hooks (11), komend manualnych (32)
    - Opis jak używać: `#nazwa` dla komend, auto-aktywacja steering, hooks automatyczne
    - Hierarchia priorytetów: always > auto > manual
    - _Requirements: 14.1, 14.3, 14.4_

  - [x] 24.2 Utworzenie `.kiro/CONTRIBUTING.md` — instrukcje rozszerzania konfiguracji
    - Jak dodać nowy steering file (z frontmatter template)
    - Jak dodać nowego agenta (z YAML template)
    - Jak dodać nowy skill (z SKILL.md template)
    - Jak dodać nowy hook (z JSON template)
    - _Requirements: 15.5, 15.6_

- [x] 25. Integracja i walidacja końcowa
  - [x] 25.1 Walidacja spójności cross-references
    - Sprawdź że MCP server names w agentach odpowiadają kluczom w mcp.json
    - Sprawdź że skill names w skill-activation-map odpowiadają katalogom w skills/
    - Sprawdź że hook patterns używają prawidłowej składni glob
    - _Requirements: 14.3, 17.2, 17.3, 17.4, 17.5, 17.6_

  - [ ]* 25.2 Testy property-based: walidacja umieszczenia plików (Property 6)
    - **Property 6: Configuration file placement**
    - **Validates: Requirements 1.2, 16.2**

  - [ ]* 25.3 Testy property-based: walidacja kebab-case naming (Property 12)
    - **Property 12: Kebab-case naming convention**
    - **Validates: Requirements 1.2, 1.5, 1.6, 1.7**

- [x] 26. Final checkpoint — weryfikacja kompletności
  - Upewnij się że wszystkie 100+ plików istnieją, formaty są poprawne, testy przechodzą. Zapytaj użytkownika jeśli są wątpliwości.

## Notes

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie odwołuje się do konkretnych wymagań dla traceability
- Checkpointy (4, 13, 21, 26) zapewniają inkrementalną walidację
- Testy property-based walidują uniwersalne właściwości poprawności (12 properties z design)
- Język testów: TypeScript (vitest + fast-check)
- Istniejące pliki steering muszą być ROZSZERZONE (nie zastąpione) — zachowaj całą oryginalną zawartość
- Wszystkie zmiany TYLKO w katalogu `.kiro/` — nie dotykaj `projekt p2r/`, `guidance-for-kiro-with-amazon-bedrock/`, `.vscode/`
