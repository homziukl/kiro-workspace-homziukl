# Design Document — Kiro Power Agent

## Overview

Kiro Power Agent to kompleksowa konfiguracja multi-skill dla Kiro IDE, organizująca 100+ plików konfiguracyjnych w spójny ekosystem. Projekt transformuje najlepsze praktyki z 5 repozytoriów GitHub (everything-claude-code, awesome-claude-code, SuperClaude, Claude Code Infrastructure Showcase, Trail of Bits) do natywnego formatu Kiro IDE.

### Kluczowe decyzje projektowe

1. **Modularność przez konwencję** — każdy typ komponentu (steering, agent, skill, hook) ma dedykowany katalog i format, co eliminuje potrzebę centralnego rejestru
2. **Lazy loading kontekstu** — steering files z `inclusion: auto` ładują się tylko gdy edytowane pliki pasują do globs, minimalizując zużycie tokenów
3. **Samowystarczalność komponentów** — każdy skill, agent i hook działa niezależnie, bez cross-dependencies
4. **Konwencja nazewnictwa** — kebab-case dla wszystkich plików, prefiksy grupowe dla komend manualnych (context-*, persona-*, multi-*, go-*, instinct-*)
5. **Bezpieczeństwo by default** — hooks guardrails uruchamiają się automatycznie, bez konieczności ręcznej aktywacji

### Zakres

| Komponent | Ilość | Format |
|-----------|-------|--------|
| Steering files (istniejące, rozszerzone) | 11 | Markdown + YAML frontmatter |
| Steering files (nowe domeny) | 7 | Markdown + YAML frontmatter |
| Steering files (komendy manualne) | 32 | Markdown + YAML frontmatter |
| Steering files (systemowe) | 6 | Markdown + YAML frontmatter |
| Agenci specjalistyczni | 14 | YAML |
| Skills (agentskills.io) | 45 | SKILL.md + YAML frontmatter |
| Hooks (guardrails) | 11 | JSON |
| MCP config | 1 | JSON |
| Dokumentacja | 3 | Markdown |

---

## Architecture

### Diagram komponentów

```mermaid
graph TB
    subgraph "Kiro IDE Runtime"
        KR[Kiro Runtime Engine]
    end

    subgraph ".kiro/ — Configuration Root"
        subgraph "steering/"
            SA[Always Files<br/>coding-standards, security,<br/>style, rules-common,<br/>agent-patterns, context-strategy,<br/>continuous-learning, skill-activation-map]
            SU[Auto Files<br/>python-development, web-development,<br/>golang-patterns, docker-patterns,<br/>typescript-advanced, etc.]
            SM[Manual Commands<br/>plan, tdd, code-review,<br/>refactor, debug, etc.]
        end

        subgraph "agents/"
            AG[14 Agent YAML Files<br/>planner, architect, tdd-guide,<br/>code-reviewer, security-reviewer,<br/>build-error-resolver, etc.]
        end

        subgraph "skills/"
            SK[45 Skill Directories<br/>Each: SKILL.md<br/>agentskills.io format]
        end

        subgraph "hooks/"
            HK[11 Hook JSON Files<br/>security-prewrite-check,<br/>lint-on-save, tdd-guard,<br/>type-check-on-save, etc.]
        end

        subgraph "settings/"
            MC[mcp.json<br/>8+ MCP Servers]
        end

        subgraph "knowledge/"
            KN[lessons.md<br/>session-context.md]
        end
    end

    KR -->|loads always| SA
    KR -->|loads on glob match| SU
    KR -->|loads on # command| SM
    KR -->|delegates tasks| AG
    KR -->|provides instructions| SK
    KR -->|triggers automatically| HK
    KR -->|connects external tools| MC
    KR -->|reads/writes context| KN
```

### Data Flow — jak komponenty współpracują

```mermaid
sequenceDiagram
    participant U as User
    participant K as Kiro Runtime
    participant S as Steering Files
    participant H as Hooks
    participant A as Agents
    participant SK as Skills
    participant MCP as MCP Servers

    U->>K: Edytuje plik .py
    K->>S: Ładuje always + auto (globs match *.py)
    K->>H: Triggers fileEdited hooks (lint-on-save, tdd-guard, skill-auto-activate)
    H->>K: Sugestia: aktywuj python-patterns skill
    K->>SK: Ładuje SKILL.md z python-patterns/
    
    U->>K: # code-review (manual command)
    K->>S: Ładuje code-review.md
    K->>A: Deleguje do code-reviewer.yaml
    A->>MCP: Używa github MCP do sprawdzenia PR
    A->>K: Zwraca wyniki review
    K->>U: Prezentuje feedback
```

### Dependency Map

```mermaid
graph LR
    subgraph "Niezależne — brak zależności"
        ST[Steering Files]
        SK[Skills]
    end

    subgraph "Zależne od narzędzi zewnętrznych"
        H_LINT[lint-on-save] -->|wymaga| RUFF[ruff / eslint]
        H_TYPE[type-check-on-save] -->|wymaga| TSC[tsc]
        H_DOCK[dockerfile-lint] -->|wymaga| HADO[hadolint]
    end

    subgraph "Zależne od MCP"
        AG[Agents z MCP] -->|opcjonalnie| MCP[MCP Servers]
    end

    subgraph "Zależne od knowledge/"
        CL[continuous-learning.md] -->|czyta/pisze| KN[knowledge/]
        SP[session persistence] -->|czyta/pisze| KN
    end
```

---

## Components and Interfaces

### 1. Steering Files — Format Specification

Każdy steering file to plik Markdown z YAML frontmatter:

```markdown
---
inclusion: always | auto | manual
globs:                          # wymagane tylko dla auto
  - "**/*.py"
  - "**/requirements*.txt"
---

# Tytuł pliku

## Sekcja 1
Treść...
```

**Trzy tryby inclusion:**

| Tryb | Kiedy ładowany | Użycie |
|------|---------------|--------|
| `always` | Przy każdej interakcji | Reguły globalne: coding-standards, security, style, agent-patterns, context-strategy |
| `auto` | Gdy edytowany plik pasuje do globs | Reguły domenowe: python-development, golang-patterns, docker-patterns |
| `manual` | Gdy użytkownik wpisze `#nazwa` w czacie | Komendy workflow: plan, tdd, code-review, debug |

**Organizacja plików steering (56 plików łącznie):**

```
.kiro/steering/
├── # === ALWAYS (8 plików) ===
├── coding-standards.md          # rozszerzony (Req 2)
├── security.md                  # rozszerzony (Req 2)
├── style.md                     # rozszerzony (Req 2)
├── rules-common.md              # NOWY (Req 19)
├── agent-patterns.md            # NOWY (Req 10)
├── context-strategy.md          # NOWY (Req 9)
├── continuous-learning.md       # NOWY (Req 12)
├── skill-activation-map.md      # NOWY (Req 17)
│
├── # === AUTO (17 plików) ===
├── databases.md                 # rozszerzony (Req 2)
├── innovation.md                # istniejący
├── mobile-development.md        # istniejący
├── networking.md                # istniejący
├── python-development.md        # rozszerzony (Req 2)
├── tampermonkey.md              # istniejący
├── testing.md                   # rozszerzony (Req 2)
├── web-development.md           # rozszerzony (Req 2)
├── golang-patterns.md           # NOWY (Req 3)
├── typescript-advanced.md       # NOWY (Req 3)
├── docker-patterns.md           # NOWY (Req 3)
├── api-design.md                # NOWY (Req 3)
├── ci-cd-patterns.md            # NOWY (Req 3)
├── terraform-iac.md             # NOWY (Req 3)
├── springboot-patterns.md       # NOWY (Req 3)
├── security-advanced.md         # NOWY (Req 11)
├── rules-typescript.md          # NOWY (Req 19)
├── rules-python.md              # NOWY (Req 19)
├── rules-golang.md              # NOWY (Req 19)
│
├── # === MANUAL — Grupa A: Core Workflow (8) ===
├── plan.md
├── tdd.md
├── code-review.md
├── refactor.md
├── security-audit.md
├── e2e-test.md
├── debug.md
├── build-fix.md
│
├── # === MANUAL — Grupa B: Agent Lifecycle (5) ===
├── learn.md
├── learn-eval.md
├── verify.md
├── checkpoint.md
├── eval.md
│
├── # === MANUAL — Grupa C: Architecture & Docs (4) ===
├── architect.md
├── optimize.md
├── doc-update.md
├── test-coverage.md
│
├── # === MANUAL — Grupa D: Multi-Agent (5) ===
├── orchestrate.md
├── multi-plan.md
├── multi-execute.md
├── multi-backend.md
├── multi-frontend.md
│
├── # === MANUAL — Grupa E: Language-Specific (4) ===
├── go-review.md
├── go-test.md
├── go-build.md
├── python-review.md
│
├── # === MANUAL — Grupa F: Knowledge Management (6) ===
├── skill-create.md
├── instinct-status.md
├── instinct-import.md
├── instinct-export.md
├── evolve.md
├── sessions.md
│
├── # === MANUAL — Cognitive Personas (7) ===
├── context-dev.md
├── context-review.md
├── context-research.md
├── context-debug.md
├── persona-senior-architect.md
├── persona-security-auditor.md
├── persona-performance-engineer.md
│
└── # === MANUAL — Utility (1) ===
    └── index.md                 # spis treści (Req 14)
```


### 2. Agents — YAML Schema

Każdy agent to plik YAML w `.kiro/agents/`:

```yaml
# .kiro/agents/{nazwa-agenta}.yaml
name: "Agent Name"
description: "Krótki opis specjalizacji agenta"
model: "claude-sonnet"                    # opcjonalne — domyślny model Kiro
tools:
  - file_read
  - file_write
  - search
  - terminal                              # opcjonalne — tylko agenci wymagający CLI
mcp:                                      # opcjonalne — tylko gdy agent potrzebuje MCP
  - github
system_prompt: |
  Jesteś specjalistą w [domena].
  
  ## Twoje kompetencje
  - Kompetencja 1
  - Kompetencja 2
  
  ## Workflow
  1. Krok 1
  2. Krok 2
  
  ## Zasady
  - Zasada 1
  - Zasada 2
```

**Lista 14 agentów:**

```
.kiro/agents/
├── planner.yaml              # Planowanie i dekompozycja zadań
├── architect.yaml            # Projektowanie architektury
├── tdd-guide.yaml            # TDD workflow (Red-Green-Refactor)
├── code-reviewer.yaml        # Code review i jakość kodu
├── security-reviewer.yaml    # Audyt bezpieczeństwa
├── build-error-resolver.yaml # Naprawa błędów budowania
├── refactor-cleaner.yaml     # Refaktoryzacja i cleanup
├── doc-updater.yaml          # Aktualizacja dokumentacji
├── database-reviewer.yaml    # Optymalizacja baz danych
├── devops-engineer.yaml      # Docker, CI/CD, infrastruktura
├── e2e-runner.yaml           # Testy E2E (Playwright/Cypress)
├── go-reviewer.yaml          # Go code review
├── go-build-resolver.yaml    # Naprawa błędów budowania Go
└── python-reviewer.yaml      # Python code review
```

**Mapowanie tools per agent:**

| Agent | file_read | file_write | search | terminal | MCP |
|-------|-----------|------------|--------|----------|-----|
| planner | ✓ | ✓ | ✓ | — | — |
| architect | ✓ | ✓ | ✓ | — | — |
| tdd-guide | ✓ | ✓ | ✓ | ✓ | — |
| code-reviewer | ✓ | — | ✓ | — | — |
| security-reviewer | ✓ | — | ✓ | ✓ | — |
| build-error-resolver | ✓ | ✓ | ✓ | ✓ | — |
| refactor-cleaner | ✓ | ✓ | ✓ | — | — |
| doc-updater | ✓ | ✓ | ✓ | — | — |
| database-reviewer | ✓ | — | ✓ | — | — |
| devops-engineer | ✓ | ✓ | ✓ | ✓ | — |
| e2e-runner | ✓ | ✓ | ✓ | ✓ | — |
| go-reviewer | ✓ | — | ✓ | ✓ | — |
| go-build-resolver | ✓ | ✓ | ✓ | ✓ | — |
| python-reviewer | ✓ | — | ✓ | ✓ | — |

### 3. Skills — agentskills.io Format

Każdy skill to katalog z plikiem SKILL.md:

```
.kiro/skills/{nazwa-skilla}/
└── SKILL.md
```

Format SKILL.md:

```markdown
---
name: "Skill Name"
version: "1.0.0"
description: "Krótki opis umiejętności"
tags:
  - tag1
  - tag2
---

# Skill Name

## Kiedy używać
Opis sytuacji w których skill jest przydatny.

## Instrukcje
Szczegółowe instrukcje krok po kroku.

## Przykłady
Konkretne przykłady użycia z kodem.

## Anty-wzorce
Czego unikać.
```

**Organizacja 45 skills w 7 grupach:**

```
.kiro/skills/
├── # Grupa A — Core Engineering (13)
├── coding-standards/SKILL.md
├── tdd-workflow/SKILL.md
├── security-review/SKILL.md
├── code-review/SKILL.md
├── api-design/SKILL.md
├── database-patterns/SKILL.md
├── docker-patterns/SKILL.md
├── frontend-patterns/SKILL.md
├── backend-patterns/SKILL.md
├── git-workflow/SKILL.md
├── performance-optimization/SKILL.md
├── e2e-testing/SKILL.md
├── deployment-patterns/SKILL.md
│
├── # Grupa B — Agent Workflow (8)
├── continuous-learning/SKILL.md
├── continuous-learning-v2/SKILL.md
├── verification-loop/SKILL.md
├── eval-harness/SKILL.md
├── strategic-compact/SKILL.md
├── iterative-retrieval/SKILL.md
├── search-first/SKILL.md
├── skill-stocktake/SKILL.md
│
├── # Grupa C — Security (3)
├── codeql-analysis/SKILL.md
├── semgrep-rules/SKILL.md
├── security-scan/SKILL.md
│
├── # Grupa D — Language-Specific (6)
├── golang-patterns/SKILL.md
├── golang-testing/SKILL.md
├── python-patterns/SKILL.md
├── python-testing/SKILL.md
├── cpp-coding-standards/SKILL.md
├── cpp-testing/SKILL.md
│
├── # Grupa E — Framework-Specific (8)
├── django-patterns/SKILL.md
├── django-security/SKILL.md
├── django-tdd/SKILL.md
├── django-verification/SKILL.md
├── springboot-patterns/SKILL.md
├── springboot-security/SKILL.md
├── springboot-tdd/SKILL.md
├── springboot-verification/SKILL.md
│
├── # Grupa F — Database & Infrastructure (4)
├── java-coding-standards/SKILL.md
├── jpa-patterns/SKILL.md
├── postgres-patterns/SKILL.md
├── database-migrations/SKILL.md
│
└── # Grupa G — Advanced Patterns (3)
    ├── content-hash-cache-pattern/SKILL.md
    ├── cost-aware-llm-pipeline/SKILL.md
    └── regex-vs-llm-structured-text/SKILL.md
```

### 4. Hooks — JSON Schema

Każdy hook to plik JSON w `.kiro/hooks/`:

```json
{
  "name": "hook-name",
  "description": "Opis co hook robi",
  "when": {
    "type": "fileEdited | fileCreated | preToolUse | postToolUse | postTaskExecution",
    "patterns": ["**/*.ts", "**/*.tsx"],
    "toolTypes": ["write", "terminal"]
  },
  "then": {
    "type": "runCommand | askAgent",
    "command": "npx eslint --fix ${filePath}",
    "prompt": "Sprawdź czy zmiana w ${filePath} jest bezpieczna..."
  }
}
```

**Dwa typy akcji:**

| Typ | Opis | Użycie |
|-----|------|--------|
| `runCommand` | Uruchamia komendę CLI | Linting, type checking, hadolint |
| `askAgent` | Pyta agenta o analizę | Security review, TDD guard, migration safety |

**Lista 11 hooks:**

```
.kiro/hooks/
├── security-prewrite-check.json    # preToolUse → askAgent (security)
├── lint-on-save.json               # fileEdited → runCommand (linter)
├── tdd-guard.json                  # fileEdited → askAgent (test coverage)
├── type-check-on-save.json         # fileEdited → runCommand (tsc)
├── dockerfile-lint.json            # fileEdited → runCommand (hadolint)
├── migration-safety.json           # fileCreated → askAgent (migration review)
├── dependency-audit.json           # fileEdited → askAgent (dependency check)
├── commit-message-check.json       # preToolUse → askAgent (conventional commits)
├── env-file-protection.json        # preToolUse → askAgent (env security)
├── post-task-summary.json          # postTaskExecution → askAgent (summary)
└── skill-auto-activate.json        # fileEdited → askAgent (skill suggestion)
```

### 5. MCP Configuration

Plik `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"
      }
    },
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "${workspaceFolder}"]
    },
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    },
    "sequential-thinking": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-sequential-thinking"]
    },
    "context7": {
      "command": "npx",
      "args": ["-y", "context7-mcp"]
    }
  }
}
```

Serwery opcjonalne (zakomentowane w pliku z instrukcją konfiguracji):
- `postgres` — wymaga `DATABASE_URL`
- `docker` — wymaga Docker daemon
- `supabase` — wymaga `SUPABASE_ACCESS_TOKEN`
- `vercel` — wymaga `VERCEL_TOKEN`
- `railway` — wymaga `RAILWAY_TOKEN`

### 6. Knowledge Directory

```
.kiro/knowledge/
├── lessons.md           # Lessons learned (Req 12)
└── session-context.md   # Session persistence (Req 12)
```

Format `lessons.md`:
```markdown
# Lessons Learned

## [Data] — [Kontekst]
- **Problem:** Opis problemu
- **Rozwiązanie:** Co zadziałało
- **Wniosek:** Reguła do zapamiętania
```

Format `session-context.md`:
```markdown
# Session Context

## Aktywny projekt
- Nazwa: ...
- Stack: ...

## Kluczowe decyzje architektoniczne
- ...

## Aktywne TODO
- [ ] ...

## Następne kroki
- ...
```

### 7. Documentation Files

```
.kiro/README.md           # Opis struktury, lista komponentów (Req 14)
.kiro/CONTRIBUTING.md      # Jak dodawać nowe komponenty (Req 15)
.kiro/steering/index.md    # Spis treści steering files (Req 14, inclusion: manual)
```


---

## Data Models

### Steering File Model

```typescript
interface SteeringFile {
  // YAML frontmatter
  inclusion: 'always' | 'auto' | 'manual';
  globs?: string[];  // required when inclusion === 'auto'
  
  // Markdown content
  content: string;   // Markdown body after frontmatter
}

// Validation rules:
// - inclusion is required
// - globs is required when inclusion === 'auto'
// - globs must not be present when inclusion !== 'auto'
// - content must not be empty
// - filename must be kebab-case.md
```

### Agent Model

```typescript
interface Agent {
  name: string;
  description: string;
  model?: string;                    // optional — defaults to Kiro default
  tools: AgentTool[];
  mcp?: string[];                    // optional — MCP server names
  system_prompt: string;
}

type AgentTool = 'file_read' | 'file_write' | 'search' | 'terminal';

// Validation rules:
// - name is required, non-empty
// - tools must contain at least file_read
// - system_prompt must not be empty
// - mcp server names must match keys in mcp.json
// - filename must be kebab-case.yaml
```

### Skill Model (agentskills.io)

```typescript
interface Skill {
  // YAML frontmatter
  name: string;
  version: string;          // semver format
  description: string;
  tags: string[];
  
  // Markdown content sections
  sections: {
    whenToUse: string;      // ## Kiedy używać
    instructions: string;   // ## Instrukcje
    examples: string;       // ## Przykłady
    antiPatterns: string;   // ## Anty-wzorce
  };
}

// Validation rules:
// - name is required, non-empty
// - version must be valid semver
// - tags must contain at least one tag
// - all four sections must be present
// - skill directory name must be kebab-case
// - file must be named SKILL.md (uppercase)
```

### Hook Model

```typescript
interface Hook {
  name: string;
  description: string;
  when: HookTrigger;
  then: HookAction;
}

interface HookTrigger {
  type: 'fileEdited' | 'fileCreated' | 'preToolUse' | 'postToolUse' | 'postTaskExecution';
  patterns?: string[];      // glob patterns — for fileEdited, fileCreated
  toolTypes?: string[];     // for preToolUse, postToolUse
}

interface HookAction {
  type: 'runCommand' | 'askAgent';
  command?: string;         // required when type === 'runCommand'
  prompt?: string;          // required when type === 'askAgent'
}

// Validation rules:
// - name is required, kebab-case
// - when.type is required
// - patterns required for fileEdited/fileCreated triggers
// - toolTypes required for preToolUse/postToolUse triggers
// - command required when action type is runCommand
// - prompt required when action type is askAgent
// - filename must be kebab-case.json
```

### MCP Config Model

```typescript
interface MCPConfig {
  mcpServers: Record<string, MCPServer>;
}

interface MCPServer {
  command: string;
  args: string[];
  env?: Record<string, string>;  // environment variables
}

// Validation rules:
// - mcpServers must be a non-empty object
// - each server must have command and args
// - env values referencing secrets must use ${VAR_NAME} syntax
// - max recommended: 10 active servers, 80 total tools
```

### Knowledge Model

```typescript
interface LessonLearned {
  date: string;             // ISO date
  context: string;          // project/feature context
  problem: string;
  solution: string;
  conclusion: string;       // rule to remember
}

interface SessionContext {
  activeProject: {
    name: string;
    stack: string[];
  };
  architecturalDecisions: string[];
  activeTodos: string[];
  nextSteps: string[];
}
```

### Skill Activation Map Model

```typescript
interface SkillActivationMap {
  mappings: SkillMapping[];
}

interface SkillMapping {
  filePatterns: string[];    // glob patterns
  projectIndicators?: string[];  // files that indicate project type
  recommendedSkills: string[];   // skill directory names
}

// Example mapping:
// { filePatterns: ["**/*.py"], projectIndicators: ["**/manage.py"], 
//   recommendedSkills: ["django-patterns", "django-security", "django-tdd"] }
```

### Relacje między modelami

```mermaid
erDiagram
    STEERING_FILE ||--o{ AGENT : "manual command triggers"
    AGENT ||--o{ SKILL : "uses instructions from"
    AGENT ||--o{ MCP_SERVER : "connects to"
    HOOK ||--o{ AGENT : "askAgent delegates to"
    HOOK ||--o{ STEERING_FILE : "may reference"
    SKILL_ACTIVATION_MAP ||--o{ SKILL : "recommends"
    SKILL_ACTIVATION_MAP ||--o{ HOOK : "triggered by skill-auto-activate"
    SESSION_CONTEXT ||--|| KNOWLEDGE : "stored in"
    LESSON_LEARNED ||--|| KNOWLEDGE : "stored in"
    CONTINUOUS_LEARNING ||--o{ STEERING_FILE : "proposes updates to"
    CONTINUOUS_LEARNING ||--o{ LESSON_LEARNED : "creates"
```


---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Steering file frontmatter validation

*For any* Markdown file in `.kiro/steering/`, parsing its YAML frontmatter should yield an `inclusion` field with value `always`, `auto`, or `manual`. Additionally, if `inclusion` is `auto`, then a non-empty `globs` array must be present; if `inclusion` is `always` or `manual`, then `globs` must not be present.

**Validates: Requirements 1.3, 1.4**

### Property 2: Agent YAML schema validation

*For any* YAML file in `.kiro/agents/`, parsing it should yield an object with required fields: `name` (non-empty string), `description` (non-empty string), `tools` (non-empty array containing at least `file_read`), and `system_prompt` (non-empty string). Optional fields `model` and `mcp` must be valid types if present (string and string array respectively).

**Validates: Requirements 1.5, 15.3**

### Property 3: Skill SKILL.md schema validation

*For any* directory in `.kiro/skills/`, it must contain a file named `SKILL.md` whose YAML frontmatter contains: `name` (non-empty string), `version` (valid semver), `description` (non-empty string), and `tags` (non-empty array). The Markdown body must contain sections: "Kiedy używać", "Instrukcje", "Przykłady", "Anty-wzorce".

**Validates: Requirements 1.6, 6.1–6.45**

### Property 4: Hook JSON schema validation

*For any* JSON file in `.kiro/hooks/`, parsing it should yield an object with required fields: `name` (non-empty string), `description` (non-empty string), `when` (object with `type` field), and `then` (object with `type` field). When `when.type` is `fileEdited` or `fileCreated`, `when.patterns` must be a non-empty array. When `when.type` is `preToolUse` or `postToolUse`, `when.toolTypes` must be a non-empty array. When `then.type` is `runCommand`, `then.command` must be present. When `then.type` is `askAgent`, `then.prompt` must be present.

**Validates: Requirements 1.7, 7.1–7.10**

### Property 5: Enhanced steering files preserve original content

*For any* of the 11 existing steering files (coding-standards.md, databases.md, innovation.md, mobile-development.md, networking.md, python-development.md, security.md, style.md, tampermonkey.md, testing.md, web-development.md), the enhanced version must contain all non-frontmatter content from the original version as a substring.

**Validates: Requirements 2.1**

### Property 6: Configuration file placement

*For any* configuration file created by this feature, its path must follow the type-to-directory mapping: steering files in `.kiro/steering/`, agent files in `.kiro/agents/`, skill files in `.kiro/skills/{name}/`, hook files in `.kiro/hooks/`, settings in `.kiro/settings/`, knowledge files in `.kiro/knowledge/`.

**Validates: Requirements 1.2, 16.2**

### Property 7: MCP credential safety

*For any* MCP server configuration in `.kiro/settings/mcp.json` that contains an `env` section, all values in that `env` object must use the `${VARIABLE_NAME}` pattern and must not contain literal credential values (no strings matching patterns for API keys, tokens, passwords, or connection strings).

**Validates: Requirements 8.8**

### Property 8: runCommand hooks include installation instructions

*For any* hook in `.kiro/hooks/` where `then.type` is `runCommand`, the hook's JSON must contain an `installInstructions` field or the `description` field must include installation guidance for the required external tool.

**Validates: Requirements 14.2, 16.5**

### Property 9: Steering file independence (no cross-references)

*For any* steering file in `.kiro/steering/`, its Markdown content must not contain explicit file path references to other steering files (e.g., no `steering/other-file.md` references). Each steering file must be self-contained in its domain.

**Validates: Requirements 15.1**

### Property 10: Skill self-containment

*For any* SKILL.md file in `.kiro/skills/`, its content must not reference other skill directory names as dependencies. Each skill must provide complete instructions without requiring the reader to consult another skill.

**Validates: Requirements 15.2**

### Property 11: Hook independence

*For any* hook JSON file in `.kiro/hooks/`, its configuration must not reference other hook names or depend on the execution result of another hook. Each hook must function correctly regardless of other hooks' presence or execution order.

**Validates: Requirements 15.4**

### Property 12: Kebab-case naming convention

*For any* file created by this feature, the filename (without extension) must follow kebab-case convention: lowercase letters, digits, and hyphens only, starting with a letter. The only exception is `SKILL.md` which uses uppercase by agentskills.io convention.

**Validates: Requirements 1.2, 1.5, 1.6, 1.7**

---

## Error Handling

### Hook Failures

| Scenariusz | Zachowanie |
|------------|-----------|
| Zewnętrzne narzędzie nie zainstalowane (np. hadolint, ruff) | Hook `runCommand` powinien zawierać fallback message z instrukcją instalacji w polu `description`. Kiro IDE wyświetli błąd z opisem. |
| Hook `askAgent` timeout | Kiro IDE obsługuje timeout natywnie. Hook nie blokuje workflow użytkownika. |
| Nieprawidłowy JSON w pliku hook | Kiro IDE ignoruje nieprawidłowy hook i loguje warning. Pozostałe hooks działają normalnie. |
| Hook pattern nie pasuje do żadnego pliku | Hook jest po prostu nieaktywny — zero overhead. |

### MCP Server Failures

| Scenariusz | Zachowanie |
|------------|-----------|
| MCP server nie odpowiada | Agent kontynuuje bez MCP — MCP jest opcjonalny dla wszystkich agentów. |
| Brak zmiennych środowiskowych | MCP server nie startuje. Agent działa bez niego. Komentarz w mcp.json opisuje wymagane zmienne. |
| Przekroczony limit serwerów (>10) | Ostrzeżenie w README i komentarzu w mcp.json. Użytkownik sam decyduje które serwery aktywować. |

### Steering File Errors

| Scenariusz | Zachowanie |
|------------|-----------|
| Brak frontmatter YAML | Kiro IDE traktuje plik jako `inclusion: always` (domyślne zachowanie). |
| Nieprawidłowa wartość `inclusion` | Kiro IDE ignoruje plik i loguje warning. |
| Globs nie pasują do żadnych plików | Steering file z `auto` jest po prostu nieaktywny — zero overhead. |
| Sprzeczne instrukcje między plikami | Pliki `always` mają priorytet nad `auto`. Dokumentacja w README wyjaśnia hierarchię. |

### Knowledge Directory Errors

| Scenariusz | Zachowanie |
|------------|-----------|
| Brak `.kiro/knowledge/` katalogu | Agent tworzy katalog i pliki przy pierwszym użyciu continuous-learning. |
| Uszkodzony `session-context.md` | Agent tworzy nowy plik, stary jest archiwizowany z suffixem `.backup`. |
| Pusty `lessons.md` | Normalny stan — agent zaczyna zbierać lessons learned od zera. |

---

## Testing Strategy

### Podejście dwutorowe

Projekt wymaga zarówno testów jednostkowych (unit tests) jak i testów property-based, ponieważ konfiguracja Kiro Power Agent to zbiór plików statycznych z ściśle zdefiniowanymi schematami.

### Property-Based Testing

**Biblioteka:** `fast-check` (JavaScript/TypeScript) — najdojrzalsza biblioteka PBT dla ekosystemu JS/TS.

**Konfiguracja:**
- Minimum 100 iteracji per test property
- Każdy test oznaczony komentarzem: `// Feature: kiro-power-agent, Property {N}: {opis}`

**Implementacja properties:**

Każda z 12 correctness properties zostanie zaimplementowana jako JEDEN test property-based:

| Property | Generator | Weryfikacja |
|----------|-----------|-------------|
| 1: Steering frontmatter | Generuj losowe frontmatter z inclusion + opcjonalnie globs | Waliduj reguły: auto wymaga globs, always/manual nie mają globs |
| 2: Agent YAML schema | Generuj losowe agent YAML z wymaganymi/opcjonalnymi polami | Waliduj obecność required fields, typy wartości |
| 3: Skill SKILL.md schema | Generuj losowe SKILL.md z frontmatter + sekcjami | Waliduj semver, non-empty tags, obecność 4 sekcji |
| 4: Hook JSON schema | Generuj losowe hook JSON z różnymi when.type | Waliduj conditional required fields (patterns vs toolTypes, command vs prompt) |
| 5: Content preservation | Generuj losowy oryginalny content + losowe rozszerzenia | Waliduj że oryginalny content jest substring enhanced |
| 6: File placement | Generuj losowe pliki config z typem | Waliduj że ścieżka odpowiada typowi |
| 7: MCP credential safety | Generuj losowe MCP config z env values | Waliduj że żadna wartość nie wygląda jak hardcoded credential |
| 8: Hook install instructions | Generuj losowe runCommand hooks | Waliduj obecność instrukcji instalacji |
| 9: Steering independence | Generuj losowe steering file content | Waliduj brak cross-references do innych steering files |
| 10: Skill self-containment | Generuj losowe SKILL.md content | Waliduj brak referencji do innych skill directories |
| 11: Hook independence | Generuj losowe hook configs | Waliduj brak referencji do innych hook names |
| 12: Kebab-case naming | Generuj losowe filenames | Waliduj regex pattern `^[a-z][a-z0-9-]*$` (z wyjątkiem SKILL.md) |

### Unit Testing

**Biblioteka:** `vitest` — szybki, kompatybilny z Jest API, natywne wsparcie ESM i TypeScript.

**Zakres unit testów:**

1. **Walidacja struktury katalogów** — sprawdź że wszystkie wymagane katalogi istnieją
2. **Walidacja poszczególnych plików** — dla każdego z 100+ plików sprawdź:
   - Plik istnieje w oczekiwanej lokalizacji
   - Format jest poprawny (YAML/JSON/Markdown)
   - Wymagane pola/sekcje są obecne
3. **Walidacja spójności** — sprawdź cross-references:
   - MCP server names w agentach odpowiadają kluczom w mcp.json
   - Skill names w skill-activation-map odpowiadają katalogom w skills/
   - Hook patterns używają prawidłowej składni glob
4. **Edge cases:**
   - Puste pliki
   - Nieprawidłowy YAML/JSON
   - Brakujące wymagane pola
   - Duplikaty nazw

### Integracja testów

Testy powinny być uruchamiane jako:
```bash
npx vitest --run
```

Struktura testów:
```
tests/
├── properties/
│   ├── steering-frontmatter.property.test.ts    # Property 1
│   ├── agent-schema.property.test.ts            # Property 2
│   ├── skill-schema.property.test.ts            # Property 3
│   ├── hook-schema.property.test.ts             # Property 4
│   ├── content-preservation.property.test.ts    # Property 5
│   ├── file-placement.property.test.ts          # Property 6
│   ├── mcp-credential-safety.property.test.ts   # Property 7
│   ├── hook-install-docs.property.test.ts       # Property 8
│   ├── steering-independence.property.test.ts   # Property 9
│   ├── skill-containment.property.test.ts       # Property 10
│   ├── hook-independence.property.test.ts       # Property 11
│   └── kebab-case-naming.property.test.ts       # Property 12
├── unit/
│   ├── directory-structure.test.ts
│   ├── steering-files.test.ts
│   ├── agents.test.ts
│   ├── skills.test.ts
│   ├── hooks.test.ts
│   ├── mcp-config.test.ts
│   └── knowledge.test.ts
└── helpers/
    ├── validators.ts
    └── generators.ts
```
