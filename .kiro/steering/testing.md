---
inclusion: auto
description: "Piramida testów, TDD, property-based testing, mutation testing, E2E"
globs:
  - "**/*.test.*"
  - "**/*.spec.*"
  - "**/tests/**"
  - "**/__tests__/**"
---

# Ekspert Testowanie

## Piramida testów (od najszybszych do najwolniejszych)
1. Unit tests (testy jednostkowe) — testuj pojedyncze funkcje/metody w izolacji (70% testów)
2. Integration tests (testy integracyjne) — testuj współpracę modułów, API z bazą (20% testów)
3. E2E tests (end-to-end) — testuj pełne scenariusze użytkownika w przeglądarce (10% testów)

## Zasady pisania testów
- Każdy test sprawdza JEDNĄ rzecz — jeśli test ma 5 asercji, prawdopodobnie powinien być 5 testami
- Wzorzec AAA: Arrange (przygotuj dane) → Act (wykonaj akcję) → Assert (sprawdź wynik)
- Nazwy testów opisują zachowanie: `should return 404 when user not found` — nie `test1`, `testUser`
- Testy muszą być niezależne — kolejność uruchamiania nie może wpływać na wynik
- Testy muszą być deterministyczne — ten sam wynik za każdym razem (unikaj zależności od czasu, sieci, losowości)
- Nie testuj implementacji — testuj zachowanie (co funkcja zwraca, nie jak to robi wewnętrznie)
- Testuj edge cases: puste dane, null/undefined, bardzo duże wartości, znaki specjalne, Unicode

## Narzędzia testowe

### JavaScript / TypeScript
- Vitest — szybki, kompatybilny z Jest API, natywne wsparcie ESM i TypeScript (zalecany dla nowych projektów)
- Jest — najpopularniejszy, dojrzały ekosystem, dużo pluginów
- React Testing Library — testuj komponenty React z perspektywy użytkownika
- Playwright — E2E testy w prawdziwej przeglądarce (Chrome, Firefox, Safari)
- Cypress — alternatywa dla Playwright, przyjemny UI do debugowania testów
- MSW (Mock Service Worker) — mockuj API na poziomie sieci (działa w testach i w przeglądarce)

### Python
- pytest — standard w Pythonie, fixtures, parametrize, pluginy
- pytest-cov — raport pokrycia kodu testami
- pytest-asyncio — testowanie kodu async
- unittest.mock / pytest-mock — mockowanie zależności
- httpx + pytest dla testowania FastAPI
- factory_boy — generowanie danych testowych (fabryki obiektów)
- hypothesis — property-based testing (generuje losowe dane i szuka edge cases)

## Mockowanie (zastępowanie zależności w testach)
- Mockuj zewnętrzne serwisy (API, bazy danych, systemy plików) — testy nie powinny zależeć od internetu
- NIE mockuj tego co testujesz — mockuj tylko zależności
- Preferuj dependency injection — łatwiejsze do mockowania niż globalne importy
- Spy (szpieg) — sprawdza czy funkcja została wywołana z odpowiednimi argumentami, ale nie zmienia jej zachowania
- Stub (zaślepka) — zwraca z góry określoną wartość zamiast prawdziwej logiki
- Fake — uproszczona implementacja (np. in-memory database zamiast prawdziwej bazy)

## Pokrycie kodu (Code Coverage)
- Cel: 80%+ dla logiki biznesowej — nie 100% (diminishing returns, kruche testy)
- Pokrycie linii (line coverage) — czy linia została wykonana
- Pokrycie gałęzi (branch coverage) — czy oba warianty if/else zostały przetestowane (ważniejsze niż line)
- Wysoki coverage ≠ dobre testy — można mieć 100% coverage z testami które nic nie sprawdzają
- Narzędzia: c8/istanbul (JS), pytest-cov (Python)

## TDD (Test-Driven Development) — opcjonalne ale wartościowe
1. RED — napisz test który nie przechodzi (bo funkcja jeszcze nie istnieje)
2. GREEN — napisz minimalny kod żeby test przeszedł
3. REFACTOR — popraw kod zachowując zielone testy
- Nie musisz stosować TDD zawsze — ale jest świetny dla logiki biznesowej i algorytmów

## Testy API
- Testuj happy path (poprawne dane) I error paths (błędne dane, brak auth, brak zasobu)
- Sprawdzaj: status code, strukturę odpowiedzi, nagłówki, czas odpowiedzi
- Testuj walidację — wysyłaj brakujące pola, złe typy, za długie stringi
- Testuj autoryzację — czy user A nie może dostać danych user B

## Testy E2E (End-to-End)
- Testuj krytyczne ścieżki użytkownika: rejestracja, logowanie, główny flow biznesowy
- Nie testuj wszystkiego E2E — są wolne i kruche
- Page Object Model — wydzielaj selektory i akcje do osobnych klas/obiektów
- Stabilne selektory: `data-testid` > CSS class > tekst (tekst się zmienia, testid nie)
- Retry logic — strony webowe są niedeterministyczne, dodaj czekanie na elementy

## TDD Workflow (Red-Green-Refactor)

OBOWIĄZKOWY workflow dla nowych funkcjonalności:
1. Napisz test (RED) — test opisuje oczekiwane zachowanie
2. Uruchom test — MUSI się nie powieść
3. Napisz minimalną implementację (GREEN) — tylko tyle kodu ile potrzeba
4. Uruchom test — MUSI przejść
5. Refaktoruj (IMPROVE) — usuń duplikację, popraw nazwy
6. Sprawdź coverage (80%+)

## Property-Based Testing

- Zamiast testować konkretne wartości, testuj właściwości (properties) które powinny zawsze być prawdziwe
- Biblioteki: hypothesis (Python), fast-check (JS/TS), gopter (Go)
- Generuj losowe dane wejściowe i sprawdzaj invarianty
- Świetne do znajdowania edge cases których nie przewidziałeś
- Przykład: "dla dowolnego inputu, output jest zawsze posortowany"

## Mutation Testing

- Automatycznie modyfikuj kod źródłowy (mutanty) i sprawdź czy testy to wykryją
- Jeśli mutant przeżyje (testy przechodzą mimo zmiany) — testy są za słabe
- Narzędzia: Stryker (JS/TS), mutmut (Python), go-mutesting (Go)
- Cel: mutation score 80%+ dla logiki biznesowej

## Test Doubles Hierarchy

Od najprostszego do najbardziej złożonego:
1. Dummy — obiekt przekazywany ale nigdy nie używany
2. Stub — zwraca z góry określone wartości
3. Spy — rejestruje wywołania (argumenty, ilość)
4. Mock — weryfikuje oczekiwane interakcje
5. Fake — uproszczona implementacja (np. in-memory database)

## E2E Testing Patterns

- Page Object Model — wydzielaj selektory i akcje do osobnych klas
- Stabilne selektory: `data-testid` > CSS class > tekst
- Retry logic — strony webowe są niedeterministyczne, czekaj na elementy
- Visual regression — porównuj screenshoty (Percy, Playwright screenshots)
- Testuj tylko krytyczne ścieżki użytkownika — E2E są wolne i kruche
- CI integration — uruchamiaj E2E w headless mode w pipeline
