---
name: "Search First"
version: "1.0.0"
description: "Research-before-coding, search codebase, identify existing patterns, avoid duplication"
tags:
  - research
  - codebase-search
  - duplication-prevention
  - patterns
---

# Search First

## Kiedy używać
Przed implementacją czegokolwiek nowego. Aktywuj ten skill gdy:
- Zaczynasz implementację nowej funkcjonalności
- Chcesz dodać utility function lub helper
- Implementujesz wzorzec który może już istnieć w projekcie
- Chcesz uniknąć duplikacji kodu

## Instrukcje
1. **Search before coding**: ZAWSZE przeszukaj codebase przed napisaniem nowego kodu
2. **Check existing patterns**: jak projekt rozwiązuje podobne problemy? Użyj tego samego wzorca
3. **Check utilities**: czy istnieje już helper/utility do tego co chcesz zrobić?
4. **Check dependencies**: czy zainstalowana biblioteka ma tę funkcjonalność?
5. **Check conventions**: jak projekt nazywa pliki, funkcje, zmienne? Zachowaj spójność
6. **grep patterns**: szukaj po nazwie funkcji, po typie błędu, po nazwie koncepcji
7. **Document findings**: zapisz co znalazłeś — istniejące wzorce, utility, konwencje
8. **Reuse > reinvent**: jeśli istnieje rozwiązanie — użyj go, nie pisz od nowa

## Przykłady

```bash
# Before implementing error handling:
grepSearch "class.*Error" --include="**/*.ts"     # existing error classes
grepSearch "handleError\|errorHandler" --include="**/*.ts"  # error handling patterns

# Before adding a date utility:
grepSearch "formatDate\|parseDate\|dayjs\|moment\|date-fns"  # existing date utils

# Before creating a new API endpoint:
grepSearch "router\.\(get\|post\|put\|delete\)" --include="**/routes/**"  # existing route patterns

# Before adding validation:
grepSearch "z\.object\|z\.string\|validate\|schema" --include="**/*.ts"  # existing validation
```

```markdown
# Search-first checklist
1. [ ] Przeszukano codebase pod kątem istniejących rozwiązań
2. [ ] Sprawdzono konwencje nazewnictwa w projekcie
3. [ ] Sprawdzono zainstalowane dependencies
4. [ ] Zidentyfikowano wzorce do naśladowania
5. [ ] Udokumentowano findings
```

## Anty-wzorce
- Pisanie kodu bez sprawdzenia czy podobne rozwiązanie już istnieje
- Tworzenie nowego utility gdy identyczny jest w `src/utils/`
- Instalowanie nowej biblioteki gdy istniejąca dependency ma tę funkcjonalność
- Używanie innego wzorca niż reszta projektu (niespójność)
- Implementowanie od zera zamiast rozszerzenia istniejącego kodu
- Brak przeszukania node_modules/dependencies przed dodaniem nowej
