---
name: "Data Storytelling"
version: "1.0.0"
description: "Przekształcanie danych w compelling narratives: insight extraction, visualization, executive communication"
tags:
  - data
  - storytelling
  - visualization
  - communication
  - corporate
---

# Data Storytelling

## Kiedy używać
- Prezentacja wyników analizy stakeholderom
- Executive briefings i board presentations
- Przekonywanie do decyzji na podstawie danych
- Quarterly Business Reviews
- All-hands presentations z danymi
- Funding requests i business cases

## Instrukcje

### Story Arc for Data
1. **Setup**: kontekst — co mierzymy i dlaczego to ważne
2. **Conflict**: problem — co dane pokazują, co jest nie tak
3. **Resolution**: insight — co odkryliśmy, root cause
4. **Action**: rekomendacja — co powinniśmy zrobić
5. **Impact**: projected outcome — co się stanie jeśli działamy (i jeśli nie)

### Piramida Minto (Pyramid Principle)
- Zacznij od konkluzji (answer first)
- Potem supporting arguments (3 max)
- Potem dane i dowody per argument
- Executive reads top → details below
- SCQA framework: Situation → Complication → Question → Answer

### Visualization for Storytelling
- ONE chart = ONE message (nie pakuj wielu insights w jeden wykres)
- Highlight: pogrub/koloruj kluczowy data point
- Annotate: dodaj tekst wyjaśniający na wykresie
- Compare: always show before/after, target vs actual
- Simplify: usuń gridlines, reduce colors, maximize data-ink ratio
- Progressive disclosure: overview → zoom → filter → details-on-demand (Shneiderman)

### Amazon Writing Style for Data
- "We believe..." → "Data shows..." (fact-based)
- Quantify everything: "significant improvement" → "23% reduction in cycle time"
- So-what test: po każdym data point zapytaj "i co z tego?"
- MECE: Mutually Exclusive, Collectively Exhaustive categories
- Tenets: state your principles upfront, reference them in trade-off decisions

### Audience Adaptation
- **C-Suite**: 1 slide, 3 numbers, 1 recommendation, business impact in $
- **VP/Director**: 3-5 slides, trends + root causes, options with trade-offs
- **Manager**: detailed analysis, methodology, confidence levels, next steps
- **Technical**: raw data access, statistical methods, reproducibility, code

### Narrative Techniques
- **Contrast**: before vs after, us vs competitor, plan vs actual
- **Anchoring**: start with a number that sets context ("Last year we processed 1M orders...")
- **Personalization**: "If you're a customer in region X, this means..."
- **Temporal**: show progression over time, not just snapshots
- **Counterfactual**: "Without this change, we would have lost $X"

### Chart Selection Guide
| Message | Chart Type | When |
|---------|-----------|------|
| Comparison | Bar chart | Comparing categories |
| Trend | Line chart | Change over time |
| Composition | Stacked bar / Pie (≤5) | Parts of whole |
| Distribution | Histogram / Box plot | Spread of values |
| Correlation | Scatter plot | Relationship between 2 variables |
| Flow | Sankey / Funnel | Process or conversion |
| Geographic | Map / Choropleth | Location-based data |

## Przykłady
```
BAD: "Sales increased this quarter."

GOOD: "Q1 sales grew 23% YoY to $4.2M, driven primarily by Enterprise segment (+45%)
while SMB remained flat. This suggests our enterprise GTM motion is working —
recommend doubling enterprise AE headcount in Q2."

BAD: "We had some issues with latency."

GOOD: "P99 latency spiked 3x to 1.2s on March 15, affecting 12K customers during
peak hours. Root cause: unindexed query on orders table after schema migration.
Fix deployed March 16 at 09:00 — latency returned to baseline (400ms) within 1 hour.
Action: added latency regression test to CI pipeline to prevent recurrence."
```

### Data Story Template
```markdown
# [Title: Insight in one sentence]

## Context
[1-2 sentences: what we measured and why it matters]

## Finding
[Key insight with specific numbers]
[Supporting chart/table]

## So What?
[Business impact: revenue, customers, efficiency]

## Recommendation
[Specific action with expected outcome]
[Timeline and owner]
```

## Anty-wzorce
- Data dump bez narrative (tabela z 50 kolumnami)
- Burying the lead (konkluzja na końcu zamiast na początku)
- Cherry-picking data (pokazywanie tylko korzystnych metryk)
- Correlation presented as causation
- Brak "so what" — dane bez rekomendacji
- Overcomplicated charts (3D, dual axes, rainbow colors)
- No baseline/benchmark (numbers without context are meaningless)
- Precision theater: "23.847%" when "~24%" is sufficient
- Ignoring uncertainty: presenting estimates as facts without confidence intervals
