# Dokument Wymagań — Ecosystem Expansion

## Wprowadzenie

Kompleksowe rozszerzenie ekosystemu Kiro Power Agent o nowe agenty, skills, hooks, steering files i komendy. Celem jest przekształcenie repozytorium w definitywny, najlepszy na rynku toolkit AI-powered do programowania, zarządzania operacyjnego (Amazon FC, L4-L8+), zarządzania projektami (Agile/Scrum/Kanban/SAFe), ciągłego doskonalenia (Lean/Kaizen/Six Sigma), analizy danych, kreacji treści, automatyzacji, bezpieczeństwa i mentoringu. Ekosystem nie tworzy nowych MCP bridges, ale zawiera kompletną wiedzę i instrukcje do ich kreacji. Kluczowym elementem jest agent-mentor prowadzący użytkownika krok po kroku przez dowolny temat.

### Analiza luk (Brainstorm)

**Co już mamy (stan obecny):**
- 14 agentów (programowanie, review, build, DevOps, docs)
- ~113 skills (engineering, security, content, data, Swift, documents)
- 13 hooks (lint, security, TDD, commits, deps)
- 76 steering files (always/auto/manual)
- 10 MCP bridges (BMI, FCLM, Rodeo, Rainbow, QuickSuite, Engage, Policy, Slack, Outlook, shared)
- 7 specs

**Zidentyfikowane luki — co BRAKUJE:**

1. **Programowanie — brakujące języki i frameworki:**
   - Rust, Kotlin (standalone), Scala, Elixir/Phoenix, Ruby/Rails
   - React Native (dedykowany), Flutter/Dart, Svelte/SvelteKit
   - Terraform zaawansowany (modules, workspaces), Pulumi
   - WebAssembly, GraphQL dedykowany, gRPC
   - Brak agenta: `rust-reviewer`, `kotlin-reviewer`, `frontend-specialist`

2. **AI/ML — kompletny brak:**
   - Brak skills do ML pipeline (PyTorch, TensorFlow, scikit-learn)
   - Brak LLM fine-tuning, RAG patterns, prompt optimization
   - Brak MLOps (model versioning, A/B testing modeli, monitoring)
   - Brak agenta: `ml-engineer`, `ai-architect`

3. **Amazon Management (L4-L8+) — częściowe pokrycie:**
   - Brak dedykowanych skills do WBR/MBR/QBR narrative writing
   - Brak PRFAQ/Working Backwards document generator
   - Brak 6-pager / 1-pager Amazon-style document creator
   - Brak skills do people management (PIPs, coaching, 1:1 templates)
   - Brak Connections survey analysis
   - Brak agenta: `amazon-leadership-advisor`

4. **Analityka operacyjna FC — luki:**
   - Brak predictive analytics (forecasting, anomaly detection)
   - Brak labor planning / headcount optimization
   - Brak quality metrics (DPMO, defect rate analysis)
   - Brak safety metrics dashboard
   - Brak agenta: `operations-analyst`

5. **Finanse i budżetowanie — kompletny brak:**
   - Brak financial modeling (P&L, cash flow, budgeting)
   - Brak cost-benefit analysis
   - Brak CapEx/OpEx tracking
   - Brak ROI calculator

6. **Legal & Compliance — minimalne pokrycie:**
   - Brak contract review / NDA analysis
   - Brak GDPR/CCPA compliance checker
   - Brak license compatibility checker (OSS)
   - Brak policy document generator
   - Brak agenta: `legal-advisor`

7. **Kreacja treści — luki:**
   - Brak video script writer
   - Brak podcast show notes generator
   - Brak SEO content optimizer
   - Brak technical blog writer (z code samples)
   - Brak copywriting (ads, landing pages)
   - Brak translation/localization skill

8. **Automatyzacja i DevOps — luki:**
   - Brak Kubernetes patterns (Helm, operators)
   - Brak monitoring stack (Prometheus, Grafana, Datadog)
   - Brak incident response playbook generator
   - Brak chaos engineering patterns
   - Brak agenta: `sre-engineer`

9. **Brainstorming i kreatywność — minimalne:**
   - Mamy `#brainstorm` ale brak design thinking skill
   - Brak innovation frameworks (Blue Ocean, Jobs-to-be-Done)
   - Brak mind mapping z AI-assisted expansion
   - Brak scenario planning

10. **Hooks — brakujące guardrails:**
    - Brak performance budget check
    - Brak accessibility (a11y) check
    - Brak API contract validation
    - Brak secret scanning (beyond .env)

11. **Project Management — kompletny brak:**
    - Brak dedykowanego agenta project-manager
    - Brak skills do Scrum/Kanban/SAFe
    - Brak sprint planning, velocity tracking, burndown charts
    - Brak agile estimation (story points, Monte Carlo)
    - Brak stakeholder management i risk tracking

12. **Kaizen / Lean / Six Sigma — minimalne pokrycie:**
    - Mamy basic `kaizen` skill ale brak zaawansowanych
    - Brak Lean Six Sigma (DMAIC), Value Stream Mapping advanced
    - Brak 5S audit, Gemba Walk, A3 problem-solving
    - Brak Theory of Constraints, TPS principles
    - Brak dedykowanego agenta: `kaizen-specialist`

13. **Guided Mentoring — kompletny brak:**
    - Brak agenta-mentora prowadzącego krok po kroku
    - Brak learning path generator
    - Brak beginner-friendly coding skill
    - Brak step-by-step builder dla dowolnego tematu
    - Brak adaptacyjnego poziomu trudności

14. **Architektura i System Design — luki:**
    - Brak event sourcing, CQRS patterns
    - Brak microservices advanced (saga, circuit breaker)
    - Brak DDD tactical patterns
    - Brak data engineering (ETL, streaming)

15. **Testowanie zaawansowane — luki:**
    - Brak contract testing (Pact)
    - Brak mutation testing (Stryker, pitest)
    - Brak visual regression testing
    - Brak load testing (k6, Locust)

16. **UX/UI i Accessibility — minimalne:**
    - Brak UX design patterns
    - Brak design system builder
    - Brak accessibility expert skill
    - Brak CSS architecture patterns

17. **Knowledge Base — niedostateczna:**
    - Brak szablonów (PR, ADR, RFC, postmortem)
    - Brak checklist (deployment, security, onboarding)
    - Brak quick-reference cards

18. **MCP Bridge kreacja — brak instrukcji:**
    - Mamy istniejące bridge'e ale brak skill do ich tworzenia
    - Brak step-by-step guide do budowy nowego bridge'a
    - Brak templates dla różnych typów bridge'ów

19. **Onboarding — kompletny brak:**
    - Brak interaktywnego przewodnika dla nowych użytkowników
    - Brak cheat sheet z komendami
    - Brak `#tour` komendy

20. **Internacjonalizacja — brak:**
    - Brak i18n-patterns skill (react-intl, i18next, gettext)
    - Brak multi-language docs generation
    - Brak locale testing

21. **Data Visualization / Dashboards — luki:**
    - Mamy D3.js ale brak dashboard-builder
    - Brak Grafana as code
    - Brak data-viz best practices

22. **API Documentation — luki:**
    - Brak api-docs-generator (OpenAPI, Postman)
    - Brak api-versioning skill
    - Brak Postman patterns

23. **Database Advanced — luki:**
    - Brak redis-patterns (caching, pub/sub, streams)
    - Brak mongodb-patterns (aggregation, schema design)
    - Brak elasticsearch-patterns (search, analytics)

24. **Multi-Cloud — kompletny brak:**
    - Brak GCP patterns
    - Brak Azure patterns
    - Brak multi-cloud abstraction

25. **Performance — luki:**
    - Brak web-performance (Core Web Vitals, Lighthouse)
    - Brak database-performance (query optimization, profiling)

26. **Communication / Soft Skills — brak:**
    - Brak meeting-facilitator
    - Brak conflict-resolution
    - Brak presentation-coach

27. **Career Development — brak:**
    - Brak career-growth skill
    - Brak interview-prep (system design, behavioral)
    - Brak promo doc generator

28. **Advanced Automation — luki:**
    - Brak cron-scheduler (Celery, Bull, Sidekiq)
    - Brak webhook-patterns
    - Brak event-driven-patterns (RabbitMQ, SQS, Kafka)

29. **Documentation as Code — brak:**
    - Brak docs-as-code (Docusaurus, MkDocs, VitePress)
    - Brak diagram-as-code (Mermaid, PlantUML, D2, C4)

30. **Mobile Advanced — luki:**
    - Brak react-native-advanced (Hermes, Fabric, TurboModules)
    - Brak app-store-optimization
    - Brak mobile CI/CD (Fastlane, EAS)

31. **Compliance / Governance — brak:**
    - Brak SOX compliance
    - Brak ISO 27001
    - Brak data governance

32. **Cost Optimization / Tech Debt — brak:**
    - Brak cloud-cost-optimization
    - Brak technical-debt-tracker

33. **Regex / Text Processing — brak dedykowanego:**
    - Brak regex-master (advanced patterns, cross-language)
    - Brak text-processing (log parsing, templates)

34. **Git Advanced / Monorepo — luki:**
    - Brak git-advanced (bisect, interactive rebase, hooks)
    - Brak monorepo-patterns (Nx, Turborepo, Lerna)
    - Brak git-forensics (blame, archaeology)

35. **Error Handling cross-language — brak:**
    - Brak error-handling-patterns (Result/Either, error boundaries)
    - Brak structured-error-logging

36. **Migration Patterns — brak:**
    - Brak migration-patterns (framework, DB, cloud, language)

37. **Feature Flags / A/B Testing — brak:**
    - Brak feature-flags (LaunchDarkly, Unleash)
    - Brak ab-testing-engineering

38. **Logging / Tracing — luki:**
    - Brak structured-logging (JSON, ELK, correlation IDs)
    - Brak distributed-tracing (OpenTelemetry, Jaeger)

39. **API Gateway / Service Mesh — brak:**
    - Brak api-gateway-patterns (Kong, rate limiting)
    - Brak service-mesh-patterns (Istio, Linkerd)

40. **Frontend State Management — brak dedykowanego:**
    - Brak state-management (Redux, Zustand, TanStack Query)

41. **CLI Tool Building — brak:**
    - Brak cli-builder (Commander, Click, Cobra)

42. **Caching Patterns — brak dedykowanego:**
    - Brak caching-patterns (invalidation, CDN, multi-layer)

43. **Email / Notifications — brak:**
    - Brak email-systems (SendGrid, SES, templates)
    - Brak notification-systems (push, in-app, multi-channel)

44. **File Processing / ETL — brak:**
    - Brak file-processing (CSV, PDF, image, upload)
    - Brak etl-patterns (Airflow, Dagster, streaming)

45. **Auth Advanced — luki:**
    - Brak auth-patterns-advanced (all OAuth2 flows, passkeys, SAML)

46. **Microservices Communication — brak:**
    - Brak service-communication (saga, outbox, idempotency)
    - Brak distributed-systems (CAP, consensus, locking)

47. **Self-Documentation — brak:**
    - Brak automatycznego generowania podsumowań ekosystemu
    - Brak #stats, #capabilities, #what-can-you-do

48. **Amazon Leadership Principles — brak dedykowanego:**
    - Brak skill do 16 LP (STAR stories, LP alignment scoring)
    - Brak #lp-check, #lp-story komend

49. **Amazon Operating Cadence — luki:**
    - Mamy WBR ale brak MBR/QBR/OP1/OP2
    - Brak input vs output metrics framework
    - Brak metrics-deck-builder

50. **Portfolio/Program Management (PMO) — brak:**
    - Brak portfolio-management (priorytetyzacja, resource allocation)
    - Brak program-management (cross-team dependencies)
    - Brak capacity-planning

51. **Strategy / Annual Planning — brak:**
    - Brak strategy-planning (3-year vision, goal cascading)
    - Brak business-case-writer (ROI, investment proposals)
    - Brak vision-document skill

52. **Team Health / Engagement — brak:**
    - Brak team-health-monitor (burnout, morale, dynamics)
    - Brak diversity-inclusion
    - Brak onboarding-manager (30/60/90 day plans)

53. **Vendor / Contract Management — brak:**
    - Brak vendor-management (scorecard, SLA monitoring)
    - Brak procurement-patterns (RFP, bid evaluation)

54. **Time Management / Productivity — brak:**
    - Brak time-management (Eisenhower, time blocking)
    - Brak delegation-framework
    - Brak #weekly-plan, #meeting-audit

55. **Crisis Management — brak:**
    - Brak crisis-management (war room, communication)
    - Brak business-continuity (BCP/DRP)

56. **Negotiation / Influence — brak:**
    - Brak negotiation-skills (BATNA, Harvard method)
    - Brak influence-without-authority

57. **Budgeting Advanced — luki:**
    - Brak zero-based budgeting, rolling forecasts
    - Brak headcount-planning
    - Brak #budget komenda

58. **KPI Design / Dashboard Narratives — brak:**
    - Brak kpi-design (metric trees, counter-metrics)
    - Brak dashboard-narrative (executive storytelling)

59. **Org Design / Change at Scale — brak:**
    - Brak org-design (team topologies, Conway's Law)
    - Brak change-at-scale (Kotter, McKinsey 7S)

## Słownik

- **Ecosystem**: Zintegrowany zestaw agentów, skills, hooks, steering files, MCP bridges i komend tworzących Kiro Power Agent
- **Agent**: Specjalistyczny profil AI z dedykowaną domeną wiedzy (plik YAML w `.kiro/agents/`)
- **Skill**: Moduł wiedzy w formacie agentskills.io (SKILL.md z 4 sekcjami) w `.kiro/skills/`
- **Hook**: Automatyczny guardrail uruchamiany na zdarzenia (save, commit, task) w `.kiro/hooks/`
- **Steering_File**: Plik reguł (always/auto/manual) w `.kiro/steering/`
- **MCP_Bridge**: Serwer Model Context Protocol łączący agenta z zewnętrznym API/systemem
- **Skill_Activation_Map**: Mapowanie wzorców plików na rekomendowane skills
- **EARS_Pattern**: Wzorzec wymagań (Event/State/Unwanted/Optional/Complex)
- **FC_Operations**: Operacje Amazon Fulfillment Center (inbound, outbound, quality, safety)
- **Leadership_Level**: Poziom zarządzania Amazon (L4=Area Manager, L5=Ops Manager, L6=Sr Ops Manager, L7=General Manager, L8+=Director+)
- **WBR**: Weekly Business Review — cotygodniowy przegląd metryki operacyjnej
- **PRFAQ**: Press Release / FAQ — format dokumentu Amazon Working Backwards
- **Round_Trip_Property**: Właściwość testowa: parse(print(x)) == x
- **Guided_Mentor**: Agent-mentor prowadzący użytkownika krok po kroku przez dowolny proces, adaptujący poziom wyjaśnień do wiedzy użytkownika
- **Learning_Path**: Strukturalna ścieżka nauki z prerequisitami, krokami, milestones i oceną postępów
- **Kaizen_Event**: Intensywny 3-5 dniowy warsztat ciągłego doskonalenia z zespołem cross-funkcyjnym
- **DMAIC**: Metodologia Six Sigma: Define, Measure, Analyze, Improve, Control
- **A3_Report**: Jednostronicowy format rozwiązywania problemów Toyota (background, current state, goal, root cause, countermeasures, plan, follow-up)
- **Value_Stream_Map**: Wizualizacja przepływu materiałów i informacji od dostawcy do klienta, identyfikująca waste
- **TPS**: Toyota Production System — fundament Lean manufacturing (JIT, Jidoka, Heijunka, Andon, Poka-Yoke)
- **Project_Manager_Agent**: Agent specjalizujący się w zarządzaniu projektami (Agile, Scrum, Kanban, SAFe, Waterfall)
- **SAFe**: Scaled Agile Framework — framework do skalowania Agile na poziomie enterprise
- **WBS**: Work Breakdown Structure — hierarchiczny podział pracy na mniejsze, zarządzalne elementy
- **Contract_Testing**: Testowanie kontraktów API między serwisami (consumer-driven contracts)
- **Mutation_Testing**: Testowanie jakości testów przez wprowadzanie mutacji do kodu i sprawdzanie czy testy je wykrywają
- **i18n**: Internacjonalizacja — przygotowanie aplikacji do obsługi wielu języków i regionów
- **ASO**: App Store Optimization — optymalizacja widoczności aplikacji w sklepach (App Store, Google Play)
- **Core_Web_Vitals**: Metryki wydajności web Google: LCP (Largest Contentful Paint), FID (First Input Delay), CLS (Cumulative Layout Shift)
- **ISMS**: Information Security Management System — system zarządzania bezpieczeństwem informacji (ISO 27001)
- **Technical_Debt**: Dług techniczny — kompromisy w kodzie które wymagają przyszłej naprawy (brakujące testy, przestarzałe zależności, code smells)
- **Docs_as_Code**: Podejście do dokumentacji traktujące ją jak kod — wersjonowanie, CI/CD, automatyczne budowanie
- **C4_Model**: Model architektoniczny Simona Browna: Context, Container, Component, Code — 4 poziomy abstrakcji
- **Monorepo**: Repozytorium zawierające wiele projektów/pakietów zarządzanych wspólnie (Nx, Turborepo, Lerna)
- **Feature_Flag**: Mechanizm włączania/wyłączania funkcjonalności bez deploymentu kodu
- **Saga_Pattern**: Wzorzec zarządzania transakcjami rozproszonymi w mikroserwisach (orchestration vs choreography)
- **Outbox_Pattern**: Wzorzec zapewniający atomowość zapisu do DB i publikacji eventu
- **Strangler_Fig**: Wzorzec migracji — stopniowe zastępowanie starego systemu nowym
- **Correlation_ID**: Unikalny identyfikator propagowany przez cały łańcuch wywołań w systemie rozproszonym
- **Cache_Stampede**: Problem jednoczesnego odświeżania cache przez wiele requestów po wygaśnięciu klucza
- **OP1**: Amazon annual planning process (October-December) — 3-year vision, strategic pillars, goals, resource asks
- **OP2**: Amazon mid-year planning revision (April-May) — adjust goals, re-forecast, reallocate resources
- **BATNA**: Best Alternative to Negotiated Agreement — najlepsza alternatywa w negocjacjach
- **ZOPA**: Zone of Possible Agreement — strefa możliwego porozumienia w negocjacjach
- **BCP**: Business Continuity Plan — plan ciągłości działania
- **DRP**: Disaster Recovery Plan — plan odtwarzania po awarii
- **RTO**: Recovery Time Objective — maksymalny akceptowalny czas niedostępności
- **RPO**: Recovery Point Objective — maksymalna akceptowalna utrata danych (w czasie)
- **ZBB**: Zero-Based Budgeting — budżetowanie od zera, każdy wydatek musi być uzasadniony
- **Team_Topology**: Wzorzec organizacji zespołów: stream-aligned, platform, enabling, complicated-subsystem
- **WSJF**: Weighted Shortest Job First — metoda priorytetyzacji SAFe (CoD / Job Size)
- **Input_Metric**: Metryka kontrolowalna, wyprzedzająca (leading) — np. czas odpowiedzi, liczba kontaktów
- **Output_Metric**: Metryka wynikowa, opóźniona (lagging) — np. przychód, satysfakcja klienta
- **Counter_Metric**: Metryka zabezpieczająca przed optymalizacją jednej metryki kosztem innej

---

## Wymagania

---

### Wymaganie 1: Nowe agenty specjalistyczne

**User Story:** Jako programista i manager, chcę mieć dedykowanych agentów dla domen obecnie niepokrytych, aby uzyskać ekspercką pomoc w AI/ML, operacjach FC, Rust, frontend i SRE.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `ml-engineer` Agent with expertise in PyTorch, TensorFlow, scikit-learn, MLOps, model training, evaluation, and deployment pipelines
2. THE Ecosystem SHALL include an `ai-architect` Agent with expertise in LLM integration, RAG patterns, prompt engineering, fine-tuning, and AI system design
3. THE Ecosystem SHALL include an `operations-analyst` Agent with expertise in FC_Operations metrics, labor planning, forecasting, quality analysis, and safety dashboards
4. THE Ecosystem SHALL include an `amazon-leadership-advisor` Agent with expertise in WBR/MBR narratives, PRFAQ documents, 6-pagers, people management, and Leadership_Level-specific coaching (L4-L8+)
5. THE Ecosystem SHALL include a `rust-reviewer` Agent with expertise in Rust ownership, lifetimes, async patterns, unsafe code review, and Cargo ecosystem
6. THE Ecosystem SHALL include a `frontend-specialist` Agent with expertise in React, Vue, Svelte, accessibility, performance budgets, and design systems
7. THE Ecosystem SHALL include an `sre-engineer` Agent with expertise in Kubernetes, monitoring, incident response, chaos engineering, and reliability patterns
8. THE Ecosystem SHALL include a `legal-advisor` Agent with expertise in contract review, license compatibility, GDPR/CCPA compliance, and policy document generation
9. THE Ecosystem SHALL include a `financial-analyst` Agent with expertise in P&L modeling, budgeting, cost-benefit analysis, ROI calculations, and CapEx/OpEx tracking
10. THE Ecosystem SHALL include a `project-manager` Agent with expertise in Agile/Scrum/Kanban/SAFe methodologies, sprint planning, backlog grooming, stakeholder management, risk tracking, and delivery forecasting
11. THE Ecosystem SHALL include a `kaizen-specialist` Agent with expertise in Lean manufacturing, Six Sigma (DMAIC/DMADV), Toyota Production System, Theory of Constraints, value stream mapping, and Amazon Operational Excellence
12. THE Ecosystem SHALL include a `guided-mentor` Agent that acts as a patient step-by-step instructor for ANY topic, adapting explanation depth to the user's demonstrated knowledge level, following "explain → demonstrate → practice → verify" pedagogy
13. WHEN a new Agent is created, THE Ecosystem SHALL register the Agent in `rules-common.md` agent delegation list, connect the Agent to relevant skills, and update `index.md`
14. FOR ALL new Agents, each Agent YAML file SHALL contain: name, description, domain, connected skills list, and delegation triggers


---

### Wymaganie 2: Skills — Programowanie i języki

**User Story:** Jako programista pracujący w wielu językach, chcę mieć dedykowane skills dla Rust, Kotlin, Scala, Ruby/Rails, Flutter/Dart, GraphQL i WebAssembly, aby agent był ekspertem w każdym z tych ekosystemów.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `rust-patterns` Skill covering ownership, borrowing, lifetimes, error handling with Result/Option, async/await with Tokio, and macro patterns
2. THE Ecosystem SHALL include a `rust-testing` Skill covering unit tests, integration tests, property-based testing with proptest, fuzzing, and benchmark testing
3. THE Ecosystem SHALL include a `kotlin-patterns` Skill covering coroutines, sealed classes, data classes, extension functions, and Kotlin Multiplatform
4. THE Ecosystem SHALL include a `ruby-rails-patterns` Skill covering Rails conventions, ActiveRecord, testing with RSpec, background jobs, and API-only mode
5. THE Ecosystem SHALL include a `flutter-dart-patterns` Skill covering widget composition, state management (Riverpod/Bloc), platform channels, and Dart 3 patterns
6. THE Ecosystem SHALL include a `graphql-patterns` Skill covering schema design, resolvers, subscriptions, federation, caching, and N+1 query prevention
7. THE Ecosystem SHALL include a `grpc-patterns` Skill covering protobuf schema design, streaming patterns, interceptors, and load balancing
8. THE Ecosystem SHALL include a `wasm-patterns` Skill covering WebAssembly compilation from Rust/C++/Go, WASI, component model, and browser integration
9. THE Ecosystem SHALL include a `svelte-patterns` Skill covering SvelteKit, reactivity, stores, server-side rendering, and form actions
10. THE Ecosystem SHALL include a `elixir-phoenix-patterns` Skill covering OTP, GenServer, LiveView, Ecto, and distributed systems patterns
11. WHEN a new language Skill is created, THE Skill SHALL follow the agentskills.io SKILL.md format with name, version, description, tags, and 4 content sections (Overview, Patterns, Anti-patterns, Examples)
12. FOR ALL new language Skills, THE Skill_Activation_Map SHALL be updated with file pattern mappings for the corresponding language extensions

---

### Wymaganie 3: Skills — AI/ML i LLM

**User Story:** Jako programista AI, chcę mieć skills do budowania pipeline'ów ML, integracji LLM, RAG, fine-tuningu i MLOps, aby agent był ekspertem w tworzeniu systemów AI.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `ml-pipeline` Skill covering data preprocessing, feature engineering, model training, hyperparameter tuning, and evaluation metrics
2. THE Ecosystem SHALL include an `llm-integration` Skill covering API integration (OpenAI, Anthropic, Bedrock), token management, streaming, function calling, and structured output
3. THE Ecosystem SHALL include a `rag-patterns` Skill covering document chunking, embedding strategies, vector databases (Pinecone, Weaviate, pgvector), retrieval optimization, and reranking
4. THE Ecosystem SHALL include a `fine-tuning-guide` Skill covering LoRA, QLoRA, dataset preparation, evaluation, and deployment of fine-tuned models
5. THE Ecosystem SHALL include an `mlops-patterns` Skill covering model versioning (MLflow, W&B), A/B testing of models, monitoring for drift, and CI/CD for ML
6. THE Ecosystem SHALL include a `prompt-optimization` Skill covering chain-of-thought, few-shot learning, prompt chaining, evaluation frameworks, and automated prompt testing
7. THE Ecosystem SHALL include an `ai-agent-builder` Skill covering multi-agent architectures, tool use, memory systems, planning algorithms, and agent evaluation
8. WHEN a user edits files matching `*.ipynb`, `model/**`, or `ml/**` patterns, THE Skill_Activation_Map SHALL recommend ml-pipeline and related AI/ML Skills

---

### Wymaganie 4: Skills — Amazon Management (L4-L8+)

**User Story:** Jako manager Amazon FC na dowolnym poziomie (L4-L8+), chcę mieć skills do pisania dokumentów Amazon-style, zarządzania ludźmi, analizy metryki i planowania strategicznego, aby agent wspierał mnie w codziennej pracy managerskiej.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `wbr-narrative-writer` Skill covering Weekly Business Review narrative format, metric commentary, root cause analysis, and action item tracking
2. THE Ecosystem SHALL include a `prfaq-generator` Skill covering Press Release format, FAQ section, Working Backwards methodology, and customer obsession framing
3. THE Ecosystem SHALL include a `amazon-6-pager` Skill covering 6-page narrative memo format, appendix structure, data-driven argumentation, and tenets
4. THE Ecosystem SHALL include a `people-management` Skill covering 1:1 templates, performance review writing, PIP documentation, coaching frameworks, and development plans
5. THE Ecosystem SHALL include a `connections-analyzer` Skill covering Connections survey data interpretation, sentiment analysis, action planning, and trend tracking
6. THE Ecosystem SHALL include a `labor-planning` Skill covering headcount forecasting, shift optimization, overtime analysis, attrition modeling, and capacity planning
7. THE Ecosystem SHALL include a `fc-safety-metrics` Skill covering safety incident tracking, OSHA metrics, near-miss analysis, safety culture assessment, and corrective action plans
8. THE Ecosystem SHALL include a `fc-quality-metrics` Skill covering DPMO calculation, defect rate analysis, Pareto charts, control charts, and quality improvement plans
9. THE Ecosystem SHALL include an `operational-excellence` Skill covering Kaizen events, 5S audits, value stream mapping, Gemba walks, and continuous improvement tracking
10. WHILE the user is working on management documents, THE Ecosystem SHALL activate Leadership_Level-appropriate Skills based on document type and complexity
11. THE `amazon-leadership-advisor` Agent SHALL adapt its coaching style and document complexity based on the specified Leadership_Level (L4 through L8+)


---

### Wymaganie 5: Skills — Analityka operacyjna i finansowa

**User Story:** Jako manager operacyjny, chcę mieć skills do predictive analytics, financial modeling, budżetowania i zaawansowanej analizy danych, aby podejmować decyzje oparte na danych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `predictive-analytics` Skill covering time series forecasting (ARIMA, Prophet), anomaly detection, trend analysis, and confidence intervals
2. THE Ecosystem SHALL include a `financial-modeling` Skill covering P&L statements, cash flow projections, budget variance analysis, and scenario modeling
3. THE Ecosystem SHALL include a `cost-benefit-analysis` Skill covering ROI calculation, NPV/IRR analysis, payback period, sensitivity analysis, and decision matrices
4. THE Ecosystem SHALL include a `capex-opex-tracker` Skill covering capital expenditure tracking, operational cost analysis, depreciation schedules, and budget allocation
5. THE Ecosystem SHALL include a `kpi-anomaly-detector` Skill covering automated anomaly detection in KPI streams, alerting thresholds, root cause suggestions, and trend deviation analysis
6. THE Ecosystem SHALL include a `workforce-analytics` Skill covering productivity metrics, utilization rates, skill gap analysis, training ROI, and retention modeling
7. WHEN a user provides CSV or Excel data files, THE Ecosystem SHALL automatically recommend predictive-analytics and statistical-analysis Skills alongside csv-data-summarizer

---

### Wymaganie 6: Skills — Kreacja treści rozszerzona

**User Story:** Jako twórca treści, chcę mieć skills do pisania skryptów video, optymalizacji SEO, copywritingu, lokalizacji i tworzenia treści technicznych z kodem, aby agent pokrywał wszystkie formy content creation.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `video-script-writer` Skill covering script structure, shot lists, narration timing, B-roll suggestions, and platform-specific formatting (YouTube, TikTok, corporate)
2. THE Ecosystem SHALL include a `podcast-show-notes` Skill covering episode summaries, timestamps, key takeaways, guest bios, and SEO-optimized descriptions
3. THE Ecosystem SHALL include a `seo-content-optimizer` Skill covering keyword research integration, meta descriptions, heading structure, internal linking strategy, and readability scoring
4. THE Ecosystem SHALL include a `technical-blog-writer` Skill covering tutorial structure, code sample formatting, progressive complexity, and developer audience targeting
5. THE Ecosystem SHALL include a `copywriting` Skill covering ad copy, landing page copy, email sequences, A/B test variants, and conversion-focused writing
6. THE Ecosystem SHALL include a `translation-localization` Skill covering translation between Polish, English, German, Spanish, and French with context-aware terminology and cultural adaptation
7. THE Ecosystem SHALL include a `social-media-manager` Skill covering multi-platform content calendars, engagement strategies, hashtag optimization, and analytics interpretation
8. WHEN a user creates content in the `content/**` or `blog/**` directories, THE Ecosystem SHALL recommend seo-content-optimizer alongside existing article-writing and content-engine Skills

---

### Wymaganie 7: Skills — Bezpieczeństwo i prawo rozszerzone

**User Story:** Jako programista i manager, chcę mieć skills do analizy prawnej, compliance checking, license auditing i zaawansowanego security testing, aby agent zapewniał pełne pokrycie bezpieczeństwa i zgodności.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `contract-reviewer` Skill covering NDA analysis, SLA review, liability clause identification, term extraction, and risk flagging
2. THE Ecosystem SHALL include a `gdpr-ccpa-compliance` Skill covering data flow mapping, consent management, data retention policies, DPIA templates, and breach notification procedures
3. THE Ecosystem SHALL include a `license-checker` Skill covering OSS license compatibility analysis (MIT, Apache, GPL, LGPL, AGPL), dependency license scanning, and compliance reporting
4. THE Ecosystem SHALL include a `policy-generator` Skill covering privacy policy, terms of service, acceptable use policy, and cookie policy document generation
5. THE Ecosystem SHALL include a `penetration-testing` Skill covering OWASP testing methodology, vulnerability assessment, exploit verification, and remediation guidance
6. THE Ecosystem SHALL include a `supply-chain-security` Skill covering SBOM generation, dependency vulnerability scanning, provenance verification, and SLSA framework compliance
7. THE Ecosystem SHALL include an `incident-forensics` Skill covering log analysis, timeline reconstruction, IOC identification, and incident report generation
8. IF a user adds a new dependency to the project, THEN THE Ecosystem SHALL trigger license-checker Skill to verify license compatibility with the project license

---

### Wymaganie 8: Skills — Automatyzacja i DevOps rozszerzone

**User Story:** Jako DevOps engineer i SRE, chcę mieć skills do Kubernetes, monitoring, incident response, chaos engineering i zaawansowanej automatyzacji, aby agent pokrywał pełny cykl życia infrastruktury.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `kubernetes-patterns` Skill covering pod design patterns, Helm charts, operators, service mesh (Istio), network policies, and RBAC
2. THE Ecosystem SHALL include a `monitoring-observability` Skill covering Prometheus, Grafana, Datadog, OpenTelemetry, SLI/SLO definition, and alerting strategies
3. THE Ecosystem SHALL include an `incident-response` Skill covering runbook generation, escalation procedures, postmortem templates, blameless retrospectives, and on-call rotation
4. THE Ecosystem SHALL include a `chaos-engineering` Skill covering failure injection patterns, steady-state hypothesis, blast radius control, and Chaos Monkey/Litmus patterns
5. THE Ecosystem SHALL include a `pulumi-iac` Skill covering infrastructure as code in TypeScript/Python/Go, state management, stack references, and policy as code
6. THE Ecosystem SHALL include an `aws-patterns` Skill covering Lambda, ECS, Step Functions, EventBridge, DynamoDB, and serverless architecture patterns
7. THE Ecosystem SHALL include a `cicd-advanced` Skill covering multi-environment pipelines, canary deployments, blue-green deployments, feature flags, and rollback strategies
8. WHEN a user edits files matching `*.yaml` in `k8s/**`, `kubernetes/**`, or `helm/**` directories, THE Skill_Activation_Map SHALL recommend kubernetes-patterns Skill


---

### Wymaganie 9: Skills — Brainstorming i kreatywność

**User Story:** Jako manager i innowator, chcę mieć skills do design thinking, scenario planning, innovation frameworks i AI-assisted brainstormingu, aby agent wspierał kreatywne procesy decyzyjne.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `design-thinking` Skill covering empathy mapping, problem definition, ideation techniques (SCAMPER, Crazy 8s), prototyping, and user testing frameworks
2. THE Ecosystem SHALL include a `scenario-planning` Skill covering future scenario construction, impact assessment, contingency planning, and strategic option evaluation
3. THE Ecosystem SHALL include an `innovation-frameworks` Skill covering Blue Ocean Strategy, Jobs-to-be-Done, Lean Canvas, Business Model Canvas, and Value Proposition Canvas
4. THE Ecosystem SHALL include a `decision-frameworks` Skill covering DACI, RAPID, weighted scoring matrices, Eisenhower matrix, and decision trees with probability analysis
5. THE Ecosystem SHALL include a `retrospective-facilitator` Skill covering sprint retrospective formats (Start/Stop/Continue, 4Ls, Sailboat), action item tracking, and improvement metrics
6. WHEN the user invokes `#brainstorm`, THE Ecosystem SHALL offer activation of design-thinking, innovation-frameworks, and scenario-planning Skills as contextual recommendations

---

### Wymaganie 10: Nowe hooks (guardrails)

**User Story:** Jako programista dbający o jakość, chcę mieć automatyczne guardrails dla performance budgets, accessibility, API contracts, secret scanning i dependency freshness, aby agent proaktywnie wyłapywał problemy.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `performance-budget-check` Hook that triggers WHEN a JavaScript or CSS bundle file is saved, and THE Hook SHALL warn if estimated bundle size exceeds a configurable threshold (default 250KB gzipped)
2. THE Ecosystem SHALL include an `a11y-check` Hook that triggers WHEN an HTML, JSX, or TSX file is saved, and THE Hook SHALL verify presence of alt attributes on images, aria labels on interactive elements, and semantic HTML structure
3. THE Ecosystem SHALL include an `api-contract-validation` Hook that triggers WHEN an OpenAPI spec file or API route handler is modified, and THE Hook SHALL verify consistency between the spec and the implementation
4. THE Ecosystem SHALL include a `secret-scanning` Hook that triggers WHEN any file is saved, and THE Hook SHALL detect patterns matching API keys, tokens, passwords, and connection strings beyond .env files
5. THE Ecosystem SHALL include a `dependency-freshness` Hook that triggers WHEN package.json, requirements.txt, go.mod, or Cargo.toml is modified, and THE Hook SHALL report dependencies more than 2 major versions behind
6. THE Ecosystem SHALL include a `todo-tracker` Hook that triggers WHEN any source code file is saved, and THE Hook SHALL extract TODO/FIXME/HACK comments and maintain a centralized tracking list
7. IF a Hook detects a critical issue (secret leak, security vulnerability), THEN THE Hook SHALL block the operation and display a prominent warning with remediation steps

---

### Wymaganie 11: Nowe steering files i komendy

**User Story:** Jako użytkownik ekosystemu, chcę mieć nowe komendy manualne i auto-loading steering files dla nowych domen (AI/ML, Rust, Kubernetes, Amazon management), aby agent automatycznie ładował odpowiedni kontekst.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include auto-loading Steering_Files for: `rust-patterns` (globs: `*.rs`, `Cargo.toml`), `kotlin-patterns` (globs: `*.kt`, `*.kts`), `kubernetes-ops` (globs: `k8s/**`, `helm/**`), `ml-development` (globs: `*.ipynb`, `model/**`, `ml/**`)
2. THE Ecosystem SHALL include manual command Steering_Files for: `#ml-pipeline` (ML workflow guidance), `#amazon-doc` (Amazon document writing), `#incident` (incident response), `#forecast` (predictive analytics), `#legal-check` (compliance review)
3. THE Ecosystem SHALL include a `#financial-model` manual command for financial modeling, budgeting, and cost analysis workflows
4. THE Ecosystem SHALL include a `#content-create` manual command that activates content creation Skills based on the specified content type (blog, video, podcast, social, email)
5. THE Ecosystem SHALL include a `#k8s-deploy` manual command for Kubernetes deployment workflows including Helm chart generation, manifest validation, and rollout strategy
6. THE Ecosystem SHALL include a `#teach-me [topic]` manual command that activates the guided-mentor Agent and creates a structured learning path for the specified topic
7. THE Ecosystem SHALL include a `#guide [goal]` manual command that activates the guided-mentor Agent with a specific end goal and creates a complete step-by-step plan
8. THE Ecosystem SHALL include a `#explain-like-5 [concept]` manual command that explains any technical concept using simple analogies, no jargon, and progressive complexity
9. THE Ecosystem SHALL include a `#kaizen` manual command that activates all Lean/Kaizen Skills and guides through a structured improvement cycle
10. THE Ecosystem SHALL include a `#a3` manual command that guides through creating an A3 problem-solving report
11. THE Ecosystem SHALL include a `#pm-plan` manual command that activates project planning Skills and guides through project initiation
12. THE Ecosystem SHALL include a `#sprint` manual command that guides through sprint ceremony preparation
13. THE Ecosystem SHALL include a `#create-bridge` manual command that guides step-by-step through creating a new MCP bridge
14. THE Ecosystem SHALL include a `#template [name]` manual command that loads and customizes a template from the knowledge base
15. THE Ecosystem SHALL include a `#checklist [name]` manual command that loads an interactive checklist with progress tracking
16. THE Ecosystem SHALL include a `#qa-plan` manual command that generates a comprehensive test strategy for a project
17. WHEN a new Steering_File is created, THE Ecosystem SHALL register the Steering_File in `index.md` under the appropriate section (Always, Auto, or Manual Commands)
18. FOR ALL auto-loading Steering_Files, each file SHALL contain a YAML frontmatter with `inclusion: auto`, `description`, and `globs` fields

---

### Wymaganie 12: Wiedza o kreacji MCP Bridges (instrukcje bazujące na istniejących bridge'ach)

**User Story:** Jako programista, chcę mieć kompletną wiedzę i instrukcje do tworzenia własnych MCP bridges, bazujące na analizie 10 istniejących bridge'ów w repozytorium, aby gdy napiszę "zbuduj MCP bridge do X" — agent już wiedział jak to zrobić na podstawie sprawdzonych wzorców.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `mcp-bridge-creator` Skill that is built by analyzing ALL existing bridges in `mcp-bridges/` (bmi, engage, fclm, outlook, policy, quicksuite, rainbow, rodeo, slack, shared) and extracting common patterns, architecture, and best practices into a comprehensive creation guide
2. THE `mcp-bridge-creator` Skill SHALL document the proven bridge architecture extracted from existing bridges: Python entry point with httpx for HTTP, browser-cookie3 for cookie extraction, Playwright CookieRefresher (from `mcp-bridges/shared/`) for session refresh, MCP server stdio transport, and environment variable configuration via `mcp.json`
3. THE `mcp-bridge-creator` Skill SHALL include concrete code templates derived from existing bridges for: REST API bridge (pattern from bmi, fclm, rodeo, rainbow), GraphQL bridge (pattern from engage, policy), web scraping bridge with session/cookie auth (pattern from quicksuite), and email/messaging bridge (pattern from slack, outlook)
4. THE Ecosystem SHALL include a `#create-bridge` manual command Steering_File that guides the user step-by-step through creating a new MCP bridge: 1) analyze target API (REST/GraphQL/WebSocket), 2) choose template from existing patterns, 3) create Python entry point, 4) define tools with @app.list_tools() and @app.call_tool(), 5) configure environment variables, 6) add to mcp.json with disabled=true, 7) write test file, 8) test with Kiro
5. THE Ecosystem SHALL include an `mcp-session-bridge-advanced` Skill extending the existing `mcp-session-bridge` with advanced patterns extracted from existing bridges: Kerberos/SSO authentication (from Amazon internal bridges), JWT token refresh with configurable interval (from engage, policy), rate limiting, retry logic with exponential backoff, multi-site configuration, and cookie size management
6. WHEN a user asks to create a new MCP bridge, THE Ecosystem SHALL activate `mcp-bridge-creator` and `mcp-builder` Skills, analyze the target API type, select the most appropriate existing bridge as reference template, and guide the user through the complete creation process
7. THE `mcp-bridge-creator` Skill SHALL include a troubleshooting section based on lessons learned from existing bridges: cookie expiration and auto-refresh (CookieRefresher pattern), CORS issues, SSO redirect handling, connection timeout debugging, and cookie size limits
8. THE `mcp-bridge-creator` Skill SHALL reference the `mcp.json` configuration format with examples from existing entries, including: command path, args, env variables (BASE_URL, COOKIE, TOKEN patterns), disabled flag, and autoApprove list
9. THE `mcp-bridge-creator` Skill SHALL document the shared utilities in `mcp-bridges/shared/` (cookie_refresher.py) and how to reuse them in new bridges

---

### Wymaganie 13: Integracja holistyczna i spójność ekosystemu

**User Story:** Jako maintainer ekosystemu, chcę aby wszystkie nowe komponenty były w pełni zintegrowane z istniejącym ekosystemem, aby zachować spójność, odkrywalność i automatyczną aktywację.

#### Kryteria akceptacji

1. WHEN any new component (Agent, Skill, Hook, Steering_File, MCP_Bridge) is added, THE Ecosystem SHALL update `skill-activation-map.md` with appropriate file pattern mappings
2. WHEN any new component is added, THE Ecosystem SHALL update `index.md` with the new entry in the correct section
3. WHEN a new Skill is added, THE Skill SHALL contain a complete SKILL.md file with: name, version (1.0.0), description, tags array, and 4 content sections (Overview, Patterns, Anti-patterns, Examples)
4. WHEN a new Agent is added, THE Agent SHALL be connected to at least 2 relevant Skills and registered in the agent delegation list in `rules-common.md`
5. THE Ecosystem SHALL maintain a maximum of 10 active MCP servers and 80 tools as defined by the context-strategy constraints
6. THE Ecosystem SHALL update `README.md` with accurate counts and listings for all new components
7. FOR ALL new components, THE Ecosystem SHALL log the addition in `.kiro/knowledge/lessons.md` with date, component type, and integration notes
8. THE Ecosystem SHALL ensure no naming conflicts exist between new and existing components across all component types

---

### Wymaganie 14: Cognitive Personas rozszerzone

**User Story:** Jako użytkownik, chcę mieć dodatkowe cognitive personas dla nowych domen (AI researcher, operations manager, content creator, financial analyst), aby agent mógł przełączać się między trybami eksperckimi.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `#persona-ai-researcher` Steering_File that activates AI/ML Skills, sets analytical tone, and prioritizes experimentation and evaluation metrics
2. THE Ecosystem SHALL include a `#persona-ops-manager` Steering_File that activates FC_Operations Skills, sets data-driven tone, and prioritizes metrics, SLAs, and operational efficiency
3. THE Ecosystem SHALL include a `#persona-content-creator` Steering_File that activates content creation Skills, sets creative tone, and prioritizes engagement, SEO, and audience targeting
4. THE Ecosystem SHALL include a `#persona-financial-controller` Steering_File that activates financial analysis Skills, sets precise analytical tone, and prioritizes accuracy, compliance, and risk assessment
5. THE Ecosystem SHALL include a `#persona-devops-sre` Steering_File that activates infrastructure and reliability Skills, sets incident-response tone, and prioritizes uptime, monitoring, and automation
6. THE Ecosystem SHALL include a `#persona-project-manager` Steering_File that activates project management Skills, sets delivery-focused tone, and prioritizes timelines, risks, dependencies, and stakeholder communication
7. THE Ecosystem SHALL include a `#persona-kaizen-sensei` Steering_File that activates Lean/Kaizen/Six Sigma Skills, sets continuous-improvement tone, and prioritizes waste elimination, root cause analysis, and measurable outcomes
8. THE Ecosystem SHALL include a `#persona-mentor` Steering_File that activates guided-mentor Agent, sets patient pedagogical tone, and prioritizes step-by-step explanations, understanding verification, and progressive complexity
9. WHEN a persona is activated, THE Ecosystem SHALL load the persona-specific Skills and adjust communication style accordingly while maintaining the base Polish language preference

---

### Wymaganie 15: Jakość i testowalność ekosystemu

**User Story:** Jako maintainer, chcę aby ekosystem miał mechanizmy walidacji spójności, testowania skills i monitorowania jakości, aby zapewnić niezawodność po rozszerzeniu.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `#ecosystem-health` manual command that validates: all Skills have complete SKILL.md files, all Agents reference existing Skills, all Hooks have valid JSON configuration, and Skill_Activation_Map has no orphaned entries
2. THE Ecosystem SHALL include a `#skill-test` manual command that validates a specific Skill by checking SKILL.md format compliance, tag consistency, and cross-reference integrity
3. THE Ecosystem SHALL include an `ecosystem-validator` Hook that triggers WHEN any file in `.kiro/skills/`, `.kiro/agents/`, or `.kiro/hooks/` is modified, and THE Hook SHALL verify structural integrity of the modified component
4. THE Ecosystem SHALL maintain a `ecosystem-stats` Steering_File that provides current counts of all component types and identifies coverage gaps by domain
5. FOR ALL Skill SKILL.md files, THE Parser SHALL parse the SKILL.md into structured sections, and THE Pretty_Printer SHALL format structured sections back into valid SKILL.md files
6. FOR ALL valid SKILL.md structures, parsing then printing then parsing SHALL produce an equivalent structure (Round_Trip_Property)
7. IF the `#ecosystem-health` command detects inconsistencies, THEN THE Ecosystem SHALL generate a remediation report listing each issue with a suggested fix

---

### Wymaganie 16: Project Management — zarządzanie projektami

**User Story:** Jako project manager i team lead, chcę mieć kompletny zestaw skills i agenta do zarządzania projektami (Agile, Scrum, Kanban, Waterfall, SAFe), aby agent wspierał mnie w planowaniu, śledzeniu postępów i raportowaniu.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `project-manager` Agent with expertise in Agile/Scrum/Kanban methodologies, sprint planning, backlog grooming, stakeholder management, risk tracking, and delivery forecasting
2. THE Ecosystem SHALL include a `scrum-master` Skill covering sprint ceremonies (planning, daily, review, retro), velocity tracking, burndown/burnup charts, impediment resolution, and team health metrics
3. THE Ecosystem SHALL include a `kanban-flow` Skill covering WIP limits, lead time/cycle time analysis, cumulative flow diagrams, bottleneck identification, and pull-based workflow optimization
4. THE Ecosystem SHALL include a `project-planning` Skill covering work breakdown structure (WBS), critical path method (CPM), Gantt chart creation, resource allocation, dependency mapping, and milestone tracking
5. THE Ecosystem SHALL include a `agile-estimation` Skill covering story points, T-shirt sizing, Planning Poker facilitation, Monte Carlo simulation for delivery forecasting, and velocity-based sprint capacity planning
6. THE Ecosystem SHALL include a `safe-framework` Skill covering Scaled Agile Framework: PI Planning, Agile Release Train, Solution Train, portfolio management, and value stream mapping at enterprise scale
7. THE Ecosystem SHALL include a `stakeholder-management` Skill covering RACI matrix creation, communication plans, status report templates, executive summary writing, and escalation protocols
8. THE Ecosystem SHALL include a `risk-management-pm` Skill covering risk register creation, probability/impact matrix, mitigation strategies, contingency planning, and risk burndown tracking
9. THE Ecosystem SHALL include a `#pm-plan` manual command that activates project planning Skills and guides through project initiation: scope definition, timeline, resources, risks, and communication plan
10. THE Ecosystem SHALL include a `#sprint` manual command that guides through sprint ceremony preparation: planning agenda, review demo script, retrospective format selection, and action item tracking
11. WHEN the user works on project management documents (*.md in `project/**`, `pm/**`, or `planning/**`), THE Skill_Activation_Map SHALL recommend project-planning and scrum-master Skills

---

### Wymaganie 17: Kaizen i Lean — specjaliści ciągłego doskonalenia

**User Story:** Jako manager operacyjny i lider Kaizen, chcę mieć zaawansowane skills i agenta dedykowanego do metodologii Lean/Kaizen/Six Sigma, aby agent był ekspertem od ciągłego doskonalenia procesów na poziomie Amazon.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `kaizen-specialist` Agent with expertise in Lean manufacturing, Six Sigma (DMAIC/DMADV), Toyota Production System, Theory of Constraints, and Amazon Operational Excellence
2. THE Ecosystem SHALL include a `lean-six-sigma` Skill covering DMAIC methodology (Define, Measure, Analyze, Improve, Control), statistical process control, process capability analysis (Cp, Cpk), and Six Sigma belt-level project templates
3. THE Ecosystem SHALL include a `value-stream-mapping-advanced` Skill covering current state mapping, future state design, information flow analysis, lead time reduction, and takt time calculation
4. THE Ecosystem SHALL include a `5s-audit` Skill covering Sort/Set/Shine/Standardize/Sustain audit checklists, scoring rubrics, photo documentation templates, and improvement tracking dashboards
5. THE Ecosystem SHALL include a `root-cause-analysis-advanced` Skill covering 5 Whys, Ishikawa (fishbone) diagrams, fault tree analysis, Pareto analysis, and A3 problem-solving format
6. THE Ecosystem SHALL include a `gemba-walk` Skill covering walk preparation checklists, observation templates, question frameworks, finding documentation, and follow-up action tracking
7. THE Ecosystem SHALL include a `kaizen-event-facilitator` Skill covering event planning (3-5 day format), team selection, scope definition, rapid improvement cycles, and results documentation with before/after metrics
8. THE Ecosystem SHALL include a `tps-principles` Skill covering Just-in-Time (JIT), Jidoka (autonomation), Heijunka (production leveling), Andon systems, and Poka-Yoke (error-proofing) patterns
9. THE Ecosystem SHALL include a `theory-of-constraints` Skill covering bottleneck identification, Drum-Buffer-Rope scheduling, throughput accounting, and the Five Focusing Steps
10. THE Ecosystem SHALL include a `#kaizen` manual command that activates all Lean/Kaizen Skills and guides through a structured improvement cycle: identify waste → measure current state → analyze root causes → implement improvements → verify results
11. THE Ecosystem SHALL include a `#a3` manual command that guides through creating an A3 problem-solving report: background, current condition, goal, root cause analysis, countermeasures, implementation plan, and follow-up
12. THE `kaizen-specialist` Agent SHALL connect to existing `operational-excellence`, `process-mapping`, and `statistical-analysis` Skills for holistic improvement analysis

---

### Wymaganie 18: Guided Mentor Agent — prowadzenie za rękę

**User Story:** Jako osoba bez doświadczenia w danym temacie, chcę mieć agenta-mentora który poprowadzi mnie krok po kroku przez dowolny proces — od programowania przez zarządzanie po kreację treści — tłumacząc wszystko jak dziecku i upewniając się że rozumiem każdy krok.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `guided-mentor` Agent that acts as a patient, step-by-step instructor for ANY topic covered by the ecosystem, adapting explanation depth to the user's demonstrated knowledge level
2. THE `guided-mentor` Agent SHALL detect the user's expertise level based on: vocabulary used, questions asked, and errors made, and SHALL dynamically adjust complexity of explanations (beginner → intermediate → advanced)
3. WHEN the user invokes `#teach-me [topic]`, THE `guided-mentor` Agent SHALL create a structured learning path with numbered steps, prerequisites check, and progress tracking
4. THE `guided-mentor` Agent SHALL follow the "explain → demonstrate → practice → verify" pedagogy cycle for each concept: first explain the concept in simple terms, then show a concrete example, then ask the user to try, then verify understanding
5. THE Ecosystem SHALL include a `step-by-step-builder` Skill covering: project scaffolding walkthroughs, tool installation guides, configuration tutorials, and "from zero to working" guides for any technology in the ecosystem
6. THE Ecosystem SHALL include a `beginner-friendly-coding` Skill covering: explaining code line by line, variable naming rationale, control flow visualization, debugging strategies for beginners, and common mistake prevention
7. THE Ecosystem SHALL include a `learning-path-generator` Skill covering: prerequisite mapping, skill dependency graphs, recommended learning order, milestone definitions, and progress assessment questions
8. WHEN the user expresses confusion or asks "what does this mean?", THE `guided-mentor` Agent SHALL immediately switch to simplified explanation mode with analogies, diagrams (ASCII/Mermaid), and real-world comparisons
9. THE `guided-mentor` Agent SHALL proactively ask "Czy to jest jasne? Mam wyjaśnić coś dokładniej?" after each major step, and SHALL NOT proceed until the user confirms understanding
10. THE Ecosystem SHALL include a `#guide [goal]` manual command that activates the guided-mentor Agent with a specific end goal (e.g., `#guide create a REST API in Python`) and creates a complete step-by-step plan from current state to goal
11. THE `guided-mentor` Agent SHALL maintain a session-persistent progress tracker showing: completed steps, current step, remaining steps, and estimated time to completion
12. WHEN the user makes an error, THE `guided-mentor` Agent SHALL explain WHAT went wrong, WHY it happened, and HOW to fix it — without judgment, using encouraging language
13. THE `guided-mentor` Agent SHALL be able to delegate to specialist agents (e.g., `rust-reviewer`, `ml-engineer`) when deep domain expertise is needed, while maintaining the mentoring conversation flow
14. THE Ecosystem SHALL include a `#explain-like-5 [concept]` manual command that explains any technical concept using simple analogies, no jargon, and progressive complexity layers

---

### Wymaganie 19: Skills — Zaawansowane wzorce architektoniczne i systemowe

**User Story:** Jako senior developer i architekt, chcę mieć skills do zaawansowanych wzorców architektonicznych (event sourcing, CQRS, microservices, DDD), aby agent wspierał projektowanie skalowalnych systemów.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `event-sourcing` Skill covering event store design, event versioning, projections, snapshots, and eventual consistency patterns
2. THE Ecosystem SHALL include a `cqrs-patterns` Skill covering command/query separation, read model optimization, event-driven CQRS, and materialized views
3. THE Ecosystem SHALL include a `microservices-advanced` Skill covering service decomposition strategies, saga patterns, circuit breakers, API gateway patterns, service mesh, and distributed tracing
4. THE Ecosystem SHALL include a `ddd-tactical` Skill covering aggregates, entities, value objects, domain events, repositories, and bounded context mapping
5. THE Ecosystem SHALL include a `system-design-interview` Skill covering scalability patterns, load balancing, caching strategies, database sharding, CDN design, and capacity estimation
6. THE Ecosystem SHALL include a `data-engineering` Skill covering ETL/ELT pipelines, data lake architecture, stream processing (Kafka, Kinesis), data quality frameworks, and data governance
7. WHEN the user invokes `#architect`, THE Ecosystem SHALL offer activation of event-sourcing, cqrs-patterns, microservices-advanced, and ddd-tactical Skills as contextual recommendations

---

### Wymaganie 20: Skills — Testowanie zaawansowane i Quality Engineering

**User Story:** Jako QA engineer i developer, chcę mieć skills do zaawansowanego testowania (contract testing, mutation testing, visual regression, load testing), aby agent pokrywał pełne spektrum quality assurance.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `contract-testing` Skill covering Pact/Spring Cloud Contract, consumer-driven contracts, provider verification, and contract evolution strategies
2. THE Ecosystem SHALL include a `mutation-testing` Skill covering Stryker (JS/TS), mutmut (Python), pitest (Java), mutation score interpretation, and surviving mutant analysis
3. THE Ecosystem SHALL include a `visual-regression-testing` Skill covering Percy, Chromatic, BackstopJS, screenshot comparison strategies, and visual diff review workflows
4. THE Ecosystem SHALL include a `load-testing` Skill covering k6, Locust, JMeter, load test scenario design, performance baseline establishment, and bottleneck identification
5. THE Ecosystem SHALL include a `test-strategy` Skill covering test pyramid optimization, risk-based testing, test data management, test environment strategy, and quality gates definition
6. THE Ecosystem SHALL include a `#qa-plan` manual command that generates a comprehensive test strategy for a project including: test levels, tools, coverage targets, and automation priorities

---

### Wymaganie 21: Skills — UX/UI Design i Accessibility

**User Story:** Jako frontend developer i designer, chcę mieć skills do projektowania interfejsów użytkownika, design systems i accessibility, aby agent wspierał tworzenie użytecznych i dostępnych aplikacji.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `ux-design-patterns` Skill covering user research methods, wireframing, prototyping, usability heuristics (Nielsen), information architecture, and user flow mapping
2. THE Ecosystem SHALL include a `design-system-builder` Skill covering component library architecture, design tokens, theming, documentation, versioning, and Storybook integration
3. THE Ecosystem SHALL include a `accessibility-expert` Skill covering WCAG 2.2 guidelines, ARIA patterns, screen reader testing, keyboard navigation, color contrast analysis, and accessibility audit methodology
4. THE Ecosystem SHALL include a `responsive-design` Skill covering mobile-first approach, breakpoint strategy, fluid typography, container queries, and progressive enhancement
5. THE Ecosystem SHALL include a `css-architecture` Skill covering BEM, CSS Modules, Tailwind CSS patterns, CSS-in-JS, CSS custom properties, and performance optimization
6. WHEN the user edits files matching `*.css`, `*.scss`, `*.styled.*`, or `tailwind.config.*`, THE Skill_Activation_Map SHALL recommend css-architecture and design-system-builder Skills

---

### Wymaganie 22: Knowledge Base — rozbudowana baza wiedzy

**User Story:** Jako użytkownik ekosystemu, chcę mieć rozbudowaną bazę wiedzy z szablonami, checklistami i referencjami, aby agent miał natychmiastowy dostęp do sprawdzonych wzorców i procedur.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `.kiro/knowledge/templates/` directory with ready-to-use templates for: PR description, ADR (Architecture Decision Record), RFC, postmortem, 1:1 meeting notes, sprint review, and project kickoff
2. THE Ecosystem SHALL include a `.kiro/knowledge/checklists/` directory with checklists for: production deployment, security review, code review, new hire onboarding, incident response, and release management
3. THE Ecosystem SHALL include a `.kiro/knowledge/references/` directory with quick-reference cards for: HTTP status codes, regex patterns, Git commands, SQL joins, design patterns, and algorithm complexity
4. THE Ecosystem SHALL include a `#template [name]` manual command that loads and customizes a template from the knowledge base
5. THE Ecosystem SHALL include a `#checklist [name]` manual command that loads an interactive checklist with progress tracking
6. WHEN the user starts a new project or task, THE Ecosystem SHALL suggest relevant templates and checklists from the knowledge base based on the task type


---

### Wymaganie 23: Onboarding i dokumentacja ekosystemu

**User Story:** Jako nowy użytkownik ekosystemu Kiro Power Agent, chcę mieć interaktywny przewodnik i cheat sheet, abym szybko zrozumiał możliwości ekosystemu i wiedział od czego zacząć.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `#tour` manual command that provides an interactive walkthrough of the ecosystem: available agents, key skills, hooks, manual commands, and cognitive personas — with examples for each
2. THE Ecosystem SHALL include an `ecosystem-cheat-sheet` reference document in `.kiro/knowledge/references/` listing: all manual commands (#) with one-line descriptions, all cognitive personas, all agents with domains, and top 20 most useful skills
3. THE Ecosystem SHALL include a `#quickstart [domain]` manual command that provides a domain-specific quick start guide (e.g., `#quickstart python`, `#quickstart management`, `#quickstart devops`)
4. THE Ecosystem SHALL include a `getting-started.md` Steering_File with `inclusion: manual` that explains the 3-layer architecture, how to activate skills, how to use personas, and how to invoke manual commands
5. WHEN a user's first message in a session contains "help", "pomoc", or "co umiesz", THE Ecosystem SHALL suggest running `#tour` for a guided overview

---

### Wymaganie 24: Internacjonalizacja i multi-language

**User Story:** Jako programista tworzący aplikacje wielojęzyczne, chcę mieć skills do internacjonalizacji (i18n) i generowania dokumentacji w wielu językach, aby agent wspierał tworzenie globalnych produktów.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `i18n-patterns` Skill covering react-intl, i18next, vue-i18n, gettext, ICU message format, pluralization rules, RTL support, and locale-aware formatting (dates, numbers, currencies)
2. THE Ecosystem SHALL include a `multi-language-docs` Skill covering parallel documentation generation in multiple languages, translation memory patterns, terminology consistency, and automated translation review workflows
3. THE Ecosystem SHALL include a `locale-testing` Skill covering pseudo-localization, string length testing, character encoding validation, and locale-specific edge cases
4. WHEN the user edits files matching `**/locales/**`, `**/i18n/**`, or `*.po` patterns, THE Skill_Activation_Map SHALL recommend i18n-patterns Skill

---

### Wymaganie 25: Data Visualization i Dashboard Building

**User Story:** Jako developer i analyst, chcę mieć skills do tworzenia interaktywnych dashboardów i zaawansowanych wizualizacji danych, aby agent wspierał budowę narzędzi analitycznych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `dashboard-builder` Skill covering interactive dashboard creation in HTML/JS/CSS, chart library selection (Chart.js, Recharts, ECharts, Plotly), layout patterns, real-time data updates, and responsive dashboard design
2. THE Ecosystem SHALL include a `grafana-as-code` Skill covering Grafana dashboard JSON/YAML definitions, provisioning, alerting rules, variable templates, and panel types
3. THE Ecosystem SHALL include a `data-viz-best-practices` Skill covering chart type selection, color accessibility, data-ink ratio, misleading chart prevention, and storytelling with data
4. WHEN the user edits files matching `**/dashboards/**`, `**/grafana/**`, or `*.dashboard.*`, THE Skill_Activation_Map SHALL recommend dashboard-builder and grafana-as-code Skills

---

### Wymaganie 26: API Documentation i Versioning

**User Story:** Jako API developer, chcę mieć skills do automatycznego generowania dokumentacji API i zarządzania wersjami, aby API było dobrze udokumentowane i kompatybilne wstecz.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `api-docs-generator` Skill covering OpenAPI/Swagger spec generation, Postman collection creation, API reference documentation, SDK generation, and interactive API playground setup
2. THE Ecosystem SHALL include an `api-versioning` Skill covering URL versioning, header versioning, content negotiation, deprecation strategies, migration guides, and backward compatibility testing
3. THE Ecosystem SHALL include a `postman-patterns` Skill covering collection organization, environment variables, pre-request scripts, test scripts, and CI/CD integration with Newman
4. WHEN the user edits files matching `**/openapi.*`, `**/swagger.*`, or `*.postman_collection.json`, THE Skill_Activation_Map SHALL recommend api-docs-generator Skill

---

### Wymaganie 27: Database Advanced — Redis, MongoDB, Elasticsearch

**User Story:** Jako backend developer, chcę mieć dedykowane skills dla Redis, MongoDB i Elasticsearch, aby agent był ekspertem w tych technologiach poza PostgreSQL.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `redis-patterns` Skill covering caching strategies (cache-aside, write-through, write-behind), pub/sub, streams, Lua scripting, data structures (sorted sets, HyperLogLog), and cluster configuration
2. THE Ecosystem SHALL include a `mongodb-patterns` Skill covering schema design (embedding vs referencing), aggregation pipeline, indexing strategies, change streams, transactions, and Atlas configuration
3. THE Ecosystem SHALL include an `elasticsearch-patterns` Skill covering mapping design, query DSL, aggregations, analyzers, index lifecycle management, and search relevance tuning
4. WHEN the user edits files matching `**/redis/**`, `*.redis.*`, or containing Redis client imports, THE Skill_Activation_Map SHALL recommend redis-patterns Skill
5. WHEN the user edits files matching `**/mongo/**`, `*.mongo.*`, or containing MongoDB/Mongoose imports, THE Skill_Activation_Map SHALL recommend mongodb-patterns Skill

---

### Wymaganie 28: Multi-Cloud Patterns

**User Story:** Jako cloud architect, chcę mieć skills do GCP, Azure i multi-cloud patterns, aby agent wspierał projektowanie rozwiązań niezależnych od dostawcy chmury.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `gcp-patterns` Skill covering Cloud Run, Cloud Functions, BigQuery, Pub/Sub, Cloud Storage, Firestore, and GKE patterns
2. THE Ecosystem SHALL include an `azure-patterns` Skill covering Azure Functions, Cosmos DB, Service Bus, Blob Storage, AKS, and Azure DevOps patterns
3. THE Ecosystem SHALL include a `multi-cloud` Skill covering cloud-agnostic architecture patterns, abstraction layers, Terraform multi-provider, cost comparison, and vendor lock-in avoidance strategies
4. WHEN the user edits files matching `**/gcp/**` or `gcloud*`, THE Skill_Activation_Map SHALL recommend gcp-patterns Skill
5. WHEN the user edits files matching `**/azure/**` or `az*`, THE Skill_Activation_Map SHALL recommend azure-patterns Skill

---

### Wymaganie 29: Web Performance i Database Performance

**User Story:** Jako developer dbający o wydajność, chcę mieć dedykowane skills do optymalizacji web performance i database performance, aby agent proaktywnie identyfikował i rozwiązywał problemy wydajnościowe.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `web-performance` Skill covering Core Web Vitals (LCP, FID, CLS), Lighthouse auditing, bundle analysis (webpack-bundle-analyzer), lazy loading, image optimization (WebP, AVIF), code splitting, and CDN configuration
2. THE Ecosystem SHALL include a `database-performance` Skill covering query optimization (EXPLAIN ANALYZE), index strategies (B-tree, GIN, GiST), connection pooling (PgBouncer, HikariCP), N+1 query detection, slow query logging, and database profiling
3. THE Ecosystem SHALL include a `#perf-audit` manual command that runs a comprehensive performance audit: frontend (bundle size, Core Web Vitals), backend (response times, memory), and database (slow queries, missing indexes)
4. WHEN the user edits files matching `webpack.config.*`, `vite.config.*`, or `next.config.*`, THE Skill_Activation_Map SHALL recommend web-performance Skill

---

### Wymaganie 30: Communication i Collaboration Skills

**User Story:** Jako manager i team lead, chcę mieć skills do prowadzenia spotkań, rozwiązywania konfliktów i coachingu prezentacyjnego, aby agent wspierał miękkie umiejętności zarządzania.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `meeting-facilitator` Skill covering agenda preparation, timeboxing, decision-making frameworks, action item tracking, meeting notes templates, and follow-up protocols
2. THE Ecosystem SHALL include a `conflict-resolution` Skill covering feedback frameworks (SBI — Situation/Behavior/Impact, COIN — Context/Observation/Impact/Next), difficult conversations, mediation techniques, and de-escalation strategies
3. THE Ecosystem SHALL include a `presentation-coach` Skill covering public speaking structure (hook/body/close), slide design principles, storytelling techniques, audience engagement, and Q&A preparation
4. THE Ecosystem SHALL include a `#meeting-prep [type]` manual command that generates meeting preparation materials based on type (1:1, team sync, stakeholder review, brainstorm, retrospective)

---

### Wymaganie 31: Career Development

**User Story:** Jako pracownik Amazon na dowolnym poziomie, chcę mieć skills do planowania kariery, przygotowania do awansu i interview prep, aby agent wspierał mój rozwój zawodowy.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `career-growth` Skill covering development plan creation, promotion document writing (Amazon promo doc format), self-assessment frameworks, skill gap analysis, and mentoring relationship management
2. THE Ecosystem SHALL include an `interview-prep` Skill covering system design interview patterns, behavioral interview (STAR method), coding challenge strategies, Amazon Leadership Principles alignment, and mock interview facilitation
3. THE Ecosystem SHALL include a `#promo-doc` manual command that guides through creating an Amazon-style promotion document with accomplishments, impact metrics, and leadership principle examples
4. THE Ecosystem SHALL include a `#interview [type]` manual command that starts a mock interview session (system-design, behavioral, coding, bar-raiser)

---

### Wymaganie 32: Advanced Automation — Scheduling, Webhooks, Events

**User Story:** Jako backend developer, chcę mieć skills do zaawansowanej automatyzacji (scheduling, webhooks, event-driven), aby agent wspierał budowę niezawodnych systemów asynchronicznych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `cron-scheduler` Skill covering cron expression syntax, task scheduling patterns, job queues (Celery, Bull, Sidekiq, Hangfire), distributed scheduling, and failure recovery
2. THE Ecosystem SHALL include a `webhook-patterns` Skill covering webhook design, payload signing (HMAC), retry logic with exponential backoff, idempotency keys, delivery guarantees, and webhook testing tools
3. THE Ecosystem SHALL include an `event-driven-patterns` Skill covering event bus architecture, message queues (RabbitMQ, SQS, Kafka), event sourcing integration, dead letter queues, and exactly-once processing patterns
4. WHEN the user edits files matching `**/workers/**`, `**/jobs/**`, `**/queues/**`, or `**/events/**`, THE Skill_Activation_Map SHALL recommend cron-scheduler and event-driven-patterns Skills

---

### Wymaganie 33: Documentation as Code

**User Story:** Jako developer i tech writer, chcę mieć skills do tworzenia dokumentacji jako kod (Docusaurus, MkDocs, diagramy), aby dokumentacja była wersjonowana, automatycznie budowana i zawsze aktualna.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `docs-as-code` Skill covering Docusaurus, MkDocs (Material theme), Sphinx, VitePress, automated API docs generation, versioned documentation, and search integration
2. THE Ecosystem SHALL include a `diagram-as-code` Skill covering Mermaid (flowcharts, sequence, class, ER, Gantt), PlantUML, D2, Structurizr (C4 model), and diagram embedding in Markdown
3. THE Ecosystem SHALL include a `#docs-init [framework]` manual command that scaffolds a documentation site with the specified framework (docusaurus, mkdocs, vitepress)
4. WHEN the user edits files matching `docs/**/*.md`, `**/docusaurus.config.*`, or `mkdocs.yml`, THE Skill_Activation_Map SHALL recommend docs-as-code Skill

---

### Wymaganie 34: Mobile Advanced

**User Story:** Jako mobile developer, chcę mieć zaawansowane skills do React Native i App Store Optimization, aby agent wspierał budowę i dystrybucję aplikacji mobilnych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `react-native-advanced` Skill covering native modules, Hermes engine optimization, Fabric architecture, TurboModules, performance profiling, and platform-specific code patterns
2. THE Ecosystem SHALL include an `app-store-optimization` Skill covering ASO strategies, screenshot design, app description optimization, keyword research, review management, and A/B testing for store listings
3. THE Ecosystem SHALL include a `mobile-ci-cd` Skill covering Fastlane, EAS Build (Expo), code signing, TestFlight/Play Console distribution, and automated release workflows
4. WHEN the user edits files matching `*.swift`, `*.m`, `*.java` in `android/**` or `ios/**` directories, THE Skill_Activation_Map SHALL recommend react-native-advanced Skill

---

### Wymaganie 35: Compliance i Governance

**User Story:** Jako compliance officer i security manager, chcę mieć skills do SOX, ISO 27001 i data governance, aby agent wspierał spełnianie wymogów regulacyjnych i zarządzanie danymi.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `sox-compliance` Skill covering Sarbanes-Oxley IT controls, audit trail requirements, access control documentation, change management procedures, and evidence collection
2. THE Ecosystem SHALL include an `iso27001` Skill covering Information Security Management System (ISMS), risk assessment methodology, Statement of Applicability, control implementation, and internal audit procedures
3. THE Ecosystem SHALL include a `data-governance` Skill covering data classification schemes, retention policies, data lineage tracking, data quality frameworks, master data management, and privacy impact assessments
4. THE Ecosystem SHALL include a `#compliance-check [framework]` manual command that runs a compliance assessment against the specified framework (SOX, ISO27001, GDPR, SOC2)

---

### Wymaganie 36: Cost Optimization i Technical Debt

**User Story:** Jako engineering manager i architect, chcę mieć skills do optymalizacji kosztów chmury i zarządzania długiem technicznym, aby agent wspierał podejmowanie świadomych decyzji ekonomicznych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `cloud-cost-optimization` Skill covering AWS Cost Explorer analysis, reserved instance planning, spot instance strategies, right-sizing recommendations, cost allocation tags, and savings plans evaluation
2. THE Ecosystem SHALL include a `technical-debt-tracker` Skill covering debt identification (code smells, outdated dependencies, missing tests), prioritization frameworks (cost of delay, interest rate metaphor), payoff planning, and debt dashboard creation
3. THE Ecosystem SHALL include a `#cost-review` manual command that analyzes project infrastructure costs and suggests optimization opportunities
4. THE Ecosystem SHALL include a `#tech-debt` manual command that scans the codebase for technical debt indicators and generates a prioritized remediation plan

---

### Wymaganie 37: Regex i Text Processing

**User Story:** Jako developer, chcę mieć dedykowany skill do zaawansowanych wyrażeń regularnych i przetwarzania tekstu, aby agent był ekspertem od regex i parsowania danych tekstowych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `regex-master` Skill covering advanced regex patterns (lookahead, lookbehind, named groups, backreferences, atomic groups), performance optimization (catastrophic backtracking prevention), cross-language differences (PCRE, RE2, JavaScript), and common recipes (email, URL, IP, date parsing)
2. THE Ecosystem SHALL include a `text-processing` Skill covering log parsing patterns, CSV/TSV processing, structured text extraction, template engines (Jinja2, Handlebars, Mustache), and text diffing/patching algorithms
3. THE Ecosystem SHALL include a `#regex [pattern]` manual command that explains a regex pattern step by step, tests it against sample data, and suggests optimizations

---

### Wymaganie 38: Git Advanced i Monorepo

**User Story:** Jako developer pracujący w dużych repozytoriach, chcę mieć zaawansowane skills do Git i monorepo management, aby agent wspierał złożone workflow'y wersjonowania.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `git-advanced` Skill covering interactive rebase, git bisect, cherry-pick strategies, reflog recovery, subtree/submodule management, sparse checkout, git hooks (husky, lint-staged), and commit signing (GPG)
2. THE Ecosystem SHALL include a `monorepo-patterns` Skill covering Nx, Turborepo, Lerna, pnpm workspaces, shared packages, build caching, affected detection, release management (changesets), and dependency graph analysis
3. THE Ecosystem SHALL include a `git-forensics` Skill covering blame analysis, commit archaeology, code ownership tracking, contribution statistics, and change frequency analysis for hotspot detection
4. WHEN the user edits files matching `nx.json`, `turbo.json`, `lerna.json`, or `pnpm-workspace.yaml`, THE Skill_Activation_Map SHALL recommend monorepo-patterns Skill

---

### Wymaganie 39: Error Handling Patterns (cross-language)

**User Story:** Jako developer, chcę mieć dedykowany skill do wzorców obsługi błędów across languages, aby agent pomagał budować niezawodne systemy z czytelną obsługą błędów.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `error-handling-patterns` Skill covering Result/Either pattern (Rust, TypeScript, Kotlin), error boundaries (React), global error handlers, structured error responses (RFC 7807 Problem Details), error taxonomy (operational vs programmer errors), and retry patterns with circuit breakers
2. THE Ecosystem SHALL include a `structured-error-logging` Skill covering JSON structured logging, correlation IDs, error context enrichment, log levels strategy, and error aggregation patterns (Sentry, Datadog, CloudWatch)
3. WHEN the user creates error handling code (try/catch, Result types, error middleware), THE Ecosystem SHALL recommend error-handling-patterns Skill

---

### Wymaganie 40: Migration Patterns

**User Story:** Jako developer i architect, chcę mieć skill do planowania i wykonywania migracji (frameworki, bazy danych, cloud, języki), aby agent prowadził mnie przez złożone procesy migracyjne.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `migration-patterns` Skill covering framework migration (React→Next.js, Express→Fastify, Django→FastAPI), database migration (MySQL→PostgreSQL, SQL→NoSQL), cloud migration (on-prem→AWS, AWS→multi-cloud), language migration (JavaScript→TypeScript, Python 2→3), and monolith→microservices decomposition
2. THE Ecosystem SHALL include a `#migrate [from] [to]` manual command that generates a migration plan with: risk assessment, step-by-step procedure, rollback strategy, testing checkpoints, and estimated timeline
3. THE `migration-patterns` Skill SHALL include strangler fig pattern, parallel run strategy, feature flag-based migration, and data migration with zero downtime

---

### Wymaganie 41: Feature Flags i A/B Testing Engineering

**User Story:** Jako developer i product manager, chcę mieć skills do feature flags i A/B testing, aby agent wspierał gradual rollouts i eksperymentowanie oparte na danych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `feature-flags` Skill covering LaunchDarkly, Unleash, custom implementations, gradual rollouts (percentage-based, user-segment), kill switches, flag lifecycle management, and technical debt from stale flags
2. THE Ecosystem SHALL include an `ab-testing-engineering` Skill covering experiment design, statistical significance calculation, sample size estimation, implementation patterns (client-side, server-side, edge), metric tracking, and guardrail metrics
3. WHEN the user edits files matching `**/flags/**`, `**/experiments/**`, or `**/features/**`, THE Skill_Activation_Map SHALL recommend feature-flags Skill

---

### Wymaganie 42: Structured Logging i Distributed Tracing

**User Story:** Jako backend developer i SRE, chcę mieć skills do structured logging i distributed tracing, aby agent wspierał budowę obserwowalnych systemów.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `structured-logging` Skill covering JSON logging format, correlation IDs, log levels strategy, ELK stack (Elasticsearch, Logstash, Kibana), CloudWatch Logs Insights, log aggregation patterns, and log-based alerting
2. THE Ecosystem SHALL include a `distributed-tracing` Skill covering OpenTelemetry traces, Jaeger, AWS X-Ray, span design, context propagation, trace sampling strategies, and trace-based debugging
3. WHEN the user edits files matching `**/logging/**`, `**/tracing/**`, or `**/observability/**`, THE Skill_Activation_Map SHALL recommend structured-logging and distributed-tracing Skills

---

### Wymaganie 43: API Gateway i Service Mesh

**User Story:** Jako backend architect, chcę mieć skills do API Gateway i Service Mesh patterns, aby agent wspierał projektowanie infrastruktury komunikacyjnej mikroserwisów.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `api-gateway-patterns` Skill covering Kong, AWS API Gateway, Traefik, rate limiting implementation, authentication/authorization at gateway, request/response transformation, and API composition patterns
2. THE Ecosystem SHALL include a `service-mesh-patterns` Skill covering Istio, Linkerd, mTLS configuration, traffic management (canary, mirror, fault injection), circuit breaking at mesh level, and observability integration
3. WHEN the user edits files matching `**/gateway/**`, `**/mesh/**`, or Istio/Linkerd configuration files, THE Skill_Activation_Map SHALL recommend api-gateway-patterns and service-mesh-patterns Skills

---

### Wymaganie 44: Frontend State Management

**User Story:** Jako frontend developer, chcę mieć dedykowany skill do state management patterns, aby agent był ekspertem od zarządzania stanem w aplikacjach frontendowych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `state-management` Skill covering Redux Toolkit, Zustand, Jotai, Recoil, Pinia (Vue), Svelte stores, signals (Angular/Solid), server state management (TanStack Query, SWR, Apollo Client), and state machine patterns (XState)
2. THE Ecosystem SHALL include guidance on when to use which solution: local state vs global state vs server state vs URL state, and trade-offs between each approach
3. WHEN the user edits files matching `**/store/**`, `**/stores/**`, `**/state/**`, or imports from state management libraries, THE Skill_Activation_Map SHALL recommend state-management Skill

---

### Wymaganie 45: CLI Tool Building

**User Story:** Jako developer budujący narzędzia CLI, chcę mieć skill do tworzenia profesjonalnych aplikacji wiersza poleceń, aby agent wspierał budowę CLI tools w różnych językach.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `cli-builder` Skill covering Commander.js/yargs (Node.js), Click/Typer (Python), Cobra (Go), clap (Rust), argument parsing, interactive prompts (Inquirer, questionary), progress bars, colored output (chalk, rich), configuration file management, and shell completion generation
2. THE Ecosystem SHALL include a `#cli-init [language]` manual command that scaffolds a CLI tool project with the specified language (node, python, go, rust) including argument parsing, help text, and basic commands
3. WHEN the user edits files matching `**/cli/**`, `**/commands/**`, or `**/cmd/**`, THE Skill_Activation_Map SHALL recommend cli-builder Skill

---

### Wymaganie 46: Caching Patterns (Application Level)

**User Story:** Jako backend developer, chcę mieć dedykowany skill do wzorców cachowania na poziomie aplikacji, aby agent pomagał projektować efektywne strategie cache.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `caching-patterns` Skill covering cache-aside (lazy loading), write-through, write-behind (write-back), read-through, cache invalidation strategies (TTL, event-based, version-based), CDN caching (CloudFront, Cloudflare), HTTP caching headers (Cache-Control, ETag, Last-Modified), stale-while-revalidate, and multi-layer caching (L1 in-memory, L2 Redis, L3 CDN)
2. THE Ecosystem SHALL include guidance on cache key design, cache stampede prevention (locking, probabilistic early expiration), and cache warming strategies

---

### Wymaganie 47: Email i Notification Systems

**User Story:** Jako developer budujący systemy komunikacji, chcę mieć skill do projektowania systemów email i notyfikacji, aby agent wspierał budowę niezawodnych kanałów komunikacji z użytkownikami.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `email-systems` Skill covering transactional email services (SendGrid, AWS SES, Postmark), email template engines (MJML, React Email, Maizzle), deliverability optimization (SPF, DKIM, DMARC), bounce handling, and unsubscribe management
2. THE Ecosystem SHALL include a `notification-systems` Skill covering push notifications (FCM, APNs), in-app notifications, notification preferences management, notification queuing, and multi-channel notification orchestration (email + push + SMS + Slack)
3. WHEN the user edits files matching `**/email/**`, `**/notifications/**`, or `**/mailers/**`, THE Skill_Activation_Map SHALL recommend email-systems and notification-systems Skills

---

### Wymaganie 48: File Processing i ETL

**User Story:** Jako data engineer i backend developer, chcę mieć skills do przetwarzania plików i budowy pipeline'ów ETL, aby agent wspierał pracę z danymi na dużą skalę.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `file-processing` Skill covering CSV/Excel parsing (pandas, Papa Parse), PDF generation (ReportLab, Puppeteer), image processing (Sharp, Pillow, ImageMagick), file upload patterns (multipart, presigned URLs, chunked upload, resumable upload), and file format conversion
2. THE Ecosystem SHALL include an `etl-patterns` Skill covering extract/transform/load pipeline design, batch processing (Apache Spark, dbt), stream processing (Kafka Streams, Flink), data quality checks, idempotent processing, and pipeline orchestration (Airflow, Dagster, Prefect)
3. WHEN the user edits files matching `**/etl/**`, `**/pipelines/**`, or `**/data-processing/**`, THE Skill_Activation_Map SHALL recommend etl-patterns Skill

---

### Wymaganie 49: Authentication Patterns (Deep)

**User Story:** Jako security-conscious developer, chcę mieć zaawansowany skill do wzorców autentykacji, aby agent był ekspertem od wszystkich metod uwierzytelniania.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `auth-patterns-advanced` Skill covering all OAuth2 grant types (authorization code + PKCE, client credentials, device code, refresh token rotation), SAML 2.0 integration, passkeys/WebAuthn implementation, magic link authentication, social login (Google, GitHub, Apple), session management patterns (stateful vs stateless), token storage strategies (httpOnly cookies vs localStorage), and multi-tenant authentication
2. THE Ecosystem SHALL include guidance on auth architecture decisions: when to use OAuth2 vs SAML vs passkeys, session vs JWT trade-offs, and centralized vs distributed auth
3. WHEN the user edits files matching `**/auth/**`, `**/login/**`, or `**/session/**`, THE Skill_Activation_Map SHALL recommend auth-patterns-advanced Skill

---

### Wymaganie 50: Microservices Communication Patterns

**User Story:** Jako backend architect, chcę mieć dedykowany skill do wzorców komunikacji między mikroserwisami, aby agent wspierał projektowanie niezawodnych systemów rozproszonych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `service-communication` Skill covering synchronous patterns (REST, gRPC, GraphQL federation), asynchronous patterns (event-driven, message queues, pub/sub), saga patterns (orchestration vs choreography), idempotency implementation, eventual consistency strategies, outbox pattern, and dead letter queue handling
2. THE Ecosystem SHALL include a `distributed-systems` Skill covering CAP theorem practical implications, consensus algorithms overview, distributed locking (Redlock), leader election, and split-brain prevention
3. WHEN the user edits files matching `**/services/**`, `**/microservices/**`, or `**/proto/**`, THE Skill_Activation_Map SHALL recommend service-communication Skill

---

### Wymaganie 51: Ecosystem Summary i Self-Documentation

**User Story:** Jako maintainer ekosystemu, chcę aby ekosystem automatycznie generował podsumowanie swoich możliwości, aby dokumentacja była zawsze aktualna i kompletna.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `#stats` manual command that generates a real-time summary: total agents, total skills, total hooks, total steering files, total manual commands, total personas, and coverage by domain
2. THE Ecosystem SHALL include a `#capabilities [domain]` manual command that lists all capabilities for a specific domain (e.g., `#capabilities python`, `#capabilities management`, `#capabilities security`)
3. THE Ecosystem SHALL include a `#what-can-you-do` manual command that generates a human-friendly overview of all ecosystem capabilities organized by use case (programming, management, content, analytics, security, automation)
4. THE Ecosystem SHALL include an `ecosystem-self-doc` Hook that triggers WHEN any component in `.kiro/` is added or modified, and THE Hook SHALL remind the agent to update README.md counts and index.md entries

---

### Wymaganie 52: Amazon Leadership Principles Framework

**User Story:** Jako manager Amazon, chcę mieć dedykowany skill do 16 Leadership Principles, aby agent pomagał mi pisać STAR stories, oceniać dokumenty pod kątem LP alignment i coachować zespół w oparciu o LP.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `amazon-leadership-principles` Skill covering all 16 Leadership Principles with: definition, behavioral indicators per level (L4-L8+), STAR story templates per LP, common interview questions per LP, and anti-patterns for each principle
2. THE Ecosystem SHALL include a `lp-story-writer` Skill covering STAR method (Situation, Task, Action, Result) story creation, impact quantification, LP alignment scoring, and story bank management
3. THE Ecosystem SHALL include a `#lp-check [document]` manual command that analyzes a document (promo doc, self-assessment, narrative) and scores its alignment with each relevant Leadership Principle, suggesting improvements
4. THE Ecosystem SHALL include a `#lp-story [principle]` manual command that guides through writing a STAR story for a specific Leadership Principle with prompts for each STAR component
5. THE `amazon-leadership-advisor` Agent SHALL use `amazon-leadership-principles` Skill to provide LP-based feedback on any management document

---

### Wymaganie 53: Amazon Operating Cadence (WBR/MBR/QBR/OP1/OP2)

**User Story:** Jako manager Amazon, chcę mieć kompletny skill do Amazon operating cadence — od WBR przez MBR/QBR do OP1/OP2 annual planning — aby agent wspierał mnie w każdym cyklu review.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `amazon-operating-cadence` Skill covering the full review hierarchy: Weekly Business Review (WBR), Monthly Business Review (MBR), Quarterly Business Review (QBR), OP1 (annual planning), OP2 (mid-year revision), and S-Team Goal Reviews
2. THE Ecosystem SHALL include an `input-output-metrics` Skill covering input metrics (controllable, leading) vs output metrics (lagging, results), metric trees, counter-metrics design, and the DMAIC approach to metric management
3. THE Ecosystem SHALL include a `metrics-deck-builder` Skill covering Amazon-style metrics deck creation: consistent layout week-over-week, 6-week trailing data, YoY comparisons, andon cord indicators, and exception-based narrative
4. THE Ecosystem SHALL include a `#wbr-prep` manual command that generates a WBR preparation template with: metric highlights, misses with root cause, action items from previous week, and new risks
5. THE Ecosystem SHALL include a `#op-plan` manual command that guides through OP1/OP2 annual planning: vision, tenets, strategic pillars, goals, resource asks, and dependencies
6. THE `metrics-deck-builder` Skill SHALL distinguish between input metrics (e.g., contacts per order, page load time) and output metrics (e.g., revenue, customer satisfaction) and recommend appropriate metric types for each business area

---

### Wymaganie 54: Portfolio i Program Management (PMO)

**User Story:** Jako program manager i PMO lead, chcę mieć skills do zarządzania portfelem projektów i programami cross-team, aby agent wspierał priorytetyzację, resource allocation i tracking na poziomie portfolio.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `portfolio-management` Skill covering project portfolio prioritization (weighted scoring, MoSCoW, WSJF), resource allocation across projects, portfolio health dashboard design, investment categorization (run/grow/transform), and portfolio rebalancing triggers
2. THE Ecosystem SHALL include a `program-management` Skill covering cross-team dependency management, program increment planning, milestone tracking across multiple teams, program risk register, and program-level status reporting
3. THE Ecosystem SHALL include a `capacity-planning` Skill covering team capacity modeling, skill-based resource allocation, utilization tracking, bench management, and hiring pipeline integration
4. THE Ecosystem SHALL include a `#portfolio-review` manual command that generates a portfolio health report: project status summary, resource utilization, risk heatmap, and investment allocation breakdown
5. THE `project-manager` Agent SHALL connect to portfolio-management and program-management Skills for enterprise-level project coordination

---

### Wymaganie 55: Strategy i Annual Planning

**User Story:** Jako senior manager (L6+), chcę mieć skills do planowania strategicznego, pisania business cases i tworzenia vision documents, aby agent wspierał mnie w long-term planning.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `strategy-planning` Skill covering 3-year vision creation, strategic pillars definition, goal cascading (company→org→team→individual), strategy map (Balanced Scorecard), and strategic initiative prioritization
2. THE Ecosystem SHALL include a `business-case-writer` Skill covering ROI justification documents, investment proposals, headcount request narratives, build-vs-buy analysis, and total cost of ownership (TCO) calculations
3. THE Ecosystem SHALL include a `vision-document` Skill covering Amazon-style vision documents: press release format, tenets, non-goals, success metrics, and timeline with milestones
4. THE Ecosystem SHALL include a `#strategy [horizon]` manual command that guides through strategic planning for the specified horizon (quarterly, annual, 3-year)
5. THE Ecosystem SHALL include a `#business-case` manual command that generates a business case template with: problem statement, proposed solution, alternatives considered, cost analysis, ROI projection, and risk assessment

---

### Wymaganie 56: Team Health i Employee Engagement

**User Story:** Jako people manager, chcę mieć skills do monitorowania zdrowia zespołu, analizy engagement i zapobiegania wypaleniu, aby agent wspierał mnie w budowaniu zdrowego zespołu.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `team-health-monitor` Skill covering team morale assessment frameworks, engagement survey analysis, burnout detection indicators, team dynamics assessment (Tuckman model, Lencioni's 5 dysfunctions), and psychological safety measurement
2. THE Ecosystem SHALL include a `diversity-inclusion` Skill covering D&I metrics tracking, inclusive leadership practices, bias awareness in hiring and reviews, ERG (Employee Resource Group) support, and inclusive meeting facilitation
3. THE Ecosystem SHALL include an `onboarding-manager` Skill covering new hire 30/60/90 day plans, buddy system setup, ramp-up tracking, onboarding checklist creation, and first-week/first-month experience design
4. THE Ecosystem SHALL include a `#team-health` manual command that generates a team health assessment template with: engagement indicators, attrition risk, skill gaps, workload balance, and recommended actions
5. THE Ecosystem SHALL include a `#onboard [role]` manual command that generates a role-specific onboarding plan with milestones, learning resources, and success criteria

---

### Wymaganie 57: Vendor i Contract Management

**User Story:** Jako manager odpowiedzialny za zewnętrznych dostawców, chcę mieć skills do zarządzania vendorami i kontraktami, aby agent wspierał mnie w evaluacji, negocjacjach i monitoringu SLA.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `vendor-management` Skill covering vendor evaluation criteria (technical, financial, cultural fit), vendor scorecard creation, SLA definition and monitoring, vendor risk assessment, and vendor relationship management
2. THE Ecosystem SHALL include a `procurement-patterns` Skill covering RFP (Request for Proposal) creation, RFI (Request for Information) templates, bid evaluation matrices, cost negotiation strategies, and contract terms checklist
3. THE Ecosystem SHALL include a `#rfp [service]` manual command that generates an RFP document template for the specified service type with: requirements, evaluation criteria, timeline, and terms

---

### Wymaganie 58: Time Management i Productivity

**User Story:** Jako manager z pełnym kalendarzem, chcę mieć skills do zarządzania czasem i optymalizacji produktywności, aby agent pomagał mi efektywnie planować tydzień i delegować zadania.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `time-management` Skill covering Eisenhower matrix application, time blocking strategies, meeting audit (which meetings to decline/delegate/shorten), calendar optimization, delegation frameworks (skill-will matrix), and energy management (matching task complexity to energy levels)
2. THE Ecosystem SHALL include a `delegation-framework` Skill covering delegation levels (tell, sell, consult, agree, advise, inquire, delegate), task-person matching, follow-up cadence, and accountability tracking
3. THE Ecosystem SHALL include a `#weekly-plan` manual command that generates a weekly planning template with: top 3 priorities, time blocks, delegation assignments, and meeting audit recommendations
4. THE Ecosystem SHALL include a `#meeting-audit` manual command that analyzes a calendar export and recommends: meetings to decline, meetings to shorten, meetings to convert to async, and optimal meeting-free blocks

---

### Wymaganie 59: Crisis Management i Business Continuity

**User Story:** Jako senior manager, chcę mieć skills do zarządzania kryzysowego i planowania ciągłości biznesowej, aby agent wspierał mnie w sytuacjach awaryjnych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `crisis-management` Skill covering crisis identification and classification, war room facilitation, crisis communication templates (internal, external, media), stakeholder notification chains, decision-making under pressure, and post-crisis review (hot wash)
2. THE Ecosystem SHALL include a `business-continuity` Skill covering Business Continuity Plan (BCP) creation, Disaster Recovery Plan (DRP), Recovery Time Objective (RTO) and Recovery Point Objective (RPO) definition, failover procedures, and tabletop exercise facilitation
3. THE Ecosystem SHALL include a `#crisis [type]` manual command that activates crisis management mode with: immediate action checklist, communication templates, and escalation paths for the specified crisis type (system outage, data breach, PR crisis, safety incident)

---

### Wymaganie 60: Negotiation i Influence

**User Story:** Jako manager pracujący cross-funkcyjnie, chcę mieć skills do negocjacji i wywierania wpływu bez autorytetu, aby agent wspierał mnie w trudnych rozmowach i alignment'ach.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `negotiation-skills` Skill covering BATNA (Best Alternative to Negotiated Agreement), ZOPA (Zone of Possible Agreement), principled negotiation (Harvard method), anchoring techniques, and win-win framing
2. THE Ecosystem SHALL include an `influence-without-authority` Skill covering stakeholder mapping, coalition building, reciprocity patterns, framing and reframing, and cross-functional alignment techniques
3. THE Ecosystem SHALL include a `#negotiate-prep [context]` manual command that generates negotiation preparation: interests analysis, BATNA identification, opening position, concession strategy, and walk-away point

---

### Wymaganie 61: Budgeting i Forecasting (rozszerzony)

**User Story:** Jako manager z odpowiedzialnością budżetową, chcę mieć zaawansowane skills do budżetowania i forecastingu, aby agent wspierał mnie w planowaniu finansowym na poziomie zespołu i organizacji.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `advanced-budgeting` Skill covering zero-based budgeting (ZBB), rolling forecasts (quarterly re-forecasting), variance analysis templates, headcount planning models (fully loaded cost, backfill timing), and budget defense narratives
2. THE Ecosystem SHALL include a `headcount-planning` Skill covering headcount request justification, role leveling, compensation benchmarking, hiring timeline modeling, and attrition impact analysis
3. THE Ecosystem SHALL include a `#budget [type]` manual command that generates a budget template for the specified type (annual, project, headcount, CapEx) with: line items, assumptions, scenarios (best/base/worst), and approval narrative

---

### Wymaganie 62: KPI Design i Dashboard Narratives

**User Story:** Jako manager operacyjny, chcę mieć skills do projektowania KPI i pisania narratywów do dashboardów, aby metryki były actionable i zrozumiałe dla stakeholderów.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include a `kpi-design` Skill covering input vs output metrics framework, leading vs lagging indicators, metric trees (decomposition), counter-metrics (guardrail metrics), metric definition templates (name, formula, data source, owner, target, threshold), and metric hygiene (avoiding vanity metrics)
2. THE Ecosystem SHALL include a `dashboard-narrative` Skill covering executive dashboard storytelling, metric commentary writing (what happened, why, so what, now what), exception-based reporting, and trend narrative with context
3. THE Ecosystem SHALL include a `#kpi-define [area]` manual command that guides through defining KPIs for a business area: identify objectives, select metrics, set targets, define thresholds, and create monitoring plan
4. THE Ecosystem SHALL include a `#metric-narrative [metric]` manual command that generates a narrative for a specific metric: current value, trend, root cause of deviation, and recommended actions

---

### Wymaganie 63: Organizational Design i Change at Scale

**User Story:** Jako senior leader (L7+), chcę mieć skills do projektowania organizacji i zarządzania zmianą na dużą skalę, aby agent wspierał mnie w transformacjach organizacyjnych.

#### Kryteria akceptacji

1. THE Ecosystem SHALL include an `org-design` Skill covering organizational structure patterns (functional, matrix, product-based, platform), span of control optimization, role definition (RACI at org level), team topology design (stream-aligned, platform, enabling, complicated-subsystem), and Conway's Law application
2. THE Ecosystem SHALL include a `change-at-scale` Skill extending existing change-management with: organizational transformation playbooks, culture change frameworks (Kotter's 8 steps, McKinsey 7S), merger/acquisition integration, restructuring communication, and change resistance management
3. THE Ecosystem SHALL include a `#org-review` manual command that analyzes current organizational structure and suggests optimizations: span of control, single points of failure, skill distribution, and team topology alignment
4. THE Ecosystem SHALL include a `#reorg-plan` manual command that guides through organizational restructuring: current state mapping, future state design, transition plan, communication strategy, and risk mitigation
