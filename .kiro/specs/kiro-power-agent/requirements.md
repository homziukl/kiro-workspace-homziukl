# Requirements Document — Kiro Power Agent

## Wprowadzenie

Kiro Power Agent to kompleksowa konfiguracja multi-skill dla Kiro IDE, łącząca najlepsze praktyki z 5 czołowych repozytoriów GitHub dotyczących konfiguracji agentów AI (everything-claude-code, awesome-claude-code, SuperClaude, Claude Code Infrastructure Showcase, Trail of Bits Security Skills). Projekt obejmuje: pliki steering (reguły), agentów specjalistycznych, skills (umiejętności), hooks (automatyczne guardrails), komendy manualne, konfiguracje MCP oraz strategie zarządzania kontekstem — wszystko zaadaptowane do systemu konfiguracji Kiro IDE.

## Słownik

- **Steering_File**: Plik Markdown w `.kiro/steering/` z frontmatter YAML definiującym tryb włączenia (`inclusion: always|auto|manual` oraz opcjonalnie `globs` dla `auto`). Odpowiednik reguł z `.claude/rules/`
- **Agent**: Plik YAML w `.kiro/agents/` definiujący specjalistycznego subagenta z system promptem, modelem, narzędziami i opcjonalnie MCP. Odpowiednik agentów z `.claude/agents/`
- **Skill**: Plik SKILL.md w `.kiro/skills/{nazwa}/` w formacie agentskills.io, definiujący konkretną umiejętność agenta z instrukcjami, przykładami i kontekstem
- **Hook**: Plik JSON w `.kiro/hooks/` definiujący automatyczną akcję wyzwalaną zdarzeniem (fileEdited, fileCreated, preToolUse, postToolUse, promptSubmit, agentStop itp.)
- **MCP_Config**: Plik JSON w `.kiro/settings/mcp.json` konfigurujący serwery Model Context Protocol
- **Manual_Command**: Steering file z `inclusion: manual` wywoływany przez `#` w czacie Kiro — odpowiednik slash commands
- **Guardrail**: Automatyczny hook sprawdzający jakość/bezpieczeństwo kodu przed lub po operacji agenta
- **Context_Strategy**: Strategia zarządzania kontekstem tokena — optymalizacja ilości informacji przekazywanych agentowi
- **EARS_Pattern**: Wzorzec wymagań (Ubiquitous, Event-driven, State-driven, Unwanted event, Optional feature, Complex)
- **Workspace**: Katalog główny projektu użytkownika zawierający `.kiro/`

---

## Wymagania

### Requirement 1: Struktura katalogów i organizacja plików

**User Story:** Jako programista, chcę mieć uporządkowaną strukturę katalogów `.kiro/`, aby łatwo nawigować i zarządzać konfiguracją agenta.

#### Acceptance Criteria

1. THE Workspace SHALL zawierać następującą strukturę katalogów: `.kiro/steering/`, `.kiro/agents/`, `.kiro/skills/`, `.kiro/hooks/`, `.kiro/settings/`
2. WHEN nowy plik konfiguracyjny jest tworzony, THE Workspace SHALL umieszczać go w odpowiednim podkatalogu zgodnie z jego typem (steering, agent, skill, hook, setting)
3. THE Steering_File SHALL zawierać frontmatter YAML z polem `inclusion` o wartości `always`, `auto` lub `manual`
4. WHERE Steering_File ma `inclusion: auto`, THE Steering_File SHALL zawierać pole `globs` z wzorcami plików do dopasowania
5. THE Agent SHALL być zdefiniowany jako plik YAML w `.kiro/agents/` z polami: system prompt, tools, description, oraz opcjonalnie model i MCP
6. THE Skill SHALL być zdefiniowany jako plik SKILL.md w `.kiro/skills/{nazwa-skilla}/` zgodnie z formatem agentskills.io
7. THE Hook SHALL być zdefiniowany jako plik JSON w `.kiro/hooks/` z polami: name, description, when (type + patterns/toolTypes), then (type + command/prompt)

---

### Requirement 2: Rozszerzenie istniejących plików steering

**User Story:** Jako programista, chcę aby moje istniejące 11 plików steering zostało wzbogacone o najlepsze praktyki z analizowanych repozytoriów, bez utraty obecnej zawartości.

#### Acceptance Criteria

1. THE Steering_File SHALL zachować całą istniejącą zawartość plików: coding-standards.md, databases.md, innovation.md, mobile-development.md, networking.md, python-development.md, security.md, style.md, tampermonkey.md, testing.md, web-development.md
2. WHEN istniejący Steering_File jest aktualizowany, THE Steering_File SHALL dodać frontmatter YAML z odpowiednim trybem inclusion (always dla coding-standards, security, style; auto z globs dla plików specyficznych językowo)
3. THE coding-standards.md SHALL zostać wzbogacony o sekcje: git workflow (conventional commits, branch strategy), code review checklist, performance patterns, oraz wzorce hooks z everything-claude-code
4. THE security.md SHALL zostać wzbogacony o sekcje: OWASP Top 10 checklist, CodeQL integration patterns, Semgrep rules reference, supply chain security, oraz secrets scanning — na podstawie Trail of Bits Security Skills
5. THE testing.md SHALL zostać wzbogacony o sekcje: TDD workflow (Red-Green-Refactor z enforcement), property-based testing patterns, mutation testing, test doubles hierarchy, oraz E2E testing patterns
6. THE python-development.md SHALL zostać wzbogacony o sekcje: Django patterns, FastAPI advanced patterns, async patterns, type checking (mypy/pyright), oraz packaging best practices
7. THE web-development.md SHALL zostać wzbogacony o sekcje: React Server Components patterns, Next.js App Router advanced patterns, state management comparison, oraz performance optimization (Core Web Vitals)
8. THE databases.md SHALL zostać wzbogacony o sekcje: migration strategies, query optimization patterns, connection pooling, replication patterns, oraz backup/recovery procedures

---

### Requirement 3: Nowe pliki steering — domeny techniczne

**User Story:** Jako programista pracujący z wieloma technologiami, chcę mieć pliki steering pokrywające dodatkowe domeny techniczne, których brakuje w obecnej konfiguracji.

#### Acceptance Criteria

1. THE Steering_File `golang-patterns.md` SHALL zawierać: idiomy Go, error handling patterns, concurrency (goroutines/channels), project layout, testing patterns, oraz linting (golangci-lint) — z inclusion auto i globs `["**/*.go", "**/go.mod"]`
2. THE Steering_File `typescript-advanced.md` SHALL zawierać: zaawansowane typy (generics, conditional types, mapped types), strict mode patterns, monorepo patterns, oraz build optimization — z inclusion auto i globs `["**/*.ts", "**/*.tsx", "**/tsconfig.json"]`
3. THE Steering_File `docker-patterns.md` SHALL zawierać: multi-stage builds, security hardening, compose patterns, health checks, layer optimization, oraz .dockerignore best practices — z inclusion auto i globs `["**/Dockerfile*", "**/docker-compose*.yml", "**/.dockerignore"]`
4. THE Steering_File `api-design.md` SHALL zawierać: REST conventions, GraphQL schema design, gRPC patterns, API versioning, pagination strategies, error response formats, rate limiting, oraz OpenAPI/Swagger — z inclusion auto i globs `["**/routes/**", "**/api/**", "**/controllers/**", "**/resolvers/**"]`
5. THE Steering_File `ci-cd-patterns.md` SHALL zawierać: GitHub Actions workflows, pipeline design, deployment strategies (blue-green, canary, rolling), environment management, secrets handling, oraz artifact management — z inclusion auto i globs `["**/.github/workflows/**", "**/Jenkinsfile", "**/.gitlab-ci.yml"]`
6. THE Steering_File `terraform-iac.md` SHALL zawierać: module structure, state management, provider patterns, resource naming, security groups, oraz drift detection — z inclusion auto i globs `["**/*.tf", "**/*.tfvars", "**/terraform/**"]`
7. THE Steering_File `springboot-patterns.md` SHALL zawierać: project structure, dependency injection, REST controllers, JPA/Hibernate patterns, security configuration, testing (JUnit/Mockito), oraz actuator monitoring — z inclusion auto i globs `["**/pom.xml", "**/build.gradle", "**/*.java", "**/*.kt"]`

---

### Requirement 4: Pliki steering — komendy manualne (slash commands)

**User Story:** Jako programista, chcę mieć dostęp do komend manualnych wywoływanych przez `#` w czacie Kiro, które uruchamiają specjalistyczne workflow.

#### Acceptance Criteria

**Grupa A — Core Workflow Commands (odpowiedniki z everything-claude-code)**

1. THE Manual_Command `plan.md` SHALL definiować workflow planowania projektu: analiza wymagań, dekompozycja na zadania, estymacja, identyfikacja ryzyk — z inclusion manual
2. THE Manual_Command `tdd.md` SHALL definiować workflow TDD: napisz failing test, implementuj minimalny kod, refaktoruj, powtórz — z inclusion manual
3. THE Manual_Command `code-review.md` SHALL definiować checklist code review: czytelność, bezpieczeństwo, wydajność, testy, edge cases, nazewnictwo — z inclusion manual
4. THE Manual_Command `refactor.md` SHALL definiować workflow refaktoryzacji: identyfikacja code smells, plan zmian, refaktor z zachowaniem testów, weryfikacja — z inclusion manual
5. THE Manual_Command `security-audit.md` SHALL definiować workflow audytu bezpieczeństwa: OWASP checklist, dependency scan, secrets scan, code patterns review — z inclusion manual
6. THE Manual_Command `e2e-test.md` SHALL definiować workflow tworzenia testów E2E: identyfikacja krytycznych ścieżek, Page Object Model, stabilne selektory, retry logic — z inclusion manual
7. THE Manual_Command `debug.md` SHALL definiować systematyczny workflow debugowania: reprodukcja, izolacja, analiza root cause, fix, weryfikacja, regression test — z inclusion manual
8. THE Manual_Command `build-fix.md` SHALL definiować workflow naprawy błędów budowania: analiza error log, identyfikacja root cause, fix, weryfikacja build, regression check — z inclusion manual

**Grupa B — Agent Lifecycle Commands (z everything-claude-code)**

9. THE Manual_Command `learn.md` SHALL definiować workflow continuous learning: analiza nowych wzorców w kodzie, ekstrakcja lessons learned, aktualizacja steering files — z inclusion manual
10. THE Manual_Command `learn-eval.md` SHALL definiować workflow ekstrakcji i ewaluacji wzorców: extract patterns, evaluate quality, save only high-confidence patterns — z inclusion manual
11. THE Manual_Command `verify.md` SHALL definiować verification loop: uruchom testy, sprawdź linting, sprawdź typy, sprawdź bezpieczeństwo, raportuj wyniki — z inclusion manual
12. THE Manual_Command `checkpoint.md` SHALL definiować workflow checkpoint: podsumowanie stanu pracy, zapisanie kontekstu, lista TODO, następne kroki — z inclusion manual
13. THE Manual_Command `eval.md` SHALL definiować workflow ewaluacji: evaluate code against specific criteria, grading (pass/fail/partial), detailed feedback — z inclusion manual

**Grupa C — Architecture & Documentation Commands**

14. THE Manual_Command `architect.md` SHALL definiować workflow projektowania architektury: analiza wymagań, wybór wzorców, diagram komponentów, definicja interfejsów, plan implementacji — z inclusion manual
15. THE Manual_Command `optimize.md` SHALL definiować workflow optymalizacji wydajności: profiling, identyfikacja bottlenecks, plan optymalizacji, implementacja, benchmarking — z inclusion manual
16. THE Manual_Command `doc-update.md` SHALL definiować workflow aktualizacji dokumentacji: identyfikacja outdated docs, synchronizacja z kodem, generowanie API docs, aktualizacja README — z inclusion manual
17. THE Manual_Command `test-coverage.md` SHALL definiować workflow analizy pokrycia testami: uruchom testy z coverage, zidentyfikuj niepokryte ścieżki, zaproponuj brakujące testy, raportuj metryki — z inclusion manual

**Grupa D — Multi-Agent Orchestration Commands (z everything-claude-code)**

18. THE Manual_Command `orchestrate.md` SHALL definiować workflow multi-agent coordination: dekompozycja zadania, delegacja do subagentów, agregacja wyników, conflict resolution — z inclusion manual
19. THE Manual_Command `multi-plan.md` SHALL definiować workflow multi-agent task decomposition: analiza złożonego zadania, podział na niezależne podzadania, przypisanie do agentów, synchronizacja — z inclusion manual
20. THE Manual_Command `multi-execute.md` SHALL definiować workflow orchestrated multi-agent execution: równoległa praca agentów, monitoring postępu, merge wyników, walidacja spójności — z inclusion manual
21. THE Manual_Command `multi-backend.md` SHALL definiować workflow backend multi-service orchestration: API + database + cache + queue, integration testing, deployment coordination — z inclusion manual
22. THE Manual_Command `multi-frontend.md` SHALL definiować workflow frontend multi-service orchestration: components + state + API integration + E2E, visual regression, performance budgets — z inclusion manual

**Grupa E — Language-Specific Commands (z everything-claude-code)**

23. THE Manual_Command `go-review.md` SHALL definiować workflow Go code review: Go idioms check, error handling, goroutine safety, interface compliance, linting — z inclusion manual
24. THE Manual_Command `go-test.md` SHALL definiować workflow Go TDD: table-driven tests, benchmarks, race detection, coverage — z inclusion manual
25. THE Manual_Command `go-build.md` SHALL definiować workflow naprawy Go build errors: module resolution, dependency conflicts, CGO issues — z inclusion manual
26. THE Manual_Command `python-review.md` SHALL definiować workflow Python code review: PEP 8, type hints, async patterns, security (bandit), Django/FastAPI best practices — z inclusion manual

**Grupa F — Knowledge Management Commands (z everything-claude-code)**

27. THE Manual_Command `skill-create.md` SHALL definiować workflow generowania skills z git history: analiza commitów, ekstrakcja wzorców, generowanie SKILL.md, walidacja — z inclusion manual
28. THE Manual_Command `instinct-status.md` SHALL definiować workflow wyświetlania learned instincts: lista instynktów z confidence score, kategorie, data ostatniej aktualizacji — z inclusion manual
29. THE Manual_Command `instinct-import.md` SHALL definiować workflow importu instynktów: import z pliku, merge z istniejącymi, conflict resolution, walidacja — z inclusion manual
30. THE Manual_Command `instinct-export.md` SHALL definiować workflow eksportu instynktów: export do pliku, filtrowanie po confidence, format sharing — z inclusion manual
31. THE Manual_Command `evolve.md` SHALL definiować workflow ewolucji instynktów w skills: clustering related instincts, generowanie SKILL.md, walidacja jakości — z inclusion manual
32. THE Manual_Command `sessions.md` SHALL definiować workflow zarządzania sesjami: historia sesji, przywracanie kontekstu, porównanie sesji, cleanup — z inclusion manual

---


### Requirement 5: Agenci specjalistyczni

**User Story:** Jako programista, chcę mieć dostęp do specjalistycznych agentów AI, z których każdy jest ekspertem w konkretnej domenie, aby uzyskać najlepszą pomoc w danym kontekście.

#### Acceptance Criteria

1. THE Agent `planner.yaml` SHALL definiować agenta planowania z system promptem zawierającym: dekompozycja zadań, estymacja złożoności, identyfikacja zależności, tworzenie roadmapy, oraz priorytetyzacja — z dostępem do narzędzi plikowych i wyszukiwania
2. THE Agent `architect.yaml` SHALL definiować agenta architektury z system promptem zawierającym: wzorce projektowe, analiza trade-offs, projektowanie interfejsów, diagramy komponentów, oraz skalowalnośc — z dostępem do narzędzi plikowych i wyszukiwania
3. THE Agent `tdd-guide.yaml` SHALL definiować agenta TDD z system promptem zawierającym: Red-Green-Refactor cycle, test-first approach, test doubles strategy, coverage analysis, oraz property-based testing — z dostępem do narzędzi plikowych, wyszukiwania i terminala
4. THE Agent `code-reviewer.yaml` SHALL definiować agenta code review z system promptem zawierającym: checklist jakości kodu, identyfikacja code smells, sugestie refaktoryzacji, sprawdzanie edge cases, oraz weryfikacja testów — z dostępem do narzędzi plikowych i wyszukiwania
5. THE Agent `security-reviewer.yaml` SHALL definiować agenta bezpieczeństwa z system promptem zawierającym: OWASP Top 10, analiza podatności, secrets detection, dependency audit, CodeQL patterns, Semgrep rules — z dostępem do narzędzi plikowych, wyszukiwania i terminala
6. THE Agent `build-error-resolver.yaml` SHALL definiować agenta naprawy błędów budowania z system promptem zawierającym: analiza stack trace, identyfikacja dependency conflicts, fix compilation errors, resolve configuration issues — z dostępem do narzędzi plikowych, wyszukiwania i terminala
7. THE Agent `refactor-cleaner.yaml` SHALL definiować agenta refaktoryzacji z system promptem zawierającym: identyfikacja dead code, uproszczenie złożoności, ekstrakcja funkcji/klas, poprawa nazewnictwa, eliminacja duplikacji — z dostępem do narzędzi plikowych i wyszukiwania
8. THE Agent `doc-updater.yaml` SHALL definiować agenta dokumentacji z system promptem zawierającym: synchronizacja docs z kodem, generowanie docstringów, aktualizacja README, tworzenie API reference, changelog management — z dostępem do narzędzi plikowych i wyszukiwania
9. THE Agent `database-reviewer.yaml` SHALL definiować agenta baz danych z system promptem zawierającym: query optimization, schema review, migration safety, index analysis, N+1 detection, connection pooling — z dostępem do narzędzi plikowych i wyszukiwania
10. THE Agent `devops-engineer.yaml` SHALL definiować agenta DevOps z system promptem zawierającym: Docker optimization, CI/CD pipeline design, infrastructure as code, monitoring setup, deployment strategies — z dostępem do narzędzi plikowych, wyszukiwania i terminala
11. THE Agent `e2e-runner.yaml` SHALL definiować agenta testów E2E z system promptem zawierającym: Playwright/Cypress patterns, Page Object Model, test stability, visual regression, accessibility testing — z dostępem do narzędzi plikowych, wyszukiwania i terminala
12. THE Agent `go-reviewer.yaml` SHALL definiować agenta Go code review z system promptem zawierającym: Go idioms, error handling patterns, goroutine safety, interface design, linting (golangci-lint) — z dostępem do narzędzi plikowych, wyszukiwania i terminala
13. THE Agent `go-build-resolver.yaml` SHALL definiować agenta naprawy błędów budowania Go z system promptem zawierającym: module resolution, dependency conflicts, CGO issues, cross-compilation — z dostępem do narzędzi plikowych, wyszukiwania i terminala
14. THE Agent `python-reviewer.yaml` SHALL definiować agenta Python code review z system promptem zawierającym: PEP 8, type hints, async patterns, Django/FastAPI best practices, security (bandit) — z dostępem do narzędzi plikowych, wyszukiwania i terminala

---

### Requirement 6: Skills (umiejętności agenta)

**User Story:** Jako programista, chcę aby agent posiadał zdefiniowane skills w formacie agentskills.io, które dostarczają szczegółowe instrukcje dla konkretnych zadań technicznych.

#### Acceptance Criteria

**Grupa A — Core Engineering Skills (z everything-claude-code)**

1. THE Skill `coding-standards` SHALL zawierać SKILL.md z instrukcjami: konwencje nazewnictwa, formatowanie kodu, struktura plików, importy, komentarze, obsługa błędów — dla JavaScript/TypeScript, Python i Go
2. THE Skill `tdd-workflow` SHALL zawierać SKILL.md z instrukcjami: Red-Green-Refactor cycle, pisanie testów przed kodem, minimalna implementacja, refaktoryzacja z zielonymi testami, coverage targets (80%+)
3. THE Skill `security-review` SHALL zawierać SKILL.md z instrukcjami: OWASP Top 10 checklist, input validation, authentication/authorization patterns, secrets management, dependency scanning, CSP headers
4. THE Skill `code-review` SHALL zawierać SKILL.md z instrukcjami: review checklist (czytelność, wydajność, bezpieczeństwo, testy), identyfikacja code smells, sugestie poprawek, severity levels
5. THE Skill `api-design` SHALL zawierać SKILL.md z instrukcjami: REST conventions, error handling, pagination, versioning, authentication, rate limiting, documentation (OpenAPI)
6. THE Skill `database-patterns` SHALL zawierać SKILL.md z instrukcjami: schema design, migration safety, query optimization, indexing strategy, N+1 prevention, transaction management
7. THE Skill `docker-patterns` SHALL zawierać SKILL.md z instrukcjami: multi-stage builds, security hardening, compose orchestration, health checks, layer caching, resource limits, networking, volumes
8. THE Skill `frontend-patterns` SHALL zawierać SKILL.md z instrukcjami: component architecture, state management, performance optimization (lazy loading, memoization), accessibility, responsive design — React/Next.js focus
9. THE Skill `backend-patterns` SHALL zawierać SKILL.md z instrukcjami: middleware pipeline, error handling, logging, caching strategy, background jobs, graceful shutdown
10. THE Skill `git-workflow` SHALL zawierać SKILL.md z instrukcjami: conventional commits, branch strategy (trunk-based/gitflow), PR templates, merge strategies, conflict resolution
11. THE Skill `performance-optimization` SHALL zawierać SKILL.md z instrukcjami: profiling techniques, caching layers, lazy loading, bundle optimization, database query optimization, CDN strategy
12. THE Skill `e2e-testing` SHALL zawierać SKILL.md z instrukcjami: Playwright/Cypress setup, Page Object Model, stable selectors (data-testid), retry logic, visual regression, CI integration
13. THE Skill `deployment-patterns` SHALL zawierać SKILL.md z instrukcjami: blue-green deployment, canary releases, rolling updates, rollback procedures, health checks, monitoring setup

**Grupa B — Agent Workflow Skills (z everything-claude-code + awesome-claude-code)**

14. THE Skill `continuous-learning` SHALL zawierać SKILL.md z instrukcjami: pattern extraction z kodu, lessons learned tracking, steering file updates, knowledge base maintenance
15. THE Skill `continuous-learning-v2` SHALL zawierać SKILL.md z instrukcjami: instinct-based learning z confidence scoring, import/export instynktów, ewolucja instynktów w skills, automatyczna ekstrakcja wzorców z sesji
16. THE Skill `verification-loop` SHALL zawierać SKILL.md z instrukcjami: test execution, lint check, type check, security scan, build verification, regression detection — pełny pipeline weryfikacji
17. THE Skill `eval-harness` SHALL zawierać SKILL.md z instrukcjami: eval-driven development, checkpoint vs continuous evals, grader types (exact match, LLM-as-judge, custom), pass@k metrics, test harness setup
18. THE Skill `strategic-compact` SHALL zawierać SKILL.md z instrukcjami: kiedy kompaktować kontekst (po research, po milestone, po debugowaniu), kiedy NIE kompaktować (mid-implementation), decision guide dla optymalnego momentu
19. THE Skill `iterative-retrieval` SHALL zawierać SKILL.md z instrukcjami: progressive context refinement dla subagentów, wieloetapowe pobieranie kontekstu, priorytetyzacja informacji, redukcja szumu
20. THE Skill `search-first` SHALL zawierać SKILL.md z instrukcjami: research-before-coding workflow, przeszukaj codebase przed implementacją, zidentyfikuj istniejące wzorce, unikaj duplikacji
21. THE Skill `skill-stocktake` SHALL zawierać SKILL.md z instrukcjami: audyt jakości skills i commands, identyfikacja outdated/redundant skills, walidacja SKILL.md format, raport stanu

**Grupa C — Security Skills (z Trail of Bits + everything-claude-code)**

22. THE Skill `codeql-analysis` SHALL zawierać SKILL.md z instrukcjami: CodeQL query writing, variant analysis, taint tracking, security patterns, custom queries — na podstawie Trail of Bits Security Skills
23. THE Skill `semgrep-rules` SHALL zawierać SKILL.md z instrukcjami: custom rule writing, pattern matching, autofix rules, CI integration, rule testing — na podstawie Trail of Bits Security Skills
24. THE Skill `security-scan` SHALL zawierać SKILL.md z instrukcjami: kompleksowy security audit konfiguracji agenta, secrets detection (14 patterns), permission auditing, hook injection analysis, MCP server risk profiling

**Grupa D — Language-Specific Skills (z everything-claude-code)**

25. THE Skill `golang-patterns` SHALL zawierać SKILL.md z instrukcjami: Go idioms, error handling (errors.Is/As, wrapping), project layout (cmd/internal/pkg), interface design, dependency injection
26. THE Skill `golang-testing` SHALL zawierać SKILL.md z instrukcjami: table-driven tests, benchmarks, fuzzing, testify assertions, httptest, mock generation, race detection
27. THE Skill `python-patterns` SHALL zawierać SKILL.md z instrukcjami: Python idioms, type hints, dataclasses/pydantic, async/await patterns, context managers, generators, pathlib
28. THE Skill `python-testing` SHALL zawierać SKILL.md z instrukcjami: pytest fixtures, parametrize, conftest, pytest-cov, pytest-asyncio, hypothesis (property-based), factory_boy
29. THE Skill `cpp-coding-standards` SHALL zawierać SKILL.md z instrukcjami: C++ Core Guidelines, RAII, smart pointers, move semantics, const correctness, template patterns
30. THE Skill `cpp-testing` SHALL zawierać SKILL.md z instrukcjami: GoogleTest, CMake/CTest, mocking (gmock), benchmarking (Google Benchmark), sanitizers (ASan, TSan, UBSan)

**Grupa E — Framework-Specific Skills (z everything-claude-code)**

31. THE Skill `django-patterns` SHALL zawierać SKILL.md z instrukcjami: Django models, views (CBV/FBV), serializers (DRF), signals, middleware, admin customization, management commands
32. THE Skill `django-security` SHALL zawierać SKILL.md z instrukcjami: Django security best practices, CSRF protection, XSS prevention, SQL injection prevention, authentication backends, permissions
33. THE Skill `django-tdd` SHALL zawierać SKILL.md z instrukcjami: Django TDD workflow, TestCase vs TransactionTestCase, factory_boy, API testing z DRF, fixture management
34. THE Skill `django-verification` SHALL zawierać SKILL.md z instrukcjami: Django verification loops, manage.py check, migration check, collectstatic, security check, deployment checklist
35. THE Skill `springboot-patterns` SHALL zawierać SKILL.md z instrukcjami: Spring Boot project structure, dependency injection, REST controllers, service layer, repository pattern, configuration
36. THE Skill `springboot-security` SHALL zawierać SKILL.md z instrukcjami: Spring Security configuration, JWT authentication, OAuth2, method-level security, CORS, CSRF
37. THE Skill `springboot-tdd` SHALL zawierać SKILL.md z instrukcjami: JUnit 5, Mockito, MockMvc, @DataJpaTest, @WebMvcTest, Testcontainers, integration testing
38. THE Skill `springboot-verification` SHALL zawierać SKILL.md z instrukcjami: Spring Boot verification loops, actuator health checks, Gradle/Maven build verification, Checkstyle, SpotBugs

**Grupa F — Database & Infrastructure Skills (z everything-claude-code)**

39. THE Skill `java-coding-standards` SHALL zawierać SKILL.md z instrukcjami: Java conventions, records, sealed classes, pattern matching, Optional usage, Stream API, effective Java patterns
40. THE Skill `jpa-patterns` SHALL zawierać SKILL.md z instrukcjami: JPA/Hibernate entity mapping, lazy vs eager loading, N+1 prevention (JOIN FETCH, EntityGraph), criteria queries, second-level cache
41. THE Skill `postgres-patterns` SHALL zawierać SKILL.md z instrukcjami: PostgreSQL optimization, EXPLAIN ANALYZE, index types (B-tree, GIN, GiST), partitioning, CTEs, window functions, JSONB queries
42. THE Skill `database-migrations` SHALL zawierać SKILL.md z instrukcjami: migration patterns dla Prisma, Drizzle, Django, Go (golang-migrate), Flyway — safe migrations, zero-downtime, rollback strategies

**Grupa G — Advanced Pattern Skills (z everything-claude-code + awesome-claude-code)**

43. THE Skill `content-hash-cache-pattern` SHALL zawierać SKILL.md z instrukcjami: SHA-256 content hash caching dla file processing, cache invalidation strategies, deduplication, incremental processing
44. THE Skill `cost-aware-llm-pipeline` SHALL zawierać SKILL.md z instrukcjami: LLM cost optimization, model routing (cheap model first, expensive for complex), budget tracking, token counting, batch processing
45. THE Skill `regex-vs-llm-structured-text` SHALL zawierać SKILL.md z instrukcjami: decision framework kiedy użyć regex vs LLM do parsowania tekstu, hybrid approaches, performance comparison, cost analysis

---

### Requirement 7: Hooks — automatyczne guardrails

**User Story:** Jako programista, chcę aby Kiro automatycznie sprawdzał jakość i bezpieczeństwo kodu przy każdej operacji, bez konieczności ręcznego wywoływania komend.

#### Acceptance Criteria

1. THE Hook `security-prewrite-check.json` SHALL uruchamiać sprawdzenie bezpieczeństwa (askAgent) przed każdą operacją zapisu, weryfikując: brak hardcoded credentials, brak SQL injection, walidacja inputu, brak logowania wrażliwych danych — z when type `preToolUse` i toolTypes `["write"]`
2. THE Hook `lint-on-save.json` SHALL uruchamiać linter (runCommand) po edycji plików TypeScript, JavaScript i Python — z when type `fileEdited` i patterns `["*.ts", "*.tsx", "*.js", "*.jsx", "*.py"]`
3. THE Hook `tdd-guard.json` SHALL sprawdzać (askAgent) czy zmiana w pliku źródłowym ma odpowiadający test, i sugerować napisanie testu jeśli brakuje — z when type `fileEdited` i patterns `["src/**/*.ts", "src/**/*.tsx", "src/**/*.py", "src/**/*.go"]`
4. THE Hook `type-check-on-save.json` SHALL uruchamiać sprawdzenie typów (runCommand) po edycji plików TypeScript — z when type `fileEdited` i patterns `["*.ts", "*.tsx"]`
5. THE Hook `dockerfile-lint.json` SHALL uruchamiać hadolint (runCommand) po edycji Dockerfile — z when type `fileEdited` i patterns `["**/Dockerfile*"]`
6. THE Hook `migration-safety.json` SHALL sprawdzać (askAgent) bezpieczeństwo migracji bazy danych po utworzeniu pliku migracji — z when type `fileCreated` i patterns `["**/migrations/**", "**/migrate/**"]`
7. THE Hook `dependency-audit.json` SHALL sprawdzać (askAgent) bezpieczeństwo nowych zależności po modyfikacji plików package.json, requirements.txt, go.mod — z when type `fileEdited` i patterns `["**/package.json", "**/requirements*.txt", "**/go.mod", "**/pyproject.toml"]`
8. THE Hook `commit-message-check.json` SHALL weryfikować (askAgent) format conventional commits przed operacją git commit — z when type `preToolUse` i toolTypes `["terminal"]`
9. THE Hook `env-file-protection.json` SHALL blokować (askAgent) próby dodania plików .env do git lub logowania ich zawartości — z when type `preToolUse` i toolTypes `["write", "terminal"]`
10. THE Hook `post-task-summary.json` SHALL generować (askAgent) krótkie podsumowanie wykonanego zadania po zakończeniu task execution — z when type `postTaskExecution`

---

### Requirement 8: Konfiguracja MCP (Model Context Protocol)

**User Story:** Jako programista, chcę mieć skonfigurowane serwery MCP dla najczęściej używanych narzędzi i platform, aby agent miał dostęp do zewnętrznych zasobów.

#### Acceptance Criteria

1. THE MCP_Config SHALL być zdefiniowany w pliku `.kiro/settings/mcp.json` w formacie JSON z kluczem `mcpServers`
2. THE MCP_Config SHALL zawierać konfigurację serwera `github` do interakcji z repozytoriami GitHub (issues, PRs, code search)
3. THE MCP_Config SHALL zawierać konfigurację serwera `filesystem` do zaawansowanych operacji na systemie plików
4. THE MCP_Config SHALL zawierać konfigurację serwera `memory` do persystencji kontekstu między sesjami
5. WHERE użytkownik korzysta z PostgreSQL, THE MCP_Config SHALL zawierać konfigurację serwera `postgres` do bezpośredniej interakcji z bazą danych
6. WHERE użytkownik korzysta z Docker, THE MCP_Config SHALL zawierać konfigurację serwera `docker` do zarządzania kontenerami
7. THE MCP_Config SHALL zawierać komentarze opisujące jak skonfigurować każdy serwer z odpowiednimi zmiennymi środowiskowymi
8. IF serwer MCP wymaga credentials, THEN THE MCP_Config SHALL odwoływać się do zmiennych środowiskowych zamiast hardcoded wartości

---

### Requirement 9: Strategie zarządzania kontekstem i tokenami

**User Story:** Jako programista, chcę aby konfiguracja agenta była zoptymalizowana pod kątem efektywnego wykorzystania okna kontekstowego, aby agent działał szybko i precyzyjnie.

#### Acceptance Criteria

1. THE Steering_File `context-strategy.md` SHALL definiować strategię zarządzania kontekstem: priorytetyzacja plików, lazy loading kontekstu, kompaktowanie informacji — z inclusion always
2. WHEN Steering_File ma inclusion `auto`, THE Steering_File SHALL być ładowany tylko gdy edytowane pliki pasują do zdefiniowanych globs — minimalizując zużycie tokenów
3. THE Steering_File `context-strategy.md` SHALL zawierać instrukcje dla agenta: preferuj readCode nad readFile, używaj selektorów AST zamiast czytania całych plików, grupuj odczyty wielu plików
4. THE Steering_File `context-strategy.md` SHALL zawierać strategię kompaktowania: podsumowuj długie wyniki, wycinaj nieistotne fragmenty, priorytetyzuj kod nad komentarzami w dużych plikach
5. THE Steering_File `context-strategy.md` SHALL zawierać instrukcje dotyczące session persistence: zapisuj kluczowe decyzje, kontekst architektoniczny i lessons learned do plików referencyjnych

---

### Requirement 10: Steering file — wzorce agentowe i orkiestracja

**User Story:** Jako programista, chcę aby agent stosował sprawdzone wzorce pracy (RIPER, verification loop, orchestration), aby dostarczał spójne i wysokiej jakości wyniki.

#### Acceptance Criteria

1. THE Steering_File `agent-patterns.md` SHALL definiować wzorzec RIPER (Research → Innovate → Plan → Execute → Review) jako domyślny workflow dla złożonych zadań — z inclusion always
2. THE Steering_File `agent-patterns.md` SHALL definiować verification loop: po każdej znaczącej zmianie uruchom testy, sprawdź linting, sprawdź typy, zweryfikuj bezpieczeństwo
3. THE Steering_File `agent-patterns.md` SHALL definiować wzorzec orkiestracji: dla dużych zadań dekomponuj na podzadania, deleguj do odpowiednich agentów specjalistycznych, agreguj wyniki
4. THE Steering_File `agent-patterns.md` SHALL definiować wzorzec introspection z SuperClaude: agent analizuje własne decyzje, identyfikuje potencjalne problemy, proponuje alternatywy przed implementacją
5. THE Steering_File `agent-patterns.md` SHALL definiować wzorzec checkpoint: co 4-5 kroków agent podsumowuje postęp, zapisuje stan, identyfikuje następne kroki
6. THE Steering_File `agent-patterns.md` SHALL definiować strategię fail-fast: jeśli podejście nie działa po 2-3 próbach, zmień strategię zamiast powtarzać te same kroki

---

### Requirement 11: Steering file — bezpieczeństwo zaawansowane (Trail of Bits)

**User Story:** Jako programista dbający o bezpieczeństwo, chcę mieć zaawansowane reguły bezpieczeństwa oparte na Trail of Bits Security Skills, aby agent wykrywał subtelne podatności.

#### Acceptance Criteria

1. THE Steering_File `security-advanced.md` SHALL zawierać sekcję CodeQL patterns: taint tracking, data flow analysis, security queries dla common vulnerabilities — z inclusion auto i globs `["**/*.ts", "**/*.js", "**/*.py", "**/*.java", "**/*.go"]`
2. THE Steering_File `security-advanced.md` SHALL zawierać sekcję Semgrep rules: custom rule patterns dla OWASP Top 10, autofix suggestions, CI integration patterns
3. THE Steering_File `security-advanced.md` SHALL zawierać sekcję variant analysis: identyfikacja wariantów znanych podatności w kodzie, pattern matching dla similar bugs
4. THE Steering_File `security-advanced.md` SHALL zawierać sekcję differential code review: porównanie zmian z perspektywy bezpieczeństwa, identyfikacja nowych attack surfaces
5. THE Steering_File `security-advanced.md` SHALL zawierać sekcję supply chain security: dependency pinning, lockfile verification, typosquatting detection, license compliance
6. THE Steering_File `security-advanced.md` SHALL zawierać sekcję fix verification: po naprawie podatności weryfikuj że fix jest kompletny, nie wprowadza regresji, i pokrywa wszystkie warianty

---

### Requirement 12: Steering file — continuous learning i session persistence

**User Story:** Jako programista, chcę aby agent uczył się z moich projektów i zachowywał kontekst między sesjami, aby z czasem stawał się coraz bardziej pomocny.

#### Acceptance Criteria

1. THE Steering_File `continuous-learning.md` SHALL definiować mechanizm ekstrakcji wzorców: agent identyfikuje powtarzające się patterns w kodzie i proponuje dodanie ich do steering files — z inclusion always
2. THE Steering_File `continuous-learning.md` SHALL definiować format lessons learned: data, kontekst, problem, rozwiązanie, wniosek — zapisywane w `.kiro/knowledge/lessons.md`
3. THE Steering_File `continuous-learning.md` SHALL definiować mechanizm aktualizacji steering files: agent proponuje zmiany w istniejących steering files na podstawie nowych wzorców
4. THE Steering_File `continuous-learning.md` SHALL definiować strategię session persistence: kluczowe decyzje architektoniczne, kontekst projektu, i aktywne TODO zapisywane w `.kiro/knowledge/session-context.md`
5. WHEN agent rozpoczyna nową sesję, THE Agent SHALL sprawdzić `.kiro/knowledge/session-context.md` aby odzyskać kontekst z poprzedniej sesji

---

### Requirement 14: Walidacja i spójność konfiguracji

**User Story:** Jako programista, chcę mieć pewność że cała konfiguracja Kiro Power Agent jest spójna, poprawna i nie zawiera konfliktów.

#### Acceptance Criteria

1. THE Workspace SHALL zawierać plik `.kiro/README.md` z opisem struktury konfiguracji, listą dostępnych agentów, skills, hooks i komend manualnych
2. WHEN Hook odwołuje się do komendy (runCommand), THE Hook SHALL zawierać komentarz z instrukcją instalacji wymaganego narzędzia
3. THE Steering_File SHALL używać spójnej terminologii we wszystkich plikach — terminy zdefiniowane w Słowniku tego dokumentu
4. IF dwa Steering_Files zawierają sprzeczne instrukcje, THEN THE Steering_File z inclusion `always` SHALL mieć priorytet nad plikiem z inclusion `auto`
5. THE Workspace SHALL zawierać plik `.kiro/steering/index.md` z inclusion manual, zawierający spis treści wszystkich steering files z krótkim opisem każdego

---

### Requirement 15: Kompatybilność i rozszerzalność

**User Story:** Jako programista, chcę aby konfiguracja była łatwa do rozszerzenia o nowe technologie i wzorce, bez konieczności modyfikacji istniejących plików.

#### Acceptance Criteria

1. THE Steering_File SHALL stosować modularną strukturę — każda domena technologiczna w osobnym pliku, bez cross-dependencies między plikami steering
2. THE Skill SHALL być samowystarczalny — każdy SKILL.md zawiera kompletne instrukcje bez odwołań do innych skills
3. THE Agent SHALL definiować swoje zależności (tools, MCP) jawnie w pliku YAML — bez ukrytych zależności
4. THE Hook SHALL być niezależny od innych hooks — kolejność uruchamiania hooks tego samego typu nie wpływa na wynik
5. WHEN nowa technologia jest dodawana, THE Workspace SHALL wymagać tylko utworzenia nowego pliku steering z odpowiednim inclusion i globs — bez modyfikacji istniejących plików
6. THE Workspace SHALL zawierać plik `.kiro/CONTRIBUTING.md` z instrukcjami jak dodawać nowe steering files, agents, skills i hooks

---

### Requirement 16: Integracja z istniejącym workspace

**User Story:** Jako programista, chcę aby Kiro Power Agent nie ingerował w moje istniejące projekty i pliki, a jedynie rozszerzał możliwości IDE.

#### Acceptance Criteria

1. THE Workspace SHALL zachować niezmienione katalogi: `projekt p2r/`, `guidance-for-kiro-with-amazon-bedrock/`, `.vscode/`
2. THE Workspace SHALL modyfikować wyłącznie zawartość katalogu `.kiro/`
3. WHEN Steering_File ma inclusion `auto`, THE Steering_File SHALL aktywować się tylko dla plików pasujących do zdefiniowanych globs — nie wpływając na pliki spoza wzorca
4. THE Hook SHALL zawierać precyzyjne patterns filtrujące — unikając false positives na plikach niezwiązanych z danym hookiem
5. IF Hook wymaga zewnętrznego narzędzia (np. hadolint, ruff), THEN THE Hook SHALL gracefully obsłużyć sytuację gdy narzędzie nie jest zainstalowane — wyświetlając instrukcję instalacji zamiast błędu

---

### Requirement 17: Dynamic Skill Activation (z Claude Code Infrastructure Showcase)

**User Story:** Jako programista, chcę aby agent automatycznie aktywował odpowiednie skills na podstawie kontekstu pracy (edytowane pliki, typ projektu), bez konieczności ręcznego wybierania.

#### Acceptance Criteria

1. THE Hook `skill-auto-activate.json` SHALL monitorować (askAgent) typ edytowanych plików i sugerować aktywację odpowiedniego skilla — z when type `fileEdited` i patterns `["**/*"]`
2. WHEN użytkownik edytuje pliki `.go`, THE Agent SHALL automatycznie rozważyć aktywację skills: `golang-patterns`, `golang-testing`
3. WHEN użytkownik edytuje pliki `.py` w projekcie Django, THE Agent SHALL automatycznie rozważyć aktywację skills: `django-patterns`, `django-security`, `django-tdd`
4. WHEN użytkownik edytuje pliki `.java` lub `.kt` w projekcie Spring Boot, THE Agent SHALL automatycznie rozważyć aktywację skills: `springboot-patterns`, `springboot-security`
5. WHEN użytkownik edytuje pliki `Dockerfile*` lub `docker-compose*`, THE Agent SHALL automatycznie rozważyć aktywację skill: `docker-patterns`
6. THE Steering_File `skill-activation-map.md` SHALL zawierać mapowanie: wzorce plików → rekomendowane skills — z inclusion always

---

### Requirement 18: Cognitive Personas i tryby pracy (z SuperClaude + awesome-claude-code)

**User Story:** Jako programista, chcę aby agent mógł przełączać się między różnymi "osobowościami" (personas) zoptymalizowanymi pod konkretne zadania, aby uzyskać najlepsze wyniki w danym kontekście.

#### Acceptance Criteria

1. THE Manual_Command `context-dev.md` SHALL definiować kontekst development: focus na implementację, szybkie iteracje, minimalne komentarze, preferuj działający kod nad perfekcyjnym — z inclusion manual
2. THE Manual_Command `context-review.md` SHALL definiować kontekst review: focus na jakość, bezpieczeństwo, czytelność, edge cases, sugestie poprawek z wyjaśnieniami — z inclusion manual
3. THE Manual_Command `context-research.md` SHALL definiować kontekst research: focus na eksplorację, porównanie alternatyw, prototypowanie, dokumentowanie findings — z inclusion manual
4. THE Manual_Command `context-debug.md` SHALL definiować kontekst debug: focus na reprodukcję problemu, izolację, analiza root cause, systematyczne podejście — z inclusion manual
5. THE Manual_Command `persona-senior-architect.md` SHALL definiować persona senior architect: myśl systemowo, rozważ skalowalnośc, trade-offs, long-term maintainability, design patterns — z inclusion manual
6. THE Manual_Command `persona-security-auditor.md` SHALL definiować persona security auditor: myśl jak atakujący, szukaj attack surfaces, weryfikuj każdy input, zero trust — z inclusion manual
7. THE Manual_Command `persona-performance-engineer.md` SHALL definiować persona performance engineer: mierz przed optymalizacją, identyfikuj bottlenecks, profiling-driven decisions — z inclusion manual
8. THE Steering_File `agent-patterns.md` SHALL zawierać sekcję introspection mode (z SuperClaude): agent analizuje własne decyzje, identyfikuje potencjalne problemy, proponuje alternatywy przed implementacją

---

### Requirement 19: Steering file — reguły specyficzne językowo (z everything-claude-code rules/)

**User Story:** Jako programista pracujący z wieloma językami, chcę mieć reguły steering specyficzne dla każdego języka, ładowane automatycznie gdy pracuję z danym typem plików.

#### Acceptance Criteria

1. THE Steering_File `rules-common.md` SHALL zawierać reguły wspólne dla wszystkich języków: immutability preference, file organization, skeleton-first approach, design patterns — z inclusion always
2. THE Steering_File `rules-typescript.md` SHALL zawierać reguły TypeScript: strict mode, no-any, barrel exports, path aliases, ESM modules, Zod validation — z inclusion auto i globs `["**/*.ts", "**/*.tsx", "**/*.js", "**/*.jsx"]`
3. THE Steering_File `rules-python.md` SHALL zawierać reguły Python: type hints, ruff linting, black formatting, pytest conventions, virtual env, pyproject.toml — z inclusion auto i globs `["**/*.py", "**/pyproject.toml", "**/requirements*.txt"]`
4. THE Steering_File `rules-golang.md` SHALL zawierać reguły Go: error wrapping, interface compliance, table-driven tests, golangci-lint, go mod tidy — z inclusion auto i globs `["**/*.go", "**/go.mod", "**/go.sum"]`

---

### Requirement 20: Rozszerzona konfiguracja MCP (z everything-claude-code mcp-configs/)

**User Story:** Jako programista, chcę mieć pełną konfigurację MCP pokrywającą wszystkie popularne platformy i narzędzia, aby agent miał maksymalny dostęp do zewnętrznych zasobów.

#### Acceptance Criteria

1. THE MCP_Config SHALL zawierać konfigurację serwera `sequential-thinking` do zaawansowanego rozumowania krok po kroku
2. THE MCP_Config SHALL zawierać konfigurację serwera `context7` do dostępu do aktualnej dokumentacji bibliotek i frameworków
3. WHERE użytkownik korzysta z Supabase, THE MCP_Config SHALL zawierać konfigurację serwera `supabase` do zarządzania bazą, auth i storage
4. WHERE użytkownik korzysta z Vercel, THE MCP_Config SHALL zawierać konfigurację serwera `vercel` do zarządzania deploymentami
5. WHERE użytkownik korzysta z Railway, THE MCP_Config SHALL zawierać konfigurację serwera `railway` do zarządzania infrastrukturą
6. THE MCP_Config SHALL zawierać komentarze z instrukcją: "Nie włączaj wszystkich MCP naraz — każdy serwer zużywa tokeny z okna kontekstowego. Trzymaj max 10 aktywnych serwerów i max 80 narzędzi."
