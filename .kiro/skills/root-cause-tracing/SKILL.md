---
name: "Root Cause Tracing"
version: "1.0.0"
description: "Trace errors deep in execution back to the original trigger"
tags:
  - debugging
  - root-cause
  - tracing
  - errors
---

# Root Cause Tracing

## Kiedy używać
- Błąd występuje głęboko w call stack
- Error message nie wskazuje prawdziwej przyczyny
- Bug jest intermittent (pojawia się losowo)
- Wiele warstw abstrakcji ukrywa źródło problemu

## Instrukcje
1. Zbierz informacje: error message, stack trace, logi
2. Zidentyfikuj symptom vs root cause (symptom = co widzisz, root cause = dlaczego)
3. Trace backwards: od error → przez call stack → do źródła
4. Sprawdź: dane wejściowe, stan aplikacji, external dependencies
5. Izoluj: komentuj kod, upraszczaj aż znajdziesz minimum reproducible case
6. Weryfikuj: napisz test reprodukujący bug, napraw, sprawdź że test przechodzi

### 5 Whys Technique
- Dlaczego wystąpił błąd? → Bo query zwróciło null
- Dlaczego query zwróciło null? → Bo user_id nie istnieje w bazie
- Dlaczego user_id nie istnieje? → Bo nie został zapisany przy rejestracji
- Dlaczego nie został zapisany? → Bo walidacja przepuściła pusty email
- Dlaczego walidacja przepuściła? → Bo brak walidacji na backendzie (ROOT CAUSE)

## Przykłady
```bash
# Trace error through logs
grep -r "ERROR" logs/ | head -20
# Find first occurrence
grep -r "ERROR" logs/ | sort | head -1
# Check git blame for recent changes
git log --oneline -20 -- src/auth/
```

## Anty-wzorce
- Naprawianie symptomu zamiast root cause
- Zgadywanie zamiast systematycznego trace
- Brak testu reprodukującego bug przed naprawą
