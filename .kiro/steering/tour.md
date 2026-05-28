---
inclusion: manual
description: "Interaktywny walkthrough ekosystemu Kiro Power Agent"
---

# Tour — Interaktywny Przewodnik po Ekosystemie

## Aktywacja
Użytkownik wpisuje `#tour` aby rozpocząć interaktywny walkthrough.

## Witaj w Kiro Power Agent!

Twój ekosystem to wielowarstwowy toolkit AI-powered. Oto jak jest zorganizowany:

## 1. Agenty — Specjaliści domenowi
Agenty to specjalistyczne profile AI. Każdy ma swoją domenę ekspertyzy.

**Jak działają:** Kiro automatycznie deleguje zadania do odpowiedniego agenta na podstawie kontekstu.

**Przykłady:**
- Edytujesz `*.py` → aktywuje się `python-reviewer`
- Pytasz o architekturę → delegacja do `architect`
- Piszesz dokument Amazon → `amazon-leadership-advisor`
- Potrzebujesz mentora → `guided-mentor`

**Gdzie są:** `.kiro/agents/*.yaml`

## 2. Skills — Moduły wiedzy
Skills to pakiety wiedzy w formacie SKILL.md. Każdy skill ma 4 sekcje: Kiedy używać, Instrukcje, Przykłady, Anty-wzorce.

**Jak działają:** Ładowane automatycznie przez Skill Activation Map na podstawie edytowanych plików.

**Przykłady:**
- `rust-patterns` — ownership, lifetimes, async/Tokio
- `kubernetes-patterns` — pods, Helm, operators
- `financial-modeling` — P&L, cash flow, budgeting

**Gdzie są:** `.kiro/skills/{nazwa}/SKILL.md`

## 3. Hooks — Automatyczne guardrails
Hooks to automatyczne sprawdzenia uruchamiane na zdarzenia (edycja pliku, commit, zapis).

**Przykłady:**
- `security-prewrite-check` — sprawdza bezpieczeństwo przed zapisem
- `secret-scanning` — wykrywa credentials w kodzie
- `a11y-check` — sprawdza dostępność w HTML/JSX

**Gdzie są:** `.kiro/hooks/*.json`

## 4. Steering Files — Reguły i komendy
Trzy typy:
- **always** — zawsze aktywne (coding-standards, security, style)
- **auto** — ładowane automatycznie per typ pliku (rust-patterns, kubernetes-ops)
- **manual** — aktywowane komendą `#nazwa` (np. `#kaizen`, `#tour`, `#template`)

**Gdzie są:** `.kiro/steering/*.md`

## 5. Personas — Tryby kognitywne
Personas zmieniają sposób myślenia i komunikacji agenta.

**Przykłady:**
- `#persona-ai-researcher` — analityczny, eksperymentalny
- `#persona-kaizen-sensei` — sokratyczny, data-driven, waste elimination
- `#persona-mentor` — pedagogiczny, step-by-step

## 6. Knowledge Base — Szablony i referencje
Gotowe szablony, checklisty i quick-reference cards.

**Komendy:**
- `#template` — załaduj szablon (ADR, RFC, postmortem, PR, 1:1, sprint review)
- `#checklist` — załaduj checklistę (deployment, security, code review, onboarding)

**Gdzie są:** `.kiro/knowledge/`

## 7. MCP Bridges — Integracje z zewnętrznymi systemami
Serwery MCP łączące Kiro z chronionymi API/stronami.

**Komenda:** `#create-bridge` — step-by-step tworzenie nowego bridge'a

**Gdzie są:** `mcp-bridges/`

## Co dalej?
- `#quickstart` — szybki start dla Twojej domeny
- `#capabilities` — pełna lista możliwości per domena
- `#stats` — statystyki ekosystemu
- `#what-can-you-do` — przegląd use case'ów
