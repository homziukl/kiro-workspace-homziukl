---
name: "KPI Design"
version: "1.0.0"
description: "Input vs output metrics, leading vs lagging, metric trees, counter-metrics, metric definition templates, metric hygiene"
tags:
  - kpi
  - metrics
  - input-output
  - leading-lagging
  - metric-tree
  - counter-metrics
  - okr
---

# KPI Design

## Kiedy używać
Aktywuj ten skill gdy:
- Definiujesz KPI dla zespołu, produktu lub organizacji
- Budujesz metric tree (drzewo metryk) łączące input z output
- Projektujesz counter-metrics (metryki zabezpieczające)
- Rozróżniasz leading vs lagging indicators
- Tworzysz metric definition template (nazwa, formuła, źródło, owner)
- Przeprowadzasz metric hygiene review (`#kpi-define`)

## Instrukcje

### KPI Design Framework
```
┌──────────────────────────────────────────────┐
│          Metric Hierarchy                    │
│                                              │
│  North Star Metric (1 company-level)         │
│    ↓                                         │
│  Output Metrics (results, lagging)           │
│    ↓                                         │
│  Input Metrics (actions, leading)            │
│    ↓                                         │
│  Counter-Metrics (guardrails)                │
│                                              │
│  Every output has inputs that drive it       │
│  Every metric has a counter-metric           │
└──────────────────────────────────────────────┘
```

### Input vs Output Metrics

| Type | Description | Example | Controllable? |
|------|------------|---------|--------------|
| Input (leading) | Actions you take | Deploys per week, interviews conducted | Yes — directly |
| Output (lagging) | Results you get | Revenue, NPS, retention rate | No — indirectly |

Why both matter:
- **Output only**: you see results too late to course-correct
- **Input only**: you're busy but may not drive outcomes
- **Both**: inputs predict outputs, you can adjust in real-time

### Metric Tree
```
Revenue (output)
├── New Customer Revenue
│   ├── Leads generated (input)
│   ├── Conversion rate (input)
│   └── Average deal size (input)
├── Existing Customer Revenue
│   ├── Retention rate (input)
│   ├── Upsell rate (input)
│   └── Usage growth (input)
└── Counter-metrics
    ├── Customer acquisition cost (guardrail)
    ├── Churn rate (guardrail)
    └── Support ticket volume (guardrail)
```

### Counter-Metrics
Every metric can be gamed. Counter-metrics prevent perverse incentives:

| Primary Metric | Risk if Gamed | Counter-Metric |
|---------------|--------------|----------------|
| Deployment frequency | Ship broken code | Change failure rate |
| Lines of code | Bloated code | Defect density |
| Tickets closed | Close without solving | Reopen rate, CSAT |
| Revenue | Unsustainable discounts | Margin, CAC payback |
| Velocity (story points) | Point inflation | Customer outcomes, quality |
| Hiring speed | Bad hires | 90-day retention, performance |

### Metric Definition Template
```markdown
## Metric: [Metric Name]
- **Owner**: [Name, role]
- **Type**: Input / Output
- **Formula**: [exact calculation]
- **Data source**: [system, table, API]
- **Frequency**: Daily / Weekly / Monthly
- **Target**: [specific number]
- **Threshold**: Green > X, Yellow X-Y, Red < Y
- **Counter-metric**: [what prevents gaming]
- **Review forum**: [WBR, MBR, team standup]
- **History**: [when introduced, why, any changes]
```

### Leading vs Lagging Indicators
```
Leading (predictive):              Lagging (historical):
- Pipeline value                   - Revenue
- Feature adoption rate            - Market share
- Employee engagement score        - Attrition rate
- Code review turnaround           - Defect escape rate
- Training completion              - Skill assessment scores

Rule: measure leading indicators weekly, lagging monthly/quarterly
Leading indicators give you TIME to react before lagging indicators move
```

### Metric Hygiene
Annual review checklist:
1. **Still relevant?** Does this metric still connect to strategy?
2. **Being gamed?** Are people optimizing the metric without improving outcomes?
3. **Actionable?** Can teams actually influence this metric?
4. **Understood?** Does everyone know the formula and data source?
5. **Accurate?** Is the data source reliable and consistent?
6. **Right frequency?** Are we measuring at the right cadence?
7. **Counter-metric healthy?** Is the guardrail metric still in range?
8. **Retire?** Should this metric be sunset? (max 5-7 KPIs per team)

## Przykłady

### Example: SaaS metric tree
```
North Star: Monthly Active Users (MAU)
├── Acquisition: New signups/month (input) → counter: CAC
├── Activation: % completing onboarding (input) → counter: support tickets
├── Retention: 30-day retention rate (output) → counter: feature usage breadth
├── Revenue: MRR growth (output) → counter: churn rate
└── Referral: Viral coefficient (output) → counter: NPS
```

### Example: Engineering team KPIs
```
| KPI | Type | Target | Counter-Metric | Frequency |
|-----|------|--------|---------------|-----------|
| Deployment frequency | Input | 5/week | Change failure rate < 5% | Weekly |
| Lead time for changes | Input | < 2 days | — | Weekly |
| MTTR | Input | < 1 hour | Incident count | Weekly |
| Sprint goal completion | Output | > 80% | Quality (bug escape rate) | Bi-weekly |
| Customer-reported bugs | Output | < 5/month | Feature velocity | Monthly |
```

## Anty-wzorce

1. **Vanity metrics**: measuring page views instead of conversions — fix: focus on actionable metrics
2. **Too many KPIs**: 20+ metrics per team = no focus — fix: max 5-7 KPIs, ruthlessly prioritize
3. **No counter-metrics**: optimizing one metric at expense of others — fix: pair every KPI with a guardrail
4. **Output only**: measuring revenue without tracking inputs — fix: build metric tree, measure leading indicators
5. **Metric without owner**: no one responsible for improving it — fix: every metric has a named owner
6. **Undefined formula**: "customer satisfaction" without precise calculation — fix: metric definition template
7. **Gaming tolerated**: teams hitting numbers without real improvement — fix: counter-metrics + qualitative review
8. **Set and forget**: KPIs defined once, never reviewed — fix: annual metric hygiene review
