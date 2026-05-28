---
name: "Learning Path Generator"
version: "1.0.0"
description: "Prerequisite mapping, skill dependency graphs, learning order, milestones, and progress assessment"
tags:
  - learning
  - curriculum
  - prerequisites
  - milestones
  - education
  - mentoring
---

# Learning Path Generator

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik chce nauczyć się nowej technologii i pyta "od czego zacząć?"
- Potrzebna jest mapa zależności między umiejętnościami (co trzeba znać przed czym)
- Tworzenie planu nauki z kamieniami milowymi i szacowanym czasem
- Ocena postępów — co użytkownik już umie, co jeszcze przed nim
- Zmiana ścieżki kariery (np. frontend → fullstack, QA → DevOps)
- Przygotowanie do certyfikacji lub rozmowy kwalifikacyjnej

## Instrukcje

### Prerequisite Mapping
Każda umiejętność ma wymagania wstępne. Mapuj je jako graf zależności:

```
HTML/CSS (Level 0 — no prerequisites)
  └── JavaScript Basics (Level 1 — needs HTML/CSS)
       ├── DOM Manipulation (Level 2 — needs JS Basics)
       ├── ES6+ Features (Level 2 — needs JS Basics)
       │    └── TypeScript (Level 3 — needs ES6+)
       └── Async/Await (Level 2 — needs JS Basics)
            └── API Integration (Level 3 — needs Async + DOM)
                 └── React (Level 4 — needs all above)
                      └── Next.js (Level 5 — needs React)
```

### Skill Dependency Graph Rules
1. Every skill has 0-3 direct prerequisites (more = decompose the skill)
2. No circular dependencies — if A requires B, B cannot require A
3. Prerequisites are "must know" not "nice to know" — keep the graph lean
4. Mark optional prerequisites with (optional) — they help but aren't blocking
5. Group related skills into modules (Frontend Basics, Backend Basics, DevOps, etc.)

### Learning Order Algorithm
1. Start with skills that have zero prerequisites (entry points)
2. Unlock next skills only when all prerequisites are met
3. Within the same level, prioritize by: user's goal relevance > frequency of use > difficulty
4. Interleave theory and practice — never more than 2 theory topics without a hands-on project
5. Add "checkpoint projects" every 3-5 skills to consolidate learning

### Milestone Design
Each milestone should be:
- **Specific**: "Build a REST API with authentication" not "learn backend"
- **Demonstrable**: produces a working artifact (app, project, PR)
- **Time-bounded**: estimated hours/days to complete
- **Assessable**: clear criteria for "done" (tests pass, app works, code reviewed)

### Learning Path Template
```markdown
## Learning Path: [Goal]
**Current level**: [what the learner already knows]
**Target**: [what they want to achieve]
**Estimated time**: [total hours/weeks]

### Phase 1: Foundations (Week 1-2)
- [ ] Skill A (4h) — [brief description]
- [ ] Skill B (6h) — [brief description]
- 🏁 Milestone: [Build X that demonstrates A + B]

### Phase 2: Core Skills (Week 3-4)
- [ ] Skill C (8h) — [brief description, requires A]
- [ ] Skill D (6h) — [brief description, requires B]
- 🏁 Milestone: [Build Y that demonstrates C + D]

### Phase 3: Advanced (Week 5-6)
- [ ] Skill E (10h) — [brief description, requires C + D]
- 🏁 Milestone: [Build Z — capstone project]

### Resources per Skill
- Skill A: [official docs link], [tutorial], [practice exercises]
```

### Progress Assessment
Evaluate learner progress through:
1. **Self-assessment**: "Rate your confidence 1-5 on [skill]"
2. **Code review**: review their code for patterns that indicate understanding
3. **Explain-back**: ask them to explain a concept in their own words
4. **Challenge problems**: small coding challenges that test specific skills
5. **Project review**: does their milestone project demonstrate the skills?

### Common Learning Paths

#### Frontend Developer (0 → Junior)
HTML/CSS → JS Basics → DOM → ES6+ → Git → React → TypeScript → Next.js → Testing

#### Backend Developer (0 → Junior)
Python/Node → HTTP Basics → REST API → Database (SQL) → Auth → Docker → Testing → CI/CD

#### Fullstack (Frontend → Fullstack)
HTTP/REST → Node.js/Express → SQL → ORM → Auth → Docker → CI/CD → Cloud basics

#### DevOps (Developer → DevOps)
Linux → Networking → Docker → CI/CD → Kubernetes → IaC (Terraform) → Monitoring → Cloud (AWS/GCP)

### Adaptive Path Adjustment
- If learner is progressing faster than expected → skip optional topics, increase difficulty
- If learner is struggling → add prerequisite review, more practice exercises, simpler projects
- If learner's goal changes → recalculate path, keep completed skills, adjust remaining

### Time Estimation Guidelines
- Simple concept (variable, loop): 1-2 hours
- Medium concept (functions, classes, async): 4-6 hours
- Complex concept (design patterns, architecture): 8-12 hours
- Framework basics (React, Django): 15-20 hours
- Framework proficiency: 40-60 hours
- Multiply by 1.5x for complete beginners, 0.7x for experienced developers learning new tech

## Przykłady

### Example: "I know HTML/CSS, I want to become a React developer"
```
Current: HTML, CSS (solid)
Target: React developer (can build production apps)
Estimated: 8-10 weeks (10-15h/week)

Phase 1: JavaScript Foundations (Week 1-3)
  - [ ] JS Basics: variables, functions, loops, arrays, objects (10h)
  - [ ] ES6+: arrow functions, destructuring, spread, modules (6h)
  - [ ] DOM Manipulation: events, selectors, dynamic content (4h)
  - [ ] Async: promises, async/await, fetch API (6h)
  🏁 Build: Interactive todo app with API (vanilla JS)

Phase 2: React Core (Week 4-6)
  - [ ] React Basics: components, JSX, props, state (8h)
  - [ ] Hooks: useState, useEffect, useContext, custom hooks (8h)
  - [ ] Routing: React Router, navigation, params (4h)
  🏁 Build: Multi-page app with API integration

Phase 3: Production React (Week 7-9)
  - [ ] TypeScript with React: types, interfaces, generics (8h)
  - [ ] State Management: Context API or Zustand (4h)
  - [ ] Testing: Jest + React Testing Library (6h)
  - [ ] Next.js: SSR, routing, API routes (10h)
  🏁 Build: Full-stack Next.js app (capstone)
```

## Anty-wzorce

1. **Tutorial hell**: consuming tutorials without building — always include projects
2. **Skipping fundamentals**: jumping to React without knowing JavaScript
3. **Learning everything**: trying to learn 5 frameworks at once — focus on one path
4. **No milestones**: learning without checkpoints — progress becomes invisible
5. **Rigid paths**: not adapting when the learner struggles or excels
6. **Time pressure**: rushing through topics to meet a deadline — understanding > speed
7. **Isolation**: learning alone without feedback — encourage code review and pair programming
