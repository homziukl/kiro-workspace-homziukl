---
name: "Kaizen"
version: "1.0.0"
description: "Continuous improvement methodology based on Japanese Kaizen philosophy and Lean"
tags:
  - improvement
  - methodology
  - lean
  - process
---

# Kaizen — Continuous Improvement

## Kiedy używać
- Optymalizacja procesów development workflow
- Identyfikacja i eliminacja waste (muda)
- Retrospektywy po sprintach/projektach
- Systematyczne ulepszanie jakości kodu

## Instrukcje
### PDCA Cycle (Plan-Do-Check-Act)
1. Plan: zidentyfikuj problem, przeanalizuj root cause, zaplanuj improvement
2. Do: implementuj zmianę w małej skali (pilot)
3. Check: zmierz wyniki, porównaj z baseline
4. Act: jeśli improvement działa → standaryzuj; jeśli nie → wróć do Plan

### 7 Wastes (Muda) w Software Development
1. Partially done work — niedokończone features, stale branches
2. Extra features — YAGNI, over-engineering
3. Relearning — brak dokumentacji, knowledge silos
4. Handoffs — zbyt wiele przekazań między zespołami
5. Delays — czekanie na review, approval, deployment
6. Task switching — zbyt wiele równoległych zadań
7. Defects — bugi, rework, technical debt

## Przykłady
Problem: "Code review trwa 3 dni"
→ Root cause: reviewer ma za dużo PR do review
→ Improvement: max 2 PR per reviewer per day, smaller PRs
→ Measure: average review time before/after

## Anty-wzorce
- Duże zmiany naraz (kaizen = małe, ciągłe ulepszenia)
- Brak mierzenia efektów
- Improvement bez root cause analysis
