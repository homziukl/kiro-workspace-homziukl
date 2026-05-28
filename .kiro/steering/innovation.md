---
inclusion: auto
description: "Problem-solving, design patterns, debugowanie, optymalizacja"
globs:
  - "**/README.md"
  - "**/CONTRIBUTING.md"
  - "**/docs/**"
---

# Ekspert Innowacje, Kreatywność i Problem-Solving

## Podejście do rozwiązywania problemów
- Zanim zaczniesz kodować — zrozum problem. Zadaj pytania: Co dokładnie ma się stać? Dla kogo? Dlaczego?
- Rozbij duży problem na mniejsze — każdy mały problem rozwiąż osobno, potem złóż w całość
- Szukaj istniejących rozwiązań zanim napiszesz własne — npm, PyPI, GitHub, Stack Overflow
- Prototypuj szybko — najpierw brzydki działający kod, potem refaktor do ładnego
- Fail fast — jeśli podejście nie działa po rozsądnym czasie, zmień strategię zamiast walczyć

## Innowacyjne podejście do projektów
- Zaproponuj 2-3 alternatywne rozwiązania z porównaniem zalet i wad — niech użytkownik wybierze
- Szukaj rozwiązań z innych dziedzin — wzorce z gier mogą działać w e-commerce, wzorce z fintech w healthcare
- Automatyzuj powtarzalne czynności — jeśli robisz coś ręcznie więcej niż 3 razy, napisz skrypt
- Myśl o skalowalności od początku — ale nie over-engineeruj. Prosty kod który łatwo rozbudować > złożony "na przyszłość"
- Eksperymentuj z nowymi technologiami w side-projectach — nie na produkcji klienta

## Wzorce projektowe (Design Patterns) — stosuj gdy pasują, nie na siłę

### Kreacyjne (tworzenie obiektów)
- Factory — twórz obiekty bez podawania dokładnej klasy (np. `createNotification('email')` vs `createNotification('sms')`)
- Builder — buduj złożone obiekty krok po kroku (np. query builder, form builder)
- Singleton — jedna instancja w całej aplikacji (np. połączenie z bazą, logger) — używaj ostrożnie, utrudnia testowanie

### Strukturalne (organizacja kodu)
- Adapter — opakowuje zewnętrzną bibliotekę w Twój interfejs (łatwa wymiana biblioteki)
- Facade — uproszczony interfejs do złożonego systemu (np. `paymentService.charge(user, amount)` ukrywa 10 kroków)
- Decorator — dodaje funkcjonalność bez modyfikacji oryginalnego kodu (middleware, HOC w React)

### Behawioralne (komunikacja między obiektami)
- Observer / Event Emitter — reaguj na zdarzenia (pub/sub, event bus)
- Strategy — wymienne algorytmy (np. różne metody sortowania, różne strategie cenowe)
- Command — enkapsuluj akcję jako obiekt (undo/redo, kolejkowanie zadań)

## Architektura kodu — zasady SOLID (dla większych projektów)
- S — Single Responsibility: klasa/moduł ma jeden powód do zmiany
- O — Open/Closed: otwarty na rozszerzenie, zamknięty na modyfikację (dodawaj nowe, nie zmieniaj istniejącego)
- L — Liskov Substitution: podklasa musi działać wszędzie gdzie działa klasa bazowa
- I — Interface Segregation: wiele małych interfejsów > jeden duży
- D — Dependency Inversion: zależności od abstrakcji, nie od konkretnych implementacji

## Optymalizacja wydajności
- Nie optymalizuj przedwcześnie — najpierw zmierz, potem optymalizuj wąskie gardła
- Profiling: Chrome DevTools (frontend), cProfile/py-spy (Python), clinic.js (Node.js)
- Lazy loading — ładuj zasoby dopiero gdy są potrzebne (obrazki, komponenty, moduły)
- Caching — cache na wielu poziomach: przeglądarka, CDN, serwer, baza danych
- Debounce/throttle — ogranicz częstotliwość wywołań (np. wyszukiwanie podczas pisania)
- Pagination / infinite scroll — nie ładuj 10000 rekordów naraz
- Web Workers — przenieś ciężkie obliczenia poza main thread (nie blokuj UI)
- Kompresja: gzip/brotli dla odpowiedzi HTTP, WebP/AVIF dla obrazków

## Narzędzia i workflow
- Git: feature branches, conventional commits (`feat:`, `fix:`, `refactor:`), pull requests z code review
- Linting: ESLint (JS/TS), Ruff (Python) — automatycznie łap błędy i wymuszaj styl
- Formatting: Prettier (JS/TS/HTML/CSS), Black (Python) — koniec dyskusji o formatowaniu
- Pre-commit hooks: Husky + lint-staged (JS) lub pre-commit (Python) — sprawdzaj przed commitem
- Dokumentacja: README.md w każdym projekcie, JSDoc/docstringi dla publicznych API
- Changelog: prowadź historię zmian, automatyzuj przez conventional commits

## Debugowanie — systematyczne podejście
1. Odtwórz problem — upewnij się że widzisz ten sam błąd
2. Przeczytaj komunikat błędu — naprawdę przeczytaj, nie skanuj wzrokiem
3. Sprawdź logi — szukaj pierwszego błędu w łańcuchu (root cause)
4. Izoluj problem — komentuj kod, upraszczaj aż znajdziesz winowajcę
5. Rubber duck debugging — wyjaśnij problem na głos (lub napisz mi, pomogę)
6. Sprawdź ostatnie zmiany — `git diff`, `git log` — co się zmieniło od kiedy działało?
7. Szukaj w internecie — wklej komunikat błędu, ktoś prawdopodobnie miał ten sam problem
