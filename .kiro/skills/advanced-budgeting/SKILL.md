---
name: "Advanced Budgeting"
version: "1.0.0"
description: "ZBB, rolling forecasts, variance analysis, headcount planning models, budget defense"
tags:
  - budgeting
  - zbb
  - zero-based-budgeting
  - rolling-forecast
  - variance-analysis
  - budget-defense
  - financial-planning
---

# Advanced Budgeting

## Kiedy używać
Aktywuj ten skill gdy:
- Tworzysz budżet roczny lub projektowy (OP1/OP2)
- Stosujesz Zero-Based Budgeting (ZBB) zamiast incremental
- Prowadzisz rolling forecast (aktualizacja co miesiąc/kwartał)
- Analizujesz variance (actual vs plan) i przygotowujesz wyjaśnienia
- Modelujesz headcount planning z fully loaded costs
- Przygotowujesz budget defense dla leadership (`#budget`)

## Instrukcje

### Budgeting Approaches
```
┌──────────────────────────────────────────────┐
│         Budgeting Methods                    │
│                                              │
│  Incremental: last year + X% adjustment      │
│  Zero-Based (ZBB): justify every dollar      │
│  Activity-Based: cost per activity/output    │
│  Rolling Forecast: continuous 12-month view  │
│  Top-Down: leadership sets targets           │
│  Bottom-Up: teams build up estimates         │
│  Hybrid: top-down targets + bottom-up detail │
└──────────────────────────────────────────────┘
```

### Zero-Based Budgeting (ZBB)
Every expense must be justified from zero each period:
1. **Identify decision units**: each team/function is a decision unit
2. **Build decision packages**: for each activity, document purpose, cost, benefit
3. **Rank packages**: prioritize by business impact (must-have → nice-to-have)
4. **Allocate budget**: fund from top of ranking until budget exhausted
5. **Cut from bottom**: lowest-ranked packages are first to cut

```markdown
## ZBB Decision Package Template
| Package | Activity | Annual Cost | Business Impact | Priority | Fund? |
|---------|----------|------------|----------------|----------|-------|
| DP-01 | Production infrastructure | $480K | Core service delivery | Must-have | ✅ |
| DP-02 | Security tooling | $120K | Compliance requirement | Must-have | ✅ |
| DP-03 | Developer productivity tools | $60K | 15% faster delivery | High | ✅ |
| DP-04 | Conference attendance | $30K | Recruitment + learning | Medium | ⚠️ |
| DP-05 | Office renovation | $80K | Employee satisfaction | Low | ❌ |
```

### Rolling Forecast

Update forecast monthly, always looking 12 months ahead:
```
Month:  Jan  Feb  Mar  Apr  May  Jun  Jul  Aug  Sep  Oct  Nov  Dec
Plan:   100  105  110  115  120  125  130  135  140  145  150  155
Actual: 98   108  —    —    —    —    —    —    —    —    —    —
Fcst:   98   108  112  118  122  128  132  138  142  148  152  158
Var:    -2   +3   +2   +3   +2   +3   +2   +3   +2   +3   +2   +3
```

Benefits over static annual budget:
- Adapts to changing business conditions
- Reduces "use it or lose it" year-end spending
- Better resource allocation decisions
- More accurate financial projections

### Variance Analysis
```markdown
## Monthly Variance Report — [Month/Year]
| Category | Plan | Actual | Variance | Var % | Explanation |
|----------|------|--------|----------|-------|-------------|
| Headcount (FTE) | 45 | 43 | -2 | -4.4% | 2 open reqs, hiring delayed |
| Compensation | $650K | $620K | -$30K | -4.6% | Reflects open headcount |
| Infrastructure | $120K | $145K | +$25K | +20.8% | Unplanned scaling for launch |
| Software licenses | $40K | $38K | -$2K | -5.0% | On track |
| Travel | $15K | $22K | +$7K | +46.7% | Unplanned customer visits |
| **Total** | **$825K** | **$825K** | **$0** | **0%** | Net neutral |
```

Variance thresholds:
- < 5%: no action needed (normal fluctuation)
- 5-10%: explain in monthly review
- 10-20%: corrective action plan required
- > 20%: escalate to leadership, reforecast

### Headcount Planning Model
```
Fully Loaded Cost per Employee:
  Base salary:                    $150,000
  + Benefits (health, 401k):      $30,000 (20% of base)
  + Payroll taxes:                 $12,000 (8% of base)
  + Equipment/tools:                $5,000
  + Office/facilities:              $8,000
  + Training/development:           $3,000
  + Recruiting cost (amortized):    $7,000
  = Fully loaded annual cost:     $215,000

Headcount ramp model:
  Month 1-2: Recruiting (cost: recruiter time)
  Month 3: Start date (prorated salary)
  Month 4-6: Ramp-up (50% productivity)
  Month 7+: Full productivity
  Effective Year 1 cost: ~75% of fully loaded annual
```

### Budget Defense
Preparing to defend your budget in leadership review:
1. **Know your numbers**: every line item, why it exists, what happens without it
2. **Connect to strategy**: every spend ties to a strategic pillar or goal
3. **Show ROI**: for discretionary spend, quantify the return
4. **Prepare scenarios**: -10%, -20%, -30% cut scenarios with impact
5. **Prioritize**: rank all spend items, know what you'd cut first and last
6. **Benchmark**: compare your spend to industry/peer benchmarks

## Przykłady

### Example: Annual budget summary
```
| Category | FY24 Actual | FY25 Plan | YoY Change | % of Total |
|----------|-----------|----------|-----------|-----------|
| Compensation | $7.2M | $8.4M | +16.7% | 68% |
| Infrastructure | $1.8M | $2.1M | +16.7% | 17% |
| Software/Tools | $480K | $520K | +8.3% | 4% |
| Travel/Events | $180K | $200K | +11.1% | 2% |
| Training | $120K | $150K | +25.0% | 1% |
| Contingency | $500K | $600K | +20.0% | 5% |
| Other | $220K | $230K | +4.5% | 2% |
| **Total** | **$10.5M** | **$12.2M** | **+16.2%** | **100%** |
```

## Anty-wzorce

1. **Incremental only**: "last year + 5%" without questioning base — fix: ZBB at least every 2-3 years
2. **Use it or lose it**: spending remaining budget in Q4 to protect next year — fix: rolling forecast, reward savings
3. **No variance explanation**: actuals differ from plan with no analysis — fix: monthly variance review with thresholds
4. **Headcount without loaded cost**: budgeting salary only — fix: always use fully loaded cost (1.3-1.5x salary)
5. **Static annual budget**: set in January, never updated — fix: rolling forecast updated monthly
6. **No cut scenarios**: unable to answer "what if we cut 20%?" — fix: prepare prioritized cut list
7. **Budget as ceiling**: treating budget as spending target — fix: budget is authorization, not obligation
8. **Missing contingency**: no buffer for unplanned needs — fix: 5-10% contingency reserve
