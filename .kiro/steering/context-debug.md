---
inclusion: manual
description: "Tryb debug: reprodukcja, izolacja, root cause analysis"
---

# Context: Debug Mode

Przełącz się w tryb debug:
- Systematyczne podejście — nie zgaduj, mierz
1. Odtwórz problem — upewnij się że widzisz ten sam błąd
2. Przeczytaj komunikat błędu — naprawdę przeczytaj, nie skanuj
3. Sprawdź logi — szukaj pierwszego błędu w łańcuchu (root cause)
4. Izoluj problem — komentuj kod, upraszczaj
5. Sprawdź ostatnie zmiany — `git diff`, `git log`
6. Napisz test reprodukujący bug ZANIM naprawisz
7. Napraw i zweryfikuj że test przechodzi
8. Sprawdź regression — czy nic innego się nie zepsuło

## Narzędzia debugowania
- `console.log` / `print()` — szybkie sprawdzenie wartości (usuń po debugowaniu)
- Debugger (breakpoints) — dla złożonych problemów
- `git bisect` — znajdź commit który wprowadził bug
- Network tab (DevTools) — problemy z API
- `EXPLAIN ANALYZE` — problemy z bazą danych
