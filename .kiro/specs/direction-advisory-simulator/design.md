# Design Document — Direction Advisory Simulator

## Overview

Direction Advisory Simulator to przeglądarkowa aplikacja HTML/JS (vanilla JS, analogicznie do `dea-report/`) służąca do symulacji i walidacji advisory kierunków (direction/route/stacking filter) na site KTW3.

Aplikacja rozwiązuje trzy kluczowe problemy:
1. **Mapowanie nazw kierunków** — różne systemy (SKEDS, CRISP, SSP, STEM) używają różnych nazw dla tych samych kierunków
2. **Symulacja "what-if"** — weryfikacja czy dodanie nowego kierunku w danej godzinie nie naruszy ograniczeń operacyjnych
3. **Monitoring ograniczeń** — wizualizacja aktualnego stanu vs limity (max loads/h, max CPT/h, max chutów)

Źródła danych:
- **Istniejące MCP bridges**: SSP, STEM, Foresight, Vinyaas
- **Nowe MCP bridges do zbudowania**: QuickSight (constrainty), SKEDS (harmonogram kierunków)
- **localStorage**: konfiguracja, mapowania, historia symulacji

Stos technologiczny:
- Frontend: HTML + CSS + vanilla JS (ES modules bundlowane do jednego pliku, wzorzec z `dea-report/`)
- MCP bridges: Python + `mcp` + `httpx` + `browser-cookie3` (wzorzec Session Bridge)
- Testy: vitest + fast-check (property-based testing)
- Persistence: localStorage (JSON)

## Architecture

### Architektura wysokopoziomowa

```mermaid
graph TB
    subgraph Browser["Przeglądarka (file://)"]
        UI["UI Layer<br/>index.html + CSS"]
        AppEntry["app-entry.js<br/>(bundled)"]
        
        subgraph Modules["Moduły JS"]
            Config["constraint-config.js<br/>Zarządzanie ograniczeniami"]
            DirMap["direction-map.js<br/>Mapowanie nazw"]
            Dashboard["dashboard.js<br/>Monitor stanu"]
            Simulator["simulator.js<br/>Symulacja what-if"]
            Timeline["timeline.js<br/>Oś czasu godzinowa"]
            Report["report.js<br/>Generowanie raportów"]
            Export["export.js<br/>Eksport CSV/JSON/HTML"]
        end
        
        MCPClient["mcp-client.js<br/>Warstwa komunikacji MCP"]
        Storage["storage.js<br/>localStorage wrapper"]
    end
    
    subgraph MCP["MCP Bridges (Python)"]
        SSP["SSP Bridge<br/>(istniejący)"]
        STEM["STEM Bridge<br/>(istniejący)"]
        Foresight["Foresight Bridge<br/>(istniejący)"]
        Vinyaas["Vinyaas Bridge<br/>(istniejący)"]
        QuickSight["QuickSight Bridge<br/>(NOWY)"]
        SKEDS["SKEDS Bridge<br/>(NOWY)"]
    end
    
    subgraph Systems["Systemy Amazon"]
        SSPSys["SSP API"]
        STEMSys["STEM GraphQL"]
        ForesightSys["Foresight API"]
        VinyaasSys["Vinyaas API"]
        QSSys["QuickSight Dashboard"]
        SKEDSSys["SKEDS Portal"]
    end
    
    UI --> AppEntry
    AppEntry --> Modules
    Modules --> MCPClient
    Modules --> Storage
    MCPClient --> MCP
    SSP --> SSPSys
    STEM --> STEMSys
    Foresight --> ForesightSys
    Vinyaas --> VinyaasSys
    QuickSight --> QSSys
    SKEDS --> SKEDSSys
```

### Przepływ danych

```mermaid
sequenceDiagram
    participant U as Operator
    participant UI as UI Layer
    participant D as Dashboard
    participant S as Simulator
    participant MCP as MCP Client
    participant SSP as SSP Bridge
    participant STEM as STEM Bridge
    participant FS as Foresight Bridge
    
    U->>UI: Klik "Odśwież dane"
    UI->>D: refreshData()
    
    par Równoległe pobieranie
        D->>MCP: fetchSSP()
        MCP->>SSP: ssp_get_outbound_loads
        SSP-->>MCP: loads data
        
        D->>MCP: fetchSTEM()
        MCP->>STEM: stem_get_sortation_rules
        STEM-->>MCP: rules data
        
        D->>MCP: fetchForesight()
        MCP->>FS: foresight_projections
        FS-->>MCP: projections data
    end
    
    MCP-->>D: aggregated data
    D->>D: computeHourlyMetrics()
    D->>D: validateConstraints()
    D->>UI: render(metrics, violations)
    
    U->>UI: Dodaj kierunek do symulacji
    UI->>S: addSimulatedDirection()
    S->>S: computeSimulatedState()
    S->>S: validateConstraints()
    S->>UI: render(simulated vs actual)
```

### Struktura katalogów

```
direction-advisory-simulator/
├── index.html                    # Główny plik HTML z UI
├── css/
│   └── style.css                 # Style CSS
├── js/
│   ├── app-entry.js              # Entry point — re-eksport modułów
│   ├── das-bundle.js             # Zbundlowany plik (do użycia z file://)
│   ├── mcp-client.js             # Warstwa komunikacji z MCP
│   ├── storage.js                # localStorage wrapper
│   ├── constraint-config.js      # Zarządzanie ograniczeniami
│   ├── direction-map.js          # Mapowanie nazw kierunków
│   ├── dashboard.js              # Monitor stanu + metryki
│   ├── simulator.js              # Symulacja what-if
│   ├── timeline.js               # Oś czasu godzinowa
│   ├── report.js                 # Generowanie raportów HTML
│   └── export.js                 # Eksport CSV/JSON/HTML
├── tests/
│   ├── constraint-config.test.js
│   ├── direction-map.test.js
│   ├── simulator.test.js
│   ├── dashboard.test.js
│   └── fixtures/
│       └── sample-data.js
├── package.json
└── vitest.config.js
```

## Components and Interfaces

### 1. `storage.js` — localStorage Wrapper

Centralna warstwa persystencji. Wszystkie moduły zapisują/odczytują dane przez ten wrapper.

```javascript
// storage.js — API
export const STORAGE_KEYS = {
  CONSTRAINT_CONFIG: 'das_constraint_config',
  CONSTRAINT_PRESETS: 'das_constraint_presets',
  DIRECTION_MAP: 'das_direction_map',
  SIMULATION_HISTORY: 'das_simulation_history',
  LAST_REFRESH: 'das_last_refresh',
  CACHED_STATE: 'das_cached_state',
  APP_SETTINGS: 'das_app_settings',
};

export function loadJSON(key, defaultValue = null) { /* ... */ }
export function saveJSON(key, value) { /* ... */ }
export function removeKey(key) { /* ... */ }
export function exportAll() { /* ... */ }  // eksport całego stanu
export function importAll(json) { /* ... */ }  // import stanu
```

### 2. `constraint-config.js` — Zarządzanie ograniczeniami

Moduł odpowiedzialny za CRUD ograniczeń operacyjnych, walidację wartości, presety i integrację z QuickSight.

```javascript
// constraint-config.js — API

/** Zakresy walidacji per parametr */
export const PARAM_RANGES = {
  max_loads_per_hour:  { min: 1,  max: 50,  default: 8 },
  max_cpts_per_hour:   { min: 1,  max: 30,  default: 6 },
  max_chutes_in_use:   { min: 10, max: 300, default: 120 },
};

/** Domyślne wartości dla symulacji nowego kierunku */
export const DIRECTION_DEFAULTS = {
  loads: 1,
  cpts: 1,
  chutes: 2,
};

export function loadConfig() → ConstraintConfig { /* ... */ }
export function saveConfig(config) → { ok, errors } { /* ... */ }
export function validateParam(name, value) → { valid, error } { /* ... */ }
export function resetToDefaults() → ConstraintConfig { /* ... */ }

// Presety
export function loadPresets() → Preset[] { /* ... */ }
export function savePreset(name, config) → Preset { /* ... */ }
export function deletePreset(id) → void { /* ... */ }
export function applyPreset(id) → ConstraintConfig { /* ... */ }

// Eksport/Import
export function exportConfig() → string { /* ... */ }
export function importConfig(json) → { ok, config, errors } { /* ... */ }
```

### 3. `direction-map.js` — Mapowanie nazw kierunków

Słownik mapujący nazwy kierunków między systemami. Obsługuje CRUD, wyszukiwanie, auto-discovery i eksport/import.

```javascript
// direction-map.js — API

export function loadMap() → DirectionEntry[] { /* ... */ }
export function saveMap(entries) → void { /* ... */ }

// CRUD
export function addEntry(entry) → DirectionEntry { /* ... */ }
export function updateEntry(id, fields) → DirectionEntry { /* ... */ }
export function deleteEntry(id) → void { /* ... */ }

// Wyszukiwanie
export function searchDirections(query) → SearchResult[] { /* ... */ }
export function findByField(field, value) → DirectionEntry | null { /* ... */ }
export function getUnmappedEntries() → DirectionEntry[] { /* ... */ }

// Auto-discovery
export function mergeFromSTEM(stemRules) → { added, updated, unchanged } { /* ... */ }
export function mergeFromVinyaas(stackingFilters) → { added, updated, unchanged } { /* ... */ }
export function mergeFromSSP(routes) → { added, updated, unchanged } { /* ... */ }
export function detectNewDirections(sspRoutes, stemFilters) → string[] { /* ... */ }

// Eksport/Import
export function exportMap(format) → string { /* ... */ }  // 'json' | 'csv'
export function importMap(json) → { ok, entries, errors } { /* ... */ }
```

### 4. `mcp-client.js` — Warstwa komunikacji MCP

Abstrakcja nad wywołaniami MCP. Obsługuje timeout, fallback na ręczne dane, logowanie.

```javascript
// mcp-client.js — API

export const MCP_SOURCES = {
  SSP: 'ssp',
  STEM: 'stem',
  FORESIGHT: 'foresight',
  VINYAAS: 'vinyaas',
  QUICKSIGHT: 'quicksight',
  SKEDS: 'skeds',
};

export function configureMCP(options) → void { /* timeout, fallbackMode */ }

// Wywołania MCP (zwracają Promise)
export async function fetchSSPLoads(params) → SSPLoadsResult { /* ... */ }
export async function fetchSSPGateDirections(params) → GateDirectionsResult { /* ... */ }
export async function fetchSSPSummary() → SSPSummaryResult { /* ... */ }
export async function fetchSTEMRules(params) → STEMRulesResult { /* ... */ }
export async function fetchSTEMSummary() → STEMSummaryResult { /* ... */ }
export async function fetchForesightProjections(params) → ForesightResult { /* ... */ }
export async function fetchForesightSFStats(params) → SFStatsResult { /* ... */ }
export async function fetchVinyaasStackingFilters() → StackingFiltersResult { /* ... */ }
export async function fetchQuickSightConstraints() → QuickSightResult { /* ... */ }
export async function fetchSKEDSSchedule(params) → SKEDSResult { /* ... */ }

// Fallback — ręczne wklejanie danych
export function setManualData(source, jsonData) → void { /* ... */ }
export function getLastRefreshTimestamps() → Record<string, string> { /* ... */ }
```

### 5. `dashboard.js` — Monitor stanu

Agreguje dane z wielu źródeł, oblicza metryki per godzina, waliduje ograniczenia.

```javascript
// dashboard.js — API

export async function refreshAllData() → DashboardState { /* ... */ }
export function computeHourlyMetrics(sspData, stemData, foresightData) → HourlySlot[] { /* ... */ }
export function validateConstraints(slots, config) → ValidationResult { /* ... */ }
export function getConstraintStatus(value, limit) → 'green' | 'yellow' | 'red' { /* ... */ }
export function detectNewDirections(sspData, stemData, directionMap) → Alert[] { /* ... */ }
export function getMetricsSummary(slots) → MetricsSummary { /* ... */ }
```

### 6. `simulator.js` — Symulacja what-if

Silnik symulacji. Dodaje/usuwa kierunki, oblicza nowy stan, porównuje z ograniczeniami.

```javascript
// simulator.js — API

export function createSimulation() → Simulation { /* ... */ }
export function addDirection(sim, direction) → Simulation { /* ... */ }
export function removeDirection(sim, directionId) → Simulation { /* ... */ }
export function computeSimulatedState(sim, baseState, config) → SimulatedState { /* ... */ }
export function validateSimulation(simState, config) → SimulationResult { /* ... */ }
export function resetSimulation() → Simulation { /* ... */ }

// Batch simulation
export function addMultipleDirections(sim, directions) → Simulation { /* ... */ }

// Estymacja
export function estimateDirectionRequirements(direction, historicalData) → DirectionEstimate { /* ... */ }

// Historia
export function saveSimulationToHistory(sim, result) → void { /* ... */ }
export function loadSimulationHistory() → SimulationRecord[] { /* ... */ }
export function loadSimulationFromHistory(id) → Simulation { /* ... */ }
export function deleteSimulationFromHistory(id) → void { /* ... */ }
export function clearSimulationHistory() → void { /* ... */ }
```

### 7. `timeline.js` — Oś czasu godzinowa

Renderowanie osi czasu 24h i widoku 3-dniowego.

```javascript
// timeline.js — API

export function renderDayTimeline(container, slots, config, simulation) → void { /* ... */ }
export function renderMultiDayTimeline(container, daySlots, config) → void { /* ... */ }
export function aggregateTo4HourBlocks(slots) → Block4H[] { /* ... */ }
export function getSlotColor(slot, config) → 'green' | 'yellow' | 'red' { /* ... */ }
export function renderTooltip(slot) → string { /* ... */ }
```

### 8. `report.js` — Generowanie raportów

Generowanie raportu HTML z walidacją ograniczeń.

```javascript
// report.js — API

export function generateConstraintReport(state, config, simulation) → string { /* ... */ }
export function copyReportToClipboard(html) → Promise<void> { /* ... */ }
export function saveReportAsFile(html, filename) → void { /* ... */ }
```

### 9. `export.js` — Eksport danych

Eksport danych w formatach CSV, JSON, HTML.

```javascript
// export.js — API

export function exportMetricsCSV(slots, siteCode, date) → string { /* ... */ }
export function exportSimulationCSV(baseSlots, simSlots, siteCode, date) → string { /* ... */ }
export function exportDirectionMapCSV(entries) → string { /* ... */ }
export function exportDirectionMapJSON(entries) → string { /* ... */ }
export function downloadFile(content, filename, mimeType) → void { /* ... */ }
export function generateFilename(type, siteCode, date, extension) → string { /* ... */ }
```

### 10. QuickSight MCP Bridge (NOWY — Python)

```python
# mcp_bridge_quicksight.py — nowy MCP bridge

# Wzorzec: Session Bridge (cookies z Firefox)
# Base URL: QuickSight embedding URL lub API endpoint
# Auth: cookies z aktywnej sesji Amazon (browser-cookie3)
# Deps: mcp, httpx, browser-cookie3, beautifulsoup4

# Tools:
# - quicksight_get_constraints: pobiera constrainty z dashboardu
#   Input: { site_code: str, dashboard_id?: str }
#   Output: { max_loads_per_hour, max_cpts_per_hour, max_chutes_in_use, source_dashboard, fetch_timestamp }
```

Struktura bridge'a QuickSight:

```mermaid
graph LR
    A["Kiro MCP Client"] --> B["mcp_bridge_quicksight.py"]
    B --> C["_get_cookies_from_browser()"]
    C --> D["Firefox cookies<br/>.amazon.com"]
    B --> E["_fetch_dashboard_data()"]
    E --> F["QuickSight<br/>Embedding API"]
    F --> G["Dashboard HTML/JSON"]
    B --> H["_parse_constraints()"]
    H --> I["Extracted values:<br/>max_loads, max_cpts, max_chutes"]
```

### 11. SKEDS MCP Bridge (NOWY — Python)

```python
# mcp_bridge_skeds.py — nowy MCP bridge

# Wzorzec: Session Bridge (cookies z Firefox)
# Base URL: SKEDS portal URL
# Auth: cookies z aktywnej sesji Amazon (browser-cookie3)
# Deps: mcp, httpx, browser-cookie3, beautifulsoup4

# Tools:
# - skeds_get_schedule: pobiera harmonogram kierunków
#   Input: { site_code: str, date_start?: str, date_end?: str }
#   Output: [ { direction_name, start_datetime, end_datetime, planned_loads, status } ]
#
# - skeds_get_directions: pobiera listę znanych kierunków w SKEDS
#   Input: { site_code: str }
#   Output: [ { direction_name, destination, carrier, frequency } ]
```

Struktura bridge'a SKEDS:

```mermaid
graph LR
    A["Kiro MCP Client"] --> B["mcp_bridge_skeds.py"]
    B --> C["_get_cookies_from_browser()"]
    C --> D["Firefox cookies<br/>.amazon.com"]
    B --> E["_fetch_schedule()"]
    E --> F["SKEDS Portal<br/>API / HTML"]
    F --> G["Schedule data"]
    B --> H["_parse_schedule()"]
    H --> I["Parsed directions:<br/>name, time, loads"]
```

## Data Models

### ConstraintConfig

```javascript
/**
 * Konfiguracja ograniczeń operacyjnych site'u.
 * Przechowywana w localStorage pod kluczem 'das_constraint_config'.
 */
const ConstraintConfig = {
  max_loads_per_hour: 8,       // 1-50, domyślnie 8
  max_cpts_per_hour: 6,        // 1-30, domyślnie 6
  max_chutes_in_use: 120,      // 10-300, domyślnie 120
  direction_defaults: {
    loads: 1,                   // domyślna liczba loadów dla nowego kierunku
    cpts: 1,                    // domyślna liczba CPT
    chutes: 2,                  // domyślna liczba chutów
  },
  last_quicksight_fetch: null,  // ISO timestamp ostatniego pobrania z QS
  last_preset_id: null,         // ID ostatnio używanego presetu
};
```

### ConstraintPreset

```javascript
/**
 * Preset konfiguracji ograniczeń.
 * Lista presetów w localStorage pod kluczem 'das_constraint_presets'.
 */
const ConstraintPreset = {
  id: 'uuid-v4',
  name: 'Normal Day',           // nazwa presetu
  config: { /* ConstraintConfig */ },
  created_at: '2025-07-15T10:00:00Z',
  updated_at: '2025-07-15T10:00:00Z',
};
```

### DirectionEntry

```javascript
/**
 * Wpis w mapie kierunków — mapowanie nazw między systemami.
 * Lista wpisów w localStorage pod kluczem 'das_direction_map'.
 */
const DirectionEntry = {
  id: 'uuid-v4',
  skeds_name: 'DAH1',                    // nazwa w SKEDS (może być null)
  crisp_name: 'Dachser Ottendorf',       // nazwa w CRISP (może być null)
  ssp_route: 'AMZL-DAH1-ND',            // route w SSP (może być null)
  stem_stacking_filter: 'AMZL-DAH1-ND', // stacking filter w STEM (może być null)
  display_name: 'Dachser Ottendorf',     // czytelna nazwa wyświetlana w UI
  source: 'manual',                       // 'manual' | 'auto-stem' | 'auto-vinyaas' | 'auto-ssp'
  created_at: '2025-07-15T10:00:00Z',
  updated_at: '2025-07-15T10:00:00Z',
};
```

### HourlySlot

```javascript
/**
 * Stan systemu w danej godzinie — metryki obliczone z danych SSP/STEM/Foresight.
 */
const HourlySlot = {
  hour: 10,                     // 0-23
  date: '2025-07-15',           // YYYY-MM-DD
  loads_count: 5,               // liczba loadów w tej godzinie
  cpts_count: 4,                // liczba unikalnych CPT
  chutes_in_use: 95,            // liczba chutów z przypisanym kierunkiem
  active_directions: [          // lista aktywnych kierunków
    { name: 'AMZL-DAH1-ND', loads: 2, chutes: 8 },
  ],
  loads_detail: [               // szczegóły loadów (do tooltip)
    { vr_id: 'VR123', route: 'AMZL-DAH1-ND', status: 'LOADING_IN_PROGRESS', cpt: '2025-07-15T14:00:00Z' },
  ],
  foresight: {                  // dane z Foresight (opcjonalne)
    sorter_capacity_pct: 72,
    wip_per_chute: { /* chute_label: wip_count */ },
  },
};
```

### Simulation

```javascript
/**
 * Stan aktywnej symulacji — lista dodanych/usuniętych kierunków.
 */
const Simulation = {
  id: 'uuid-v4',
  created_at: '2025-07-15T10:00:00Z',
  directions: [
    {
      id: 'uuid-v4',
      direction_name: 'NEW-ROUTE-X',
      display_name: 'Nowy kierunek X',
      hour_start: 10,           // godzina startu
      hour_end: 14,             // godzina końca
      loads: 2,                 // szacowana liczba loadów
      cpts: 1,                  // szacowana liczba CPT
      chutes: 4,                // szacowane wymagane chuty
      source: 'manual',         // 'manual' | 'skeds' | 'history'
    },
  ],
};
```

### SimulatedState

```javascript
/**
 * Wynik symulacji — stan bazowy + symulowany per godzina.
 */
const SimulatedState = {
  base_slots: [ /* HourlySlot[] — stan rzeczywisty */ ],
  simulated_slots: [ /* HourlySlot[] — stan po dodaniu kierunków */ ],
  violations: [
    {
      hour: 10,
      metric: 'loads_count',     // 'loads_count' | 'cpts_count' | 'chutes_in_use'
      actual_value: 9,
      limit: 8,
      exceeded_by: 1,
      is_simulated: true,        // true = naruszenie tylko w symulacji
    },
  ],
  result: 'FAIL',               // 'PASS' | 'FAIL'
};
```

### SimulationRecord

```javascript
/**
 * Zapis symulacji w historii.
 * Lista zapisów w localStorage pod kluczem 'das_simulation_history'.
 */
const SimulationRecord = {
  id: 'uuid-v4',
  timestamp: '2025-07-15T10:30:00Z',
  directions: [ /* SimulatedDirection[] */ ],
  result: 'FAIL',
  violations_count: 2,
  violations_summary: 'loads_count@10:00 (9>8), chutes_in_use@12:00 (125>120)',
};
```

### SKEDSDirection

```javascript
/**
 * Kierunek pobrany ze SKEDS — harmonogram planowanych kierunków.
 */
const SKEDSDirection = {
  direction_name: 'DAH1',
  start_datetime: '2025-07-16T08:00:00Z',
  end_datetime: '2025-07-16T16:00:00Z',
  planned_loads: 3,
  status: 'new',                // 'new' | 'mapped' | 'active'
  mapping_status: 'unmapped',   // 'unmapped' | 'mapped'
};
```

### Alert

```javascript
/**
 * Alert o nowym/niezmapowanym kierunku.
 */
const Alert = {
  id: 'uuid-v4',
  type: 'new_direction',        // 'new_direction' | 'mapping_suggestion'
  source: 'ssp',                // 'ssp' | 'stem' | 'skeds'
  direction_name: 'NEW-ROUTE-Y',
  message: 'Nowy kierunek wykryty: NEW-ROUTE-Y z SSP — dodaj mapowanie',
  timestamp: '2025-07-15T10:00:00Z',
  dismissed: false,
};
```

### DashboardState

```javascript
/**
 * Pełny stan dashboardu — agregat wszystkich danych.
 */
const DashboardState = {
  slots: [ /* HourlySlot[] */ ],
  config: { /* ConstraintConfig */ },
  simulation: { /* Simulation | null */ },
  alerts: [ /* Alert[] */ ],
  stem_summary: {
    total_chutes: 150,
    assigned_chutes: 95,
    free_chutes: 55,
    top_directions: [ { name: 'AMZL-DAH1-ND', chute_count: 12 } ],
  },
  gate_directions: [ /* { gate, route, status } */ ],
  refresh_timestamps: {
    ssp: '2025-07-15T10:00:00Z',
    stem: '2025-07-15T10:00:00Z',
    foresight: '2025-07-15T10:00:00Z',
  },
  errors: [ /* { source, message } */ ],
  selected_date: '2025-07-15',
  view_mode: '1day',            // '1day' | '3day'
};
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Constraint Validation Range

*For any* constraint parameter name (max_loads_per_hour, max_cpts_per_hour, max_chutes_in_use) and *for any* integer value, `validateParam(name, value)` SHALL return `{ valid: true }` if and only if the value is within the parameter's defined range (inclusive). Furthermore, `saveConfig()` with an out-of-range value SHALL leave the stored config unchanged.

**Validates: Requirements 1.3, 1.4**

### Property 2: Constraint Config Round-Trip

*For any* valid ConstraintConfig object (all values within defined ranges), exporting to JSON and then importing should produce an equivalent ConstraintConfig. Similarly, saving to localStorage and loading should produce an equivalent object.

**Validates: Requirements 1.2, 1.6**

### Property 3: Direction Entry Round-Trip

*For any* valid list of DirectionEntry objects, exporting to JSON and then importing should produce an equivalent list. Similarly, saving the map to localStorage and loading should preserve all entries with all fields intact.

**Validates: Requirements 2.3, 2.7**

### Property 4: Direction Search Completeness

*For any* DirectionEntry in the map and *for any* non-null field value of that entry (skeds_name, crisp_name, ssp_route, stem_stacking_filter, display_name), calling `searchDirections()` with that field value as query SHALL include that entry in the results.

**Validates: Requirements 2.4, 6.1**

### Property 5: Unmapped Detection and Entry Validation

*For any* DirectionEntry, `getUnmappedEntries()` SHALL include it if and only if at least one of the system name fields (skeds_name, crisp_name, ssp_route, stem_stacking_filter) is null. Additionally, `addEntry()` SHALL reject any entry where ALL name fields are null.

**Validates: Requirements 2.5, 2.8**

### Property 6: Auto-Discovery Merge Invariant

*For any* existing Direction_Name_Map with manually set fields and *for any* new data from STEM, Vinyaas, or SSP, calling the merge function SHALL: (a) add new entries for stacking filters not present in the map, (b) fill empty (null) fields in existing entries, and (c) NEVER overwrite fields that were manually set by the operator.

**Validates: Requirements 2.6, 8.2, 8.3, 8.4**

### Property 7: Constraint Status Classification

*For any* non-negative metric value and *for any* positive limit, `getConstraintStatus(value, limit)` SHALL return:
- `'green'` if value < 0.8 × limit
- `'yellow'` if 0.8 × limit ≤ value ≤ limit
- `'red'` if value > limit

Furthermore, `getSlotColor(slot, config)` SHALL return the color corresponding to the worst (most severe) metric status in that slot.

**Validates: Requirements 3.3, 3.4, 3.5, 4.4, 16.3**

### Property 8: Hourly Metrics Computation

*For any* valid set of SSP load data with CPT timestamps, `computeHourlyMetrics()` SHALL produce HourlySlots where: (a) `loads_count` for hour H equals the number of loads with CPT/SDT falling in hour H, (b) `cpts_count` equals the number of unique CPT values in hour H, and (c) the sum of `loads_count` across all hours equals the total number of input loads.

**Validates: Requirements 3.2, 9.2**

### Property 9: Simulation State Computation

*For any* base HourlySlot and *for any* SimulatedDirection overlapping that hour, `computeSimulatedState()` SHALL produce a simulated slot where: `simulated.loads_count = base.loads_count + direction.loads`, `simulated.cpts_count = base.cpts_count + direction.cpts`, `simulated.chutes_in_use = base.chutes_in_use + direction.chutes`. For any resulting violation, `exceeded_by` SHALL equal `actual_value - limit`.

**Validates: Requirements 5.1, 5.3**

### Property 10: Simulation PASS/FAIL Correctness

*For any* SimulatedState and *for any* ConstraintConfig, `validateSimulation()` SHALL return `'PASS'` if and only if for every simulated slot and every metric, the metric value does not exceed the corresponding limit in the config.

**Validates: Requirements 5.2**

### Property 11: Batch Simulation Commutativity

*For any* list of SimulatedDirections, adding them all at once via `addMultipleDirections()` SHALL produce the same SimulatedState as adding them one by one in any order via sequential `addDirection()` calls.

**Validates: Requirements 5.4**

### Property 12: Simulation Isolation

*For any* Simulation with added directions, the `base_slots` in the resulting SimulatedState SHALL be identical to the original base state (no mutation). After calling `resetSimulation()`, the simulated state SHALL equal the base state.

**Validates: Requirements 5.6, 5.7**

### Property 13: Simulation History Round-Trip and Capacity

*For any* SimulationRecord, saving to history and then loading should produce an equivalent record. Furthermore, *for any* sequence of N saves where N > 20, the history length SHALL never exceed 20 (oldest entries are evicted).

**Validates: Requirements 14.1, 14.2**

### Property 14: Direction Estimation from History

*For any* direction with N historical load records (N ≥ 1), `estimateDirectionRequirements()` SHALL return an estimate where `loads` equals the arithmetic mean of historical load counts (rounded to nearest integer).

**Validates: Requirements 15.3**

### Property 15: Four-Hour Block Aggregation

*For any* 4 consecutive HourlySlots, `aggregateTo4HourBlocks()` SHALL produce a block where `max_loads` equals the maximum `loads_count` among the 4 slots, `max_cpts` equals the maximum `cpts_count`, and `max_chutes` equals the maximum `chutes_in_use`.

**Validates: Requirements 16.2**

### Property 16: New Direction Detection

*For any* set of SSP routes and STEM stacking filters, `detectNewDirections()` SHALL return exactly those direction names that are NOT present in the Direction_Name_Map (not matching any of ssp_route or stem_stacking_filter fields).

**Validates: Requirements 19.1, 19.2**

### Property 17: Report Contains Violations

*For any* DashboardState with at least one constraint violation, `generateConstraintReport()` SHALL produce HTML containing: (a) the violation hour, (b) the violated metric name, (c) the actual value and limit. For simulated violations, the report SHALL contain the marker "(symulacja)".

**Validates: Requirements 7.1, 7.2, 7.3**

### Property 18: Export Filename Convention

*For any* export type, site code, and date, `generateFilename()` SHALL produce a string matching the pattern `{siteCode}_{type}_{YYYY-MM-DD}.{ext}` where the date component is a valid ISO date string.

**Validates: Requirements 17.4**

## Error Handling

### Strategia obsługi błędów

Aplikacja stosuje podejście **graceful degradation** — awaria jednego źródła danych nie blokuje działania całej aplikacji.

### Błędy MCP

| Źródło | Zachowanie przy błędzie | Fallback |
|--------|------------------------|----------|
| SSP | Ostrzeżenie "SSP niedostępny", kontynuacja | Dane z localStorage (ostatni znany stan) lub ręczne JSON |
| STEM | Ostrzeżenie "STEM niedostępny", kontynuacja | Dane z localStorage lub ręczne JSON |
| Foresight | Ostrzeżenie "Foresight niedostępny", kontynuacja | Dane z localStorage lub ręczne JSON |
| Vinyaas | Ostrzeżenie "Vinyaas niedostępny", kontynuacja | Dane z localStorage |
| QuickSight | Ostrzeżenie "QuickSight niedostępny — używam lokalnych wartości" | Wartości z localStorage |
| SKEDS | Ostrzeżenie "SKEDS niedostępny", ręczne wprowadzenie | Ręczne wprowadzenie harmonogramu |

### Błędy walidacji

- **Constraint Config**: wartości poza zakresem → komunikat błędu, wartość nie jest zapisywana, formularz zachowuje poprzednią wartość
- **Direction Map**: brak wymaganego pola → komunikat błędu, wpis nie jest dodawany
- **Simulation**: nieprawidłowe godziny (start > end) → komunikat błędu, kierunek nie jest dodawany
- **Import JSON**: nieprawidłowy format → komunikat błędu z opisem problemu, import anulowany

### Błędy localStorage

- **Quota exceeded**: ostrzeżenie z sugestią wyczyszczenia historii symulacji
- **Corrupted data**: reset do wartości domyślnych z ostrzeżeniem, stare dane logowane w konsoli
- **Brak dostępu**: tryb "session-only" bez persystencji (dane tracone po zamknięciu karty)

### Logowanie

Wszystkie wywołania MCP logowane w konsoli przeglądarki:
```
[DAS][SSP] ssp_get_outbound_loads — 1.2s — OK (45 loads)
[DAS][STEM] stem_get_sortation_rules — ERROR — timeout after 30s
[DAS][Foresight] foresight_projections — 0.8s — OK
```

Format: `[DAS][{source}] {tool_name} — {duration} — {status} ({details})`

### Timeout

- Domyślny timeout MCP: 30 sekund (konfigurowalny)
- Po timeout: traktowane jak błąd MCP (fallback na cached/manual data)
- Równoległe pobieranie: Promise.allSettled() — jeden timeout nie blokuje pozostałych

## Testing Strategy

### Podejście

Dual testing approach:
1. **Property-based tests** (fast-check) — weryfikacja uniwersalnych właściwości na losowych danych (min. 100 iteracji per property)
2. **Unit tests** (vitest) — konkretne przykłady, edge cases, integracja z mockami MCP

### Narzędzia

- **vitest** — test runner (zgodnie z wzorcem z `dea-report/`)
- **fast-check** — property-based testing (już w devDependencies `dea-report/`)
- **Mock MCP** — ręczne mocki odpowiedzi MCP (bez zewnętrznych bibliotek)

### Property-Based Tests

Każdy test property-based:
- Minimum **100 iteracji** (fast-check default)
- Komentarz referencyjny: `// Feature: direction-advisory-simulator, Property N: {title}`
- Generatory: custom arbitraries dla ConstraintConfig, DirectionEntry, HourlySlot, Simulation

Pliki testowe:
- `tests/constraint-config.test.js` — Properties 1, 2
- `tests/direction-map.test.js` — Properties 3, 4, 5, 6
- `tests/dashboard.test.js` — Properties 7, 8
- `tests/simulator.test.js` — Properties 9, 10, 11, 12, 13, 14
- `tests/timeline.test.js` — Property 15
- `tests/report.test.js` — Property 17
- `tests/export.test.js` — Property 18

### Unit Tests

Konkretne przykłady i edge cases:
- Domyślne wartości ConstraintConfig (Req 1.1, 1.5)
- Rendering osi czasu 24h (Req 4.1)
- Tooltip z detalami (Req 4.5)
- Fallback mode z ręcznymi danymi (Req 13.2)
- Timeout handling (Req 13.5)
- Usunięcie symulacji z historii (Req 14.4)
- Wartości domyślne dla nowego kierunku (Req 15.2)

### Integration Tests (z mockami MCP)

- Odświeżenie danych z SSP + STEM + Foresight (Req 3.1)
- Obsługa błędu jednego źródła (Req 3.6, 9.5, 10.5, 11.5)
- Auto-discovery z Vinyaas i STEM (Req 8.1)
- Pobieranie constraintów z QuickSight (Req 21.2)
- Pobieranie harmonogramu ze SKEDS (Req 22.2)

### Generatory (fast-check arbitraries)

```javascript
// Przykładowe generatory dla property-based tests

const arbConstraintConfig = fc.record({
  max_loads_per_hour: fc.integer({ min: 1, max: 50 }),
  max_cpts_per_hour: fc.integer({ min: 1, max: 30 }),
  max_chutes_in_use: fc.integer({ min: 10, max: 300 }),
});

const arbDirectionEntry = fc.record({
  id: fc.uuid(),
  skeds_name: fc.option(fc.string({ minLength: 1, maxLength: 50 })),
  crisp_name: fc.option(fc.string({ minLength: 1, maxLength: 100 })),
  ssp_route: fc.option(fc.string({ minLength: 1, maxLength: 50 })),
  stem_stacking_filter: fc.option(fc.string({ minLength: 1, maxLength: 50 })),
  display_name: fc.option(fc.string({ minLength: 1, maxLength: 100 })),
  source: fc.constantFrom('manual', 'auto-stem', 'auto-vinyaas', 'auto-ssp'),
});

const arbHourlySlot = fc.record({
  hour: fc.integer({ min: 0, max: 23 }),
  date: fc.date().map(d => d.toISOString().slice(0, 10)),
  loads_count: fc.integer({ min: 0, max: 50 }),
  cpts_count: fc.integer({ min: 0, max: 30 }),
  chutes_in_use: fc.integer({ min: 0, max: 300 }),
});

const arbSimulatedDirection = fc.record({
  direction_name: fc.string({ minLength: 1, maxLength: 50 }),
  hour_start: fc.integer({ min: 0, max: 23 }),
  loads: fc.integer({ min: 1, max: 10 }),
  cpts: fc.integer({ min: 1, max: 5 }),
  chutes: fc.integer({ min: 1, max: 20 }),
}).chain(dir => 
  fc.integer({ min: dir.hour_start, max: 23 }).map(end => ({
    ...dir, hour_end: end
  }))
);
```

### Pokrycie testami

| Moduł | Property Tests | Unit Tests | Integration Tests |
|-------|---------------|------------|-------------------|
| constraint-config.js | P1, P2 | defaults, presets | QuickSight mock |
| direction-map.js | P3, P4, P5, P6 | CRUD, edge cases | Vinyaas/STEM mock |
| dashboard.js | P7, P8 | rendering | SSP/STEM/Foresight mock |
| simulator.js | P9, P10, P11, P12, P13, P14 | edge cases | — |
| timeline.js | P15 | rendering | — |
| report.js | P17 | HTML structure | — |
| export.js | P18 | CSV format | — |
| mcp-client.js | — | timeout, fallback | all MCP mocks |
