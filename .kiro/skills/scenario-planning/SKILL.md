---
name: "Scenario Planning"
version: "1.0.0"
description: "Future scenarios, impact assessment, contingency planning, strategic options"
tags:
  - scenario-planning
  - strategic-planning
  - contingency
  - futures-thinking
  - risk-assessment
---

# Scenario Planning

## Kiedy używać
Aktywuj ten skill gdy:
- Planowanie strategiczne z uwzględnieniem niepewności
- Tworzenie scenariuszy przyszłości (best/worst/most likely)
- Impact assessment dla decyzji strategicznych
- Contingency planning (co jeśli X się wydarzy?)
- Evaluacja strategic options pod różne scenariusze

## Instrukcje

### Scenario Planning Process
```
1. IDENTIFY key uncertainties (what could change?)
2. SELECT two most impactful uncertainties
3. BUILD 2x2 matrix (4 scenarios)
4. DEVELOP narrative for each scenario
5. ASSESS impact on your strategy
6. DEFINE actions for each scenario
7. IDENTIFY no-regret moves (good in all scenarios)
```

### 2x2 Scenario Matrix
```
                    Uncertainty A: High
                         │
         Scenario 2      │      Scenario 1
         "Storm"         │      "Boom"
         (A high, B low) │      (A high, B high)
                         │
Uncertainty ─────────────┼──────────────── Uncertainty
B: Low                   │                 B: High
                         │
         Scenario 3      │      Scenario 4
         "Stagnation"    │      "Disruption"
         (A low, B low)  │      (A low, B high)
                         │
                    Uncertainty A: Low
```

### Scenario Development Template
```markdown
## Scenario: [Name] — [One-line description]

### Key Assumptions
- Uncertainty A: [high/low] — because [reasoning]
- Uncertainty B: [high/low] — because [reasoning]

### Narrative (2-3 paragraphs)
What does the world look like in this scenario?
What events led to this state?
How does it affect our industry/customers/team?

### Impact on Our Strategy
| Strategic Element | Impact | Severity |
|-------------------|--------|----------|
| Revenue model | [description] | High/Med/Low |
| Customer base | [description] | High/Med/Low |
| Technology stack | [description] | High/Med/Low |
| Team/hiring | [description] | High/Med/Low |

### Recommended Actions
- If early signals appear: [action]
- Hedging strategy: [action]
- Opportunity to exploit: [action]

### Early Warning Signals
- [Signal 1]: [what to monitor, threshold]
- [Signal 2]: [what to monitor, threshold]
```

### Strategic Options Analysis
```markdown
## Option: [Name]

### Description
[What is this option?]

### Performance Under Scenarios
| Scenario | Outcome | Confidence |
|----------|---------|-----------|
| Boom | Excellent — captures growth | High |
| Storm | Moderate — survives but doesn't thrive | Medium |
| Stagnation | Poor — over-invested | Low |
| Disruption | Good — positioned for change | Medium |

### Robustness Score: [X/4 scenarios favorable]
```

### No-Regret Moves
```
Actions that are beneficial regardless of which scenario unfolds:

1. Build organizational agility (fast decision-making, small teams)
2. Invest in customer relationships (loyalty survives any scenario)
3. Reduce fixed costs (flexibility to scale up or down)
4. Build data capabilities (valuable in every future)
5. Develop talent (people adapt to any scenario)
```

### Contingency Planning
```markdown
## Contingency Plan — [Trigger Event]

### Trigger
- What event or threshold activates this plan?
- How will we detect it? (monitoring, signals)

### Immediate Actions (0-48 hours)
1. [Action] — Owner: [name]
2. [Action] — Owner: [name]

### Short-term Response (1-4 weeks)
1. [Action] — Owner: [name]
2. [Action] — Owner: [name]

### Communication Plan
- Internal: [who, what, when]
- External: [who, what, when]
- Stakeholders: [who, what, when]
```

## Przykłady

### Example: Tech startup scenario planning
```
Uncertainty A: AI regulation (strict vs permissive)
Uncertainty B: Enterprise AI adoption (fast vs slow)

Scenario 1 "AI Gold Rush": permissive regulation + fast adoption
  → Invest heavily in AI features, hire ML engineers, first-mover advantage

Scenario 2 "Regulated Innovation": strict regulation + fast adoption
  → Focus on compliance-first AI, become trusted provider

Scenario 3 "AI Winter": strict regulation + slow adoption
  → Diversify beyond AI, focus on core product value

Scenario 4 "Grassroots AI": permissive regulation + slow adoption
  → Build developer tools, educate market, long-term positioning

No-regret moves: build modular architecture, invest in data quality, hire adaptable talent
```

## Anty-wzorce

1. **Single-point forecasting**: predicting one future → surprised when wrong — explore multiple scenarios
2. **Too many scenarios**: 8+ scenarios are unmanageable — stick to 3-4 (2x2 matrix)
3. **Ignoring uncomfortable scenarios**: only planning for best case — worst case planning is most valuable
4. **No early warning signals**: scenarios without monitoring triggers — define what to watch for
5. **Analysis paralysis**: endless scenario refinement without action — identify no-regret moves and act
6. **Static scenarios**: creating once and never updating — review quarterly, update with new information
7. **No contingency plans**: scenarios without response plans — each scenario needs actionable responses
8. **Confusing scenarios with predictions**: scenarios are possibilities, not forecasts — explore, don't predict
