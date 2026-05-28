---
inclusion: manual
description: "Continuous learning: ekstrakcja wzorców, lessons learned"
---

# Learn — ekstrakcja wzorców z kodu

## Proces continuous learning

### 1. Analiza ostatnich zmian
- Przejrzyj ostatnie commity i zmiany w kodzie
- Zidentyfikuj powtarzające się patterns w projekcie
- Rozpoznaj konwencje specyficzne dla tego codebase
- Notuj preferencje użytkownika (styl kodu, narzędzia, workflow)

### 2. Identyfikacja wzorców
- Szukaj powtarzalnych patterns (min. 3 wystąpienia)
- Kategoryzuj: naming, structure, error handling, testing, architecture
- Oceń czy wzorzec jest specyficzny dla projektu czy uniwersalny

### 3. Sformułowanie reguły
- Jasna, zwięzła reguła — max 2 zdania
- Przykład dobrego i złego użycia
- Kontekst: kiedy stosować, kiedy nie

### 4. Propozycja aktualizacji
- Zaproponuj dodanie do odpowiedniego steering file
- Jeśli wzorzec jest nowy — zaproponuj nowy steering file
- Zapytaj użytkownika o potwierdzenie przed zmianą

### 5. Zapis lesson learned
Zapisz w `.kiro/knowledge/lessons.md`:
```markdown
## [Data] — [Kontekst]
- **Problem:** Opis problemu
- **Rozwiązanie:** Co zadziałało
- **Wniosek:** Reguła do zapamiętania
```

## Kiedy uruchamiać
- Po zakończeniu feature — czego się nauczyliśmy?
- Po naprawieniu trudnego buga — co było root cause?
- Po code review — jakie wzorce się powtarzają?
- Po refaktoryzacji — jakie code smells znaleźliśmy?
