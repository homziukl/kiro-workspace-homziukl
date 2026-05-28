---
inclusion: always
description: "File pattern → skill mapping for automatic activation"
---

# Skill Activation Map

Activate relevant skills based on file types being edited:

| File Pattern | Skills |
|---|---|
| `*.go`, `go.mod` | golang-patterns, golang-testing |
| `*.py`, `pyproject.toml` | python-patterns, python-testing |
| `*.py` + `manage.py` | + django-patterns, django-security, django-tdd |
| `*.py` + FastAPI | + backend-patterns, api-design |
| `*.ts`, `*.tsx`, `*.js` | coding-standards, frontend-patterns |
| `*.ts` + `next.config.*` | + frontend-patterns (Next.js) |
| `*.ts` + express/fastify | + backend-patterns, api-design |
| `*.java`, `*.kt`, `pom.xml` | java-coding-standards, springboot-patterns |
| `*.java` + `@Entity` | + jpa-patterns |
| `*.cpp`, `*.hpp`, `CMakeLists.txt` | cpp-coding-standards, cpp-testing |
| `*.swift`, `Package.swift` | swift-concurrency, swift-actor-persistence |
| `Dockerfile*`, `docker-compose*` | docker-patterns |
| `*.sql`, `prisma/**`, `migrations/**` | database-patterns, database-migrations, postgres-patterns |
| `.github/workflows/**` | deployment-patterns |
| `*.tf`, `*.tfvars` | (terraform-iac steering) |
| `*.test.*`, `*.spec.*` | tdd-workflow, e2e-testing, verification-loop |
| `*.docx`, `*.pdf`, `*.xlsx`, `*.pptx` | docx/pdf/xlsx/pptx-processing |
| `*.csv`, `*.tsv`, `data/**` | csv-data-summarizer, d3-visualization |
| `*.png`, `*.jpg`, `*.mp4` | image-enhancer, canvas-design |
| `slides/**`, `presentation/**` | frontend-slides, presentation-creator |
| `content/**`, `blog/**` | article-writing, content-engine, seo-content-optimizer |
| `mcp_bridge_*`, `*_bridge.py` | mcp-session-bridge, mcp-builder |
| `*.rs`, `Cargo.toml` | rust-patterns, rust-testing |
| `*.kt`, `*.kts` | kotlin-patterns |
| `*.rb`, `Gemfile` | ruby-rails-patterns |
| `*.dart`, `pubspec.yaml` | flutter-dart-patterns |
| `*.graphql`, `*.gql` | graphql-patterns |
| `*.proto` | grpc-patterns |
| `*.wasm`, `*.wat` | wasm-patterns |
| `*.svelte` | svelte-patterns |
| `*.ex`, `*.exs`, `mix.exs` | elixir-phoenix-patterns |
| `*.ipynb`, `model/**`, `ml/**` | ml-pipeline, llm-integration, rag-patterns, mlops-patterns |
| `k8s/**`, `kubernetes/**`, `helm/**` | kubernetes-patterns |
| `*.css`, `*.scss`, `*.styled.*`, `tailwind.config.*` | css-architecture, design-system-builder |
| `**/store/**`, `**/stores/**`, `**/state/**` | state-management |
| `webpack.config.*`, `vite.config.*`, `next.config.*` | web-performance |
| `**/locales/**`, `**/i18n/**`, `*.po` | i18n-patterns |
| `**/dashboards/**`, `**/grafana/**`, `*.dashboard.*` | dashboard-builder, grafana-as-code |
| `**/openapi.*`, `**/swagger.*`, `*.postman_collection.json` | api-docs-generator |
| `docs/**/*.md`, `**/docusaurus.config.*`, `mkdocs.yml` | docs-as-code |
| `android/**`, `ios/**` (`*.swift`, `*.m`, `*.java`) | react-native-advanced |
| `**/logging/**`, `**/tracing/**`, `**/observability/**` | structured-logging, distributed-tracing |
| `**/email/**`, `**/notifications/**`, `**/mailers/**` | email-systems, notification-systems |
| `**/etl/**`, `**/pipelines/**`, `**/data-processing/**` | etl-patterns |
| `**/auth/**`, `**/login/**`, `**/session/**` | auth-patterns-advanced |
| `nx.json`, `turbo.json`, `lerna.json`, `pnpm-workspace.yaml` | monorepo-patterns |
| `**/workers/**`, `**/jobs/**`, `**/queues/**`, `**/events/**` | cron-scheduler, event-driven-patterns |
| `**/flags/**`, `**/experiments/**`, `**/features/**` | feature-flags |
| `**/cli/**`, `**/commands/**`, `**/cmd/**` | cli-builder |
| `**/redis/**`, `*.redis.*` | redis-patterns |
| `**/mongo/**`, `*.mongo.*` | mongodb-patterns |
| `**/elastic/**`, `**/elasticsearch/**`, `*.elastic.*` | elasticsearch-patterns |
| `*.sql`, `prisma/**`, `migrations/**` | + database-performance |
| `**/gcp/**`, `gcloud*` | gcp-patterns |
| `**/azure/**`, `az*` | azure-patterns |
| `**/gateway/**`, `**/mesh/**` | api-gateway-patterns, service-mesh-patterns |
| `**/services/**`, `**/microservices/**`, `**/proto/**` | service-communication |
| `project/**`, `pm/**`, `planning/**` | project-planning, scrum-master |

## Context-Based Activation
- Security audit → variant-analysis, differential-review, insecure-defaults, sharp-edges, audit-context-building
- Code review → security-review, sharp-edges
- Unclear requirements → ask-questions
- Data analysis → csv-data-summarizer, statistical-analysis, data-storytelling
- Corporate reports → report-generator, business-metrics-dashboard
- Corporate content → corporate-email-writer, technical-documentation, presentation-creator
- MCP bridge / session API → mcp-session-bridge, mcp-builder
- cURL parsing / API integration → mcp-session-bridge
- Chronione strony / logowanie → mcp-session-bridge
- AI/ML questions → ml-pipeline, llm-integration, ai-agent-builder
- Financial analysis → financial-modeling, cost-benefit-analysis
- Project management → scrum-master, kanban-flow, agile-estimation
- Incident → incident-response, chaos-engineering
- Database optimization → database-performance, postgres-patterns
- Testing strategy → test-strategy, contract-testing, mutation-testing, load-testing
- `#architect` → + event-sourcing, cqrs-patterns, microservices-advanced, ddd-tactical
- CSV/Excel data → + predictive-analytics, workforce-analytics
- Kaizen/Lean → lean-six-sigma, value-stream-mapping-advanced, root-cause-analysis-advanced
- Amazon management → wbr-narrative-writer, amazon-leadership-principles, amazon-operating-cadence
- Legal/compliance → contract-reviewer, gdpr-ccpa-compliance, license-checker
- Career/interview → career-growth, interview-prep
- Crisis → crisis-management, business-continuity

## Self_Critic activation map

| Output_Type / Trigger | Skill section to load |
|---|---|
| Modyfikacja `**/*.{ts,tsx,js,jsx,py,go,java,rs,cpp,kt,kts,swift,rb}` | `self-critic#code` |
| Modyfikacja `.kiro/specs/**/{requirements,design,tasks}.md` | `self-critic#spec` |
| Marker `Working Backwards`, `## Tenets`, `WBR Metrics`, `STAR story` w response | `self-critic#business_doc` |
| Numerowane kroki + verification markers | `self-critic#plan` |
| >3 logical steps + alternatives discussed | `self-critic#reasoning` |
| Multiple matches above | `self-critic` UNION wszystkich relevantnych sekcji (mixed) |

| Path pattern | Force paranoid |
|---|---|
| `.github/workflows/**`, `**/Dockerfile*`, `**/docker-compose*`, `**/k8s/**`, `**/migrations/**`, `**/auth/**`, `**/.env*`, `.kiro/settings/mcp.json`, `.kiro/hooks/**` | yes |
