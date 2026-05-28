# Ecosystem Cheat Sheet — Kiro Power Agent

> Szybka referencja: komendy, personas, agenty, top skills

## Komendy manualne (#)

### Core Workflow
| Komenda | Opis |
|---------|------|
| `#plan` | Planowanie zadania z dekompozycją |
| `#tdd` | Test-Driven Development workflow |
| `#code-review` | Przegląd kodu z checklistą |
| `#refactor` | Refaktoryzacja z zachowaniem testów |
| `#security-audit` | Audyt bezpieczeństwa OWASP |
| `#e2e-test` | Testy end-to-end (Playwright/Cypress) |
| `#debug` | Strukturalne debugowanie |
| `#build-fix` | Rozwiązywanie błędów build |

### Agent Lifecycle
| Komenda | Opis |
|---------|------|
| `#learn` | Ekstrakcja wzorców z sesji |
| `#learn-eval` | Ewaluacja nauczonych wzorców |
| `#verify` | Verification loop (test+lint+type+security) |
| `#checkpoint` | Zapisz stan i podsumuj postęp |
| `#eval` | Ewaluacja jakości odpowiedzi |
| `#reflect` | Introspekcja decyzji agenta |

### Architecture
| Komenda | Opis |
|---------|------|
| `#architect` | Projektowanie architektury systemu |
| `#optimize` | Optymalizacja wydajności |
| `#doc-update` | Aktualizacja dokumentacji |
| `#test-coverage` | Analiza pokrycia testami |
| `#update-codemaps` | Aktualizacja map kodu |

### Multi-Agent
| Komenda | Opis |
|---------|------|
| `#orchestrate` | Orkiestracja wielu agentów |
| `#multi-plan` | Plan wieloagentowy |
| `#multi-execute` | Wykonanie wieloagentowe |
| `#multi-backend` | Backend multi-agent |
| `#multi-frontend` | Frontend multi-agent |
| `#multi-workflow` | Workflow multi-agent |
| `#spawn` | Uruchom subagenta |

### Language-Specific
| Komenda | Opis |
|---------|------|
| `#go-review` | Code review Go |
| `#go-test` | Testy Go |
| `#go-build` | Build Go |
| `#python-review` | Code review Python |

### Knowledge & Skills
| Komenda | Opis |
|---------|------|
| `#skill-create` | Tworzenie nowego skill'a |
| `#instinct-status` | Status instynktów (learned patterns) |
| `#instinct-import` | Import instynktów |
| `#instinct-export` | Export instynktów |
| `#evolve` | Ewolucja skill'a |
| `#sessions` | Zarządzanie sesjami |

### Business & Management
| Komenda | Opis |
|---------|------|
| `#brainstorm` | Sesja brainstormingu |
| `#estimate` | Estymacja zadań |
| `#business-panel` | Panel biznesowy |
| `#explain` | Wyjaśnienie konceptu |
| `#amazon-doc` | Dokumenty Amazon-style (PR/FAQ, 6-pager, WBR) |
| `#wbr-prep` | Przygotowanie Weekly Business Review |
| `#op-plan` | Planowanie OP1/OP2 |
| `#lp-story` | Pisanie STAR story per LP |
| `#lp-check` | Analiza LP alignment dokumentu |
| `#promo-doc` | Dokument promocyjny Amazon |
| `#budget` | Szablon budżetu |
| `#business-case` | Business case z ROI |
| `#financial-model` | Modelowanie finansowe |
| `#forecast` | Prognozowanie |
| `#kpi-define` | Definiowanie KPI |
| `#metric-narrative` | Narracja metrykowa |

### Project Management
| Komenda | Opis |
|---------|------|
| `#pm-plan` | Planowanie projektu |
| `#sprint` | Przygotowanie ceremonii sprintu |
| `#weekly-plan` | Plan tygodniowy |
| `#meeting-prep` | Przygotowanie spotkania |
| `#meeting-audit` | Audyt kalendarza |
| `#portfolio-review` | Przegląd portfolio |

### Kaizen / Lean
| Komenda | Opis |
|---------|------|
| `#kaizen` | Cykl ciągłego doskonalenia |
| `#a3` | Raport A3 problem-solving |

### People & Career
| Komenda | Opis |
|---------|------|
| `#interview` | Mock interview |
| `#onboard` | Plan onboardingowy |
| `#team-health` | Ocena zdrowia zespołu |
| `#negotiate-prep` | Przygotowanie do negocjacji |

### Strategy & Org
| Komenda | Opis |
|---------|------|
| `#strategy` | Planowanie strategiczne |
| `#org-review` | Przegląd organizacji |
| `#reorg-plan` | Plan reorganizacji |

### DevOps & Infrastructure
| Komenda | Opis |
|---------|------|
| `#k8s-deploy` | Deployment Kubernetes |
| `#incident` | Incident response |
| `#cost-review` | Optymalizacja kosztów cloud |
| `#crisis` | Zarządzanie kryzysowe |
| `#pm2` | Zarządzanie PM2 |

### Content & Docs
| Komenda | Opis |
|---------|------|
| `#content-create` | Kreacja treści (blog, video, social) |
| `#docs-init` | Scaffolding dokumentacji |
| `#template` | Załaduj szablon |
| `#checklist` | Załaduj checklistę |

### Legal & Compliance
| Komenda | Opis |
|---------|------|
| `#legal-check` | Przegląd prawny/compliance |
| `#compliance-check` | Audyt zgodności (SOX, ISO, GDPR) |

### Learning & Mentoring
| Komenda | Opis |
|---------|------|
| `#teach-me` | Ścieżka nauki z mentorem |
| `#guide` | Step-by-step do celu |
| `#explain-like-5` | Wyjaśnij jak 5-latkowi |

### Utility
| Komenda | Opis |
|---------|------|
| `#regex` | Interaktywny helper regex |
| `#cli-init` | Scaffolding CLI tool |
| `#tech-debt` | Skan długu technicznego |
| `#perf-audit` | Audyt wydajności |
| `#qa-plan` | Strategia testowania |
| `#migrate` | Plan migracji |
| `#create-bridge` | Tworzenie MCP bridge |
| `#index` | Indeks ekosystemu |

### Personas
| Komenda | Opis |
|---------|------|
| `#persona-senior-architect` | Myślenie architektoniczne |
| `#persona-security-auditor` | Tryb audytu bezpieczeństwa |
| `#persona-performance-engineer` | Optymalizacja wydajności |
| `#persona-devops-sre` | Infrastruktura i niezawodność |
| `#persona-ops-manager` | Zarządzanie operacyjne |
| `#persona-kaizen-sensei` | Lean/Kaizen sokratyczny |
| `#persona-project-manager` | Zarządzanie projektami |
| `#persona-financial-controller` | Analiza finansowa |
| `#persona-content-creator` | Kreacja treści |
| `#persona-ai-researcher` | Badania AI/ML |
| `#persona-mentor` | Pedagogiczny step-by-step |

### Self-Documentation
| Komenda | Opis |
|---------|------|
| `#tour` | Interaktywny walkthrough ekosystemu |
| `#quickstart` | Quick start per domena |
| `#stats` | Statystyki ekosystemu |
| `#capabilities` | Możliwości per domena |
| `#what-can-you-do` | Przegląd use case'ów |
| `#ecosystem-health` | Walidacja spójności ekosystemu |
| `#skill-test` | Walidacja konkretnego skill'a |

---

## Personas — Tryby kognitywne

| Persona | Styl myślenia | Kiedy użyć |
|---------|--------------|------------|
| Senior Architect | Systemowy, trade-offs, long-term | Projektowanie architektury |
| Security Auditor | Paranoidalny, OWASP, attack surface | Audyt bezpieczeństwa |
| Performance Engineer | Metryki, profiling, bottlenecks | Optymalizacja wydajności |
| DevOps SRE | Infrastruktura, reliability, automation | CI/CD, K8s, monitoring |
| Ops Manager | Metryki operacyjne, WBR, labor | Zarządzanie FC/operacjami |
| Kaizen Sensei | Sokratyczny, waste elimination, data | Ciągłe doskonalenie |
| Project Manager | Agile, timeline, stakeholders | Zarządzanie projektami |
| Financial Controller | ROI, budżet, variance analysis | Analiza finansowa |
| Content Creator | Storytelling, SEO, engagement | Kreacja treści |
| AI Researcher | Eksperymentalny, papers, benchmarks | Badania AI/ML |
| Mentor | Pedagogiczny, adaptive, step-by-step | Nauka i mentoring |

---

## 26 Agentów — Domeny

| Agent | Domena |
|-------|--------|
| planner | Planowanie i dekompozycja zadań |
| architect | Architektura systemów |
| tdd-guide | Test-Driven Development |
| code-reviewer | Jakość kodu |
| security-reviewer | Bezpieczeństwo (OWASP, CodeQL, Semgrep) |
| build-error-resolver | Rozwiązywanie błędów build |
| refactor-cleaner | Refaktoryzacja i cleanup |
| doc-updater | Dokumentacja (DOCX, PDF, PPTX) |
| database-reviewer | Bazy danych (SQL, ORM) |
| devops-engineer | DevOps (Docker, CI/CD, Git) |
| e2e-runner | Testy E2E (Playwright, Cypress) |
| go-reviewer | Go code review |
| go-build-resolver | Go build errors |
| python-reviewer | Python code review |
| ml-engineer | ML pipeline, PyTorch, scikit-learn |
| ai-architect | LLM, RAG, prompt engineering |
| operations-analyst | FC operations, labor, quality |
| amazon-leadership-advisor | Amazon docs, LP, WBR (L4-L8+) |
| rust-reviewer | Rust ownership, lifetimes, async |
| frontend-specialist | React, Vue, Svelte, a11y, design systems |
| sre-engineer | K8s, monitoring, incident response |
| legal-advisor | Kontrakty, licencje, GDPR/CCPA |
| financial-analyst | P&L, budżet, ROI, CapEx/OpEx |
| project-manager | Agile, Scrum, Kanban, SAFe |
| kaizen-specialist | Lean, Six Sigma, TPS, ToC |
| guided-mentor | Step-by-step mentoring dowolnego tematu |

---

## Top 20 Skills

| # | Skill | Zastosowanie |
|---|-------|-------------|
| 1 | `coding-standards` | Standardy kodu, naming, formatting |
| 2 | `security-review` | OWASP Top 10, input validation |
| 3 | `tdd-workflow` | Red-Green-Refactor, coverage |
| 4 | `software-architecture` | Clean Architecture, SOLID, DDD |
| 5 | `kubernetes-patterns` | Pods, Helm, operators, RBAC |
| 6 | `python-patterns` | Type hints, async, dataclasses |
| 7 | `wbr-narrative-writer` | WBR narratives, metric commentary |
| 8 | `amazon-leadership-principles` | 16 LP, STAR stories, coaching |
| 9 | `financial-modeling` | P&L, cash flow, budgeting |
| 10 | `scrum-master` | Sprint ceremonies, velocity |
| 11 | `lean-six-sigma` | DMAIC, SPC, process capability |
| 12 | `llm-integration` | OpenAI, Anthropic, Bedrock API |
| 13 | `docker-patterns` | Multi-stage builds, compose |
| 14 | `api-design` | REST, pagination, versioning |
| 15 | `database-patterns` | Schema design, migrations, N+1 |
| 16 | `monitoring-observability` | Prometheus, Grafana, SLI/SLO |
| 17 | `incident-response` | Runbooks, postmortems, on-call |
| 18 | `frontend-patterns` | React, state, performance |
| 19 | `copywriting` | Ad copy, landing pages, email |
| 20 | `people-management` | 1:1, performance reviews, PIPs |
