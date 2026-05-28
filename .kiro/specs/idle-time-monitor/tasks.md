# Plan Implementacji: Idle Time Monitor (Tampermonkey Userscript)

## Przegląd

Implementacja skryptu Tampermonkey monitorującego idle time pracowników na fclm-portal.amazon.com. Podejście przyrostowe: najpierw logika biznesowa (testowalna w Node.js), potem warstwa danych (BMI + FCLM), następnie UI z wykresami, na końcu integracja i wiring. Vanilla JS IIFE, bez frameworków.

## Zadania

- [x] 1. Inicjalizacja projektu i wyekstrahowana logika biznesowa
  - [x] 1.1 Utworzenie struktury projektu i konfiguracji
    - Utworzyć katalog `Idle Time/` z plikami: `package.json` (devDependencies: vitest, fast-check), `vitest.config.js`, `src/logic.js`, `src/logic.test.js`, `test/properties.test.js`, `test/unit.test.js`
    - Skonfigurować vitest do uruchamiania testów z `src/` i `test/`
    - _Wymagania: 21.1–21.7 (struktura skryptu)_

  - [x] 1.2 Implementacja Shift Detector — czyste funkcje
    - W `src/logic.js` zaimplementować: `getCurrentShift(hour, minute)`, `isBreakTime(hour, minute, shiftType)`, `getShiftBounds(shiftType)`
    - Definicje przerw: Day [10:15-10:30, 13:00-13:30, 16:15-16:30], Night [21:00-21:15, 23:00-23:30, 03:45-04:00]
    - Granice zmian: Day [7:00, 17:30), Night [18:30, 5:00), Between = reszta
    - _Wymagania: 6.1, 6.2, 6.3, 6.4_

  - [ ]* 1.3 Testy właściwości — Property 3: Shift detection time boundaries
    - **Property 3: Shift detection time boundaries**
    - Dla dowolnej pary (hour, minute) wynik `getCurrentShift` musi być dokładnie jednym z: "day", "night", "between". Kategorie wzajemnie wykluczające się i wyczerpujące.
    - **Waliduje: Wymagania 6.1, 6.2**

  - [ ]* 1.4 Testy właściwości — Property 4: Break time classification
    - **Property 4: Break time classification**
    - `isBreakTime(time, shiftType)` zwraca true wtw gdy czas wpada w jedno z okien przerw danej zmiany. Day i Night mają po 3 okna, łącznie 60 min każda.
    - **Waliduje: Wymagania 6.3, 6.4**

  - [x] 1.5 Implementacja Process Group logic — czyste funkcje
    - W `src/logic.js` zaimplementować: `deduplicateWorkers(workers)`, `disambiguateSharedId(workerLogin, allGroupData)`, `classifyWorkerToGroup(functionId, otherFunctionIds)`
    - Disambiguation: 4300008655 → Pack P2R domyślnie, Pack SM jeśli worker ma też inne ID Pack SM
    - _Wymagania: 8.3, 8.4, definicja Process Groups_

  - [ ]* 1.6 Testy właściwości — Property 1: Process Group deduplication
    - **Property 1: Process Group deduplication**
    - Dla dowolnego zestawu workerów z powtórzeniami loginów, `deduplicateWorkers()` zwraca unikalne loginy, count(result) <= count(input).
    - **Waliduje: Wymagania 8.3**

  - [ ]* 1.7 Testy właściwości — Property 2: Function ID 4300008655 disambiguation
    - **Property 2: Function ID 4300008655 disambiguation**
    - Worker z 4300008655 + inne Pack SM ID → "Pack SM"; worker z samym 4300008655 → "Pack P2R".
    - **Waliduje: Wymagania 8.4**

  - [x] 1.8 Implementacja Severity, Alert, Offender logic
    - W `src/logic.js` zaimplementować: `getSeverityColor(durationMin)`, `checkAlertLevel(durationMin, warningThreshold, criticalThreshold)`, `sortOffenders(employees, maxCount)`
    - Severity: <3 min → green, 3-6 → orange, >=6 → red
    - Offenders: sortowanie desc po meanDurationMs, limit do maxCount (15)
    - _Wymagania: 1.7, 4.1, 4.3, 15.1_

  - [ ]* 1.9 Testy właściwości — Property 5: Offender table ordering
    - **Property 5: Offender table ordering**
    - Wynik `sortOffenders` ma max 15 elementów, posortowanych malejąco po meanDurationMs.
    - **Waliduje: Wymagania 4.1**

  - [ ]* 1.10 Testy właściwości — Property 6: Severity color mapping consistency
    - **Property 6: Severity color mapping consistency**
    - Dla dowolnej wartości minut: <3 → #27ae60, [3,6) → #f39c12, >=6 → #e74c3c. Spójne we wszystkich komponentach.
    - **Waliduje: Wymagania 1.7, 4.3, 5.4, 7.2, 13.3**

  - [ ]* 1.11 Testy właściwości — Property 7: Alert threshold ordering
    - **Property 7: Alert threshold ordering**
    - warningThreshold < criticalThreshold zawsze. System odrzuca ustawienie warning >= critical.
    - **Waliduje: Wymagania 15.1**

- [x] 2. Checkpoint — Upewnij się że wszystkie testy przechodzą, zapytaj użytkownika jeśli są pytania.

- [x] 3. Logika analityczna — trendy, anomalie, fale, przerwy, daty
  - [x] 3.1 Implementacja Trend Tracker logic
    - W `src/logic.js` zaimplementować: `calculateTrendChange(current, previous, insignificantPct)`, `getSparklineData()` (helper)
    - Trend: down jeśli current < previous*(1-5%), up jeśli current > previous*(1+5%), flat w przeciwnym razie
    - Procentowa zmiana = (current - previous) / previous * 100
    - _Wymagania: 14.1, 14.2_

  - [ ]* 3.2 Testy właściwości — Property 9: Trend calculation symmetry
    - **Property 9: Trend calculation symmetry**
    - Kierunek trendu i procentowa zmiana spójne z definicją. previous=0 obsłużony gracefully.
    - **Waliduje: Wymagania 14.1, 14.2**

  - [x] 3.3 Implementacja Anomaly Detector logic
    - W `src/logic.js` zaimplementować: `calcRollingStats(values)`, `detectHourlyAnomaly(value, mean, stdDev, threshold)`
    - Anomalia: |value - mean| > threshold * stdDev. Magnitude = (value - mean) / stdDev.
    - _Wymagania: 20.1, 20.2, 20.3_

  - [ ]* 3.4 Testy właściwości — Property 10: Anomaly detection — hourly
    - **Property 10: Anomaly detection — hourly**
    - Flaga anomalii wtw |value - mean| > ANOMALY_STD_DEV_THRESHOLD * stdDev. Magnitude poprawnie obliczona.
    - **Waliduje: Wymagania 20.1, 20.2**

  - [x] 3.5 Implementacja Break Compliance logic
    - W `src/logic.js` zaimplementować: `calculateBreakOverrun(actualIdleMs, scheduledBreakMs)`, `classifyBreakCompliance(overrunMin)`
    - Overrun = max(0, actual - scheduled). on_time: <=5min, extended: 5-15min, violation: >15min.
    - _Wymagania: 16.1, 16.2, 16.3_

  - [ ]* 3.6 Testy właściwości — Property 12: Break compliance calculation
    - **Property 12: Break compliance calculation**
    - Overrun = max(0, actual - scheduled). Kategorie wzajemnie wykluczające się: on_time/extended/violation.
    - **Waliduje: Wymagania 16.1, 16.2, 16.3**

  - [x] 3.7 Implementacja Idle Wave Detector logic
    - W `src/logic.js` zaimplementować: `detectIdleWave(currentIdleCount, previousIdleCount, activeCount, minWorkers, pctThreshold)`, `classifyWaveCause(timestamp, shiftType, breaks)`
    - Wave trigger: newly idle > min(minWorkers, activeCount * pctThreshold). Break-related → orange, unexpected → red.
    - _Wymagania: 11.1, 11.2, 11.3, 11.4_

  - [ ]* 3.8 Testy właściwości — Property 8: Idle wave detection threshold
    - **Property 8: Idle wave detection threshold**
    - Wave triggered wtw newly idle > min(IDLE_WAVE_MIN_WORKERS, activeWorkforce * IDLE_WAVE_PCT). Severity zależna od break window.
    - **Waliduje: Wymagania 11.2, 11.4**

  - [x] 3.9 Implementacja Date Range i Filter Builder logic
    - W `src/logic.js` zaimplementować: `getDateRange(period, referenceDate)`, `buildBMIFilter(field, values)`, `buildBMIRequestBody(startDate, endDate, filters, buckets)`
    - Okresy: "Dziś" (1d), "Wczoraj" (1d), "Ostatnie 7 dni" (7d), "Ostatnie 4 tygodnie" (28d)
    - _Wymagania: 2.1, 2.8, 3.1_

  - [ ]* 3.10 Testy właściwości — Property 13: Date range calculation
    - **Property 13: Date range calculation**
    - startDate < endDate, oba valid ISO, zakres pokrywa dokładnie oczekiwaną liczbę dni.
    - **Waliduje: Wymagania 2.1**

- [x] 4. Checkpoint — Upewnij się że wszystkie testy przechodzą, zapytaj użytkownika jeśli są pytania.

- [x] 5. Warstwa danych — BMI Client i FCLM Client
  - [x] 5.1 Implementacja BMI Client
    - W głównym skrypcie `idle-time-monitor.user.js` zaimplementować moduł BMIClient
    - `fetchEmployeeData(fc, startDate, endDate, filters)` — POST via GM_xmlhttpRequest, bucket TERMS na employeeLogin (size 50)
    - `fetchHourlyData(fc, startDate, endDate, filters)` — bucket DATE_HISTOGRAM na cycleEnd (interval hour)
    - `fetchManagerList(fc, startDate, endDate)` — bucket TERMS na managerLogin (size 100)
    - Error handling: 401/SSO → notyfikacja, network error → retry 3x co 10s
    - Wykorzystać `buildBMIRequestBody()` i `buildBMIFilter()` z `src/logic.js`
    - _Wymagania: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7_

  - [x] 5.2 Implementacja FCLM Client
    - W głównym skrypcie zaimplementować moduł FCLMClient
    - `fetchWorkersByFunction(fc, functionId)` — same-origin POST do `/api/wms-labor-tracking/report`, parsowanie HTML via DOMParser
    - `fetchAllProcessGroups(fc)` — parallel fetch dla 6 grup, deduplikacja, disambiguation 4300008655
    - Error handling: 401 → notyfikacja, network → retry co 30s z countdown
    - Wykorzystać `deduplicateWorkers()` i `disambiguateSharedId()` z `src/logic.js`
    - _Wymagania: 8.1, 8.2, 8.3, 8.4, 8.10_

  - [x] 5.3 Implementacja Settings Store
    - Moduł SettingsStore: `load()`, `save(settings)`, `get(key, default)`, `set(key, value)`, `resetToDefaults()`
    - Persystencja via GM_setValue/GM_getValue z kluczem 'IDM_SETTINGS' jako single JSON
    - Domyślne wartości: FC='KTW3', warningThreshold=5, criticalThreshold=10, darkMode=true, refreshInterval=60000
    - _Wymagania: 17.1, 17.2, 17.3, 17.4, 17.5_

  - [ ]* 5.4 Testy właściwości — Property 11: Settings persistence round-trip
    - **Property 11: Settings persistence round-trip**
    - save(settings) → load() zwraca obiekt deeply equal do oryginału. Mock GM_setValue/GM_getValue w testach.
    - **Waliduje: Wymagania 17.1, 17.2, 17.3**

- [x] 6. Checkpoint — Upewnij się że wszystkie testy przechodzą, zapytaj użytkownika jeśli są pytania.

- [x] 7. Szkielet skryptu Tampermonkey i UI Core
  - [x] 7.1 Utworzenie głównego pliku skryptu z nagłówkiem Tampermonkey
    - Plik `idle-time-monitor.user.js` z pełnym nagłówkiem: @match, @connect (bmi.amazon.com, fclm-portal.amazon.com, badgephotos.corp.amazon.com), @grant (GM_addStyle, GM_xmlhttpRequest, GM_getValue, GM_setValue, GM_notification), @run-at document-idle, @namespace, @version
    - IIFE wrapper, CONFIG object, PROCESS_GROUPS object
    - _Wymagania: 21.1, 21.2, 21.3, 21.4, 21.5, 21.6, 21.7_

  - [x] 7.2 Implementacja UI Core — toggle button, overlay, nawigacja
    - Toggle button w prawym dolnym rogu strony
    - Full-screen overlay z ciemnym tłem (#1a1a2e), biały tekst (#fff)
    - Top navigation bar z 5 zakładkami: Dashboard, Live Monitor, Heatmapa, Scorecard, Ustawienia
    - Zegar live + auto-detected shift name w prawym górnym rogu
    - Escape zamyka overlay
    - GM_addStyle z inline CSS (ciemny motyw, font-weight >=600 etykiety, >=700 wartości)
    - _Wymagania: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7_

  - [x] 7.3 Implementacja Filter Bar
    - Pasek filtrów: okres czasu (Dziś/Wczoraj/7dni/4tyg/custom), department, coreProcess, shiftName, managerLogin
    - Dynamiczne populowanie dropdownów z BMI API response
    - Zmiana filtra → re-fetch + refresh widoków
    - Persystencja filtrów via SettingsStore
    - _Wymagania: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8_

  - [x] 7.4 Implementacja Toast Notification System
    - `showNotification(message, type)` — info (blue), warning (orange), error (red), success (green)
    - Auto-dismiss po 5s
    - Wykorzystywany przez BMI Client, FCLM Client, Alert System
    - _Wymagania: 3.6, 3.7, 8.10_

- [x] 8. Dashboard Tab — Offender Table, Shift Chart, Trendy, Anomalie, Porównanie Zmian
  - [x] 8.1 Implementacja Offender Table
    - Tabela top 15 pracowników: Lp., login, mean duration (min), mean duration (ms), severity indicator
    - Color-coding wierszy: green/orange/red wg progów
    - Klik na wiersz → expandable detail z hourly breakdown
    - Summary row: team average + total employees
    - Kolumna break overrun (Req 16.5)
    - _Wymagania: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 16.5_

  - [x] 8.2 Implementacja Shift Chart (Canvas bar chart)
    - Wykres słupkowy: mean idle per hour, Canvas 2D rendering
    - Oznaczenie przerw vertical highlighted zones
    - Oś X: godziny, oś Y: minuty. Severity colors na słupkach.
    - Tooltip on hover: hour range, exact duration, employee count, break overlap
    - _Wymagania: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_

  - [x] 8.3 Implementacja Trend Tracker UI
    - Trend indicators: zielona strzałka ↓ (poprawa), czerwona ↑ (pogorszenie), szara → (flat)
    - Sparkline chart (Canvas) obok metryk — ostatnie 7 punktów
    - Tabela porównawcza: bieżący tydzień vs 3 poprzednie z % zmianami
    - Anomaly warning icons z tooltipami
    - _Wymagania: 14.1, 14.2, 14.3, 14.4, 14.5_

  - [x] 8.4 Implementacja sekcji Anomalie
    - Dedykowana sekcja "Anomalie" w Dashboard
    - Lista wykrytych anomalii (hourly + worker), sortowane po severity desc
    - Warning icon + tooltip: current value, average, deviation magnitude
    - _Wymagania: 20.1, 20.2, 20.3, 20.4_

  - [x] 8.5 Implementacja Porównania Zmian (Day vs Night)
    - Widok side-by-side: avg idle, top 3 offenders, worst hour, break compliance, total idle %, breakdown per Process Group
    - Gorsza zmiana podświetlona czerwonym tłem
    - Stacked bar chart (weekly) — Day vs Night per dzień tygodnia
    - _Wymagania: 19.1, 19.2, 19.3, 19.4_

- [x] 9. Live Monitor Tab — Health Panel, Timeline, Waves, Switches, Alerts
  - [x] 9.1 Implementacja Process Health Panel
    - 6 kart (po jednej na Process Group): nazwa, active workers, idle workers, % idle, avg idle duration
    - Color-coded border: green <10%, orange 10-25%, red >25%
    - Sortowanie: alert mode (% idle desc) / normal mode (alphabetical)
    - Klik na kartę → filtruj listę workerów
    - Mini sparkline per grupa (ostatnie 10 odczytów)
    - _Wymagania: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6_

  - [x] 9.2 Implementacja Live Worker List z alertami
    - Lista idle workerów per Process Group, sortowana po idle duration desc
    - Kolumny: login, idle duration (min), Process Group, time since last scan
    - Warning threshold (5min) → orange pulsing. Critical threshold (10min) → red + browser notification.
    - Summary bar: total workers, idle count, % idle, avg idle — globalnie i per grupa
    - Auto-refresh co 60s via FCLM Client
    - _Wymagania: 8.1, 8.5, 8.6, 8.7, 8.8, 8.9, 15.2, 15.3_

  - [x] 9.3 Implementacja Worker Timeline (SVG Gantt)
    - Klik na workera → horizontal Gantt timeline za bieżącą zmianę
    - Segmenty: green (active), red (idle), gray (break), blue (switch)
    - Dashed vertical lines na zaplanowanych przerwach
    - Tooltip: start, end, duration, status
    - Summary: total idle, total active, idle %
    - _Wymagania: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6_

  - [x] 9.4 Implementacja Idle Wave Detector UI
    - Sekcja alertów wave w Live Monitor
    - Wyświetlanie: timestamp, affected workers, affected groups, suggested cause
    - Break-related → orange, unexpected → red
    - Log ostatnich 20 wave'ów
    - _Wymagania: 11.1, 11.2, 11.3, 11.4, 11.5_

  - [x] 9.5 Implementacja Process Switch Detector UI
    - Sekcja "Zmiany procesów" w Live Monitor
    - Lista switchów z ostatnich 2h: login, previous group, new group, timestamp
    - Blue (#3498db) indicator
    - Porównanie assignments między kolejnymi skanami FCLM
    - _Wymagania: 12.1, 12.2, 12.3, 12.4_

  - [x] 9.6 Implementacja Alert System z historią
    - Konfigurowalne progi: warning (default 5min), critical (default 10min)
    - Orange pulsing badge (warning), red badge + Notification API (critical)
    - Opcjonalny audio beep (toggleable w Settings)
    - Historia alertów: ostatnie 50, klik → detail view workera
    - _Wymagania: 15.1, 15.2, 15.3, 15.4, 15.5, 15.6_

- [x] 10. Heatmap Tab i Scorecard Tab
  - [x] 10.1 Implementacja Heatmap View (SVG/Canvas)
    - Grid: godziny (0-23) na osi X, dni na osi Y (7 lub 28 dni)
    - Gradient kolorów: green → orange → red
    - Tooltip: date, hour, mean idle (min), porównanie z period average
    - Distinct border na break periods
    - _Wymagania: 7.1, 7.2, 7.3, 7.4, 7.5_

  - [x] 10.2 Implementacja Manager Scorecard
    - Tabela: manager login, team size, avg mean idle, worst employee, trend arrow + %
    - Sortowanie: avg idle ascending (best first)
    - Color-coding: green <3min, orange 3-6min, red >6min
    - Klik na managera → Dashboard z pre-selected filter
    - Bar chart porównawczy managerów
    - _Wymagania: 13.1, 13.2, 13.3, 13.4, 13.5_

- [x] 11. Settings Tab i Report Generator
  - [x] 11.1 Implementacja Settings Tab UI
    - FC selector (KTW3, POZ2, BRQ2)
    - Alert thresholds: warning + critical (walidacja: warning < critical)
    - Audio alert toggle
    - Dark mode toggle
    - Refresh interval
    - Przycisk "Reset to Defaults"
    - _Wymagania: 3.8, 15.1, 15.4, 17.1, 17.2, 17.3, 17.4, 17.5_

  - [x] 11.2 Implementacja Report Generator
    - Przycisk "Generuj Raport" → tekst: data, zmiana, FC, total employees, avg idle, top 5 offenders, break compliance summary, Process Group breakdown, trend vs previous shift
    - Auto-copy do clipboard + confirmation notification
    - _Wymagania: 18.1, 18.2, 18.3, 18.4_

- [x] 12. Integracja i wiring
  - [x] 12.1 Wiring — połączenie wszystkich modułów
    - Połączyć BMI Client + FCLM Client z UI komponentami
    - Filter Bar → re-fetch → refresh Dashboard/Heatmap/Scorecard
    - Live Monitor auto-refresh loop (co 60s) z FCLM Client
    - Shift Detector auto-detection loop (co 60s)
    - Settings Store ↔ wszystkie komponenty (load on init, save on change)
    - Alert System ↔ Live Monitor (threshold checking per worker)
    - Wave Detector ↔ Live Monitor (scan comparison)
    - Process Switch Detector ↔ Live Monitor (assignment comparison)
    - Tab switching z zachowaniem stanu
    - _Wymagania: 1.3, 2.6, 6.6, 8.1, 17.3_

  - [x] 12.2 Wiring — Break Compliance integration
    - Połączyć Break Compliance Engine z Offender Table (kolumna overrun) i Dashboard (summary)
    - Analiza break windows per zmiana z danymi FCLM
    - _Wymagania: 16.1, 16.2, 16.3, 16.4, 16.5_

  - [ ]* 12.3 Testy jednostkowe integracyjne
    - Testy end-to-end flow logiki: BMI response → parse → offender table data → severity colors
    - Testy FCLM response → deduplikacja → disambiguation → process group status
    - _Wymagania: 3.1, 4.1, 8.3, 8.4_

- [x] 13. Finalny checkpoint — Upewnij się że wszystkie testy przechodzą, zapytaj użytkownika jeśli są pytania.

## Uwagi

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie odwołuje się do konkretnych wymagań dla traceability
- Checkpointy zapewniają przyrostową walidację
- Testy właściwości (property-based) walidują uniwersalne właściwości poprawności
- Testy jednostkowe walidują konkretne przykłady i edge case'y
- Logika biznesowa w `src/logic.js` jest testowalna w Node.js bez DOM/GM_* API
- UI testowany manualnie w przeglądarce z Tampermonkey
