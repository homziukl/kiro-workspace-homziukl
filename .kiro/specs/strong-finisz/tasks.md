# Plan implementacji — Strong Finisz

> **Język dokumentu:** polski. **Język kodu, nazw plików i identyfikatorów:** angielski.
> **Źródło wymagań:** [`requirements.md`](./requirements.md) (42 wymagania).
> **Źródło projektu technicznego:** [`design.md`](./design.md) (14 sekcji, z mapowaniem wszystkich 42 wymagań).
> **Wzorzec referencyjny:** [`projekt p2r/P2R Skrypt Rainbow V2.9.txt`](../../projekt%20p2r/P2R%20Skrypt%20Rainbow%20V2.9.txt).

## Wprowadzenie

Plan jest podzielony na **7 faz** zgodnie z sekcją 13 dokumentu `design.md`. Każda faza dostarcza użyteczny, demo-ready przyrost funkcjonalności — Faza 1 to już działający dashboard Intraday MVP, Faza 7 to finalizacja produkcyjna.

Implementacja odbywa się w **jednym pliku userscript** `Strong Finisz/strong-finisz.user.js` (JavaScript ES2017+, bez transpilacji, bez bundlera). Testy property-based (fast-check) w standalone Node.js harnessie w `Strong Finisz/tests/`.

### Oznaczenia

- `- [ ]` — zadanie obowiązkowe (implementacja kodu, konfiguracji lub testów podstawowych).
- `- [ ]*` — zadanie opcjonalne (testy dodatkowe, polish, nice-to-have). Można pominąć w wersji MVP i wrócić później.
- `_Wymagania: X, Y.Z_` — odnośniki do numerów wymagań z `requirements.md` (podsekcja 1–42; `Y.Z` oznacza punkt Z wewnątrz Requirement Y).
- `_Design: N.M_` — odnośnik do sekcji projektu (np. `3.2` = Session_Manager w sekcji 3).
- **PBT: PX** — property-based test sprawdzający własność numer X z tabeli `12. Correctness Properties` w `design.md`.

### Jak oznaczać postęp

W Kiro: użyj narzędzia `taskStatus` (dostępne w panelu zadań — kliknij **Start task** przy wybranym punkcie). Alternatywnie, ręcznie edytuj `- [ ]` → `- [x]` dla zadań ukończonych.

### Definicja "skończone" dla fazy (Definition of Done)

Każda faza jest skończona, gdy:

1. Wszystkie zadania obowiązkowe (bez `*`) z danej fazy mają `- [x]`.
2. Skrypt ładuje się bez błędów w konsoli Tampermonkey na `https://fclm-portal.amazon.com/*`.
3. Wszystkie dotychczas napisane testy PBT przechodzą z 500+ runs.
4. Manualny smoke test (jeden widok dla KTW3, dzień + noc, light + dark mode) nie pokazuje regresji względem poprzedniej fazy.

### Mapa ścieżek (pre-filled w Fazie 1)

Ścieżki (function IDs) ustalone w `requirements.md` sekcja "Glossary > Path" i Requirement 3.4 oraz 32:

| Proces | Ścieżka | function ID | processId FCLM |
|---|---|---|---|
| AFE | Induct | `4300034944` | (zgodnie z P2R) |
| AFE | Chuting | `4300008648` | (zgodnie z P2R) |
| AFE | Rebin | `4300034935` | (zgodnie z P2R) |
| P2R | Pack Multis | `4300018879` | `1002991` |
| P2R | Pick P2R | `4300008655` | `1002991` |
| Pick RF | RF Pick | `4300000184` | `1002991` (dedup z Pick P2R) |

---

## Faza 1 — Fundament i Intraday (MVP demo-ready)

**Cel fazy:** działający userscript z widokiem Intraday dla jednego procesu (AFE/P2R/Pick RF) na bieżącej zmianie, z pełnym fetch → parse → TPH calc → tabela operatorów. Brak Top/Bottom, brak sparkline, brak Daily/Weekly — to dochodzi w kolejnych fazach.

**Pokryte wymagania:** 1, 2, 3, 4.1, 4.2, 4.6, 5 (częściowo), 6, 7, 8, 9 (bez Top/Bottom i sparkline), 21, 22, 23, 24, 25 (podstawy), 26, 27, 28, 29 (podstawy), 30, 33, 35 (podstawy).

### Zadania Fazy 1

- [x] 1.1 Utwórz strukturę folderu `Strong Finisz/` z pustym plikiem userscript i katalogiem testów
  - Utwórz `Strong Finisz/strong-finisz.user.js` (pusty IIFE z `'use strict'`).
  - Utwórz katalog `Strong Finisz/tests/` i `Strong Finisz/tests/harness/`.
  - Utwórz `Strong Finisz/README.md` (placeholder, zawartość dopełniona w Fazie 7).
  - **Skończone gdy:** folder istnieje, plik `.user.js` otwiera się w Tampermonkey bez błędów parse'a.
  - _Wymagania: 1.2_
  - _Design: 2.1, 2.3_

- [x] 1.2 Skonfiguruj Tampermonkey metadata block (manifest)
  - Dodaj blok `// ==UserScript== ... // ==/UserScript==` w `strong-finisz.user.js`.
  - Dyrektywy: `@name`, `@namespace`, `@version 1.0.0`, `@description`, `@match https://fclm-portal.amazon.com/*`, `@grant GM_addStyle`, `@grant GM_xmlhttpRequest`, `@grant GM_getValue`, `@grant GM_setValue`, `@connect fclm-portal.amazon.com`, `@run-at document-idle`.
  - **Skończone gdy:** Tampermonkey pokazuje skrypt w liście z prawidłowym @match; manualny test: skrypt aktywuje się tylko na fclm-portal.amazon.com.
  - _Wymagania: 1.1, 1.3, 26.2_
  - _Design: 2.1_

- [x] 1.3 Zaimplementuj `Config_Module` ze stałymi i rejestrami ścieżek
  - W `strong-finisz.user.js` dodaj obiekty `CONFIG`, `PATH_REGISTRY`, `PROCESS_CONFIG`, `SHIFT_CONFIG` z wartościami domyślnymi (patrz Design 5 — PATH_REGISTRY pre-filled z 6 ścieżek z tabeli powyżej).
  - Funkcje: `load()`, `save(section, value)`, `getPathRegistry(process)`, `getShiftConfig(fc)`, `getThresholds()`, `setFC/setProcess/setHorizon/setDate`, `getFCList()`.
  - Fallback FC: `KTW3` jeśli nie wykryto w URL ani w LS.
  - **Skończone gdy:** `Config_Module.load()` zwraca poprawny obiekt z pre-filled PATH_REGISTRY (6 wpisów), a `save/load` round-trip przez GM_setValue działa.
  - _Wymagania: 1.4, 3.3, 3.4, 3.8, 4.7, 6.1, 6.2, 6.4, 8.5, 32.7, 39.3_
  - _Design: 3.1_

- [x] 1.4 Zaimplementuj storage helpers z namespace i envelope
  - Funkcje: `storageGet(key, fallback)`, `storageSet(key, value)`, `storageClearExpired()`.
  - Envelope JSON: `{ schemaVersion: 1, fetchedAt: <ISO>, data: <payload> }`.
  - Wszystkie klucze prefiksowane `STRONG_FINISH_*` (patrz tabela w Design 2.3).
  - `storageClearExpired()` usuwa wpisy cache starsze niż 24h (wyłączone: konfiguracja i `STRONG_FINISH_ARCHIVE_*`).
  - **Skończone gdy:** round-trip `storageSet` → `storageGet` zachowuje typ i strukturę; klucze bez prefiksu są ignorowane; expired cleanup nie usuwa konfiguracji.
  - _Wymagania: 26.3, 26.4, 27_
  - _Design: 2.1.2_

- [x] 1.5 Zaimplementuj `Session_Manager` z heartbeat
  - Funkcje: `start()`, `stop()`, `onFetchResponse(status)`, `getStatus()`.
  - Heartbeat probe: `GET /employee/employeeRoster?warehouseId={FC}&limit=1` co 120 s.
  - Reakcje: 200 → `state='active'` (zielona kropka); 401/403 → `state='expired'` (czerwony banner + link do FCLM); 5xx → `state='degraded'` (pomarańczowy banner).
  - Pauza heartbeat na `visibilitychange=hidden` po 10 min; wznowienie na `visible`.
  - **Skończone gdy:** pierwszy probe po uruchomieniu pokazuje prawidłowy status; wymuszenie 401 (mockiem) pokazuje czerwony banner; visibility pause nie wywołuje kolejnych fetchy.
  - _Wymagania: 1.5, 2.3, 2.4, 33_
  - _Design: 3.2_

- [x] 1.6 Zaimplementuj `Data_Fetcher` (core) z dedup, concurrency i retry
  - Funkcje publiczne: `fetchAll(process, date, horizon, cb)`, `fetchPath(path, date, cb)`, `fetchRoster(fc, cb)`, `invalidateCache(scope)`, `getCacheStats()`.
  - Stan wewnętrzny: `fetchInProgress`, `dedupQueue` (grupowanie po `processId + timeWindow`), `runtimeCache`, `concurrencySlots` (max 4), `queuedTasks`.
  - Retry: exponential backoff `[1000, 2000, 4000]` ms dla HTTP 5xx, max 3 próby.
  - Cache TTL: 300 s dla TPH, 3600 s dla roster.
  - Używa `GM_xmlhttpRequest` z `withCredentials: true`.
  - **Skończone gdy:** dwa równoległe fetche tej samej ścieżki powodują 1 HTTP request (dedup); 4 równoległe fetche różnych ścieżek wykonują się współbieżnie, 5-ty czeka w kolejce; retry na zmockowanym 503 działa z prawidłowym opóźnieniem.
  - _Wymagania: 2.1, 2.2, 2.4, 2.5, 2.6, 3.5, 5.5, 9.4, 30, 32.4, 35_
  - _Design: 3.3_

- [x] 1.7 Zaimplementuj `Roster_Parser` (wzorzec z P2R `parseRosterHTML`)
  - Funkcja: `parse(html)` → `{ [login]: RosterEntry }` gdzie `RosterEntry = { employeeId, login, name, badgeBarcode, supervisorLogin }`.
  - Użyj `DOMParser().parseFromString(html, 'text/html')`; selektor `tr.employee-roster`; pola z `td.*`.
  - Rejekcja rekordów bez `login` lub `employeeId` z logiem `console.warn`.
  - `supervisorLogin` — fallback `null` jeśli kolumny brak.
  - **Skończone gdy:** parser na fixture z prawidłowym HTML rosteru zwraca mapę N operatorów; parser na uszkodzonym rekordzie loguje warn i pomija, ale nie crashuje.
  - _Wymagania: 2.2, 13.1, 13.7, 28_
  - _Design: 3.4_

- [x] 1.8 Zaimplementuj `FCLM_Parser` (wzorzec z P2R `parseUPHFromHTML` + filter functionId)
  - Funkcja: `parse(html, functionId, label)` → `FclmRecord[]` z polami `{ login, empId, timestamp (UTC ISO), units, functionId, label }`.
  - Primary lookup: `doc.getElementById('function-' + functionId)`; fallback: scan wszystkich tabel po `innerHTML.indexOf(functionId)`.
  - Mapowanie `empId → login` przez odwróconą tablicę rosteru (cache `buildReverseRoster()`).
  - Tolerancja pól: nieznane atrybuty ignorowane; brak `login` lub `units` → warn + skip.
  - Normalizacja timestamp: `new Date(raw).toISOString()`.
  - **Skończone gdy:** parser na fixture `fclm-afe-induct.html` zwraca poprawną liczbę rekordów z prawidłowymi loginami; parser z nieznanym `functionId` zwraca pustą tablicę bez błędu.
  - _Wymagania: 28, 32.5_
  - _Design: 3.5_

- [x] 1.9 Zaimplementuj `TPH_Calculator.computePerAssociate` i `classifyStatus`
  - Funkcje: `computePerAssociate(records, shiftBounds, nowOrShiftEnd)` → `AssociateMetric[]`, `classifyStatus(deltaPct, thresholds)` → `'GREEN'|'YELLOW'|'RED'|'N/A'`.
  - Obsługa edge-cases: `TPHshift = 0` → `deltaPct = null`, status `N/A`; operator z < 15 min pracy → `N/A`; brak operatora w danych → pomiń (nie TPH=0).
  - Precyzja: liczby całkowite przy wyświetlaniu, float wewnętrznie.
  - **Skończone gdy:** dla fixture z 3 operatorami (jeden GREEN, jeden RED, jeden < 15 min) funkcja zwraca prawidłowe statusy; wartości TPH zgadzają się z ręcznym obliczeniem.
  - _Wymagania: 7, 8, 21, 22_
  - _Design: 3.6, 5.1_

- [x] 1.10 Zaimplementuj `Shift_Aggregator` z detekcją zmiany i gray zone
  - Funkcje: `detectCurrentShift(now, shiftConfig)`, `getShiftBounds(date, shift, shiftConfig)`, `assignShift(timestampUTC, shiftConfig)`, `aggregate(records, date, shift, process, path)`.
  - Obsługa przejścia przez północ: night shift startujący np. 19:15 jednego dnia i kończący 07:45 następnego należy do `date = dzień startu`.
  - Gray zone rule (deterministyczna): 07:15–07:29 → day; 07:30–07:45 → day; 19:15–19:29 → day; 19:30–19:45 → night.
  - Konfiguracja odrzuca nakładające się okna day/night → komunikat "Granice zmian day i night nie mogą się nakładać".
  - **Skończone gdy:** `assignShift` dla timestamp 23:45 poprawnie przypisuje `night shift` z `date = dzień startu zmiany`; konfiguracja z przecinającymi się oknami jest odrzucana.
  - _Wymagania: 6, 23_
  - _Design: 3.7, 5.3_

- [x] 1.11 Zaimplementuj `Theme_Manager` i CSS-in-JS (dark/light + status colors)
  - Jedno wywołanie `GM_addStyle(CSS_STRING)` przy bootstrapie.
  - CSS custom properties na `:root`: `--sf-fg`, `--sf-bg`, `--sf-bg-panel`, `--sf-border`, `--sf-focus-outline`, `--sf-status-green` (`#27ae60`), `--sf-status-yellow` (`#f39c12`), `--sf-status-red` (`#e74c3c`), `--sf-status-na` (neutral).
  - Klasa `.sf-dark` na `document.body` zmienia wartości. Wartości z tabeli Design 3.16.
  - **BEZ szarych fontów:** `--sf-fg` to `#000` (light) / `#fff` (dark); `font-weight` etykiet ≥ 600, liczby 700–800.
  - Funkcje: `Theme_Manager.init()`, `toggle()`, `isDark()`; stan w `GM_setValue` `STRONG_FINISH_THEME`.
  - **Skończone gdy:** toggle dark/light zmienia `document.body.classList`; tekst jest zawsze czarny lub biały (NIGDY `#888` / `#aaa`); status colors zgodne z Requirement 8.
  - _Wymagania: 8 (kolory statusu), 24 (brak szarych fontów + dark mode), 25 (responsywność — CSS baseline)_
  - _Design: 3.16, 9_

- [x] 1.12 Zaimplementuj `HeaderRenderer` (sticky header)
  - Elementy: `[Strong Finisz]`, dropdown FC, przyciski procesów (AFE / P2R / Pick RF), przyciski horyzontów (Intraday / Dzień / Tydzień / Miesiąc / Rok — ostatnie 4 disabled w Fazie 1), input typu `date`, toggle 🌙 dark, przycisk ↻ refresh.
  - Pasek statusu pod headerem: `● Sesja [active/expired/degraded] HH:MM:SS | ⚡ Cache hit N%`.
  - Sticky: `position: sticky; top: 0; z-index: 9999`.
  - Wszystkie przyciski z `role="button"`, `tabindex="0"`, widoczny focus outline.
  - **Skończone gdy:** header widoczny u góry strony; scroll nie przesuwa headera; toggle dark zmienia motyw całego dashboardu; refresh wywołuje `Data_Fetcher.invalidateCache + fetchAll`.
  - _Wymagania: 3.1, 4.1, 5.1, 5.2, 24, 25.3, 33.3_
  - _Design: 3.14_

- [x] 1.13 Zaimplementuj `IntradayRenderer` — tabela operatorów (BASIC, bez Top/Bottom i sparkline)
  - Tabela z kolumnami: Login, Imię (+ inicjał nazwiska), Manager, Shift, TPH15m, TPHshift, Delta_TPH, Delta_TPH_Pct, Status.
  - Domyślne sortowanie: malejąco po `Delta_TPH_Pct`; klik na nagłówek = re-sort z `aria-sort`.
  - Licznik nad tabelą: `Aktywni: N | GREEN: X | YELLOW: Y | RED: Z`.
  - Sekcja "Zbyt krótki staż na zmianie" dla operatorów `N/A` (Req 22.4) — osobno pod tabelą.
  - Przy > 50 operatorach: paginacja 25/stronę (virtual scroll opcjonalnie w Fazie 6).
  - Anonimizacja: imię = `imię + inicjał nazwiska.` (Req 29.1).
  - **Skończone gdy:** widok Intraday dla bieżącej zmiany KTW3 pokazuje tabelę N wierszy z prawidłowymi metrykami; sortowanie po każdej kolumnie działa; licznik zgadza się z tabelą.
  - _Wymagania: 9.1, 9.2, 9.3, 9.5, 9.6, 22, 29_
  - _Design: 3.15 (IntradayRenderer)_

- [x] 1.14 Zaimplementuj bootstrap `init()` i orchestrację wszystkich modułów
  - Kolejność w `init()`: `storageClearExpired()` → `Config_Module.load()` → `Theme_Manager.init()` → `UI_Renderer.bootstrap()` (root div + header) → `Session_Manager.start()` → `Data_Fetcher.initialFetch()` → `Keyboard_Manager.bind()` (Faza 6, placeholder w Fazie 1).
  - **Placeholdery w Fazie 1** — dla modułów wywoływanych przez `init()` ale implementowanych dopiero później, utwórz puste szkielety: `var Keyboard_Manager = { bind: function(){} };`, `var Telemetry = { record: function(){}, snapshot: function(){return{};} };`, `var Notification_Manager = { notify: function(){} };`. Placeholdery są nadpisywane pełną implementacją w odpowiednich fazach.
  - Wywołanie `init()` na końcu IIFE; `@run-at document-idle` gwarantuje, że DOM gotowy.
  - Timer 60 s w Intraday tylko dla `selectedDate === today` i `currentShift in progress`; pauza na `visibilitychange=hidden`.
  - Matrix obsługi błędów (Req 36) dla tej fazy: sesja wygasła (banner), 5xx (retry + banner), brak danych dla daty (komunikat w widoku).
  - **Skończone gdy:** na świeżo załadowanej stronie FCLM Portal dashboard pojawia się, pobiera dane aktualnej zmiany i renderuje tabelę Intraday dla AFE bez manualnej interakcji; F5 wznawia pracę bez duplikowania DOM; DevTools Console bez błędów `undefined is not a function`.
  - _Wymagania: 1.1, 9.4, 35.2, 36_
  - _Design: 2.1.10, 4_

### Testy PBT Fazy 1

- [x]* 1.15 Napisz PBT harness w `Strong Finisz/tests/harness/`
  - `gm-mock.js` — mock GM_getValue/setValue (in-memory Map) + mock GM_xmlhttpRequest (fixture-driven, konfigurowalny status/body/delay).
  - `dom-mock.js` — minimal jsdom setup dla DOMParser (używany przez parsery).
  - `fclm-fixtures.js` — fixtures HTML: `fclm-afe-induct.html`, `fclm-p2r-pick.html`, `fclm-pick-rf.html`, `roster-ktw3.html`, `fclm-401.html`, `fclm-503.html`, `fclm-empty.html`.
  - `arbitraries.js` — fast-check arbitraries: `fclmRecord`, `associateMetric`, `shiftBounds`, `archiveEntry`.
  - `package.json` w `Strong Finisz/tests/` z dep `fast-check`, skrypt `npm test` = `node --test tests/*.pbt.test.js`.
  - **Skończone gdy:** `npm install && npm test` w `Strong Finisz/tests/` wykonuje się bez błędu (nawet jeśli test plików brak — tylko harness).
  - _Wymagania: 27, 28 (support)_
  - _Design: 12_

- [x]* 1.16 Napisz PBT `tests/roundtrip.pbt.test.js`
  - **Property 1: Cache round-trip** — `storageGet(storageSet(k, v)) === v` dla losowych envelope'ów (schemaVersion, fetchedAt, data).
  - Minimum 500 runs.
  - **Validates: Wymagania 27**
  - _Design: 12 (P1)_

- [x]* 1.17 Napisz PBT `tests/parser.pbt.test.js`
  - **Property 4: Parser order-independence** — permutacje HTML rosteru produkują tę samą strukturę (po sortowaniu po `login`).
  - **Property 5: Parser forward-compatibility** — dodanie nieznanych atrybutów do rekordu nie crashuje parsera i nie zmienia liczby zwróconych rekordów.
  - **Property 14: Parser rejection edge-case** — rekordy bez wymaganych pól są odrzucane, reszta zwrócona (bez crash).
  - Minimum 500 runs każde.
  - **Validates: Wymagania 28**
  - _Design: 12 (P4, P5, P14)_

- [x]* 1.18 Napisz PBT `tests/shift-assignment.pbt.test.js`
  - **Property 12: Shift assignment determinism** — `assignShift(t, cfg) === assignShift(t, cfg)` dla dowolnego losowego `t`; wynik nie zależy od kolejności wywołań.
  - Dodatkowo: gray zone symmetry — timestamp w `[07:15, 07:30)` zawsze `day`; w `[19:30, 19:45]` zawsze `night`.
  - Minimum 500 runs.
  - **Validates: Wymagania 6, 23**
  - _Design: 12 (P12)_

- [x]* 1.19 Napisz PBT `tests/aggregation.pbt.test.js`
  - **Property 6: Intraday sum consistency** — suma `TPH15m` po operatorach × 0.25 h = total units w oknie 15 min zmiany (z tolerancją ε = 0.001).
  - Minimum 500 runs.
  - **Validates: Wymagania 7, 10.2**
  - _Design: 12 (P6)_

- [x] 1.20 Checkpoint Fazy 1 — upewnij się że wszystkie testy przechodzą i dashboard działa
  - Uruchom `npm test` w `Strong Finisz/tests/` — wszystkie zielone (lub pomiń jeśli testy oznaczone `*` nie zaimplementowane).
  - Manualny test na KTW3: zainstaluj userscript w Tampermonkey, otwórz `fclm-portal.amazon.com`, sprawdź że Intraday AFE dla bieżącej zmiany wyświetla dane.
  - Sprawdź dark mode toggle, refresh, session banner (zasymuluj 401 przez DevTools throttling).
  - Ensure all tests pass, ask the user if questions arise.

---

## Faza 2 — Daily, Weekly i Top/Bottom

**Cel fazy:** dodaje dwa nowe horyzonty (Daily, Weekly) z ich logiką agregacji, panele Top 5 / Bottom 5 dla Intraday, drilldown shift-to-shift oraz pełną matrycę obsługi błędów.

**Pokryte wymagania:** 4.3, 4.4, 4.6, 10, 11, 14, 15, 16.1, 16.3, 16.4, 16.5, 19 (częściowo — przygotowanie pod eksport), 36.

### Zadania Fazy 2

- [x] 2.1 Zaimplementuj `DailyRenderer` — dwie karty shift + wiersz porównawczy
  - Dwie karty obok siebie: `Zmiana dzienna` i `Zmiana nocna` dla wybranej daty.
  - Na każdej karcie: TPH15m, TPHshift, Delta_TPH, Delta_TPH_Pct, Status (GREEN/YELLOW/RED), liczba operatorów, suma jednostek.
  - Wiersz porównawczy pod kartami: `Day Delta_TPH_Pct`, `Night Delta_TPH_Pct`, `Różnica (Day − Night)`, strzałka pokazująca która zmiana kończyła mocniej.
  - Brak danych na jednej zmianie → komunikat "Brak danych dla <shift>" + `Porównanie niedostępne`.
  - Brak per-associate breakdown w Daily (Req 4.6).
  - Ramka Plan Attainment (Req 17) jeśli `planTPH` dostępny: zielona ≥ 95%, żółta 85–95%, czerwona < 85%.
  - **Skończone gdy:** wybór `Dzień` w headerze pokazuje dwie karty dla wybranej daty; dane zgadzają się z sumowaniem z Intraday tej zmiany.
  - _Wymagania: 4.3, 10, 15, 17_
  - _Design: 3.15 (DailyRenderer)_

- [x] 2.2 Zaimplementuj `WeeklyRenderer` — heatmap 7 dni × 2 zmiany
  - Tabela 7 wierszy (dni) × 2 kolumny (day, night); każda komórka: TPH15m, TPHshift, Delta_TPH_Pct, kolor statusu.
  - Dodatkowy wiersz `Suma tygodnia` (ostatni) — zagregowane wartości.
  - Dodatkowa kolumna `Suma dnia` (ostatnia) — sumy obu zmian per dzień.
  - `N/A` na neutralnym tle (nie RED) dla komórek bez danych.
  - Wskaźnik WoW w nagłówku widoku: `WoW Delta_TPH_Pct: +X%`, kolor: GREEN (> +1 pp), RED (< −1 pp), YELLOW (reszta), tooltip z wartościami bezwzględnymi.
  - Data dostępna ≤ 90 dni wstecz (limit z Req 5).
  - **Skończone gdy:** wybór `Tydzień` renderuje heatmap 7×2 + suma row/col; kliknięcie komórki wywołuje Shift-to-shift drilldown (task 2.4).
  - _Wymagania: 4.4, 11, 16.1, 16.3, 16.4, 16.5_
  - _Design: 3.15 (WeeklyRenderer)_

- [x] 2.3 Dodaj panele `Top 5 Strong Finishers` i `Bottom 5 Fading` w Intraday
  - Dwa panele obok głównej tabeli (lub pod) — lista top 5 najwyższych dodatnich `Delta_TPH_Pct` i 5 najniższych ujemnych.
  - Każdy wpis: Login, Imię + inicjał, Delta_TPH_Pct, TPH15m, TPHshift.
  - Wykluczenie operatorów `N/A`.
  - Jeśli < 5 operatorów → nagłówek `Top N Strong Finishers` zamiast `Top 5`.
  - Klik na operatora w panelu → podświetlenie wiersza w głównej tabeli (scroll + flash 1 s tło).
  - **Skończone gdy:** panele pokazują poprawny ranking (sprawdzony ręcznie przeciwko sortowanej tabeli); klik podświetla odpowiedni wiersz.
  - _Wymagania: 14_
  - _Design: 3.15 (IntradayRenderer)_

- [x] 2.4 Dodaj drilldown shift-to-shift — klik w kartę Daily prowadzi do Intraday dla tej zmiany
  - W `DailyRenderer` karta zmiany ma handler `onclick`: ustawia `CONFIG.horizon = 'Intraday'`, `CONFIG.shiftOverride = 'day'|'night'`, `CONFIG.date = wybranaData`.
  - Przejście renderuje Intraday pokazujący operatorów wyłącznie tej historycznej zmiany (bez auto-refresh, bo nie `today`).
  - Breadcrumb w headerze: `← Powrót do Dnia` przywracający poprzedni stan.
  - W `WeeklyRenderer`: klik na komórkę dnia → `DailyRenderer` dla tego dnia.
  - **Skończone gdy:** klik na kartę Day w Daily pokazuje listę operatorów tej zmiany; breadcrumb wraca do Daily bez utraty stanu procesu/FC.
  - _Wymagania: 11.5, 15.4_
  - _Design: 3.15_

- [x] 2.5 Zaimplementuj pełną matrycę obsługi błędów w UI
  - Brak danych dla daty: `Brak danych procesu <process> dla <data>` (Req 3.6, 5.6).
  - Część ścieżek procesu bez danych: etykieta `Brak danych` w drilldown per ścieżka (Req 3.7) — placeholder do Fazy 3.
  - HTTP 5xx: pomarańczowy banner "FCLM tymczasowo niedostępny — spróbuję ponownie za 60 sekund" (Req 2.4).
  - HTTP 401/403: czerwony banner "Sesja FCLM wygasła — zaloguj się ponownie…" z przyciskiem (Req 2.3, 33).
  - Timeout per dzień > 30 s: abort + komunikat (Req 35.7).
  - Konfiguracja niepoprawna: komunikaty z Req 6.5, 8.6.
  - **Skończone gdy:** każdy typ błędu z matrycy pokazuje właściwy banner/komunikat, test manualny (force 503 przez DevTools) pokazuje retry z opóźnieniem.
  - _Wymagania: 2.3, 2.4, 3.6, 3.7, 5.6, 6.5, 8.6, 33, 35.7, 36_
  - _Design: 4, 6.2_

### Testy PBT Fazy 2

- [x]* 2.6 Napisz PBT `tests/weekly-sum.pbt.test.js`
  - **Property 7: Weekly sum consistency** — dla losowych 7 dni × 2 zmiany, `sum(weeklyTotal) === sum(dailyTotals)` z tolerancją ε = 0.01.
  - Minimum 500 runs.
  - **Validates: Wymagania 11.3, 11.4**
  - _Design: 12 (P7)_

- [x]* 2.7 Napisz PBT `tests/fetch-idempotence.pbt.test.js`
  - **Property 9: Fetch idempotence** — dwa równoległe `fetchAll(process, date, horizon)` z tym samym kluczem dają identyczny wynik (dedup przez `fetchInProgress + dedupQueue`); licznik HTTP na mocku = 1.
  - Minimum 500 runs.
  - **Validates: Wymagania 30**
  - _Design: 12 (P9)_

- [x] 2.8 Checkpoint Fazy 2 — wszystkie testy PBT zielone, ręczny smoke test Daily + Weekly
  - Uruchom `npm test`, weryfikuj: P1, P4, P5, P6, P7, P9, P12, P14 wszystkie zielone.
  - Manualny test: dla KTW3 wybierz `Dzień` dla wczoraj, sprawdź obie karty; wybierz `Tydzień` dla ostatnich 7 dni, sprawdź heatmap + WoW.
  - Test drilldown: Weekly → klik dnia → Daily → klik shift → Intraday → breadcrumb powrotny.
  - Ensure all tests pass, ask the user if questions arise.

---

## Faza 3 — Pick RF, drilldown ścieżek, Manager Scorecard i Monthly

**Cel fazy:** dodaje Pick RF (z dedup HTTP przeciwko Pick P2R), drilldown per-ścieżka w widokach procesu, sparkline intraday, Manager Scorecard z drilldownem do operatorów, i pełny widok Monthly z progressive loading.

**Pokryte wymagania:** 4.5, 12, 13, 16.2, 16.3, 17, 18, 20, 31, 32, 35.

### Zadania Fazy 3

- [x] 3.1 Zaimplementuj `Path_Aggregator` z inwariantem sum
  - Funkcje: `aggregateByPath(shiftAggregatesPerPath)` → `PathMetrics[]`, `aggregateProcess(pathMetrics)` → `ProcessAggregate`, `getDrilldownState(process)`.
  - Inwariant: `sum(pathMetrics[i].units_15min) === processAggregate.units_15min` (dokładne sumowanie units, tolerancja ε = 0 dla sumy jednostek, ε = 0.001 dla TPH po dzieleniu).
  - Stan drilldown (expand/collapse) per `STRONG_FINISH_DRILLDOWN_<PROCESS>` w LS.
  - **Skończone gdy:** dla 3 ścieżek AFE (Induct, Chuting, Rebin) suma units z `pathMetrics` równa się `processAggregate.units`; drilldown stan persystentny po F5.
  - _Wymagania: 31, 32.6_
  - _Design: 3.9_

- [x] 3.2 Dodaj akordeon drilldown per-ścieżka w `DailyRenderer` i `IntradayRenderer`
  - Pod kartami/tabelą główną: rozwijana sekcja `Drilldown ścieżek` (domyślnie zwinięta, stan persystentny).
  - Dla każdej ścieżki: nazwa, TPH15m, TPHshift, Delta_TPH_Pct, Status (GREEN/YELLOW/RED), units.
  - Ścieżka bez danych: etykieta `Brak danych` (Req 3.7).
  - W Daily drilldown per shift × path; w Intraday drilldown per path (bieżąca zmiana).
  - **Skończone gdy:** rozwinięcie pokazuje wiersze 3 ścieżek AFE z sumującymi się metrykami; sumy zgadzają się z procesem total w karcie głównej.
  - _Wymagania: 31, 3.7_
  - _Design: 3.9, 3.15_

- [x] 3.3 Zaimplementuj `SparklineRenderer` — inline SVG 180×32 px
  - Funkcja: `render(container, sparklinePoints, status)`.
  - SVG polyline w kolorze statusu ostatniego punktu (`--sf-status-green/yellow/red`).
  - Legenda obok: `ostatnie 15 min: X | avg zmiana: Y | trend ↑/→/↓`.
  - Trend kierunek z regresji liniowej z ostatnich 6 punktów (Req 18.3).
  - `< 2 punkty` → `Za mało danych na trend`.
  - Dodaj do `IntradayRenderer` (per shift) i do `TPH_Calculator.computeSparkline` (okna 15-min z krokiem 5-min).
  - **Skończone gdy:** bieżąca zmiana pokazuje sparkline z ~N punktami (N = minut od startu / 5); kierunek trendu wizualnie zgadza się z danymi.
  - _Wymagania: 18_
  - _Design: 3.15 (SparklineRenderer)_

- [x] 3.4 Zaimplementuj `Manager_Aggregator` i `ManagerScorecardRenderer`
  - `Manager_Aggregator.aggregate(associateMetrics, roster)` → `ManagerAggregate[]` grupujący po `supervisorLogin`.
  - Grupa `(brak managera)` na końcu dla operatorów bez supervisora (Req 13.7).
  - `TPH15m_team`, `TPHshift_team`, `Delta_TPH_team`, `Delta_TPH_Pct_team` — ważona agregacja.
  - `ManagerScorecardRenderer`: tabela z kolumnami: Manager Login, Imię managera, Liczba operatorów, Suma jednostek, TPH15m_team, TPHshift_team, Delta_TPH_team, Status, Nowi/N/A.
  - Domyślne sortowanie: malejąco po `Delta_TPH_Pct_team`.
  - Klik wiersza managera → drilldown: lista operatorów tego managera z ich indywidualnymi `Delta_TPH`.
  - **Skończone gdy:** zakładka `Manager Scorecard` pokazuje listę managerów z metrykami zespołowymi; drilldown rozwija operatorów; suma operatorów wszystkich managerów = liczba aktywnych operatorów Intraday.
  - _Wymagania: 13, 22.3_
  - _Design: 3.8, 3.15 (ManagerScorecardRenderer)_

- [x] 3.5 Zaimplementuj `MonthlyRenderer` — kalendarz z 4-concurrent fetch i progressive rendering
  - Siatka kalendarza 28–31 dni × 2 wskaźniki (day + night) — np. każdy dzień jako prostokąt podzielony pionowo na dwie połowy.
  - Kolorowanie połówek: GREEN/YELLOW/RED/N/A na bazie Delta_TPH_Pct per zmiana.
  - Nagłówek: `Miesiąc <NAZWA> <ROK>`, % GREEN/YELLOW/RED dni × zmian, średnia Delta_TPH_Pct, wskaźnik MoM (Req 16.2).
  - Klik dnia → drilldown `DailyRenderer` dla tego dnia.
  - Progressive rendering: pobieraj po 4 dni równolegle (concurrency 4 z `Data_Fetcher`), renderuj dzień natychmiast po zakończeniu jego fetch; spinner z licznikiem `Ładowanie miesiąca — X z 30 dni`.
  - Timeout 30 s per dzień — abort i oznacz dzień jako `Timeout` (Req 35.7).
  - **Skończone gdy:** wybór `Miesiąc` dla bieżącego miesiąca pokazuje kalendarz; dni ładują się progresywnie (nie czeka na wszystkie); MoM delta widoczna w nagłówku; klik dnia otwiera Daily.
  - _Wymagania: 4.5, 12, 16.2, 16.3, 35, 35.4, 35.7_
  - _Design: 3.3, 3.15 (MonthlyRenderer)_

- [x] 3.6 Zaimplementuj dedup HTTP dla Pick P2R + RF Pick w jednym requeście
  - W `Data_Fetcher.fetchAll`: grupuj ścieżki po `processId + timeWindow`. Pick P2R (fn `4300008655`) i RF Pick (fn `4300000184`) mają ten sam `processId=1002991` — jeden `GM_xmlhttpRequest`, dwa parse'y.
  - `FCLM_Parser.parse(html, fnPickP2R, 'Pick P2R')` i `FCLM_Parser.parse(html, fnRFPick, 'RF Pick')` na tym samym HTML.
  - Gdy wybrany proces `Pick RF`: pobiera dane tylko filtrując po `4300000184`; gdy `P2R`: filtruje po `4300008655` i `4300018879` (Pack Multis na osobnym endpoincie — jeśli różny processId, to drugi request).
  - Licznik `Data_Fetcher.getCacheStats().dedupSaves++` dla każdego zaoszczędzonego requestu.
  - **Skończone gdy:** przy aktywacji `P2R` i następnie `Pick RF` bez czyszczenia cache, drugi widok ładuje się z cache (0 nowych HTTP); w DebugPanel widać `dedupSaves > 0`.
  - _Wymagania: 3.5, 32.4, 32.5_
  - _Design: 3.3_

- [x] 3.7 Performance budget enforcement — 30 s timeout per dzień, ostrzeżenie przy 50 MB
  - `Data_Fetcher.fetchPath` wrappuje `GM_xmlhttpRequest` w `setTimeout(30000)` z `abort()` po przekroczeniu.
  - `Telemetry` rejestruje fetch latency p50/p95/p99 (placeholder do Fazy 6).
  - Przed fetchem miesięcznym: estymuj total size (31 dni × ~1.5 MB HTML) > 50 MB → pokaż ostrzeżenie z przyciskiem `Kontynuuj` / `Anuluj`.
  - LS rozmiar: `storageClearExpired()` dodatkowo sprawdza `JSON.stringify(localStorage)` > 5 MB dla cache (nie archive) i czyści najstarsze wpisy.
  - **Skończone gdy:** sztuczny delay > 30 s przerywa fetch i pokazuje komunikat; miesięczny widok dla dużego FC pokazuje ostrzeżenie size budget; LS nie przekracza limitu przeglądarki.
  - _Wymagania: 35_
  - _Design: 3.3, 11_

### Testy PBT Fazy 3

- [x]* 3.8 Napisz PBT `tests/path-sum.pbt.test.js`
  - **Property 8: Path drilldown sum = process total** — dla losowych N ścieżek (1..10), suma `pathMetrics[i].units_15min === processAggregate.units_15min` (dokładna równość jednostek).
  - Minimum 500 runs.
  - **Validates: Wymagania 31.8, 32.6**
  - _Design: 12 (P8)_

- [x] 3.9 Checkpoint Fazy 3 — drilldown, Manager Scorecard, Monthly działają end-to-end
  - Test: Intraday → rozwiń drilldown ścieżek AFE → 3 wiersze, sumy pasują.
  - Test: zakładka Manager Scorecard → lista managerów → drilldown managera → operatorzy.
  - Test: Monthly dla bieżącego miesiąca → progressive loading widoczny → MoM w nagłówku → klik dnia → Daily.
  - Test: P2R → Pick RF bez czyszczenia cache → drugi widok z cache (DebugPanel placeholder pokazuje dedupSaves).
  - Ensure all tests pass, ask the user if questions arise.

---

## Faza 4 — Rok (YTD) i Yearly_Archive z backfillem

**Cel fazy:** rolling archive dziennych agregatów (bez danych per osoba) omijające 90-dniowy limit FCLM, widok YTD (12 miesięcy × 31 dni × 2 zmiany), backfill 90 dni, auto-upsert po każdym fetchu, schema versioning i migracja.

**Pokryte wymagania:** 41, 20 (YoY), 27 (archive round-trip).

### Zadania Fazy 4

- [x] 4.1 Zaimplementuj `Archive_Manager` z idempotent upsert i FIFO eviction 365-dniową
  - Klucz LS: `STRONG_FINISH_ARCHIVE_<FC>` — single JSON blob z polami `{ schemaVersion, entries: [] }`.
  - Funkcje: `upsert(date, shift, process, path, aggregate)`, `read(date, shift, process, path)`, `readRange(startDate, endDate, process)`, `getStats()`, `exportJSON()`, `clear()`, `clearExpired()`, `migrate(entries, fromVersion, toVersion)`.
  - `ArchiveEntry`: `{ date, shift, process, path, units, windowHours, TPHshift, TPH15m, deltaPct, status, associateCount, schemaVersion, writtenAt }` — **BEZ danych per osoba**.
  - Idempotent upsert: `upsert(d, s, p, pth, agg)` wywołany dwa razy nadpisuje tym samym wynikiem (bez duplikatów).
  - FIFO eviction: wpisy starsze niż 365 dni od `today` usuwane przy każdym `upsert` (lub `clearExpired`).
  - Limit rozmiaru: ~2 MB; przy przekroczeniu usuń najstarsze i wyświetl warn.
  - **Skończone gdy:** round-trip `upsert → read` zwraca identyczną wartość; podwójny upsert nie duplikuje; wpis z datą `today - 400 dni` jest usunięty; `getStats()` zwraca coverage i oldestDate.
  - _Wymagania: 41_
  - _Design: 3.10, 5.4_

- [x] 4.2 Dodaj auto-upsert do archive po każdym Daily/Weekly/Monthly fetch
  - W `Shift_Aggregator.aggregate()` lub w warstwie orchestrator: po zakończeniu agregacji `(date, shift, process, path)` wywołaj `Archive_Manager.upsert(...)`.
  - **Tylko poziomy agregacyjne** (shift × proces × ścieżka) — nie per-associate (privacy by design, Req 26).
  - Warunek: upsert tylko dla dat starszych niż bieżący dzień (pomiń dzisiaj — dane niefinalne).
  - Dla Monthly: upsert każdego dnia osobno po zakończeniu jego fetch.
  - **Skończone gdy:** po otwarciu Weekly dla KTW3 archive zawiera 7 nowych wpisów per proces × shift × path; dane per-osoba nie są zapisywane do archive (weryfikacja przez `exportJSON()` — brak pola `login` lub `name`).
  - _Wymagania: 26.1, 41.1, 41.2_
  - _Design: 3.10_

- [x] 4.3 Zaimplementuj `YTDRenderer` — grid 12×31×2
  - Siatka: 12 wierszy (miesiące) × 31 kolumn (dni) × 2 połowy (day/night).
  - Dane: z archive dla `date ∈ [today - 365, today]` — ≤ 90 dni wstecz mogą być też z live fetch (per konfiguracja).
  - Komórki oznaczone 📦 / hatch pattern gdy z archive (nie live).
  - `Brak archiwum` na neutralnym tle dla komórek poza coverage.
  - Nagłówek: `Rok <YYYY>`, % GREEN/YELLOW/RED, średnia Delta_TPH_Pct roku, wskaźnik YoY (porównanie z zeszłym rokiem — dostępny tylko jeśli archive obejmuje > 12 miesięcy).
  - Filtry: tylko day / tylko night / oba; tylko ścieżka X; tylko ze statusem RED.
  - Klik komórki: ≤ 90 dni → live fetch Daily; > 90 dni → modal `Widok z archiwum (tylko agregaty)` bez możliwości drilldown do osób.
  - **Skończone gdy:** po backfillu (task 4.4) widok YTD pokazuje kompletne dane 90 dni; filtrowanie działa; klik dnia z archive pokazuje modal, z live fetch pokazuje Daily.
  - _Wymagania: 4.5 (rok), 20, 41_
  - _Design: 3.15 (YTDRenderer)_

- [x] 4.4 Dodaj przycisk backfill "Wypełnij archiwum z 90 dni" z progress barem
  - Przycisk w panelu konfiguracji (Faza 6) lub w headerze YTD widoku (tymczasowo).
  - Flow: iteruj po `today - 90` do `today - 1`, per proces, per shift, per ścieżka; dla każdego `(date, process)` wywołaj `Data_Fetcher.fetchAll` z `horizon = 'Daily'` i po zakończeniu wywołaj `Archive_Manager.upsert`.
  - Respektuje performance budget: max 4 concurrent fetches, 30 s timeout per dzień, abort jeśli LS size > 2 MB.
  - Progress bar: `Backfill: X / 90 dni | Y / Z ścieżek`.
  - Przycisk `Anuluj` przerywa pętlę (kolejne dni nie są pobierane, już zapisane pozostają).
  - Idempotent — powtórne uruchomienie nie duplikuje wpisów (gwarancja z task 4.1).
  - **Skończone gdy:** przycisk uruchamia backfill; progress bar odświeża się per dzień; po zakończeniu YTD pokazuje 90 dni z kolorami; powtórny backfill nie tworzy duplikatów.
  - _Wymagania: 41.5, 35_
  - _Design: 3.10_

- [x] 4.5 Dodaj sekcję archive do panelu konfiguracji: stats, clear, export
  - W modal konfiguracji: sekcja `Archiwum lokalne` z:
    - `Pokrycie: X / Y dni (ZZ%)` (z `Archive_Manager.getStats()`),
    - `Najstarszy wpis: YYYY-MM-DD`,
    - `Rozmiar: X KB`,
    - przycisk `💾 Eksportuj JSON` (wywołuje `Archive_Manager.exportJSON` + anonimizacja opcjonalna),
    - przycisk `🗑 Wyczyść archiwum` (wymaga potwierdzenia "Czy na pewno? Tego nie można cofnąć"),
    - przycisk `⟲ Migruj schemat` (widoczny tylko gdy wykryta stara wersja).
  - **Skończone gdy:** stats pokazują prawidłowe liczby; export pobiera JSON z poprawną strukturą; clear usuwa archive po potwierdzeniu.
  - _Wymagania: 26.3, 41.6, 19_
  - _Design: 3.10_

### Testy PBT Fazy 4

- [x]* 4.6 Napisz PBT `tests/archive-roundtrip.pbt.test.js`
  - **Property 2: Archive round-trip** — `Archive_Manager.read(upsert(entry)) === entry` dla losowych `ArchiveEntry` (500+ runs).
  - **Property 3: Upsert idempotence** — `upsert(e); upsert(e);` nie duplikuje (stan po 2. wywołaniu = po 1.).
  - **Property 13: FIFO eviction** — wpis z datą `< today - 365` nie jest w `readRange`; wpis z `today - 300` jest.
  - Minimum 500 runs każde.
  - **Validates: Wymagania 41.1, 41.2, 41.3, 27**
  - _Design: 12 (P2, P3, P13)_

- [x] 4.7 Checkpoint Fazy 4 — archive + YTD działają, backfill 90 dni poprawny
  - Uruchom backfill dla KTW3 (test na wczoraj−90), poczekaj na zakończenie.
  - YTD pokazuje 90 dni z kolorami GREEN/YELLOW/RED.
  - Eksport archive JSON pokazuje wszystkie wpisy bez danych per osoba.
  - Powtórny backfill: żadnych nowych wpisów, brak duplikatów (porównaj `getStats().count` przed i po).
  - Migracja schematu: ręczne ustawienie `schemaVersion: 0` w LS → restart skryptu → `migrate()` poprawia do aktualnej wersji.
  - Ensure all tests pass, ask the user if questions arise.

---

## Faza 5 — Anomaly detection i notyfikacje

**Cel fazy:** klasyfikator anomalii statystycznych (z-score z 28-dniowego okna), flagi anomalii ⚠/⭐ w Weekly/Monthly/YTD, filtr "tylko anomalie", desktop notyfikacje z rate-limit, night mute, recurrence logic i historia.

**Pokryte wymagania:** 40, 42.

### Zadania Fazy 5

- [x] 5.1 Zaimplementuj `Anomaly_Classifier` z z-score i edge-case'ami
  - Funkcje: `classify(x, historyWindow, threshold)` → `{ zScore, flag }`, `classifyCell(fc, process, shift, date)` (używa Archive_Manager).
  - Algorytm (Design 3.11, 5.5): zbierz 28 dni przed `date` dla `(fc, process, shift)` z archive; `N < 14` → flag `'N/A-few'`; oblicz μ, σ; `σ === 0` → flag `'N/A-novar'`; `z = (x − μ) / σ`; `z ≤ -threshold` → `'negative'`; `z ≥ threshold` → `'positive'`; reszta → `null`.
  - Próg domyślny: `|z| ≥ 2` (konfigurowalny).
  - **Skończone gdy:** dla okna 28 dni z wariancją, `z = −3` klasyfikuje jako `'negative'`; dla okna z σ = 0 zwraca `'N/A-novar'`; dla 10 dni (< 14) zwraca `'N/A-few'`.
  - _Wymagania: 42_
  - _Design: 3.11, 5.5_

- [x] 5.2 Dodaj flagi anomalii ⚠ / ⭐ do `WeeklyRenderer`, `MonthlyRenderer`, `YTDRenderer`
  - `HeatmapRenderer` dostaje dodatkowy argument `anomalyFlag` — jeśli `'negative'` → ikona ⚠ w prawym górnym rogu komórki; `'positive'` → ⭐; `'N/A-few'` / `'N/A-novar'` → brak ikony (ale tooltip z info).
  - Tooltip przy najechaniu: `Anomalia: z = -2.3 (μ = 5.2%, σ = 1.1%, N = 28 dni)`.
  - Ikony z `role="img" aria-label="Anomalia negatywna"` dla screen readerów.
  - **Skończone gdy:** na losowych komórkach Weekly pojawiają się ikony ⚠ / ⭐; tooltip pokazuje liczby; ikony nie wpływają na kolor statusu (to osobny wymiar).
  - _Wymagania: 42_
  - _Design: 3.15 (HeatmapRenderer), 8_

- [x] 5.3 Dodaj filtr "Pokaż tylko anomalie" w `MonthlyRenderer` i `YTDRenderer`
  - Toggle w headerze widoku: `☐ Tylko anomalie`.
  - Gdy aktywny: komórki bez flagi `'negative'` / `'positive'` są wyblakłe (opacity 0.25) lub ukryte (konfigurowalnie).
  - Licznik `Anomalie: X negatywnych, Y pozytywnych, Z razem` w nagłówku.
  - **Skończone gdy:** filter pokazuje tylko komórki z flagą; licznik odpowiada widocznym ikonom.
  - _Wymagania: 42.5_
  - _Design: 3.15_

- [x] 5.4 Zaimplementuj `Notification_Manager` z rate-limit i night mute
  - Funkcje: `requestPermission(cb)`, `notify({ type, process, shift, title, body, meta })`, `getHistory()`.
  - `requestPermission` wywołana raz przy pierwszym uruchomieniu (z prośbą w in-app modal przed natywnym prompt).
  - Rate-limit: 1 notyfikacja per `(process, shift, type)` w oknie 15 min. State: `Map<key, lastNotifiedAt>` w runtime + LS.
  - Night mute: jeśli `notifyMuteNight === true` i `now.hour ∈ [22, 6]` i `shift === 'night'` → zapisz w historii, ale nie pokazuj (ani in-app, ani desktop).
  - Visibility: `document.visibilityState === 'visible'` → in-app banner (na dole, auto-dismiss 10 s); `hidden` → `new Notification(title, { body })`.
  - **Konfig minimalny w tej fazie** (pełny panel ustawień powstaje w task 6.8): dodaj do `CONFIG` domyślne `{ notifyEnabled: true, notifyMuteNight: false, criticalNotificationPct: -20, rateLimit15Min: true }` — odczytywane z `GM_getValue('STRONG_FINISH_NOTIFY_CONFIG')` z fallbackiem do defaultów. Prosty toggle w headerze (`🔔` on/off) — pełna edycja per-pole w 6.8.
  - **Skończone gdy:** prośba o permisje pojawia się raz; test: wymusz 3 notyfikacje tego samego `(process, shift, type)` w 5 min → tylko 1 pokazana; test z night mute: brak notyfikacji o 23:00 dla night shift; toggle `🔔` w headerze włącza/wyłącza notyfikacje i stan jest trwały po F5.
  - _Wymagania: 40_
  - _Design: 3.12_

- [x] 5.5 Zaimplementuj recurrence logic — notify dopiero na 2. kolejnym cyklu
  - State per `(process, shift, type)`: `redStreakCount`, `lastObservedCycle`.
  - Po każdym cyklu Intraday refresh (60 s): sprawdź warunek krytyczny (np. `deltaPct ≤ -20`); jeśli spełniony → `redStreakCount++`; jeśli nie → `redStreakCount = 0`.
  - `notify()` wywołane dopiero gdy `redStreakCount >= 2` (czyli 2 kolejne cykle 60 s = ~2 minuty pogarszania się).
  - Po notyfikacji: streak zresetowany dopiero po cyklu ze statusem GREEN / YELLOW.
  - **Skończone gdy:** pierwszy cykl RED nie notyfikuje; drugi cykl RED notyfikuje; po cyklu GREEN licznik resetowany.
  - _Wymagania: 40.4_
  - _Design: 3.12_

- [x] 5.6 Zaimplementuj historię notyfikacji (max 50 FIFO)
  - `NotificationRecord`: `{ timestamp, type, process, shift, title, body, shown: boolean, reason?: 'night-mute'|'rate-limit' }`.
  - Przechowywanie: LS klucz `STRONG_FINISH_NOTIF_HISTORY` (JSON array, max 50, FIFO).
  - Preview w DebugPanel (Faza 6, placeholder zakładki `Notyfikacje`).
  - **Skończone gdy:** 60 kolejnych notyfikacji zostawia 50 najnowszych w LS; historia zawiera też wpisy `shown: false` z reason.
  - _Wymagania: 40.6_
  - _Design: 3.12_

### Testy PBT Fazy 5

- [x]* 5.7 Napisz PBT `tests/zscore.pbt.test.js`
  - **Property 10: Z-score math correctness** — dla okna N ≥ 14 z wariancją, `zScore === (x − μ) / σ` z tolerancją ε = 0.0001; dla σ = 0 flag = `'N/A-novar'`; dla N < 14 flag = `'N/A-few'`.
  - Minimum 500 runs.
  - **Validates: Wymagania 42**
  - _Design: 12 (P10)_

- [x]* 5.8 Napisz PBT `tests/rate-limit.pbt.test.js`
  - **Property 11: Notification rate-limit** — w dowolnej sekwencji wywołań `notify` z tym samym kluczem, dwie kolejne `shown: true` są oddzielone ≥ 15 min.
  - Minimum 500 runs.
  - **Validates: Wymagania 40.2**
  - _Design: 12 (P11)_

- [x] 5.9 Checkpoint Fazy 5 — anomalie widoczne, notyfikacje działają z rate-limit i night mute
  - Weryfikuj: Weekly i Monthly pokazują ikony ⚠ / ⭐ na losowych komórkach (jeśli archive ma ≥ 14 dni).
  - Test rate-limit: 3 notyfikacje w 5 min → 1 widoczna.
  - Test night mute: ustaw systemowy clock na 23:00 + night shift → brak desktop notyfikacji, ale wpis w historii.
  - Test recurrence: wymuś 2 cykle RED z mockiem → desktop notyfikacja pojawia się dopiero po drugim.
  - Ensure all tests pass, ask the user if questions arise.

---

## Faza 6 — Bookmarki, A vs B, Multi-FC, Debug panel, a11y polish

**Cel fazy:** bookmarki do ulubionych widoków, porównanie A vs B split-screen, przełącznik wielu FC z walidacją, pełny Debug panel z 6 zakładkami, telemetry, keyboard manager, pełna accessibility, konfigurowalny panel ustawień.

**Pokryte wymagania:** 24, 25, 34, 36 (pełna), 37, 38, 39.

### Zadania Fazy 6

- [x] 6.1 Zaimplementuj `Bookmark_Manager` z dropdown w headerze
  - Funkcje: `add(name, state)`, `remove(id)`, `list()`, `get(id)`, `apply(id)`.
  - `state`: `{ fc, process, horizon, date, filters, drilldownState }` — snapshot pełnego kontekstu.
  - LS klucz: `STRONG_FINISH_BOOKMARKS` (JSON array).
  - Dropdown w headerze (📌): lista zapisanych bookmarków + `+ Zapisz obecny widok` + `⚙ Zarządzaj`.
  - Modal `Zarządzaj`: edycja nazwy, usuwanie, reorder drag-and-drop (opcjonalne, wystarczą strzałki).
  - **Skończone gdy:** dodanie bookmarku z Intraday AFE KTW3 + przejście do Weekly P2R + apply bookmarku przywraca Intraday AFE KTW3 z tym samym stanem filtrów.
  - _Wymagania: 37_
  - _Design: 2.1.7, 3.14_

- [x] 6.2 Zaimplementuj `ComparisonRenderer` — A vs B split-screen
  - Nowy horyzont `Porównaj` albo osobny modal uruchamiany przez przycisk w headerze `⇔ Porównaj`.
  - Użytkownik wybiera dwa bookmarki (A i B) lub dwa konteksty ad-hoc.
  - Layout: podzielony ekran 50/50; po lewej widok A, po prawej widok B (ten sam typ widoku — np. oba Daily lub oba Weekly).
  - Kolumna środkowa: delta metryk (`A.TPH15m − B.TPH15m`, `A.deltaPct − B.deltaPct`, itd.).
  - Schemat kolorów delta: GREEN = A > B (więcej niż +1 pp), RED = A < B (mniej niż −1 pp), YELLOW = ±1 pp.
  - **Skończone gdy:** wybór dwóch bookmarków A i B pokazuje split-screen; delta metryki zgadzają się z ręcznym obliczeniem; kolory odróżniają wyższe/niższe/równe.
  - _Wymagania: 37.3_
  - _Design: 3.15 (ComparisonRenderer)_

- [x] 6.3 Zaimplementuj `FC_Switcher` — dropdown, walidacja, per-FC settings
  - Dropdown w headerze `FC: KTW3 ▾` z listą znanych FC (z `Config_Module.getFCList()`).
  - `+ Dodaj FC` → modal z input `Kod FC` (3–4 litery + cyfra, regex `^[A-Z]{3,4}[0-9]$`).
  - Zmiana FC wywołuje `Data_Fetcher.invalidateCache` i pełny reload widoku.
  - Per-FC settings: `SHIFT_CONFIG`, `PATH_REGISTRY overrides`, `thresholds` — oddzielne klucze LS per FC (`STRONG_FINISH_*_<FC>`).
  - Obsługa 403 na FC: banner `Brak dostępu do FC <X> — skrypt wyłączony dla tego FC` + dropdown pozwala wrócić do poprzedniego FC.
  - **Skończone gdy:** przełączenie z KTW3 na POZ2 wywołuje świeży fetch; ustawienia per FC są odseparowane; 403 dla danego FC pokazuje banner bez crash całego skryptu.
  - _Wymagania: 39_
  - _Design: 2.1.9_

- [x] 6.4 Zaimplementuj `DebugPanel` (Ctrl+Shift+D) z 6 zakładkami
  - Modal wywoływany skrótem `Ctrl+Shift+D` (patrz task 6.6).
  - 6 zakładek:
    1. **Ścieżki** — per ścieżka: fetch time (ms), HTTP status, record count, from-cache? (bool), ostatnia data fetch.
    2. **Surowe odpowiedzi** — preview ostatnich 3 odpowiedzi HTML (max 10 KB każda, scrollowalne `<pre>`) z dropdown wyboru ścieżki.
    3. **Cache** — stan `runtimeCache` (liczba wpisów, łączny rozmiar, hit/miss ratio); przycisk `🗑 Wyczyść runtime cache`; lista kluczy cache z TTL.
    4. **Telemetry** — fetch latency p50/p95/p99, cache hit ratio, retry count, parse errors count, dedup saves count.
    5. **Notyfikacje** — historia z task 5.6 (lista 50, z reason dla `shown: false`).
    6. **Reset** — przyciski `Wyczyść konfigurację`, `Wyczyść cache`, `Wyczyść archiwum`, `Pełny reset` (wszystko) — każdy z potwierdzeniem.
  - **Skończone gdy:** Ctrl+Shift+D otwiera modal; każda zakładka pokazuje swoje dane; reset cache czyści runtimeCache (hit ratio spada do 0%); export podglądu HTML działa.
  - _Wymagania: 34, 36_
  - _Design: 3.15 (DebugPanel)_

- [x] 6.5 Zaimplementuj `Telemetry` — metryki runtime z snapshotami co 10 min
  - Obiekt `Telemetry` z licznikami: `fetchCount`, `fetchLatencies: number[]` (ostatnie 1000), `cacheHits`, `cacheMisses`, `retryCount`, `parseErrors`, `dedupSaves`, `renderCount`, `renderLatencies`.
  - Funkcje: `recordFetch(latencyMs, fromCache)`, `recordRender(latencyMs)`, `recordError(type, details)`, `getSnapshot()` → `{ p50, p95, p99, cacheRatio, ... }`.
  - `setInterval(600000)` wywołuje `console.debug('[Strong Finisz Telemetry]', getSnapshot())` co 10 min — tylko do konsoli dewelopera, NIC nie wysyła na zewnątrz (Req 26.1).
  - Integracja: wywołania `recordFetch` w `Data_Fetcher`, `recordRender` w `UI_Renderer`, `recordError` w parserach.
  - **Skończone gdy:** po 30 min pracy `Telemetry.getSnapshot()` zwraca sensowne liczby; console.debug emituje snapshot co 10 min; p95 latency < 5 s dla typowego fetchu.
  - _Wymagania: 26.1, 34_
  - _Design: 3.15 (DebugPanel), 11_

- [x] 6.6 Zaimplementuj `Keyboard_Manager` — skróty i nawigacja klawiaturą
  - Globalne skróty (bind przez `document.addEventListener('keydown')`):
    - `Ctrl+Shift+D` — otwórz DebugPanel
    - `Ctrl+Shift+R` — wymusz refresh (jak klik ↻)
    - `Ctrl+Shift+T` — toggle dark mode
    - `Ctrl+Shift+E` — eksport JSON (Faza 7)
    - `Ctrl+Shift+B` — otwórz dropdown bookmarków
    - `Ctrl+Shift+/` — pokaż modal z listą wszystkich skrótów
  - Nawigacja w tabelach / siatkach:
    - `↑ ↓` — zmiana wiersza (focus na cell)
    - `← →` — zmiana kolumny
    - `Enter` — aktywacja (sort, drilldown, apply)
    - `Esc` — zamknij modal / cofnij drilldown
  - Tab order: header → horizon → date → main content → footer; każdy interaktywny element ma `tabindex`.
  - **Skończone gdy:** wszystkie skróty działają; nawigacja strzałkami w tabeli Intraday przesuwa focus widocznie; Esc zamyka DebugPanel.
  - _Wymagania: 25, 38_
  - _Design: 2.1.9_

- [x] 6.7 Dodaj pełną accessibility: ARIA roles/labels, skip-link, focus outline, aria-sort
  - `role="table"`, `role="row"`, `role="columnheader"`, `role="cell"` dla tabel.
  - `aria-sort="ascending|descending|none"` na nagłówkach kolumn sortowalnych.
  - `aria-label` dla wszystkich ikon-przycisków (🌙 = "Przełącz motyw ciemny", ↻ = "Odśwież dane", 📌 = "Otwórz bookmarki").
  - Skip-link: `<a href="#sf-main" class="sf-skip-link">Przejdź do głównej treści</a>` jako pierwszy element w root, ukryty dopóki nie focusowany.
  - Focus outline widoczny: `:focus-visible { outline: 2px solid var(--sf-focus-outline); outline-offset: 2px; }`.
  - `role="status"` + `aria-live="polite"` na baneerze sesji (aby screen reader ogłaszał zmianę statusu).
  - Kontrast WCAG AA dla kombinacji `--sf-fg` / `--sf-bg` (min. 4.5:1) — weryfikuj w obu motywach.
  - **Skończone gdy:** test screen readerem (np. NVDA) przeczytuje poprawnie nagłówki kolumn z `aria-sort`; Tab przez dashboard wskazuje widoczny focus; skip-link działa; kontrast spełnia WCAG AA.
  - _Wymagania: 25_
  - _Design: 1.2, 3.16_

- [x] 6.8 Zaimplementuj konfigurowalny panel ustawień (modal)
  - Przycisk `⚙` w headerze otwiera modal z sekcjami:
    - **FC i proces** — lista FC (z FC_Switcher), domyślny proces per FC.
    - **Granice zmian** — edycja `dayStart/dayEnd/nightStart/nightEnd/grayZoneMin` per FC (Req 6.4), walidacja nakładających się okien.
    - **Progi statusów** — edycja `greenPct` (default +5), `redPct` (default −5), walidacja `green > red` (Req 8.5, 8.6).
    - **Próg anomalii** — `anomalyZ` (default 2.0).
    - **Próg notyfikacji krytycznej** — `criticalNotificationPct` (default −20).
    - **Override ścieżek** — dodaj/usuń/przemianuj ścieżki per proces (Req 3.8, 32.7), z walidacją unique functionId.
    - **Plan TPH (fallback)** — ręczny `planTPH` per proces (Req 17.5).
    - **Archiwum** — (z task 4.5).
    - **Notyfikacje** — toggle `Powiadamiaj`, toggle `Night mute`, edycja rate-limit (15 min domyślnie).
  - Każda zmiana zapisywana przez `Config_Module.save(section, value)` po kliku `Zastosuj`.
  - **Skończone gdy:** każde pole konfiguracji zmienia się i jest persystowane po F5; walidacje (nakładanie zmian, green/red) odrzucają nieprawidłowe wartości z komunikatami.
  - _Wymagania: 3.8, 6.4, 8.5, 8.6, 17.5, 32.7, 38.5, 39.3, 40_
  - _Design: 3.1, 11_

### Testy PBT Fazy 6

- [x] 6.9 Checkpoint Fazy 6 — Debug panel, bookmarki, A vs B, multi-FC i keyboard działają
  - Test: Ctrl+Shift+D → 6 zakładek widoczne i wypełnione.
  - Test: dodaj 2 bookmarki → A vs B → split-screen z delta metryk.
  - Test: przełącz FC KTW3 → POZ2 → świeży fetch, ustawienia odseparowane.
  - Test: nawigacja Tab przez cały dashboard → widoczny focus na każdym interaktywnym elemencie.
  - Test konfiguracji: ustaw `greenPct = 3`, zmień na `greenPct = -1` → walidacja odrzuca (< redPct); ustaw `dayStart 07:00, dayEnd 20:00, nightStart 19:00` → odrzucenie (nakładanie).
  - Ensure all tests pass, ask the user if questions arise.

---

## Faza 7 — Finalizacja: eksport, konfiguracja, README, privacy banner

**Cel fazy:** eksport JSON z anonimizacją i walidacją 5 MB, jednorazowy privacy banner, kompletny README, finalna weryfikacja wszystkich testów PBT i manualny test na KTW3 (dzień + noc, light + dark, 1280 + 1920 px).

**Pokryte wymagania:** 19, 26 (finalna weryfikacja), 29, cross-cutting polish.

### Zadania Fazy 7

- [x] 7.1 Zaimplementuj `Export_Manager` — JSON snapshot z anonimizacją i walidacją rozmiaru
  - Funkcje: `exportSnapshot(viewModel, { anonymize: bool })`, `exportArchive({ anonymize: bool })`.
  - Plik: `strong-finisz-<FC>-<process>-<horizon>-<YYYY-MM-DD>-<HHmm>.json`.
  - Zawartość snapshot: `{ exportedAt, fc, process, horizon, date, schemaVersion, data: <surowe dane widoku + agregaty> }`.
  - Anonimizacja (Req 29): `login → USER_<sha256(login)[:8]>`, `name → 'Osoba <index>'`, `empId` usunięty; imię + inicjał pozostają wyłącznie jeśli flag `anonymize=false`.
  - Walidacja rozmiaru: jeśli `JSON.stringify(payload).length > 5 * 1024 * 1024` (5 MB) → komunikat "Eksport przekracza 5 MB — podziel widok na mniejsze zakresy" + przycisk `Eksportuj mimo to` (Req 19.5).
  - Mechanizm pobrania: `new Blob([json], { type: 'application/json' }) → URL.createObjectURL → <a download>.click() → URL.revokeObjectURL`. ŻADNYCH requestów zewnętrznych (Req 19.3, 26.1).
  - **Skończone gdy:** klik `💾 Eksport JSON` pobiera plik z poprawną nazwą; anonimizacja zamienia login/name; eksport 6 MB pokazuje ostrzeżenie; DevTools Network pokazuje 0 outgoing requestów przy eksporcie.
  - _Wymagania: 19, 26.1, 29, 41.6_
  - _Design: 2.1.9_

- [x] 7.2 Jednorazowy privacy banner + potwierdzenie przy pierwszym uruchomieniu
  - Na pierwszym uruchomieniu (gdy brak klucza `STRONG_FINISH_PRIVACY_ACK` w LS): modal blokujący z tekstem:
    > **Strong Finisz — informacja o prywatności**
    >
    > Dashboard przechowuje dane wyłącznie lokalnie w Twojej przeglądarce (Tampermonkey Local Storage). Żadne dane nie są wysyłane na serwery zewnętrzne. Połączenia sieciowe są ograniczone do `fclm-portal.amazon.com` (dyrektywa `@connect`) i używają wyłącznie Twojej aktywnej sesji FCLM.
    >
    > Szczegóły: `projekt p2r/P2R-Privacy-Policy-Assessment.md`.
    >
    > [Rozumiem i akceptuję] [Odrzuć (skrypt zostanie wyłączony dla tej strony)]
  - Akceptacja zapisuje `STRONG_FINISH_PRIVACY_ACK = { acceptedAt: <ISO>, version: '1.0.0' }`.
  - Odrzucenie: ukrywa root, zapisuje `rejected: true` i przy następnych uruchomieniach pokazuje tylko mały banner `Skrypt wyłączony. Kliknij, aby włączyć`.
  - **Skończone gdy:** pierwsze uruchomienie na świeżym LS pokazuje modal; akceptacja jest trwała (F5 nie pokazuje ponownie); odrzucenie ukrywa dashboard.
  - _Wymagania: 26_
  - _Design: 1.2_

- [x] 7.3 Napisz `Strong Finisz/README.md`
  - Sekcje:
    - **O skrypcie** — 1 akapit czym jest Strong Finisz i dla kogo.
    - **Instalacja** — krok po kroku: zainstaluj Tampermonkey → otwórz `strong-finisz.user.js` → kliknij Install.
    - **Pierwsze uruchomienie** — zaloguj się do FCLM Portal → otwórz dowolny widok → zaakceptuj privacy banner → dashboard się pojawi.
    - **Konfiguracja** — gdzie znaleźć panel ustawień, co można zmieniać (krótka lista z task 6.8).
    - **Skróty klawiszowe** — tabela z task 6.6.
    - **Prywatność** — link do `../projekt p2r/P2R-Privacy-Policy-Assessment.md` + krótkie streszczenie (dane lokalnie, @connect tylko fclm, brak telemetrii zewnętrznej).
    - **FAQ / Troubleshooting** — "Sesja wygasła", "Brak danych dla daty", "403 na FC", "Monthly ładuje się długo", "Jak zresetować skrypt" (DebugPanel → Reset).
    - **Rozwój i testy** — jak uruchomić PBT (`cd Strong\ Finisz/tests && npm install && npm test`).
    - **Znane ograniczenia** — 90-dniowy limit FCLM (workaround: archive), brak danych per osoba w archive, Monthly/YTD pamięciożerne.
    - **Licencja i autor** — zgodnie ze standardem repo.
  - **Skończone gdy:** README przeczytany przez kolegę niezaznajomionego z projektem wystarcza do instalacji, uruchomienia i interpretacji danych.
  - _Wymagania: 1, 26_
  - _Design: 1.2_

- [x] 7.4 Finalna weryfikacja: wszystkie testy PBT z 500+ runs, manualny test pełnej matrycy
  - Uruchom `npm test` w `Strong Finisz/tests/` — wszystkie 14 properties (P1–P14) zielone z 500+ runs:
    - P1 round-trip (task 1.16)
    - P2 archive round-trip (task 4.6)
    - P3 upsert idempotence (task 4.6)
    - P4 parser order-independence (task 1.17)
    - P5 parser forward-compat (task 1.17)
    - P6 intraday sum (task 1.19)
    - P7 weekly sum (task 2.6)
    - P8 path sum = process total (task 3.8)
    - P9 fetch idempotence (task 2.7)
    - P10 z-score math (task 5.7)
    - P11 notification rate-limit (task 5.8)
    - P12 shift assignment determinism (task 1.18)
    - P13 FIFO eviction (task 4.6)
    - P14 parser rejection (task 1.17)
  - Manualny test pełnej matrycy na KTW3:
    - Dzień: Intraday + Daily + Weekly + Monthly + YTD × AFE + P2R + Pick RF w light mode, 1920 px.
    - Noc: Intraday + Daily × AFE + P2R + Pick RF w dark mode, 1280 px.
    - Manager Scorecard dzień i noc.
    - Drilldown: Weekly → Daily → Intraday → breadcrumb.
    - Bookmarki: zapisz 3, apply każdego.
    - A vs B: porównaj dzień z wczoraj z dniem sprzed tygodnia.
  - **Skończone gdy:** 14/14 properties zielone z 500 runs; manualna matryca bez regresji, bez błędów w konsoli.
  - _Wymagania: wszystkie 42_
  - _Design: 12, 13 (Fazy)_

- [x] 7.5 Audit cross-cutting: weryfikuj Req 26.2 (tylko @connect fclm-portal) oraz 0 outgoing requestów
  - **Audit manualny manifestu:** otwórz `strong-finisz.user.js`, zweryfikuj że `@connect` ma tylko `fclm-portal.amazon.com` (żadnych innych domen).
  - **Audit DevTools Network:** uruchom skrypt, wykonaj pełny flow (Intraday → Weekly → Monthly → backfill → eksport), w panelu Network filtruj `Other` + exclude `fclm-portal.amazon.com`; licznik powinien pokazać **0**.
  - **Audit LS:** sprawdź `localStorage` w DevTools — wszystkie klucze zaczynają się od `STRONG_FINISH_`.
  - **Audit eksportu:** export JSON z anonimizacją, sprawdź brak `empId`, `name` (pełne), `login` (zamienione na `USER_*`).
  - **Audit kodu:** grep `strong-finisz.user.js` dla `fetch(`, `XMLHttpRequest`, `navigator.sendBeacon`, `new Image(.src`, `document.createElement('script')` — żaden nie powinien wychodzić poza `fclm-portal.amazon.com` (GM_xmlhttpRequest przez manifest egzekwuje @connect).
  - **Skończone gdy:** audit pokazuje 0 outgoing requestów poza fclm-portal.amazon.com we wszystkich flow; wszystkie klucze LS poprawnie zaprefiksowane; eksport anonimizowany bez PII.
  - _Wymagania: 26_
  - _Design: 1.2, 2.1_

- [x] 7.6 Final Definition of Done checklist per faza — przegląd końcowy
  - Dla każdej z faz 1–7 sprawdź:
    - [ ] Wszystkie zadania bez `*` mają `- [x]`.
    - [ ] Testy PBT dla danej fazy przechodzą z 500+ runs (jeśli były w scope fazy).
    - [ ] Smoke test manualny nie pokazuje regresji.
    - [ ] Dokumentacja (README, komentarze w kodzie) aktualna.
  - Zamknij spec — zaktualizuj `.kiro/specs/strong-finisz/` notatką "Release 1.0.0" w `session-context.md` (patrz steering `continuous-learning.md`).
  - Ensure all tests pass, ask the user if questions arise.

---

## Uwagi końcowe

- Zadania oznaczone `- [ ]*` są opcjonalne i można je pominąć w MVP. Dotyczy to głównie testów PBT (które silnie rekomendujemy, ale nie blokują dostarczenia) oraz drobnego polish.
- Każde zadanie odnosi się do konkretnych wymagań i sekcji designu — w razie wątpliwości zajrzyj tam najpierw.
- Checkpointy kończące każdą fazę (`1.20`, `2.8`, `3.9`, `4.7`, `5.9`, `6.9`, `7.6`) są obowiązkowe i blokują przejście do następnej fazy.
- Property-based testy (PBT) używają fast-check i walidują uniwersalne własności z tabeli `12. Correctness Properties` w `design.md`. Unit testy i testy integracyjne nie są w scope tego planu — cała weryfikacja funkcjonalna odbywa się przez manualny smoke test + PBT.
- Ten plan NIE zawiera zadań wdrożeniowych, user training ani gromadzenia feedbacku — to jest workflow tylko dla artefaktów projektowych i kodu.

## Zakończenie workflow

Ten workflow dostarcza wyłącznie artefakty projektowe (`requirements.md`, `design.md`, `tasks.md`). Implementacja jest teraz kolejnym krokiem:

1. Otwórz `tasks.md` w Kiro.
2. Kliknij **Start task** obok pierwszego zadania (`1.1`).
3. Wykonuj zadania sekwencyjnie w ramach każdej fazy.
4. Po ukończeniu fazy wykonaj jej checkpoint i przejdź do następnej.

Powodzenia ze Strong Finiszem 💪
