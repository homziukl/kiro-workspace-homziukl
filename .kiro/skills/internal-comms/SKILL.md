---
name: "Internal Comms"
version: "1.0.0"
description: "Komunikacja wewnętrzna: 3P updates, newslettery, FAQ, status reports"
tags:
  - communication
  - internal
  - writing
  - management
---

# Internal Comms

## Kiedy używać
- Pisanie status updates (weekly, monthly, quarterly)
- Tworzenie wewnętrznych newsletterów
- Przygotowanie FAQ dla zespołu
- Komunikacja zmian (reorg, nowe procesy, tooling)
- Pisanie postmortem / incident reports

## Instrukcje
1. Określ audience: cały zespół, management, engineering, cross-functional
2. Wybierz format:
   - **3P Update** (Progress / Plans / Problems) — weekly standup
   - **Newsletter** — monthly highlights, wins, learnings
   - **FAQ** — odpowiedzi na powtarzające się pytania
   - **Status Report** — project health, milestones, risks
   - **Announcement** — zmiana, decyzja, nowy proces
   - **Postmortem** — co się stało, dlaczego, jak zapobiec
3. Pisz jasno i zwięźle:
   - Lead z najważniejszą informacją (inverted pyramid)
   - Bullet points > paragrafy
   - Konkretne daty i liczby > "soon" i "some"
   - Action items z assigned owners
4. Tone: profesjonalny ale ludzki, bez corporate speak

### 3P Update Template
```markdown
## Weekly Update — [Team] — [Date]

### ✅ Progress (co zrobiliśmy)
- [Achievement 1] — impact: [metric]
- [Achievement 2]

### 📋 Plans (co planujemy)
- [Plan 1] — owner: [person] — ETA: [date]
- [Plan 2]

### ⚠️ Problems (co nas blokuje)
- [Blocker 1] — need: [what help is needed]
- [Risk 1] — mitigation: [plan]
```

### Postmortem Template
```markdown
## Incident Postmortem — [Title] — [Date]
- **Severity:** P1/P2/P3
- **Duration:** [start] → [end] ([total time])
- **Impact:** [who was affected, how]
- **Root cause:** [technical explanation]
- **Timeline:** [chronological events]
- **Action items:**
  - [ ] [Fix] — owner: [person] — deadline: [date]
```

## Przykłady
```
## Weekly Update — Platform Team — 2024-01-15

### ✅ Progress
- Deployed new caching layer — 40% reduction in API latency
- Completed security audit — 0 critical findings

### 📋 Plans
- Migration to PostgreSQL 16 — owner: @alice — ETA: Jan 22
- Load testing for Q1 launch — owner: @bob — ETA: Jan 19

### ⚠️ Problems
- CI pipeline flaky — 15% failure rate — need DevOps help
- Dependency on Auth team for SSO integration — blocked since Jan 10
```

## Anty-wzorce
- Corporate speak: "synergize", "leverage", "circle back" — mów po ludzku
- Wall of text bez formatowania — nikt nie przeczyta
- Brak action items — update bez next steps jest bezużyteczny
- Ukrywanie problemów — transparentność buduje zaufanie
- Wysyłanie update w piątek o 17:00 — nikt nie przeczyta do poniedziałku
