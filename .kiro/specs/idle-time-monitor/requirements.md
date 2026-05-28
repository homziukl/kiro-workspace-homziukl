# Dokument Wymagań — Idle Time Monitor (Tampermonkey Userscript)

## Wprowadzenie

Idle Time Monitor to skrypt Tampermonkey wstrzykiwany na stronie `fclm-portal.amazon.com`, służący do monitorowania i analizy czasu bezczynności (idle time) pracowników w FC. Narzędzie łączy dwa źródła danych: BMI API (dane historyczne UNKNOWN_IDLE MEAN_DURATION) oraz FCLM API (dane live o aktualnym statusie pracowników). Prezentuje top 15 najgorszych wyników per manager, wykresy rozkładu idle time w czasie zmiany, monitoring na żywo z podziałem na 6 grup procesów, oraz zaawansowane funkcje analityczne. Skrypt wzorowany jest na istniejącym P2R Wall Monitor — wykorzystuje ten sam wzorzec: GM_addStyle, GM_xmlhttpRequest, GM_getValue/GM_setValue, ciemny motyw, wykresy inline.

## Słownik

- **Idle_Monitor**: Główny skrypt Tampermonkey wstrzykiwany na fclm-portal.amazon.com, odpowiedzialny za cały interfejs i logikę pobierania danych
- **BMI_API**: REST API aplikacji BMI dostępne pod `bmi.amazon.com/metrics/fc/{FC}/{IDLE_TYPE}/{METRIC_TYPE}` (metoda POST z body: startDate, endDate, filters, buckets) — źródło danych historycznych
- **FCLM_API**: REST API portalu FCLM (`fclm-portal.amazon.com`) dostarczające dane o aktualnym statusie pracowników na zmianie — źródło danych live
- **Process_Group**: Logiczna grupa procesów FCLM zgrupowanych pod jedną nazwą wyświetlaną (np. "Pack SM" = 7 różnych function ID)
- **Dashboard_Panel**: Główny panel UI skryptu wyświetlany jako overlay na stronie FCLM, zawierający filtry, tabele i wykresy
- **Filter_Bar**: Pasek filtrów umożliwiający wybór okresu czasu, departamentu, core process, zmiany i managera
- **Offender_Table**: Tabela prezentująca top 15 pracowników z najwyższym średnim czasem bezczynności dla wybranego managera
- **Shift_Chart**: Wykres słupkowy/liniowy pokazujący rozkład idle time w poszczególnych godzinach zmiany z oznaczeniem przerw
- **Heatmap_View**: Wizualizacja typu heatmapa pokazująca intensywność idle time w podziale na godziny i dni
- **Live_Monitor**: Moduł monitoringu na żywo pobierający dane z FCLM o aktualnym statusie pracowników na bieżącej zmianie
- **Process_Health_Panel**: Panel pokazujący status każdej z 6 grup procesów: ilu aktywnych, ilu idle, % idle, średni czas idle
- **Worker_Timeline**: Oś czasu per pracownik pokazująca okresy pracy i idle w ciągu zmiany (styl Gantt)
- **Idle_Wave_Detector**: Moduł wykrywający nagłe fale idle (wielu pracowników jednocześnie) wskazujące na problemy systemowe
- **Alert_System**: System powiadomień wizualnych i dźwiękowych informujący o przekroczeniu progów idle time
- **Manager_Scorecard**: Widok porównawczy wyników idle time między zespołami różnych managerów
- **Trend_Tracker**: Moduł śledzący trendy idle time w czasie (dzień do dnia, tydzień do tygodnia) z obliczaniem procentowej zmiany
- **Break_Schedule**: Definicja harmonogramu przerw dla zmian dziennej (7:00-17:30) i nocnej (18:30-5:00)
- **Shift_Detector**: Moduł automatycznie wykrywający aktualną zmianę na podstawie bieżącej godziny
- **Settings_Store**: Moduł persystencji ustawień użytkownika (filtry, progi, preferencje) za pomocą GM_getValue/GM_setValue
- **Report_Generator**: Moduł generujący podsumowanie zmiany w formacie tekstowym do kopiowania lub eksportu
- **Process_Switch_Detector**: Moduł wykrywający zmiany procesu przez pracownika między skanami

## Definicje grup procesów (Process Groups)

Skrypt monitoruje pracowników w 6 grupach procesów. Każda grupa ma nazwę wyświetlaną i listę FCLM function ID. Gdy pracownik pojawia się w wielu ścieżkach tej samej grupy, jest liczony tylko raz.

| Nazwa wyświetlana | FCLM Function IDs | Opis |
|---|---|---|
| **Pick P2R** | 4300018936 | Pick To Rebin |
| **Pick AR** | 4300000184 | RF Pick |
| **Pack P2R** | 4300008655 | Scan Verify Large |
| **Pack SM** | 1673986214174, 4300000109, 4300000162, 4300008655, 4300008654, 4300008653, 4300032977 | SLAP Mix + Scan Packages + Scan Verify + Scan Verify Large/Medium/Small + Slam At Pack |
| **AFE** | 4300008648, 4300034935, 4300034944 | Scan Verify AFE + AFE 1 Rebin + AFE1 Induct |
| **Pack VR** | 4300016814, 1552964949466 | Pack FracsLTL + Pack FracsSingles |

⚠️ UWAGA: Function ID `4300008655` (Scan Verify Large) występuje zarówno w Pack P2R jak i Pack SM. Pracownik przypisany do tego ID powinien być klasyfikowany na podstawie kontekstu (pozostałe aktywne ścieżki) lub domyślnie do Pack P2R.

## Wymagania

### Wymaganie 1: Interfejs użytkownika — główny panel i nawigacja

**User Story:** Jako manager zmiany, chcę mieć przejrzysty panel overlay na stronie FCLM z ciemnym motywem, abym mógł szybko analizować dane idle time bez przełączania się między narzędziami.

#### Kryteria Akceptacji

1. WHEN the user navigates to fclm-portal.amazon.com, THE Idle_Monitor SHALL inject a floating toggle button in the bottom-right corner of the page
2. WHEN the user clicks the toggle button, THE Dashboard_Panel SHALL open as a full-screen overlay with a dark background (#1a1a2e) and light text (#ffffff)
3. THE Dashboard_Panel SHALL contain a top navigation bar with tabs: "Dashboard" (zawiera Offender_Table, Shift_Chart, Trend_Tracker, Anomalie, Porównanie Zmian), "Live Monitor" (zawiera Process_Health_Panel, Worker_Timeline, Idle_Wave_Detector, Process_Switch_Detector), "Heatmapa", "Scorecard", "Ustawienia"
4. THE Dashboard_Panel SHALL display a live clock showing current time and auto-detected shift name (Day/Night) in the top-right corner
5. WHEN the user presses the Escape key, THE Dashboard_Panel SHALL close the overlay and return to the FCLM page
6. THE Idle_Monitor SHALL use font-weight minimum 600 for labels and minimum 700 for numeric values to ensure readability
7. THE Idle_Monitor SHALL use status colors: green (#27ae60) for values below threshold, orange (#f39c12) for values near threshold, red (#e74c3c) for values above threshold

### Wymaganie 2: Filtrowanie danych

**User Story:** Jako manager zmiany, chcę filtrować dane idle time po okresie czasu, departamencie, core process, zmianie i nazwisku managera, abym mógł skupić się na konkretnym obszarze odpowiedzialności.

#### Kryteria Akceptacji

1. THE Filter_Bar SHALL provide a time period selector with options: "Dziś", "Wczoraj", "Ostatnie 7 dni", "Ostatnie 4 tygodnie", and a custom date range picker
2. THE Filter_Bar SHALL provide a department filter populated dynamically from BMI API response data
3. THE Filter_Bar SHALL provide a core process filter populated dynamically from BMI API response data
4. THE Filter_Bar SHALL provide a shift name filter with options: "Day Shift (7:00-17:30)", "Night Shift (18:30-5:00)", "All Shifts"
5. THE Filter_Bar SHALL provide a manager name filter populated dynamically from BMI API response data
6. WHEN the user changes any filter value, THE Idle_Monitor SHALL re-fetch data from BMI_API with updated filter parameters and refresh all visible charts and tables within 3 seconds
7. WHEN the user selects filters, THE Settings_Store SHALL persist the selected filter values using GM_setValue so they are restored on next visit
8. THE Filter_Bar SHALL send filters to BMI_API as MULTI_TERM filter objects with fields: "warehouseId", "department", "coreProcess", "shiftName", "managerLogin"

### Wymaganie 3: Pobieranie danych historycznych z BMI API

**User Story:** Jako manager zmiany, chcę aby skrypt automatycznie pobierał dane historyczne UNKNOWN_IDLE MEAN_DURATION z BMI API, abym miał aktualne informacje bez ręcznego eksportu.

#### Kryteria Akceptacji

1. THE Idle_Monitor SHALL fetch historical data from BMI_API endpoint `/metrics/fc/{FC}/UNKNOWN_IDLE/MEAN_DURATION` using POST method with JSON body containing startDate, endDate, filters, and buckets via GM_xmlhttpRequest (cross-origin request from fclm-portal.amazon.com to bmi.amazon.com)
2. THE Idle_Monitor SHALL use the browser session cookies for BMI authentication via GM_xmlhttpRequest with appropriate @connect declaration for bmi.amazon.com
3. WHEN fetching per-employee data, THE Idle_Monitor SHALL use a TERMS bucket on field "employeeLogin" with size 50 to retrieve individual worker metrics
4. WHEN fetching hourly breakdown data, THE Idle_Monitor SHALL use a DATE_HISTOGRAM bucket on field "cycleEnd" with interval "hour"
5. WHEN fetching manager list data, THE Idle_Monitor SHALL use a TERMS bucket on field "managerLogin" with size 100
6. IF a BMI_API request fails with HTTP status 401 or a redirect to SSO, THEN THE Idle_Monitor SHALL display a notification: "Sesja BMI wygasła — odśwież bmi.amazon.com w przeglądarce"
7. IF a BMI_API request fails with a network error, THEN THE Idle_Monitor SHALL display a notification: "Błąd połączenia z BMI — sprawdź sieć" and retry the request after 10 seconds
8. THE Idle_Monitor SHALL support fetching data for FC codes: KTW3 (default), POZ2, BRQ2, selectable via a dropdown in the Filter_Bar

### Wymaganie 4: Tabela Top 15 Offenders

**User Story:** Jako manager zmiany, chcę widzieć tabelę 15 pracowników z najwyższym średnim idle time w moim zespole, abym mógł podjąć działania coachingowe.

#### Kryteria Akceptacji

1. WHEN data is loaded for a selected manager, THE Offender_Table SHALL display the top 15 employees sorted by MEAN_DURATION descending
2. THE Offender_Table SHALL display columns: rank (Lp.), employee login, mean duration in minutes, mean duration in milliseconds, and a color-coded severity indicator
3. THE Offender_Table SHALL color-code each row: green (#27ae60) for mean duration below 3 minutes, orange (#f39c12) for 3-6 minutes, red (#e74c3c) for above 6 minutes
4. WHEN the user clicks on an employee row in the Offender_Table, THE Idle_Monitor SHALL expand a detail section showing that employee's hourly idle time breakdown for the selected period
5. THE Offender_Table SHALL display a summary row at the bottom showing the team average mean duration and the total number of employees analyzed
6. WHEN no manager is selected, THE Offender_Table SHALL display data for all employees in the selected FC, limited to top 15

### Wymaganie 5: Wykresy rozkładu idle time w czasie zmiany

**User Story:** Jako manager zmiany, chcę widzieć wykres pokazujący w których godzinach zmiany występuje największy idle time, abym mógł zidentyfikować problematyczne momenty.

#### Kryteria Akceptacji

1. THE Shift_Chart SHALL render a bar chart showing mean idle duration per hour for the selected time period and filters
2. THE Shift_Chart SHALL mark break periods with vertical highlighted zones: Day shift breaks at 10:15-10:30, 13:00-13:30, 16:15-16:30; Night shift breaks at 21:00-21:15, 23:00-23:30, 03:45-04:00
3. THE Shift_Chart SHALL display hour labels on the X-axis and duration in minutes on the Y-axis
4. THE Shift_Chart SHALL color each bar using the severity color scale: green (#27ae60) below 3 min, orange (#f39c12) for 3-6 min, red (#e74c3c) above 6 min
5. WHEN the user hovers over a bar in the Shift_Chart, THE Idle_Monitor SHALL display a tooltip showing: hour range, exact mean duration, number of employees contributing to the average, and whether the hour overlaps with a scheduled break
6. THE Shift_Chart SHALL render using inline Canvas or SVG elements without external charting library dependencies

### Wymaganie 6: Detekcja zmiany i harmonogram przerw

**User Story:** Jako manager zmiany, chcę aby skrypt automatycznie wykrywał aktualną zmianę i wyświetlał harmonogram przerw, abym mógł odróżnić idle time od zaplanowanych przerw.

#### Kryteria Akceptacji

1. THE Shift_Detector SHALL classify the current time as "Day Shift" when the time is between 7:00 and 17:30, and as "Night Shift" when the time is between 18:30 and 5:00
2. WHEN the current time falls between 17:30 and 18:30 or between 5:00 and 7:00, THE Shift_Detector SHALL classify the period as "Between Shifts" and display both shift options for the user to select
3. THE Break_Schedule SHALL define Day Shift breaks as: 10:15-10:30 (break), 13:00-13:30 (lunch), 16:15-16:30 (break)
4. THE Break_Schedule SHALL define Night Shift breaks as: 21:00-21:15 (break), 23:00-23:30 (lunch), 03:45-04:00 (break)
5. WHEN displaying idle time data, THE Idle_Monitor SHALL visually distinguish idle time occurring during scheduled breaks from idle time occurring outside breaks using different opacity or hatching patterns
6. THE Shift_Detector SHALL update the detected shift automatically every minute without requiring a page refresh

### Wymaganie 7: Heatmapa idle time

**User Story:** Jako manager zmiany, chcę widzieć heatmapę idle time w podziale na godziny i dni, abym mógł szybko zidentyfikować wzorce i anomalie.

#### Kryteria Akceptacji

1. THE Heatmap_View SHALL render a grid with hours of the day on the X-axis (0-23) and days on the Y-axis (last 7 or 28 days depending on selected period)
2. THE Heatmap_View SHALL color each cell using a gradient from green (#27ae60, low idle) through orange (#f39c12, medium) to red (#e74c3c, high idle)
3. WHEN the user hovers over a heatmap cell, THE Heatmap_View SHALL display a tooltip with: date, hour, mean idle duration in minutes, and comparison to the period average
4. THE Heatmap_View SHALL highlight break periods with a distinct border pattern to differentiate scheduled breaks from unexpected idle
5. THE Heatmap_View SHALL render using inline Canvas or SVG without external library dependencies

### Wymaganie 8: Monitoring na żywo — Live Monitor z grupami procesów

**User Story:** Jako manager zmiany, chcę monitorować idle time na żywo podczas bieżącej zmiany z podziałem na 6 grup procesów, abym mógł reagować natychmiast gdy pracownik przekroczy próg bezczynności.

#### Kryteria Akceptacji

1. WHEN the Live Monitor tab is active, THE Live_Monitor SHALL fetch current shift worker data from FCLM_API at `fclm-portal.amazon.com` every 60 seconds using same-origin requests (skrypt działa na FCLM)
2. THE Live_Monitor SHALL query FCLM_API for each of the 6 Process_Groups using their respective function IDs and aggregate results per group
3. THE Live_Monitor SHALL deduplicate workers appearing in multiple function IDs within the same Process_Group — each worker is counted only once per group
4. WHEN function ID 4300008655 (Scan Verify Large) appears, THE Live_Monitor SHALL classify the worker as Pack P2R by default, unless the worker also appears in other Pack SM function IDs, in which case classify as Pack SM
5. THE Live_Monitor SHALL display a real-time list of workers currently in idle state per Process_Group, sorted by idle duration descending
6. THE Live_Monitor SHALL display for each idle worker: login, current idle duration in minutes, Process_Group name, and time since last scan
7. WHEN a worker's idle duration exceeds the configured warning threshold (default: 5 minutes), THE Alert_System SHALL highlight the worker row in orange (#f39c12) with a pulsing indicator
8. WHEN a worker's idle duration exceeds the configured critical threshold (default: 10 minutes), THE Alert_System SHALL highlight the worker row in red (#e74c3c) and trigger a browser notification (if permission granted)
9. THE Live_Monitor SHALL display a summary bar showing: total workers on shift, number currently idle, percentage idle, and average idle duration — both globally and per Process_Group
10. IF FCLM_API request fails, THEN THE Live_Monitor SHALL display "FCLM niedostępny" with a retry countdown timer and attempt reconnection every 30 seconds

### Wymaganie 9: Process Health Panel — status grup procesów

**User Story:** Jako manager zmiany, chcę widzieć na jednym ekranie status zdrowia każdej z 6 grup procesów, abym mógł szybko zidentyfikować który proces ma największy problem z idle time.

#### Kryteria Akceptacji

1. THE Process_Health_Panel SHALL display a card for each of the 6 Process_Groups showing: group name, number of active workers, number of idle workers, percentage idle, and average idle duration
2. THE Process_Health_Panel SHALL color-code each card border: green (#27ae60) when idle percentage is below 10%, orange (#f39c12) for 10-25%, red (#e74c3c) for above 25%
3. THE Process_Health_Panel SHALL sort cards by idle percentage descending (worst process first) when in "alert mode", or by group name alphabetically in "normal mode"
4. WHEN the user clicks on a Process_Group card, THE Live_Monitor SHALL filter the worker list to show only workers from that group
5. THE Process_Health_Panel SHALL update in real-time with each FCLM data refresh (every 60 seconds)
6. THE Process_Health_Panel SHALL display a mini sparkline per group showing idle percentage trend over the last 10 data points (last ~10 minutes)

### Wymaganie 10: Worker Timeline — oś czasu pracownika

**User Story:** Jako manager zmiany, chcę widzieć oś czasu per pracownik pokazującą okresy pracy i idle w ciągu zmiany, abym mógł zrozumieć wzorzec bezczynności konkretnej osoby.

#### Kryteria Akceptacji

1. WHEN the user clicks on a worker in the Live_Monitor or Offender_Table, THE Worker_Timeline SHALL display a horizontal Gantt-style timeline for that worker's current shift
2. THE Worker_Timeline SHALL show colored segments: green (#27ae60) for active work periods, red (#e74c3c) for idle periods, gray (#95a5a6) for break periods, blue (#3498db) for process switches
3. THE Worker_Timeline SHALL mark scheduled break windows with vertical dashed lines and labels
4. WHEN the user hovers over a timeline segment, THE Worker_Timeline SHALL display a tooltip with: start time, end time, duration, and status (active/idle/break)
5. THE Worker_Timeline SHALL display the worker's total idle time, total active time, and idle percentage for the shift as summary metrics above the timeline
6. THE Worker_Timeline SHALL render using inline Canvas or SVG without external library dependencies

### Wymaganie 11: Idle Wave Detector — wykrywanie fal idle

**User Story:** Jako manager zmiany, chcę aby system automatycznie wykrywał nagłe fale idle (wielu pracowników jednocześnie przechodzi w idle), abym mógł zidentyfikować problemy systemowe.

#### Kryteria Akceptacji

1. THE Idle_Wave_Detector SHALL monitor the rate of change in idle worker count between consecutive FCLM scans
2. WHEN the number of newly idle workers in a single scan exceeds 5 workers or 20% of the active workforce (whichever is lower), THE Idle_Wave_Detector SHALL trigger an "Idle Wave" alert
3. THE Idle_Wave_Detector SHALL display the alert with: timestamp, number of affected workers, affected Process_Groups, and a suggested cause (e.g., "Possible system issue", "Break time overlap", "Shift transition")
4. THE Idle_Wave_Detector SHALL distinguish between break-related waves (occurring during scheduled break windows) and unexpected waves, displaying break-related waves with lower severity (orange vs red)
5. THE Idle_Wave_Detector SHALL maintain a log of the last 20 detected waves accessible from the Live Monitor tab

### Wymaganie 12: Process Switch Detector — wykrywanie zmian procesu

**User Story:** Jako manager zmiany, chcę widzieć gdy pracownik zmienia proces między skanami, abym mógł śledzić rotacje i nieautoryzowane zmiany stanowisk.

#### Kryteria Akceptacji

1. THE Process_Switch_Detector SHALL compare each worker's Process_Group assignment between consecutive FCLM scans
2. WHEN a worker's Process_Group changes between scans, THE Process_Switch_Detector SHALL log the switch with: worker login, previous group, new group, and timestamp
3. THE Process_Switch_Detector SHALL display a "Zmiany procesów" section in the Live Monitor showing recent switches in the last 2 hours
4. THE Process_Switch_Detector SHALL highlight all detected switches with a neutral blue (#3498db) indicator; in future iterations, known rotation patterns may be configured to distinguish planned from unplanned switches

### Wymaganie 13: Manager Scorecard — porównanie zespołów

**User Story:** Jako senior manager, chcę porównać wyniki idle time między zespołami różnych managerów, abym mógł zidentyfikować najlepsze i najgorsze praktyki.

#### Kryteria Akceptacji

1. THE Manager_Scorecard SHALL display a comparison table with one row per manager showing: manager login, team size, average mean idle duration, worst employee idle duration, and trend arrow (up/down compared to previous period)
2. THE Manager_Scorecard SHALL sort managers by average mean idle duration ascending (best performers first)
3. THE Manager_Scorecard SHALL color-code each manager row using the severity scale: green (#27ae60) below 3 min average, orange (#f39c12) for 3-6 min, red (#e74c3c) above 6 min
4. WHEN the user clicks on a manager row in the Scorecard, THE Idle_Monitor SHALL navigate to the Dashboard tab with that manager pre-selected in the Filter_Bar
5. THE Manager_Scorecard SHALL display a bar chart comparing all managers side by side for the selected time period

### Wymaganie 14: Analiza trendów i dane historyczne

**User Story:** Jako manager zmiany, chcę widzieć trendy idle time w czasie (dzień do dnia, tydzień do tygodnia), abym mógł ocenić czy sytuacja się poprawia czy pogarsza.

#### Kryteria Akceptacji

1. THE Trend_Tracker SHALL calculate the percentage change in mean idle duration between the current period and the previous equivalent period (day-over-day, week-over-week)
2. THE Trend_Tracker SHALL display trend indicators: green arrow down for improvement (decrease in idle), red arrow up for deterioration (increase in idle), gray horizontal arrow for no significant change (less than 5% difference)
3. THE Trend_Tracker SHALL display a sparkline chart (small inline line chart) next to each metric showing the last 7 data points
4. WHEN viewing weekly data, THE Trend_Tracker SHALL display a comparison table showing current week vs previous 3 weeks with percentage changes
5. THE Trend_Tracker SHALL highlight anomalies where idle time deviates more than 2 standard deviations from the rolling average with a warning icon and tooltip explanation

### Wymaganie 15: System alertów i powiadomień

**User Story:** Jako manager zmiany, chcę otrzymywać alerty wizualne i dźwiękowe gdy idle time przekroczy skonfigurowane progi, abym mógł szybko reagować.

#### Kryteria Akceptacji

1. THE Alert_System SHALL support configurable thresholds: warning level (default: 5 minutes), critical level (default: 10 minutes), configurable per user via Settings tab
2. WHEN a worker exceeds the warning threshold, THE Alert_System SHALL display an orange (#f39c12) pulsing badge on the Live Monitor tab
3. WHEN a worker exceeds the critical threshold, THE Alert_System SHALL display a red (#e74c3c) pulsing badge and trigger a browser Notification API notification (if permission granted)
4. THE Alert_System SHALL provide an optional audio alert (short beep) for critical threshold violations, toggleable in Settings
5. THE Alert_System SHALL maintain an alert history log showing the last 50 alerts with timestamp, worker login, idle duration, and threshold level
6. WHEN the user clicks on an alert in the history log, THE Idle_Monitor SHALL navigate to the worker's detail view showing their hourly breakdown

### Wymaganie 16: Zgodność przerw (Break Compliance)

**User Story:** Jako manager zmiany, chcę widzieć czy pracownicy wracają z przerw na czas, abym mógł identyfikować nadużycia przerw.

#### Kryteria Akceptacji

1. THE Idle_Monitor SHALL calculate break compliance by comparing actual idle time during break windows with the scheduled break duration
2. WHEN a worker's idle time during a break window exceeds the scheduled break duration by more than 5 minutes, THE Idle_Monitor SHALL flag the worker as "Extended Break" with an orange (#f39c12) indicator
3. WHEN a worker's idle time during a break window exceeds the scheduled break duration by more than 15 minutes, THE Idle_Monitor SHALL flag the worker as "Break Violation" with a red (#e74c3c) indicator
4. THE Idle_Monitor SHALL display a break compliance summary per shift showing: number of on-time returns, number of extended breaks, number of violations, and average overrun in minutes
5. THE Idle_Monitor SHALL present break compliance data in the Offender_Table as an additional column showing the worker's average break overrun

### Wymaganie 17: Persystencja ustawień i preferencje użytkownika

**User Story:** Jako użytkownik, chcę aby moje ustawienia filtrów, progów alertów i preferencji wyświetlania były zapamiętane między sesjami.

#### Kryteria Akceptacji

1. THE Settings_Store SHALL persist all user preferences using GM_setValue with a namespaced key prefix "IDM_" to avoid conflicts with other userscripts
2. THE Settings_Store SHALL persist: selected FC, selected filters, alert thresholds, audio alert toggle, selected tab, dark mode preference, and refresh interval
3. WHEN the Idle_Monitor loads, THE Settings_Store SHALL restore all persisted preferences using GM_getValue and apply them to the UI before the first data fetch
4. THE Settings tab SHALL provide a "Reset to Defaults" button that clears all persisted preferences and restores factory defaults
5. THE Settings_Store SHALL store preferences as a single JSON object to minimize GM_setValue calls

### Wymaganie 18: Generowanie raportów zmianowych

**User Story:** Jako manager zmiany, chcę wygenerować podsumowanie zmiany w formacie tekstowym, abym mógł je skopiować i wysłać do zespołu lub przełożonego.

#### Kryteria Akceptacji

1. WHEN the user clicks the "Generuj Raport" button, THE Report_Generator SHALL create a text summary of the current shift including: date, shift type, FC, total employees, average idle time, top 5 offenders with their idle times, break compliance summary, and Process_Group breakdown
2. THE Report_Generator SHALL format the report in plain text with clear sections and alignment suitable for pasting into chat or email
3. WHEN the report is generated, THE Report_Generator SHALL copy the report text to the clipboard automatically and display a confirmation notification
4. THE Report_Generator SHALL include trend comparison with the previous equivalent shift showing percentage change

### Wymaganie 19: Porównanie zmian (Day vs Night)

**User Story:** Jako senior manager, chcę porównać wyniki idle time między zmianą dzienną a nocną, abym mógł zidentyfikować różnice systemowe.

#### Kryteria Akceptacji

1. THE Idle_Monitor SHALL provide a "Porównanie Zmian" view accessible from the Dashboard tab showing Day Shift and Night Shift metrics side by side
2. THE comparison view SHALL display for each shift: average idle time, top 3 offenders, worst hour, break compliance rate, total idle percentage, and breakdown per Process_Group
3. THE comparison view SHALL highlight the shift with worse performance using red (#e74c3c) background tint on the worse-performing column
4. WHEN viewing weekly data, THE comparison view SHALL show a stacked bar chart with Day and Night shift idle times per day of the week

### Wymaganie 20: Detekcja anomalii

**User Story:** Jako manager zmiany, chcę aby system automatycznie wykrywał nietypowe wzorce idle time, abym mógł szybko zidentyfikować problemy systemowe lub indywidualne.

#### Kryteria Akceptacji

1. THE Idle_Monitor SHALL calculate a rolling 7-day average for each hour of the shift and flag hours where current idle time exceeds the average by more than 2 standard deviations
2. WHEN an anomaly is detected, THE Idle_Monitor SHALL display a warning icon next to the affected hour in the Shift_Chart with a tooltip explaining: current value, average value, and deviation magnitude
3. THE Idle_Monitor SHALL detect individual worker anomalies by comparing a worker's current idle time to their own 7-day average and flagging deviations exceeding 50%
4. THE Idle_Monitor SHALL present detected anomalies in a dedicated "Anomalie" section within the Dashboard tab, sorted by severity descending

### Wymaganie 21: Konfiguracja skryptu Tampermonkey

**User Story:** Jako użytkownik, chcę aby skrypt Tampermonkey miał poprawne deklaracje nagłówkowe, abym mógł go zainstalować i aby miał dostęp do wymaganych domen i API przeglądarki.

#### Kryteria Akceptacji

1. THE Idle_Monitor script SHALL declare `@match https://fclm-portal.amazon.com/*` as the primary injection target
2. THE Idle_Monitor script SHALL declare `@connect bmi.amazon.com` to allow cross-origin requests to BMI API via GM_xmlhttpRequest
3. THE Idle_Monitor script SHALL declare `@connect fclm-portal.amazon.com` for same-origin API calls
4. THE Idle_Monitor script SHALL declare `@connect badgephotos.corp.amazon.com` for employee badge photo loading
5. THE Idle_Monitor script SHALL declare the following `@grant` permissions: GM_addStyle, GM_xmlhttpRequest, GM_getValue, GM_setValue, GM_notification
6. THE Idle_Monitor script SHALL declare `@run-at document-idle` to ensure the page DOM is fully loaded before injection
7. THE Idle_Monitor script SHALL use namespace `https://idle-time-monitor/` and follow semantic versioning for the `@version` field
