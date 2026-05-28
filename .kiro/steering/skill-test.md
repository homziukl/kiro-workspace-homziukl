---
inclusion: manual
description: "Walidacja konkretnego skill'a: SKILL.md format, tagi, cross-references"
---

# Skill Test — Walidacja Skill'a

## Aktywacja
Użytkownik wpisuje `#skill-test [nazwa-skill]` aby zwalidować konkretny skill.

## Instrukcje dla agenta

Gdy użytkownik wpisuje `#skill-test [nazwa]`:

### 1. Lokalizacja
- Znajdź katalog `.kiro/skills/[nazwa]/`
- Jeśli nie istnieje — zgłoś błąd i zaproponuj podobne nazwy (fuzzy match)

### 2. Walidacja SKILL.md — Format

Sprawdź plik `SKILL.md`:

| Pole | Wymagane | Sprawdzenie |
|------|----------|-------------|
| `# Nazwa` | ✅ | Nagłówek H1 na początku |
| `version` | ✅ | Pole version z numerem (np. 1.0.0) |
| `description` | ✅ | Opis w 1-2 zdaniach |
| `tags` | ✅ | Lista tagów w nawiasach kwadratowych |

### 3. Walidacja SKILL.md — Sekcje treści

| Sekcja | Wymagana | Opis |
|--------|----------|------|
| When to use / Kiedy używać | ✅ | Kontekst aktywacji |
| Instructions / Patterns | ✅ | Główna treść skill'a |
| Examples / Przykłady | ✅ | Konkretne przykłady użycia |
| Anti-patterns | ✅ | Czego unikać |

### 4. Walidacja tagów

- Czy tagi są spójne z treścią skill'a?
- Czy tagi używają kebab-case?
- Czy tagi nie są zbyt ogólne (np. sam "code") ani zbyt specyficzne?

### 5. Walidacja cross-references

Sprawdź czy skill jest:
- [ ] W `skill-activation-map.md` — czy jest mapowanie plików → ten skill?
- [ ] W agencie — czy jakiś agent w `.kiro/agents/` referencuje ten skill?
- [ ] W `index.md` — czy jest wpis w indeksie?
- [ ] W `rules-common.md` — czy jest wymieniony w kontekście delegacji?

### 6. Format raportu

```markdown
## 🧪 Skill Test Report — [nazwa-skill]

### Metadata
- Ścieżka: `.kiro/skills/[nazwa]/SKILL.md`
- Version: X.X.X
- Tags: [tag1, tag2, tag3]

### Format Compliance
| Check | Status |
|-------|--------|
| H1 nagłówek | ✅/🔴 |
| Version field | ✅/🔴 |
| Description | ✅/🔴 |
| Tags | ✅/🔴 |
| When to use | ✅/🔴 |
| Instructions | ✅/🔴 |
| Examples | ✅/🔴 |
| Anti-patterns | ✅/🔴 |

### Cross-References
| Reference | Status |
|-----------|--------|
| Skill Activation Map | ✅ Mapped / ⚠️ Missing |
| Agent connection | ✅ [agent-name] / ⚠️ None |
| Index entry | ✅ Listed / ⚠️ Missing |

### Wynik: ✅ PASS / ⚠️ WARNINGS / 🔴 FAIL
[Podsumowanie + sugestie naprawy jeśli są problemy]
```

## Przykład użycia
```
> #skill-test rust-patterns

🧪 Skill Test Report — rust-patterns
Format: ✅ Wszystkie pola i sekcje obecne
Tags: [rust, ownership, lifetimes, async, tokio]
Cross-refs: ✅ W activation map, ✅ Agent: rust-reviewer, ✅ W index
Wynik: ✅ PASS
```
