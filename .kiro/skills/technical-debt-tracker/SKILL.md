---
name: "Technical Debt Tracker"
version: "1.0.0"
description: "Debt identification, prioritization (cost of delay), payoff planning, debt dashboard"
tags:
  - technical-debt
  - code-quality
  - prioritization
  - cost-of-delay
  - refactoring
  - debt-dashboard
---

# Technical Debt Tracker

## Kiedy używać
Aktywuj ten skill gdy:
- Identyfikacja i katalogowanie technical debt w codebase
- Priorytetyzacja debt items (cost of delay, impact, effort)
- Planowanie debt payoff (sprint allocation, dedicated sprints)
- Tworzenie debt dashboard i raportowanie do stakeholders
- Komenda `#tech-debt` aktywuje codebase scan workflow

## Instrukcje

### Technical Debt Categories
| Category | Examples | Detection |
|----------|---------|-----------|
| Code debt | Duplicated code, long methods, deep nesting | Linter, SonarQube |
| Architecture debt | Monolith, tight coupling, missing abstractions | Manual review |
| Test debt | Low coverage, flaky tests, missing integration tests | Coverage reports |
| Dependency debt | Outdated packages, deprecated APIs, EOL frameworks | `npm audit`, Dependabot |
| Documentation debt | Missing docs, outdated README, no API docs | Manual review |
| Infrastructure debt | Manual deployments, no IaC, missing monitoring | Ops review |

### Debt Identification Scan
```markdown
## Technical Debt Scan — [Project] — [Date]

### Automated Signals
- [ ] Linter warnings: [count]
- [ ] Type errors (strict mode): [count]
- [ ] Test coverage: [%] (target: 80%)
- [ ] Outdated dependencies: [count major behind]
- [ ] TODO/FIXME/HACK comments: [count]
- [ ] Cyclomatic complexity > 10: [count functions]
- [ ] Files > 500 lines: [count]
- [ ] Duplicated code blocks: [count]

### Manual Assessment
- [ ] Architecture: coupling, cohesion, boundaries
- [ ] Performance: known bottlenecks, missing caching
- [ ] Security: known vulnerabilities, missing auth checks
- [ ] Observability: missing logging, monitoring gaps
```

### Prioritization Framework (Cost of Delay)
```
Priority Score = (Impact × Frequency) / Effort

Impact (1-5):
  5 = Blocks new features or causes outages
  3 = Slows development significantly
  1 = Minor inconvenience

Frequency (1-5):
  5 = Encountered daily by multiple developers
  3 = Encountered weekly
  1 = Rarely encountered

Effort (1-5):
  1 = Hours (quick fix)
  3 = Days (moderate refactor)
  5 = Weeks (major rewrite)
```

### Debt Register Template
```markdown
| ID | Description | Category | Impact | Freq | Effort | Score | Owner | Status |
|----|-------------|----------|--------|------|--------|-------|-------|--------|
| TD-001 | Auth module has no tests | Test | 4 | 3 | 2 | 6.0 | Alice | Open |
| TD-002 | React class components (legacy) | Code | 2 | 5 | 4 | 2.5 | Bob | In Progress |
| TD-003 | No DB connection pooling | Infra | 5 | 4 | 2 | 10.0 | Carol | Open |
```

### Payoff Strategies
```
1. BOY SCOUT RULE: leave code better than you found it
   - Fix small debt items while working on features
   - No dedicated time needed, continuous improvement

2. DEBT SPRINT: dedicate 1 sprint per quarter to debt
   - Focus on highest-priority items
   - Visible commitment to quality

3. 20% ALLOCATION: reserve 20% of each sprint for debt
   - Sustainable pace, predictable progress
   - 1 day per week or 2 story points per sprint

4. TECH DEBT BUDGET: allocate specific budget per quarter
   - Track ROI: time saved, incidents prevented
   - Report to stakeholders with metrics
```

### Stakeholder Communication
```markdown
## Tech Debt Report — Q1 2024

### Summary
- Total debt items: 45 (↓ from 52 in Q4)
- Critical items: 3 (↓ from 7)
- Items resolved this quarter: 12
- Estimated developer time saved: 40 hours/month

### Top 3 Risks
1. [TD-003] No DB pooling → risk of outage under load
2. [TD-015] Outdated auth library → known CVE
3. [TD-022] No CI/CD for mobile → manual deploy errors

### Investment Ask
- 20% sprint allocation (continuing)
- 1 dedicated debt sprint in Q2 for TD-003
```

## Przykłady

### Example: Quick debt scan commands
```bash
# JavaScript/TypeScript
npx eslint . --format json | jq '.[] | .errorCount + .warningCount'
npx depcheck                    # unused dependencies
npm audit                       # security vulnerabilities
npx madge --circular src/       # circular dependencies

# Python
ruff check . --statistics       # lint issues by type
pip-audit                       # security vulnerabilities
radon cc src/ -a -nc            # cyclomatic complexity
vulture src/                    # dead code detection
```

## Anty-wzorce

1. **Ignoring debt**: "we'll fix it later" → later never comes — track and prioritize systematically
2. **Rewriting instead of refactoring**: big rewrites are risky — incremental improvement is safer
3. **No tracking**: debt exists only in developers' heads — maintain a visible debt register
4. **All debt is equal**: treating TODO comments same as security vulnerabilities — prioritize by impact
5. **Debt as punishment**: "you created it, you fix it" — debt is a team responsibility, not blame
6. **No stakeholder visibility**: leadership doesn't know about debt → no time allocated — report quarterly
7. **Perfectionism**: trying to eliminate all debt → never shipping features — balance debt payoff with delivery
8. **No ROI measurement**: can't justify debt work → budget cut — track time saved, incidents prevented
