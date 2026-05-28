# Dokument Projektowy — Idle Time Monitor (Tampermonkey Userscript)

## Przegląd

Idle Time Monitor (IDM) to skrypt Tampermonkey wstrzykiwany na `fclm-portal.amazon.com`, który łączy dwa źródła danych:
- **BMI API** (cross-origin via `GM_xmlhttpRequest`) — dane historyczne UNKNOWN_IDLE MEAN_DURATION per pracownik/godzina/manager
- **FCLM API** (same-origin fetch) — dane live o aktualnym statusie pracowników na zmianie

Skrypt prezentuje dane w formie full-screen overlay z ciemnym motywem, podzielonego na 5 zakładek: Dashboard, Live Monitor, Heatmapa, Scorecard, Ustawienia. Wzorzec implementacji oparty na istniejącym P2R Wall Monitor — vanilla JS, GM_* API, inline Canvas/SVG do wykresów, bez zewnętrznych bibliotek.

### Kluczowe decyzje projektowe

1. **Vanilla JS bez frameworków** — zgodnie z wzorcem P2R, cały skrypt to jeden plik IIFE. Brak React/Vue/Angular. DOM manipulowany bezpośrednio.
2. **Inline Canvas/SVG do wykresów** — wykresy słupkowe, sparkline, heatmapa i timeline renderowane jako Canvas 2D lub inline SVG. Zero zależności od Chart.js/D3.
3. **Dual data source** — BMI (historyczne, cross-origin) i FCLM (live, same-origin). Różne mechanizmy fetch, różne cykle odświeżania.
4. **Modularny IIFE** — mimo jednego pliku, kod podzielony na logiczne sekcje (moduły) z jasnym API wewnętrznym.
5. **Disambiguation 4300008655** — Function ID współdzielony między Pack P2R i Pack SM. Domyślnie Pack P2R, chyba że pracownik pojawia się też w innych ID Pack SM.

## Architektura

### Diagram architektury

```mermaid
graph TB
    subgraph "Przeglądarka (fclm-portal.amazon.com)"
        IDM["Idle Time Monitor<br/>Tampermonkey Script"]
        
        subgraph "UI Layer"
            NAV["Navigation Bar<br/>(5 tabs)"]
            DASH["Dashboard Tab<br/>(Offenders, Chart, Trends, Anomalies, Shift Compare)"]
            LIVE["Live Monitor Tab<br/>(Health, Timeline, Waves, Switches)"]
            HEAT["Heatmap Tab"]
            SCORE["Scorecard Tab"]
            SETT["Settings Tab"]
        end
        
        subgraph "Data Layer"
            BMI_CLIENT["BMI Client<br/>(GM_xmlhttpRequest)"]
            FCLM_CLIENT["FCLM Client<br/>(same-origin fetch)"]
            CACHE["Data Cache<br/>(in-memory + GM_setValue)"]
        end
        
        subgraph "Logic Layer"
            SHIFT["Shift Detector"]
            FILTER["Filter Engine"]
            ALERT["Alert System"]
            WAVE["Idle Wave Detector"]
            SWITCH["Process Switch Detector"]
            TREND["Trend Tracker"]
            ANOMALY["Anomaly Detector"]
            BREAK["Break Compliance"]
            REPORT["Report Generator"]
        end
        
        subgraph "Render Layer"
            CANVAS["Canvas Renderer<br/>(charts, sparklines)"]
            SVG["SVG Renderer<br/>(heatmap, timeline)"]
            TABLE["Table Renderer<br/>(offenders, scorecard)"]
        end
    end
    
    subgraph "External APIs"
        BMI_API["BMI API<br/>bmi.amazon.com<br/>(cross-origin)"]
        FCLM_API["FCLM API<br/>fclm-portal.amazon.com<br/>(same-origin)"]
        BADGE["Badge Photos<br/>badgephotos.corp.amazon.com"]
    end
    
    IDM --> NAV
    NAV --> DASH & LIVE & HEAT & SCORE & SETT
    
    BMI_CLIENT -->|"GM_xmlhttpRequest<br/>POST /metrics/fc/{FC}/..."| BMI_API
    FCLM_CLIENT -->|"fetch (same-origin)<br/>GET /employee/..."| FCLM_API
    
    CACHE --> BMI_CLIENT & FCLM_CLIENT
    FILTER --> BMI_CLIENT
    SHIFT --> FILTER & LIVE
    ALERT --> LIVE
    WAVE --> LIVE
    SWITCH --> LIVE
    TREND --> DASH
    ANOMALY --> DASH
    BREAK --> DASH & LIVE
    REPORT --> DASH
    
    CANVAS --> DASH & LIVE & SCORE
    SVG --> HEAT & LIVE
    TABLE --> DASH & SCORE
    
    LIVE -->|"badge photos"| BADGE
```

### Przepływ danych

```mermaid
sequenceDiagram
    participant U as User
    participant IDM as Idle Monitor
    participant BMI as BMI API
    participant FCLM as FCLM API
    participant Store as GM_setValue/getValue
    
    U->>IDM: Klik toggle button
    IDM->>Store: Odczytaj ustawienia (IDM_*)
    Store-->>IDM: Filtry, progi, preferencje
    
    IDM->>BMI: POST /metrics/fc/KTW3/UNKNOWN_IDLE/MEAN_DURATION<br/>(GM_xmlhttpRequest, cross-origin)
    BMI-->>IDM: JSON {buckets, filters, data}
    
    IDM->>IDM: Parsuj dane BMI → Offender Table, Shift Chart, Trends
    IDM->>U: Renderuj Dashboard tab
    
    Note over IDM,FCLM: Live Monitor (co 60s)
    loop Every 60 seconds
        IDM->>FCLM: GET worker status per Process Group<br/>(same-origin fetch)
        FCLM-->>IDM: JSON worker data
        IDM->>IDM: Deduplikacja, disambiguation 4300008655
        IDM->>IDM: Wave detection, switch detection
        IDM->>IDM: Alert check (warning/critical thresholds)
        IDM->>U: Aktualizuj Live Monitor
    end
    
    U->>IDM: Zmiana filtra
    IDM->>Store: Zapisz filtr (GM_setValue)
    IDM->>BMI: Re-fetch z nowymi filtrami
    BMI-->>IDM: Nowe dane
    IDM->>U: Odśwież widoki
```


## Komponenty i interfejsy

### 1. Moduł główny (IDM Core)

Punkt wejścia skryptu. IIFE opakowujący cały kod. Odpowiada za:
- Inicjalizację po `document-idle`
- Wstrzyknięcie toggle button i overlay
- Zarządzanie zakładkami (tab switching)
- Koordynację cykli odświeżania

```javascript
// Entry point — IIFE pattern (same as P2R)
(function() {
    'use strict';
    
    // === CONFIG ===
    const CONFIG = {
        FC: 'KTW3',                    // default FC, overridden by settings
        BMI_BASE: 'https://bmi.amazon.com',
        FCLM_BASE: 'https://fclm-portal.amazon.com',
        BADGE_BASE: 'https://badgephotos.corp.amazon.com/?employeeid=',
        LIVE_REFRESH_INTERVAL: 60000,  // 60s for FCLM live data
        SHIFT_CHECK_INTERVAL: 60000,   // 1 min shift detection
        WARNING_THRESHOLD: 5,          // minutes
        CRITICAL_THRESHOLD: 10,        // minutes
        BREAK_OVERRUN_WARNING: 5,      // minutes
        BREAK_OVERRUN_CRITICAL: 15,    // minutes
        IDLE_WAVE_MIN_WORKERS: 5,
        IDLE_WAVE_PCT: 0.20,           // 20% of active workforce
        MAX_OFFENDERS: 15,
        MAX_ALERTS_HISTORY: 50,
        MAX_WAVE_LOG: 20,
        ANOMALY_STD_DEV_THRESHOLD: 2,
        WORKER_ANOMALY_PCT: 0.50,      // 50% deviation
        TREND_INSIGNIFICANT_PCT: 0.05, // 5% = no significant change
        FC_LIST: ['KTW3', 'POZ2', 'BRQ2'],
    };
    
    // === PROCESS GROUPS ===
    const PROCESS_GROUPS = {
        'Pick P2R': { ids: ['4300018936'] },
        'Pick AR':  { ids: ['4300000184'] },
        'Pack P2R': { ids: ['4300008655'] },
        'Pack SM':  { ids: ['1673986214174','4300000109','4300000162','4300008655','4300008654','4300008653','4300032977'] },
        'AFE':      { ids: ['4300008648','4300034935','4300034944'] },
        'Pack VR':  { ids: ['4300016814','1552964949466'] },
    };
    
    // ... modules follow
})();
```

### 2. BMI Client — pobieranie danych historycznych

Odpowiada za komunikację z BMI API via `GM_xmlhttpRequest` (cross-origin). Buduje body POST z filtrami i bucketami.

**Interfejs:**
```javascript
const BMIClient = {
    // Fetch per-employee idle data (top offenders)
    fetchEmployeeData(fc, startDate, endDate, filters) → Promise<BMIResponse>,
    
    // Fetch hourly breakdown (shift chart)
    fetchHourlyData(fc, startDate, endDate, filters) → Promise<BMIResponse>,
    
    // Fetch manager list (filter population)
    fetchManagerList(fc, startDate, endDate) → Promise<string[]>,
    
    // Fetch department/coreProcess lists
    fetchFilterOptions(fc, startDate, endDate) → Promise<FilterOptions>,
    
    // Build BMI POST body
    _buildBody(startDate, endDate, filters, buckets) → object,
    
    // Build MULTI_TERM filter
    _buildFilter(field, values) → object,
    
    // Handle auth errors (401, SSO redirect)
    _handleAuthError(response) → void,
};
```

**Wzorzec requestu BMI (z mcp_bridge_bmi.py):**
```javascript
// POST /metrics/fc/{FC}/UNKNOWN_IDLE/MEAN_DURATION
GM_xmlhttpRequest({
    method: 'POST',
    url: `${CONFIG.BMI_BASE}/metrics/fc/${fc}/UNKNOWN_IDLE/MEAN_DURATION`,
    headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
    data: JSON.stringify({
        startDate: '2025-01-15T00:00:00',
        endDate: '2025-01-15T23:59:59',
        filters: [
            { type: 'MULTI_TERM', field: 'warehouseId', inverse: false, multiTermValues: ['KTW3'] },
            { type: 'MULTI_TERM', field: 'managerLogin', inverse: false, multiTermValues: ['managerX'] }
        ],
        buckets: [
            { field: 'employeeLogin', type: 'TERMS', size: 50 },
            { field: 'cycleEnd', type: 'DATE_HISTOGRAM', interval: 'hour' }
        ]
    }),
    onload: function(response) { /* parse JSON */ },
    onerror: function(error) { /* retry logic */ }
});
```

### 3. FCLM Client — dane live

Same-origin fetch do FCLM API. Pobiera aktualny status pracowników per Process Group.

**Interfejs:**
```javascript
const FCLMClient = {
    // Fetch workers for a specific function ID
    fetchWorkersByFunction(fc, functionId) → Promise<WorkerData[]>,
    
    // Fetch all 6 process groups in parallel
    fetchAllProcessGroups(fc) → Promise<Map<string, WorkerData[]>>,
    
    // Deduplicate workers within a group
    deduplicateWorkers(workers) → WorkerData[],
    
    // Disambiguate shared function ID 4300008655
    disambiguateSharedId(worker, allGroupData) → string, // returns group name
};
```

**Wzorzec FCLM (z P2R script — same-origin, HTML parsing):**

FCLM nie udostępnia czystego JSON API dla statusu pracowników. Dane pobierane są jako HTML raporty i parsowane via DOMParser — identycznie jak w P2R (roster, UPH). Kluczowe endpointy:

```javascript
// 1. Worker status per function — HTML report parsed via DOMParser
// URL pattern from P2R: /api/wms-labor-tracking/report
// Body: functionId, warehouseId, date range
// Response: HTML table with worker login, status, timestamps
fetch(`${CONFIG.FCLM_BASE}/api/wms-labor-tracking/report`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams({
        warehouseId: fc,
        functionId: functionId,
        startDate: shiftStartISO,
        endDate: nowISO,
    })
})
.then(r => r.text())
.then(html => {
    const doc = new DOMParser().parseFromString(html, 'text/html');
    const rows = doc.querySelectorAll('table tbody tr');
    // Parse each row: login, lastScanTime, idleDuration, status
    return Array.from(rows).map(parseWorkerRow);
});

// 2. Helper: parse a single worker row from FCLM HTML table
function parseWorkerRow(tr) {
    const cells = tr.querySelectorAll('td');
    return {
        login: cells[0]?.textContent?.trim() || '',
        functionId: cells[1]?.textContent?.trim() || '',
        lastScanTime: cells[2]?.textContent?.trim() || '',
        idleDurationMs: parseIdleDuration(cells[3]?.textContent?.trim()),
        status: inferStatus(cells),
    };
}

// 3. Idle duration parsing — FCLM shows "HH:MM:SS" or "X min Y sec"
function parseIdleDuration(text) {
    if (!text) return 0;
    // Try HH:MM:SS format
    const hms = text.match(/(\d+):(\d+):(\d+)/);
    if (hms) return (parseInt(hms[1])*3600 + parseInt(hms[2])*60 + parseInt(hms[3])) * 1000;
    // Try "X min" format
    const min = text.match(/(\d+)\s*min/);
    if (min) return parseInt(min[1]) * 60000;
    return 0;
}
```

⚠️ UWAGA: Dokładna struktura HTML odpowiedzi FCLM zostanie zweryfikowana podczas implementacji (Task 1 — discovery). Powyższy wzorzec jest oparty na analizie P2R i może wymagać dostosowania selektorów CSS po inspekcji rzeczywistej odpowiedzi.

### 4. Shift Detector

Automatyczne wykrywanie aktualnej zmiany na podstawie czasu. Aktualizacja co minutę.

**Interfejs:**
```javascript
const ShiftDetector = {
    // Get current shift type
    getCurrentShift() → 'day' | 'night' | 'between',
    
    // Get break schedule for shift
    getBreaks(shiftType) → Break[],
    
    // Check if time falls within a break
    isBreakTime(time, shiftType) → boolean,
    
    // Get shift time boundaries
    getShiftBounds(shiftType) → { start: string, end: string },
    
    // Start auto-detection loop (every 60s)
    startAutoDetection() → void,
};

// Break definitions
const BREAKS = {
    day: [
        { start: '10:15', end: '10:30', type: 'break' },
        { start: '13:00', end: '13:30', type: 'lunch' },
        { start: '16:15', end: '16:30', type: 'break' },
    ],
    night: [
        { start: '21:00', end: '21:15', type: 'break' },
        { start: '23:00', end: '23:30', type: 'lunch' },
        { start: '03:45', end: '04:00', type: 'break' },
    ],
};
```

### 5. Filter Engine

Zarządzanie filtrami i ich persystencją. Buduje parametry dla BMI API.

**Interfejs:**
```javascript
const FilterEngine = {
    // Get current filter state
    getFilters() → FilterState,
    
    // Set a filter value and trigger refresh
    setFilter(key, value) → void,
    
    // Build BMI API filters array from current state
    buildBMIFilters() → BMIFilter[],
    
    // Calculate date range from period selection
    getDateRange(period) → { startDate: string, endDate: string },
    
    // Persist filters to GM_setValue
    saveFilters() → void,
    
    // Restore filters from GM_getValue
    loadFilters() → FilterState,
};
```

### 6. Alert System

Monitorowanie progów idle time, powiadomienia wizualne i dźwiękowe.

**Interfejs:**
```javascript
const AlertSystem = {
    // Check worker against thresholds
    checkWorker(worker) → 'ok' | 'warning' | 'critical',
    
    // Trigger alert for a worker
    triggerAlert(worker, level) → void,
    
    // Send browser notification (Notification API)
    sendNotification(title, body) → void,
    
    // Play audio beep (optional)
    playBeep() → void,
    
    // Get alert history (last 50)
    getHistory() → Alert[],
    
    // Update thresholds from settings
    setThresholds(warning, critical) → void,
};
```

### 7. Idle Wave Detector

Wykrywanie nagłych fal idle — wielu pracowników jednocześnie przechodzi w idle.

**Interfejs:**
```javascript
const IdleWaveDetector = {
    // Compare current scan with previous
    detectWave(currentScan, previousScan) → WaveAlert | null,
    
    // Classify wave cause
    classifyWave(wave, shiftType) → 'system_issue' | 'break_overlap' | 'shift_transition',
    
    // Get wave log (last 20)
    getWaveLog() → WaveAlert[],
};
```

### 8. Process Switch Detector

Porównanie przypisania Process Group między kolejnymi skanami FCLM.

**Interfejs:**
```javascript
const ProcessSwitchDetector = {
    // Compare assignments between scans
    detectSwitches(currentAssignments, previousAssignments) → ProcessSwitch[],
    
    // Get recent switches (last 2 hours)
    getRecentSwitches() → ProcessSwitch[],
};
```

### 9. Trend Tracker

Obliczanie trendów day-over-day, week-over-week.

**Interfejs:**
```javascript
const TrendTracker = {
    // Calculate percentage change between periods
    calculateChange(current, previous) → { pct: number, direction: 'up' | 'down' | 'flat' },
    
    // Get sparkline data points (last 7)
    getSparklineData(metric, period) → number[],
    
    // Get weekly comparison table
    getWeeklyComparison() → WeekComparison[],
};
```

### 10. Anomaly Detector

Wykrywanie odchyleń od rolling average (2 std dev dla godzin, 50% dla pracowników).

**Interfejs:**
```javascript
const AnomalyDetector = {
    // Detect hourly anomalies (2 std dev from 7-day rolling avg)
    detectHourlyAnomalies(hourlyData, historicalData) → Anomaly[],
    
    // Detect worker anomalies (50% deviation from personal 7-day avg)
    detectWorkerAnomalies(workerData, historicalData) → Anomaly[],
    
    // Calculate rolling average and std deviation
    _calcStats(values) → { mean: number, stdDev: number },
};
```

### 11. Canvas/SVG Renderer

Renderowanie wykresów inline bez zewnętrznych bibliotek.

**Interfejs:**
```javascript
const ChartRenderer = {
    // Render bar chart (Shift Chart)
    renderBarChart(container, data, options) → HTMLCanvasElement,
    
    // Render sparkline (mini line chart)
    renderSparkline(container, data, options) → HTMLCanvasElement,
    
    // Render heatmap grid
    renderHeatmap(container, data, options) → SVGElement,
    
    // Render Gantt-style timeline (Worker Timeline)
    renderTimeline(container, segments, options) → SVGElement,
    
    // Render horizontal bar chart (Manager Scorecard comparison)
    renderHorizontalBars(container, data, options) → HTMLCanvasElement,
    
    // Color scale helper
    getSeverityColor(value, thresholds) → string, // green/orange/red
};
```

### 12. Break Compliance Engine

Analiza zgodności przerw — porównanie faktycznego idle time w oknie przerwy z zaplanowanym czasem.

**Interfejs:**
```javascript
const BreakCompliance = {
    // Calculate overrun for a single break window
    calculateOverrun(actualIdleMs, scheduledBreakMs) → number, // overrun in minutes (0 if on time)
    
    // Classify overrun severity
    classifyCompliance(overrunMin) → 'on_time' | 'extended' | 'violation',
    // on_time: overrun <= 5 min, extended: 5 < overrun <= 15, violation: overrun > 15
    
    // Analyze all workers for a break window
    analyzeBreakWindow(workers, breakStart, breakEnd, scheduledDurationMin) → BreakComplianceResult,
    
    // Get shift summary
    getShiftSummary(allBreakResults) → BreakComplianceSummary,
};

/** @typedef {Object} BreakComplianceResult
 * @property {string} breakLabel - "10:15-10:30" etc.
 * @property {number} onTimeCount - Workers who returned on time
 * @property {number} extendedCount - Workers with 5-15 min overrun
 * @property {number} violationCount - Workers with >15 min overrun
 * @property {number} avgOverrunMin - Average overrun in minutes
 * @property {BreakWorkerDetail[]} details - Per-worker breakdown
 */

/** @typedef {Object} BreakComplianceSummary
 * @property {number} totalOnTime
 * @property {number} totalExtended
 * @property {number} totalViolations
 * @property {number} avgOverrunMin
 */
```

### 13. Report Generator

Generowanie tekstowego podsumowania zmiany.

**Interfejs:**
```javascript
const ReportGenerator = {
    // Generate full shift report
    generateReport(shiftData, filters) → string,
    
    // Copy to clipboard
    copyToClipboard(text) → Promise<void>,
};
```

### 14. Settings Store

Persystencja ustawień via GM_getValue/GM_setValue z prefiksem IDM_.

**Interfejs:**
```javascript
const SettingsStore = {
    // Load all settings (single JSON object)
    load() → Settings,
    
    // Save all settings
    save(settings) → void,
    
    // Get single setting with default
    get(key, defaultValue) → any,
    
    // Set single setting
    set(key, value) → void,
    
    // Reset to defaults
    resetToDefaults() → void,
};

// Storage key: 'IDM_SETTINGS'
// Value: JSON string of Settings object
```

## Modele danych

### BMI API Response Model

```javascript
// POST /metrics/fc/{FC}/UNKNOWN_IDLE/MEAN_DURATION response
/** @typedef {Object} BMIResponse
 * @property {BMIBucket[]} buckets - Aggregated data buckets
 * @property {number} totalCount - Total records matching filters
 */

/** @typedef {Object} BMIBucket
 * @property {string} key - Bucket key (employeeLogin, hour timestamp, managerLogin)
 * @property {number} value - Metric value (mean duration in milliseconds)
 * @property {number} count - Number of records in bucket
 * @property {BMIBucket[]} [subBuckets] - Nested buckets (e.g., hours within employee)
 */

// BMI API POST body
/** @typedef {Object} BMIRequestBody
 * @property {string} startDate - ISO format "YYYY-MM-DDTHH:mm:ss"
 * @property {string} endDate - ISO format "YYYY-MM-DDTHH:mm:ss"
 * @property {BMIFilter[]} filters - Array of filter objects
 * @property {BMIBucketDef[]} buckets - Array of bucket definitions
 */

/** @typedef {Object} BMIFilter
 * @property {'MULTI_TERM'} type - Filter type
 * @property {string} field - Field name (warehouseId, department, coreProcess, shiftName, managerLogin)
 * @property {boolean} inverse - Whether to invert the filter
 * @property {string[]} multiTermValues - Values to match
 */

/** @typedef {Object} BMIBucketDef
 * @property {string} field - Field to bucket on (employeeLogin, cycleEnd, managerLogin)
 * @property {'TERMS'|'DATE_HISTOGRAM'} type - Bucket type
 * @property {number} [size] - Max buckets for TERMS type
 * @property {string} [interval] - Interval for DATE_HISTOGRAM ('hour', 'day')
 */
```

### FCLM Worker Data Model

```javascript
// FCLM API response — worker status per function
/** @typedef {Object} FCLMWorkerData
 * @property {string} login - Employee login (lowercase)
 * @property {string} functionId - FCLM function ID
 * @property {string} status - Worker status ('active', 'idle', 'break')
 * @property {number} lastScanTimestamp - Unix timestamp of last scan
 * @property {number} idleDurationMs - Current idle duration in milliseconds (0 if active)
 * @property {string} [processPath] - Process path name
 */
```

### Internal Data Models

```javascript
// === Offender (Top 15 table) ===
/** @typedef {Object} Offender
 * @property {number} rank - Position 1-15
 * @property {string} login - Employee login
 * @property {string} [name] - Employee name (from roster if available)
 * @property {number} meanDurationMs - Mean idle duration in milliseconds
 * @property {number} meanDurationMin - Mean idle duration in minutes (computed)
 * @property {'green'|'orange'|'red'} severity - Color code based on thresholds
 * @property {number} [breakOverrunMin] - Average break overrun in minutes (Req 16)
 * @property {HourlyBreakdown[]} [hourlyData] - Expandable detail (Req 4.4)
 */

// === Hourly Breakdown (Shift Chart data point) ===
/** @typedef {Object} HourlyBreakdown
 * @property {string} hour - Hour label "HH:00"
 * @property {number} meanDurationMin - Mean idle duration in minutes
 * @property {number} employeeCount - Number of employees contributing
 * @property {boolean} isBreak - Whether this hour overlaps with scheduled break
 * @property {'green'|'orange'|'red'} severity - Color code
 */

// === Process Group Status (Live Monitor) ===
/** @typedef {Object} ProcessGroupStatus
 * @property {string} name - Group display name (e.g., "Pack SM")
 * @property {string[]} functionIds - FCLM function IDs for this group
 * @property {number} activeWorkers - Count of active workers
 * @property {number} idleWorkers - Count of idle workers
 * @property {number} idlePct - Percentage idle (0-100)
 * @property {number} avgIdleDurationMin - Average idle duration in minutes
 * @property {number[]} sparklineData - Last 10 idle percentage readings
 * @property {LiveWorker[]} workers - All workers in this group
 */

// === Live Worker (individual worker in Live Monitor) ===
/** @typedef {Object} LiveWorker
 * @property {string} login - Employee login
 * @property {string} processGroup - Assigned process group name
 * @property {'active'|'idle'} status - Current status
 * @property {number} idleDurationMin - Current idle duration in minutes
 * @property {number} timeSinceLastScanMin - Minutes since last scan
 * @property {'ok'|'warning'|'critical'} alertLevel - Based on thresholds
 */

// === Worker Timeline Segment (Gantt-style) ===
/** @typedef {Object} TimelineSegment
 * @property {string} startTime - ISO time string
 * @property {string} endTime - ISO time string
 * @property {number} durationMin - Duration in minutes
 * @property {'active'|'idle'|'break'|'switch'} status - Segment type
 * @property {string} [color] - Hex color (#27ae60, #e74c3c, #95a5a6, #3498db)
 */

// === Idle Wave Alert ===
/** @typedef {Object} WaveAlert
 * @property {string} timestamp - ISO timestamp of detection
 * @property {number} affectedWorkers - Number of newly idle workers
 * @property {string[]} affectedGroups - Process groups affected
 * @property {'system_issue'|'break_overlap'|'shift_transition'} suggestedCause
 * @property {'orange'|'red'} severity - Break-related = orange, unexpected = red
 */

// === Process Switch ===
/** @typedef {Object} ProcessSwitch
 * @property {string} login - Worker login
 * @property {string} previousGroup - Previous process group name
 * @property {string} newGroup - New process group name
 * @property {string} timestamp - ISO timestamp of detection
 */

// === Manager Scorecard Row ===
/** @typedef {Object} ManagerScore
 * @property {string} managerLogin - Manager login
 * @property {number} teamSize - Number of employees
 * @property {number} avgMeanDurationMin - Average mean idle duration in minutes
 * @property {number} worstEmployeeDurationMin - Worst employee idle duration
 * @property {'up'|'down'|'flat'} trend - Compared to previous period
 * @property {number} trendPct - Percentage change
 * @property {'green'|'orange'|'red'} severity - Color code
 */

// === Anomaly ===
/** @typedef {Object} Anomaly
 * @property {'hourly'|'worker'} type - Anomaly type
 * @property {string} subject - Hour label or worker login
 * @property {number} currentValue - Current idle time in minutes
 * @property {number} averageValue - Rolling average in minutes
 * @property {number} deviationMagnitude - How many std devs or % above average
 * @property {'warning'|'critical'} severity
 */

// === Heatmap Cell ===
/** @typedef {Object} HeatmapCell
 * @property {string} date - Date string "YYYY-MM-DD"
 * @property {number} hour - Hour 0-23
 * @property {number} meanDurationMin - Mean idle duration in minutes
 * @property {number} periodAvgMin - Period average for comparison
 * @property {boolean} isBreak - Whether this cell overlaps with break
 */

// === Settings (persisted as single JSON via GM_setValue) ===
/** @typedef {Object} Settings
 * @property {string} fc - Selected FC code
 * @property {string} period - Selected time period
 * @property {string} department - Selected department filter
 * @property {string} coreProcess - Selected core process filter
 * @property {string} shiftName - Selected shift filter
 * @property {string} managerLogin - Selected manager filter
 * @property {number} warningThreshold - Warning threshold in minutes
 * @property {number} criticalThreshold - Critical threshold in minutes
 * @property {boolean} audioAlertEnabled - Audio alert toggle
 * @property {boolean} darkMode - Dark mode toggle (default: true)
 * @property {string} activeTab - Currently selected tab
 * @property {number} refreshInterval - Live monitor refresh interval in ms
 */
```

### Schemat relacji danych

```mermaid
erDiagram
    BMI_API ||--o{ Offender : "provides historical data"
    BMI_API ||--o{ HourlyBreakdown : "provides hourly buckets"
    BMI_API ||--o{ ManagerScore : "provides manager aggregates"
    BMI_API ||--o{ HeatmapCell : "provides day×hour grid"
    
    FCLM_API ||--o{ LiveWorker : "provides real-time status"
    FCLM_API ||--o{ ProcessGroupStatus : "aggregated per group"
    
    ProcessGroupStatus ||--o{ LiveWorker : "contains"
    LiveWorker ||--o{ TimelineSegment : "history of"
    
    LiveWorker }o--o| WaveAlert : "triggers"
    LiveWorker }o--o| ProcessSwitch : "detected between scans"
    
    HourlyBreakdown }o--o| Anomaly : "flagged if deviation"
    LiveWorker }o--o| Anomaly : "flagged if deviation"
    
    Offender }o--|| ManagerScore : "belongs to manager"
    
    Settings ||--|| FilterState : "persists"
    Settings ||--|| AlertThresholds : "persists"
```


## Obsługa błędów

### Wzorzec centralny

Wszystkie requesty HTTP (zarówno BMI cross-origin jak i FCLM same-origin) owinięte w jednolity wzorzec error handling:

```javascript
// BMI (cross-origin via GM_xmlhttpRequest)
function bmiFetch(url, body) {
    return new Promise((resolve, reject) => {
        GM_xmlhttpRequest({
            method: 'POST',
            url: url,
            headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
            data: JSON.stringify(body),
            onload: function(response) {
                if (response.status === 401 || response.finalUrl.includes('SSO/redirect') || response.finalUrl.includes('midway')) {
                    showNotification('Sesja BMI wygasła — odśwież bmi.amazon.com w przeglądarce', 'error');
                    reject(new Error('AUTH_EXPIRED'));
                    return;
                }
                if (response.status >= 400) {
                    reject(new Error(`HTTP ${response.status}: ${response.responseText.substring(0, 200)}`));
                    return;
                }
                try {
                    resolve(JSON.parse(response.responseText));
                } catch (e) {
                    reject(new Error('Invalid JSON response from BMI'));
                }
            },
            onerror: function(error) {
                showNotification('Błąd połączenia z BMI — sprawdź sieć', 'error');
                // Retry after 10 seconds, max 3 attempts
                if (!this._retryCount) this._retryCount = 0;
                this._retryCount++;
                if (this._retryCount <= 3) {
                    setTimeout(() => bmiFetch(url, body).then(resolve).catch(reject), 10000);
                } else {
                    reject(new Error('BMI connection failed after 3 retries'));
                }
            }
        });
    });
}

// FCLM (same-origin via fetch)
async function fclmFetch(url) {
    try {
        const response = await fetch(url, { headers: { 'Accept': 'application/json' } });
        if (response.status === 401 || response.redirected) {
            showNotification('Sesja FCLM wygasła — odśwież stronę', 'error');
            throw new Error('AUTH_EXPIRED');
        }
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        if (error.message !== 'AUTH_EXPIRED') {
            showNotification('FCLM niedostępny — retry za 30s', 'warning');
        }
        throw error;
    }
}
```

### Hierarchia błędów

| Źródło | Typ błędu | Komunikat | Akcja |
|---|---|---|---|
| BMI | 401 / SSO redirect | "Sesja BMI wygasła — odśwież bmi.amazon.com" | Czerwona notyfikacja, stop fetching |
| BMI | Network error | "Błąd połączenia z BMI — sprawdź sieć" | Retry po 10s, max 3 próby |
| BMI | HTTP 4xx/5xx | "BMI HTTP {code}" | Żółta notyfikacja, retry po 10s |
| BMI | Invalid JSON | "Nieprawidłowa odpowiedź BMI" | Log do console, skip |
| FCLM | 401 / redirect | "Sesja FCLM wygasła — odśwież stronę" | Czerwona notyfikacja, stop live |
| FCLM | Network error | "FCLM niedostępny — retry za 30s" | Countdown timer, retry co 30s |
| FCLM | HTTP 4xx/5xx | "FCLM HTTP {code}" | Żółta notyfikacja, retry co 30s |
| GM_setValue | QuotaExceeded | "Brak miejsca na ustawienia" | Fallback do in-memory |
| Notification API | Permission denied | (silent) | Fallback do in-page toast only |

### Notyfikacje UI

```javascript
// Toast notification system (same pattern as P2R)
function showNotification(message, type = 'info') {
    // type: 'info' (blue), 'warning' (orange), 'error' (red), 'success' (green)
    const toast = document.createElement('div');
    toast.className = `idm-toast idm-toast-${type}`;
    toast.textContent = message;
    document.getElementById('idm-overlay').appendChild(toast);
    setTimeout(() => toast.remove(), 5000);
}
```

## Właściwości poprawności (Correctness Properties)

*Właściwość (property) to cecha lub zachowanie, które powinno być prawdziwe we wszystkich poprawnych wykonaniach systemu.*

### Property 1: Process Group deduplication

*For any* set of FCLM worker records where the same login appears in multiple function IDs within a single Process_Group, the `deduplicateWorkers()` function should return exactly one entry per unique login, and the total count of deduplicated workers should be less than or equal to the input count.

**Validates: Requirements 8.3**

### Property 2: Function ID 4300008655 disambiguation

*For any* worker appearing in function ID 4300008655, if the worker also appears in any other Pack SM function ID (1673986214174, 4300000109, 4300000162, 4300008654, 4300008653, 4300032977), the worker should be classified as "Pack SM"; otherwise the worker should be classified as "Pack P2R".

**Validates: Requirements 8.4, Process Groups table**

### Property 3: Shift detection time boundaries

*For any* time value, `getCurrentShift()` should return "day" for times in [7:00, 17:30), "night" for times in [18:30, 5:00), and "between" for times in [5:00, 7:00) or [17:30, 18:30). The three categories should be mutually exclusive and collectively exhaustive (every minute of the day maps to exactly one category).

**Validates: Requirements 6.1, 6.2**

### Property 4: Break time classification

*For any* time value and shift type, `isBreakTime(time, shiftType)` should return true if and only if the time falls within one of the defined break windows for that shift type. Day shift has exactly 3 break windows totaling 60 minutes; night shift has exactly 3 break windows totaling 60 minutes.

**Validates: Requirements 6.3, 6.4**

### Property 5: Offender table ordering

*For any* set of employee idle time data, the Offender_Table should display exactly min(15, totalEmployees) rows, sorted by meanDurationMs in strictly descending order (row[i].meanDurationMs >= row[i+1].meanDurationMs for all i).

**Validates: Requirements 4.1**

### Property 6: Severity color mapping consistency

*For any* idle duration value in minutes, the severity color should be: green (#27ae60) if value < 3, orange (#f39c12) if 3 <= value < 6, red (#e74c3c) if value >= 6. This mapping should be consistent across all UI components (Offender_Table, Shift_Chart, Heatmap, Scorecard).

**Validates: Requirements 1.7, 4.3, 5.4, 7.2, 13.3**

### Property 7: Alert threshold ordering

*For any* configured thresholds, the warning threshold should always be strictly less than the critical threshold (warningThreshold < criticalThreshold). If a user attempts to set warning >= critical, the system should reject the change.

**Validates: Requirements 15.1**

### Property 8: Idle wave detection threshold

*For any* pair of consecutive FCLM scans, an idle wave should be triggered if and only if the number of newly idle workers exceeds min(IDLE_WAVE_MIN_WORKERS, activeWorkforce * IDLE_WAVE_PCT). Break-related waves (during break windows) should have severity "orange"; unexpected waves should have severity "red".

**Validates: Requirements 11.2, 11.4**

### Property 9: Trend calculation symmetry

*For any* pair of period values (current, previous), the trend direction should be: "down" (improvement) if current < previous * (1 - TREND_INSIGNIFICANT_PCT), "up" (deterioration) if current > previous * (1 + TREND_INSIGNIFICANT_PCT), "flat" otherwise. The percentage change should equal (current - previous) / previous * 100.

**Validates: Requirements 14.1, 14.2**

### Property 10: Anomaly detection — hourly

*For any* hourly idle time value and its corresponding 7-day rolling average and standard deviation, the value should be flagged as anomaly if and only if |value - mean| > ANOMALY_STD_DEV_THRESHOLD * stdDev. The deviation magnitude in the anomaly report should equal (value - mean) / stdDev.

**Validates: Requirements 20.1, 20.2**

### Property 11: Settings persistence round-trip

*For any* valid Settings object, saving it via `SettingsStore.save(settings)` and then loading via `SettingsStore.load()` should return an object deeply equal to the original. No data should be lost or corrupted during the GM_setValue/GM_getValue round-trip.

**Validates: Requirements 17.1, 17.2, 17.3**

### Property 12: Break compliance calculation

*For any* worker's idle time during a break window, the overrun should equal max(0, actualIdleDuration - scheduledBreakDuration). A worker should be flagged as "Extended Break" if overrun > 5 minutes, and "Break Violation" if overrun > 15 minutes. These categories should be mutually exclusive (violation supersedes extended).

**Validates: Requirements 16.1, 16.2, 16.3**

### Property 13: Date range calculation

*For any* period selection ("Dziś", "Wczoraj", "Ostatnie 7 dni", "Ostatnie 4 tygodnie"), the `getDateRange()` function should return a startDate and endDate where startDate < endDate, both are valid ISO date strings, and the range covers exactly the expected number of days (1, 1, 7, or 28 respectively).

**Validates: Requirements 2.1**

## Strategia testowania

### Podejście

Skrypt Tampermonkey to vanilla JS bez modułów — testowanie wymaga ekstrakcji logiki biznesowej do czystych funkcji, które można testować w Node.js. UI testing manualny (skrypt działa tylko w przeglądarce z Tampermonkey).

### Biblioteka PBT

**fast-check** (JavaScript) — property-based testing library dla Node.js.

Konfiguracja: minimum 100 iteracji per test (`{ numRuns: 100 }`).

### Struktura testów

```
Idle Time/
├── idle-time-monitor.user.js       # główny skrypt Tampermonkey
├── src/
│   ├── logic.js                     # wyekstrahowana logika biznesowa (testowalna)
│   └── logic.test.js                # testy jednostkowe + property-based
├── test/
│   ├── properties.test.js           # testy właściwości (fast-check)
│   └── unit.test.js                 # testy jednostkowe (vitest/jest)
└── package.json                     # devDependencies: vitest, fast-check
```

### Wyekstrahowane funkcje do testowania

Logika biznesowa wyekstrahowana z głównego skryptu do `src/logic.js` jako czyste funkcje:

```javascript
// Testowalne czyste funkcje (bez DOM, bez GM_*, bez fetch)
module.exports = {
    // Shift detection
    getCurrentShift(hour, minute),
    isBreakTime(hour, minute, shiftType),
    getShiftBounds(shiftType),
    
    // Process group logic
    deduplicateWorkers(workers),
    disambiguateSharedId(workerLogin, allGroupData),
    classifyWorkerToGroup(functionId, otherFunctionIds),
    
    // Severity & thresholds
    getSeverityColor(durationMin),
    checkAlertLevel(durationMin, warningThreshold, criticalThreshold),
    
    // Offender sorting
    sortOffenders(employees, maxCount),
    
    // Trend calculation
    calculateTrendChange(current, previous, insignificantPct),
    
    // Anomaly detection
    calcRollingStats(values),
    detectHourlyAnomaly(value, mean, stdDev, threshold),
    
    // Break compliance
    calculateBreakOverrun(actualIdleMs, scheduledBreakMs),
    classifyBreakCompliance(overrunMin),
    
    // Wave detection
    detectIdleWave(currentIdleCount, previousIdleCount, activeCount, minWorkers, pctThreshold),
    classifyWaveCause(timestamp, shiftType, breaks),
    
    // Date range
    getDateRange(period, referenceDate),
    
    // Filter building
    buildBMIFilter(field, values),
    buildBMIRequestBody(startDate, endDate, filters, buckets),
};
```

### Testy właściwości (property-based)

```javascript
import { fc } from 'fast-check';
import { describe, it, expect } from 'vitest';
import * as logic from '../src/logic.js';

// Feature: idle-time-monitor, Property 1: Process Group deduplication
describe('Property 1: deduplication', () => {
    it('should return unique logins only', () => {
        fc.assert(fc.property(
            fc.array(fc.record({
                login: fc.stringOf(fc.constantFrom('a','b','c','d','e'), { minLength: 1, maxLength: 3 }),
                functionId: fc.constantFrom('4300018936', '4300000184'),
                status: fc.constantFrom('active', 'idle'),
            }), { minLength: 0, maxLength: 20 }),
            (workers) => {
                const result = logic.deduplicateWorkers(workers);
                const logins = result.map(w => w.login);
                return new Set(logins).size === logins.length;
            }
        ), { numRuns: 100 });
    });
});

// Feature: idle-time-monitor, Property 3: Shift detection boundaries
describe('Property 3: shift detection', () => {
    it('every minute maps to exactly one shift', () => {
        fc.assert(fc.property(
            fc.integer({ min: 0, max: 23 }),
            fc.integer({ min: 0, max: 59 }),
            (hour, minute) => {
                const shift = logic.getCurrentShift(hour, minute);
                return ['day', 'night', 'between'].includes(shift);
            }
        ), { numRuns: 200 });
    });
});

// Feature: idle-time-monitor, Property 5: Offender ordering
describe('Property 5: offender ordering', () => {
    it('should be sorted descending by meanDurationMs', () => {
        fc.assert(fc.property(
            fc.array(fc.record({
                login: fc.hexaString({ minLength: 4, maxLength: 8 }),
                meanDurationMs: fc.integer({ min: 0, max: 3600000 }),
            }), { minLength: 0, maxLength: 50 }),
            (employees) => {
                const result = logic.sortOffenders(employees, 15);
                if (result.length <= 1) return true;
                for (let i = 0; i < result.length - 1; i++) {
                    if (result[i].meanDurationMs < result[i + 1].meanDurationMs) return false;
                }
                return result.length <= 15;
            }
        ), { numRuns: 100 });
    });
});
```

### Testy jednostkowe

```javascript
// Concrete examples and edge cases
describe('Shift detection', () => {
    it('7:00 is day shift', () => expect(logic.getCurrentShift(7, 0)).toBe('day'));
    it('17:29 is day shift', () => expect(logic.getCurrentShift(17, 29)).toBe('day'));
    it('17:30 is between shifts', () => expect(logic.getCurrentShift(17, 30)).toBe('between'));
    it('18:30 is night shift', () => expect(logic.getCurrentShift(18, 30)).toBe('night'));
    it('4:59 is night shift', () => expect(logic.getCurrentShift(4, 59)).toBe('night'));
    it('5:00 is between shifts', () => expect(logic.getCurrentShift(5, 0)).toBe('between'));
    it('6:59 is between shifts', () => expect(logic.getCurrentShift(6, 59)).toBe('between'));
});

describe('Severity colors', () => {
    it('2.9 min → green', () => expect(logic.getSeverityColor(2.9)).toBe('#27ae60'));
    it('3.0 min → orange', () => expect(logic.getSeverityColor(3.0)).toBe('#f39c12'));
    it('5.9 min → orange', () => expect(logic.getSeverityColor(5.9)).toBe('#f39c12'));
    it('6.0 min → red', () => expect(logic.getSeverityColor(6.0)).toBe('#e74c3c'));
});

describe('Disambiguation 4300008655', () => {
    it('only 4300008655 → Pack P2R', () => {
        expect(logic.classifyWorkerToGroup('4300008655', [])).toBe('Pack P2R');
    });
    it('4300008655 + 4300000109 → Pack SM', () => {
        expect(logic.classifyWorkerToGroup('4300008655', ['4300000109'])).toBe('Pack SM');
    });
});

describe('Break compliance', () => {
    it('0 min overrun → on-time', () => expect(logic.classifyBreakCompliance(0)).toBe('on_time'));
    it('6 min overrun → extended', () => expect(logic.classifyBreakCompliance(6)).toBe('extended'));
    it('16 min overrun → violation', () => expect(logic.classifyBreakCompliance(16)).toBe('violation'));
});
```

### Uruchomienie testów

```bash
# Instalacja
cd "Idle Time" && npm install

# Wszystkie testy
npx vitest run

# Tylko property-based
npx vitest run test/properties.test.js

# Tylko unit
npx vitest run test/unit.test.js

# Watch mode (development)
npx vitest
```
