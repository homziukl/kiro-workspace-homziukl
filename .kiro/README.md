# Kiro Power Agent

> **v2.0** | Created by **Łukasz Dzieciaszek** (lddzieci) @ KTW3 | 26 Agents · 306 Skills · 21 Hooks · 90+ Commands · 11 Personas

Kompleksowa konfiguracja multi-skill dla Kiro IDE. ~306 skills, 26 agentów, 21 hooks, ~137 steering files — zintegrowany ekosystem oparty na najlepszych praktykach z 6 repozytoriów + custom corporate skills + Ecosystem Expansion v2.0. Agent jest ekspertem w programowaniu (Rust, Kotlin, Elixir, Flutter, GraphQL, gRPC, WASM, Svelte), AI/ML (PyTorch, LLM, RAG, MLOps), zarządzaniu Amazon-grade (WBR, PRFAQ, 6-pager, LP coaching L4-L8+), zarządzaniu projektami (Agile/Scrum/Kanban/SAFe), ciągłym doskonaleniu (Lean/Kaizen/Six Sigma/TPS), analizie danych korporacyjnych (KPI, dashboardy, predictive analytics, financial modeling), kreacji treści (emaile, dokumentacja, prezentacje, video, podcast, SEO, copywriting), bezpieczeństwie i compliance (OWASP, GDPR, SOX, ISO 27001), DevOps/SRE (Kubernetes, monitoring, chaos engineering), oraz mentoringu krok-po-kroku.

## Architektura

```
.kiro/
├── steering/     # ~137 plików — reguły (always/auto) + komendy manualne (#)
├── agents/       # 26 agentów specjalistycznych (YAML)
├── skills/       # ~306 skills w formacie agentskills.io (SKILL.md)
├── hooks/        # 21 automatycznych guardrails (JSON)
├── settings/     # Konfiguracja MCP
├── knowledge/    # Lessons learned + session context + templates + checklists + references
└── specs/        # Specyfikacje projektów (spec-driven development)
```

## Jak to działa — 3 warstwy

### Warstwa 1: Always-On (automatyczna)
8 steering files ładowanych ZAWSZE + 21 hooks działających automatycznie.
- `coding-standards` — standardy kodu, git workflow, code review checklist
- `security` — OWASP Top 10, CodeQL, Semgrep, supply chain
- `style` — styl komunikacji po polsku
- `rules-common` — mapa ekosystemu, agent-skill-hook connections, 26 agentów w delegacji
- `agent-patterns` — RIPER workflow, verification loop, orchestration
- `context-strategy` — zarządzanie tokenami, lazy loading, session persistence
- `continuous-learning` — samorozwój, lessons learned, pattern extraction
- `skill-activation-map` — automatyczne mapowanie plików → skills

Hooks (automatyczne guardrails — 21 total):
- `security-prewrite-check` — sprawdza bezpieczeństwo przed każdym zapisem
- `lint-on-save` — linting po edycji TS/JS/Python
- `tdd-guard` — sprawdza czy jest test dla edytowanego pliku
- `type-check-on-save` — TypeScript type checking
- `dockerfile-lint` — review Dockerfile
- `migration-safety` — bezpieczeństwo migracji DB
- `dependency-audit` — audit nowych zależności
- `commit-message-check` — conventional commits
- `env-file-protection` — ochrona .env
- `post-task-summary` — podsumowanie po task execution
- `skill-auto-activate` — sugestia aktywacji skills
- `self-improvement-check` — sprawdzanie możliwości samorozwoju
- `performance-budget-check` — budżet wydajności (bundle size, Core Web Vitals)
- `a11y-check` — automatyczny audyt accessibility (WCAG)
- `api-contract-validation` — walidacja kontraktów API (OpenAPI)
- `secret-scanning` — skanowanie sekretów w kodzie
- `dependency-freshness` — aktualność zależności
- `todo-tracker` — śledzenie TODO/FIXME/HACK
- `ecosystem-validator` — walidacja spójności ekosystemu
- `ecosystem-self-doc` — przypomnienie o aktualizacji dokumentacji
- `mindmap-update-reminder` — przypomnienie o aktualizacji mapy myśli


### Warstwa 2: Kontekstowa (auto-loading)
23 steering files ładowanych gdy edytowane pliki pasują do globs.
- Języki: `golang-patterns`, `typescript-advanced`, `rules-typescript`, `rules-python`, `rules-golang`, `springboot-patterns`, `rust-patterns`, `kotlin-patterns`
- Domeny: `docker-patterns`, `api-design`, `ci-cd-patterns`, `terraform-iac`, `security-advanced`, `kubernetes-ops`, `ml-development`
- Istniejące: `databases`, `testing`, `python-development`, `web-development`, `mobile-development`, `networking`, `innovation`, `tampermonkey`

### Warstwa 3: Na żądanie (# w czacie)
~90 komend manualnych pogrupowanych tematycznie:

**Core Workflow:** `#plan` `#tdd` `#code-review` `#refactor` `#security-audit` `#e2e-test` `#debug` `#build-fix`

**Agent Lifecycle:** `#learn` `#learn-eval` `#verify` `#checkpoint` `#eval` `#reflect`

**Architecture:** `#architect` `#optimize` `#doc-update` `#test-coverage` `#update-codemaps`

**Multi-Agent:** `#orchestrate` `#multi-plan` `#multi-execute` `#multi-backend` `#multi-frontend` `#multi-workflow` `#spawn`

**Language-Specific:** `#go-review` `#go-test` `#go-build` `#python-review`

**Knowledge:** `#skill-create` `#instinct-status` `#instinct-import` `#instinct-export` `#evolve` `#sessions`

**Business:** `#brainstorm` `#estimate` `#business-panel` `#explain`

**Mentoring:** `#teach-me` `#guide` `#explain-like-5`

**Kaizen / Lean:** `#kaizen` `#a3`

**Project Management:** `#pm-plan` `#sprint` `#portfolio-review`

**Amazon Documents:** `#amazon-doc` `#lp-check` `#lp-story` `#wbr-prep` `#op-plan`

**Strategy / Budget:** `#strategy` `#business-case` `#budget` `#kpi-define` `#metric-narrative`

**Team / HR:** `#team-health` `#onboard` `#rfp` `#promo-doc` `#interview` `#meeting-prep`

**Productivity:** `#weekly-plan` `#meeting-audit`

**Crisis / Negotiation:** `#crisis` `#negotiate-prep`

**Compliance / Legal:** `#compliance-check` `#legal-check`

**Org Design:** `#org-review` `#reorg-plan`

**Domain Workflows:** `#ml-pipeline` `#incident` `#forecast` `#financial-model` `#content-create` `#k8s-deploy`

**Tools:** `#regex` `#migrate` `#cli-init` `#docs-init` `#create-bridge`

**Performance / Cost:** `#perf-audit` `#cost-review` `#tech-debt`

**Quality:** `#qa-plan` `#ecosystem-health` `#skill-test`

**Knowledge Base:** `#template` `#checklist`

**Onboarding / Discovery:** `#tour` `#quickstart` `#stats` `#capabilities` `#what-can-you-do` `#index`

**Personas (11):** `#context-dev` `#context-review` `#context-research` `#context-debug` `#persona-senior-architect` `#persona-security-auditor` `#persona-performance-engineer` `#persona-ai-researcher` `#persona-ops-manager` `#persona-content-creator` `#persona-financial-controller` `#persona-devops-sre` `#persona-project-manager` `#persona-kaizen-sensei` `#persona-mentor`

**Utility:** `#pm2`


## 26 Agentów specjalistycznych

| Agent | Domena | Powiązane skills |
|-------|--------|-----------------|
| planner | Planowanie | software-architecture, ask-questions, search-first |
| architect | Architektura | software-architecture, api-design, database-patterns |
| tdd-guide | Testowanie | tdd-workflow, property-based-testing, e2e-testing |
| code-reviewer | Jakość kodu | coding-standards, code-review, sharp-edges |
| security-reviewer | Bezpieczeństwo | security-review, codeql-analysis, semgrep-rules, variant-analysis, insecure-defaults |
| build-error-resolver | Build errors | root-cause-tracing |
| refactor-cleaner | Refaktoryzacja | coding-standards, performance-optimization, kaizen |
| doc-updater | Dokumentacja | docx-processing, pdf-processing, pptx-processing |
| database-reviewer | Bazy danych | database-patterns, postgres-patterns, jpa-patterns |
| devops-engineer | DevOps | docker-patterns, deployment-patterns, git-worktrees |
| e2e-runner | Testy E2E | e2e-testing, frontend-patterns |
| go-reviewer | Go review | golang-patterns, golang-testing |
| go-build-resolver | Go build | golang-patterns |
| python-reviewer | Python review | python-patterns, python-testing, django-patterns |
| ml-engineer | AI/ML | ml-pipeline, llm-integration, rag-patterns, fine-tuning-guide, mlops-patterns |
| ai-architect | Architektura AI | llm-integration, rag-patterns, ai-agent-builder, prompt-optimization |
| operations-analyst | Operacje FC | predictive-analytics, labor-planning, fc-quality-metrics, fc-safety-metrics |
| amazon-leadership-advisor | Amazon L4-L8+ | wbr-narrative-writer, prfaq-generator, amazon-6-pager, people-management |
| rust-reviewer | Rust | rust-patterns, rust-testing |
| frontend-specialist | Frontend/UX | frontend-patterns, svelte-patterns, css-architecture, design-system-builder, accessibility-expert |
| sre-engineer | SRE/Infrastructure | kubernetes-patterns, monitoring-observability, incident-response, chaos-engineering |
| legal-advisor | Legal/Compliance | contract-reviewer, gdpr-ccpa-compliance, license-checker, policy-generator |
| financial-analyst | Finanse/Budżety | financial-modeling, cost-benefit-analysis, capex-opex-tracker |
| project-manager | Zarządzanie projektami | scrum-master, kanban-flow, project-planning, agile-estimation, safe-framework, stakeholder-management |
| kaizen-specialist | Lean/Kaizen/Six Sigma | lean-six-sigma, value-stream-mapping-advanced, 5s-audit, root-cause-analysis-advanced, gemba-walk, tps-principles, theory-of-constraints |
| guided-mentor | Mentoring krok-po-kroku | step-by-step-builder, beginner-friendly-coding, learning-path-generator |


## ~306 Skills — pełna lista

### Core Engineering (13)
coding-standards, tdd-workflow, security-review, code-review, api-design, database-patterns, docker-patterns, frontend-patterns, backend-patterns, git-workflow, performance-optimization, e2e-testing, deployment-patterns

### Agent Workflow (8)
continuous-learning, continuous-learning-v2, verification-loop, eval-harness, strategic-compact, iterative-retrieval, search-first, skill-stocktake

### Security — Trail of Bits (10)
codeql-analysis, semgrep-rules, security-scan, variant-analysis, differential-review, insecure-defaults, sharp-edges, audit-context-building, ask-questions, property-based-testing

### Language-Specific — istniejące (6)
golang-patterns, golang-testing, python-patterns, python-testing, cpp-coding-standards, cpp-testing

### Language-Specific — nowe (10)
rust-patterns, rust-testing, kotlin-patterns, ruby-rails-patterns, flutter-dart-patterns, graphql-patterns, grpc-patterns, wasm-patterns, svelte-patterns, elixir-phoenix-patterns

### Framework-Specific (8)
django-patterns, django-security, django-tdd, django-verification, springboot-patterns, springboot-security, springboot-tdd, springboot-verification

### Database & Infrastructure (4)
java-coding-standards, jpa-patterns, postgres-patterns, database-migrations

### Advanced Patterns (3)
content-hash-cache-pattern, cost-aware-llm-pipeline, regex-vs-llm-structured-text

### Business & Content — istniejące (7)
article-writing, content-engine, market-research, investor-materials, investor-outreach, frontend-slides, clickhouse-io

### Swift / iOS (5)
swift-concurrency, swift-actor-persistence, swift-protocol-di-testing, liquid-glass-design, foundation-models-on-device

### Document Processing (4)
docx-processing, pdf-processing, xlsx-processing, pptx-processing

### Development Tools (7)
d3-visualization, prompt-engineering, software-architecture, subagent-driven-development, root-cause-tracing, git-worktrees, deep-research

### Process & Knowledge (4)
kaizen, tapestry, computer-forensics, threat-hunting-sigma

### Meta (3)
project-guidelines-example, configure-ecc, nutrient-document-processing

### Data Analysis & Business (4)
csv-data-summarizer, meeting-insights-analyzer, lead-research-assistant, competitive-ads-extractor

### Branding & Marketing (4)
domain-name-brainstormer, twitter-optimizer, brand-guidelines, internal-comms

### Media & Design (5)
canvas-design, image-enhancer, video-downloader, youtube-transcript, slack-gif-creator

### Productivity (3)
file-organizer, invoice-organizer, resume-generator

### Writing & Research (3)
content-research-writer, article-extractor, family-history-research

### Automation & Tools — istniejące (4)
mcp-builder, playwright-automation, n8n-workflows, metadata-extraction

### Corporate Data Analysis & BI (10)
csv-data-summarizer v2.0, business-metrics-dashboard, data-storytelling, process-mapping, statistical-analysis, report-generator, competitive-intelligence, risk-assessment, okr-tracker, stakeholder-communication

### Corporate Content Creation (10)
corporate-email-writer, technical-documentation, presentation-creator, audit-report-writer, project-documentation, poster-designer, sop-writer, change-management, newsletter-creator, knowledge-base-builder

### AI/ML (7)
ml-pipeline, llm-integration, rag-patterns, fine-tuning-guide, mlops-patterns, prompt-optimization, ai-agent-builder

### Amazon Management (14)
wbr-narrative-writer, prfaq-generator, amazon-6-pager, people-management, connections-analyzer, labor-planning, fc-safety-metrics, fc-quality-metrics, operational-excellence, amazon-leadership-principles, lp-story-writer, amazon-operating-cadence, input-output-metrics, metrics-deck-builder

### Analityka i Finanse (6)
predictive-analytics, financial-modeling, cost-benefit-analysis, capex-opex-tracker, kpi-anomaly-detector, workforce-analytics

### Project Management (10)
scrum-master, kanban-flow, project-planning, agile-estimation, safe-framework, stakeholder-management, risk-management-pm, portfolio-management, program-management, capacity-planning

### Kaizen / Lean (8)
lean-six-sigma, value-stream-mapping-advanced, 5s-audit, root-cause-analysis-advanced, gemba-walk, kaizen-event-facilitator, tps-principles, theory-of-constraints

### Guided Mentor (3)
step-by-step-builder, beginner-friendly-coding, learning-path-generator

### Kreacja treści (7)
video-script-writer, podcast-show-notes, seo-content-optimizer, technical-blog-writer, copywriting, translation-localization, social-media-manager

### Security / Legal (7)
contract-reviewer, gdpr-ccpa-compliance, license-checker, policy-generator, penetration-testing, supply-chain-security, incident-forensics

### DevOps / SRE (7)
kubernetes-patterns, monitoring-observability, incident-response, chaos-engineering, pulumi-iac, aws-patterns, cicd-advanced

### Frontend / UX (7)
ux-design-patterns, design-system-builder, accessibility-expert, responsive-design, css-architecture, state-management, web-performance

### Architektura (8)
event-sourcing, cqrs-patterns, microservices-advanced, ddd-tactical, system-design-interview, data-engineering, service-communication, distributed-systems

### Testowanie (5)
contract-testing, mutation-testing, visual-regression-testing, load-testing, test-strategy

### Database Advanced (4)
redis-patterns, mongodb-patterns, elasticsearch-patterns, database-performance

### Cloud / Infrastructure (6)
gcp-patterns, azure-patterns, multi-cloud, api-gateway-patterns, service-mesh-patterns, cloud-cost-optimization

### Communication / Career (7)
meeting-facilitator, conflict-resolution, presentation-coach, career-growth, interview-prep, negotiation-skills, influence-without-authority

### Automation Advanced (11)
cron-scheduler, webhook-patterns, event-driven-patterns, feature-flags, ab-testing-engineering, cli-builder, caching-patterns, error-handling-patterns, structured-error-logging, migration-patterns, technical-debt-tracker

### Brainstorming (5)
design-thinking, scenario-planning, innovation-frameworks, decision-frameworks, retrospective-facilitator

### Compliance / Governance (5)
sox-compliance, iso27001, data-governance, org-design, change-at-scale

### Strategy / Budget / Team (16)
strategy-planning, business-case-writer, vision-document, advanced-budgeting, headcount-planning, kpi-design, dashboard-narrative, team-health-monitor, diversity-inclusion, onboarding-manager, vendor-management, procurement-patterns, time-management, delegation-framework, crisis-management, business-continuity

### i18n / Docs / Dashboards (11)
i18n-patterns, multi-language-docs, locale-testing, dashboard-builder, grafana-as-code, data-viz-best-practices, api-docs-generator, api-versioning, postman-patterns, docs-as-code, diagram-as-code

### Mobile Advanced (3)
react-native-advanced, app-store-optimization, mobile-ci-cd

### Logging / Tracing (2)
structured-logging, distributed-tracing

### Email / Notifications (2)
email-systems, notification-systems

### File / ETL (2)
file-processing, etl-patterns

### Auth Advanced (1)
auth-patterns-advanced

### Regex / Text (2)
regex-master, text-processing

### Git Advanced / Monorepo (3)
git-advanced, monorepo-patterns, git-forensics

### MCP Bridge Knowledge (2)
mcp-bridge-creator, mcp-session-bridge-advanced


## Cognitive Personas (11)

Personas zmieniają tryb pracy agenta — ton, priorytet, aktywowane skills:

| Persona | Komenda | Fokus |
|---------|---------|-------|
| Senior Architect | `#persona-senior-architect` | architektura, trade-offs, scalability |
| Security Auditor | `#persona-security-auditor` | bezpieczeństwo, OWASP, penetration testing |
| Performance Engineer | `#persona-performance-engineer` | wydajność, profiling, optimization |
| AI Researcher | `#persona-ai-researcher` | ML/AI, experimentation, analytical |
| Ops Manager | `#persona-ops-manager` | FC operations, metryki, SLA |
| Content Creator | `#persona-content-creator` | kreacja treści, SEO, engagement |
| Financial Controller | `#persona-financial-controller` | finanse, budżety, compliance |
| DevOps/SRE | `#persona-devops-sre` | infrastructure, reliability, monitoring |
| Project Manager | `#persona-project-manager` | delivery, timelines, risks |
| Kaizen Sensei | `#persona-kaizen-sensei` | Lean, waste elimination, root cause |
| Mentor | `#persona-mentor` | pedagogika, krok-po-kroku, cierpliwość |

## Knowledge Base

Baza wiedzy w `.kiro/knowledge/` z szablonami, checklistami i referencjami:

### Templates (`#template`)
pr-description, adr, rfc, postmortem, one-on-one, sprint-review, project-kickoff

### Checklists (`#checklist`)
production-deployment, security-review, code-review, new-hire-onboarding, incident-response, release-management

### References
http-status-codes, regex-patterns, git-commands, sql-joins, design-patterns, algorithm-complexity, ecosystem-cheat-sheet

## Samorozwój

Agent aktywnie się uczy i rozbudowuje:
- Identyfikuje powtarzające się wzorce → proponuje nowe steering rules
- Zapisuje lessons learned w `.kiro/knowledge/lessons.md`
- Zachowuje kontekst sesji w `.kiro/knowledge/session-context.md`
- Audytuje jakość skills → `#skill-create`, `#evolve`
- Waliduje spójność ekosystemu → `#ecosystem-health`, `#skill-test`
- Każdy nowy element jest łączony z istniejącym ekosystemem holistycznie (Holistic Integration Protocol)

## MCP Servers
`.kiro/settings/mcp.json` — GitHub (aktywny), filesystem, memory, sequential-thinking (wyłączone).
⚠️ Max 10 aktywnych serwerów, max 80 narzędzi.

## Źródła
- [everything-claude-code](https://github.com/affaan-m/everything-claude-code) — 50K+ stars
- [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code) — curated list
- [SuperClaude](https://github.com/NomenAK/SuperClaude) — cognitive personas
- [Trail of Bits Skills](https://github.com/trailofbits/skills) — security research
- [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) — 200+ skills
- Claude Code Infrastructure Showcase — dynamic skill activation

## Creator & Maintainer

**Łukasz Dzieciaszek** (lddzieci) — Amazon KTW3

Created with the belief that AI should amplify every manager's and developer's capabilities. For questions, feedback, or contributions: lddzieci@amazon.com

See [CREDITS.md](../CREDITS.md) for full project history and [CONTRIBUTING.md](../CONTRIBUTING.md) for how to contribute.
