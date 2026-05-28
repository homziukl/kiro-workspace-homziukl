---
name: "Iterative Retrieval"
version: "1.0.0"
description: "Progressive context refinement, multi-step retrieval, information prioritization"
tags:
  - context-retrieval
  - progressive-refinement
  - information-gathering
  - prioritization
---

# Iterative Retrieval

## Kiedy używać
Przy zbieraniu kontekstu z dużego codebase. Aktywuj ten skill gdy:
- Musisz zrozumieć nieznany codebase
- Szukasz informacji rozproszonej po wielu plikach
- Potrzebujesz kontekstu dla złożonego zadania
- Chcesz zminimalizować zużycie tokenów przy zbieraniu informacji

## Instrukcje
1. **Start broad**: zacznij od struktury katalogów i README, nie od czytania kodu
2. **Progressive refinement**: katalogi → pliki konfiguracyjne → interfejsy/typy → implementacja
3. **Prioritize**: czytaj najpierw pliki najbardziej relevantne dla zadania
4. **Use AST**: `readCode` z selektorem (ClassName.method) zamiast czytania całych plików
5. **Grep first**: `grepSearch` dla konkretnych wzorców zamiast czytania plików linia po linii
6. **Batch reads**: `readMultipleFiles` dla powiązanych plików zamiast wielu pojedynczych odczytów
7. **Stop early**: gdy masz wystarczający kontekst — nie czytaj "na zapas"
8. **Summarize**: po każdym etapie podsumuj co wiesz, co jeszcze potrzebujesz

## Przykłady

```markdown
# Iterative retrieval — 4 etapy

## Etap 1: Struktura (broad)
- listDirectory depth=2 → zrozum organizację projektu
- readFile README.md → zrozum cel i stack

## Etap 2: Konfiguracja (narrow)
- readMultipleFiles: package.json, tsconfig.json → zrozum dependencies i setup
- readCode src/types/ → zrozum modele danych

## Etap 3: Interfejsy (focused)
- readCode src/services/UserService → sygnatury metod (bez implementacji)
- grepSearch "export function" w src/utils/ → dostępne utility

## Etap 4: Implementacja (targeted)
- readCode src/services/UserService.createUser → konkretna metoda
- readFile src/middleware/auth.ts → pełna implementacja auth
```

```typescript
// Decision: which tool to use
// Need structure?     → listDirectory
// Need specific text? → grepSearch
// Need signatures?    → readCode (no selector)
// Need full code?     → readCode (with selector) or readFile
// Need multiple files? → readMultipleFiles
```

## Anty-wzorce
- Czytanie całego codebase na start (wyczerpanie kontekstu)
- Czytanie pełnych plików gdy potrzebujesz tylko jednej funkcji
- Wielokrotne czytanie tego samego pliku
- Brak podsumowania między etapami (utrata orientacji)
- Czytanie plików "na zapas" (mogą się przydać)
- Używanie `readFile` zamiast `readCode` dla dużych plików kodu
