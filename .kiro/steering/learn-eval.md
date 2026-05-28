---
inclusion: manual
description: "Ekstrakcja i ewaluacja wzorców z confidence scoring"
---

# Learn Eval — ekstrakcja i ewaluacja wzorców

## Proces

### 1. Ekstrakcja wzorców z bieżącej sesji
- Przejrzyj wszystkie zmiany dokonane w sesji
- Wylistuj zidentyfikowane patterns
- Dla każdego wzorca: opis, przykład, kontekst

### 2. Ewaluacja jakości
Oceń każdy wzorzec na skali confidence:
- **High** — wzorzec powtórzył się 3+ razy, jest spójny z best practices
- **Medium** — wzorzec powtórzył się 2 razy, wymaga więcej danych
- **Low** — jednorazowe obserwacja, może być specyficzna dla kontekstu

### 3. Filtrowanie
- Zapisz TYLKO wzorce z confidence: high
- Odrzuć wzorce specyficzne dla jednego przypadku (one-off)
- Odrzuć wzorce sprzeczne z istniejącymi steering files
- Oznacz wzorce medium do ponownej ewaluacji w przyszłości

### 4. Zapis
- High confidence → dodaj do odpowiedniego steering file
- Medium confidence → zapisz w `.kiro/knowledge/lessons.md` z tagiem `[PENDING]`
- Low confidence → odrzuć (nie zaśmiecaj knowledge base)

### 5. Aktualizacja steering files
- Zidentyfikuj odpowiedni steering file dla każdego wzorca
- Dodaj wzorzec w odpowiedniej sekcji
- Zachowaj spójność formatu z istniejącą zawartością
- Zapytaj użytkownika o potwierdzenie
