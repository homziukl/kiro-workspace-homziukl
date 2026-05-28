# Dokument Projektowy — Ecosystem Expansion

## Przegląd

Projekt rozszerza ekosystem Kiro Power Agent z obecnych ~14 agentów, ~125 skills, ~13 hooks i ~76 steering files do znacznie większego, wielodomenowego toolkit'a. Rozszerzenie obejmuje 12 nowych agentów, ~150 nowych skills, 8 nowych hooks, ~50 nowych komend manualnych, 8 nowych cognitive personas oraz rozbudowaną bazę wiedzy (szablony, checklisty, referencje).

Kluczowe decyzje projektowe:
- Wszystkie nowe komponenty zachowują istniejące formaty (YAML agenty, SKILL.md skills, JSON hooks)
- Nie tworzymy nowych MCP bridges — ale tworzymy kompletną wiedzę, skills i instrukcje do ich kreacji bazujące na analizie 10 istniejących bridge'ów (bmi, engage, fclm, outlook, policy, quicksuite, rainbow, rodeo, slack, shared)
- Każdy nowy komponent jest holistycznie zintegrowany (skill-activation-map, index.md, rules-common.md)
- Agent `guided-mentor` to nowy paradygmat — adaptacyjny mentor prowadzący krok po kroku
- Agent `kaizen-specialist` i `project-manager` to specjaliści procesowi, nie techniczni

### Zakres

```mermaid
graph TD
    subgraph "Nowe Agenty (12)"
        A1[ml-engineer]
        A2[ai-architect]
        A3[operations-analyst]
        A4[amazon-leadership-advisor]
        A5[rust-reviewer]
        A6[frontend-specialist]
        A7[sre-engineer]
        A8[legal-advisor]
        A9[financial-analyst]
        A10[project-manager]
        A11[kaizen-specialist]
        A12[guided-mentor]
    end

    subgraph "Nowe Skills (~120)"
        S1[Programowanie: 10 skills]
        S2[AI/ML: 7 skills]
        S3[Amazon Mgmt: 9 skills]
        S4[Analityka/Finanse: 6 skills]
        S5[Kreacja treści: 7 skills]
        S6[Security/Legal: 7 skills]
        S7[DevOps/SRE: 7 skills]
        S8[Brainstorming: 5 skills]
        S9[Project Mgmt: 7 skills]
        S10[Kaizen/Lean: 8 skills]
        S11[Architektura: 6 skills]
        S12[Testowanie: 5 skills]
        S13[UX/UI: 5 skills]
        S14[Mentoring: 3 skills]
        S15[MCP Bridge: 2 skills]
        S16[i18n/Docs: 5 skills]
        S17[Database Adv: 3 skills]
        S18[Multi-Cloud: 3 skills]
        S19[Performance: 2 skills]
        S20[Communication: 3 skills]
        S21[Career: 2 skills]
        S22[Automation Adv: 3 skills]
        S23[Dashboards/Viz: 3 skills]
        S24[API Docs: 3 skills]
        S25[Mobile Adv: 3 skills]
        S26[Compliance: 3 skills]
        S27[Cost/Debt: 2 skills]
        S28[Onboarding: 2 skills]
        S29[Regex/Text: 2 skills]
        S30[Git Adv/Monorepo: 3 skills]
        S31[Error Handling: 2 skills]
        S32[Migration: 1 skill]
        S33[Feature Flags/AB: 2 skills]
        S34[Logging/Tracing: 2 skills]
        S35[Gateway/Mesh: 2 skills]
        S36[State Mgmt: 1 skill]
        S37[CLI Builder: 1 skill]
        S38[Caching: 1 skill]
        S39[Email/Notif: 2 skills]
        S40[File/ETL: 2 skills]
        S41[Auth Advanced: 1 skill]
        S42[Service Comm: 2 skills]
        S43[Amazon LP: 2 skills]
        S44[Operating Cadence: 3 skills]
        S45[Portfolio/PMO: 3 skills]
        S46[Strategy: 3 skills]
        S47[Team Health: 3 skills]
        S48[Vendor/Procurement: 2 skills]
        S49[Time Mgmt: 2 skills]
        S50[Crisis/BCP: 2 skills]
        S51[Negotiation: 2 skills]
        S52[Budget Adv: 2 skills]
        S53[KPI/Narrative: 2 skills]
        S54[Org Design: 2 skills]
    end

    subgraph "Nowe Hooks (7)"
        H1[performance-budget-check]
        H2[a11y-check]
        H3[api-contract-validation]
        H4[secret-scanning]
        H5[dependency-freshness]
        H6[todo-tracker]
        H7[ecosystem-validator]
    end

    subgraph "Nowe Komendy (~50)"
        C1["#teach-me, #guide, #explain-like-5"]
        C2["#kaizen, #a3"]
        C3["#pm-plan, #sprint"]
        C4["#create-bridge, #template, #checklist"]
        C5["#qa-plan, #ecosystem-health, #skill-test"]
        C6["#ml-pipeline, #amazon-doc, #incident"]
        C7["#forecast, #legal-check, #financial-model"]
        C8["#content-create, #k8s-deploy"]
        C9["#tour, #quickstart"]
        C10["#perf-audit, #cost-review, #tech-debt"]
        C11["#meeting-prep, #promo-doc, #interview"]
        C12["#docs-init, #compliance-check"]
        C13["#regex, #migrate, #cli-init"]
        C14["#stats, #capabilities, #what-can-you-do"]
        C15["#lp-check, #lp-story, #wbr-prep, #op-plan"]
        C16["#portfolio-review, #strategy, #business-case"]
        C17["#team-health, #onboard, #rfp"]
        C18["#weekly-plan, #meeting-audit, #crisis"]
        C19["#negotiate-prep, #budget, #kpi-define"]
        C20["#metric-narrative, #org-review, #reorg-plan"]
    end

    subgraph "Cognitive Personas (8)"
        P1["#persona-ai-researcher"]
        P2["#persona-ops-manager"]
        P3["#persona-content-creator"]
        P4["#persona-financial-controller"]
        P5["#persona-devops-sre"]
        P6["#persona-project-manager"]
        P7["#persona-kaizen-sensei"]
        P8["#persona-mentor"]
    end
```


## Architektura

### Architektura warstwowa ekosystemu

Ekosystem zachowuje istniejącą architekturę 3-warstwową, rozszerzając każdą warstwę:

```mermaid
graph TB
    subgraph "Warstwa 1: Always-On (automatyczna)"
        direction LR
        ST[Steering Files always]
        HK[Hooks automatyczne]
        SAM[Skill Activation Map]
    end

    subgraph "Warstwa 2: Kontekstowa (auto-loading)"
        direction LR
        AST[Auto Steering Files]
        AGA[Agent Delegation]
    end

    subgraph "Warstwa 3: Na żądanie (manual)"
        direction LR
        CMD[Komendy # manualne]
        PER[Cognitive Personas]
        KB[Knowledge Base]
    end

    ST --> AST
    HK --> AST
    SAM --> AST
    AST --> CMD
    AGA --> CMD
```

### Wzorzec integracji nowego komponentu

Każdy nowy komponent przechodzi przez Holistic Integration Protocol:

```mermaid
flowchart LR
    NEW[Nowy komponent] --> V1[Utwórz plik<br/>w odpowiednim katalogu]
    V1 --> V2[Aktualizuj<br/>skill-activation-map.md]
    V2 --> V3[Aktualizuj<br/>index.md]
    V3 --> V4[Połącz z agentami<br/>jeśli dotyczy]
    V4 --> V5[Aktualizuj<br/>rules-common.md]
    V5 --> V6[Zaloguj w<br/>lessons.md]
    V6 --> V7[Aktualizuj<br/>README.md]
```

### Decyzje architektoniczne

1. **Flat skill directory** — wszystkie skills w `.kiro/skills/{nazwa}/SKILL.md`, bez subdirectories per domena. Powód: spójność z istniejącym ekosystemem, prostota odkrywania.

2. **Agent-Skill loose coupling** — agenty referencjonują skills po nazwie w `system_prompt`, nie przez import. Powód: elastyczność, możliwość dodawania skills bez modyfikacji agentów.

3. **Hook JSON format** — nowe hooks używają tego samego formatu JSON co istniejące (`when.type`, `then.type`). Powód: kompatybilność z Kiro hook engine.

4. **Steering file YAML frontmatter** — auto-loading steering files mają `inclusion: auto` + `globs`, manual mają `inclusion: manual`. Powód: istniejący mechanizm Kiro.

5. **Knowledge base jako pliki Markdown** — szablony, checklisty i referencje to pliki `.md` w `.kiro/knowledge/`. Powód: czytelność, edytowalność, wersjonowanie w git.

6. **Guided-mentor jako meta-agent** — `guided-mentor` deleguje do specjalistycznych agentów zachowując flow mentorski. Powód: unikanie duplikacji wiedzy domenowej.

7. **SKILL.md parser/printer round-trip** — walidacja ekosystemu opiera się na parsowaniu SKILL.md do struktury i formatowaniu z powrotem. Powód: automatyczna weryfikacja spójności.

## Komponenty i interfejsy

### 1. Agenty (`.kiro/agents/*.yaml`)

Każdy agent to plik YAML z następującą strukturą:

```yaml
name: "agent-name"
description: "Opis domeny agenta"
tools:
  - file_read
  - file_write
  - search
  - terminal
system_prompt: |
  Opis ekspertyzy, best practices, powiązane skills
```

Nowe agenty i ich powiązania:

| Agent | Powiązane Skills | Triggery delegacji |
|-------|-----------------|-------------------|
| ml-engineer | ml-pipeline, llm-integration, rag-patterns, fine-tuning-guide, mlops-patterns | `*.ipynb`, `model/**`, `ml/**`, pytania o ML/AI |
| ai-architect | llm-integration, rag-patterns, ai-agent-builder, prompt-optimization | pytania o architekturę AI, LLM design |
| operations-analyst | predictive-analytics, labor-planning, fc-quality-metrics, fc-safety-metrics | analiza operacyjna FC, metryki |
| amazon-leadership-advisor | wbr-narrative-writer, prfaq-generator, amazon-6-pager, people-management | dokumenty Amazon-style, coaching L4-L8+ |
| rust-reviewer | rust-patterns, rust-testing | `*.rs`, `Cargo.toml` |
| frontend-specialist | frontend-patterns, svelte-patterns, css-architecture, design-system-builder, accessibility-expert | `*.tsx`, `*.jsx`, `*.vue`, `*.svelte` |
| sre-engineer | kubernetes-patterns, monitoring-observability, incident-response, chaos-engineering | `k8s/**`, `helm/**`, incydenty |
| legal-advisor | contract-reviewer, gdpr-ccpa-compliance, license-checker, policy-generator | pytania prawne, compliance |
| financial-analyst | financial-modeling, cost-benefit-analysis, capex-opex-tracker | analiza finansowa, budżetowanie |
| project-manager | scrum-master, kanban-flow, project-planning, agile-estimation, safe-framework, stakeholder-management, risk-management-pm | zarządzanie projektami, sprint planning |
| kaizen-specialist | lean-six-sigma, value-stream-mapping-advanced, 5s-audit, root-cause-analysis-advanced, gemba-walk, kaizen-event-facilitator, tps-principles, theory-of-constraints | Lean/Kaizen, ciągłe doskonalenie |
| guided-mentor | step-by-step-builder, beginner-friendly-coding, learning-path-generator | `#teach-me`, `#guide`, `#explain-like-5` |

### 2. Skills (`.kiro/skills/{nazwa}/SKILL.md`)

Format SKILL.md (agentskills.io):

```markdown
---
name: "Skill Name"
version: "1.0.0"
description: "Opis skill'a"
tags:
  - tag1
  - tag2
---

# Skill Name

## Kiedy używać
[Kontekst aktywacji]

## Instrukcje
[Wzorce, procedury, best practices]

## Przykłady
[Konkretne przykłady użycia]

## Anty-wzorce
[Czego unikać]
```

### 3. Hooks (`.kiro/hooks/*.json`)

Format Hook JSON:

```json
{
  "name": "Hook Name",
  "version": "1.0.0",
  "description": "Opis hooka",
  "when": {
    "type": "preToolUse|postToolUse|fileChange",
    "toolTypes": ["write"],
    "filePatterns": ["*.js", "*.ts"]
  },
  "then": {
    "type": "askAgent",
    "prompt": "Instrukcja dla agenta co sprawdzić"
  }
}
```

Nowe hooks:

| Hook | Trigger | Akcja |
|------|---------|-------|
| performance-budget-check | save `*.js`, `*.css`, `*.ts` | Sprawdź szacowany rozmiar bundle, ostrzeż jeśli >250KB gzipped |
| a11y-check | save `*.html`, `*.jsx`, `*.tsx` | Sprawdź alt na img, aria-labels, semantyczny HTML |
| api-contract-validation | save `*.yaml` (OpenAPI), route handlers | Sprawdź spójność spec ↔ implementacja |
| secret-scanning | save dowolny plik | Wykryj wzorce API keys, tokenów, haseł |
| dependency-freshness | save `package.json`, `requirements.txt`, `go.mod`, `Cargo.toml` | Raportuj zależności >2 major versions behind |
| todo-tracker | save dowolny plik źródłowy | Wyciągnij TODO/FIXME/HACK, utrzymuj listę |
| ecosystem-validator | save `.kiro/skills/**`, `.kiro/agents/**`, `.kiro/hooks/**` | Waliduj strukturalną integralność komponentu |
| ecosystem-self-doc | save dowolny plik w `.kiro/` | Przypomnienie o aktualizacji README.md i index.md |

### 4. Steering Files (`.kiro/steering/*.md`)

Auto-loading (nowe):
- `rust-patterns.md` — globs: `*.rs`, `Cargo.toml`
- `kotlin-patterns.md` — globs: `*.kt`, `*.kts`
- `kubernetes-ops.md` — globs: `k8s/**`, `helm/**`
- `ml-development.md` — globs: `*.ipynb`, `model/**`, `ml/**`

Manual commands (nowe):
- `#teach-me`, `#guide`, `#explain-like-5` — mentoring
- `#kaizen`, `#a3` — Lean/Kaizen
- `#pm-plan`, `#sprint` — project management
- `#create-bridge` — MCP bridge creation guide
- `#template`, `#checklist` — knowledge base access
- `#qa-plan` — test strategy generation
- `#ml-pipeline`, `#amazon-doc`, `#incident`, `#forecast`, `#legal-check`, `#financial-model`, `#content-create`, `#k8s-deploy` — domain workflows
- `#ecosystem-health`, `#skill-test` — ecosystem validation
- `#regex`, `#migrate` — text processing, migration planning
- `#cli-init`, `#docs-init` — project scaffolding
- `#perf-audit`, `#cost-review`, `#tech-debt` — optimization
- `#meeting-prep`, `#promo-doc`, `#interview` — career & communication
- `#compliance-check` — regulatory compliance
- `#tour`, `#quickstart`, `#stats`, `#capabilities`, `#what-can-you-do` — ecosystem discovery & self-documentation
- `#lp-check`, `#lp-story` — Amazon Leadership Principles
- `#wbr-prep`, `#op-plan` — Amazon operating cadence
- `#portfolio-review`, `#strategy`, `#business-case` — strategy & portfolio
- `#team-health`, `#onboard` — team health & engagement
- `#rfp` — vendor & procurement
- `#weekly-plan`, `#meeting-audit` — time management & productivity
- `#crisis` — crisis management
- `#negotiate-prep` — negotiation preparation
- `#budget` — budgeting & forecasting
- `#kpi-define`, `#metric-narrative` — KPI design & dashboard narratives
- `#org-review`, `#reorg-plan` — organizational design & change

Cognitive Personas (nowe):
- `#persona-ai-researcher`, `#persona-ops-manager`, `#persona-content-creator`, `#persona-financial-controller`, `#persona-devops-sre`, `#persona-project-manager`, `#persona-kaizen-sensei`, `#persona-mentor`

### 5. Knowledge Base (`.kiro/knowledge/`)

```
.kiro/knowledge/
├── templates/
│   ├── pr-description.md
│   ├── adr.md
│   ├── rfc.md
│   ├── postmortem.md
│   ├── one-on-one.md
│   ├── sprint-review.md
│   └── project-kickoff.md
├── checklists/
│   ├── production-deployment.md
│   ├── security-review.md
│   ├── code-review.md
│   ├── new-hire-onboarding.md
│   ├── incident-response.md
│   └── release-management.md
├── references/
│   ├── http-status-codes.md
│   ├── regex-patterns.md
│   ├── git-commands.md
│   ├── sql-joins.md
│   ├── design-patterns.md
│   └── algorithm-complexity.md
├── lessons.md
└── session-context.md
```

### 6. MCP Bridge Knowledge (skills + instrukcje kreacji)

Nie tworzymy nowych MCP bridges, ale tworzymy kompletną wiedzę do ich budowy bazującą na analizie istniejących 10 bridge'ów:

**Analiza istniejących bridge'ów — wzorce referencyjne:**

| Bridge | Typ API | Wzorzec auth | Kluczowe patterns |
|--------|---------|-------------|-------------------|
| bmi | REST POST | Cookie (browser-cookie3) | TERMS/DATE_HISTOGRAM buckets, JSON body |
| fclm | REST GET/POST | Cookie (auto-refresh) | Multi-version support, site code config |
| rodeo | REST | Cookie (auto) | Site-specific URLs, session management |
| rainbow | REST | Cookie (auto) | Flow sortation queries |
| engage | GraphQL | JWT token (auto-refresh 45min) | GraphQL queries, token rotation |
| policy | GraphQL | JWT token (auto-refresh 45min) | AppSync GraphQL, token management |
| quicksuite | REST | Cookie (auto) | Long timeout (120s), account-based auth |
| slack | REST | Cookie + xoxc token | Enterprise Slack API, workspace config |
| outlook | REST | OAuth (client_id/secret/tenant) | Microsoft Graph API, OAuth2 flow |
| shared | Utility | — | CookieRefresher (Playwright), reusable across bridges |

**Nowe skills:**

1. `mcp-bridge-creator` — kompletny guide do budowy bridge'ów:
   - Architektura: Python entry point → httpx client → MCP server stdio
   - Templates per typ: REST, GraphQL, OAuth, Cookie-based
   - Konfiguracja: env vars, mcp.json, @app.list_tools(), @app.call_tool()
   - Testowanie: test file pattern, manual testing workflow
   - Troubleshooting: cookie expiration, SSO, timeouts

2. `mcp-session-bridge-advanced` — zaawansowane wzorce sesji:
   - CookieRefresher (Playwright) z `mcp-bridges/shared/`
   - JWT token refresh z konfigurowalnym interwałem
   - Kerberos/SSO authentication
   - Rate limiting, retry logic, multi-site

**Steering file:** `#create-bridge` — step-by-step workflow:
1. Zidentyfikuj typ API (REST/GraphQL/WebSocket)
2. Wybierz template z istniejących bridge'ów
3. Utwórz Python entry point
4. Zdefiniuj tools
5. Skonfiguruj env vars i mcp.json
6. Napisz test file
7. Przetestuj z Kiro

### 7. Interfejs SKILL.md Parser/Printer

Do walidacji ekosystemu (Wymaganie 15) potrzebny jest parser i printer SKILL.md:

```
SKILL.md (tekst) → parse() → SkillStructure (obiekt) → print() → SKILL.md (tekst)
```

Interfejs `SkillStructure`:

```typescript
interface SkillStructure {
  frontmatter: {
    name: string;
    version: string;
    description: string;
    tags: string[];
  };
  sections: {
    title: string;       // "Kiedy używać" | "Instrukcje" | "Przykłady" | "Anty-wzorce"
    content: string;
  }[];
}
```

Operacje:
- `parseSkillMd(text: string): SkillStructure` — parsuje SKILL.md do struktury
- `printSkillMd(skill: SkillStructure): string` — formatuje strukturę z powrotem do SKILL.md
- `validateSkillMd(skill: SkillStructure): ValidationResult` — waliduje kompletność (4 sekcje, frontmatter)


## Modele danych

### Agent YAML Schema

```yaml
# Wymagane pola
name: string          # kebab-case, unikalna nazwa
description: string   # opis domeny agenta
tools: string[]       # dostępne narzędzia
system_prompt: string # wieloliniowy prompt z ekspertyzą

# Konwencje
# - Sekcja "## Expertise" w system_prompt
# - Sekcja "## Best Practices" w system_prompt
# - Sekcja "## Powiązane Skills" z listą nazw skills
```

### Skill SKILL.md Schema

```yaml
# YAML Frontmatter (wymagane)
name: string          # nazwa skill'a (human-readable)
version: string       # semver, domyślnie "1.0.0"
description: string   # jednozdaniowy opis
tags: string[]        # tagi do wyszukiwania

# Markdown Body (wymagane 4 sekcje)
# ## Kiedy używać — kontekst aktywacji
# ## Instrukcje — wzorce, procedury, best practices
# ## Przykłady — konkretne przykłady użycia
# ## Anty-wzorce — czego unikać
```

### Hook JSON Schema

```json
{
  "name": "string (human-readable)",
  "version": "string (semver)",
  "description": "string",
  "when": {
    "type": "preToolUse | postToolUse | fileChange",
    "toolTypes": ["write", "read"],
    "filePatterns": ["glob patterns"]
  },
  "then": {
    "type": "askAgent",
    "prompt": "string (instrukcja dla agenta)"
  }
}
```

### Steering File Schema

```yaml
# YAML Frontmatter
inclusion: "always | auto | manual"
description: "string"
globs: "string (tylko dla auto)"  # np. "*.rs, Cargo.toml"

# Markdown Body
# Treść reguł, instrukcji lub workflow
```

### SkillStructure (do parsera/printera)

```typescript
interface SkillFrontmatter {
  name: string;
  version: string;
  description: string;
  tags: string[];
}

interface SkillSection {
  title: string;
  content: string;
}

interface SkillStructure {
  frontmatter: SkillFrontmatter;
  sections: SkillSection[];  // dokładnie 4 sekcje
}

interface ValidationResult {
  valid: boolean;
  errors: string[];  // np. "Missing section: Anty-wzorce"
}
```

### Skill Activation Map Entry

```markdown
| File Pattern | Skills |
|---|---|
| `{glob}` | skill-name-1, skill-name-2 |
```

### Knowledge Base Item

```markdown
# Szablon/Checklist/Referencja

## Metadata
- Typ: template | checklist | reference
- Domena: deployment | security | management | ...
- Ostatnia aktualizacja: YYYY-MM-DD

## Treść
[Markdown content]
```

### Ecosystem Health Report

```typescript
interface EcosystemHealthReport {
  timestamp: string;
  totalAgents: number;
  totalSkills: number;
  totalHooks: number;
  totalSteeringFiles: number;
  issues: {
    type: 'missing_skill_md' | 'orphaned_activation' | 'broken_agent_ref' | 'invalid_hook_json' | 'naming_conflict';
    component: string;
    description: string;
    suggestedFix: string;
  }[];
  coverageByDomain: Record<string, number>;  // domena → % pokrycia
}
```


## Właściwości poprawności (Correctness Properties)

*Właściwość (property) to cecha lub zachowanie, które powinno być prawdziwe we wszystkich poprawnych wykonaniach systemu — formalny opis tego, co system powinien robić. Właściwości stanowią pomost między specyfikacjami czytelnymi dla człowieka a gwarancjami poprawności weryfikowalnymi maszynowo.*

Większość wymagań tego projektu to wymagania strukturalne ("ekosystem SHALL include komponent X") — weryfikowalne jako konkretne przykłady (plik istnieje, zawiera wymagane pola). Właściwości uniwersalne (property-based) dotyczą reguł spójności obowiązujących **dla wszystkich** komponentów danego typu.

### Property 1: Walidacja formatu SKILL.md

*Dla dowolnego* pliku SKILL.md w katalogu `.kiro/skills/`, parsowanie tego pliku powinno wyprodukować strukturę zawierającą: frontmatter z polami `name`, `version`, `description`, `tags` (niepusta tablica), oraz dokładnie 4 sekcje Markdown (Kiedy używać, Instrukcje, Przykłady, Anty-wzorce).

**Validates: Requirements 2.11, 13.3**

### Property 2: Integralność agentów

*Dla dowolnego* pliku YAML agenta w katalogu `.kiro/agents/`, plik powinien zawierać pola `name`, `description`, `tools`, `system_prompt`, a `system_prompt` powinien referencjonować co najmniej 2 istniejące skills (obecne w `.kiro/skills/`). Ponadto nazwa agenta powinna występować w liście delegacji w `rules-common.md` oraz w `index.md`.

**Validates: Requirements 1.13, 1.14, 13.4**

### Property 3: Spójność cross-referencji komponentów

*Dla dowolnego* komponentu ekosystemu (skill, agent, hook, steering file), komponent powinien być zarejestrowany w `index.md` w odpowiedniej sekcji. Dodatkowo, dla skills powiązanych z konkretnymi rozszerzeniami plików, odpowiednie mapowanie powinno istnieć w `skill-activation-map.md`.

**Validates: Requirements 2.12, 11.17, 13.1, 13.2**

### Property 4: Frontmatter auto-loading steering files

*Dla dowolnego* steering file z `inclusion: auto` w katalogu `.kiro/steering/`, plik powinien zawierać poprawny YAML frontmatter z polami: `inclusion` (wartość "auto"), `description` (niepusty string), oraz `globs` (niepusty string z wzorcami plików).

**Validates: Requirements 11.18**

### Property 5: Unikalność nazw komponentów

*Dla dowolnej* pary komponentów ekosystemu (niezależnie od typu — skill, agent, hook, steering file), ich nazwy identyfikacyjne powinny być unikalne. Żadne dwa komponenty nie powinny mieć tej samej nazwy, nawet jeśli są różnych typów.

**Validates: Requirements 13.8**

### Property 6: Round-trip SKILL.md (parse → print → parse)

*Dla dowolnej* poprawnej struktury SkillStructure, operacja `parse(print(structure))` powinna wyprodukować strukturę równoważną oryginałowi. Innymi słowy: serializacja do SKILL.md i ponowne parsowanie nie powinny tracić ani zmieniać żadnych danych.

**Validates: Requirements 15.5, 15.6**

### Property 7: Spójność liczników README

*Dla dowolnego* typu komponentu (agents, skills, hooks, steering files), liczba podana w `README.md` powinna być równa faktycznej liczbie plików tego typu w odpowiednim katalogu `.kiro/`.

**Validates: Requirements 13.6**


## Obsługa błędów

### Błędy strukturalne komponentów

| Błąd | Wykrycie | Reakcja |
|------|----------|---------|
| Brakujący SKILL.md w katalogu skill'a | `ecosystem-validator` hook, `#ecosystem-health` | Raport z lokalizacją i sugerowanym szablonem |
| Niepoprawny YAML frontmatter | Parser SKILL.md / steering file | Komunikat z dokładnym polem i oczekiwanym formatem |
| Brakująca sekcja w SKILL.md | `#skill-test` komenda | Lista brakujących sekcji z przykładami |
| Niepoprawny JSON hooka | `ecosystem-validator` hook | Komunikat z błędem parsowania i linią |
| Agent referencjonuje nieistniejący skill | `#ecosystem-health` | Lista broken references z sugestiami |

### Błędy integracyjne

| Błąd | Wykrycie | Reakcja |
|------|----------|---------|
| Komponent nie zarejestrowany w index.md | Property 3 test / `#ecosystem-health` | Automatyczna sugestia wpisu do dodania |
| Brak mapowania w skill-activation-map.md | Property 3 test | Sugestia wzorca plików do dodania |
| Konflikt nazw komponentów | Property 5 test | Lista konfliktów z sugestiami rename |
| README.md z nieaktualnymi licznikami | Property 7 test | Aktualne liczniki do wstawienia |

### Błędy hooków

| Błąd | Wykrycie | Reakcja |
|------|----------|---------|
| Hook nie triggeruje się | Manualne testowanie | Sprawdź `when.type` i `filePatterns` |
| Secret scanning false positive | Użytkownik raportuje | Dodaj wzorzec do whitelist w konfiguracji hooka |
| Performance budget za niski/wysoki | Użytkownik raportuje | Konfigurowalny threshold w hooku |

### Strategia graceful degradation

- Jeśli skill nie ma kompletnego SKILL.md → agent działa ale loguje warning
- Jeśli hook ma niepoprawny JSON → hook jest pomijany, warning w konsoli
- Jeśli agent referencjonuje nieistniejący skill → agent działa bez tego skill'a
- Jeśli steering file ma niepoprawny frontmatter → plik jest ignorowany przez auto-loading

## Strategia testowania

### Podejście dualne: testy jednostkowe + testy właściwości

Projekt wymaga dwóch komplementarnych podejść do testowania:

1. **Testy jednostkowe (unit tests)** — weryfikacja konkretnych przykładów i edge cases
2. **Testy właściwości (property-based tests)** — weryfikacja uniwersalnych reguł na wielu wygenerowanych danych

### Testy jednostkowe

Testy jednostkowe pokrywają:
- Istnienie każdego nowego komponentu (agent, skill, hook, steering file, knowledge base item)
- Poprawność struktury konkretnych plików (np. `ml-engineer.yaml` zawiera wymagane pola)
- Edge cases: puste pliki, brakujące sekcje, niepoprawny YAML/JSON
- Integracja: konkretne wpisy w `index.md`, `skill-activation-map.md`, `rules-common.md`

Przykładowe testy jednostkowe:
- `test_ml_engineer_agent_exists` — plik `.kiro/agents/ml-engineer.yaml` istnieje
- `test_rust_patterns_skill_has_4_sections` — SKILL.md ma 4 wymagane sekcje
- `test_secret_scanning_hook_valid_json` — hook JSON parsuje się poprawnie
- `test_performance_budget_hook_triggers_on_js` — `filePatterns` zawiera `*.js`

### Testy właściwości (Property-Based Testing)

Biblioteka: **Hypothesis** (Python) — dojrzała, dobrze udokumentowana, idealna do testowania struktur danych.

Konfiguracja: minimum **100 iteracji** per test property.

Każdy test właściwości referencjonuje odpowiednią właściwość z sekcji Correctness Properties:

| Test | Property | Opis |
|------|----------|------|
| `test_all_skills_valid_format` | Property 1 | Generuj losowe ścieżki skills, parsuj SKILL.md, waliduj strukturę |
| `test_all_agents_integrity` | Property 2 | Dla każdego agenta sprawdź pola, skill references, rejestrację |
| `test_cross_reference_consistency` | Property 3 | Dla każdego komponentu sprawdź obecność w index.md |
| `test_auto_steering_frontmatter` | Property 4 | Dla każdego auto steering file sprawdź frontmatter |
| `test_no_naming_conflicts` | Property 5 | Zbierz wszystkie nazwy, sprawdź unikalność |
| `test_skill_md_round_trip` | Property 6 | Generuj losowe SkillStructure, print → parse → porównaj |
| `test_readme_counts_match` | Property 7 | Policz pliki, porównaj z README |

Format tagów w testach:
```python
# Feature: ecosystem-expansion, Property 1: All SKILL.md files have valid format
# Feature: ecosystem-expansion, Property 6: SKILL.md round-trip parse-print-parse equivalence
```

### Strategia generatorów (Hypothesis)

Dla Property 6 (round-trip) potrzebny jest generator losowych `SkillStructure`:

```python
from hypothesis import strategies as st

skill_frontmatter = st.fixed_dictionaries({
    'name': st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('L', 'N', 'Pd', 'Zs'))),
    'version': st.from_regex(r'[0-9]+\.[0-9]+\.[0-9]+', fullmatch=True),
    'description': st.text(min_size=1, max_size=200),
    'tags': st.lists(st.text(min_size=1, max_size=20), min_size=1, max_size=10),
})

skill_section = st.fixed_dictionaries({
    'title': st.sampled_from(['Kiedy używać', 'Instrukcje', 'Przykłady', 'Anty-wzorce']),
    'content': st.text(min_size=1, max_size=500),
})
```

Dla Properties 1-5, 7 — testy operują na rzeczywistych plikach ekosystemu (filesystem-based), nie na generowanych danych. Hypothesis służy tu do parametryzacji po wszystkich plikach danego typu.

### Pokrycie testami

| Domena | Unit Tests | Property Tests |
|--------|-----------|---------------|
| SKILL.md format | Konkretne skills | Property 1, 6 |
| Agent integrity | Konkretne agenty | Property 2 |
| Cross-references | Konkretne wpisy | Property 3 |
| Steering frontmatter | Konkretne pliki | Property 4 |
| Naming uniqueness | — | Property 5 |
| README accuracy | — | Property 7 |
| Hook JSON validity | Konkretne hooki | — |
| Knowledge base | Konkretne pliki | — |

