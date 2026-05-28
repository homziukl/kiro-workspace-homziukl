---
name: "WBR Narrative Writer"
version: "1.0.0"
description: "Weekly Business Review narrative format, metric commentary, root cause analysis, and action item tracking"
tags:
  - amazon
  - wbr
  - narrative
  - metrics
  - root-cause-analysis
  - weekly-business-review
---

# WBR Narrative Writer

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz narrację do Weekly Business Review (WBR)
- Komentujesz metryki tygodniowe — misses, hits, trends
- Przeprowadzasz root cause analysis (RCA) dla metric misses
- Tworzysz action items z WBR i śledzisz ich realizację
- Przygotowujesz WBR deck z 6-week trailing data
- Analizujesz week-over-week i year-over-year performance

## Instrukcje

### Struktura narracji WBR
1. Executive Summary: 2-3 zdania — co się wydarzyło w tym tygodniu, kluczowe highlights/lowlights
2. Metric Performance: tabela z metrykami — actual vs plan vs prior week vs prior year
3. Misses with Root Cause: każdy miss wymaga 5-Why analysis i corrective action
4. Hits and Bright Spots: co zadziałało, jakie mechanizmy przyniosły rezultat
5. Action Items: owner, due date, status (open/in-progress/closed), link do poprzednich AI
6. Risks and Escalations: nowe ryzyka, eskalacje wymagające decyzji leadership

### Metric Commentary
1. Zawsze podawaj kontekst: "X wzrosło o Y% WoW z powodu Z" — nigdy sam numer
2. Distinguish input vs output metrics: input (controllable) komentuj z action plan
3. 6-week trailing: pokaż trend, nie tylko punkt — jeden tydzień to noise, 6 tygodni to signal
4. YoY comparison: uwzględnij sezonowość, peak/non-peak, one-time events
5. Andon cord: jeśli metryka jest >2 sigma od planu, eskaluj natychmiast
6. Color coding: green (on/above plan), yellow (within tolerance), red (miss)
7. Counter-metrics: przy każdym input metric pokaż counter-metric (np. speed vs quality)

### Root Cause Analysis (5-Why)
1. Problem statement: precyzyjnie zdefiniuj miss — "DPMO wzrosło z 1200 do 1800 WoW"
2. Why 1: bezpośrednia przyczyna — "wzrost defektów na stacji Pack"
3. Why 2: dlaczego bezpośrednia przyczyna — "nowi associates bez pełnego szkolenia"
4. Why 3: dlaczego brak szkolenia — "training capacity nie nadążyła za hiring ramp"
5. Why 4: dlaczego capacity gap — "brak mechanizmu auto-scaling training slots"
6. Why 5: root cause — "brak powiązania hiring plan z training capacity plan"
7. Corrective action: adresuj root cause, nie symptom — "implement auto-scaling training"
8. Preventive action: mechanizm zapobiegający powtórzeniu — "weekly hiring-training sync"

### Action Item Tracking
1. Format: [AI-YYYY-WW-NNN] Owner | Due Date | Status | Description
2. Carry forward: otwarte AI z poprzednich tygodni muszą być widoczne
3. Aging: AI otwarte >2 tygodnie wymagają eskalacji lub re-scoping
4. Closure criteria: AI jest zamknięte gdy metryka wróciła do planu, nie gdy "action taken"
5. Accountability: jeden owner per AI, nie "team" — kto konkretnie jest odpowiedzialny

### Formatting Standards
1. Narracja, nie bullet points — Amazon czyta, nie prezentuje
2. Dane w tabelach, komentarz w prozie — tabela + narracja, nie jedno albo drugie
3. Consistent layout week-over-week — czytelnik wie gdzie szukać informacji
4. Page limit: WBR narrative max 2-3 strony + appendix z danymi
5. Font: 10-11pt, single-spaced, no fancy formatting — treść > forma

## Przykłady

### Metric commentary
```
Contacts Per Order (CPO) missed plan at 4.2 vs 3.8 plan (+10.5% WoW).
Root cause: launch of new product category (Home & Kitchen) drove 35% of
incremental contacts due to incomplete product descriptions. Corrective
action: Product team updating descriptions by EOW (AI-2024-W12-003,
owner: J. Smith). Counter-metric: First Contact Resolution remained
stable at 87%, indicating contact quality is maintained despite volume
increase.
```

### 5-Why example
```
Problem: Units Per Hour (UPH) dropped from 145 to 128 (-11.7% WoW)

Why 1: Increased idle time at Pack stations (avg 4.2 min/hr vs 1.8 plan)
Why 2: Upstream Pick stations creating uneven flow to Pack
Why 3: New pick path algorithm deployed Tuesday without A/B testing
Why 4: Algorithm change bypassed standard deployment process
Why 5: No mechanism requiring A/B test for pick path changes

Root cause: Missing deployment gate for pick algorithm changes
Corrective: Rollback algorithm (done), implement A/B gate (AI-2024-W12-007)
Preventive: Add pick algorithm to Change Management Board review list
```

### Action item format
```
| ID              | Owner    | Due    | Status      | Description                          |
|-----------------|----------|--------|-------------|--------------------------------------|
| AI-2024-W12-003 | J. Smith | 03/29  | In Progress | Update Home & Kitchen descriptions   |
| AI-2024-W12-007 | K. Lee   | 04/05  | Open        | Implement A/B gate for pick algo     |
| AI-2024-W10-001 | M. Chen  | 03/22  | OVERDUE     | Fix scanner firmware on Dock 3       |
```

## Anty-wzorce

1. **Metryki bez kontekstu**: "CPO was 4.2" bez porównania do planu/trendu — fix: always show actual vs plan vs WoW vs YoY
2. **Shallow root cause**: zatrzymanie się na Why 1-2 — fix: minimum 5 Whys, adresuj systemową przyczynę
3. **Action items bez owner**: "team will fix" — fix: jeden konkretny owner z datą
4. **Bullet point WBR**: lista punktów zamiast narracji — fix: pisz pełnymi zdaniami, narratywnie
5. **Brak carry-forward**: zapominanie o otwartych AI z poprzednich tygodni — fix: aging tracker
6. **Vanity metrics**: raportowanie tylko dobrych metryk — fix: misses first, hits second
7. **Brak counter-metrics**: optymalizacja speed bez quality check — fix: zawsze pokaż counter-metric
8. **One-week panic**: reagowanie na single-week miss bez trendu — fix: 6-week trailing perspective
