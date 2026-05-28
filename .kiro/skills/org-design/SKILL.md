---
name: "Org Design"
version: "1.0.0"
description: "Org structure patterns, span of control, RACI at org level, team topologies, Conway's Law"
tags:
  - org-design
  - team-topologies
  - conways-law
  - span-of-control
  - organizational-structure
  - raci
  - restructuring
---

# Org Design

## Kiedy używać
Aktywuj ten skill gdy:
- Projektujesz lub restrukturyzujesz organizację
- Analizujesz span of control i reporting lines
- Stosujesz Team Topologies do organizacji inżynierskiej
- Tworzysz RACI matrix na poziomie organizacyjnym
- Oceniasz alignment organizacji z architekturą systemów (Conway's Law)
- Planujesz M&A integration lub reorganizację
- Przeprowadzasz org review (`#org-review`)

## Instrukcje

### Organizational Structure Patterns
```
┌─────────────────────────────────────────────────┐
│          Org Structure Archetypes               │
│                                                 │
│  Functional: grouped by specialty (eng, sales)  │
│  Divisional: grouped by product/market/region   │
│  Matrix: dual reporting (function + product)    │
│  Flat: minimal hierarchy, self-organizing       │
│  Network: hub + external partners/contractors   │
│                                                 │
│  Trend: functional → divisional → team-based    │
│  as organizations grow and diversify            │
└─────────────────────────────────────────────────┘
```

| Structure | Best For | Strengths | Weaknesses |
|-----------|----------|-----------|------------|
| Functional | Small-medium, single product | Deep expertise, efficiency | Silos, slow cross-functional |
| Divisional | Multi-product, multi-market | Autonomy, speed, accountability | Duplication, inconsistency |
| Matrix | Complex, multi-dimensional | Flexibility, resource sharing | Confusion, dual reporting |
| Flat | Startups, creative orgs | Speed, empowerment | Chaos at scale, unclear career path |
| Network | Project-based, distributed | Flexibility, cost efficiency | Coordination overhead, loyalty |

### Span of Control

Guidelines for optimal span:
- **Individual contributors**: 5-8 direct reports per manager (allows coaching)
- **Senior managers**: 6-10 direct reports (experienced teams need less oversight)
- **Directors/VPs**: 5-8 direct reports (strategic focus requires fewer)
- **Operational roles**: up to 15-20 (standardized work, less coaching needed)

Factors affecting span:
1. **Task complexity**: complex work → narrower span
2. **Team maturity**: experienced team → wider span
3. **Geographic distribution**: remote/distributed → narrower span
4. **Standardization**: standardized processes → wider span
5. **Support systems**: strong tooling/processes → wider span

```
Too narrow (< 3):          Optimal (5-8):           Too wide (> 12):
  VP                         VP                       VP
  ├─ Dir                     ├─ Dir A                 ├─ Mgr 1
  │  └─ Mgr                 ├─ Dir B                 ├─ Mgr 2
  │     └─ IC               ├─ Dir C                 ├─ Mgr 3
  (too many layers,          ├─ Dir D                 ├─ ...
   slow decisions)           ├─ Dir E                 ├─ Mgr 12
                             (balanced)               (no time for coaching)
```

### Team Topologies
Four fundamental team types (Skelton & Pais):

1. **Stream-aligned team**: delivers value in a business domain end-to-end
   - Owns a product/service/user journey
   - Cross-functional (dev, test, ops, UX)
   - Size: 5-9 people (two-pizza team)

2. **Enabling team**: helps stream-aligned teams adopt new capabilities
   - Temporary engagement (weeks to months)
   - Examples: DevOps enablement, security coaching, data literacy
   - Does NOT own production services

3. **Complicated-subsystem team**: owns complex technical components
   - Deep specialist knowledge required (ML, crypto, real-time)
   - Provides APIs/services consumed by stream-aligned teams
   - Small team of specialists

4. **Platform team**: provides internal platform as a service
   - Reduces cognitive load for stream-aligned teams
   - Self-service, well-documented, reliable
   - Examples: CI/CD platform, observability, infrastructure

Interaction modes:
- **Collaboration**: two teams work closely together (temporary, high bandwidth)
- **X-as-a-Service**: one team provides, other consumes via API/docs
- **Facilitating**: enabling team coaches another team (temporary)

### Conway's Law
```
"Organizations which design systems are constrained to produce designs
which are copies of the communication structures of these organizations."
— Melvin Conway, 1967

Inverse Conway Maneuver:
Design your org structure to match the architecture you WANT,
not the other way around.

Example:
  Monolith → one big team → tightly coupled code
  Microservices → small autonomous teams → loosely coupled services
  
  Want microservices? → Create small, autonomous, domain-aligned teams FIRST
```

### RACI at Org Level
```
| Decision/Process | CEO | VP Eng | VP Product | VP Sales | HR | Legal |
|-----------------|-----|--------|-----------|---------|-----|-------|
| Product roadmap | I | C | A/R | C | — | — |
| Hiring plan | I | A/R | C | C | C | — |
| Architecture decisions | — | A | C | — | — | — |
| Pricing changes | A | I | R | C | — | C |
| Data privacy policy | I | C | C | I | C | A/R |
| Org restructuring | A | R | R | R | R | C |

A = Accountable (one per row), R = Responsible, C = Consulted, I = Informed
```

### Org Design Process
1. **Strategy first**: what is the business strategy? Org follows strategy
2. **Value streams**: map how value flows from idea to customer
3. **Team boundaries**: align teams to value streams (not technology layers)
4. **Dependencies**: minimize cross-team dependencies (loose coupling)
5. **Cognitive load**: ensure no team is overloaded (too many domains/services)
6. **Career paths**: define growth paths within the new structure
7. **Transition plan**: phased migration from current to target state

## Przykłady

### Example: Engineering org for 100-person company
```
CTO
├── VP Engineering
│   ├── Stream: Payments (8 people) — owns checkout, billing, invoicing
│   ├── Stream: Marketplace (8 people) — owns listings, search, matching
│   ├── Stream: Growth (6 people) — owns onboarding, activation, retention
│   ├── Platform (6 people) — CI/CD, infra, observability, developer tools
│   └── Enabling: Security (3 people) — security coaching, reviews, tooling
├── VP Product (4 PMs aligned to streams)
├── VP Design (3 designers aligned to streams)
└── Engineering Manager (hiring, people ops, career development)
```

### Example: Org health scorecard
```
| Dimension | Score | Signal | Action |
|-----------|-------|--------|--------|
| Span of control | ⚠️ 3.2 avg | Too narrow, too many layers | Flatten by removing one layer |
| Team autonomy | ✅ 4/5 | Teams deploy independently | Maintain |
| Cross-team deps | 🔴 High | 60% of work requires other teams | Realign to value streams |
| Cognitive load | ⚠️ Medium | Platform team owns 12 services | Split platform team |
| Career clarity | ✅ 4/5 | IC and management tracks defined | Maintain |
```

## Anty-wzorce

1. **Org chart driven by people**: creating roles for specific people instead of business needs — fix: design structure first, then staff
2. **Conway's Law ignored**: wanting microservices but keeping one big team — fix: inverse Conway maneuver
3. **Matrix everywhere**: dual reporting for everyone creates confusion — fix: use matrix sparingly, clear primary reporting
4. **Reorg addiction**: restructuring every 6 months destroys productivity — fix: minimum 12-18 months between reorgs
5. **Team too large**: 15+ person "team" that can't coordinate — fix: split into 2-3 stream-aligned teams
6. **Platform as bottleneck**: platform team as gatekeeper instead of enabler — fix: self-service platform, X-as-a-Service
7. **No transition plan**: announcing new org on Monday, effective immediately — fix: phased transition with communication plan
8. **Ignoring cognitive load**: one team owns 20 microservices — fix: redistribute based on domain complexity
