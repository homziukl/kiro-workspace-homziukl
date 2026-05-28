---
name: "Decision Frameworks"
version: "1.0.0"
description: "DACI, RAPID, weighted scoring, Eisenhower, decision trees with probability"
tags:
  - decision-making
  - daci
  - rapid
  - weighted-scoring
  - eisenhower
  - decision-trees
---

# Decision Frameworks

## Kiedy używać
Aktywuj ten skill gdy:
- Podejmowanie złożonych decyzji z wieloma stakeholderami
- Priorytetyzacja zadań i inicjatyw (Eisenhower, weighted scoring)
- Definiowanie ról decyzyjnych (DACI, RAPID)
- Analiza decyzji z niepewnością (decision trees, expected value)
- Dokumentowanie decyzji i rationale (ADR)

## Instrukcje

### DACI Framework
```
D — Driver: owns the process, gathers input, drives to decision
A — Approver: makes the final call (ONE person only)
C — Contributors: provide input, expertise, recommendations
I — Informed: notified of the decision after it's made

Rules:
  - Only ONE Approver (avoids deadlock)
  - Driver ≠ Approver (separation of process and authority)
  - Contributors provide input but don't have veto
  - Informed people don't slow down the process
```

### RAPID Framework (Bain)
```
R — Recommend: proposes a course of action
A — Agree: must agree (has veto power — use sparingly)
P — Perform: executes the decision
I — Input: provides information and analysis
D — Decide: makes the final decision

Use RAPID when: multiple teams involved, high-stakes decisions,
                 need clear accountability
```

### Weighted Scoring Matrix
```markdown
## Decision: [What are we deciding?]

### Criteria and Weights
| Criteria | Weight | Option A | Option B | Option C |
|----------|--------|----------|----------|----------|
| Cost | 30% | 8 (2.4) | 5 (1.5) | 7 (2.1) |
| Time to implement | 25% | 6 (1.5) | 9 (2.25) | 7 (1.75) |
| Risk | 20% | 7 (1.4) | 4 (0.8) | 6 (1.2) |
| Scalability | 15% | 9 (1.35) | 6 (0.9) | 8 (1.2) |
| Team expertise | 10% | 5 (0.5) | 8 (0.8) | 7 (0.7) |
| **Total** | **100%** | **7.15** | **6.25** | **6.95** |

Winner: Option A (7.15)
```

### Eisenhower Matrix
```
              Urgent              Not Urgent
         ┌──────────────────┬──────────────────┐
Important│ DO FIRST          │ SCHEDULE          │
         │ Crisis, deadlines │ Strategy, growth  │
         │ Production bugs   │ Tech debt, learning│
         ├──────────────────┼──────────────────┤
Not      │ DELEGATE          │ ELIMINATE         │
Important│ Interruptions     │ Time wasters      │
         │ Most emails       │ Unnecessary mtgs  │
         └──────────────────┴──────────────────┘
```

### Decision Tree with Expected Value
```
                    [Decision]
                   /          \
            Option A          Option B
           /       \         /       \
      Success    Failure  Success   Failure
      (70%)      (30%)    (50%)     (50%)
      +$100K     -$30K    +$200K    -$80K

EV(A) = 0.7 × $100K + 0.3 × (-$30K) = $61K
EV(B) = 0.5 × $200K + 0.5 × (-$80K) = $60K

Decision: Option A (slightly higher expected value, lower variance)
```

### Two-Way vs One-Way Door Decisions
```
Two-Way Door (reversible):
  - Can be undone easily
  - Make quickly, iterate
  - Examples: feature flag, A/B test, tool choice
  → Decide fast, learn from results

One-Way Door (irreversible):
  - Difficult or impossible to reverse
  - Invest time in analysis
  - Examples: architecture choice, vendor contract, team restructure
  → Decide carefully, gather data, get input
```

### Architecture Decision Record (ADR)
```markdown
## ADR-001: [Decision Title]

### Status: Accepted | Proposed | Deprecated | Superseded

### Context
What is the issue? Why do we need to make this decision?

### Decision
What is the change we're making?

### Consequences
- Positive: [benefits]
- Negative: [trade-offs]
- Risks: [what could go wrong]

### Alternatives Considered
1. [Alternative A]: rejected because [reason]
2. [Alternative B]: rejected because [reason]
```

## Przykłady

### Example: Technology selection with weighted scoring
```
Decision: Choose API framework for new service

Criteria (weighted):
  Performance (25%), Developer experience (25%),
  Ecosystem (20%), Learning curve (15%), Community (15%)

Options: Express.js vs Fastify vs Hono

Result: Fastify wins (8.2) over Express (7.1) and Hono (7.8)
Rationale: best performance + mature ecosystem, acceptable learning curve
```

### Example: DACI for cloud migration
```
Driver: Platform Tech Lead (runs the process)
Approver: VP Engineering (final call)
Contributors: Security, Finance, DevOps, Product
Informed: All engineering teams, Customer Success
```

## Anty-wzorce

1. **Decision by committee**: everyone has equal vote → lowest common denominator — use DACI with one Approver
2. **Analysis paralysis**: gathering data forever → never deciding — set decision deadline, use "good enough" threshold
3. **No documentation**: decision rationale lost → re-debated later — write ADRs for significant decisions
4. **Treating all decisions equally**: spending a week on reversible decisions — use two-way/one-way door framework
5. **Ignoring gut feeling**: data is important but intuition from experience matters — consider both
6. **Sunk cost fallacy**: continuing because "we already invested X" — evaluate based on future value only
7. **No criteria before options**: evaluating options without agreed criteria → bias — define criteria first
8. **Consensus required**: waiting for everyone to agree → deadlock — disagree and commit after discussion
