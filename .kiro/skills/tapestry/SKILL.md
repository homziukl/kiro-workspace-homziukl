---
name: "Tapestry"
version: "1.0.0"
description: "Knowledge networks: interlink documents, create knowledge graphs, summarize relationships, identify gaps, cross-reference sources"
tags:
  - knowledge
  - graphs
  - documentation
  - relationships
---

# Tapestry — Knowledge Networks

## Kiedy używać
- Budowanie knowledge graph z dokumentacji projektu
- Identyfikacja luk w dokumentacji (knowledge gaps)
- Cross-referencing między specyfikacjami, ADR-ami, kodem
- Mapowanie zależności między komponentami
- Onboarding — szybkie zrozumienie architektury projektu

## Instrukcje
### Knowledge Graph Construction
1. Zidentyfikuj entities: komponenty, serwisy, API, modele danych, osoby
2. Zdefiniuj relationships: depends-on, implements, extends, calls, owns
3. Dodaj metadata: status, priority, last-updated, confidence
4. Wizualizuj: Mermaid diagrams, D3.js force graphs, Obsidian canvas

### Document Interlinking
1. Skanuj dokumenty pod kątem mentions (nazwy komponentów, API, osób)
2. Twórz bidirectional links: jeśli A wspomina B, B powinno linkować do A
3. Identyfikuj orphan documents (brak linków = potencjalny gap)
4. Taguj dokumenty: `#architecture`, `#api`, `#decision`, `#runbook`

### Gap Analysis
- Porównaj knowledge graph z actual codebase
- Zidentyfikuj: undocumented components, stale docs, missing ADRs
- Priorytetyzuj gaps: critical (security, auth) > important (core logic) > nice-to-have

### Relationship Summarization
- Dla każdego entity: lista direct dependencies i dependents
- Impact analysis: "jeśli zmienię X, co się zepsuje?"
- Cluster analysis: grupy silnie powiązanych komponentów

## Przykłady
```mermaid
graph LR
  A[Auth Service] -->|calls| B[User API]
  B -->|reads| C[(User DB)]
  A -->|validates| D[JWT Library]
  E[Frontend] -->|authenticates via| A
  E -->|fetches data from| B
```

## Anty-wzorce
- Flat documentation bez linków (knowledge silos)
- Brak aktualizacji grafu po zmianach w kodzie
- Over-engineering — zbyt granularne entities
- Brak ownership (kto utrzymuje który fragment knowledge)
