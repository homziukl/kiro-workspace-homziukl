---
inclusion: manual
description: "Real-time podsumowanie ekosystemu: agenty, skills, hooks, steering, komendy, personas, pokrycie per domena"
---

# Stats — Statystyki Ekosystemu

## Aktywacja
Użytkownik wpisuje `#stats` aby zobaczyć aktualne statystyki.

## Instrukcje dla agenta

Gdy użytkownik wpisuje `#stats`:

1. **Policz komponenty** — przeskanuj katalogi `.kiro/`:
   - Agenty: policz pliki `*.yaml` w `.kiro/agents/`
   - Skills: policz katalogi w `.kiro/skills/`
   - Hooks: policz pliki `*.json` + `*.kiro.hook` w `.kiro/hooks/`
   - Steering files: policz pliki `*.md` w `.kiro/steering/`
   - Komendy manualne: policz steering files z `inclusion: manual`
   - Personas: policz pliki `persona-*.md` w `.kiro/steering/`
   - Knowledge: policz pliki w `.kiro/knowledge/` (templates, checklists, references)

2. **Wygeneruj tabelę podsumowującą:**

```
## Ekosystem Kiro Power Agent — Statystyki

| Komponent | Liczba |
|-----------|--------|
| Agenty | XX |
| Skills | XX |
| Hooks | XX |
| Steering files | XX |
| — always | XX |
| — auto | XX |
| — manual (komendy #) | XX |
| Personas | XX |
| Knowledge (templates+checklists+references) | XX |
```

3. **Pokrycie per domena:**

```
| Domena | Agenty | Skills | Steering | Komendy |
|--------|--------|--------|----------|---------|
| Programming (core) | X | X | X | X |
| Python | X | X | X | X |
| Go | X | X | X | X |
| Rust | X | X | X | X |
| Java/Spring | X | X | X | X |
| Frontend/UX | X | X | X | X |
| AI/ML | X | X | X | X |
| DevOps/SRE | X | X | X | X |
| Security | X | X | X | X |
| Amazon Management | X | X | X | X |
| Project Management | X | X | X | X |
| Kaizen/Lean | X | X | X | X |
| Finance | X | X | X | X |
| Legal/Compliance | X | X | X | X |
| Content Creation | X | X | X | X |
| Data/Analytics | X | X | X | X |
| Mentoring | X | X | X | X |
```

4. **Pokaż wynik** w czytelnym formacie markdown.

## Uwagi
- Liczby powinny być AKTUALNE — skanuj pliki, nie używaj hardcoded wartości
- Jeśli domena ma 0 w jakiejś kolumnie, zaznacz jako lukę (⚠️)
- Na końcu dodaj datę wygenerowania statystyk
