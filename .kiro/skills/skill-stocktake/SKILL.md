---
name: "Skill Stocktake"
version: "1.0.0"
description: "Audit skill quality, identify outdated/redundant skills, validate format, report status"
tags:
  - audit
  - quality
  - maintenance
  - skill-management
---

# Skill Stocktake

## Kiedy używać
Przy audycie i utrzymaniu jakości skills. Aktywuj ten skill gdy:
- Chcesz sprawdzić jakość istniejących skills
- Podejrzewasz że niektóre skills są nieaktualne
- Chcesz zidentyfikować redundantne lub nakładające się skills
- Chcesz zwalidować format SKILL.md
- Planujesz cleanup bazy skills

## Instrukcje
1. **Format validation**: sprawdź czy każdy SKILL.md ma poprawny frontmatter (name, version, description, tags)
2. **Section check**: sprawdź obecność 4 wymaganych sekcji (Kiedy używać, Instrukcje, Przykłady, Anty-wzorce)
3. **Content quality**: czy instrukcje są konkretne i actionable? Czy przykłady są realistyczne?
4. **Freshness**: czy skill odnosi się do aktualnych wersji narzędzi/frameworków?
5. **Redundancy**: czy dwa skills nie pokrywają tego samego tematu?
6. **Self-containment**: czy skill jest samowystarczalny (nie wymaga czytania innych skills)?
7. **Tag consistency**: czy tagi są spójne z innymi skills w tej samej domenie?
8. **Report**: wygeneruj raport z wynikami audytu — OK, WARNING, ERROR per skill

## Przykłady

```markdown
# Skill Stocktake Report — 2024-12-15

## Summary
- Total skills: 45
- ✅ OK: 40
- ⚠️ WARNING: 3 (outdated examples)
- ❌ ERROR: 2 (missing sections)

## Details

### ❌ ERROR: docker-patterns
- Missing section: "Anty-wzorce"
- Action: add anti-patterns section

### ⚠️ WARNING: frontend-patterns
- Outdated: references React 17 patterns (current: React 19)
- Action: update to React 19 + Server Components

### ⚠️ WARNING: deployment-patterns
- Redundancy: overlaps with ci-cd-patterns steering file
- Action: clarify scope boundaries

### ✅ OK: coding-standards
- All sections present, content current, no redundancy
```

```markdown
# Validation checklist per skill
- [ ] Frontmatter: name, version (semver), description, tags (non-empty)
- [ ] Section: "Kiedy używać" present and non-empty
- [ ] Section: "Instrukcje" present with numbered steps
- [ ] Section: "Przykłady" present with code blocks
- [ ] Section: "Anty-wzorce" present with bullet points
- [ ] No references to other skills (self-contained)
- [ ] Examples use current framework versions
```

## Anty-wzorce
- Nigdy nie audytowanie skills (degradacja jakości z czasem)
- Audyt tylko formatu bez sprawdzania treści
- Usuwanie skills bez sprawdzenia czy ktoś ich używa
- Brak raportu z wynikami (audyt bez dokumentacji)
- Audyt bez action items (zidentyfikowane problemy bez planu naprawy)
- Traktowanie wszystkich problemów jako ERROR (brak severity levels)
