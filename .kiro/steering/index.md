---
inclusion: manual
description: "Spis treści wszystkich steering files, komend i skills"
---

# Kiro Power Agent — Spis treści steering files

## Always (ładowane zawsze)
- `coding-standards` — globalne standardy kodowania, git workflow, code review checklist
- `security` — bezpieczeństwo, auth, walidacja, OWASP, CodeQL, Semgrep
- `style` — styl komunikacji i pracy z użytkownikiem
- `rules-common` — immutability, file organization, design patterns, agent delegation
- `agent-patterns` — RIPER workflow, verification loop, orchestration, introspection
- `context-strategy` — zarządzanie kontekstem, lazy loading, session persistence
- `continuous-learning` — ekstrakcja wzorców, lessons learned, aktualizacja steering
- `skill-activation-map` — mapowanie plików na rekomendowane skills
- `senior-dev` — 11 żelaznych skilli Senior Developera (TDD flow, DoD, chirurgiczna precyzja, fail-fast, do's & don'ts)
- `self-critic.md` — meta-warstwa jakości (Critic_Block, 3 strictness levels, progressive checklists per Output_Type)

## Auto (ładowane gdy pasują globs)
- `databases` — PostgreSQL, MySQL, MongoDB, Redis, ORM, migracje
- `testing` — piramida testów, TDD, property-based, mutation testing
- `python-development` — Python, Django, FastAPI, async, type checking
- `web-development` — HTML/CSS/JS/TS, React, Next.js, Vue, Node.js
- `mobile-development` — React Native, Flutter, Expo
- `networking` — sieci, Docker, hosting, CI/CD, monitoring
- `innovation` — problem-solving, design patterns, debugowanie
- `tampermonkey` — userscripts, GM_* API
- `golang-patterns` — Go idiomy, error handling, concurrency
- `typescript-advanced` — zaawansowane typy, strict mode, monorepo
- `docker-patterns` — multi-stage builds, security, compose
- `api-design` — REST, pagination, rate limiting, OpenAPI
- `ci-cd-patterns` — GitHub Actions, deployment strategies
- `terraform-iac` — moduły, state management, best practices
- `springboot-patterns` — DI, REST, JPA, testing, actuator
- `security-advanced` — CodeQL, Semgrep, variant analysis (Trail of Bits)
- `rules-typescript` — strict mode, no-any, ESM, Zod
- `rules-python` — type hints, ruff, pytest, packaging
- `rules-golang` — error wrapping, interfaces, testing, linting
- `monorepo-package-hygiene` — pnpm/turbo package.json hygiene (main/types/exports/files) — auto-loaded when editing `packages/*/package.json`. Prevents the prod-boot chain bug class (5-commit debug chain 2026-05-11 on shared-types + shared-utils).

## Manual Commands (wywoływane przez # w czacie)

### Core Workflow
- `#plan` — planowanie projektu
- `#tdd` — Test-Driven Development
- `#code-review` — code review checklist
- `#refactor` — refaktoryzacja
- `#security-audit` — audyt bezpieczeństwa
- `#e2e-test` — testy E2E
- `#debug` — systematyczne debugowanie
- `#build-fix` — naprawa błędów budowania

### Agent Lifecycle
- `#learn` — continuous learning
- `#learn-eval` — ekstrakcja i ewaluacja wzorców
- `#verify` — verification loop
- `#checkpoint` — checkpoint stanu pracy
- `#eval` — ewaluacja kodu

### Architecture & Docs
- `#architect` — projektowanie architektury
- `#optimize` — optymalizacja wydajności
- `#doc-update` — aktualizacja dokumentacji
- `#test-coverage` — analiza pokrycia testami

### Multi-Agent
- `#orchestrate` — multi-agent coordination
- `#multi-plan` — task decomposition
- `#multi-execute` — orchestrated execution
- `#multi-backend` — backend orchestration
- `#multi-frontend` — frontend orchestration

### Language-Specific
- `#go-review` — Go code review
- `#go-test` — Go TDD
- `#go-build` — Go build fix
- `#python-review` — Python code review

### Knowledge Management
- `#skill-create` — generowanie skills z git history
- `#instinct-status` — wyświetlanie learned instincts
- `#instinct-import` — import instynktów
- `#instinct-export` — eksport instynktów
- `#evolve` — ewolucja instynktów w skills
- `#sessions` — zarządzanie sesjami

### Cognitive Personas
- `#context-dev` — tryb development
- `#context-review` — tryb review
- `#context-research` — tryb research
- `#context-debug` — tryb debug
- `#persona-senior-architect` — persona senior architect
- `#persona-security-auditor` — persona security auditor
- `#persona-performance-engineer` — persona performance engineer

### Nowe komendy (v1.7.0 parity)
- `#multi-workflow` — 6-phase multi-service development workflow
- `#update-codemaps` — generowanie token-lean dokumentacji architektury
- `#pm2` — PM2 zarządzanie procesami i serwisami

## Nowe Skills (v1.7.0 parity — 15 dodatkowych)

### Business & Content
- `article-writing` — long-form writing w zadanym głosie
- `content-engine` — multi-platform social content i repurposing
- `market-research` — market, competitor, investor research
- `investor-materials` — pitch decks, one-pagers, financial models
- `investor-outreach` — personalized fundraising outreach

### Data & Documents
- `clickhouse-io` — ClickHouse analytics, queries, data engineering
- `nutrient-document-processing` — PDF, OCR, document conversion

### Presentation
- `frontend-slides` — HTML presentation builder z PPTX conversion

### Swift / iOS
- `swift-concurrency` — Swift 6.2 async/await, actors, structured concurrency
- `swift-actor-persistence` — thread-safe Swift data persistence
- `swift-protocol-di-testing` — protocol-based DI for testable Swift
- `liquid-glass-design` — iOS 26 Liquid Glass design system
- `foundation-models-on-device` — Apple on-device LLM

### Meta
- `project-guidelines-example` — template for project-specific skills
- `configure-ecc` — interactive installation/configuration wizard


### Nowe komendy (SuperClaude parity)
- `#brainstorm` — structured brainstorming z technikami (SCAMPER, Mind Map, 6 Hats)
- `#estimate` — szacowanie czasu i złożoności (optimistic/realistic/pessimistic)
- `#business-panel` — multi-expert strategic analysis (5 perspektyw)
- `#explain` — wyjaśnianie kodu na 3 poziomach
- `#reflect` — retrospektywa sesji z lessons learned
- `#spawn` — parallel task execution

### Self Critic
- `#critic` — force Critic_Block dla trywialnych odpowiedzi
- `#no-critic` — skip Critic_Block (blokowane w High_Risk_Context)
- `#critic-light` / `#critic-balanced` / `#critic-paranoid` — strictness override
- `#critic-explain` — rozszerzone wyjaśnienie ostatniego Critic_Block

## Nowe Skills (Trail of Bits extended — 7 dodatkowych)
- `variant-analysis` v2.0 — rozbudowany 5-step process z Trail of Bits
- `differential-review` — security-focused diff review z git history
- `insecure-defaults` — detect insecure configs, hardcoded credentials
- `sharp-edges` — error-prone APIs, footgun designs
- `audit-context-building` — ultra-granular code analysis for audits
- `ask-questions` — clarify requirements before implementing
- `property-based-testing` — PBT guidance for multiple languages


## Nowe Skills (ComposioHQ/awesome-claude-skills — 15 dodatkowych)

### Document Processing
- `docx-processing` — tworzenie/edycja Word documents
- `pdf-processing` — ekstrakcja tekstu, tabel, merge PDF
- `xlsx-processing` — arkusze, formuły, wykresy
- `pptx-processing` — slajdy, layouts, templates

### Development
- `d3-visualization` — D3.js charts i interactive data viz
- `prompt-engineering` — techniki prompt engineering (CoT, Few-Shot, Role)
- `software-architecture` — Clean Architecture, SOLID, DDD, CQRS
- `subagent-driven-development` — dispatch subagents z code review checkpoints
- `root-cause-tracing` — trace errors back to original trigger
- `git-worktrees` — isolated git worktrees for parallel development

### Process & Knowledge
- `deep-research` — autonomous multi-step research z source validation
- `kaizen` — continuous improvement (PDCA, 7 Wastes)
- `tapestry` — interlink documents into knowledge networks

### Security & Forensics
- `computer-forensics` — digital forensics analysis
- `threat-hunting-sigma` — Sigma detection rules for threat hunting


## Nowe Skills (ComposioHQ extended — 23 dodatkowych, nie-programistyczne)

### Data Analysis & Business
- `csv-data-summarizer` — automatyczna analiza CSV z insights i wizualizacjami
- `meeting-insights-analyzer` — analiza transkryptów spotkań
- `lead-research-assistant` — identyfikacja i kwalifikacja leadów
- `competitive-ads-extractor` — analiza reklam konkurencji

### Branding & Marketing
- `domain-name-brainstormer` — generowanie nazw domen
- `twitter-optimizer` — optymalizacja tweetów pod algorytm
- `brand-guidelines` — brand consistency i visual identity
- `internal-comms` — komunikacja wewnętrzna

### Media & Design
- `canvas-design` — tworzenie visual art w PNG/PDF
- `image-enhancer` — poprawa jakości obrazów
- `video-downloader` — pobieranie video z YouTube
- `youtube-transcript` — transkrypcje i podsumowania YouTube
- `slack-gif-creator` — tworzenie GIF dla Slack

### Productivity
- `file-organizer` — inteligentna organizacja plików
- `invoice-organizer` — organizacja faktur i paragonów
- `resume-generator` — generowanie CV pod ofertę pracy

### Writing & Research
- `content-research-writer` — research + pisanie z cytowaniami
- `article-extractor` — ekstrakcja tekstu z web pages
- `family-history-research` — genealogia i historia rodziny

### Automation & Tools
- `mcp-builder` — tworzenie MCP servers
- `mcp-session-bridge` — MCP bridge do chronionych stron/API na aktywnej sesji użytkownika (cookies, tokeny z F12)
- `playwright-automation` — browser automation
- `n8n-workflows` — n8n workflow automation
- `metadata-extraction` — ekstrakcja metadanych z plików


## Corporate Data Analysis & BI (10 skills)
- `csv-data-summarizer` v2.0 — zaawansowana analiza danych korporacyjnych, KPI, Six Sigma
- `business-metrics-dashboard` — dashboardy KPI, OKR, WBR/MBR (Amazon style)
- `data-storytelling` — przekształcanie danych w compelling narratives
- `process-mapping` — flowcharts, swimlane, value stream mapping
- `statistical-analysis` — hypothesis testing, A/B testing, regression, Six Sigma
- `report-generator` — raporty korporacyjne: weekly, monthly, quarterly
- `competitive-intelligence` — analiza konkurencji: SWOT, Porter, feature comparison
- `risk-assessment` — ocena ryzyka: FMEA, risk matrix, Monte Carlo
- `okr-tracker` — OKR management: objectives, key results, check-ins
- `stakeholder-communication` — executive briefings, RACI, decision documents

## Corporate Content Creation (10 skills)
- `corporate-email-writer` — profesjonalne emaile: BLUF, escalations, status updates
- `technical-documentation` — design docs, runbooks, postmortems, ADR
- `presentation-creator` — prezentacje korporacyjne, storytelling, data viz
- `audit-report-writer` — raporty audytowe, compliance (SOC2, ISO, GDPR)
- `project-documentation` — project charter, scope, test plan, deployment plan
- `poster-designer` — plakaty, materiały wizualne, corporate branding
- `sop-writer` — Standard Operating Procedures, checklists, decision trees
- `change-management` — impact assessment, communication plan, ADKAR
- `newsletter-creator` — newslettery wewnętrzne, HTML templates
- `knowledge-base-builder` — baza wiedzy, wiki, FAQ, troubleshooting guides


---

# ═══════════════════════════════════════════════════════════════
# ECOSYSTEM EXPANSION — Nowe komponenty (v2.0)
# ═══════════════════════════════════════════════════════════════

## Nowe Agenty (Ecosystem Expansion)
- `ml-engineer` — PyTorch, TensorFlow, scikit-learn, MLOps, model training/evaluation/deployment
- `ai-architect` — LLM integration, RAG patterns, prompt engineering, fine-tuning, AI system design
- `operations-analyst` — FC operations metrics, labor planning, forecasting, quality/safety analysis
- `amazon-leadership-advisor` — WBR/MBR narratives, PRFAQ, 6-pagers, people management, LP coaching (L4-L8+)
- `rust-reviewer` — Rust ownership, lifetimes, async, unsafe review, Cargo ecosystem
- `frontend-specialist` — React, Vue, Svelte, accessibility, performance budgets, design systems
- `sre-engineer` — Kubernetes, monitoring, incident response, chaos engineering, reliability
- `legal-advisor` — contract review, license compatibility, GDPR/CCPA, policy generation
- `financial-analyst` — P&L modeling, budgeting, cost-benefit, ROI, CapEx/OpEx
- `project-manager` — Agile/Scrum/Kanban/SAFe, sprint planning, backlog, stakeholder mgmt, risk tracking
- `kaizen-specialist` — Lean, Six Sigma (DMAIC), TPS, Theory of Constraints, value stream mapping, OpEx
- `guided-mentor` — adaptacyjny mentor krok-po-kroku, explain→demonstrate→practice→verify pedagogy

## Nowe Skills — Języki programowania
- `rust-patterns` — ownership, borrowing, lifetimes, Result/Option, async/Tokio, macros
- `rust-testing` — unit/integration tests, proptest, fuzzing, benchmarks
- `kotlin-patterns` — coroutines, sealed classes, data classes, extensions, KMP
- `ruby-rails-patterns` — Rails conventions, ActiveRecord, RSpec, background jobs, API-only
- `flutter-dart-patterns` — widget composition, Riverpod/Bloc, platform channels, Dart 3
- `graphql-patterns` — schema design, resolvers, subscriptions, federation, caching, N+1
- `grpc-patterns` — protobuf, streaming, interceptors, load balancing
- `wasm-patterns` — Rust/C++/Go → WASM, WASI, component model, browser integration
- `svelte-patterns` — SvelteKit, reactivity, stores, SSR, form actions
- `elixir-phoenix-patterns` — OTP, GenServer, LiveView, Ecto, distributed systems

## Nowe Skills — AI/ML
- `ml-pipeline` — data preprocessing, feature engineering, training, hyperparameter tuning, evaluation
- `llm-integration` — OpenAI/Anthropic/Bedrock API, token mgmt, streaming, function calling, structured output
- `rag-patterns` — chunking, embeddings, vector DBs (Pinecone, Weaviate, pgvector), retrieval, reranking
- `fine-tuning-guide` — LoRA, QLoRA, dataset prep, evaluation, deployment
- `mlops-patterns` — MLflow, W&B, model versioning, A/B testing, drift monitoring, ML CI/CD
- `prompt-optimization` — CoT, few-shot, prompt chaining, eval frameworks, automated testing
- `ai-agent-builder` — multi-agent architectures, tool use, memory, planning, agent evaluation

## Nowe Skills — Amazon Management
- `wbr-narrative-writer` — Weekly Business Review narrative, metric commentary, root cause, action items
- `prfaq-generator` — Press Release / FAQ, Working Backwards, customer obsession framing
- `amazon-6-pager` — 6-page narrative memo, appendix, data-driven argumentation, tenets
- `people-management` — 1:1 templates, performance reviews, PIP, coaching, development plans
- `connections-analyzer` — Connections survey interpretation, sentiment, action planning, trends
- `labor-planning` — headcount forecasting, shift optimization, overtime, attrition, capacity
- `fc-safety-metrics` — safety incidents, OSHA metrics, near-miss, safety culture, corrective actions
- `fc-quality-metrics` — DPMO, defect rate, Pareto charts, control charts, quality improvement
- `operational-excellence` — Kaizen events, 5S, value stream mapping, Gemba, CI tracking
- `amazon-leadership-principles` — 16 LP, STAR stories, LP alignment scoring, behavioral examples
- `lp-story-writer` — LP-aligned STAR story generator, interview prep, promo doc narratives
- `amazon-operating-cadence` — WBR/MBR/QBR/OP1/OP2, cadence planning, review templates
- `input-output-metrics` — input vs output metrics framework, leading/lagging indicators, counter-metrics
- `metrics-deck-builder` — metrics presentations, executive decks, data visualization for reviews

## Nowe Skills — Analityka i Finanse
- `predictive-analytics` — time series (ARIMA, Prophet), anomaly detection, trend analysis, confidence intervals
- `financial-modeling` — P&L, cash flow, budget variance, scenario modeling
- `cost-benefit-analysis` — ROI, NPV/IRR, payback period, sensitivity analysis, decision matrices
- `capex-opex-tracker` — CapEx tracking, OpEx analysis, depreciation, budget allocation
- `kpi-anomaly-detector` — automated KPI anomaly detection, alerting, root cause, trend deviation
- `workforce-analytics` — productivity metrics, utilization, skill gaps, training ROI, retention modeling

## Nowe Skills — Project Management
- `scrum-master` — Scrum ceremonies, sprint planning, retrospectives, velocity, impediment removal
- `kanban-flow` — Kanban boards, WIP limits, flow metrics, cycle time, throughput
- `project-planning` — WBS, Gantt, milestones, dependencies, critical path, resource allocation
- `agile-estimation` — story points, planning poker, Monte Carlo, velocity-based forecasting
- `safe-framework` — SAFe PI planning, ART, solution train, WSJF prioritization, inspect & adapt
- `stakeholder-management` — stakeholder mapping, RACI, communication plans, expectation management
- `risk-management-pm` — risk register, probability/impact matrix, mitigation strategies, risk monitoring
- `portfolio-management` — portfolio prioritization, resource allocation, strategic alignment, governance
- `program-management` — cross-team dependencies, program increment, roadmap, milestone tracking
- `capacity-planning` — team capacity, sprint capacity, resource leveling, demand vs supply

## Nowe Skills — Kaizen / Lean
- `lean-six-sigma` — DMAIC/DMADV, statistical process control, process capability, Cp/Cpk
- `value-stream-mapping-advanced` — current/future state maps, lead time analysis, waste identification
- `5s-audit` — Sort, Set in Order, Shine, Standardize, Sustain — audit templates and scoring
- `root-cause-analysis-advanced` — 5 Whys, Ishikawa, fault tree, Pareto, A3 problem-solving
- `gemba-walk` — observation templates, waste identification, standard work verification
- `kaizen-event-facilitator` — 3-5 day event planning, team selection, scope, deliverables, follow-up
- `tps-principles` — JIT, Jidoka, Heijunka, Andon, Poka-Yoke, standard work, visual management
- `theory-of-constraints` — bottleneck identification, 5 focusing steps, drum-buffer-rope, throughput accounting

## Nowe Skills — Guided Mentor
- `step-by-step-builder` — decompose any topic into progressive steps, verify understanding at each stage
- `beginner-friendly-coding` — simplified explanations, analogies, visual examples, no jargon
- `learning-path-generator` — prerequisite mapping, milestone design, assessment checkpoints, adaptive pacing

## Nowe Skills — Kreacja treści
- `video-script-writer` — script structure, shot lists, narration timing, B-roll, platform formatting
- `podcast-show-notes` — episode summaries, timestamps, key takeaways, guest bios, SEO descriptions
- `seo-content-optimizer` — keyword research, meta descriptions, heading structure, internal linking, readability
- `technical-blog-writer` — tutorial structure, code samples, progressive complexity, developer targeting
- `copywriting` — ad copy, landing pages, email sequences, A/B variants, conversion-focused
- `translation-localization` — PL/EN/DE/ES/FR translation, context-aware terminology, cultural adaptation
- `social-media-manager` — content calendars, engagement strategies, hashtags, analytics

## Nowe Skills — Security / Legal
- `contract-reviewer` — contract analysis, clause identification, risk assessment, NDA review
- `gdpr-ccpa-compliance` — data protection audit, consent management, DPIA, breach notification
- `license-checker` — OSS license compatibility, SPDX, dependency audit, license obligations
- `policy-generator` — privacy policy, ToS, acceptable use, cookie policy, data retention
- `penetration-testing` — OWASP methodology, vulnerability assessment, exploit verification, reporting
- `supply-chain-security` — SBOM, dependency scanning, provenance verification, SLSA framework
- `incident-forensics` — evidence collection, timeline reconstruction, IOC analysis, incident reporting

## Nowe Skills — DevOps / SRE
- `kubernetes-patterns` — Helm charts, operators, resource management, networking, RBAC, GitOps
- `monitoring-observability` — Prometheus, Grafana, Datadog, alerting, SLI/SLO/SLA, dashboards
- `incident-response` — incident playbooks, severity classification, communication, postmortem, on-call
- `chaos-engineering` — Chaos Monkey, Litmus, failure injection, steady-state hypothesis, blast radius
- `pulumi-iac` — Pulumi with TypeScript/Python, state management, stacks, component resources
- `aws-patterns` — AWS Well-Architected, Lambda, ECS/EKS, S3, DynamoDB, CloudFormation
- `cicd-advanced` — multi-stage pipelines, canary deployments, feature flags, rollback strategies

## Nowe Skills — Frontend / UX
- `ux-design-patterns` — user flows, wireframes, prototyping, usability heuristics, design thinking
- `design-system-builder` — component library, design tokens, Storybook, documentation, versioning
- `accessibility-expert` — WCAG 2.2, ARIA, screen readers, keyboard navigation, color contrast
- `responsive-design` — mobile-first, breakpoints, fluid typography, container queries, responsive images
- `css-architecture` — BEM, CSS Modules, Tailwind, CSS-in-JS, custom properties, cascade layers
- `state-management` — Redux, Zustand, TanStack Query, Jotai, signals, server state vs client state
- `web-performance` — Core Web Vitals (LCP, FID, CLS), Lighthouse, bundle optimization, lazy loading

## Nowe Skills — Architektura
- `event-sourcing` — event store, projections, snapshots, versioning, CQRS integration
- `cqrs-patterns` — command/query separation, read models, eventual consistency, event handlers
- `microservices-advanced` — saga pattern, circuit breaker, service mesh, API gateway, distributed tracing
- `ddd-tactical` — aggregates, entities, value objects, domain events, repositories, bounded contexts
- `system-design-interview` — scalability, load balancing, caching, database sharding, CAP theorem
- `data-engineering` — ETL/ELT, streaming (Kafka, Kinesis), data lakes, data warehouses, dbt
- `service-communication` — saga, outbox pattern, idempotency, event-driven, request-reply
- `distributed-systems` — CAP theorem, consensus (Raft, Paxos), distributed locking, CRDTs

## Nowe Skills — Testowanie
- `contract-testing` — Pact, consumer-driven contracts, provider verification, contract broker
- `mutation-testing` — Stryker, pitest, mutation operators, mutation score, surviving mutants
- `visual-regression-testing` — Percy, Chromatic, screenshot comparison, visual diff, baseline management
- `load-testing` — k6, Locust, JMeter, load profiles, performance baselines, bottleneck identification
- `test-strategy` — test pyramid, risk-based testing, test plan, coverage strategy, test environments

## Nowe Skills — Database Advanced
- `redis-patterns` — caching strategies, pub/sub, streams, Lua scripting, cluster, sentinel
- `mongodb-patterns` — aggregation pipeline, schema design, indexing, sharding, change streams
- `elasticsearch-patterns` — search queries, analyzers, mappings, aggregations, cluster management
- `database-performance` — query optimization, EXPLAIN plans, indexing strategies, connection pooling, profiling

## Nowe Skills — Cloud / Infrastructure
- `gcp-patterns` — GKE, Cloud Run, BigQuery, Pub/Sub, Cloud Functions, IAM
- `azure-patterns` — AKS, Azure Functions, Cosmos DB, Service Bus, Azure DevOps
- `multi-cloud` — cloud-agnostic patterns, Terraform multi-provider, cost comparison, migration
- `api-gateway-patterns` — Kong, AWS API Gateway, rate limiting, authentication, request transformation
- `service-mesh-patterns` — Istio, Linkerd, mTLS, traffic management, observability, circuit breaking
- `cloud-cost-optimization` — reserved instances, spot/preemptible, right-sizing, cost allocation, FinOps

## Nowe Skills — Communication / Career
- `meeting-facilitator` — agenda design, facilitation techniques, decision-making, action items, follow-up
- `conflict-resolution` — mediation, active listening, de-escalation, win-win negotiation
- `presentation-coach` — slide design, storytelling, delivery techniques, Q&A preparation
- `career-growth` — career ladder, skill development, mentorship, visibility, promotion strategy
- `interview-prep` — system design interviews, behavioral (STAR), coding interviews, mock sessions
- `negotiation-skills` — BATNA, ZOPA, Harvard method, anchoring, concession strategy
- `influence-without-authority` — stakeholder influence, coalition building, persuasion techniques

## Nowe Skills — Automation / Tools
- `cron-scheduler` — Celery, Bull, Sidekiq, cron expressions, job queues, retry strategies
- `webhook-patterns` — webhook design, signature verification, retry logic, idempotency, event filtering
- `event-driven-patterns` — RabbitMQ, SQS, Kafka, event schemas, dead letter queues, ordering
- `feature-flags` — LaunchDarkly, Unleash, flag lifecycle, gradual rollout, kill switches
- `ab-testing-engineering` — experiment design, statistical significance, feature flags, metrics collection
- `cli-builder` — Commander.js, Click, Cobra, argument parsing, interactive prompts, output formatting
- `caching-patterns` — cache invalidation, CDN, multi-layer caching, cache stampede prevention, TTL strategies
- `error-handling-patterns` — Result/Either, error boundaries, retry with backoff, circuit breaker, graceful degradation
- `structured-error-logging` — structured logs, correlation IDs, error classification, alerting integration
- `migration-patterns` — framework migrations, DB migrations, cloud migrations, strangler fig, feature parity
- `technical-debt-tracker` — debt identification, prioritization, payoff estimation, tracking dashboard

## Nowe Skills — Brainstorming
- `design-thinking` — empathize, define, ideate, prototype, test — full design thinking process
- `scenario-planning` — future scenarios, impact analysis, strategic options, contingency planning
- `innovation-frameworks` — Blue Ocean, Jobs-to-be-Done, TRIZ, lateral thinking, SCAMPER
- `decision-frameworks` — decision matrices, Cynefin, OODA loop, pre-mortem, Delphi method
- `retrospective-facilitator` — retro formats (sailboat, 4Ls, starfish), action items, follow-through

## Nowe Skills — Compliance / Governance
- `sox-compliance` — SOX controls, audit trails, segregation of duties, financial reporting
- `iso27001` — ISMS implementation, risk assessment, controls, audit preparation, certification
- `data-governance` — data classification, lineage, quality, retention policies, data catalog
- `org-design` — team topologies, Conway's Law, span of control, org restructuring
- `change-at-scale` — Kotter 8-step, McKinsey 7S, ADKAR, large-scale transformation

## Nowe Skills — Strategy / Budget / Team
- `strategy-planning` — 3-year vision, goal cascading, strategic pillars, OKR alignment
- `business-case-writer` — ROI analysis, investment proposals, executive summary, risk/benefit
- `vision-document` — vision statements, mission alignment, strategic narrative, stakeholder buy-in
- `advanced-budgeting` — zero-based budgeting, rolling forecasts, variance analysis, budget templates
- `headcount-planning` — workforce planning, hiring pipeline, attrition modeling, cost per hire
- `kpi-design` — metric trees, leading/lagging indicators, counter-metrics, measurement frameworks
- `dashboard-narrative` — executive storytelling, metric commentary, insight extraction, action recommendations
- `team-health-monitor` — team surveys, burnout indicators, morale tracking, engagement metrics
- `diversity-inclusion` — D&I metrics, inclusive hiring, ERG support, bias detection, culture assessment
- `onboarding-manager` — 30/60/90 day plans, buddy system, knowledge transfer, ramp-up tracking
- `vendor-management` — vendor scorecards, SLA monitoring, contract negotiation, performance reviews
- `procurement-patterns` — RFP creation, bid evaluation, vendor selection, contract management
- `time-management` — Eisenhower matrix, time blocking, Pomodoro, deep work, meeting optimization
- `delegation-framework` — delegation levels, RACI, accountability, follow-up, skill-based assignment
- `crisis-management` — war room setup, communication cascade, decision-making under pressure, recovery
- `business-continuity` — BCP/DRP, RTO/RPO, failover procedures, testing, regulatory compliance

## Nowe Skills — Remaining
- `i18n-patterns` — react-intl, i18next, gettext, locale management, RTL support
- `multi-language-docs` — multi-language documentation generation, translation workflows
- `locale-testing` — locale-specific testing, date/number formats, character encoding
- `dashboard-builder` — dashboard design, widget composition, real-time updates, drill-down
- `grafana-as-code` — Grafana provisioning, dashboard JSON, alerting rules, data sources
- `data-viz-best-practices` — chart selection, color theory, accessibility, storytelling with data
- `api-docs-generator` — OpenAPI/Swagger, Postman collections, API reference, interactive docs
- `api-versioning` — URL/header/query versioning, deprecation strategy, backward compatibility
- `postman-patterns` — collections, environments, pre-request scripts, tests, Newman CI
- `docs-as-code` — Docusaurus, MkDocs, VitePress, versioned docs, CI/CD for docs
- `diagram-as-code` — Mermaid, PlantUML, D2, C4 model, architecture diagrams
- `react-native-advanced` — Hermes, Fabric, TurboModules, native modules, performance
- `app-store-optimization` — ASO, screenshots, descriptions, keywords, ratings optimization
- `mobile-ci-cd` — Fastlane, EAS Build, code signing, beta distribution, release management
- `structured-logging` — JSON logging, ELK stack, correlation IDs, log levels, log aggregation
- `distributed-tracing` — OpenTelemetry, Jaeger, Zipkin, trace propagation, span analysis
- `email-systems` — SendGrid, SES, email templates, deliverability, transactional vs marketing
- `notification-systems` — push notifications, in-app, multi-channel, preference management
- `file-processing` — CSV/PDF/image processing, upload handling, streaming, format conversion
- `etl-patterns` — Airflow, Dagster, streaming ETL, data quality, idempotent pipelines
- `auth-patterns-advanced` — OAuth2 all flows, passkeys/WebAuthn, SAML, SSO, session management
- `regex-master` — advanced regex patterns, cross-language differences, performance, debugging
- `text-processing` — log parsing, template engines, text transformation, NLP preprocessing
- `git-advanced` — interactive rebase, bisect, hooks, reflog, worktrees, subtrees
- `monorepo-patterns` — Nx, Turborepo, Lerna, workspace management, dependency graph
- `git-forensics` — git blame, archaeology, commit analysis, contributor patterns

## Nowe Skills — MCP Bridge Knowledge
- `mcp-bridge-creator` — step-by-step guide do budowy nowych MCP bridges, templates, best practices
- `mcp-session-bridge-advanced` — zaawansowane bridge patterns, session management, cookie/token handling

## Nowe Hooks
- `performance-budget-check` — sprawdzanie budżetu wydajności (bundle size, Core Web Vitals)
- `a11y-check` — automatyczny audyt accessibility (axe-core, WCAG violations)
- `api-contract-validation` — walidacja kontraktów API (OpenAPI schema, breaking changes)
- `secret-scanning` — skanowanie sekretów w kodzie (beyond .env, regex patterns, entropy)
- `dependency-freshness` — sprawdzanie aktualności zależności (outdated, vulnerabilities)
- `todo-tracker` — śledzenie TODO/FIXME/HACK w kodzie, raportowanie, aging
- `ecosystem-validator` — walidacja spójności ekosystemu (naming, references, completeness)
- `ecosystem-self-doc` — automatyczne generowanie dokumentacji ekosystemu (counts, listings)

## Nowe Cognitive Personas
- `#persona-ai-researcher` — AI/ML skills, analytical tone, experimentation focus
- `#persona-ops-manager` — FC operations skills, data-driven tone, metrics/SLA focus
- `#persona-content-creator` — content creation skills, creative tone, engagement/SEO focus
- `#persona-financial-controller` — financial analysis skills, precise tone, accuracy/compliance focus
- `#persona-devops-sre` — infrastructure/reliability skills, incident-response tone, uptime/monitoring focus
- `#persona-project-manager` — PM skills, delivery-focused tone, timelines/risks/dependencies focus
- `#persona-kaizen-sensei` — Lean/Kaizen/Six Sigma skills, CI tone, waste elimination/root cause focus
- `#persona-mentor` — guided-mentor agent, patient pedagogical tone, step-by-step explanations

## Nowe Komendy Manualne (Ecosystem Expansion)

### Mentoring
- `#teach-me` — guided learning session on any topic
- `#guide` — step-by-step walkthrough of a process
- `#explain-like-5` — simplified explanation for beginners

### Kaizen
- `#kaizen` — start Kaizen improvement cycle (enhanced)
- `#a3` — A3 problem-solving report

### Project Management
- `#pm-plan` — project planning with WBS, timeline, resources
- `#sprint` — sprint planning and management
- `#portfolio-review` — portfolio-level review and prioritization

### MCP
- `#create-bridge` — guided MCP bridge creation wizard

### Knowledge Base
- `#template` — access knowledge base templates (PR, ADR, RFC, postmortem)
- `#checklist` — access knowledge base checklists (deployment, security, onboarding)

### Quality
- `#qa-plan` — quality assurance plan generation
- `#ecosystem-health` — ecosystem health check and validation
- `#skill-test` — test a specific skill's functionality

### Domain Workflows
- `#ml-pipeline` — ML pipeline setup and execution
- `#amazon-doc` — Amazon-style document creation (6-pager, PRFAQ, narrative)
- `#incident` — incident response workflow
- `#forecast` — forecasting and predictive analytics
- `#legal-check` — legal/compliance review
- `#financial-model` — financial modeling workflow
- `#content-create` — content creation workflow
- `#k8s-deploy` — Kubernetes deployment workflow

### Amazon Leadership Principles
- `#lp-check` — LP alignment check for document/decision
- `#lp-story` — generate LP-aligned STAR story
- `#wbr-prep` — WBR preparation and narrative writing
- `#op-plan` — OP1/OP2 planning workflow

### Strategy / Budget
- `#strategy` — strategic planning session
- `#business-case` — business case document creation
- `#budget` — budgeting and financial planning
- `#kpi-define` — KPI design and metric tree creation
- `#metric-narrative` — dashboard narrative and metric commentary

### Team / HR
- `#team-health` — team health assessment
- `#onboard` — onboarding plan creation (30/60/90)
- `#rfp` — RFP creation and vendor evaluation

### Productivity
- `#weekly-plan` — weekly planning and prioritization
- `#meeting-audit` — meeting effectiveness audit

### Crisis
- `#crisis` — crisis management and war room setup

### Negotiation
- `#negotiate-prep` — negotiation preparation (BATNA, ZOPA)

### Compliance
- `#compliance-check` — compliance audit (SOX, ISO, GDPR)

### Org Design
- `#org-review` — organizational structure review
- `#reorg-plan` — reorganization planning

### Tools
- `#regex` — regex pattern builder and tester
- `#migrate` — migration planning and execution
- `#cli-init` — CLI tool scaffolding
- `#docs-init` — documentation site setup (Docusaurus, MkDocs)

### Performance
- `#perf-audit` — performance audit (web, API, database)
- `#cost-review` — cloud cost review and optimization
- `#tech-debt` — technical debt assessment and prioritization

### Career
- `#promo-doc` — promotion document preparation
- `#interview` — interview preparation (system design, behavioral)
- `#meeting-prep` — meeting preparation and agenda

### Onboarding / Discovery
- `#tour` — interactive ecosystem tour for new users
- `#quickstart` — quick start guide for common tasks
- `#stats` — ecosystem statistics (agents, skills, hooks, commands count)
- `#capabilities` — list all ecosystem capabilities by domain
- `#what-can-you-do` — friendly overview of what the agent can help with

## Knowledge Base

### Templates
- `pr-description` — Pull Request description template
- `adr` — Architecture Decision Record template
- `rfc` — Request for Comments template
- `postmortem` — Incident postmortem template
- `one-on-one` — 1:1 meeting template
- `sprint-review` — Sprint review template
- `project-kickoff` — Project kickoff template

### Checklists
- `production-deployment` — Production deployment checklist
- `security-review` — Security review checklist
- `code-review` — Code review checklist
- `new-hire-onboarding` — New hire onboarding checklist
- `incident-response` — Incident response checklist
- `release-management` — Release management checklist

### References
- `http-status-codes` — HTTP status codes quick reference
- `regex-patterns` — Common regex patterns reference
- `git-commands` — Git commands cheat sheet
- `sql-joins` — SQL joins visual reference
- `design-patterns` — GoF design patterns reference
- `algorithm-complexity` — Algorithm complexity (Big-O) reference
- `ecosystem-cheat-sheet` — Kiro ecosystem commands and capabilities cheat sheet

## Nowe Auto-Loading Steering Files
- `rust-patterns` — auto-loaded for `*.rs`, `Cargo.toml`
- `kotlin-patterns` — auto-loaded for `*.kt`, `*.kts`
- `kubernetes-ops` — auto-loaded for `k8s/**`, `helm/**`
- `ml-development` — auto-loaded for `*.ipynb`, `model/**`, `ml/**`
