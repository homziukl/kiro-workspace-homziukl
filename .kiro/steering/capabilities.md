---
inclusion: manual
description: "Lista możliwości ekosystemu per domena"
---

# Capabilities — Możliwości per Domena

## Aktywacja
Użytkownik wpisuje `#capabilities` (pełna lista) lub `#capabilities [domena]`.

## Instrukcje dla agenta

Gdy użytkownik wpisuje `#capabilities [domena]`:

1. Jeśli podano domenę — pokaż szczegóły tylko tej domeny
2. Jeśli nie podano — pokaż skrócony przegląd wszystkich domen

## Domeny i ich możliwości

### 🖥️ Programming (core)
- **Agenty:** planner, architect, code-reviewer, build-error-resolver, refactor-cleaner
- **Skills:** coding-standards, software-architecture, api-design, database-patterns, backend-patterns, frontend-patterns, git-workflow, performance-optimization, deployment-patterns, error-handling-patterns, state-management, caching-patterns, migration-patterns
- **Komendy:** `#plan`, `#code-review`, `#refactor`, `#build-fix`, `#architect`, `#optimize`, `#debug`

### 🐍 Python
- **Agenty:** python-reviewer
- **Skills:** python-patterns, python-testing, django-patterns, django-security, django-tdd, django-verification
- **Komendy:** `#python-review`
- **Auto-steering:** python-development, rules-python

### 🦀 Rust
- **Agenty:** rust-reviewer
- **Skills:** rust-patterns, rust-testing
- **Auto-steering:** rust-patterns

### 🟢 Go
- **Agenty:** go-reviewer, go-build-resolver
- **Skills:** golang-patterns, golang-testing
- **Komendy:** `#go-review`, `#go-test`, `#go-build`
- **Auto-steering:** golang-patterns, rules-golang

### ☕ Java / Spring Boot
- **Skills:** java-coding-standards, jpa-patterns, springboot-patterns, springboot-security, springboot-tdd, springboot-verification
- **Auto-steering:** springboot-patterns

### ⚛️ Frontend / UX
- **Agenty:** frontend-specialist
- **Skills:** frontend-patterns, css-architecture, responsive-design, accessibility-expert, design-system-builder, ux-design-patterns, web-performance, state-management, i18n-patterns
- **Auto-steering:** web-development, typescript-advanced

### 🤖 AI / ML
- **Agenty:** ml-engineer, ai-architect
- **Skills:** ml-pipeline, llm-integration, rag-patterns, fine-tuning-guide, mlops-patterns, prompt-optimization, ai-agent-builder, cost-aware-llm-pipeline
- **Auto-steering:** ml-development

### 🔧 DevOps / SRE
- **Agenty:** sre-engineer, devops-engineer
- **Skills:** kubernetes-patterns, docker-patterns, monitoring-observability, incident-response, chaos-engineering, cicd-advanced, distributed-tracing, structured-logging, cloud-cost-optimization, pulumi-iac
- **Komendy:** `#k8s-deploy`, `#incident`, `#cost-review`, `#crisis`
- **Auto-steering:** docker-patterns, kubernetes-ops, ci-cd-patterns, terraform-iac

### 🔒 Security
- **Agenty:** security-reviewer
- **Skills:** security-review, security-scan, codeql-analysis, semgrep-rules, variant-analysis, differential-review, insecure-defaults, sharp-edges, audit-context-building, penetration-testing, supply-chain-security, gdpr-ccpa-compliance, license-checker, iso27001, sox-compliance
- **Komendy:** `#security-audit`, `#legal-check`, `#compliance-check`
- **Auto-steering:** security-advanced

### 📊 Amazon Management (L4-L8+)
- **Agenty:** amazon-leadership-advisor, operations-analyst
- **Skills:** wbr-narrative-writer, prfaq-generator, amazon-6-pager, amazon-leadership-principles, lp-story-writer, amazon-operating-cadence, input-output-metrics, metrics-deck-builder, people-management, connections-analyzer, labor-planning, fc-safety-metrics, fc-quality-metrics, operational-excellence
- **Komendy:** `#amazon-doc`, `#wbr-prep`, `#op-plan`, `#lp-story`, `#lp-check`, `#promo-doc`, `#metric-narrative`
- **Personas:** `#persona-ops-manager`

### 📋 Project Management
- **Agenty:** project-manager
- **Skills:** scrum-master, kanban-flow, project-planning, agile-estimation, safe-framework, stakeholder-management, risk-management-pm, portfolio-management, program-management, capacity-planning
- **Komendy:** `#pm-plan`, `#sprint`, `#weekly-plan`, `#meeting-prep`, `#meeting-audit`, `#portfolio-review`
- **Personas:** `#persona-project-manager`

### 🏭 Kaizen / Lean / Six Sigma
- **Agenty:** kaizen-specialist
- **Skills:** lean-six-sigma, value-stream-mapping-advanced, 5s-audit, root-cause-analysis-advanced, gemba-walk, kaizen-event-facilitator, tps-principles, theory-of-constraints, kaizen, process-mapping, statistical-analysis
- **Komendy:** `#kaizen`, `#a3`
- **Personas:** `#persona-kaizen-sensei`

### 💰 Finance
- **Agenty:** financial-analyst
- **Skills:** financial-modeling, cost-benefit-analysis, capex-opex-tracker, kpi-anomaly-detector, workforce-analytics, predictive-analytics, advanced-budgeting, kpi-design, dashboard-narrative
- **Komendy:** `#budget`, `#business-case`, `#financial-model`, `#forecast`, `#kpi-define`
- **Personas:** `#persona-financial-controller`

### ⚖️ Legal / Compliance
- **Agenty:** legal-advisor
- **Skills:** contract-reviewer, gdpr-ccpa-compliance, license-checker, policy-generator, sox-compliance, iso27001, data-governance
- **Komendy:** `#legal-check`, `#compliance-check`

### ✍️ Content Creation
- **Skills:** article-writing, content-engine, copywriting, technical-blog-writer, seo-content-optimizer, video-script-writer, podcast-show-notes, social-media-manager, translation-localization, newsletter-creator, presentation-creator, brand-guidelines
- **Komendy:** `#content-create`
- **Personas:** `#persona-content-creator`

### 📈 Data / Analytics
- **Skills:** csv-data-summarizer, d3-visualization, dashboard-builder, grafana-as-code, data-viz-best-practices, data-storytelling, data-engineering, etl-patterns, elasticsearch-patterns, clickhouse-io
- **Komendy:** `#brainstorm`

### 🎓 Mentoring / Learning
- **Agenty:** guided-mentor
- **Skills:** learning-path-generator, beginner-friendly-coding, step-by-step-builder
- **Komendy:** `#teach-me`, `#guide`, `#explain-like-5`
- **Personas:** `#persona-mentor`

### 🗄️ Databases
- **Agenty:** database-reviewer
- **Skills:** database-patterns, database-performance, database-migrations, postgres-patterns, redis-patterns, mongodb-patterns, elasticsearch-patterns
- **Auto-steering:** databases

### 🌐 Multi-Cloud
- **Skills:** aws-patterns, gcp-patterns, azure-patterns, multi-cloud, api-gateway-patterns, service-mesh-patterns
