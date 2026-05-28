---
inclusion: manual
description: "Walidacja spójności ekosystemu: SKILL.md, agent→skill references, hooks, activation map, remediation report"
---

# Ecosystem Health — Walidacja Spójności

## Aktywacja
Użytkownik wpisuje `#ecosystem-health` aby uruchomić pełną walidację ekosystemu.

## Instrukcje dla agenta

Wykonaj następujące sprawdzenia i wygeneruj raport:

### 1. Walidacja SKILL.md (kompletność)

Dla każdego katalogu w `.kiro/skills/`:
- [ ] Czy istnieje plik `SKILL.md`?
- [ ] Czy SKILL.md zawiera wymagane pola: name, version, description, tags?
- [ ] Czy SKILL.md ma 4 sekcje treści (When to use, Instructions, Examples, Anti-patterns)?
- [ ] Czy tagi są spójne z domeną skill'a?

**Jak sprawdzić:**
```
Przeskanuj .kiro/skills/*/SKILL.md
Dla każdego pliku sprawdź obecność: # nazwa, version:, description:, tags:
Sprawdź obecność sekcji: ## When, ## Instructions/Patterns, ## Examples, ## Anti-patterns
```

### 2. Walidacja Agent → Skill references

Dla każdego pliku w `.kiro/agents/*.yaml`:
- [ ] Czy wszystkie skills wymienione w `connected_skills` istnieją w `.kiro/skills/`?
- [ ] Czy agent ma przynajmniej 1 connected skill?
- [ ] Czy `delegation_triggers` są zdefiniowane?

**Jak sprawdzić:**
```
Przeczytaj każdy .yaml w .kiro/agents/
Wyciągnij listę skills z pola connected_skills/skills
Sprawdź czy każdy skill ma katalog w .kiro/skills/
```

### 3. Walidacja Hooks (JSON)

Dla każdego pliku w `.kiro/hooks/*.json`:
- [ ] Czy JSON jest poprawny składniowo?
- [ ] Czy hook ma wymagane pola: name, event, action?
- [ ] Czy event type jest prawidłowy (fileEdited, fileCreated, etc.)?

**Jak sprawdzić:**
```
Przeczytaj każdy .json w .kiro/hooks/
Sparsuj JSON — czy jest valid?
Sprawdź obecność pól: name/id, event/eventType, action/hookAction
```

### 4. Walidacja Skill Activation Map

Sprawdź `.kiro/steering/skill-activation-map.md`:
- [ ] Czy wszystkie skills wymienione w mapie istnieją w `.kiro/skills/`?
- [ ] Czy są orphaned entries (skills w mapie które nie istnieją)?
- [ ] Czy nowe skills dodane w ecosystem-expansion są w mapie?

### 5. Walidacja Steering Files

Dla każdego pliku w `.kiro/steering/*.md`:
- [ ] Czy pliki manual mają YAML frontmatter z `inclusion: manual`?
- [ ] Czy pliki always/auto mają odpowiedni `inclusion`?
- [ ] Czy `index.md` zawiera wpisy dla wszystkich steering files?

### 6. Walidacja Cross-References

- [ ] Czy `rules-common.md` agent delegation list zawiera wszystkie agenty z `.kiro/agents/`?
- [ ] Czy README.md liczby są aktualne?

## Format raportu

```markdown
## 🏥 Ecosystem Health Report — [data]

### Podsumowanie
- ✅ Sprawdzono: X skills, Y agentów, Z hooków, W steering files
- ⚠️ Znaleziono: N problemów (X krytycznych, Y ostrzeżeń)

### Wyniki szczegółowe

#### Skills (SKILL.md)
| Status | Skill | Problem |
|--------|-------|---------|
| ✅ | rust-patterns | OK |
| ⚠️ | example-skill | Brak sekcji Anti-patterns |
| 🔴 | broken-skill | Brak SKILL.md |

#### Agent → Skill References
| Status | Agent | Problem |
|--------|-------|---------|
| ✅ | architect | Wszystkie skills istnieją |
| 🔴 | example | Skill 'nonexistent' nie istnieje |

#### Hooks
| Status | Hook | Problem |
|--------|------|---------|
| ✅ | lint-on-save | Valid JSON |
| 🔴 | broken-hook | Invalid JSON |

#### Activation Map Orphans
| Skill w mapie | Istnieje? |
|---------------|-----------|
| example-skill | ❌ Orphan |

### Remediation Plan
Dla każdego znalezionego problemu:
1. [Problem] → [Sugerowana naprawa]
2. [Problem] → [Sugerowana naprawa]
```

## Uwagi
- Uruchom po każdym większym rozszerzeniu ekosystemu
- Krytyczne problemy (🔴) powinny być naprawione natychmiast
- Ostrzeżenia (⚠️) mogą poczekać do następnego sprintu
- Agent powinien zaproponować automatyczną naprawę prostych problemów
