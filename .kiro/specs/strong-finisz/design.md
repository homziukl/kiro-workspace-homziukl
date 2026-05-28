# Design Document — Strong Finisz

> **Język dokumentu:** polski. **Język kodu i identyfikatorów:** angielski (zgodnie z `.kiro/steering/style.md` i `rules-common.md`).
> **Źródło prawdy dla wymagań:** [`requirements.md`](./requirements.md) (42 wymagania).
> **Źródło wzorców technicznych:** [`projekt p2r/P2R Skrypt Rainbow V2.9.txt`](../../projekt%20p2r/P2R%20Skrypt%20Rainbow%20V2.9.txt) oraz [`projekt p2r/P2R-Privacy-Policy-Assessment.md`](../../projekt%20p2r/P2R-Privacy-Policy-Assessment.md).

---

## 1. Przegląd architektury (Overview)

### 1.1. Cel systemu

Strong Finisz to **single-file Tampermonkey userscript** (JavaScript, ES2017+, bez transpilacji), który na stronie `https://fclm-portal.amazon.com/*` renderuje nakładkowy dashboard do analizy metryki "strong finish" — porównania TPH z ostatnich 15 minut z TPH całej zmiany — w trzech procesach (AFE, P2R, Pick RF), pięciu horyzontach (Intraday → Daily → Weekly → Monthly → Rok/YTD) i wielu perspektywach (proces / ścieżka / osoba / zmiana / manager).

### 1.2. Kluczowe zasady projektowe

1. **Single-file delivery** — cały skrypt w jednym pliku `Strong Finisz/strong-finisz.user.js`, bez external dependencies, bez bundlera, bez etapu build.
2. **Session bridge** — autoryzacja wyłącznie przez cookies aktywnej sesji użytkownika na `fclm-portal.amazon.com` (wzorzec z projektu P2R).
3. **Privacy by design** — żadnych zewnętrznych endpointów, wszystkie dane w `GM_setValue` + runtime memory, 24-godzinna retencja cache, minimalizacja danych (imię + inicjał nazwiska), `Yearly_Archive` zapisuje tylko agregaty (bez danych per osoba).
4. **Defensywny parser** — parser FCLM tolerujący nieznane pola (forward compatibility), walidacja rekordów z logiem ostrzegawczym zamiast hard fail.
5. **Invariants zamiast unit-testów przypadków** — kluczowe właściwości (round-trip JSON, sumowanie per horyzont, idempotentność fetch, path drilldown sum = process total, z-score) są testowane property-based (fast-check w standalone Node.js harness).
6. **Brak szarych fontów** — tekst zawsze czarny/biały (dynamicznie `darkMode ? '#fff' : '#000'`), statusy tylko trzy wyraziste kolory (`#27ae60` / `#f39c12` / `#e74c3c`), `font-weight ≥ 600` dla etykiet, `700–800` dla liczb.
7. **Accessibility** — pełna nawigacja klawiaturą, widoczny focus outline, ARIA roles/labels, skip-link, kontrast WCAG AA.

### 1.3. High-level architektura

```mermaid
flowchart LR
    subgraph Browser[Przeglądarka użytkownika]
        subgraph TM[Tampermonkey]
            subgraph SF[Strong Finisz userscript]
                CFG[Config_Module<br/>PATH_REGISTRY<br/>SHIFT_CONFIG]
                SES[Session_Manager<br/>heartbeat 120s]
                FET[Data_Fetcher<br/>dedup + retry + cache]
                RP[Roster_Parser]
                FP[FCLM_Parser]
                TPH[TPH_Calculator]
                SHA[Shift_Aggregator]
                MAN[Manager_Aggregator]
                PATH[Path_Aggregator]
                ARC[Archive_Manager<br/>Yearly_Archive]
                ANO[Anomaly_Classifier<br/>z-score 28d]
                NOT[Notification_Manager<br/>rate-limit + night mute]
                UI[UI_Renderer<br/>+ Theme_Manager<br/>+ Keyboard_Manager]
                EXP[Export_Manager]
                TEL[Telemetry]
            end
            LS[(GM_setValue<br/>Local_Storage<br/>STRONG_FINISH_*)]
        end
    end

    subgraph Amazon[Infrastruktura Amazon — wyłącznie session-based]
        FCLM[fclm-portal.amazon.com<br/>functionRollup + employeeRoster]
    end

    FET -- GM_xmlhttpRequest<br/>withCredentials:true --> FCLM
    FCLM -- HTML response --> FET
    FET --> RP
    FET --> FP
    RP --> SHA
    FP --> TPH
    TPH --> SHA
    TPH --> PATH
    SHA --> MAN
    SHA --> ARC
    SHA --> ANO
    ARC --> ANO
    ANO --> NOT
    PATH --> UI
    MAN --> UI
    SHA --> UI
    ANO --> UI
    ARC --> UI
    UI --> EXP
    FET <--> LS
    ARC <--> LS
    CFG <--> LS
    SES -- heartbeat --> FCLM
    SES --> UI
    TEL -. metrics .-> UI
```

### 1.4. Przepływ danych (data flow)

1. **Bootstrap** (`document-idle`):
   - `Config_Module` ładuje konfigurację z `GM_getValue` (FC, process, horizon, shift_boundaries, path overrides, thresholds, bookmarks).
   - `Session_Manager` wykonuje pierwszy heartbeat-probe (`employeeRoster?limit=1`) — jeśli 401/403 → banner "Sesja wygasła" i STOP.
   - `UI_Renderer` renderuje sticky header + placeholder głównego widoku.
2. **Pierwszy fetch**:
   - `Data_Fetcher.fetchAll(process, date)` — grupuje ścieżki po `processId`, wykonuje zdeduplikowane `GM_xmlhttpRequest` (maks. 4 równolegle), odpowiedzi HTML parsuje `FCLM_Parser` z różnymi filtrami `functionId`.
   - Równolegle `Roster_Parser` pobiera `/employee/employeeRoster` (jeśli cache starszy niż 1h).
3. **Agregacja**:
   - `TPH_Calculator` — per-ścieżka TPH15m i TPHshift dla każdego operatora.
   - `Shift_Aggregator` — suma per (date, shift, process, path) → `ShiftAggregate`.
   - `Path_Aggregator` — suma ścieżek per (date, shift, process) → `ProcessAggregate` (drilldown).
   - `Manager_Aggregator` — grupowanie operatorów po `supervisorLogin` → `ManagerAggregate`.
   - `Archive_Manager.upsert(aggregate)` — idempotentny zapis do `Yearly_Archive`.
4. **Klasyfikacja**:
   - `Anomaly_Classifier` — dla aktualnego `(FC, process, shift)` wylicza μ i σ z 28-dniowego okna z `Yearly_Archive`, zwraca z-score + flagę.
5. **Render**:
   - `UI_Renderer` wywołuje właściwy sub-renderer (`IntradayRenderer`, `DailyRenderer`, …, `YTDRenderer`) z przygotowanym `ViewModel`.
6. **Odświeżanie**:
   - Intraday: timer 60s (tylko dla `selectedDate === today` i `currentShift in progress`).
   - Heartbeat: co 120s, pauzowane na `visibilitychange=hidden`.
   - `Notification_Manager` po każdym cyklu Intraday sprawdza progi krytyczne i rate-limit.
7. **Persystencja**:
   - `GM_setValue` dla cache (TTL 5 min TPH, 1 h roster), konfiguracji, bookmarków, `Yearly_Archive`.
   - Czyszczenie cache starszego niż 24h przy starcie.

### 1.5. Wymagania adresowane w tej sekcji

Overview adresuje wymagania: **1** (instalacja), **2** (session bridge), **3** (procesy), **4** (horyzonty), **5** (daty), **26** (privacy by design). Szczegóły techniczne w kolejnych rozdziałach.

---

## 2. Struktura pliku (Userscript anatomy)

### 2.1. Plik `Strong Finisz/strong-finisz.user.js`

Struktura pojedynczego pliku — dokładnie taki sam wzorzec jak `projekt p2r/P2R Skrypt Rainbow V2.9.txt`:

```javascript
// ==UserScript==
// @name         Strong Finisz — FCLM TPH Dashboard
// @namespace    https://alex-scripts/
// @version      1.0.0
// @description  Dashboard TPH "strong finish": 15-min vs shift, 3 procesy (AFE/P2R/Pick RF), 5 horyzontów (Intraday/Daily/Weekly/Monthly/YTD), anomaly detection, desktop notifications
// @match        https://fclm-portal.amazon.com/*
// @grant        GM_addStyle
// @grant        GM_xmlhttpRequest
// @grant        GM_getValue
// @grant        GM_setValue
// @connect      fclm-portal.amazon.com
// @run-at       document-idle
// ==/UserScript==

(function() {
    'use strict';

    // ---- 2.1.1  Config constants & registries ---------------------------------
    var CONFIG = { /* FC, cache TTLs, thresholds */ };
    var PATH_REGISTRY = { /* AFE/P2R/Pick RF → paths → fn+pid */ };
    var SHIFT_CONFIG = { /* day 07:15-19:45, night 19:15-07:45, gray zone */ };
    var PROCESS_CONFIG = { /* per-process labels, enabled paths */ };

    // ---- 2.1.2  Storage helpers (namespaced) ----------------------------------
    function storageGet(key, fallback) { /* GM_getValue + try/catch JSON.parse */ }
    function storageSet(key, value) { /* JSON.stringify + GM_setValue */ }
    function storageClearExpired() { /* 24h retention per Req 26.4 */ }

    // ---- 2.1.3  Session_Manager -----------------------------------------------
    var Session_Manager = { /* heartbeat, banner, visibility */ };

    // ---- 2.1.4  Data_Fetcher (+ Roster_Parser + FCLM_Parser) ------------------
    var Data_Fetcher = { /* GM_xmlhttpRequest, dedup, concurrency 4, retry */ };
    function parseRosterHTML(html) { /* identyczny wzorzec jak P2R */ }
    function parseUPHFromHTML(html, functionId, label) { /* j.w. */ }

    // ---- 2.1.5  Calculators & aggregators -------------------------------------
    var TPH_Calculator = { /* 15-min window, weighted shift hours */ };
    var Shift_Aggregator = { /* shift detection, midnight crossing, gray zone */ };
    var Manager_Aggregator = { /* group by supervisorLogin */ };
    var Path_Aggregator = { /* per-path drilldown + process totals */ };

    // ---- 2.1.6  Archive & anomaly ---------------------------------------------
    var Archive_Manager = { /* Yearly_Archive upsert + FIFO eviction */ };
    var Anomaly_Classifier = { /* 28-d z-score */ };

    // ---- 2.1.7  Notifications & bookmarks -------------------------------------
    var Notification_Manager = { /* Notification API + rate-limit + night mute */ };
    var Bookmark_Manager = { /* bookmarks + A vs B compare */ };

    // ---- 2.1.8  UI layer ------------------------------------------------------
    GM_addStyle(/* CSS-in-JS string, patrz rozdział 9 */);
    var Theme_Manager = { /* light/dark toggle, dynamic :root vars */ };
    var UI_Renderer = { /* orchestrator — wybór sub-renderera per horizon */ };
    var HeaderRenderer = { /* sticky header: FC | process | horizon | date | 🌙 | ↻ | 📌 | 💾 */ };
    var IntradayRenderer = { /* tabela + Top/Bottom + sparkline */ };
    var DailyRenderer = { /* 2 karty shift + comparison */ };
    var WeeklyRenderer = { /* 7×2 heatmap + sum row/col */ };
    var MonthlyRenderer = { /* kalendarz 28-31 dni × 2 shift */ };
    var YTDRenderer = { /* 12×31 grid + archive markers */ };
    var ManagerScorecardRenderer = { /* tab Manager Scorecard */ };
    var SparklineRenderer = { /* inline SVG */ };
    var HeatmapRenderer = { /* kolory + anomaly flags */ };
    var ComparisonRenderer = { /* A vs B split-screen */ };
    var DebugPanel = { /* Ctrl+Shift+D */ };

    // ---- 2.1.9  I/O helpers ---------------------------------------------------
    var Export_Manager = { /* JSON blob + anonimizacja */ };
    var Keyboard_Manager = { /* skróty + a11y */ };
    var FC_Switcher = { /* dropdown, multi-FC */ };
    var Telemetry = { /* metrics in runtime memory */ };

    // ---- 2.1.10  Bootstrap -----------------------------------------------------
    function init() {
        storageClearExpired();
        Config_Module.load();
        Theme_Manager.init();
        UI_Renderer.bootstrap();
        Session_Manager.start();
        Data_Fetcher.initialFetch();
        Keyboard_Manager.bind();
    }
    init();
})();
```

### 2.2. Zasady stylu

- **Jedno IIFE** (`(function(){ 'use strict'; … })();`) — żadnych ES modułów (Tampermonkey nie obsługuje `import`).
- **`var` dla top-level state**, **`let`/`const` w blokach i funkcjach** — zgodnie ze skryptem P2R.
- **Callback-based async** — `GM_xmlhttpRequest` jest callback-owe; nie opakowujemy w Promise bez potrzeby (trzymamy się stylu P2R). Tam gdzie potrzebna jest koordynacja wielu callbacków — licznik `done++; if (done === n) render();` (wzorzec z `fetchTPHData` w P2R).
- **`GM_addStyle` jeden raz przy bootstrapie** — cały CSS wstrzyknięty na start, bez dynamicznego ładowania.
- **DOM tworzony przez `document.createElement`** (nie `innerHTML` z user-derived data — XSS safety, Req `security.md`); `textContent` dla danych FCLM.
- **Dark mode przez dynamiczne class toggle** na `document.body` + CSS-in-JS z zmiennymi `--sf-bg`, `--sf-fg`, `--sf-status-green`, itd.
- **Brak zewnętrznych bibliotek** — zero React/Vue/D3/lodash. Sparkline to inline SVG, heatmap to `<div>` z inline `background-color`.

### 2.3. Konwencje nazewnictwa

| Rodzaj | Konwencja | Przykład |
|--------|-----------|----------|
| Moduły (obiekty) | `PascalCase_With_Underscores` | `Session_Manager`, `TPH_Calculator` |
| Funkcje publiczne modułu | `camelCase` | `Data_Fetcher.fetchAll()`, `Archive_Manager.upsert()` |
| Funkcje helpery (lokalne) | `camelCase` | `parseRosterHTML`, `padZero` |
| Stałe globalne | `UPPER_SNAKE_CASE` | `CONFIG`, `PATH_REGISTRY`, `FCLM_BASE` |
| Klucze Local_Storage | `STRONG_FINISH_<NAMESPACE>_<FC>` | `STRONG_FINISH_ARCHIVE_KTW3` |
| CSS class prefix | `sf-` | `sf-header`, `sf-cell-green` |
| ID prefixy DOM | `sf-` | `#sf-root`, `#sf-banner-session` |

### 2.4. Wymagania adresowane

Sekcja 2 adresuje: **1.2** (single file), **1.3** (manifest grants), **26.2** (`@connect` tylko fclm).

---

## 3. Moduły (Components and Interfaces)

Każdy moduł opisany jest jednolitym szablonem: **odpowiedzialność**, **eksponowane funkcje** (publiczne API), **stan wewnętrzny**, **zależności**, **wymagania**.

### 3.1. `Config_Module`

- **Odpowiedzialność:** zarządzanie globalną konfiguracją (`CONFIG`, `PATH_REGISTRY`, `PROCESS_CONFIG`, `SHIFT_CONFIG`), migracja konfiguracji ze starszych wersji schema, walidacja wartości konfigurowalnych.
- **Publiczne API:**
  - `load()` — odczyt z `GM_getValue` i merge z defaults.
  - `save(section, value)` — zapis pojedynczej sekcji.
  - `getPathRegistry(process)` → `PathConfig[]`.
  - `getShiftConfig(fc)` → `{ dayStart, dayEnd, nightStart, nightEnd, grayZoneMin }`.
  - `getThresholds()` → `{ greenPct, redPct, anomalyZ, criticalNotificationPct, planAttainment }`.
  - `setFC(fc)`, `setProcess(process)`, `setHorizon(h)`, `setDate(d)`.
  - `getFCList()` → `string[]` (lista poznanych FC).
- **Stan:**
  - `CONFIG` — globalny obiekt runtime (FC, process, horizon, date, dark mode).
  - `PATH_REGISTRY` — lookup `{ AFE: PathConfig[], P2R: PathConfig[], PickRF: PathConfig[] }`.
  - `PROCESS_CONFIG` — per-proces metadata (label, enabled paths).
  - `SHIFT_CONFIG` — granice zmian per FC.
- **Zależności:** tylko `GM_getValue` / `GM_setValue`.
- **Wymagania:** 1.4 (FC detection), 3.3 (persist process), 3.8 (paths override), 4.7 (persist horizon), 6.1–6.5 (shift boundaries), 8.5 (thresholds), 17.5 (plan override), 32.7 (path override), 39.3 (per-FC settings).

### 3.2. `Session_Manager`

- **Odpowiedzialność:** wykrywanie ważności sesji FCLM, heartbeat co 120s, prezentacja bannerów (sesja aktywna / wygasła / 5xx).
- **Publiczne API:**
  - `start()` — inicjuje pierwszy probe i ustawia `setInterval`.
  - `stop()` — pauza heartbeat (wywołane przez visibility handler).
  - `onFetchResponse(status)` — hook wywoływany przez `Data_Fetcher` po każdym HTTP, żeby reagować natychmiast bez czekania na następny heartbeat.
  - `getStatus()` → `{ state: 'active'|'expired'|'degraded', lastProbeAt }`.
- **Stan:**
  - `heartbeatIntervalId`, `lastProbeAt`, `state`, `visibilityPaused`.
- **Zależności:** `Data_Fetcher` (probe URL), `UI_Renderer.renderBanner`.
- **Zachowanie:**
  - Probe: `GET /employee/employeeRoster?warehouseId={FC}&limit=1`.
  - 200 → `state='active'`, wskaźnik `● Sesja aktywna` zielony.
  - 401/403 → natychmiastowy banner "Sesja FCLM wygasła" + przycisk "Otwórz FCLM".
  - 5xx → banner "FCLM tymczasowo niedostępny" (nie zmienia state na `expired`).
  - `visibilitychange=hidden` po 10 min → stop heartbeat; `visible` → wznowienie.
- **Wymagania:** 1.5 (brak sesji banner), 2.3 (401/403), 2.4 (5xx), 33 (heartbeat), 39.5 (403 → FC disabled).

### 3.3. `Data_Fetcher`

- **Odpowiedzialność:** pobieranie danych z FCLM z deduplikacją, retry, concurrency limit, cache, idempotentnością.
- **Publiczne API:**
  - `fetchAll(process, date, horizon, cb)` — orchestrator; jeden cykl dla widoku.
  - `fetchPath(path, date, cb)` — pojedyncza ścieżka.
  - `fetchRoster(fc, cb)`.
  - `fetchForHorizon(horizon, process, date, cb)` — dla Weekly/Monthly/YTD dzieli na dni.
  - `invalidateCache(scope)` — czyści runtime cache (nie Local_Storage) dla FC/date/process.
  - `getCacheStats()` → `{ hits, misses, ratio }`.
- **Stan wewnętrzny:**
  - `fetchInProgress: Map<string, boolean>` — klucz `"${process}|${date}|${horizon}"`.
  - `dedupQueue: Map<processId|dateWindow, { xhr, waiters: callback[] }>` — klucz grupujący po `processId + time window`.
  - `runtimeCache: Map<cacheKey, CacheEnvelope>`.
  - `concurrencySlots` — semafor (counter 0..4).
  - `queuedTasks: Task[]` — pending gdy `concurrencySlots === 0`.
- **Algorytm fetchAll:**
  1. Sprawdź `fetchInProgress` dla klucza — jeśli `true`, dodaj callback do `waiters` i wyjdź.
  2. Grupuj ścieżki po `processId + timeWindow`.
  3. Dla każdej grupy sprawdź `runtimeCache` → jeśli fresh (< TTL) użyj bezpośrednio.
  4. Dla miss-ów buduj URL, przydziel slot concurrency (4), wyślij `GM_xmlhttpRequest`.
  5. Po odpowiedzi: `parseUPHFromHTML(response, functionId, label)` dla KAŻDEJ ścieżki w grupie (jeden HTML, N parse'ów).
  6. `Session_Manager.onFetchResponse(status)`.
  7. Zapis do `runtimeCache` + opcjonalny zapis do `GM_setValue` z TTL envelope.
  8. Retry z exp. backoff `[1000, 2000, 4000]` dla HTTP 5xx (max 3 próby).
  9. Wywołaj wszystkich `waiters` + `cb`.
- **Klucze cache:**
  - Runtime: `"${fc}|${process}|${path}|${date}|${horizon}"` (TTL 5 min TPH, 1 h roster).
  - Local_Storage: `STRONG_FINISH_CACHE_TPH_<FC>_<PROCESS>_<PATH>_<DATE>` (JSON envelope z `schemaVersion`, `fetchedAt`, `data`).
- **Wymagania:** 2.1 (withCredentials), 2.4 (retry), 2.5 (cache), 2.6 (FC switch invalidate), 3.5 (wszystkie ścieżki), 5.5 (date change), 9.4 (60s refresh intraday), 12.6 (monthly progress), 30 (idempotence), 32.4 (dedup by processId), 35 (performance budget, 4-concurrent), 35.4 (deduplication Monthly), 35.7 (30s timeout abort).

### 3.4. `Roster_Parser`

- **Odpowiedzialność:** parsowanie HTML z `/employee/employeeRoster` do mapy `{ login → RosterEntry }`.
- **Publiczne API:**
  - `parse(html)` → `{ [login]: RosterEntry }`.
- **Algorytm:** wzorzec 1:1 z P2R `parseRosterHTML`:
  - `DOMParser().parseFromString(html, 'text/html')`.
  - `doc.querySelectorAll('tr.employee-roster')`.
  - Wyciąg `td.employeeId`, `td.userId`, `td.employeeName`, `td.badgeBarcode`, `td.supervisorLogin` (Strong Finisz dodaje supervisor — jeśli brak w P2R template, parser próbuje dodatkową kolumnę z rosteru i fallback `null`).
  - Rejekcja rekordów bez `login` lub `employeeId`.
- **Wymagania:** 2.2 (wzorzec P2R), 13.1 (supervisorLogin), 13.7 (brak managera → `(brak managera)`).

### 3.5. `FCLM_Parser`

- **Odpowiedzialność:** parsowanie HTML z `/reports/functionRollup` do `FclmRecord[]`, filtrowanie po `functionId`, normalizacja timestamp do UTC ISO-8601.
- **Publiczne API:**
  - `parse(html, functionId, label)` → `FclmRecord[]`.
  - `parseWithIntraday(html, functionId, label)` → `{ records, intradayBins: Map<string, number> }` — dodatkowo ekstraktuje 15-min biny dla sparkline.
- **Algorytm:** wzorzec z P2R `parseUPHFromHTML` + rozszerzenie:
  - `DOMParser().parseFromString`.
  - `doc.getElementById('function-' + functionId)` (primary lookup); fallback: scan `querySelectorAll('table')` i szukaj `innerHTML.indexOf(functionId) !== -1`.
  - Dla każdego `tr` w `tbody`: ekstrakcja `empId`, sumarycznego TPH, **oraz** kolumn per 15-min bin (jeśli w HTML są — w `spanType=Intraday` FCLM dostarcza splity po czasie; parser wyciąga je do sparkline).
  - Mapowanie `empId → login` przez odwróconą tablicę rosteru (`buildReverseRoster()`).
  - Tolerancja pól: nieznane atrybuty ignorowane; brakujące wymagane (`login`, `units`) → log warn + skip tego wiersza, bez przerywania całego parse'a.
  - Normalizacja timestamp: Unix epoch / ISO / string lokalny → `new Date(...).toISOString()`.
- **Wymagania:** 28 (parser invariants), 32.5 (filter by functionId z wspólnego HTML), 28.3 (forward compatibility), 28.4 (rejekcja uszkodzonych rekordów), 28.5 (UTC normalizacja).

### 3.6. `TPH_Calculator`

- **Odpowiedzialność:** obliczanie TPH15m, TPHshift, Delta_TPH, Delta_TPH_Pct, Strong_Finish_Status per operator, per ścieżka, per zmiana, per proces, per manager. Obliczanie punktów sparkline.
- **Publiczne API:**
  - `computePerAssociate(records, shiftBounds, nowOrShiftEnd)` → `AssociateMetric[]`.
  - `computeShiftTotal(records, shiftBounds, nowOrShiftEnd)` → `{ TPH15m, TPHshift, deltaPct, status, unitsTotal, associateCount }`.
  - `computeSparkline(records, shiftBounds, nowOrShiftEnd)` → `SparklinePoint[]` (okna 15-min z krokiem 5-min).
  - `computeTrendDirection(sparklinePoints)` → `'up'|'flat'|'down'` (regresja liniowa z ostatnich 6 punktów).
  - `classifyStatus(deltaPct, thresholds)` → `'GREEN'|'YELLOW'|'RED'|'N/A'`.
- **Wymagania:** 7.1–7.6 (TPH formuły), 8.1–8.4 (klasyfikacja), 10.2, 10.3 (shift totals), 13.3, 13.4 (team totals), 18.1–18.5 (sparkline), 21 (partial shift), 22 (<15 min operator), 31.4 (per path independent).

### 3.7. `Shift_Aggregator`

- **Odpowiedzialność:** detekcja zmiany, obsługa granic zmian przechodzących przez północ, reguła strefy szarej (15-min overlap), agregacja per `(date, shift, process, path)`.
- **Publiczne API:**
  - `detectCurrentShift(now, shiftConfig)` → `'day' | 'night'`.
  - `getShiftBounds(date, shift, shiftConfig)` → `{ startUTC, endUTC, windowHours }` — `date` to data **startu** zmiany (zgodnie z Req 23.1).
  - `assignShift(timestampUTC, shiftConfig)` → `{ date, shift }` — z obsługą gray zone.
  - `aggregate(records, date, shift, process, path)` → `ShiftAggregate`.
- **Algorytm `assignShift` (gray zone):**
  - Jeśli `timestamp` leży jednoznacznie w oknie jednego shift — przypisz.
  - Jeśli w gray zone (`07:15–07:45` lub `19:15–19:45`) → przypisz do zmiany, której "aktywny udział" (od shift start do timestamp) jest większy, czyli:
    - `07:15–07:29` → `day` (day zaczyna się 07:15, więc timestamp jest PO starcie day)
    - `07:30–07:45` → `day` (minęła połowa gray zone od granicy 07:30)
    - analogicznie `19:15–19:29` → `day` (still in day window), `19:30–19:45` → `night`.
  - Reguła jest symetryczna i deterministyczna.
- **Wymagania:** 6 (shift def), 10.2 (shift aggregation), 11.2 (weekly cell aggregation), 23 (midnight + gray zone).

### 3.8. `Manager_Aggregator`

- **Odpowiedzialność:** grupowanie operatorów per supervisor, obliczanie metryk zespołowych.
- **Publiczne API:**
  - `aggregate(associateMetrics, roster)` → `ManagerAggregate[]`.
  - Grupa `(brak managera)` dla operatorów bez `supervisorLogin` w rosterze.
- **Wymagania:** 13 (całość).

### 3.9. `Path_Aggregator`

- **Odpowiedzialność:** hybrydowy summary per-proces + drilldown per-ścieżka, z inwariantem sumowania.
- **Publiczne API:**
  - `aggregateByPath(shiftAggregatesPerPath)` → `PathMetrics[]`.
  - `aggregateProcess(pathMetrics)` → `ProcessAggregate` — total TPH15m, TPHshift, deltaPct.
  - `getDrilldownState(process)` → `boolean` (expanded/collapsed, per `STRONG_FINISH_DRILLDOWN_<PROCESS>` w LS).
- **Inwariant (Req 31.8):** dla każdego `(process, date, shift)`:
  `sum(pathMetrics[i].TPH15m × 0.25) === processAggregate.TPH15m × 0.25`.
- **Wymagania:** 31 (całość).

### 3.10. `Archive_Manager`

- **Odpowiedzialność:** `Yearly_Archive` — zapis zagregowanych wyników dziennych (BEZ danych per osoba), FIFO eviction po 365 dniach, idempotentny upsert, schema migration.
- **Publiczne API:**
  - `upsert(date, shift, process, path, aggregate)` — idempotent; powtórny zapis tej samej daty nadpisuje.
  - `read(date, shift, process, path)` → `ArchiveEntry | null`.
  - `readRange(startDate, endDate, process)` → `ArchiveEntry[]`.
  - `getStats()` → `{ coverage, oldestDate, sizeBytes, schemaVersion }`.
  - `exportJSON()` → `string`.
  - `clear()`, `clearExpired()` (FIFO > 365 dni).
  - `migrate(entries, fromVersion, toVersion)` — transformacja między wersjami.
  - `backfillFromFCLM(onProgress, onDone)` — batchowy fetch 90 dni × procesy × shifts, respektuje performance budget.
- **Stan:** `STRONG_FINISH_ARCHIVE_<FC>` — single JSON blob, max ~2 MB.
- **Schemat wpisu:** `ArchiveEntry` (patrz rozdział 5).
- **Wymagania:** 41 (całość), 27.3 (round-trip — rozszerzenie dla archive entry).

### 3.11. `Anomaly_Classifier`

- **Odpowiedzialność:** klasyfikacja dni/zmian jako anomalii statystycznych (z-score) z 28-dniowego okna rollingowego.
- **Publiczne API:**
  - `classify(x, historyWindow, threshold)` → `{ zScore, flag }` gdzie `flag ∈ { 'negative'|'positive'|null|'N/A-novar'|'N/A-few' }`.
  - `classifyCell(fc, process, shift, date)` → `AnomalyFlag` — używa Archive_Manager do zbudowania okna.
- **Algorytm:**
  1. Zbierz `N` wartości `Delta_TPH_Pct` z 28 dni przed `date` dla `(fc, process, shift)`.
  2. Jeśli `N < 14` → `flag='N/A-few'`, `zScore=null`.
  3. Oblicz μ, σ.
  4. Jeśli `σ == 0` → `flag='N/A-novar'`.
  5. `z = (x − μ) / σ`.
  6. `flag = z ≤ -threshold ? 'negative' : (z ≥ threshold ? 'positive' : null)`.
- **Wymagania:** 42 (całość).

### 3.12. `Notification_Manager`

- **Odpowiedzialność:** desktop i in-app powiadomienia z rate-limit, night mute, historia, deduplikacja per (process, shift, type).
- **Publiczne API:**
  - `requestPermission(cb)` — wrapper na `Notification.requestPermission()`.
  - `notify({ type, process, shift, title, body, meta })` — z checkiem rate-limit, night mute i visibility.
  - `getHistory()` → `NotificationRecord[]` (max 50 rotacyjnie).
- **Reguły:**
  - Rate-limit: 1 notyfikacja per `(process, shift, type)` w oknie 15 min.
  - Night mute: jeśli `notifyMuteNight && now.hour ∈ [22, 6]` i shift `night` → zapisz w historii, nie pokazuj.
  - Visibility: jeśli `document.visibilityState === 'visible'` → in-app banner; jeśli `hidden` → desktop `Notification`.
  - Trigger warunki (Req 40.4): `deltaPct ≤ thresholdCritical` **przez 2 kolejne cykle** refresh (120s) — wymaga licznika recurrence.
- **Wymagania:** 40 (całość).

### 3.13. `UI_Renderer` (orchestrator)

- **Odpowiedzialność:** orchestracja sub-rendererów, zarządzanie root DOM, dirty-checking (nie re-render jeśli ViewModel się nie zmienił).
- **Publiczne API:**
  - `bootstrap()` — inicjalizacja root DOM + CSS + header.
  - `renderView(viewModel)` — wybór sub-renderera na podstawie `horizon`.
  - `renderBanner({ type, message, actions })` — statusy sesji / ostrzeżenia.
  - `showLoading({ label, current, total })` — progress dla Monthly/YTD.
- **Sub-renderery:** każdy eksponuje `render(container, viewModel)`; szczegóły w rozdziale 8.
- **Wymagania:** 4 (horyzonty), 9–12 (widoki), 15, 16, 17 (dodatki), 24, 25 (UI polish).

### 3.14. `HeaderRenderer`

Sticky header (zawsze widoczny przy scrollu):

```
[Strong Finisz] [FC: KTW3 ▾] | [AFE] [P2R] [Pick RF] | [Intraday] [Dzień] [Tydzień] [Miesiąc] [Rok] | [📅 2026-04-18] | [🌙] [↻] [📌] [⭐] [💾] [⚙] [🔧]
                                                                                                              dark   refr  book  fav  exp cfg debug
```

Pod headerem wąski pasek statusu: `● Sesja aktywna 14:23:05 | ⚡ Cache hit 82% | 🔔 Powiadomienia: on`.

- **Wymagania:** 3.1 (procesy), 4.1 (horyzonty), 5.1 (data), 24.5 (dark toggle), 25.3 (sticky), 33.3 (sesja wskaźnik), 37.1, 37.2 (bookmarki), 39.1, 39.6 (FC switcher + kontekst).

### 3.15. Sub-renderery widoków

| Renderer | Wymagania | Krótki opis |
|----------|-----------|-------------|
| `IntradayRenderer` | 9, 14, 18 | Tabela operatorów + Top 5 / Bottom 5 + sparkline per shift + licznik `Aktywni: N | G:X Y:Y R:Z`. Sortowanie kolumn. Paginacja 25/stronę lub virtual scroll > 50 wierszy. Operatorzy `N/A` w osobnej sekcji "Zbyt krótki staż na zmianie" (Req 22.4). Akordeon drilldown per-path poniżej (Req 31.3). |
| `DailyRenderer` | 10, 15, 17 | Dwie karty (day / night) z TPH15m / TPHshift / Delta / Status + porównawczy wiersz `Day − Night` + ramka Plan Attainment jeśli `planTPH` dostępny. Akordeon drilldown per-path per-shift. |
| `WeeklyRenderer` | 11, 16 | Heatmap 7×2 + wiersz `Suma tygodnia` + kolumna `Suma dnia` + wskaźnik WoW w nagłówku widoku. Kliknięcie komórki → `DailyRenderer`. |
| `MonthlyRenderer` | 12, 16 | Kalendarz 28-31 dni × 2 shift (każdy dzień = dwie trójkątne/prostokątne połowy). Podsumowanie % GREEN/YELLOW/RED + średnia miesięczna + wskaźnik MoM. Kliknięcie dnia → `DailyRenderer`. |
| `YTDRenderer` | 41 | Grid 12 miesięcy × 31 dni × 2 shift. Komórki z archiwum oznaczone 📦/hatch pattern. Brak danych → `⋯ Brak archiwum`. Agregaty roczne + YoY. Kliknięcie: ≤90 dni → live fetch Daily; >90 dni → modal "Widok z archiwum". |
| `ManagerScorecardRenderer` | 13 | Tabela managerów z metrykami zespołowymi + kolumna `Nowi/N/A` (Req 22.3). Drilldown do listy operatorów managera. |
| `SparklineRenderer` | 18 | Inline SVG 180×32 px, polyline w kolorze statusu ostatniego punktu. Legenda: `ostatnie 15min: X | avg zmiana: Y | trend ↑/→/↓`. |
| `HeatmapRenderer` | 8, 42 | Helper do kolorowania komórek (GREEN/YELLOW/RED/neutral N/A) + dołączania ikony flagi anomalii (⚠/⭐) w prawym górnym rogu. |
| `ComparisonRenderer` | 37 | Split-screen A vs B z delta metrykami i osobnym schematem kolorów (GREEN=A>B, RED=A<B, YELLOW=±1pp). |
| `DebugPanel` | 34, 36 | Modal `Ctrl+Shift+D` z: path stats (fetch time, HTTP status, record count, from cache), raw HTML preview (10 KB), reset cache button, dedup counter, Telemetry (fetch latency p50/p95/p99, cache hit ratio, retry count, parse errors), historia notyfikacji. |

### 3.16. `Theme_Manager`

- **Odpowiedzialność:** light/dark mode, dynamiczne CSS custom properties.
- **Publiczne API:** `init()`, `toggle()`, `isDark()`.
- **Technika:** CSS variables na `:root` (np. `--sf-fg`, `--sf-bg`, `--sf-bg-panel`, `--sf-border`, `--sf-focus-outline`) + klasa `.sf-dark` na `document.body` przełącza wartości. Wartości sztywne:

| Zmienna | Light | Dark |
|---------|-------|------|
| `--sf-fg` (tekst) | `#000` | `#fff` |
| `--sf-bg` (tło body nakładki) | `#ffffff` | `#1a1a1a` |
| `--sf-bg-panel` | `#f5f5f5` | `#262626` |
| `--sf-border` | `#d0d0d0` | `#3a3a3a` |
| `--sf-focus-outline` | `#2980b9` | `#f39c12` |
| `--sf-green` | `#27ae60` (oba) | `#27ae60` |
| `--sf-yellow` | `#f39c12` (oba) | `#f39c12` |
| `--sf-red` | `#e74c3c` (oba) | `#e74c3c` |

- **Wymagania:** 24 (całość), 38.2 (focus outline).

### 3.17. `Bookmark_Manager`

- **Odpowiedzialność:** CRUD bookmarków `{ name, fc, process, horizon, date, createdAt }`, tryb "Porównaj A vs B".
- **Publiczne API:** `save(bookmark)`, `list()`, `remove(id)`, `activateCompare(bookmarkBId | offsetDays)`.
- **Stan:** `STRONG_FINISH_BOOKMARKS` (array, max 50).
- **Wymagania:** 37 (całość).

### 3.18. `FC_Switcher`

- **Odpowiedzialność:** dropdown FC, walidacja kodu FC, oznaczanie FC jako `⚠ Brak uprawnień` po 403 na heartbeat.
- **Publiczne API:** `switchTo(fc)`, `addFC(fc)`, `getList()`.
- **Zachowanie:** przy switch → `Data_Fetcher.invalidateCache('fc')` + reload danych z zachowaniem (process, horizon, date).
- **Wymagania:** 39 (całość).

### 3.19. `Export_Manager`

- **Odpowiedzialność:** eksport snapshotu widoku do JSON (Blob download), opcjonalna anonimizacja, eksport `Yearly_Archive`.
- **Publiczne API:**
  - `exportViewSnapshot({ anonymize })` → uruchamia download.
  - `exportArchive()` → download `strong-finisz-archive-<FC>-<YYYYMMDD>.json`.
  - `anonymizeData(data)` → deep copy z zamianą `login → USER_<hash>`, `name → "Osoba N"`.
- **Technika:** `new Blob([JSON.stringify(data)], { type: 'application/json' })` + `URL.createObjectURL` + anchor `download` — wyłącznie natywnie, brak fetch/XHR.
- **Wymagania:** 19 (całość), 41.9 (archive export).

### 3.20. `Keyboard_Manager`

- **Odpowiedzialność:** globalne skróty i delegowana nawigacja klawiaturą w tabelach/kalendarzach.
- **Skróty:**
  - `Ctrl+Shift+R` — refresh.
  - `Ctrl+Shift+L` — toggle dark mode.
  - `Ctrl+Shift+D` — otwórz Debug panel.
  - `Ctrl+Shift+E` — Eksport JSON.
  - `Ctrl+Shift+B` — toggle bookmark aktualnego widoku.
  - `Ctrl+Shift+C` — tryb Porównaj (A vs B).
  - `↑↓` — w tabeli Intraday nawigacja między operatorami.
  - `←→` — w Monthly/YTD nawigacja między dniami.
  - `Esc` — zamknij modal / Debug panel.
- **a11y:** wstrzykuje `<a class="sf-skip-link" href="#sf-main">Przejdź do treści</a>` na początek `document.body`.
- **Wymagania:** 38 (całość).

### 3.21. `Telemetry`

- **Odpowiedzialność:** zbieranie metryk runtime (bez wysyłki).
- **Metryki:** `totalFetches`, `cacheHits`, `cacheHitRatio`, `fetchLatencyMs (p50/p95/p99)`, `retryCount`, `parseErrors`, `sessionExpiredCount`.
- **Publiczne API:** `record(event, data)`, `snapshot()` → object, `reset()`.
- **Logowanie:** `console.debug('[StrongFinisz][Telemetry]', snapshot())` co 10 min.
- **Wymagania:** 36 (całość).

---

## 4. Model danych (Data Models)

Typy dokumentowane w stylu TypeScript/JSDoc. W runtime to zwykłe obiekty JS — walidacja odbywa się w parserach i przy zapisie do storage.

### 4.1. Rejestr ścieżek i konfiguracja procesów

```typescript
// Konfiguracja pojedynczej ścieżki w rejestrze
interface PathConfig {
  process: 'AFE' | 'P2R' | 'PickRF';
  pathName: string;              // np. 'Induct', 'Chuting', 'Rebin', 'Pack Multis', 'Pick P2R', 'RF Pick'
  functionId: string;            // np. '4300034944'
  processId: string;             // np. '01003051' lub '1002991'
  parserKind: 'fclm_functionRollup';   // rozszerzalne w przyszłości
  enabled: boolean;              // Req 32.6 — wyłączone jeśli brak process ID
  renamedFrom?: string;          // dokumentacja przemianowania (P2R fclmPackFunction → AFE/Chuting)
}

// Pre-konfigurowane wartości (Req 32.2)
const PATH_REGISTRY: PathConfig[] = [
  { process: 'AFE',    pathName: 'Induct',      functionId: '4300034944', processId: '01003051', parserKind: 'fclm_functionRollup', enabled: true },
  { process: 'AFE',    pathName: 'Chuting',     functionId: '4300008648', processId: '01002969', parserKind: 'fclm_functionRollup', enabled: true,
    renamedFrom: 'P2R.PROCESS_CONFIG.AFE.fclmPackFunction' },
  { process: 'AFE',    pathName: 'Rebin',       functionId: '4300034935', processId: '01003051', parserKind: 'fclm_functionRollup', enabled: true },
  { process: 'P2R',    pathName: 'Pack Multis', functionId: '4300018879', processId: '01002972', parserKind: 'fclm_functionRollup', enabled: true },
  { process: 'P2R',    pathName: 'Pick P2R',    functionId: '4300008655', processId: '1002991',  parserKind: 'fclm_functionRollup', enabled: true },
  { process: 'PickRF', pathName: 'RF Pick',     functionId: '4300000184', processId: '1002991',  parserKind: 'fclm_functionRollup', enabled: true },
];
```

**Kluczowa obserwacja:** `Pick P2R` i `RF Pick` dzielą `processId='1002991'` — `Data_Fetcher` musi zdeduplikować HTTP request (Req 32.4) i parsować ten sam HTML dwukrotnie z różnymi `functionId`.

### 4.2. Surowe dane z FCLM

```typescript
// Pojedynczy rekord operatora zwrócony przez parser
interface FclmRecord {
  login: string;                 // empId → roster → login
  employeeId: string;
  timestamp: string;             // UTC ISO-8601 (Req 28.5)
  units: number;                 // liczba jednostek przetworzonych (TPH cell total)
  process: 'AFE' | 'P2R' | 'PickRF';
  pathName: string;
  functionId: string;
  // 15-min bins wyciągnięte z Intraday HTML (dla sparkline)
  intradayBins?: Array<{ windowStartUTC: string; windowEndUTC: string; units: number }>;
}

// Wpis w tablicy rosteru
interface RosterEntry {
  employeeId: string;
  login: string;
  name: string;                  // pełne imię i nazwisko z FCLM
  displayName: string;           // imię + inicjał nazwiska (Req 19.4, 14.3)
  badgeId: string | null;
  supervisorLogin: string | null;   // kluczowe dla Manager_Aggregator (Req 13.1)
}
```

### 4.3. Metryki (po obliczeniach TPH_Calculator)

```typescript
interface AssociateMetric {
  login: string;
  displayName: string;            // imię + inicjał
  managerLogin: string | null;
  shift: 'day' | 'night';
  process: 'AFE' | 'P2R' | 'PickRF';
  pathName: string | 'ALL';       // 'ALL' = suma po ścieżkach operatora w zmianie
  TPH15m: number;
  TPHshift: number;
  deltaTPH: number;
  deltaTPHPct: number | null;     // null jeśli operator <15 min lub TPHshift==0 (Req 7.4, 22.1)
  status: 'GREEN' | 'YELLOW' | 'RED' | 'N/A';
  unitsTotal: number;
  workHoursInShift: number;
  firstActivityAt: string;        // UTC ISO — do flagi "Zbyt krótki staż"
}

// Metryki per ścieżka w ramach procesu/zmiany
interface PathMetrics {
  pathName: string;
  process: 'AFE' | 'P2R' | 'PickRF';
  date: string;                   // YYYY-MM-DD (data startu zmiany)
  shift: 'day' | 'night';
  TPH15m: number;
  TPHshift: number;
  deltaTPH: number;
  deltaTPHPct: number | null;
  status: 'GREEN' | 'YELLOW' | 'RED' | 'N/A';
  unitsTotal: number;
  totalWorkHours: number;
  associateCount: number;
  hasData: boolean;               // Req 3.7 — false jeśli FCLM zwrócił pustą tabelę dla tej ścieżki
}

// Agregat per zmiana (suma po ścieżkach procesu) — Req 10, 31
interface ShiftAggregate {
  fc: string;
  date: string;                   // data startu zmiany (Req 23.1)
  shift: 'day' | 'night';
  process: 'AFE' | 'P2R' | 'PickRF';
  TPH15m: number;
  TPHshift: number;
  deltaTPH: number;
  deltaTPHPct: number | null;
  status: 'GREEN' | 'YELLOW' | 'RED' | 'N/A';
  unitsTotal: number;
  totalWorkHours: number;
  associateCount: number;
  associateCountNA: number;       // Req 22.3 — operatorzy z <15 min
  sparklinePoints: SparklinePoint[];    // dla Intraday (Req 18)
  trendDirection: 'up' | 'flat' | 'down';
  planTPH: number | null;         // Req 17 — z FCLM lub user override
  planAttainmentPct: number | null;
  paths: PathMetrics[];           // drilldown (Req 31.2)
  anomaly?: AnomalyFlag;          // Req 42
}

interface SparklinePoint {
  windowStartUTC: string;
  windowEndUTC: string;
  TPH: number;
}

// Agregat managera (Req 13)
interface ManagerAggregate {
  managerLogin: string;           // '(brak managera)' dla sieroty
  managerName: string;
  process: 'AFE' | 'P2R' | 'PickRF';
  date: string;
  shift: 'day' | 'night';
  associateCount: number;
  associateCountNA: number;       // Req 22.3
  unitsTotal: number;
  TPH15m_team: number;
  TPHshift_team: number;
  deltaTPH_team: number;
  deltaTPHPct_team: number | null;
  status: 'GREEN' | 'YELLOW' | 'RED' | 'N/A';
  associates: AssociateMetric[];  // do drilldownu z listą operatorów (Req 13.6)
}
```

### 4.4. Archiwum roczne (Yearly_Archive)

```typescript
// Wpis archiwum — TYLKO agregaty, BEZ danych per osoba (Req 41.13)
interface ArchiveEntry {
  schemaVersion: number;          // Req 41.10 — aktualnie 1
  date: string;                   // YYYY-MM-DD, startu zmiany
  shift: 'day' | 'night';
  process: 'AFE' | 'P2R' | 'PickRF';
  path: string;                   // pathName lub 'ALL' (summary procesu)
  totalUnits: number;
  totalWorkHours: number;
  TPH15m: number;
  TPHshift: number;
  deltaTPHPct: number | null;
  status: 'GREEN' | 'YELLOW' | 'RED' | 'N/A';
  associateCount: number;
  fetchedAt: string;              // UTC ISO, kiedy wpis został utrwalony
}

// Cała struktura w Local_Storage pod kluczem STRONG_FINISH_ARCHIVE_<FC>
interface ArchiveBlob {
  schemaVersion: number;          // globalna wersja blob'a
  fc: string;
  entries: ArchiveEntry[];        // klucz logiczny: (date, shift, process, path)
  lastUpdatedAt: string;
}
```

### 4.5. Anomaly, Bookmark, Notification

```typescript
interface AnomalyFlag {
  zScore: number | null;          // null dla N/A
  flag: 'negative' | 'positive' | null | 'N/A-few' | 'N/A-novar';
  mu: number | null;
  sigma: number | null;
  windowSize: number;             // liczba dni użytych (≤ 28)
  threshold: number;              // próg użyty przy klasyfikacji (default 2.0)
}

interface Bookmark {
  id: string;                     // uuid-like (Date.now()+'-'+rand)
  name: string;                   // user label, np. "Środa WoW"
  fc: string;
  process: 'AFE' | 'P2R' | 'PickRF';
  horizon: 'intraday' | 'daily' | 'weekly' | 'monthly' | 'ytd';
  date: string;                   // YYYY-MM-DD
  compareWith?: { bookmarkId?: string; offsetDays?: number };
  createdAt: string;
}

interface NotificationRecord {
  timestamp: string;
  type: 'red-finish' | 'strong-finisher' | 'anomaly-negative';
  process: 'AFE' | 'P2R' | 'PickRF';
  shift: 'day' | 'night';
  fc: string;
  title: string;
  body: string;
  deliveredAs: 'desktop' | 'in-app' | 'muted-night';
}
```

### 4.6. Envelope cache

```typescript
// Wszystkie wpisy w Local_Storage są zapakowane w envelope (Req 27)
interface CacheEnvelope<T> {
  schemaVersion: number;
  key: string;
  fetchedAt: string;              // UTC ISO
  expiresAt: string;              // UTC ISO; 'never' nieobsługiwane
  data: T;
}
```

### 4.7. Schemat kluczy Local_Storage (namespace `STRONG_FINISH_*`)

| Klucz | Payload | TTL | Req |
|-------|---------|-----|-----|
| `STRONG_FINISH_FC_LIST` | `string[]` | — | 39.1 |
| `STRONG_FINISH_FC_CURRENT` | `string` | — | 39 |
| `STRONG_FINISH_PROCESS_<FC>` | `'AFE'\|'P2R'\|'PickRF'` | — | 3.3 |
| `STRONG_FINISH_HORIZON_<FC>` | `'intraday'\|...` | — | 4.7 |
| `STRONG_FINISH_DARKMODE` | `boolean` | — | 24.5 |
| `STRONG_FINISH_SHIFTS_<FC>` | `{dayStart,dayEnd,nightStart,nightEnd,grayZoneMin}` | — | 6.4 |
| `STRONG_FINISH_PATHS_<FC>_<PROCESS>` | override `PathConfig[]` | — | 3.8, 32.7 |
| `STRONG_FINISH_THRESHOLDS` | `{greenPct,redPct,anomalyZ,criticalNotifyPct,planAttainThresh,notifyMuteNight}` | — | 8.5, 17.5, 40.1, 42.6 |
| `STRONG_FINISH_DRILLDOWN_<PROCESS>` | `boolean` (expanded) | — | 31.7 |
| `STRONG_FINISH_ROSTER_<FC>` | `CacheEnvelope<Record<string,RosterEntry>>` | 1 h | 2.5 |
| `STRONG_FINISH_TPH_<FC>_<PROCESS>_<PATH>_<DATE>` | `CacheEnvelope<FclmRecord[]>` | 5 min | 2.5 |
| `STRONG_FINISH_ARCHIVE_<FC>` | `ArchiveBlob` | 365 d FIFO | 41.2 |
| `STRONG_FINISH_BOOKMARKS` | `Bookmark[]` (max 50) | — | 37.1 |
| `STRONG_FINISH_NOTIFICATIONS` | `NotificationRecord[]` (max 50 FIFO) | — | 40.8 |
| `STRONG_FINISH_NOTIFY_PERMISSION` | `'granted'\|'denied'\|'default'` | — | 40.2 |
| `STRONG_FINISH_PLAN_TPH_<FC>_<PROCESS>` | `number` (user override) | — | 17.5 |

**Automatyczne czyszczenie (Req 26.4):** przy starcie skryptu `storageClearExpired()` iteruje po kluczach rozpoczynających się od `STRONG_FINISH_` i usuwa envelope, których `expiresAt` < now lub `fetchedAt` < now − 24 h (dla envelope bez TTL).

---

## 5. Algorytmy (pseudocode)

### 5.1. `TPH_Calculator.computePerAssociate` — obliczanie TPH15m i TPHshift

```
INPUT:  records: FclmRecord[] (jedna ścieżka, jedna zmiana),
        shiftBounds: { startUTC, endUTC, windowHours },
        nowOrShiftEnd: UTC timestamp (live = now, historical = shiftBounds.endUTC)

ALGORITHM computePerAssociate:
  grouped = groupBy(records, 'login')
  results = []
  for login, recs in grouped:
    # Okno 15-minutowe
    windowStart = nowOrShiftEnd − 15 minutes
    unitsLast15m = sum(r.units for r in recs if windowStart ≤ r.timestamp ≤ nowOrShiftEnd)
    TPH15m = unitsLast15m / 0.25     # 15 min == 0.25 h

    # Okno całej zmiany
    shiftStart = shiftBounds.startUTC
    shiftCurrent = min(nowOrShiftEnd, shiftBounds.endUTC)
    recsInShift = [r for r in recs if shiftStart ≤ r.timestamp ≤ shiftCurrent]
    unitsShift = sum(r.units for r in recsInShift)
    firstActivity = min(r.timestamp for r in recsInShift) if recsInShift else null
    workHours = (shiftCurrent − firstActivity) / 3600 if firstActivity else 0

    if workHours < 0.25 or unitsShift == 0:    # Req 7.4, 22.1 — <15 min pracy
      deltaPct = null
      status = 'N/A'
      TPHshift = null
    else:
      TPHshift = unitsShift / workHours
      deltaTPH = TPH15m − TPHshift
      deltaPct = (deltaTPH / TPHshift) × 100
      status = classifyStatus(deltaPct, thresholds)

    results.push({ login, TPH15m, TPHshift, deltaTPH, deltaPct, status, workHours,
                   unitsTotal: unitsShift, firstActivityAt: firstActivity })

  return results

classifyStatus(deltaPct, thresholds):
  if deltaPct is null: return 'N/A'
  if deltaPct ≥ thresholds.greenPct: return 'GREEN'
  if deltaPct ≤ thresholds.redPct: return 'RED'
  return 'YELLOW'
```

### 5.2. Detekcja zmiany i obsługa granic przez północ

```
INPUT:  now: Date,
        shiftConfig: { dayStart: '07:15', dayEnd: '19:45', nightStart: '19:15', nightEnd: '07:45', grayZoneMin: 30 }
        (domyślne wartości Req 6.1, 6.2; grayZoneMin = rozmiar okna overlapu symetrycznie)

ALGORITHM detectCurrentShift(now, cfg):
  hour = now.getHours() + now.getMinutes()/60
  # Strefa dzienna: w pełni między 07:45 a 19:15 (bez gray zone)
  # Strefa nocna:   w pełni między 19:45 a 07:15 następnego dnia

  if hour ≥ parseHM(cfg.dayStart) and hour < parseHM(cfg.dayEnd):
    return 'day'
  return 'night'

ALGORITHM getShiftBounds(date, shift, cfg):
  # date = YYYY-MM-DD — data STARTU zmiany (Req 23.1)
  if shift == 'day':
    startUTC = toUTC(date + ' ' + cfg.dayStart, fcTimezone)
    endUTC   = toUTC(date + ' ' + cfg.dayEnd, fcTimezone)
    return { startUTC, endUTC, windowHours: (endUTC − startUTC)/3600 }
  else:  # night — przechodzi przez północ
    startUTC = toUTC(date + ' ' + cfg.nightStart, fcTimezone)
    nextDay = addDays(date, 1)
    endUTC   = toUTC(nextDay + ' ' + cfg.nightEnd, fcTimezone)
    return { startUTC, endUTC, windowHours: (endUTC − startUTC)/3600 }

ALGORITHM assignShift(timestampUTC, cfg):
  # Zwraca { date, shift } — data STARTU zmiany
  localHM = toLocalHM(timestampUTC, fcTimezone)
  localDate = toLocalDate(timestampUTC, fcTimezone)

  # Strefa szara (Req 23.4): 15-min overlap wokół 07:30 i 19:30
  # Reguła: przypisujemy do zmiany, której aktywne okno zawiera więcej czasu do tej minuty
  if localHM ∈ [07:15, 07:45]:
    # gray zone poranny — decyzja: 07:15–07:29 → day (właśnie zaczyna się day, zmiana nocna już kończy)
    #                                07:30–07:45 → day (day aktywny, night już skończył)
    return { date: localDate, shift: 'day' } if localHM ≥ 07:15
    # (night shift z poprzedniego dnia już zakończył się o 07:15 — timestamp w gray zone NALEŻY do day)
  if localHM ∈ [19:15, 19:45]:
    # gray zone wieczorny
    if localHM < 19:30:
      return { date: localDate, shift: 'day' }   # day wciąż aktywny do 19:30
    else:
      return { date: localDate, shift: 'night' } # night przejmuje od 19:30

  # Poza strefą szarą — jednoznaczne
  if localHM ∈ [07:45, 19:15]:
    return { date: localDate, shift: 'day' }
  else:  # [19:45, 07:15] następnego dnia
    if localHM ≥ 19:45:
      return { date: localDate, shift: 'night' }         # night zaczyna się dnia localDate
    else:  # [00:00, 07:15]
      return { date: addDays(localDate, -1), shift: 'night' }  # należy do night z dnia poprzedniego
```

**Uzasadnienie reguły gray zone:** reguła jest deterministyczna (bez zależności od kolejności wywołań), symetryczna wokół obu granic i zapewnia że `assignShift(t)` jest funkcją czystą — ten sam timestamp zawsze trafia w tę samą zmianę. Jest to kluczowe dla inwariantu z Req 29 (sumowanie per horyzont).

### 5.3. Path drilldown aggregation (Req 31.8)

```
INPUT:  pathMetricsList: PathMetrics[]  (wszystkie ścieżki procesu dla danej zmiany)

ALGORITHM aggregateProcess(pathMetricsList):
  unitsTotal15m = 0
  unitsTotalShift = 0
  workHoursShift = 0       # ważona suma godzin pracy operatorów
  associateSet = Set()
  hasAnyData = false

  for p in pathMetricsList:
    if not p.hasData: continue
    hasAnyData = true
    unitsTotal15m += p.TPH15m × 0.25
    unitsTotalShift += p.TPHshift × p.totalWorkHours
    workHoursShift += p.totalWorkHours
    associateSet.union(p.associates)

  if not hasAnyData:
    return null    # UI pokaże "Brak danych procesu"

  TPH15m = unitsTotal15m / 0.25
  TPHshift = unitsTotalShift / workHoursShift if workHoursShift > 0 else 0
  deltaPct = ((TPH15m − TPHshift) / TPHshift × 100) if TPHshift > 0 else null

  return { TPH15m, TPHshift, deltaPct, status: classifyStatus(deltaPct),
           associateCount: associateSet.size, totalWorkHours: workHoursShift }
```

**Inwariant (Req 31.8, testowany PBT):** dla każdego procesu/zmiany suma `pathMetrics[i].TPH15m × 0.25` (jednostek z 15-min okna per ścieżka) musi być równa `processAggregate.TPH15m × 0.25`.

### 5.4. Deduplikacja fetch po `processId`

```
INPUT:  paths: PathConfig[]  (wszystkie ścieżki wybranego procesu),
        timeWindow: { startDateIntraday, startHour, startMinute, endDateIntraday, endHour, endMinute }

ALGORITHM groupByRequest(paths, timeWindow):
  groups = Map()     # klucz: "${processId}|${hashOfTimeWindow}"
  for p in paths:
    key = p.processId + '|' + hash(timeWindow)
    if not groups.has(key):
      groups.set(key, { processId: p.processId, url: buildTPHUrl(p.processId, timeWindow),
                        pathsToParse: [] })
    groups.get(key).pathsToParse.push(p)  # np. Pick P2R + RF Pick w jednej grupie
  return groups.values()

ALGORITHM fetchGroup(group, cb):
  GM_xmlhttpRequest({
    method: 'GET',
    url: group.url,
    withCredentials: true,
    onload: (r) => {
      recordsByPath = {}
      for path in group.pathsToParse:
        recordsByPath[path.pathName] = parseUPHFromHTML(r.responseText, path.functionId, path.pathName)
      Telemetry.record('dedupSaved', group.pathsToParse.length − 1)  # ile requestów zaoszczędziliśmy
      cb(null, recordsByPath)
    },
    onerror: (e) => retryWithBackoff(group, attempt+1, cb)
  })
```

### 5.5. Exponential backoff retry (Req 2.4)

```
retryWithBackoff(task, attempt, cb):
  delays = [1000, 2000, 4000]   # ms — 3 retry'e
  if attempt >= 3:
    UI_Renderer.renderBanner({ type: 'orange',
      message: 'FCLM tymczasowo niedostępny — spróbuję ponownie za 60 sekund' })
    setTimeout(() => retryWithBackoff(task, 0, cb), 60000)
    return
  setTimeout(() => executeFetch(task, (err, data) => {
    if (err && err.isHTTP5xx): retryWithBackoff(task, attempt+1, cb)
    else cb(err, data)
  }), delays[attempt])
```

HTTP 401/403 NIE wyzwala retry — natychmiast `Session_Manager.showExpiredBanner()`.

### 5.6. Z-score rolling window (Req 42)

```
INPUT:  x: number | null  (Delta_TPH_Pct obserwowany),
        window: number[]  (historyczne Delta_TPH_Pct z ostatnich 28 dni),
        threshold: number (domyślnie 2.0)

ALGORITHM classify(x, window, threshold):
  if x is null: return { zScore: null, flag: null }
  n = window.length
  if n < 14: return { zScore: null, flag: 'N/A-few', mu: null, sigma: null, windowSize: n, threshold }

  mu = sum(window) / n
  variance = sum((w − mu)² for w in window) / (n − 1)    # sample variance
  sigma = sqrt(variance)

  if sigma == 0: return { zScore: null, flag: 'N/A-novar', mu, sigma: 0, windowSize: n, threshold }

  z = (x − mu) / sigma
  if z ≤ −threshold:
    flag = 'negative'
  elif z ≥ threshold:
    flag = 'positive'
  else:
    flag = null

  return { zScore: z, flag, mu, sigma, windowSize: n, threshold }
```

**Inwariant (Req 42.10, testowany PBT):** dla `x = μ` → `z = 0`, `flag = null`; dla `x = μ + k·σ` → `z = k`, `flag = 'negative'` iff `k ≤ -threshold`, `'positive'` iff `k ≥ threshold`, w przeciwnym razie `null`.

### 5.7. YTD archive idempotent upsert (Req 41.4, 41.11)

```
INPUT:  entry: ArchiveEntry
STATE:  archive: ArchiveBlob (in runtime memory + GM_setValue)

ALGORITHM upsert(entry):
  key = (entry.date, entry.shift, entry.process, entry.path)
  existingIdx = archive.entries.findIndex(e => keyOf(e) == key)
  if existingIdx >= 0:
    archive.entries[existingIdx] = entry    # nadpisanie — idempotentne
  else:
    archive.entries.push(entry)

  # FIFO eviction: trzymaj max 365 dni różnych dat
  distinctDates = unique(archive.entries.map(e => e.date)).sort()
  if distinctDates.length > 365:
    cutoffDate = distinctDates[distinctDates.length − 365]
    archive.entries = archive.entries.filter(e => e.date >= cutoffDate)

  archive.lastUpdatedAt = nowUTC()
  GM_setValue('STRONG_FINISH_ARCHIVE_' + fc, JSON.stringify(archive))
```

**Inwariant idempotentności:** `upsert(e); upsert(e)` daje ten sam stan co pojedyncze `upsert(e)`.
**Round-trip (Req 41.11):** `JSON.parse(JSON.stringify(entry))` ≡ `entry` — testowany PBT.

### 5.8. Sparkline rolling windows (Req 18)

```
INPUT:  records: FclmRecord[] (dla jednej zmiany, wszystkie ścieżki procesu),
        shiftBounds, nowOrShiftEnd

ALGORITHM computeSparkline(records, shiftBounds, nowOrShiftEnd):
  windowSizeMin = 15
  stepMin = 5
  points = []

  cursor = shiftBounds.startUTC + windowSizeMin minutes
  while cursor ≤ nowOrShiftEnd:
    winStart = cursor − windowSizeMin minutes
    winEnd = cursor
    units = sum(r.units for r in records if winStart ≤ r.timestamp ≤ winEnd)
    points.push({ windowStartUTC: winStart, windowEndUTC: winEnd, TPH: units / 0.25 })
    cursor += stepMin minutes

  return points

ALGORITHM computeTrendDirection(points):
  if points.length < 2: return 'flat'    # Req 18.4
  last6 = points.slice(-6)
  # Prosta regresja liniowa slope
  xs = indices 0..last6.length−1
  ys = last6.map(p => p.TPH)
  slope = linearRegressionSlope(xs, ys)
  eps = 0.5    # TPH/indeks — próg "flat"
  if slope > eps: return 'up'
  if slope < -eps: return 'down'
  return 'flat'
```

### 5.9. Rate-limiting powiadomień (Req 40.6)

```
STATE:  notificationBuckets: Map<key, timestamp[]>    # klucz = "<process>|<shift>|<type>"

ALGORITHM notify({ type, process, shift, ... }):
  key = process + '|' + shift + '|' + type
  now = Date.now()
  bucket = notificationBuckets.get(key) || []
  # Oczyść wpisy starsze niż 15 min
  bucket = bucket.filter(t => now − t < 15*60*1000)

  if bucket.length >= 1:
    # rate-limited: max 1 per 15 min per (process, shift, type)
    Telemetry.record('notificationSuppressed', { type, process, shift })
    return { delivered: false, reason: 'rate-limited' }

  # Night mute (Req 40.9)
  if shiftIsNight and muteNightEnabled and hourNow ∈ [22, 6]:
    NotificationRecord.push({ ..., deliveredAs: 'muted-night' })
    return { delivered: false, reason: 'muted-night' }

  # Delivery
  if document.visibilityState == 'visible':
    renderInAppBanner(...)
    deliveredAs = 'in-app'
  else:
    new Notification(title, { body, ... })
    deliveredAs = 'desktop'

  bucket.push(now)
  notificationBuckets.set(key, bucket)
  NotificationRecord.push({ ..., deliveredAs })
  return { delivered: true }
```

**Inwariant (testowany PBT):** dla dowolnej sekwencji wywołań `notify` w oknie 15 min dla tego samego `(process, shift, type)` dostarczona zostanie co najwyżej 1 notyfikacja.

### 5.10. Trigger krytyczny Red Finish (Req 40.4 — recurrence)

```
STATE:  redFinishStreak: Map<"<process>|<shift>", number>

ALGORITHM checkCriticalTrigger(shiftAgg):
  key = shiftAgg.process + '|' + shiftAgg.shift
  if shiftAgg.deltaTPHPct ≤ thresholds.criticalNotifyPct:
    streak = (redFinishStreak.get(key) || 0) + 1
    redFinishStreak.set(key, streak)
    if streak >= 2:   # 2 kolejne cykle (120 s)
      Notification_Manager.notify({ type: 'red-finish', ... })
  else:
    redFinishStreak.set(key, 0)   # reset
```

---

## 6. Endpointy FCLM i wzorzec URL

### 6.1. Baza

- **FCLM_BASE** = `https://fclm-portal.amazon.com` — jedyny dozwolony external host (`@connect fclm-portal.amazon.com`, Req 26.2).
- Wszystkie zapytania używają `GM_xmlhttpRequest` z `withCredentials: true` (Req 2.1).

### 6.2. Endpoint roster

```
GET /employee/employeeRoster
    ?reportFormat=HTML
    &warehouseId={FC}
    &employeeStatusActive=true  &_employeeStatusActive=on
    &employeeTypeAmzn=true      &_employeeTypeAmzn=on
    &employeeTypeTemp=true      &_employeeTypeTemp=on
    &employeeType3Pty=true      &_employeeType3Pty=on
    &Photo=Photo
    &Employee+ID=Employee+ID
    &User+ID=User+ID
    &Employee+Name=Employee+Name
    &Badge+Barcode+ID=Badge+Barcode+ID
    &submit=true
```

**Odpowiedź:** HTML z tabelą `<tr class="employee-roster">`. Parser: `Roster_Parser.parse(html)` (patrz 3.4).

**Heartbeat probe (Req 33.1):** skrócona wersja `/employee/employeeRoster?warehouseId={FC}&limit=1` — zwraca minimalny HTML, służy tylko do sprawdzenia ważności sesji.

### 6.3. Endpoint TPH / functionRollup

**Wzorzec (identyczny jak `buildTPHUrl` w P2R):**

```
GET /reports/functionRollup
    ?reportFormat=HTML
    &warehouseId={FC}
    &processId={processId}
    &maxIntradayDays=1
    &spanType=Intraday
    &startDateIntraday={YYYY/MM/DD}
    &startHourIntraday={H}
    &startMinuteIntraday={M}
    &endDateIntraday={YYYY/MM/DD}
    &endHourIntraday={H}
    &endMinuteIntraday={M}
```

**Parametry zmiennych:**

- `{FC}` — z `CONFIG.FC`.
- `{processId}` — z `PATH_REGISTRY[path].processId`.
- `{YYYY/MM/DD}` i `{H}`, `{M}` — z `Shift_Aggregator.getShiftBounds(date, shift)` (UTC → lokalny FC).

### 6.4. Tabela mapowania ścieżek (Req 32.2)

| Proces | Ścieżka | `functionId` | `processId` | Źródło |
|--------|---------|--------------|-------------|--------|
| AFE | Induct | `4300034944` | `01003051` | P2R `PROCESS_CONFIG.AFE.fclmInductFunction` |
| AFE | Chuting | `4300008648` | `01002969` | P2R `PROCESS_CONFIG.AFE.fclmPackFunction` (przemianowane) |
| AFE | Rebin | `4300034935` | `01003051` | P2R `PROCESS_CONFIG.AFE.fclmRebinFunction` |
| P2R | Pack Multis | `4300018879` | `01002972` | P2R `PROCESS_CONFIG.AFE.fclmPackMultisFunction` |
| P2R | Pick P2R | `4300008655` | `1002991` | P2R `PROCESS_CONFIG.P2R.fclmPackFunction` |
| Pick RF | RF Pick | `4300000184` | `1002991` | **Ten sam endpoint co Pick P2R** — filtrowanie po functionId |

**Uwaga o nomenklaturze:** `PROCESS_CONFIG.AFE.fclmPackFunction` w P2R wskazuje na function ID `4300008648`, ale logicznie w AFE odnosi się to do ścieżki **Chuting** (nie Pack). Rename jest czysto kosmetyczny — URL jest identyczny. Tablica `PATH_REGISTRY` dokumentuje pochodzenie w polu `renamedFrom` (patrz 4.1).

### 6.5. Kluczowa dedukcja: Pick P2R + RF Pick → 1 HTTP request

`Pick P2R` i `RF Pick` mają identyczny `processId=1002991`. URL `/reports/functionRollup?processId=1002991&...` zwraca HTML zawierający tabele dla WIELU functionId naraz. Parser filtruje po `functionId`:

```
# Req 32.4, 32.5
fetchGroup(group = { processId: '1002991', pathsToParse: ['Pick P2R', 'RF Pick'] })
→ 1 × GM_xmlhttpRequest
→ html zawiera <table id="function-4300008655"> i <table id="function-4300000184">
→ parseUPHFromHTML(html, '4300008655', 'Pick P2R')  → records dla Pick P2R
→ parseUPHFromHTML(html, '4300000184', 'RF Pick')   → records dla RF Pick
→ Telemetry.record('dedupSaved', 1)
```

### 6.6. Odpowiedź FCLM — format

- **Content-Type:** `text/html; charset=utf-8`.
- **Struktura:** Sekcje `<table id="function-{functionId}">` zawierające:
  - `<thead>` — nagłówki kolumn (Employee ID, TPH total, 15-min buckets).
  - `<tbody>` — wiersze per operator.
  - `<tfoot>` — wiersz sumaryczny (`tr.empl-all`) z łącznymi wartościami.
- **Wartości liczbowe:** tekst w `td.numeric.size-total.highlighted`, przecinek jako separator dziesiętny (PL locale) — parser stosuje `.replace(',', '.')` przed `parseFloat` (wzorzec z P2R).
- **15-min bins:** dla `spanType=Intraday` FCLM zwraca kolumny per 15-min okno; parser ekstrakuje je do `intradayBins` (opcjonalne — tylko dla sparkline).

### 6.7. Walidacja URL i parametrów

- `functionId` musi być stringiem zaczynającym się od `43` (wzorzec `^43\d{8}$`) — walidacja w `Config_Module.save('pathsOverride')` (Req 32.8).
- `processId` musi być stringiem numerycznym (wzorzec `^\d+$`) — zero-padding wiodące (np. `01003051`) zachowane jako string.
- Pola `startDateIntraday` / `endDateIntraday` — format `YYYY/MM/DD` (z ukośnikami, nie myślnikami!) — enkodowane przez `encodeURIComponent`.

---

## 7. Flow fetchowania (sequence diagrams)

### 7.1. Initial load (po `document-idle`)

```mermaid
sequenceDiagram
    participant UI as UI_Renderer
    participant SES as Session_Manager
    participant FET as Data_Fetcher
    participant FCLM as fclm-portal
    participant RP as Roster_Parser
    participant FP as FCLM_Parser
    participant CALC as TPH_Calculator
    participant AGG as Aggregators

    UI->>UI: bootstrap() — sticky header, placeholder
    UI->>SES: start()
    SES->>FCLM: GET /employee/employeeRoster?limit=1 (probe)
    FCLM-->>SES: 200 OK
    SES-->>UI: state=active, wskaźnik zielony

    UI->>FET: fetchAll(process, todayDate, 'intraday')
    FET->>FET: sprawdź fetchInProgress[key] — jeśli true, stop
    FET->>FET: groupByRequest(paths, timeWindow)
    par Paralelnie (max 4)
        FET->>FCLM: GET /employee/employeeRoster (pełny)
        FET->>FCLM: GET /reports/functionRollup?processId=01003051 (AFE Induct+Rebin, 1 call dla obu)
        FET->>FCLM: GET /reports/functionRollup?processId=01002969 (AFE Chuting)
    end
    FCLM-->>FET: HTML × 3

    FET->>RP: parse(rosterHtml) → roster
    FET->>FP: parse(html01003051, fnInduct) → records Induct
    FET->>FP: parse(html01003051, fnRebin) → records Rebin
    FET->>FP: parse(html01002969, fnChuting) → records Chuting

    FET->>CALC: computePerAssociate(allRecords, shiftBounds, now)
    CALC-->>FET: associateMetrics[]

    FET->>AGG: Shift_Aggregator.aggregate(...)
    FET->>AGG: Path_Aggregator.aggregateByPath(...)
    FET->>AGG: Manager_Aggregator.aggregate(...)
    AGG-->>UI: ViewModel

    UI->>UI: renderView(viewModel)
    UI-->>UI: IntradayRenderer.render(...)
```

### 7.2. Auto-refresh cycle (live Intraday, co 60s)

```mermaid
sequenceDiagram
    participant T as Timer 60s
    participant FET as Data_Fetcher
    participant CACHE as Runtime cache
    participant FCLM as fclm-portal
    participant UI as UI_Renderer
    participant NOT as Notification_Manager

    T->>FET: fetchAll(process, today, 'intraday')
    FET->>CACHE: lookup per path
    alt fresh (< 5 min)
        CACHE-->>FET: cached records
        FET->>UI: ViewModel (no-op jeśli dirty-check się zgadza)
    else stale
        FET->>FCLM: group requests
        FCLM-->>FET: HTML
        FET->>CACHE: store envelope
        FET->>UI: ViewModel
    end

    UI->>NOT: checkCriticalTrigger(shiftAggregate)
    alt deltaPct ≤ -10% przez 2 cykle
        NOT->>NOT: rate-limit check + night mute check
        NOT-->>UI: desktop Notification lub in-app banner
    end
```

### 7.3. Date change

```mermaid
sequenceDiagram
    participant User
    participant HEAD as HeaderRenderer
    participant CFG as Config_Module
    participant FET as Data_Fetcher
    participant UI as UI_Renderer

    User->>HEAD: zmiana daty w DatePicker
    HEAD->>CFG: setDate(newDate)
    HEAD->>HEAD: walidacja (today..today-90)
    alt niedozwolona
        HEAD->>UI: toast "Dane dostępne max 90 dni wstecz"
    else ok
        HEAD->>FET: fetchAll(process, newDate, currentHorizon)
        FET->>UI: ViewModel
        UI-->>UI: re-render aktywny widok
        alt newDate < today
            UI->>UI: zatrzymaj auto-refresh (Req 9.4)
        end
    end
```

### 7.4. Process change

```mermaid
sequenceDiagram
    participant User
    participant HEAD as HeaderRenderer
    participant CFG as Config_Module
    participant FET as Data_Fetcher

    User->>HEAD: klik [P2R] (gdy aktywne AFE)
    HEAD->>CFG: setProcess('P2R')
    HEAD->>FET: invalidateCache('process')
    HEAD->>FET: fetchAll('P2R', currentDate, currentHorizon)
    FET->>FET: groupByRequest → processId 01002972 + 1002991
    Note right of FET: Pick P2R samotnie<br/>(bo RF Pick to osobny proces)
    FET-->>HEAD: ViewModel dla P2R
```

### 7.5. FC switch

```mermaid
sequenceDiagram
    participant User
    participant SWITCH as FC_Switcher
    participant CFG as Config_Module
    participant FET as Data_Fetcher
    participant SES as Session_Manager

    User->>SWITCH: wybór "POZ2"
    SWITCH->>CFG: setFC('POZ2')
    SWITCH->>FET: invalidateCache('fc')  (Req 2.6)
    SWITCH->>SES: rebind heartbeat do nowego FC
    SES->>SES: probe POZ2
    alt 403 Brak uprawnień
        SES-->>SWITCH: oznacz POZ2 jako ⚠
    else 200 OK
        SWITCH->>FET: fetchAll(currentProcess, currentDate, currentHorizon)
    end
```

### 7.6. Monthly batch fetch (progressive render, 4-concurrent cap)

```mermaid
sequenceDiagram
    participant UI as UI_Renderer
    participant FET as Data_Fetcher
    participant FCLM as fclm-portal
    participant ARC as Archive_Manager

    UI->>UI: MonthlyRenderer.render(emptyGrid)
    UI->>UI: showLoading("Ładowanie miesiąca: 0 z 30 dni")
    UI->>FET: fetchForHorizon('monthly', process, selectedDate)

    loop Day by day, 4 parallel
        FET->>FCLM: GET /reports/functionRollup (dzień N, proces)
        FCLM-->>FET: HTML
        FET->>FET: parse + aggregate
        FET->>UI: partial ViewModel (jeden dzień)
        UI->>UI: MonthlyRenderer.updateDay(dayN, cellViewModel)
        UI->>UI: showLoading("Ładowanie miesiąca: X z 30 dni")
        FET->>ARC: upsert(dayN aggregates)    # YTD archive fill
    end

    UI->>UI: showLoading(null)   — ukryj spinner
    UI->>UI: oblicz i wyrenderuj agregaty miesięczne + MoM
```

### 7.7. YTD backfill (ręczne wypełnianie archiwum z 90 dni FCLM)

```mermaid
sequenceDiagram
    participant User
    participant CFG as Config panel
    participant ARC as Archive_Manager
    participant FET as Data_Fetcher
    participant FCLM as fclm-portal

    User->>CFG: klik "Wypełnij archiwum z ostatnich 90 dni"
    CFG->>ARC: backfillFromFCLM(onProgress, onDone)
    ARC->>ARC: zbuduj listę zadań (90 dni × 2 shift × 3 procesy × paths)
    loop Max 4 parallel, respektuje performance budget
        ARC->>FET: fetch(process, date, shift)
        FET->>FCLM: GET functionRollup
        FCLM-->>FET: HTML
        FET->>ARC: aggregate
        ARC->>ARC: upsert per (date, shift, process, path)
        ARC->>CFG: onProgress(done/total)
    end
    ARC->>CFG: onDone(stats)
    CFG->>User: "Zaimportowano X dni, rozmiar Y MB"
```

---

## 8. UI / Layout

### 8.1. Sticky header (zawsze widoczny)

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ Strong Finisz │ FC: KTW3 ▾ │ [AFE]  [P2R]  [Pick RF] │ [Intraday][Dzień][Tydzień][Miesiąc][Rok] │ [📅 2026-04-18] │
│                                                                                                                  │
│                                          [🌙]  [↻ Odśwież]  [📌 Bookmark]  [⭐ Bookmarki]  [💾 JSON]  [⚙]  [🔧]  │
├──────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ ● Sesja aktywna 14:23:05  │  ⚡ Cache hit 82%  │  🔔 Powiadomienia: on  │  📦 Archiwum: 245/365 dni              │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

**Kontekstowy tytuł:** nagłówek `[Strong Finisz]` + poniżej pełny kontekst `Strong Finisz • KTW3 • AFE • Intraday • 2026-04-18` (Req 39.6).

**Przyciski procesu i horyzontu:** styl pill buttons, aktywny wyróżniony solid background w kolorze procesu (AFE: niebieski `#2980b9`, P2R: fioletowy `#8e44ad`, Pick RF: turkusowy `#16a085`), nieaktywne outline. Focus outline `2px solid var(--sf-focus-outline)`.

### 8.2. Zawartość per horyzont

#### 8.2.1. Intraday (Req 9, 14, 18, 22)

```
┌─ Zmiana dzienna (w toku, 73% zakończone) ───────────────────┬─ Zmiana nocna (nie rozpoczęta) ───────────────────┐
│ Aktywni: 42  │  GREEN: 18  │  YELLOW: 15  │  RED: 9         │                                                   │
│                                                             │ Zmiana rozpocznie się o 19:15                     │
│ ┌─ Sparkline TPH (15-min/5-min) ────────────────────────┐   │                                                   │
│ │                               ╱╲                      │   │                                                   │
│ │                         ╱╲  ╱╱  ╲                     │   │                                                   │
│ │  ╱╲  ╱╲╱╲        ╱╲ ╱╱  ╱╲╱       ╲                   │   │                                                   │
│ │ ╱  ╲╱    ╲╲  ╱╲ ╱  ╲╱                                 │   │                                                   │
│ │     Ostatnie 15 min: 142  avg zmiana: 128  trend ↑    │   │                                                   │
│ └───────────────────────────────────────────────────────┘   │                                                   │
│                                                             │                                                   │
│ ┌─ Top 5 Strong Finishers ───┐  ┌─ Bottom 5 Fading ─────┐   │                                                   │
│ │ 1. Anna K.   +38%   180/130│  │ 1. Marek P.  -28%  70/97│ │                                                   │
│ │ 2. Jakub W.  +24%   155/125│  │ 2. Ewa S.    -22%  82/105│ │                                                   │
│ │ …                          │  │ …                      │   │                                                   │
│ └────────────────────────────┘  └────────────────────────┘   │                                                   │
│                                                              │                                                   │
│ ┌─ Lista operatorów ─────────────────────────────────────┐   │                                                   │
│ │ Login ▾ │ Imię    │ Manager │ Ścieżka │ TPH15m │ TPHshift │ ΔTPH │ ΔTPH% │ Status │                           │
│ │ annak   │ Anna K. │ jkowalsk│ Chuting │  180   │   130   │ +50  │ +38%  │ 🟢 GREEN│                           │
│ │ …       │ …       │ …       │ …       │ …      │ …       │ …    │ …     │ …      │                           │
│ └────────┴─────────┴─────────┴─────────┴────────┴─────────┴──────┴───────┴────────┘                           │
│                                                                                                                  │
│ ▼ Podział per ścieżka (drilldown)     [expand/collapse]                                                          │
│ ┌─ Induct ──┬─ Chuting ──┬─ Rebin ──┐                                                                            │
│ │ TPH15m:125│ TPH15m:145 │ TPH15m:88│                                                                            │
│ │ TPHshift:│ TPHshift:  │ TPHshift:│                                                                            │
│ │  112     │  132       │  84      │                                                                            │
│ │ 🟢 +12%  │ 🟢 +10%    │ 🟡 +5%   │                                                                            │
│ └──────────┴────────────┴──────────┘                                                                            │
│                                                                                                                  │
│ ▼ Zbyt krótki staż na zmianie (N/A) — 4 osoby     [expand]                                                       │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

#### 8.2.2. Daily (Req 10, 15, 17)

```
┌─ 2026-04-18 — AFE ─────────────────────────────────────────────────────────────────┐
│                                                                                     │
│  ┌─ Zmiana dzienna ────────────────┐    ┌─ Zmiana nocna ──────────────────┐         │
│  │ Status:    🟢 Strong Finish     │    │ Status:    🔴 Fading             │         │
│  │ TPH15m:    145 ▲                │    │ TPH15m:     82 ▼                 │         │
│  │ TPHshift:  130                  │    │ TPHshift:  104                   │         │
│  │ Δ TPH:     +15  (+11,5%)        │    │ Δ TPH:     −22  (−21,2%)         │         │
│  │ Operatorzy: 42 (4 z <15 min)    │    │ Operatorzy: 38                   │         │
│  │ Jednostki:  6234                │    │ Jednostki:  4892                 │         │
│  │ Plan TPH:   120 — 108% ✓        │    │ Plan TPH:   120 — 87% ⚠          │         │
│  └─────────────────────────────────┘    └──────────────────────────────────┘         │
│                                                                                     │
│  ── Porównanie (Day − Night) ──  Day +11,5%  |  Night −21,2%  |  Różnica: +32,7 pp ▲│
│                                                                                     │
│  ▼ Podział per ścieżka (drilldown)                                                  │
│  [per-shift × per-path cards…]                                                      │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

#### 8.2.3. Weekly (Req 11, 16)

```
┌─ Tydzień 2026-W16 (12..18.04) — AFE ─────  WoW ΔTPH%: +3,2 pp 🟢  ────────────────┐
│          │ Day shift          │ Night shift        │ Suma dnia                    │
│ Pn 12.04 │ 🟢 +8% (130→141)   │ 🟡 +2% (125→128)   │ 🟢 +5%                        │
│ Wt 13.04 │ 🟡 +3%             │ 🔴 −7%             │ 🟡 −2%                        │
│ Śr 14.04 │ 🟢 +12%            │ 🟢 +9%             │ 🟢 +11%                       │
│ Cz 15.04 │ 🔴 −8% ⚠           │ 🔴 −11% ⚠          │ 🔴 −10%                       │
│ Pt 16.04 │ 🟢 +15%            │ 🟡 +4%             │ 🟢 +10%                       │
│ So 17.04 │ 🟢 +6%             │ 🟡 +1%             │ 🟡 +4%                        │
│ Nd 18.04 │ 🟢 +11%            │ 🔴 −21%            │ 🟡 −5%                        │
│ Suma tyg │ 🟢 +7%             │ 🟡 −3%             │ 🟡 +2%                        │
└──────────────────────────────────────────────────────────────────────────────────────┘
# Flaga ⚠ = anomalia negatywna z-score ≤ −2
# Kliknięcie komórki dnia → Daily drilldown
```

#### 8.2.4. Monthly (Req 12, 16)

Grid kalendarzowy 6 × 7 (tydzień × dni), każdy dzień = dwa prostokąty (górny = day, dolny = night), kolorowane statusem + ikona flagi.

```
┌─ Kwiecień 2026 — AFE ── MoM: +2,1 pp 🟢 ── GREEN: 42%, YELLOW: 38%, RED: 20% ──────┐
│   Pn   │   Wt   │   Śr   │   Cz   │   Pt   │   So   │   Nd   │                     │
│  ┌──┐   ┌──┐   ┌──┐   ┌──┐    ┌──┐  ┌──┐   ┌──┐                                   │
│  │🟢│   │🟡│   │🟢│   │🔴⚠│  │🟢│  │🟢│   │🟢│                                   │
│  │🟡│   │🔴│   │🟢│   │🔴⚠│  │🟡│  │🟡│   │🔴│                                   │
│  │  │   │  │   │  │   │    │  │  │  │ │   │ │                                     │
│   12     13     14     15      16    17     18                                      │
│  …                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

#### 8.2.5. YTD (Req 41)

Grid 12 miesięcy (wiersze) × 31 dni (kolumny) × 2 pasy (day/night). Każda komórka:
- kolor = status
- ikona 📦 = z archiwum lokalnego (spoza 90 dni FCLM)
- `⋯` = brak archiwum
- flaga ⚠/⭐ = anomaly.

```
┌─ YTD 2026 — AFE ── YTD avg Δ: +2,8% ── YoY Δ: +1,1 pp ────────────────────────────┐
│       01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 ... 31                 │
│ Sty  📦🟢📦🟢📦🟡📦🟢📦🔴📦🟢📦🟢📦🟢📦🟢📦🟢📦🟢📦🟡📦🟢📦🟢📦🟡📦🟢📦🟢📦🟢...📦🟢                    │
│      📦🟡📦🟢📦🟢📦🔴📦🟡📦🟢📦🟢📦🟢...                                              │
│ Lut  📦🟢📦🟡📦🟢📦🟢...                                                              │
│ ...                                                                                │
│ Kwi  🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢⚠🟢⚠🟢🟢⋯⋯⋯...⋯⋯   # ostatnie dni = live FCLM (90-dni okno)│
└─────────────────────────────────────────────────────────────────────────────────────┘
```

Kliknięcie: data ≤ 90 dni → Daily (live). Data > 90 dni → modal "Widok z archiwum — dane per osoba niedostępne".

### 8.3. Manager Scorecard tab (Req 13)

Taby `[Przegląd]` `[Manager Scorecard]` poniżej Intraday Top/Bottom. Tabela:

```
┌─ Manager Scorecard ── AFE ── 2026-04-18 ── Zmiana dzienna ──────────────────────────┐
│ Manager   │ Imię       │ N │ N/A │ Σ jedn │ TPH15m │ TPHshift│ ΔTPH│ ΔTPH%│ Status  │
│ jkowalsk  │ Jan K.     │ 15│  1  │ 2341   │  185   │  140    │ +45 │ +32% │ 🟢      │
│ mnowak    │ Maria N.   │ 12│  0  │ 1823   │  155   │  130    │ +25 │ +19% │ 🟢      │
│ …         │ …          │ … │ …   │ …      │ …      │ …       │ …   │ …    │ …       │
│ (brak mgr)│ —          │  3│  0  │ 182    │   68   │   72    │ −4  │ −6%  │ 🔴      │
└──────────────────────────────────────────────────────────────────────────────────────┘
# Kliknięcie wiersza → drilldown: lista operatorów managera z indywidualnymi ΔTPH
```

### 8.4. Debug panel modal (Req 34, 36)

Otwarty przez `Ctrl+Shift+D` lub ikonę `🔧`. Zakładki: `Ścieżki`, `Surowe odpowiedzi`, `Cache`, `Telemetry`, `Historia powiadomień`, `Reset`.

### 8.5. A-vs-B split screen (Req 37)

Przełączane przyciskiem `⚖ Porównaj`. Lewa kolumna = aktualny widok (A), prawa = bookmark/offset (B). Pod każdą kolumną wiersz `Δ A−B` z kolorami: GREEN=A>B, RED=A<B, YELLOW=±1pp.

### 8.6. Banner states (Req 2, 5, 26)

- `🔴 Sesja FCLM wygasła — zaloguj się ponownie w FCLM Portal [Otwórz]` (Req 2.3)
- `🟠 FCLM tymczasowo niedostępny — spróbuję ponownie za 60 sekund` (Req 2.4)
- `🔵 Dashboard przechowuje dane wyłącznie lokalnie w Twojej przeglądarce. [Rozumiem]` (Req 26.7) — jednorazowy, zapisuje się w LS po potwierdzeniu.

### 8.7. Kolory i typografia (reguła "no gray", Req 24)

```css
:root {
  --sf-fg: #000;
  --sf-bg: #ffffff;
  --sf-bg-panel: #f5f5f5;
  --sf-border: #d0d0d0;
  --sf-focus-outline: #2980b9;
  --sf-green: #27ae60;
  --sf-yellow: #f39c12;
  --sf-red: #e74c3c;
  --sf-process-afe: #2980b9;
  --sf-process-p2r: #8e44ad;
  --sf-process-pickrf: #16a085;
}
body.sf-dark {
  --sf-fg: #ffffff;
  --sf-bg: #1a1a1a;
  --sf-bg-panel: #262626;
  --sf-border: #3a3a3a;
  --sf-focus-outline: #f39c12;
  /* kolory statusu i procesów — takie same (są wystarczająco kontrastowe) */
}

.sf-label { color: var(--sf-fg); font-weight: 600; }
.sf-value { color: var(--sf-fg); font-weight: 700; font-variant-numeric: tabular-nums; }
.sf-value-strong { font-weight: 800; font-size: 1.1em; }
.sf-cell-green  { background: var(--sf-green);  color: #fff; font-weight: 700; }
.sf-cell-yellow { background: var(--sf-yellow); color: #000; font-weight: 700; }
.sf-cell-red    { background: var(--sf-red);    color: #fff; font-weight: 700; }
.sf-cell-na     { background: var(--sf-bg-panel); color: var(--sf-fg); font-weight: 600; }
```

**Nigdy nie używamy** `#888`, `#999`, `#aaa` ani półprzezroczystych czerni (`rgba(0,0,0,0.5)` jako tekst) — wszystkie etykiety mają pełen kontrast (Req 24.1–24.4, zgodnie z `.kiro/steering/style.md`).

### 8.8. Responsywność (Req 25)

- `min-width: 1280px` — pełny layout (Top/Bottom obok tabeli).
- `> 1920px` — siatka 2-kolumnowa (Top/Bottom po lewej, tabela + drilldown po prawej).
- `< 1280px` — single-column fallback, tabela scroll horizontal (`overflow-x: auto`).
- Sticky header zawsze (`position: sticky; top: 0; z-index: 1000`).

---

## 9. Obsługa błędów i stanów (Error Handling)

### 9.1. Matryca stanów

| Stan | Źródło | Reakcja UI | Retry? | Wymagania |
|------|--------|------------|--------|-----------|
| **Brak sesji** (brak cookies FCLM) | bootstrap | 🔴 banner "Zaloguj się do FCLM" + link | nie | 1.5 |
| **401 / 403** | `Data_Fetcher` onload status | 🔴 banner "Sesja wygasła" + otwórz FCLM | nie | 2.3, 33.2 |
| **5xx** | `Data_Fetcher` | 🟠 banner po 3 retry'ach; retry co 60s | 3× backoff 1/2/4s | 2.4 |
| **Sieć (`onerror`)** | GM_xmlhttpRequest | 🟠 banner "Brak sieci" | 3× backoff | 2.4 |
| **Timeout > 30s** | `Data_Fetcher` | ⚠ w komórce danego dnia "Kliknij ponownie" | manualnie | 35.7 |
| **Pusta odpowiedź** (0 rekordów) | parser | komunikat "Brak danych procesu X dla Y" + przycisk `← Poprzedni dzień` | nie | 3.6, 5.6, 20 |
| **Częściowe dane** (niektóre ścieżki puste) | `Path_Aggregator` | kafla/wiersz ścieżki z etykietą "Brak danych" | nie | 3.7 |
| **Dziś, zmiana nie rozpoczęta** | `Shift_Aggregator` | karta z tekstem "Zmiana <s> rozpocznie się o <h>" | nie | 20.3 |
| **Zmiana <15 min od startu** | `TPH_Calculator` | wszystkie statusy `N/A` + tooltip | nie | 21.1 |
| **Zmiana 15–30 min** | `TPH_Calculator` | Delta liczony + flaga "wczesna zmiana" żółte tło | nie | 21.2 |
| **Operator <15 min pracy** | `TPH_Calculator` | `deltaPct=null`, status `N/A`, sekcja "Zbyt krótki staż" | nie | 22 |
| **Brak managera w rosterze** | `Manager_Aggregator` | grupa `(brak managera)` na końcu Scorecard | nie | 13.7 |
| **Sparkline <2 punkty** | `TPH_Calculator` | "Za mało danych na trend" | nie | 18.4 |
| **Cache corrupt** (JSON parse fail) | `storageGet` | `console.warn` + usuń wpis + kontynuuj | nie | 27.2, 27.4 |
| **Brakujące/null wymagane pole** | `FCLM_Parser` | log warn + skip wiersza, kontynuuj parsowanie | nie | 28.4 |
| **Unknown field w FCLM** | `FCLM_Parser` | ignore (forward compat) | nie | 28.3 |
| **Invalid override path config** | `Config_Module.save` | modal walidacyjny "functionId musi pasować ^43\\d{8}$" | — | 32.8 |
| **FC 403 na heartbeat** | `Session_Manager` | oznacz FC jako `⚠ Brak uprawnień` | nie | 39.5 |
| **`σ == 0`** w anomaly | `Anomaly_Classifier` | flaga `N/A — brak wariancji` z tooltipem | nie | 42.11 |
| **`N < 14` dni** w anomaly | `Anomaly_Classifier` | flaga `N/A — za mało danych` | nie | 42.2 |
| **Missing archive entry** (YTD > 90 dni) | `YTDRenderer` | komórka `⋯ Brak archiwum` neutralna | nie | 41.7 |
| **Archive schema mismatch** | `Archive_Manager.load` | migracja lub czyszczenie z komunikatem | — | 41.10 |
| **Eksport JSON > 5 MB** | `Export_Manager` | modal potwierdzenia | — | 19.5 |
| **Monthly total response > 50 MB** | `Data_Fetcher` | modal potwierdzenia | — | 35.5 |
| **Desktop notif denied** | `Notification_Manager` | info "Odblokuj w ustawieniach", nie pytaj ponownie | nie | 40.3 |
| **Overlap shift config** | `Config_Module.save` | "Granice day/night nie mogą się nakładać" | — | 6.5 |
| **Invalid threshold** (green ≤ red) | `Config_Module.save` | "Próg GREEN musi być większy niż RED" | — | 8.6 |
| **Invalid FC code** (regex fail) | `FC_Switcher.addFC` | "Kod FC: 3–4 znaki alfa-num" | — | 39.4 |

### 9.2. Globalny error boundary

Wszystkie wywołania parserów i agregatorów owijamy `try/catch` — błąd loguje się do `console.error` + `Telemetry.record('parseError', ...)` i moduł zwraca wartość fallback (pusty array, `null`, domyślny obiekt). To uniemożliwia crash całego skryptu przez jeden zepsuty rekord (Req 28.4 w praktyce).

### 9.3. Graceful degradation

- Jeśli `Notification API` nie istnieje (stara przeglądarka / blok) → notyfikacje tylko in-app.
- Jeśli `GM_setValue` rzuca `QuotaExceededError` → czyścimy najstarsze wpisy cache TPH, próbujemy ponownie; jeśli nadal fail → in-memory only + baner "Niewystarczająca pamięć lokalna".
- Jeśli heartbeat nie może się połączyć (onerror bez statusu) — pozostajemy na `state='active'` z wskaźnikiem `● Sesja (sprawdzam)...` żółtym zamiast natychmiast pokazywać "Wygasła" (unikamy fałszywych alarmów offline).

---

## 10. Strategia cachowania i Local_Storage

### 10.1. Warstwy cache

1. **Runtime memory** (`Data_Fetcher.runtimeCache: Map`) — najszybsze, ginie przy reload strony. Używane do dedupu w tym samym cyklu fetchowania.
2. **Local_Storage via `GM_setValue`** — persistence między sesjami przeglądarki, per FC/process/path/date.
3. **Yearly_Archive** (`ArchiveBlob`) — długoterminowe agregaty (365 dni), oddzielne od cache runtime.

### 10.2. TTL i polityka odświeżania

| Warstwa | Klucz | TTL | Polityka |
|---------|-------|-----|----------|
| Runtime TPH | `"${fc}|${process}|${path}|${date}|${horizon}"` | 5 min | LRU, max 200 wpisów |
| LS TPH | `STRONG_FINISH_TPH_<FC>_<PROCESS>_<PATH>_<DATE>` | 5 min | `expiresAt` w envelope |
| LS Roster | `STRONG_FINISH_ROSTER_<FC>` | 1 h | `expiresAt` w envelope |
| LS Archive | `STRONG_FINISH_ARCHIVE_<FC>` | 365 dni FIFO | eviction po dacie |
| LS Bookmarks | `STRONG_FINISH_BOOKMARKS` | — | max 50, LIFO |
| LS Notifications | `STRONG_FINISH_NOTIFICATIONS` | — | max 50 FIFO |

### 10.3. Startup cleanup (Req 26.4)

Przy bootstrap:

```
function storageClearExpired() {
  const now = Date.now()
  const twentyFourHours = 24 * 60 * 60 * 1000
  // Iteracja po kluczach — w Tampermonkey GM_listValues() (lub snapshot z pomocniczego indexu)
  for (const key of GM_listValues()) {
    if (!key.startsWith('STRONG_FINISH_')) continue
    // NIE czyścimy archiwum, bookmarków, konfiguracji, notyfikacji
    if (key.startsWith('STRONG_FINISH_ARCHIVE_')) continue
    if (key === 'STRONG_FINISH_BOOKMARKS') continue
    if (key === 'STRONG_FINISH_NOTIFICATIONS') continue
    if (key === 'STRONG_FINISH_FC_LIST' || key === 'STRONG_FINISH_FC_CURRENT') continue
    if (key.startsWith('STRONG_FINISH_SHIFTS_')) continue
    if (key.startsWith('STRONG_FINISH_PATHS_')) continue
    if (key === 'STRONG_FINISH_THRESHOLDS') continue
    if (key === 'STRONG_FINISH_DARKMODE') continue
    if (key.startsWith('STRONG_FINISH_PROCESS_') || key.startsWith('STRONG_FINISH_HORIZON_')) continue
    if (key.startsWith('STRONG_FINISH_DRILLDOWN_')) continue
    if (key.startsWith('STRONG_FINISH_PLAN_TPH_')) continue
    if (key === 'STRONG_FINISH_NOTIFY_PERMISSION') continue
    // Dla reszty (cache TPH/roster) — usuń jeśli starsze niż 24h
    const envelope = storageGet(key)
    if (!envelope || !envelope.fetchedAt) { GM_deleteValue(key); continue }
    if (now - Date.parse(envelope.fetchedAt) > twentyFourHours) {
      GM_deleteValue(key)
    }
  }
}
```

### 10.4. Schema versioning

- `CacheEnvelope.schemaVersion` — każdy envelope cache.
- `ArchiveBlob.schemaVersion` — archiwum (Req 41.10).
- Przy odczycie, jeśli wersja schema się nie zgadza:
  - Cache TPH/roster: po prostu `GM_deleteValue` + refetch (nie ma znaczenia utrata cache).
  - Archive: próba migracji (funkcja `migrate(blob, fromV, toV)`); jeśli nieobsługiwana kombinacja → czyszczenie z bannerem "Archiwum zostało zresetowane z powodu niekompatybilnej wersji. Wypełnij ponownie z ostatnich 90 dni."

### 10.5. Round-trip property (Req 27.3, 41.11)

Wszystkie obiekty cache i archive muszą spełniać: `JSON.parse(JSON.stringify(obj))` ≡ `obj`. W praktyce oznacza to:

- Brak referencji cyklicznych (gwarantowane przez konstrukcję — wszystkie struktury są drzewiaste).
- Brak `undefined` wartości na kluczach (przed `stringify` filtrowane — `undefined` stałby się `null` lub zniknąłby).
- Brak `Date` objects — wszystkie timestamps to stringi ISO-8601.
- Brak `Map` / `Set` — konwertowane do `Object` / `Array` przed zapisem.
- Brak `NaN` / `Infinity` — zastępowane `null` (bo `JSON.stringify(NaN)` daje `"null"`).

Testowane PBT (rozdział 12).

---

## 11. Privacy-by-design

### 11.1. Zasady (reużywane z `projekt p2r/P2R-Privacy-Policy-Assessment.md`)

1. **Zero external endpoints.** Tampermonkey manifest deklaruje wyłącznie `@connect fclm-portal.amazon.com` (Req 26.2). Skrypt NIE ma uprawnień sieciowych do żadnej innej domeny.
2. **Dane wyłącznie lokalnie.** `GM_setValue` + runtime memory, brak fetch/XHR do jakiegokolwiek hostowanego storage (żadne Firebase, AWS, Google Analytics).
3. **Minimalizacja danych.** Roster pokazuje **imię + inicjał nazwiska** (np. `Anna K.`), nie pełne nazwisko. Employee ID używany tylko wewnętrznie (mapowanie → login).
4. **Krótka retencja cache runtime.** 24h dla cache TPH/roster — po tym automatyczne czyszczenie przy bootstrap (Req 26.4).
5. **Agregaty-only w Yearly_Archive.** Long-term (365 dni) trzyma wyłącznie zagregowane metryki per `(date, shift, process, path)` — BEZ danych per osoba (Req 41.13). Żaden login nie zostaje w archiwum po >5 min okna cache TPH.
6. **User control.** Panel konfiguracji udostępnia:
   - `Wyczyść wszystkie dane lokalne` (Req 26.5) — usuwa wszystkie klucze `STRONG_FINISH_*`.
   - `Wyczyść archiwum` (Req 41.9) — tylko archive.
   - `Eksport archiwum` (Req 41.9) — JSON download, kontrolowany przez użytkownika.
7. **Jednorazowy info-banner pierwszego uruchomienia** (Req 26.7): "Dashboard przechowuje dane wyłącznie lokalnie w Twojej przeglądarce. Brak wysyłki do zewnętrznych serwisów. [Rozumiem]".

### 11.2. Eksport — kontrola użytkownika

`Export_Manager.exportViewSnapshot({ anonymize })` (Req 19):

- **Default off** dla anonimizacji — użytkownik musi jawnie zaznaczyć checkbox `Anonimizuj`.
- **Tryb anonimowy:** `login → "USER_" + SHA-like hash(login)`, `name → "Osoba " + index`. Hash to prosta funkcja deterministyczna (np. DJB2) — wystarczy do rozróżnienia osób w eksporcie bez ujawniania tożsamości.
- **Pobieranie wyłącznie przez Blob/anchor** (Req 19.3) — żadnego POST do serwera.
- **Walidacja rozmiaru > 5 MB** (Req 19.5) — modal potwierdzający.

### 11.3. README (poza spec, ale referencyjnie)

Plik `Strong Finisz/README.md` (artefakt implementacyjny, nie część tego dokumentu) **MUSI** odwoływać się do `projekt p2r/P2R-Privacy-Policy-Assessment.md` z wyraźnym paragrafem:

> "Strong Finisz stosuje tę samą politykę prywatności co projekt P2R (session-based, zero external endpoints, local storage only, 24h cache retention, aggregates-only long-term archive). Dodatkowo: per osoba dane znikają po 5 min (TTL cache TPH) i są ZAWSZE zastępowane agregatami przed zapisem do rocznego archiwum."

(Req 26.6 — dokumentacja zgodności.)

---


## 12. Plan testów Property-Based (PBT)

### 12.1. Strategia ogólna

Strong Finisz używa **property-based testing** zamiast osobnych unit-testów per przypadek. Invariants z wymagań (Req 27, 28, 29, 30, 31, 40, 41, 42) mapują się 1:1 na properties testowane automatycznie na setkach losowych wejść.

**Harness:** standalone Node.js 20+ z biblioteką [`fast-check`](https://fast-check.dev/) (MIT, popularna, stabilna). Tampermonkey `GM_*` API jest stubowane przez `testHarness/gm-mock.js` (in-memory `Map` + deterministyczny clock). Parsery FCLM/Roster korzystają z `jsdom` dla `DOMParser`.

**Lokalizacja plików testowych:**

```
Strong Finisz/
├── strong-finisz.user.js          # production userscript
├── README.md                      # privacy + install
└── tests/
    ├── pbt.config.js              # fast-check defaults (numRuns: 500, seed, shrinking)
    ├── harness/
    │   ├── gm-mock.js             # GM_getValue/setValue/deleteValue/listValues in-memory
    │   ├── dom-mock.js            # jsdom + DOMParser + document
    │   ├── fclm-fixtures.js       # przykładowe HTML-e functionRollup i employeeRoster
    │   └── arbitraries.js         # fast-check generatory (FclmRecord, ShiftAggregate, ArchiveEntry…)
    ├── roundtrip.pbt.test.js      # Req 27, 41 round-trip
    ├── parser.pbt.test.js         # Req 28 order-independence, forward-compat
    ├── aggregation.pbt.test.js    # Req 29, 31 sum invariants
    ├── fetch-idempotence.pbt.test.js  # Req 30
    ├── zscore.pbt.test.js         # Req 42
    ├── rate-limit.pbt.test.js     # Req 40
    ├── shift-assignment.pbt.test.js   # Req 23 gray zone determinism
    └── run-all.sh                 # node --test tests/*.pbt.test.js
```

Skrypt produkcyjny i testy dzielą **dokładnie tę samą logikę** — moduły (`TPH_Calculator`, `Path_Aggregator` itd.) eksportowane są do testów przez warunkowy `if (typeof module !== 'undefined') module.exports = { ... }` na końcu userscript (pattern z projektu P2R).

### 12.2. Properties i sygnatury testów

#### P1 — Cache round-trip (Req 27.3)

```js
import fc from 'fast-check'
import { CacheEnvelope } from '../strong-finisz.user.js'  // via module.exports
import { FclmRecordArb, ArchiveEntryArb, CacheEnvelopeArb } from './harness/arbitraries.js'

test('cache envelope survives JSON round-trip', () => {
  fc.assert(
    fc.property(CacheEnvelopeArb, (envelope) => {
      const roundTrip = JSON.parse(JSON.stringify(envelope))
      return deepEqual(roundTrip, envelope)
    }),
    { numRuns: 500 }
  )
})
```

Arbitraries `CacheEnvelopeArb` generuje losowe envelope z sanitized payload (bez `undefined`, `NaN`, `Infinity`, `Date`, `Map`, `Set`) zgodnie z regułami z sekcji 10.5.

#### P2 — Archive round-trip (Req 41.11)

```js
test('ArchiveEntry survives JSON round-trip through upsert', () => {
  fc.assert(
    fc.property(ArchiveEntryArb, (entry) => {
      Archive_Manager._reset()
      Archive_Manager.upsert(entry)
      const readBack = Archive_Manager.read(entry.date, entry.shift, entry.process, entry.path)
      return deepEqual(readBack, entry)
    })
  )
})
```

#### P3 — Archive upsert idempotence (Req 41.4)

```js
test('archive upsert is idempotent', () => {
  fc.assert(
    fc.property(ArchiveEntryArb, (entry) => {
      Archive_Manager._reset()
      Archive_Manager.upsert(entry)
      const snap1 = Archive_Manager.snapshot()
      Archive_Manager.upsert(entry)
      Archive_Manager.upsert(entry)
      const snap2 = Archive_Manager.snapshot()
      return deepEqual(snap1, snap2)
    })
  )
})
```

#### P4 — Parser order-independence (Req 28.2)

```js
test('FCLM_Parser produces same records regardless of row order', () => {
  fc.assert(
    fc.property(fc.array(FclmRowArb, { maxLength: 50 }), (rows) => {
      const htmlA = renderFclmHtml(rows)
      const htmlB = renderFclmHtml(fc.sample(fc.shuffle(rows), 1)[0])
      const recsA = FCLM_Parser.parse(htmlA, '4300034944', 'test').sort(byLogin)
      const recsB = FCLM_Parser.parse(htmlB, '4300034944', 'test').sort(byLogin)
      return deepEqual(recsA, recsB)
    })
  )
})
```

#### P5 — Parser forward-compatibility (Req 28.3)

```js
test('FCLM_Parser ignores unknown columns without crashing', () => {
  fc.assert(
    fc.property(FclmRowArb, fc.dictionary(fc.string(), fc.anything()), (row, unknownFields) => {
      const html = renderFclmHtmlWithUnknownFields([row], unknownFields)
      const parsed = FCLM_Parser.parse(html, row.functionId, 'test')
      return parsed.length === 1 && parsed[0].login === row.login && parsed[0].units === row.units
    })
  )
})
```

#### P6 — Aggregation invariant: Σ(intraday) = Σ(daily) (Req 29.1)

```js
test('sum of per-associate units equals sum of per-shift aggregates', () => {
  fc.assert(
    fc.property(FclmRecordBatchArb, (records) => {
      const shiftBounds = getShiftBounds(records[0].date, records[0].shift, SHIFT_CONFIG)
      const intradayAgg = TPH_Calculator.computePerAssociate(records, shiftBounds, shiftBounds.endUTC)
      const intradaySum = sum(intradayAgg.map(a => a.unitsTotal))
      const dailyAgg = Shift_Aggregator.aggregate(records, records[0].date, records[0].shift, records[0].process, records[0].path)
      return intradaySum === dailyAgg.unitsTotal
    })
  )
})
```

#### P7 — Σ(daily) across week = Σ(weekly) (Req 29.2)

Analogicznie, sprawdza że suma 14 komórek Weekly = suma 7 Daily dla tego tygodnia.

#### P8 — Path drilldown sum = process total (Req 31.8)

```js
test('sum of path units equals process total', () => {
  fc.assert(
    fc.property(MultiPathRecordsArb, (recordsByPath) => {
      const pathMetrics = Object.keys(recordsByPath).map(pathName => 
        computePathMetrics(recordsByPath[pathName], pathName))
      const processAgg = Path_Aggregator.aggregateProcess(pathMetrics)
      const pathSum15m = sum(pathMetrics.map(p => p.TPH15m * 0.25))
      const processSum15m = processAgg.TPH15m * 0.25
      return approxEqual(pathSum15m, processSum15m, 1e-9)
    })
  )
})
```

#### P9 — Fetch idempotence (Req 30.3)

```js
test('repeated fetch with same args returns same results without additional HTTP calls', async () => {
  await fc.assert(
    fc.asyncProperty(FetchArgsArb, async (args) => {
      Data_Fetcher._resetNetworkStats()
      const r1 = await fetchPromise(args)
      const r2 = await fetchPromise(args)
      const r3 = await fetchPromise(args)
      return deepEqual(r1, r2) && deepEqual(r2, r3) && Data_Fetcher.getNetworkCallCount() === 1
    })
  )
})
```

#### P10 — Z-score math (Req 42.10)

```js
test('z-score satisfies x = μ + k·σ ⟹ z == k', () => {
  fc.assert(
    fc.property(
      fc.float({ min: -5, max: 5 }),         // k
      fc.float({ min: 0.01, max: 50 }),       // sigma > 0
      fc.float({ min: -100, max: 100 }),      // mu
      (k, sigma, mu) => {
        const x = mu + k * sigma
        const window = generateWindowWith(mu, sigma, 28)
        const result = Anomaly_Classifier.classify(x, window, 2.0)
        return approxEqual(result.zScore, k, 1e-6)
      }
    )
  )
})

test('z-score flag correct at threshold boundary', () => {
  fc.assert(
    fc.property(
      fc.float({ min: -5, max: 5 }),
      fc.float({ min: 1.0, max: 3.0 }),
      (k, threshold) => {
        const mu = 0, sigma = 1
        const x = mu + k * sigma
        const window = generateWindowWith(mu, sigma, 28)
        const result = Anomaly_Classifier.classify(x, window, threshold)
        const expectedFlag = k <= -threshold ? 'negative' : (k >= threshold ? 'positive' : null)
        return result.flag === expectedFlag
      }
    )
  )
})
```

#### P11 — Notification rate-limit (Req 40.6)

```js
test('at most 1 notification per (process, shift, type) in 15-min window', () => {
  fc.assert(
    fc.property(
      fc.array(NotifyTriggerArb, { maxLength: 100 }),   // sekwencja trigger-ów
      (triggers) => {
        Notification_Manager._reset()
        let clock = 0
        const delivered = []
        for (const t of triggers) {
          setMockClock(clock)
          const res = Notification_Manager.notify(t)
          if (res.delivered) delivered.push({ ...t, ts: clock })
          clock += t.deltaMs
        }
        // Sprawdzenie: dla każdej pary dostarczonych notyfikacji o tym samym kluczu (process, shift, type),
        // różnica ts musi wynosić >= 15 min
        const grouped = groupBy(delivered, n => `${n.process}|${n.shift}|${n.type}`)
        for (const key in grouped) {
          const sorted = grouped[key].sort((a, b) => a.ts - b.ts)
          for (let i = 1; i < sorted.length; i++) {
            if (sorted[i].ts - sorted[i-1].ts < 15*60*1000) return false
          }
        }
        return true
      }
    )
  )
})
```

#### P12 — Shift assignment determinism (Req 23)

```js
test('assignShift is deterministic and same-minute-same-shift', () => {
  fc.assert(
    fc.property(TimestampArb, (ts) => {
      const a = Shift_Aggregator.assignShift(ts, SHIFT_CONFIG)
      const b = Shift_Aggregator.assignShift(ts, SHIFT_CONFIG)
      return deepEqual(a, b)
    })
  )
})

test('night shift timestamp before midnight and after midnight end in same shift', () => {
  fc.assert(
    fc.property(fc.date({ min: '2026-01-01', max: '2026-12-31' }), (baseDate) => {
      const before = new Date(baseDate); before.setHours(23, 30, 0, 0)
      const after  = new Date(baseDate); after.setHours(24+1, 30, 0, 0)   // next day 01:30
      const a1 = Shift_Aggregator.assignShift(before.toISOString(), SHIFT_CONFIG)
      const a2 = Shift_Aggregator.assignShift(after.toISOString(), SHIFT_CONFIG)
      return a1.shift === 'night' && a2.shift === 'night' && a1.date === a2.date
    })
  )
})
```

#### P13 — FIFO eviction at 365-day cap (Req 41.3)

```js
test('archive FIFO eviction keeps exactly 365 most recent distinct dates', () => {
  fc.assert(
    fc.property(fc.array(ArchiveEntryArb, { minLength: 400, maxLength: 500 }), (entries) => {
      Archive_Manager._reset()
      for (const e of entries) Archive_Manager.upsert(e)
      const stats = Archive_Manager.getStats()
      const distinctDates = new Set(Archive_Manager.snapshot().entries.map(e => e.date))
      return distinctDates.size <= 365
    })
  )
})
```

#### P14 — Parser rejection of null required fields (Req 28.4)

```js
test('parser skips rows with null required fields but continues parsing', () => {
  fc.assert(
    fc.property(
      fc.array(fc.oneof(ValidFclmRowArb, InvalidFclmRowArb), { minLength: 5, maxLength: 30 }),
      (rows) => {
        const html = renderFclmHtml(rows)
        const parsed = FCLM_Parser.parse(html, '4300034944', 'test')
        const validCount = rows.filter(r => r.login && r.units != null && r.functionId === '4300034944').length
        return parsed.length === validCount   // wszystkie valid przeszły, invalid pominięte
      }
    )
  )
})
```

### 12.3. Uruchamianie testów

```bash
cd Strong\ Finisz/
npm init -y
npm install --save-dev fast-check jsdom
node --test tests/*.pbt.test.js
# lub: bash tests/run-all.sh
```

**Cel pokrycia (quality gate):**
- 14 properties × 500 runs = 7 000 asercji na przebieg.
- Shrinking fast-check automatycznie wygeneruje minimalny counter-example przy failu.
- Seed loguje się do `tests/last-run.log` — przy regresji reprodukcja jest deterministyczna.

### 12.4. Właściwości testowalne dopiero w implementacji (out of scope dla design)

- Kontrast WCAG AA (Req 24.6) — wymaga runtime audytu (axe-core, pa11y); poza fast-check.
- Czasy renderowania < 3 s (Req 35.6) — performance budget mierzony ręcznie lub przez Lighthouse.
- 403 handling na przełączaniu FC (Req 39.5) — integracja end-to-end, test manualny.

---

## 13. Plan implementacji (wysokopoziomowy, fazowy)

**Nota:** to NIE jest `tasks.md` — ten zostanie wygenerowany w kolejnej fazie workflow. Poniższy plan służy do sekwencjonowania pracy i identyfikacji zależności między wymaganiami.

### Faza 1 — Fundament i Intraday (MVP demo-ready)

**Cel:** skrypt uruchamia się na FCLM, pobiera dane dla jednego procesu, pokazuje widok Intraday z podstawowymi metrykami.

**Zakres:** Req 1, 2, 3 (bez overrides), 4.1–4.2, 5, 6, 7, 8, 9, 22, 24, 25, 26 (podstawy), 27 (cache), 28 (parser), 33 (heartbeat basic).

**Deliverables:**
- `strong-finisz.user.js` — szkielet IIFE z modułami `Config_Module`, `Session_Manager`, `Data_Fetcher`, `Roster_Parser`, `FCLM_Parser`, `TPH_Calculator`, `Shift_Aggregator`, `Theme_Manager`, `HeaderRenderer`, `IntradayRenderer` bez drilldown i Top/Bottom.
- Podstawowe CSS, dark mode toggle.
- Cache runtime + LS envelope.
- Testy PBT: P1 (round-trip cache), P4/P5 (parser), P6 (aggregation intraday), P12 (shift assignment).

### Faza 2 — Horyzonty Daily i Weekly + Top/Bottom

**Cel:** pełna analityka na poziomie zmian w ramach dnia i tygodnia.

**Zakres:** Req 4.3, 4.4, 10, 11, 14, 15, 16 (WoW), 20, 21, 23 (pełne gray zone + północ), 29 (invariant sumowania), 30 (idempotentność).

**Deliverables:**
- `DailyRenderer`, `WeeklyRenderer`, `HeatmapRenderer`.
- `Top 5 Strong Finishers` / `Bottom 5 Fading` panels w Intraday.
- Porównanie Day vs Night i WoW.
- Fetch deduplication (groupByRequest) gotowy, bo Pick P2R + RF Pick wejdą w fazie 3.
- Testy PBT: P7 (weekly sum), P9 (fetch idempotence).

### Faza 3 — Trzeci proces Pick RF + drilldown ścieżek + Manager Scorecard

**Cel:** hybrydowy widok summary + drilldown per ścieżka, trzeci proces Pick RF z deduplikacją endpointu.

**Zakres:** Req 3 (pełne z overrides), 4.5, 12, 13, 17, 18 (sparkline), 31 (drilldown), 32 (PATH_REGISTRY + dedup), 35 (performance budget).

**Deliverables:**
- `PATH_REGISTRY` z 6 ścieżkami, deduplikacja `processId=1002991` (Pick P2R + RF Pick) w jednym HTTP.
- `Path_Aggregator` z drilldown accordion.
- `ManagerScorecardRenderer` tab.
- `SparklineRenderer` inline SVG.
- `MonthlyRenderer` z kalendarzem + MoM + progressive rendering + 4-concurrent cap.
- Testy PBT: P8 (path sum = process total).

### Faza 4 — YTD + Yearly_Archive + backfill

**Cel:** długoterminowa perspektywa 365 dni przez lokalne archiwum.

**Zakres:** Req 41 (całość), rozszerzenie 27.3 o ArchiveEntry round-trip.

**Deliverables:**
- `Archive_Manager` z idempotent upsert, FIFO 365-day eviction, schema versioning.
- `YTDRenderer` z 12×31 grid, archive markers 📦, YoY delta.
- Przycisk `Wypełnij archiwum z ostatnich 90 dni` + progress bar.
- Automatyczny upsert po każdym Daily/Weekly/Monthly fetchu.
- Testy PBT: P2 (archive round-trip), P3 (idempotence), P13 (FIFO).

### Faza 5 — Anomaly detection + Notifications

**Cel:** automatyczne flagowanie odstających dni + alerty krytyczne.

**Zakres:** Req 40 (całość), 42 (całość).

**Deliverables:**
- `Anomaly_Classifier` z 28-d rolling window, z-score, N/A-few, N/A-novar.
- Flagi ⚠/⭐ w Weekly/Monthly/YTD.
- `Notification_Manager` z rate-limit, night mute, visibility-aware delivery.
- Recurrence check (2 cykle × 60s) dla RED finish critical alerts.
- Testy PBT: P10 (z-score math), P11 (rate-limit).

### Faza 6 — Bookmarki + Porównanie A vs B + Multi-FC + Debug panel + a11y polish

**Cel:** wykończenie UX/ops/power-user features.

**Zakres:** Req 34, 36, 37, 38, 39.

**Deliverables:**
- `Bookmark_Manager` + `ComparisonRenderer` A vs B split.
- `FC_Switcher` z walidacją kodu FC, per-FC settings.
- `DebugPanel` (Ctrl+Shift+D) z pathami, surową odpowiedzią, cache, Telemetry, historią notyfikacji.
- `Keyboard_Manager` — skróty + nawigacja ↑↓ / ←→.
- ARIA roles, focus outline, skip-link.
- `Telemetry` runtime metrics (p50/p95/p99).
- Testy PBT: P14 (parser rejection edge-case — jeśli nie zrobione wcześniej).

### Faza 7 — Finalizacja: eksport, konfig, README, privacy banner

**Zakres:** Req 19, 26.5–26.7.

**Deliverables:**
- `Export_Manager` z opcją anonimizacji, eksport snapshot + eksport archiwum.
- Panel konfiguracji: overrides ścieżek, progów, granic zmian, plan TPH per proces, FC list management, clear data, clear archive.
- Jednorazowy privacy banner.
- `Strong Finisz/README.md` z referencją do P2R Privacy Policy Assessment.
- Wszystkie testy PBT zielone na 500+ runs.

### Tabela zależności (kluczowe)

| Faza | Zależy od | Odblokowuje |
|------|-----------|-------------|
| 1 | — | 2 |
| 2 | 1 (fetcher, parser, TPH) | 3 |
| 3 | 2 (Monthly template, dedup) | 4 (archive fill), 5 (anomaly source data) |
| 4 | 3 (Monthly, paths aggregates) | 5 (anomaly 28-d window używa archive), 6 (YTD bookmark target) |
| 5 | 4 (archive jako źródło historii) | 6 (Debug panel pokazuje notif history) |
| 6 | 5 (Debug panel → Telemetry z wcześniejszych faz) | 7 |
| 7 | wszystkie | (release) |

### Kryteria zakończenia każdej fazy (Definition of Done)

Dla każdej fazy:
1. Wszystkie wymagania wymienione w zakresie działają end-to-end na FCLM (KTW3 lub inny testowy FC).
2. Testy PBT dedykowane fazie — 500+ runs, 0 fails, seeded.
3. Manualny test w obu trybach (light/dark) + na 2 rozdzielczościach (1280px i 1920px).
4. Brak szarych fontów, brak `console.error` w DevTools.
5. Privacy check: `@connect` tylko `fclm-portal.amazon.com`, brak zewnętrznego network traffic w DevTools Network tab.

---

## Nota końcowa

Ten dokument opisuje **pełną architekturę** dla 42 wymagań z `requirements.md`. Wszystkie decyzje design są uzasadnione konkretnym wymaganiem lub wzorcem z projektu P2R (`projekt p2r/P2R Skrypt Rainbow V2.9.txt`, `projekt p2r/P2R-Privacy-Policy-Assessment.md`).

**Następny krok:** po zatwierdzeniu tego designu wygenerowany zostanie `tasks.md` — granularny plan zadań z checkboxami, każde zadanie powiązane z konkretnymi wymaganiami i property-tests, gotowe do wykonywania w kolejności fazowej opisanej w rozdziale 13.

---

## 14. Uzupełnienia i indeks wymagań

### 14.1. Uzupełnienia projektowe (wykryte w audycie)

**A. Obliczanie Plan Attainment (Req 17.2, 17.3)**

`TPH_Calculator` eksponuje dodatkową metodę:

```
computePlanAttainment(TPHshift, planTPH) → { attainmentPct, planStatus }
  if planTPH is null or planTPH <= 0: return { attainmentPct: null, planStatus: null }
  attainmentPct = TPHshift / planTPH × 100
  planStatus = attainmentPct ≥ 95 ? 'GREEN'
            : attainmentPct ≥ 85 ? 'YELLOW'
            : 'RED'
  return { attainmentPct, planStatus }
```

`DailyRenderer`, `WeeklyRenderer`, `MonthlyRenderer` wołają tę metodę i renderują obrys karty/komórki w kolorze `planStatus` (drugi wskaźnik obok głównego Strong_Finish_Status). `Config_Module.getPlanTPH(fc, process)` zwraca wartość z priorytetem: override użytkownika (Local_Storage) → wartość z FCLM (jeśli obecna w HTML response) → `null`.

**B. Stan sortowania tabel (Req 9.3)**

`IntradayRenderer` utrzymuje runtime state per-session `sortState = { column, direction }` (nie zapisywany w Local_Storage — tymczasowy). Kliknięcie nagłówka kolumny toggluje `direction` (asc/desc) lub zmienia `column`. ARIA atrybuty `aria-sort="ascending"|"descending"|"none"` na `<th>` (Req 38.4).

**C. Reset liczników w Telemetry przy wygaśnięciu sesji**

`Telemetry.record('sessionExpiredCount', 1)` inkrementuje licznik; licznik NIE jest resetowany na nowej sesji — pokazuje ile razy sesja wygasła w całym runtime (gdy `init()` się wywoła, `Telemetry.reset()` czyści wszystko — Req 36.4).

**D. Granice "wczesna zmiana" (Req 21.2)**

`TPH_Calculator` zwraca w `AssociateMetric` dodatkowe pole `shiftProgressFlag: 'early' | 'normal' | 'late'` gdzie:
- `early`: zmiana trwa 15–30 min od startu (żółte tło komórki niezależnie od delty)
- `normal`: 30 min ≤ progres < 80% zmiany
- `late`: progres ≥ 80% zmiany (ostatnie 20% — logiczny moment na strong finish focus)

`IntradayRenderer` stosuje styl `sf-cell-early` (żółte tło dimmed) dla wierszy z `shiftProgressFlag='early'`.

**E. Drilldown Top/Bottom → highlight wiersza (Req 14.6)**

`IntradayRenderer` utrzymuje `highlightedLogin: string | null`. Kliknięcie operatora w panelu Top/Bottom ustawia `highlightedLogin` i wywołuje `scrollIntoView({ block: 'center' })` na wierszu o `data-login={login}`. Wiersz dostaje klasę `sf-row-highlighted` (ramka 3px solid `--sf-focus-outline`, fade-out po 3s).

**F. Shift-to-shift drilldown (Req 15.4)**

Kliknięcie karty zmiany w `DailyRenderer` przełącza widok na `Intraday` z parametrem `shiftOverride: 'day' | 'night'` (domyślnie Intraday pokazuje aktualną zmianę, override pozwala zobaczyć historyczną). `HeaderRenderer` pokazuje dodatkowy badge `Shift: Day (override)` gdy parametr jest aktywny.

### 14.2. Indeks pokrycia wymagań → moduły/sekcje

Mapping dla wszystkich **42 wymagań** → sekcje designu (uzupełnia granularne referencje w rozdziale 3):

| Req | Tytuł skrócony | Pokryte w sekcji(ach) |
|-----|----------------|-----------------------|
| 1 | Instalacja userscript | 2 (manifest), 3.1 |
| 2 | Session bridge | 3.2, 3.3, 6.1, 6.2 |
| 3 | Wybór procesu + mapowanie ścieżek | 3.1, 3.13, 4.1, 6.4 |
| 4 | Wybór horyzontu | 3.13, 3.14, 8.2 |
| 5 | Wybór daty + okno 90 dni | 3.1, 3.14, 7.3, 9.1 (date picker validation) |
| 6 | Definicja zmian | 3.1, 3.7, 5.2 |
| 7 | Obliczanie TPH | 3.6, 5.1 |
| 8 | Klasyfikacja GREEN/YELLOW/RED | 3.6 (classifyStatus), 8.7 |
| 9 | Widok Intraday per osoba | 3.14, 3.15 (IntradayRenderer), 8.2.1, 14.1.B (sortowanie) |
| 10 | Widok Daily | 3.15 (DailyRenderer), 8.2.2 |
| 11 | Widok Weekly | 3.15 (WeeklyRenderer), 8.2.3 |
| 12 | Widok Monthly | 3.15 (MonthlyRenderer), 7.6, 8.2.4 |
| 13 | Breakdown per manager | 3.8, 3.15 (ManagerScorecardRenderer), 8.3 |
| 14 | Ranking top/bottom | 3.15 (IntradayRenderer), 8.2.1, 14.1.E (highlight) |
| 15 | Shift-to-shift | 3.15 (DailyRenderer), 8.2.2 ("Porównanie Day−Night"), 14.1.F (drilldown) |
| 16 | WoW / MoM | 3.15 (WeeklyRenderer/MonthlyRenderer), 8.2.3, 8.2.4 (nagłówki widoków) |
| 17 | Plan/target | 3.6 (computePlanAttainment), 8.2.2 (karta Daily), 14.1.A |
| 18 | Sparkline | 3.6, 3.15 (SparklineRenderer), 5.8 |
| 19 | Eksport JSON | 3.19, 11.2 |
| 20 | Edge: brak danych | 9.1 (matryca — "Pusta odpowiedź") |
| 21 | Edge: partial shift | 3.6, 9.1 (matryca — "Zmiana <15min"), 14.1.D (shiftProgressFlag) |
| 22 | Edge: <15 min operator | 3.6, 9.1 |
| 23 | Edge: midnight + gray zone | 3.7, 5.2 |
| 24 | UI brak szarości + dark | 3.16, 8.7 |
| 25 | Responsywność | 8.8 |
| 26 | Privacy | 2.1 (manifest @connect), 10.3 (cleanup), 11 (całość) |
| 27 | Round-trip cache | 3.3, 4.6, 10.5, 12.2 (P1) |
| 28 | Parser invariants | 3.5, 12.2 (P4, P5, P14) |
| 29 | Invariant sumowania horyzontów | 5.3, 12.2 (P6, P7) |
| 30 | Idempotentność fetch | 3.3, 12.2 (P9) |
| 31 | Hybrydowy widok + drilldown | 3.9, 5.3, 8.2.1, 12.2 (P8) |
| 32 | Path registry + dedup endpoint | 3.3, 4.1, 5.4, 6.4, 6.5 |
| 33 | Session heartbeat | 3.2 |
| 34 | Debug panel | 3.15 (DebugPanel), 8.4 |
| 35 | Performance budget | 3.3, 7.6, 9.1 (timeout) |
| 36 | Observability metryki | 3.21, 14.1.C |
| 37 | Bookmarking + A vs B | 3.17, 3.15 (ComparisonRenderer), 8.5 |
| 38 | A11y + klawiatura | 3.20, 14.1.B (aria-sort) |
| 39 | Multi-FC | 3.18, 7.5 |
| 40 | Push notifications | 3.12, 5.9, 5.10 |
| 41 | YTD + Yearly_Archive | 3.10, 7.7, 8.2.5, 11.1 |
| 42 | Anomaly detection | 3.11, 5.6 |

**Pokrycie: 42/42 ✓**

### 14.3. Nota: co celowo pominięto w tej fazie

Wymagania, dla których design jest pełny, ale **walidacja nie jest możliwa bez runtime** (poza scope PBT — testy te wymagają E2E lub manualnego testowania):

- **Req 24.6** (kontrast WCAG AA) — wymaga audytu `axe-core` / `pa11y` w browserze.
- **Req 35.6** (pierwszy meaningful paint <3s) — Lighthouse / DevTools Performance.
- **Req 33.5** (heartbeat visibility pause po 10 min inaktywności) — integracja z `Page Visibility API` — testowane manualnie.
- **Req 39.5** (403 → FC dropdown `⚠ Brak uprawnień`) — test E2E z drugim FC.
- **Req 40.2–40.3** (desktop notification permission flow) — zależy od przeglądarki, nie stabilnie testowalne w jsdom.

Te są przeniesione do **"Definition of Done" per faza** (rozdział 13) jako manualne kroki weryfikacji.

---
