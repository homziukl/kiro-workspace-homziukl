# Implementation Plan: Direction Advisory Simulator

## Overview

Plan implementacji Direction Advisory Simulator — przeglądarkowej aplikacji HTML/JS do symulacji i walidacji advisory kierunków na site KTW3. Implementacja podzielona na logiczne fazy: od fundamentów (storage, config), przez logikę biznesową (direction map, dashboard, simulator), po UI i integrację z MCP bridges. Każdy task buduje na poprzednich — brak orphaned code.

Stos: vanilla JS (ES modules), vitest + fast-check, Python MCP bridges.

## Tasks

- [x] 1. Scaffold projektu i fundamenty
  - [x] 1.1 Utworzenie struktury katalogów i plików konfiguracyjnych
    - Utwórz katalog `direction-advisory-simulator/` z podkatalogami: `js/`, `css/`, `tests/`, `tests/fixtures/`
    - Utwórz `package.json` z zależnościami: vitest, fast-check (wzorzec z `dea-report/package.json`)
    - Utwórz `vitest.config.js` (wzorzec z `dea-report/vitest.config.js`)
    - Utwórz pusty `index.html` z podstawowym szkieletem HTML (tytuł, charset, viewport, link do CSS, script do bundle)
    - Utwórz `css/style.css` z bazowymi stylami (reset, zmienne kolorów: zielony #27ae60, żółty #f39c12, czerwony #e74c3c, czcionki)
    - _Requirements: 12.1, 12.2, 12.3, 12.5, 12.6_

  - [x] 1.2 Implementacja `storage.js` — localStorage wrapper
    - Zaimplementuj moduł `js/storage.js` z API: `STORAGE_KEYS`, `loadJSON()`, `saveJSON()`, `removeKey()`, `exportAll()`, `importAll()`
    - Obsłuż edge cases: quota exceeded (ostrzeżenie), corrupted JSON (reset do defaults z logowaniem), brak dostępu do localStorage
    - Wszystkie klucze z prefiksem `das_` zgodnie z design
    - _Requirements: 12.4, 1.2_

  - [ ]* 1.3 Testy jednostkowe dla `storage.js`
    - Testuj save/load round-trip, obsługę corrupted data, quota exceeded, brak localStorage
    - _Requirements: 12.4_

- [x] 2. Constraint Configuration — zarządzanie ograniczeniami
  - [x] 2.1 Implementacja `constraint-config.js` — CRUD ograniczeń i walidacja
    - Zaimplementuj moduł `js/constraint-config.js` z API: `PARAM_RANGES`, `DIRECTION_DEFAULTS`, `loadConfig()`, `saveConfig()`, `validateParam()`, `resetToDefaults()`
    - Walidacja zakresów: max_loads_per_hour (1-50), max_cpts_per_hour (1-30), max_chutes_in_use (10-300)
    - `saveConfig()` z wartością poza zakresem NIE zapisuje i zwraca błąd
    - Domyślne wartości: 8, 6, 120
    - Eksport/import konfiguracji jako JSON: `exportConfig()`, `importConfig()`
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6_

  - [ ]* 2.2 Property test: Constraint Validation Range (Property 1)
    - **Property 1: Constraint Validation Range**
    - Dla dowolnego parametru i wartości, `validateParam()` zwraca `valid: true` wtw gdy wartość w zakresie. `saveConfig()` z wartością poza zakresem nie zmienia stored config.
    - **Validates: Requirements 1.3, 1.4**

  - [ ]* 2.3 Property test: Constraint Config Round-Trip (Property 2)
    - **Property 2: Constraint Config Round-Trip**
    - Dla dowolnego valid ConstraintConfig, export→import i save→load dają identyczny obiekt.
    - **Validates: Requirements 1.2, 1.6**

  - [x] 2.4 Implementacja presetów — `loadPresets()`, `savePreset()`, `deletePreset()`, `applyPreset()`
    - Presety zapisywane w localStorage pod kluczem `das_constraint_presets`
    - Minimum 10 presetów, UUID jako ID, timestamp created/updated
    - Przy starcie aplikacji ładuj ostatnio używany preset lub defaults
    - _Requirements: 20.1, 20.2, 20.3, 20.4, 20.5_

  - [ ]* 2.5 Testy jednostkowe dla presetów
    - Testuj CRUD presetów, limit 10, auto-load ostatniego presetu
    - _Requirements: 20.1, 20.2, 20.3, 20.4, 20.5_

- [-] 3. Direction Name Mapping — słownik kierunków
  - [x] 3.1 Implementacja `direction-map.js` — CRUD i wyszukiwanie
    - Zaimplementuj moduł `js/direction-map.js` z API: `loadMap()`, `saveMap()`, `addEntry()`, `updateEntry()`, `deleteEntry()`
    - Wyszukiwanie: `searchDirections(query)` przeszukuje wszystkie pola (skeds_name, crisp_name, ssp_route, stem_stacking_filter, display_name)
    - `findByField()`, `getUnmappedEntries()` — wpis unmapped gdy co najmniej jedno pole systemowe jest null
    - `addEntry()` odrzuca wpis gdy WSZYSTKIE pola nazw są null
    - Eksport/import: `exportMap('json')`, `exportMap('csv')`, `importMap(json)`
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.7, 2.8_

  - [ ]* 3.2 Property test: Direction Entry Round-Trip (Property 3)
    - **Property 3: Direction Entry Round-Trip**
    - Dla dowolnej listy DirectionEntry, export→import i save→load zachowują wszystkie wpisy i pola.
    - **Validates: Requirements 2.3, 2.7**

  - [ ]* 3.3 Property test: Direction Search Completeness (Property 4)
    - **Property 4: Direction Search Completeness**
    - Dla dowolnego wpisu i dowolnej non-null wartości pola, `searchDirections()` zwraca ten wpis w wynikach.
    - **Validates: Requirements 2.4, 6.1**

  - [ ]* 3.4 Property test: Unmapped Detection (Property 5)
    - **Property 5: Unmapped Detection and Entry Validation**
    - `getUnmappedEntries()` zawiera wpis wtw gdy co najmniej jedno pole systemowe jest null. `addEntry()` odrzuca wpis gdy WSZYSTKIE pola null.
    - **Validates: Requirements 2.5, 2.8**

  - [x] 3.5 Implementacja auto-discovery — `mergeFromSTEM()`, `mergeFromVinyaas()`, `mergeFromSSP()`, `detectNewDirections()`
    - Merge dodaje nowe wpisy, uzupełnia puste pola, NIGDY nie nadpisuje ręcznych mapowań
    - `detectNewDirections()` zwraca kierunki nieobecne w mapie
    - _Requirements: 2.6, 8.1, 8.2, 8.3, 8.4, 8.5_

  - [ ]* 3.6 Property test: Auto-Discovery Merge Invariant (Property 6)
    - **Property 6: Auto-Discovery Merge Invariant**
    - Merge dodaje nowe, uzupełnia puste, NIGDY nie nadpisuje ręcznych pól.
    - **Validates: Requirements 2.6, 8.2, 8.3, 8.4**

- [x] 4. Checkpoint — Ensure all tests pass
  - Uruchom `npm test` w katalogu `direction-advisory-simulator/`. Upewnij się że wszystkie testy przechodzą. Zapytaj użytkownika jeśli pojawią się pytania.

- [-] 5. MCP Client i Dashboard — pobieranie i agregacja danych
  - [x] 5.1 Implementacja `mcp-client.js` — warstwa komunikacji MCP
    - Zaimplementuj moduł `js/mcp-client.js` z API: `MCP_SOURCES`, `configureMCP()`, `fetchSSPLoads()`, `fetchSSPGateDirections()`, `fetchSSPSummary()`, `fetchSTEMRules()`, `fetchSTEMSummary()`, `fetchForesightProjections()`, `fetchForesightSFStats()`, `fetchVinyaasStackingFilters()`, `fetchQuickSightConstraints()`, `fetchSKEDSSchedule()`
    - Fallback mode: `setManualData(source, jsonData)` — ręczne wklejanie JSON gdy MCP niedostępny
    - Logowanie wywołań w konsoli: `[DAS][{source}] {tool} — {duration} — {status}`
    - Konfigurowalny timeout (domyślnie 30s), `getLastRefreshTimestamps()`
    - ⚠️ UWAGA: MCP client w przeglądarce to warstwa abstrakcji — rzeczywiste wywołania MCP wykonuje Kiro, a klient przechowuje dane. Zaimplementuj jako data store z metodami set/get i opcjonalnym fetch przez window.postMessage lub manual paste.
    - _Requirements: 13.1, 13.2, 13.3, 13.4, 13.5_

  - [x] 5.2 Implementacja `dashboard.js` — agregacja danych i walidacja ograniczeń
    - Zaimplementuj moduł `js/dashboard.js` z API: `refreshAllData()`, `computeHourlyMetrics()`, `validateConstraints()`, `getConstraintStatus()`, `detectNewDirections()`, `getMetricsSummary()`
    - `getConstraintStatus(value, limit)`: green (<80%), yellow (80-100%), red (>100%)
    - `computeHourlyMetrics()`: grupowanie loadów po CPT/SDT per godzina, zliczanie unikalnych CPT, chutów z przypisaniem
    - `validateConstraints()`: porównanie metryk z config, generowanie listy violations
    - `detectNewDirections()`: porównanie SSP routes i STEM filters z Direction_Name_Map, generowanie alertów
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 9.1, 9.2, 9.3, 10.1, 10.2, 10.3, 10.4, 19.1, 19.2_

  - [ ]* 5.3 Property test: Constraint Status Classification (Property 7)
    - **Property 7: Constraint Status Classification**
    - `getConstraintStatus()` zwraca green/yellow/red zgodnie z progami 80%/100%. `getSlotColor()` zwraca kolor najgorszej metryki.
    - **Validates: Requirements 3.3, 3.4, 3.5, 4.4, 16.3**

  - [ ]* 5.4 Property test: Hourly Metrics Computation (Property 8)
    - **Property 8: Hourly Metrics Computation**
    - `computeHourlyMetrics()` poprawnie grupuje loady per godzina, zlicza unikalne CPT, suma loadów = total input.
    - **Validates: Requirements 3.2, 9.2**

  - [ ]* 5.5 Property test: New Direction Detection (Property 16)
    - **Property 16: New Direction Detection**
    - `detectNewDirections()` zwraca dokładnie te kierunki, które NIE istnieją w Direction_Name_Map.
    - **Validates: Requirements 19.1, 19.2**

  - [ ]* 5.6 Testy jednostkowe dla `mcp-client.js`
    - Testuj timeout handling, fallback mode, logowanie, manual data paste
    - _Requirements: 13.2, 13.3, 13.4, 13.5_

- [-] 6. Simulation Engine — symulacja what-if
  - [x] 6.1 Implementacja `simulator.js` — silnik symulacji
    - Zaimplementuj moduł `js/simulator.js` z API: `createSimulation()`, `addDirection()`, `removeDirection()`, `computeSimulatedState()`, `validateSimulation()`, `resetSimulation()`
    - Batch: `addMultipleDirections()` — dodanie wielu kierunków naraz
    - Estymacja: `estimateDirectionRequirements()` — szacowanie na podstawie danych historycznych (średnia loadów)
    - Historia: `saveSimulationToHistory()`, `loadSimulationHistory()`, `loadSimulationFromHistory()`, `deleteSimulationFromHistory()`, `clearSimulationHistory()`
    - Historia max 20 wpisów (FIFO eviction)
    - `computeSimulatedState()` NIE mutuje base_slots — tworzy nowe obiekty
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 14.1, 14.2, 14.3, 14.4, 15.1, 15.2, 15.3_

  - [ ]* 6.2 Property test: Simulation State Computation (Property 9)
    - **Property 9: Simulation State Computation**
    - `computeSimulatedState()` dodaje loads/cpts/chutes z kierunku do base slot. `exceeded_by = actual - limit`.
    - **Validates: Requirements 5.1, 5.3**

  - [ ]* 6.3 Property test: Simulation PASS/FAIL (Property 10)
    - **Property 10: Simulation PASS/FAIL Correctness**
    - `validateSimulation()` zwraca PASS wtw gdy żadna metryka nie przekracza limitu.
    - **Validates: Requirements 5.2**

  - [ ]* 6.4 Property test: Batch Simulation Commutativity (Property 11)
    - **Property 11: Batch Simulation Commutativity**
    - `addMultipleDirections()` daje ten sam wynik co sekwencyjne `addDirection()` w dowolnej kolejności.
    - **Validates: Requirements 5.4**

  - [ ]* 6.5 Property test: Simulation Isolation (Property 12)
    - **Property 12: Simulation Isolation**
    - `base_slots` nie są mutowane. Po `resetSimulation()` stan symulowany = stan bazowy.
    - **Validates: Requirements 5.6, 5.7**

  - [ ]* 6.6 Property test: Simulation History Round-Trip (Property 13)
    - **Property 13: Simulation History Round-Trip and Capacity**
    - Save→load daje identyczny record. Historia nigdy nie przekracza 20 wpisów.
    - **Validates: Requirements 14.1, 14.2**

  - [ ]* 6.7 Property test: Direction Estimation (Property 14)
    - **Property 14: Direction Estimation from History**
    - `estimateDirectionRequirements()` zwraca średnią arytmetyczną historycznych loadów (zaokrągloną).
    - **Validates: Requirements 15.3**

- [x] 7. Checkpoint — Ensure all tests pass
  - Uruchom `npm test` w katalogu `direction-advisory-simulator/`. Upewnij się że wszystkie testy przechodzą. Zapytaj użytkownika jeśli pojawią się pytania.

- [-] 8. Timeline, Report i Export — wizualizacja i eksport danych
  - [x] 8.1 Implementacja `timeline.js` — oś czasu godzinowa
    - Zaimplementuj moduł `js/timeline.js` z API: `renderDayTimeline()`, `renderMultiDayTimeline()`, `aggregateTo4HourBlocks()`, `getSlotColor()`, `renderTooltip()`
    - Widok 1-dniowy: 24 sloty godzinowe z kolorami green/yellow/red
    - Widok 3-dniowy: bloki 4-godzinne z zagregowanymi metrykami (max z 4 slotów)
    - Tooltip z detalami: lista loadów, CPT, kierunków, chutów
    - Symulowane dane wyświetlane obok rzeczywistych z wizualnym rozróżnieniem (przerywana linia)
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 5.5, 16.1, 16.2, 16.3, 16.4_

  - [ ]* 8.2 Property test: Four-Hour Block Aggregation (Property 15)
    - **Property 15: Four-Hour Block Aggregation**
    - `aggregateTo4HourBlocks()` zwraca blok z max loads, max cpts, max chutes z 4 slotów.
    - **Validates: Requirements 16.2**

  - [x] 8.3 Implementacja `report.js` — generowanie raportów HTML
    - Zaimplementuj moduł `js/report.js` z API: `generateConstraintReport()`, `copyReportToClipboard()`, `saveReportAsFile()`
    - Raport zawiera: datę, konfigurację ograniczeń, stan per godzina, listę naruszeń
    - Naruszenia oznaczone czerwonym kolorem z opisem: "Godzina [X]: [metryka] = [wartość] > limit [limit]"
    - Symulowane naruszenia z markerem "(symulacja)"
    - Kopiowanie do clipboard w formacie HTML
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

  - [ ]* 8.4 Property test: Report Contains Violations (Property 17)
    - **Property 17: Report Contains Violations**
    - Raport HTML zawiera godzinę naruszenia, nazwę metryki, wartość i limit. Symulowane naruszenia mają marker "(symulacja)".
    - **Validates: Requirements 7.1, 7.2, 7.3**

  - [x] 8.5 Implementacja `export.js` — eksport CSV/JSON/HTML
    - Zaimplementuj moduł `js/export.js` z API: `exportMetricsCSV()`, `exportSimulationCSV()`, `exportDirectionMapCSV()`, `exportDirectionMapJSON()`, `downloadFile()`, `generateFilename()`
    - Nazwy plików: `{siteCode}_{type}_{YYYY-MM-DD}.{ext}` (np. `KTW3_constraints_2025-07-15.csv`)
    - _Requirements: 17.1, 17.2, 17.3, 17.4_

  - [ ]* 8.6 Property test: Export Filename Convention (Property 18)
    - **Property 18: Export Filename Convention**
    - `generateFilename()` generuje string pasujący do wzorca `{siteCode}_{type}_{YYYY-MM-DD}.{ext}`.
    - **Validates: Requirements 17.4**

- [x] 9. Checkpoint — Ensure all tests pass
  - Uruchom `npm test` w katalogu `direction-advisory-simulator/`. Upewnij się że wszystkie testy przechodzą. Zapytaj użytkownika jeśli pojawią się pytania.

- [-] 10. UI Layer — interfejs użytkownika
  - [x] 10.1 Implementacja `index.html` — główny layout i panele UI
    - Zbuduj kompletny layout HTML z sekcjami: summary bar (gauge'e ograniczeń), timeline (oś czasu), panel symulacji, panel mapowania kierunków, panel konfiguracji, panel alertów, panel historii
    - Interfejs w języku polskim z terminami technicznymi po angielsku
    - Karty (cards), formularze, przyciski — konwencje z `dea-report/`
    - Summary bar z progress barami: aktualny stan vs limit, procent wykorzystania, kolory green/yellow/red
    - Pulsująca animacja CSS dla wskaźników >100%
    - Wskaźnik symulowany "(sim)" obok rzeczywistego gdy symulacja aktywna
    - _Requirements: 12.1, 12.2, 12.5, 12.6, 18.1, 18.2, 18.3, 18.4, 18.5, 18.6_

  - [x] 10.2 Implementacja `app-entry.js` — entry point i wiring modułów
    - Utwórz `js/app-entry.js` jako entry point — re-eksport wszystkich modułów (wzorzec z `dea-report/js/app-entry.js`)
    - Podłącz event listenery: "Odśwież dane", "Generuj raport", "Reset symulacji", "Eksport", "Pobierz z systemów"
    - Inicjalizacja: załaduj config, direction map, ostatni stan z localStorage
    - Obsługa panelu symulacji: formularz dodawania kierunku z wyszukiwarką (dropdown z Direction_Name_Map)
    - Obsługa panelu konfiguracji: formularz edycji ograniczeń, presety, eksport/import
    - Obsługa panelu mapowania: tabela kierunków, wyszukiwanie, CRUD, auto-discovery
    - Obsługa panelu alertów: lista nowych/niezmapowanych kierunków z przyciskiem "Dodaj do mapy"
    - Obsługa panelu historii: lista symulacji, załaduj/usuń
    - Przełączanie widoku: 1 dzień / 3 dni
    - Wybór dnia: dzisiaj / jutro / pojutrze
    - _Requirements: 3.1, 4.6, 5.5, 6.1, 6.2, 6.3, 6.4, 7.4, 7.5, 9.4, 10.4, 14.2, 14.3, 14.4, 15.1, 15.4, 16.1, 16.4, 19.3, 19.4, 22.5_

  - [x] 10.3 Utworzenie `das-bundle.js` — zbundlowany plik do użycia z file://
    - Utwórz skrypt bundlujący lub ręcznie zbundluj moduły do jednego pliku `js/das-bundle.js`
    - Wzorzec z `dea-report/js/dea-bundle.js` — re-eksport jako globalny obiekt DAS
    - _Requirements: 12.2_

- [-] 11. Nowe MCP Bridges — QuickSight i SKEDS
  - [x] 11.1 Implementacja QuickSight MCP Bridge (`mcp-bridges/quicksight/mcp_bridge_quicksight.py`)
    - Utwórz nowy MCP bridge w katalogu `mcp-bridges/quicksight/`
    - Wzorzec Session Bridge: Python + mcp + httpx + browser-cookie3 + beautifulsoup4
    - Tool: `quicksight_get_constraints` — pobiera constrainty z dashboardu QuickSight
    - Input: `{ site_code, dashboard_id? }`, Output: `{ max_loads_per_hour, max_cpts_per_hour, max_chutes_in_use, source_dashboard, fetch_timestamp }`
    - Auth: cookies z Firefox (browser-cookie3), wzorzec z `mcp-bridges/ssp/mcp_bridge_ssp.py`
    - _Requirements: 21.1, 21.2, 21.6, 21.7, 1.7_

  - [x] 11.2 Implementacja SKEDS MCP Bridge (`mcp-bridges/skeds/mcp_bridge_skeds.py`)
    - Utwórz nowy MCP bridge w katalogu `mcp-bridges/skeds/`
    - Wzorzec Session Bridge: Python + mcp + httpx + browser-cookie3 + beautifulsoup4
    - Tool: `skeds_get_schedule` — pobiera harmonogram kierunków
    - Input: `{ site_code, date_start?, date_end? }`, Output: lista `{ direction_name, start_datetime, end_datetime, planned_loads, status }`
    - Tool: `skeds_get_directions` — pobiera listę znanych kierunków
    - Input: `{ site_code }`, Output: lista `{ direction_name, destination, carrier, frequency }`
    - Auth: cookies z Firefox (browser-cookie3)
    - _Requirements: 22.1, 22.2, 22.7_

- [-] 12. Integracja MCP z UI — podłączenie danych do interfejsu
  - [x] 12.1 Podłączenie QuickSight do panelu konfiguracji
    - Przycisk "Pobierz z QuickSight" w panelu konfiguracji wywołuje `fetchQuickSightConstraints()`
    - Wyświetl pobrane wartości obok aktualnych — operator porównuje i akceptuje
    - Timestamp ostatniego pobrania z QuickSight
    - Fallback: ostrzeżenie "QuickSight niedostępny — używam lokalnych wartości"
    - _Requirements: 21.2, 21.3, 21.4, 21.5, 21.7_

  - [x] 12.2 Podłączenie SKEDS do panelu harmonogramu
    - Przycisk "Pobierz ze SKEDS" pobiera harmonogram kierunków
    - Panel "Harmonogram SKEDS" z listą kierunków i statusem: nowy / zmapowany / aktywny
    - Automatyczne tworzenie wpisów w Direction_Name_Map dla nowych kierunków ze SKEDS
    - Jednoklikowe dodanie kierunku ze SKEDS do symulacji (auto-fill godziny i loadów)
    - Alert z sugestią mapowania gdy nazwa SKEDS różni się od SSP
    - Fallback: ostrzeżenie "SKEDS niedostępny" + ręczne wprowadzenie
    - _Requirements: 22.2, 22.3, 22.4, 22.5, 22.6, 22.8_

  - [x] 12.3 Podłączenie SSP, STEM, Foresight do dashboardu
    - Przycisk "Odśwież dane" pobiera równolegle z SSP, STEM, Foresight (Promise.allSettled)
    - Wyświetlenie metryk per godzina, mapowania gate→kierunek, podsumowania STEM
    - Dane Foresight: WIP per chute, projekcje wolumenów, obciążenie sortera
    - Obsługa błędów: ostrzeżenie per źródło, kontynuacja z pozostałymi
    - Timestamp ostatniego odświeżenia per źródło
    - _Requirements: 3.1, 3.6, 3.7, 9.1, 9.4, 9.5, 10.1, 10.4, 10.5, 11.1, 11.2, 11.3, 11.4, 11.5_

  - [ ]* 12.4 Testy integracyjne z mockami MCP
    - Testuj odświeżenie danych z SSP + STEM + Foresight (mocki)
    - Testuj obsługę błędu jednego źródła (graceful degradation)
    - Testuj auto-discovery z Vinyaas i STEM
    - Testuj pobieranie constraintów z QuickSight (mock)
    - Testuj pobieranie harmonogramu ze SKEDS (mock)
    - _Requirements: 3.1, 3.6, 8.1, 9.5, 10.5, 11.5, 21.2, 22.2_

- [-] 13. Fixture danych testowych
  - [x] 13.1 Utworzenie `tests/fixtures/sample-data.js` z danymi testowymi
    - Przykładowe dane SSP (loady z CPT, routes, statusy)
    - Przykładowe dane STEM (sortation rules, chute assignments)
    - Przykładowe dane Foresight (projections, SF stats)
    - Przykładowe dane QuickSight (constrainty)
    - Przykładowe dane SKEDS (harmonogram kierunków)
    - Przykładowa Direction_Name_Map z kilkoma wpisami
    - Przykładowa ConstraintConfig
    - Generatory fast-check (arbConstraintConfig, arbDirectionEntry, arbHourlySlot, arbSimulatedDirection) — zgodnie z design
    - _Requirements: 13.2_

- [x] 14. Final checkpoint — Ensure all tests pass
  - Uruchom `npm test` w katalogu `direction-advisory-simulator/`. Upewnij się że WSZYSTKIE testy przechodzą (property-based i unit). Zapytaj użytkownika jeśli pojawią się pytania.

## Notes

- Taski oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każdy task referencuje konkretne requirements dla traceability
- Checkpointy (4, 7, 9, 14) zapewniają inkrementalną walidację
- Property tests weryfikują uniwersalne właściwości poprawności (18 properties z design.md)
- Unit tests weryfikują konkretne przykłady i edge cases
- MCP bridges (task 11) mogą być implementowane równolegle z UI (task 10)
- Task 13 (fixtures) może być realizowany wcześniej jeśli potrzebny do testów — generatory fast-check warto mieć od początku
- Kolejność budowania: storage → config → direction map → mcp client → dashboard → simulator → timeline/report/export → UI → MCP bridges → integracja
