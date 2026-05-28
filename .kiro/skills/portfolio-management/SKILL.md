---
name: "Portfolio Management"
version: "1.0.0"
description: "Prioritization (WSJF, MoSCoW), resource allocation, portfolio health dashboards, investment categorization, and rebalancing"
tags:
  - portfolio
  - prioritization
  - wsjf
  - moscow
  - resource-allocation
  - investment
  - project-management
---

# Portfolio Management

## Kiedy używać
Aktywuj ten skill gdy:
- Priorytetyzujesz inicjatywy w portfolio (WSJF, MoSCoW, scoring)
- Alokujesz zasoby między projekty i value streams
- Budujesz portfolio health dashboard
- Kategoryzujesz inwestycje (run/grow/transform)
- Rebalancujesz portfolio w odpowiedzi na zmiany strategiczne
- Przygotowujesz portfolio review dla leadership

## Instrukcje

### Prioritization Frameworks
1. WSJF (Weighted Shortest Job First): Cost of Delay / Job Size — SAFe standard
2. MoSCoW: Must have, Should have, Could have, Won't have — good for scope negotiation
3. Value vs Effort matrix: 2×2 grid — Quick Wins (high value, low effort) first
4. Scoring model: weighted criteria (strategic alignment, ROI, risk, urgency) — transparent, repeatable
5. Stack ranking: force-rank all initiatives — no ties allowed, drives hard trade-off conversations
6. ICE: Impact × Confidence × Ease — quick scoring for large backlogs
7. Recalculate quarterly: priorities shift as market, strategy, and resources change

### Resource Allocation
1. Capacity-based: allocate % of total capacity to each initiative — not headcount
2. Dedicated vs shared: dedicated teams deliver faster, shared teams provide flexibility
3. Constraint: total allocation cannot exceed 100% — if adding, must remove something
4. Buffer: reserve 10-15% for unplanned work (production issues, urgent requests)
5. Skill matching: allocate based on required skills, not just availability
6. Rebalancing triggers: strategy change, initiative completion, team changes, market shift

### Portfolio Health Dashboard
1. Metrics: # active initiatives, % on track (green), % at risk (amber), % off track (red)
2. Investment mix: % run (keep lights on) vs % grow (incremental) vs % transform (disruptive)
3. Resource utilization: allocated vs available capacity per team/skill
4. Value delivery: cumulative value delivered vs planned (business outcomes, not features)
5. Pipeline: initiatives in funnel → approved → in progress → completed → benefits realized
6. Aging: initiatives in progress >X months without milestone — flag for review

### Investment Categorization
1. Run the Business (50-70%): maintenance, operations, compliance, keep-the-lights-on
2. Grow the Business (20-30%): incremental improvements, new features, market expansion
3. Transform the Business (10-20%): innovation, new products, disruptive technology
4. Target ratios depend on company maturity and strategy — startups: more transform, enterprises: more run
5. Track actual vs target allocation — drift signals misalignment with strategy
6. Each category has different governance: run = lightweight, transform = stage-gate with checkpoints

### Portfolio Rebalancing
1. Trigger: quarterly review, strategy change, budget adjustment, major initiative completion
2. Process: review current allocation → compare to strategic targets → identify gaps → propose changes
3. Kill decisions: hardest but most important — stop initiatives that no longer align or deliver
4. Sunk cost: ignore past investment when deciding to continue — only future value matters
5. Communication: explain rationale for changes to affected teams — transparency builds trust
6. Transition plan: don't just kill — plan knowledge transfer, team reassignment, stakeholder notification

## Przykłady

### Portfolio health dashboard
```
## Portfolio Health — Q2 2024

Active Initiatives: 12 | Pipeline: 8 | Completed YTD: 5

Status Distribution:
🟢 On Track: 7 (58%)  🟡 At Risk: 3 (25%)  🔴 Off Track: 2 (17%)

Investment Mix (target vs actual):
| Category   | Target | Actual | Gap    |
|-----------|--------|--------|--------|
| Run        | 55%    | 62%    | +7% ⚠️ |
| Grow       | 30%    | 28%    | -2%    |
| Transform  | 15%    | 10%    | -5% ⚠️ |

Action: Rebalance — reduce Run allocation by completing legacy migration,
redirect capacity to Transform initiatives (AI integration, new platform).
```

### MoSCoW prioritization
```
## Release 3.0 Scope — MoSCoW

Must Have (non-negotiable for release):
- User authentication with SSO
- Core API endpoints (CRUD)
- Data migration from v2

Should Have (important, but release viable without):
- Advanced search with filters
- Email notifications
- Admin dashboard

Could Have (nice to have, if time permits):
- Dark mode
- Export to PDF
- Bulk operations

Won't Have (explicitly out of scope for this release):
- Mobile app
- Multi-language support
- AI recommendations
```

## Anty-wzorce

1. **Everything is priority 1**: no real prioritization — fix: force stack-rank, no ties
2. **Pet projects**: initiatives kept alive due to sponsor attachment, not value — fix: data-driven review, kill criteria
3. **100% allocation**: no buffer for unplanned work — fix: reserve 10-15% capacity
4. **Run creep**: run-the-business consuming all capacity — fix: ring-fence grow/transform budget
5. **No kill decisions**: portfolio only grows, never shrinks — fix: quarterly review with explicit stop/continue decisions
6. **Spreadsheet portfolio**: tracking in disconnected spreadsheets — fix: single source of truth dashboard
7. **Ignoring dependencies**: initiatives planned independently — fix: dependency mapping across portfolio
8. **Benefits not tracked**: initiatives completed but outcomes never measured — fix: benefits realization tracking
