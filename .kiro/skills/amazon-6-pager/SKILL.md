---
name: "Amazon 6-Pager"
version: "1.0.0"
description: "6-page narrative memo format, appendix structure, data-driven argumentation, and tenets"
tags:
  - amazon
  - 6-pager
  - narrative-memo
  - tenets
  - data-driven
  - decision-making
---

# Amazon 6-Pager

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz 6-page narrative memo do decision review
- Przygotowujesz dokument wymagający silent reading i dyskusji
- Definiujesz tenets (zasady przewodnie) dla programu lub organizacji
- Budujesz data-driven argumentation dla strategic proposal
- Potrzebujesz structured format do complex decision-making

## Instrukcje

### Struktura 6-Pagera
1. Introduction (0.5 strony): kontekst, cel dokumentu, co prosisz o decyzję
2. Tenets (0.5 strony): zasady przewodnie — explicit trade-offs, nie truizmy
3. Background (1 strona): historia problemu, co próbowaliśmy, dlaczego teraz
4. Current State (1 strona): dane, metryki, customer impact — stan obecny
5. Proposal (1.5 strony): co proponujesz, jak to działa, dlaczego to rozwiązanie
6. Alternatives Considered (0.5 strony): co jeszcze rozważaliśmy i dlaczego odrzuciliśmy
7. Risks and Mitigations (0.5 strony): co może pójść nie tak i jak się zabezpieczamy
8. Ask (0.5 strony): konkretnie czego potrzebujesz — resources, approval, timeline

### Tenets — Zasady Przewodnie
1. Tenet to explicit trade-off: "We prioritize X over Y" — nie "We value quality"
2. Tenet musi być kontrowersyjny: jeśli nikt się nie sprzeciwi, to nie jest tenet
3. 3-5 tenets max: więcej = brak priorytetyzacji
4. Ordered by priority: gdy tenets konfliktują, wyższy wygrywa
5. Testable: tenet musi pomagać w podejmowaniu konkretnych decyzji
6. Przykład dobrego: "We optimize for picker safety over pick rate"
7. Przykład złego: "We believe in operational excellence" — truizm, nie tenet

### Data-Driven Argumentation
1. Every claim needs data: "Customer satisfaction dropped" → "CSAT dropped from 4.2 to 3.7 (-12%) in Q3"
2. Show trends, not snapshots: 6-week, 13-week, YoY — kontekst temporalny
3. Causal, not correlational: wyjaśnij mechanizm, nie tylko korelację
4. Counter-arguments: proactively address "but what about..." z danymi
5. Sensitivity analysis: "Even in worst case scenario, ROI is 1.3x"
6. Source your data: "[Source: Q3 CSAT survey, n=12,400, response rate 34%]"
7. Visualize complex data: tabele i wykresy w appendix, wnioski w narracji

### Appendix
1. Appendix nie liczy się do 6 stron — tu umieść szczegółowe dane
2. Detailed financial model: P&L, NPV, sensitivity tables
3. Technical architecture: diagramy, system design, integration points
4. Customer research: survey results, interview quotes, usage data
5. Competitive analysis: feature comparison, pricing, market share
6. Timeline and milestones: Gantt chart, dependencies, critical path
7. Reference appendix items in main text: "See Appendix B for detailed financials"

### Writing Quality
1. Narrative prose: pełne zdania, akapity — nie bullet points
2. Active voice: "We propose" nie "It is proposed"
3. Specific language: "15 SDEs for 6 months" nie "significant engineering investment"
4. Reader-friendly: topic sentence per paragraph, logical flow
5. Silent reading: dokument musi być zrozumiały bez prezentacji
6. 11pt font, single-spaced, 1-inch margins — standard Amazon format
7. No appendix gaming: nie przenoś kluczowych argumentów do appendix

## Przykłady

### Tenet examples
```
Tenets (in priority order):
1. Associate safety over throughput: We will never optimize pick rate
   at the expense of associate safety metrics (TRIR, DART).
2. Automation augments, not replaces: We invest in tools that make
   associates more effective, not in replacing associates with robots.
3. Data-informed over data-driven: We use data to inform decisions
   but maintain space for judgment when data is incomplete.
4. Reversible speed over irreversible caution: For two-way door
   decisions, we bias toward action and learning.
```

### Introduction example
```
This document proposes investing $4.2M over 18 months to build an
automated inventory placement system (AutoShelf) for our North America
fulfillment network. We are asking for approval to staff a team of
8 engineers and begin Phase 1 development in Q2 2024.

The core problem: FC operations managers spend an average of 4.3 hours
per day on manual inventory slotting decisions. This manual process
results in suboptimal product placement, contributing to 23% longer
pick paths than our models suggest is achievable.
```

## Anty-wzorce

1. **Bullet point memo**: lista punktów zamiast narracji — fix: pisz pełnymi zdaniami i akapitami
2. **Truism tenets**: "We value customers" — fix: tenets muszą być trade-offs z explicit "over"
3. **Data-free claims**: "significant improvement expected" — fix: quantify everything
4. **Missing alternatives**: tylko jedna opcja — fix: pokaż 2-3 alternatywy i dlaczego ta jest lepsza
5. **Appendix gaming**: kluczowe argumenty ukryte w appendix — fix: 6 stron musi stać samodzielnie
6. **No clear ask**: dokument bez konkretnej prośby — fix: explicit ask na końcu
7. **Presentation deck disguised**: slajdy wklejone w dokument — fix: narrative prose
8. **Ignoring risks**: "no significant risks" — fix: każdy projekt ma ryzyka, bądź uczciwy
