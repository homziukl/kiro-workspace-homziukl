---
inclusion: manual
description: "Aktualne liczniki komponentów ekosystemu i coverage gaps per domena"
---

# Ecosystem Stats — Liczniki i Coverage Gaps

## Aktywacja
Agent ładuje ten plik aby znać aktualne statystyki ekosystemu.

## Aktualne liczniki (stan po ecosystem-expansion)

| Komponent | Liczba |
|-----------|--------|
| Agenty | 26 |
| Skills | ~275 |
| Hooks | 21 |
| Steering files | ~137 |
| — always | 8 |
| — auto | ~19 |
| — manual (komendy #) | ~110 |
| Personas | 11 |
| Knowledge templates | 7 |
| Knowledge checklists | 6 |
| Knowledge references | 7 |

## Pokrycie per domena

| Domena | Agenty | Skills | Steering | Status |
|--------|--------|--------|----------|--------|
| Programming (core) | 5 | ~25 | ~15 | ✅ Pełne |
| Python | 1 | 6 | 3 | ✅ Pełne |
| Go | 2 | 2 | 4 | ✅ Pełne |
| Rust | 1 | 2 | 1 | ✅ Pełne |
| Java/Spring | 0 | 6 | 1 | ⚠️ Brak agenta |
| Kotlin | 0 | 1 | 1 | ⚠️ Brak agenta |
| Frontend/UX | 1 | ~12 | 2 | ✅ Pełne |
| AI/ML | 2 | 8 | 2 | ✅ Pełne |
| DevOps/SRE | 2 | ~15 | ~8 | ✅ Pełne |
| Security | 1 | ~15 | 2 | ✅ Pełne |
| Amazon Management | 2 | ~14 | ~8 | ✅ Pełne |
| Project Management | 1 | ~10 | ~8 | ✅ Pełne |
| Kaizen/Lean | 1 | ~11 | 2 | ✅ Pełne |
| Finance | 1 | ~9 | ~5 | ✅ Pełne |
| Legal/Compliance | 1 | 7 | 2 | ✅ Pełne |
| Content Creation | 0 | ~12 | 1 | ⚠️ Brak agenta |
| Data/Analytics | 0 | ~10 | 0 | ⚠️ Brak agenta, steering |
| Mentoring | 1 | 3 | 3 | ✅ Pełne |
| Databases | 1 | 7 | 1 | ✅ Pełne |
| Multi-Cloud | 0 | 6 | 0 | ⚠️ Brak agenta, steering |
| Mobile | 0 | ~5 | 1 | ⚠️ Brak agenta |
| Swift/iOS | 0 | 5 | 0 | ⚠️ Brak agenta, steering |
| Elixir | 0 | 1 | 0 | ⚠️ Brak agenta, steering |
| Ruby/Rails | 0 | 1 | 0 | ⚠️ Brak agenta, steering |

## Zidentyfikowane coverage gaps

### Brakujące agenty (potencjalne)
- `content-creator` — dedykowany agent do kreacji treści
- `data-analyst` — dedykowany agent do analizy danych
- `mobile-specialist` — dedykowany agent do React Native/Flutter
- `kotlin-reviewer` — dedykowany agent do Kotlin/Android

### Brakujące steering files
- Brak auto-steering dla: Swift, Elixir, Ruby, multi-cloud
- Brak dedykowanych komend dla: mobile, data visualization

### Uwagi
- Liczby mogą się różnić od rzeczywistych — użyj `#stats` aby policzyć na żywo
- Coverage gaps nie oznaczają braku wsparcia — skills są dostępne, brakuje dedykowanych agentów/steering
- Aktualizuj ten plik po każdym większym rozszerzeniu ekosystemu
