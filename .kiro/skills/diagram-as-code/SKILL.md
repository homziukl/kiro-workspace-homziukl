---
name: "Diagram as Code"
version: "1.0.0"
description: "Mermaid, PlantUML, D2, Structurizr (C4 model), diagram embedding in docs and PRs"
tags:
  - mermaid
  - plantuml
  - d2
  - structurizr
  - c4-model
  - architecture-diagrams
---

# Diagram as Code

## Kiedy używać
Aktywuj ten skill gdy:
- Creating architecture diagrams in code (version-controlled)
- Choosing a diagram tool (Mermaid, PlantUML, D2, Structurizr)
- Drawing C4 model diagrams (Context, Container, Component, Code)
- Embedding diagrams in Markdown docs, PRs, or wikis
- Generating sequence diagrams, flowcharts, or ER diagrams
- Automating diagram rendering in CI/CD

## Instrukcje

### Tool Selection
```
Mermaid:
  Best for: GitHub/GitLab native rendering, simple diagrams
  Syntax: simple, Markdown-friendly
  Supports: flowchart, sequence, class, ER, Gantt, state, pie
  Rendering: browser-based (JS), GitHub renders natively

PlantUML:
  Best for: detailed UML, sequence diagrams, large diagrams
  Syntax: verbose but powerful
  Supports: all UML types + C4 (with plugin)
  Rendering: Java-based server, VS Code extension

D2:
  Best for: modern look, auto-layout, readable syntax
  Syntax: clean, declarative
  Supports: flowcharts, sequence, class, grid layouts
  Rendering: CLI tool, TALA layout engine

Structurizr:
  Best for: C4 model, architecture documentation
  Syntax: DSL (workspace, model, views)
  Supports: C4 levels (context, container, component, code)
  Rendering: Structurizr Lite (Docker) or cloud
```

### Mermaid Diagrams
```mermaid
%% Flowchart
graph TD
    A[User] -->|HTTP| B[API Gateway]
    B --> C[Auth Service]
    B --> D[Order Service]
    D --> E[(Database)]

%% Sequence diagram
sequenceDiagram
    Client->>+API: POST /orders
    API->>+Auth: Validate token
    Auth-->>-API: OK
    API->>+DB: Insert order
    DB-->>-API: Order ID
    API-->>-Client: 201 Created

%% ER diagram
erDiagram
    USER ||--o{ ORDER : places
    ORDER ||--|{ LINE_ITEM : contains
    PRODUCT ||--o{ LINE_ITEM : "ordered in"
```

### C4 Model with Structurizr DSL
```
workspace {
  model {
    user = person "User" "End user of the system"
    system = softwareSystem "My System" {
      webapp = container "Web App" "React SPA" "TypeScript"
      api = container "API" "REST API" "Node.js"
      db = container "Database" "PostgreSQL" "SQL"
    }
    user -> webapp "Uses"
    webapp -> api "Calls" "HTTPS/JSON"
    api -> db "Reads/Writes" "SQL"
  }
  views {
    systemContext system "Context" { include * autoLayout }
    container system "Containers" { include * autoLayout }
  }
}
```

### Embedding in Documentation
```markdown
<!-- GitHub/GitLab: native Mermaid support -->
```mermaid
graph LR
    A --> B --> C
```

<!-- Docusaurus: @docusaurus/theme-mermaid plugin -->
<!-- MkDocs: pymdownx.superfences with mermaid custom fence -->
<!-- PlantUML: render in CI, embed as PNG/SVG -->
```

### CI/CD Rendering
```bash
# Mermaid CLI
npx @mermaid-js/mermaid-cli mmdc -i diagram.mmd -o diagram.svg

# PlantUML
java -jar plantuml.jar diagram.puml -tsvg

# D2
d2 diagram.d2 diagram.svg --theme 200
```

## Przykłady

### Example: Architecture Decision Record with diagram
```markdown
# ADR-001: Microservices Architecture

## Context
We need to scale the order processing system independently.

## Decision
Split monolith into 3 services:

```mermaid
graph TD
    GW[API Gateway] --> US[User Service]
    GW --> OS[Order Service]
    GW --> PS[Payment Service]
    OS --> Q[(Message Queue)]
    Q --> PS
```

## Consequences
- Independent scaling and deployment
- Added complexity in service communication
```

## Anty-wzorce

1. **Binary image diagrams in git**: use text-based diagrams — they diff, review, and version properly
2. **Over-detailed diagrams**: one diagram per abstraction level (C4) — don't mix levels
3. **No legend or labels**: always label connections with protocol/purpose
4. **Stale diagrams**: update diagrams when architecture changes — treat as code
5. **Wrong tool for the job**: Mermaid for simple, PlantUML for complex UML, Structurizr for C4
6. **Diagrams without context**: always accompany with text explaining WHY, not just WHAT
