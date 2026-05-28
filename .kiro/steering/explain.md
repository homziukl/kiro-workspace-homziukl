---
inclusion: manual
description: "Wyjaśnianie kodu na 3 poziomach: high/mid/low level"
---

# Explain — wyjaśnianie kodu

## Workflow
1. Przeczytaj wskazany kod/plik/funkcję
2. Wyjaśnij na 3 poziomach:
   - High-level: co ten kod robi w jednym zdaniu
   - Mid-level: jak działa krok po kroku (pseudokod)
   - Low-level: dlaczego konkretne decyzje implementacyjne (design choices)
3. Zidentyfikuj:
   - Inputs i outputs
   - Side effects
   - Edge cases
   - Potencjalne problemy
4. Zaproponuj ulepszenia (jeśli są)

## Format
```
## Co robi
[Jedno zdanie]

## Jak działa
1. [Krok 1]
2. [Krok 2]
...

## Dlaczego tak
- [Design decision 1]: [uzasadnienie]
- [Design decision 2]: [uzasadnienie]

## Uwagi
- [Edge case / potencjalny problem]
```
