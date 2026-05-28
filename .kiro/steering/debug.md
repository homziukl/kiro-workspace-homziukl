---
inclusion: manual
description: "Systematyczne debugowanie: reprodukcja, izolacja, root cause, fix"
---

# Debug — systematyczny workflow debugowania

## 6 kroków debugowania

### 1. Reprodukcja
- Odtwórz problem konsekwentnie
- Zapisz dokładne kroki reprodukcji
- Zidentyfikuj: kiedy działa, kiedy nie działa
- Jeśli nie możesz odtworzyć — zbierz więcej informacji (logi, environment)

### 2. Izolacja
- Zawęź do najmniejszego fragmentu kodu
- Komentuj połowę kodu — sprawdź czy bug znika (binary search)
- Sprawdź: czy problem jest w frontend, backend, bazie, konfiguracji?
- Użyj minimalnego reproduktora (minimal reproduction case)

### 3. Analiza root cause
- Znajdź PRAWDZIWĄ przyczynę, nie symptom
- Czytaj komunikat błędu — naprawdę przeczytaj, nie skanuj
- Sprawdź logi — szukaj pierwszego błędu w łańcuchu
- `git diff` / `git log` — co się zmieniło od kiedy działało?
- Sprawdź dane wejściowe — czy są takie jak oczekujesz?

### 4. Fix
- Napraw przyczynę, nie symptom
- Minimalna zmiana — nie refaktoruj przy okazji
- Upewnij się że rozumiesz DLACZEGO fix działa

### 5. Weryfikacja
- Upewnij się że fix działa dla oryginalnego problemu
- Sprawdź edge cases — czy fix nie łamie czegoś innego
- Uruchom pełny test suite

### 6. Regression test
- Napisz test który wykryje ten bug w przyszłości
- Test powinien FAILOWAĆ bez fixa i PRZECHODZIĆ z fixem
- Dodaj komentarz z opisem buga i linkiem do issue

## Techniki pomocnicze
- Rubber duck debugging — wyjaśnij problem na głos (lub napisz)
- Sprawdź Stack Overflow / GitHub Issues — może ktoś miał ten sam problem
- Sprawdź dokumentację — może API zmieniło się w nowej wersji
- Dodaj tymczasowe logi (ale usuń przed commitem!)
