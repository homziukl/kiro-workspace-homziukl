---
inclusion: manual
description: "Przewodnik po architekturze ekosystemu, aktywacji skills, personach i komendach"
---

# Getting Started — Jak działa Kiro Power Agent

## Aktywacja
Użytkownik wpisuje `getting-started` lub agent sugeruje przy pierwszej sesji.

## Architektura 3-warstwowa

Ekosystem działa w trzech warstwach — od automatycznej do on-demand:

### Warstwa 1: Always-On (automatyczna)
Ładowana ZAWSZE przy każdej sesji. Nie musisz nic robić.

**Steering files (always):**
- `coding-standards` — standardy kodu, git workflow
- `security` — OWASP, input validation, headers
- `style` — styl komunikacji (polski, wyjaśnienia przed zmianami)
- `rules-common` — mapa ekosystemu, delegacja do agentów
- `agent-patterns` — RIPER workflow, verification loop
- `context-strategy` — zarządzanie tokenami, lazy loading
- `continuous-learning` — samorozwój, lessons learned
- `skill-activation-map` — automatyczne mapowanie plików → skills

**Hooks (automatyczne guardrails):**
21 hooków działa w tle — lint, security, TDD, commits, a11y, secret scanning i więcej.

### Warstwa 2: Kontekstowa (auto-loading)
Ładowana automatycznie gdy edytujesz pliki pasujące do wzorców.

| Edytujesz | Ładuje się |
|-----------|-----------|
| `*.py` | python-development, rules-python |
| `*.ts`, `*.tsx` | typescript-advanced, rules-typescript |
| `*.go` | golang-patterns, rules-golang |
| `Dockerfile` | docker-patterns |
| `*.tf` | terraform-iac |
| `k8s/**` | kubernetes-ops |
| `*.java` | springboot-patterns |
| `*.rs` | rust-patterns |

### Warstwa 3: Na żądanie (manual)
Aktywujesz komendą `#nazwa` w czacie. ~70 komend pogrupowanych tematycznie.

**Przykłady:**
```
#plan          — zaplanuj zadanie
#tdd           — TDD workflow
#kaizen        — cykl ciągłego doskonalenia
#amazon-doc    — dokument Amazon-style
#teach-me rust — naucz mnie Rust krok po kroku
```

## Aktywacja Skills

Skills to moduły wiedzy (275+). Ładują się na 3 sposoby:

1. **Automatycznie** — przez Skill Activation Map (edytujesz `*.py` → ładuje `python-patterns`)
2. **Przez agenta** — agent deleguje do specjalisty który ma przypisane skills
3. **Ręcznie** — aktywujesz skill przez Kiro IDE (discloseContext)

Każdy skill ma format SKILL.md z 4 sekcjami:
- Kiedy używać (When to use)
- Instrukcje (Instructions)
- Przykłady (Examples)
- Anty-wzorce (Anti-patterns)

## Personas — Tryby kognitywne

Personas zmieniają sposób myślenia agenta. Aktywujesz komendą:

```
#persona-senior-architect    — myślenie systemowe, trade-offs
#persona-security-auditor    — paranoidalny, attack surface
#persona-kaizen-sensei       — sokratyczny, waste elimination
#persona-mentor              — pedagogiczny, adaptive
#persona-ops-manager         — metryki operacyjne, WBR
#persona-project-manager     — Agile, timeline, stakeholders
#persona-financial-controller — ROI, budżet, variance
```

## 26 Agentów

Agenty to specjalistyczne profile AI. Kiro automatycznie deleguje do odpowiedniego agenta.

**Kluczowe agenty:**
- `architect` — architektura systemów
- `security-reviewer` — bezpieczeństwo
- `amazon-leadership-advisor` — dokumenty Amazon (L4-L8+)
- `project-manager` — Agile/Scrum/Kanban
- `kaizen-specialist` — Lean/Six Sigma
- `guided-mentor` — mentoring step-by-step
- `ml-engineer` — ML pipeline, AI

## Pierwsze kroki

1. **Programista?** → zacznij edytować kod, skills załadują się automatycznie
2. **Manager?** → wpisz `#amazon-doc` lub `#wbr-prep`
3. **Nowy?** → wpisz `#tour` dla interaktywnego walkthrough
4. **Szukasz domeny?** → wpisz `#quickstart [domena]`
5. **Chcesz się uczyć?** → wpisz `#teach-me [temat]`

## Przydatne komendy na start

| Potrzebujesz | Wpisz |
|-------------|-------|
| Przegląd ekosystemu | `#tour` |
| Quick start per domena | `#quickstart python` |
| Statystyki | `#stats` |
| Lista możliwości | `#capabilities` |
| Pomoc | `#what-can-you-do` |
| Cheat sheet | Otwórz `.kiro/knowledge/references/ecosystem-cheat-sheet.md` |
