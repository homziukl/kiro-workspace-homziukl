# Design Document — Car Approval Panels

## Overview

Rozszerzenie aplikacji CAR Standalone o dwa nowe panele informacyjne:

1. **Overloaded Chutes Panel** (`overloaded-panel.js`) — pozioma sekcja u góry widoku Dashboard, wyświetlająca chute'y z WIP powyżej konfigurowalnego progu. Dane z DataMerger (Foresight + STEM), odświeżane automatycznie co 60s. Kliknięcie na chute otwiera istniejący detail popup i kopiuje SF do schowka.

2. **Sort-Code Overview Panel** (`sortcode-panel.js`) — nowy pełnoekranowy widok dostępny z paska nawigacji ("📋 Sort Codes"). Tabela wszystkich stacking filtrów z STEM z informacją o przypisanych chute'ach, sort-code'ach z Vinyaas, wyszukiwaniem i filtrami. Kliknięcie na chute przełącza na Canvas Map i zoomuje.

Oba panele stosują istniejący dark theme (#1a1a2e background, #0f3460 headers, #333 borders, #fff text) i wzorce z `sf-panel.js` / `free-chute-panel.js`.

### Kluczowe decyzje projektowe

1. **Overloaded Panel jako komponent Dashboard** — nie osobny widok, lecz sekcja wewnątrz `dashboard-view.js`. Renderowany jako pierwszy element w `render()`, przed kolumnami chute'ów. Uzasadnienie: panel jest kontekstowo powiązany z Dashboard i powinien być widoczny bez przełączania widoków.

2. **Sort-Code Panel jako osobny widok** — rejestrowany w `app-init.js` jako czwarty widok obok Dashboard/Canvas/Monitor. Uzasadnienie: panel ma własny układ (tabela), własne źródła danych i nie pasuje do żadnego istniejącego widoku.

3. **Próg konfigurowalny przez StateStore** — `overloadedThreshold` w `StateStore.getSettings()` z domyślną wartością 150 (WIP > 150 = high/critical). Uzasadnienie: spójne z istniejącym wzorcem konfiguracji w Monitor → Config tab.

4. **Brak nowych providerów** — oba panele korzystają z istniejących DataMerger, StemProvider, VinyaasProvider. Uzasadnienie: dane już są dostępne, nie ma potrzeby duplikowania logiki pobierania.

## Architecture

### Diagram komponentów

```mermaid
graph TB
    subgraph "Status Bar (index.html)"
        VB1["📊 Dashboard"]
        VB2["🗺 Canvas Map"]
        VB3["⚙ Monitor"]
        VB4["📋 Sort Codes (NEW)"]
    end

    subgraph "Views"
        DV["dashboard-view.js"]
        CR["canvas-renderer.js"]
        OV["overlay-ui.js"]
        SCP["sortcode-panel.js (NEW)"]
    end

    subgraph "Panels (Dashboard sub-components)"
        OLP["overloaded-panel.js (NEW)"]
        FCP["free-chute-panel.js"]
    end

    subgraph "Data Layer"
        DM["data-merger.js"]
        SS["state-store.js"]
    end

    subgraph "Providers"
        FP["foresight-provider.js"]
        SP["stem-client.js"]
        VP["vinyaas-provider.js"]
        VSP["vista-provider.js"]
        GP["grafana-provider.js"]
    end

    VB1 --> DV
    VB2 --> CR
    VB3 --> OV
    VB4 --> SCP

    DV --> OLP
    DV --> FCP

    OLP --> DM
    OLP --> SS
    SCP --> SP
    SCP --> VP
    SCP --> DM

    DM --> FP
    DM --> SP
    DM --> VP
    DM --> VSP
    DM --> GP
```

### Diagram przepływu danych — Overloaded Panel

```mermaid
sequenceDiagram
    participant ChuteViz as ChuteVisualizer
    participant FP as ForesightProvider
    participant DM as DataMerger
    participant DV as DashboardView
    participant OLP as OverloadedPanel

    ChuteViz->>FP: fetch() [co 60s]
    FP-->>ChuteViz: dane WIP
    ChuteViz->>DM: merge(elements)
    DM-->>ChuteViz: merged Map
    ChuteViz->>DV: render()
    DV->>OLP: render(mergedData, settings)
    OLP-->>DV: HTML string (overloaded chutes)
    DV->>DV: render columns below
```

### Diagram przepływu danych — Sort-Code Panel

```mermaid
sequenceDiagram
    participant User
    participant AI as app-init.js
    participant SCP as SortCodePanel
    participant SP as StemProvider
    participant VP as VinyaasProvider

    User->>AI: click "📋 Sort Codes"
    AI->>SCP: init()
    SCP->>SP: _reservations (cached)
    SCP->>SP: _resources (cached)
    SCP->>VP: getInfoForChute() (cached)
    SCP->>SCP: buildDirectionTable()
    SCP->>SCP: render()

    User->>SCP: click "🔄 Refresh"
    SCP->>SP: fetch()
    SCP->>VP: fetch()
    SCP->>SCP: buildDirectionTable()
    SCP->>SCP: render()
```

## Components and Interfaces

### 1. `overloaded-panel.js` (NEW)

Moduł renderujący sekcję przeciążonych chute'ów u góry Dashboard.

```javascript
/**
 * overloaded-panel.js — Overloaded chutes alert section for Dashboard view.
 *
 * Renders a horizontal bar above the column grid showing chutes
 * with WIP above the configurable threshold.
 *
 * Exports:
 *   OverloadedPanel — { render, getHTML, bindEvents }
 */

export const OverloadedPanel = {
  /**
   * Generate HTML string for the overloaded chutes section.
   * Called by DashboardView.render() before column rendering.
   *
   * @param {Map<string, MergedChute>} merged — DataMerger merged chute map
   * @param {object} settings — StateStore settings (contains overloadedThreshold)
   * @returns {string} HTML string to insert at top of dashboard
   */
  getHTML(merged, settings) { /* ... */ },

  /**
   * Bind click events on overloaded chute cards.
   * Must be called after HTML is inserted into DOM.
   *
   * @param {HTMLElement} container — dashboard container element
   * @param {function} showDetailPopup — callback(mc, clientX, clientY)
   */
  bindEvents(container, showDetailPopup) { /* ... */ },
};
```

**Logika filtrowania:**
```javascript
function getOverloadedChutes(merged, threshold) {
  const overloaded = [];
  for (const [name, mc] of merged) {
    if (mc.wipCount !== null && mc.wipCount > threshold) {
      overloaded.push(mc);
    }
  }
  // Sort by WIP descending (most overloaded first)
  overloaded.sort((a, b) => b.wipCount - a.wipCount);
  return overloaded;
}
```

**Konfiguracja progu:**
- Klucz w StateStore: `settings.overloadedThreshold`
- Domyślna wartość: `150` (WIP > 150 = high/critical)
- Zmiana w Monitor → Config tab natychmiast odświeża panel

### 2. `sortcode-panel.js` (NEW)

Pełnoekranowy widok z tabelą kierunków i sort-code'ów.

```javascript
/**
 * sortcode-panel.js — Sort-Code Overview panel for CAR Standalone.
 *
 * Full-screen view showing all stacking filters from STEM
 * with assigned chutes, sort codes from Vinyaas, and search/filter.
 *
 * Exports:
 *   SortCodePanel — { init, render, refresh, destroy }
 */

export const SortCodePanel = {
  /**
   * Initialize the panel — create DOM container, wire events.
   */
  init() { /* ... */ },

  /**
   * Build direction table data from STEM and Vinyaas providers.
   * Pure function for testability.
   *
   * @param {Array} reservations — StemProvider._reservations
   * @param {Array} resources — StemProvider._resources
   * @param {Map|null} vinyaasMap — VinyaasProvider sort code map
   * @returns {Array<DirectionEntry>} sorted direction entries
   */
  buildDirectionTable(reservations, resources, vinyaasMap) { /* ... */ },

  /**
   * Filter direction entries by search term and active filter.
   *
   * @param {Array<DirectionEntry>} entries — all direction entries
   * @param {string} searchTerm — search query (case-insensitive substring)
   * @param {string} filter — 'all' | 'unassigned' | 'multi'
   * @returns {Array<DirectionEntry>} filtered entries
   */
  filterEntries(entries, searchTerm, filter) { /* ... */ },

  /**
   * Render the panel with current data.
   */
  render() { /* ... */ },

  /**
   * Trigger fresh fetch from STEM and Vinyaas, then re-render.
   */
  async refresh() { /* ... */ },

  /**
   * Destroy the panel — remove DOM, clean up listeners.
   */
  destroy() { /* ... */ },
};
```

**Struktura DirectionEntry:**
```javascript
/**
 * @typedef {object} DirectionEntry
 * @property {string} direction — stacking filter name (e.g. "AMZL-DAH1-ND")
 * @property {number} chuteCount — number of assigned chutes
 * @property {Array<string>} chutes — list of chute labels (e.g. ["F-A-001", "F-A-002"])
 * @property {string|null} containerType — from Vinyaas (e.g. "PALLET", "CART")
 * @property {Array<string>} sortCodes — associated sort codes from Vinyaas
 * @property {boolean} isUnassigned — true if chuteCount === 0
 */
```

### 3. Modyfikacje istniejących plików

#### `dashboard-view.js` — zmiany

1. Import `OverloadedPanel` z `./overloaded-panel.js`
2. W `render()`: wywołanie `OverloadedPanel.getHTML(merged, settings)` przed renderowaniem kolumn
3. W `_bindEvents()`: wywołanie `OverloadedPanel.bindEvents(container, _showDetailPopup)`
4. Import `StateStore` do odczytu `settings.overloadedThreshold`

#### `app-init.js` — zmiany

1. Import `SortCodePanel` z `./sortcode-panel.js`
2. Dodanie `'sortcodes'` do `_switchView()` switch
3. W `_switchView('sortcodes')`: `SortCodePanel.init()` + `SortCodePanel.render()`
4. W cleanup innych widoków: `SortCodePanel.destroy()`

#### `index.html` — zmiany

1. Dodanie nowego przycisku w status bar:
```html
<button class="car-view-btn" data-view="sortcodes">📋 Sort Codes</button>
```

#### `state-store.js` — zmiany

1. Dodanie `overloadedThreshold: 150` do `DEFAULT_SETTINGS`

#### `overlay-ui.js` — zmiany (Config tab)

1. Dodanie slidera/inputa dla `overloadedThreshold` w sekcji Config
2. Zmiana wartości wywołuje `StateStore.updateSettings({ overloadedThreshold: value })`

## Data Models

### MergedChute (istniejący — z data-merger.js)

Obiekt `mc` w merged Map, używany przez oba panele:

```javascript
{
  name: string,           // "F-A-001"
  wipCount: number|null,  // current WIP count
  wipLevel: string,       // "low"|"medium"|"high"|"critical"|"unknown"
  slam: number|null,      // SLAM count (60min)
  recirc: number,         // Foresight recirc
  recircTotal: number,    // Grafana recirc total
  stemDirection: string|null,      // primary stacking filter
  stemAllDirections: string[]|null, // all assigned SFs
  containerType: string|null,      // from Vinyaas
  next15: number, next30: number, next60: number, // projected volume
  foresightSFs: Array|null,        // per-SF breakdown
  hasData: boolean,
  // ... other fields
}
```

### DirectionEntry (NEW — sortcode-panel.js)

```javascript
{
  direction: string,        // "AMZL-DAH1-ND"
  chuteCount: number,       // 2
  chutes: string[],         // ["F-A-001", "F-A-002"]
  resourceIds: string[],    // STEM resource UUIDs for chutes
  containerType: string|null, // "PALLET" (from Vinyaas)
  sortCodes: string[],      // ["SC-123", "SC-456"] (from Vinyaas)
  isUnassigned: boolean,    // true if chuteCount === 0
}
```

### Settings (rozszerzenie istniejącego)

```javascript
// StateStore DEFAULT_SETTINGS — dodane pole:
{
  mode: 'ADVISOR',
  intervalSec: 60,
  changeLimitPercent: 15,
  cooldownSec: 60,
  overloadedThreshold: 150,  // NEW — WIP threshold for overloaded panel
}
```

### SortCodeMap (z Vinyaas — istniejący)

Mapa `VinyaasProvider._sfMap`: `Map<string, { containerType, sortAddress }>`.

Dla Sort-Code Overview potrzebujemy odwrotnego mapowania: SF → sort codes. To wymaga rozszerzenia `VinyaasProvider` o dodatkową mapę `_sfToSortCodes: Map<string, string[]>` budowaną podczas `fetch()`.

```javascript
// Rozszerzenie VinyaasProvider:
let _sfToSortCodes = new Map(); // SF name → [sortCode1, sortCode2, ...]

// W fetch(), po budowaniu _sfMap:
for (const row of elements) {
  const sf = row[iSF] || '';
  const sc = row[iSC] || '';
  if (!sf || !sc) continue;
  if (!_sfToSortCodes.has(sf)) _sfToSortCodes.set(sf, []);
  const codes = _sfToSortCodes.get(sf);
  if (!codes.includes(sc)) codes.push(sc);
}

// Nowa metoda:
function getSortCodesForSF(sfName) {
  return _sfToSortCodes.get(sfName) || [];
}
```



## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Overloaded filter returns exactly chutes above threshold

*For any* merged chute map and any positive threshold value, `getOverloadedChutes(merged, threshold)` SHALL return exactly those chutes whose `wipCount` is not null and strictly greater than the threshold — no more, no less.

**Validates: Requirements 1.2, 4.1**

### Property 2: Overloaded card HTML contains all required fields

*For any* merged chute object with non-null `wipCount > threshold`, the generated HTML card SHALL contain: the chute name, the WIP count as text, the shortened stacking filter (if assigned), the SLAM count, and the recirc count.

**Validates: Requirements 1.4**

### Property 3: WIP level color mapping

*For any* WIP count value, the color mapping function SHALL return orange (#f39c12) when WIP is in range (150, 300] ("high") and red (#e74c3c) when WIP > 300 ("critical"). For WIP ≤ 150 or null, no overloaded color is assigned.

**Validates: Requirements 1.5**

### Property 4: Overloaded chutes sorted by WIP descending

*For any* set of overloaded chutes returned by `getOverloadedChutes()`, for every consecutive pair (chutes[i], chutes[i+1]), `chutes[i].wipCount >= chutes[i+1].wipCount` SHALL hold.

**Validates: Requirements 1.6**

### Property 5: Direction table completeness and correctness

*For any* set of STEM reservations and resources, `buildDirectionTable(reservations, resources, vinyaasMap)` SHALL produce a DirectionEntry for every unique stacking filter found in reservations, where each entry has: the correct direction name, the correct count of assigned chutes, the correct list of chute labels, and `isUnassigned === (chuteCount === 0)`.

**Validates: Requirements 6.1, 6.2, 6.3**

### Property 6: Direction table default sort order

*For any* array of DirectionEntry objects returned by `buildDirectionTable()`, all unassigned entries (isUnassigned === true) SHALL appear before all assigned entries, and within each group entries SHALL be sorted by chuteCount ascending.

**Validates: Requirements 6.4**

### Property 7: Summary counts consistency

*For any* array of DirectionEntry objects, the computed summary SHALL satisfy: `totalDirections === entries.length`, `unassignedCount === entries.filter(e => e.isUnassigned).length`, `assignedCount === totalDirections - unassignedCount`, and `totalChutes === sum(entries.map(e => e.chuteCount))`.

**Validates: Requirements 6.5**

### Property 8: Sort code mapping correctness

*For any* Vinyaas sort code map where SF "X" maps to sort codes ["A", "B"], the DirectionEntry for SF "X" produced by `buildDirectionTable()` SHALL have `sortCodes` containing exactly ["A", "B"]. When vinyaasMap is null, all entries SHALL have empty `sortCodes` arrays.

**Validates: Requirements 7.2, 7.3**

### Property 9: Search filter returns only matching entries

*For any* array of DirectionEntry objects and any non-empty search string, `filterEntries(entries, searchTerm, 'all')` SHALL return only entries where the search term (case-insensitive) is a substring of at least one of: direction name, any sort code, or any chute label. Additionally, every entry that matches SHALL be included (no false negatives).

**Validates: Requirements 8.1**

### Property 10: Toggle filter returns correct subsets

*For any* array of DirectionEntry objects: `filterEntries(entries, '', 'unassigned')` SHALL return exactly entries where `isUnassigned === true`, and `filterEntries(entries, '', 'multi')` SHALL return exactly entries where `chuteCount >= 2`. `filterEntries(entries, '', 'all')` SHALL return all entries.

**Validates: Requirements 8.2**

## Error Handling

### Overloaded Chutes Panel

| Scenariusz | Zachowanie |
|---|---|
| `DataMerger.getMerged()` zwraca pustą mapę | Panel wyświetla "Ładowanie danych..." (istniejące zachowanie Dashboard) |
| Foresight nie zwraca danych (null) | Panel wyświetla ostrzeżenie "⚠ Brak danych Foresight" zamiast kart chute'ów |
| Wszystkie chute'y poniżej progu | Panel wyświetla kompaktowy komunikat "✅ Brak przeciążonych chute'ów" |
| `wipCount` jest null dla chute'a | Chute jest pomijany w filtrze (nie jest "overloaded") |
| `stemDirection` jest null | Karta wyświetla "—" zamiast nazwy SF |
| Clipboard API niedostępne | Błąd jest łapany przez `.catch(() => {})` (istniejący wzorzec) |
| `settings.overloadedThreshold` brak w StateStore | Używana wartość domyślna 150 z `DEFAULT_SETTINGS` |

### Sort-Code Overview Panel

| Scenariusz | Zachowanie |
|---|---|
| `StemProvider._reservations` jest null | Panel wyświetla "⚠ Dane STEM niedostępne — kliknij Refresh" |
| `StemProvider._resources` jest null | Panel działa bez listy zasobów (chute labels mogą być niekompletne) |
| `VinyaasProvider` nie zwraca danych | Panel wyświetla tabelę bez sort-code badges + ostrzeżenie "Dane Vinyaas niedostępne" |
| Refresh fetch rzuca błąd | Loading indicator znika, przycisk Refresh jest ponownie aktywny, wyświetlany toast z błędem |
| Brak rezerwacji w STEM | Pusta tabela z komunikatem "Brak kierunków w STEM" |
| Wyszukiwanie nie zwraca wyników | Tabela wyświetla "Brak wyników dla '[query]'" |
| Kliknięcie chute → Canvas Map, ale brak danych shipmap | View switch następuje, ale `zoomToElement()` nie znajduje elementu — brak akcji (graceful) |

## Testing Strategy

### Podejście dwutorowe

1. **Testy jednostkowe (example-based)** — konkretne scenariusze, edge case'y, integracja UI
2. **Testy właściwości (property-based)** — uniwersalne właściwości weryfikowane na losowych danych

### Biblioteka PBT

Projekt używa `fast-check` (już w `devDependencies` w `package.json`) z `vitest` jako test runnerem.

### Konfiguracja PBT

- Minimum **100 iteracji** per property test
- Każdy test oznaczony komentarzem: `// Feature: car-approval-panels, Property N: [opis]`
- Generatory: losowe mapy chute'ów, losowe rezerwacje STEM, losowe mapy Vinyaas

### Struktura testów

```
car-standalone/tests/
  overloaded-panel.test.js      — unit + property tests for OverloadedPanel
  sortcode-panel.test.js        — unit + property tests for SortCodePanel
  setup.js                      — existing test setup (bridge cleanup)
```

### Testy jednostkowe (example-based)

| Test | Plik | Waliduje |
|---|---|---|
| Overloaded panel renders above columns | overloaded-panel.test.js | Req 1.1 |
| Empty state shows "Brak przeciążonych" | overloaded-panel.test.js | Req 1.3 |
| Null data shows Foresight warning | overloaded-panel.test.js | Req 2.4 |
| Timestamp displayed | overloaded-panel.test.js | Req 2.3 |
| Click copies SF to clipboard | overloaded-panel.test.js | Req 3.2 |
| Volume bars rendered | overloaded-panel.test.js | Req 3.3 |
| Default threshold is 150 | overloaded-panel.test.js | Req 4.2 |
| Sort Codes button in status bar | sortcode-panel.test.js | Req 5.1 |
| View switch lifecycle | sortcode-panel.test.js | Req 5.2, 5.3 |
| Null Vinyaas shows warning | sortcode-panel.test.js | Req 7.3 |
| Refresh button triggers fetch | sortcode-panel.test.js | Req 9.2 |
| Loading state during refresh | sortcode-panel.test.js | Req 9.3 |
| Chute click switches to Canvas | sortcode-panel.test.js | Req 10.1 |
| Direction click copies to clipboard | sortcode-panel.test.js | Req 10.2 |
| White text on dark background | overloaded-panel.test.js | Req 11.1 |

### Testy właściwości (property-based)

| Property | Plik | Iteracje | Waliduje |
|---|---|---|---|
| P1: Filter returns exactly chutes above threshold | overloaded-panel.test.js | 100 | Req 1.2, 4.1 |
| P2: Card HTML contains all required fields | overloaded-panel.test.js | 100 | Req 1.4 |
| P3: WIP color mapping | overloaded-panel.test.js | 100 | Req 1.5 |
| P4: Sorted by WIP descending | overloaded-panel.test.js | 100 | Req 1.6 |
| P5: Direction table completeness | sortcode-panel.test.js | 100 | Req 6.1, 6.2, 6.3 |
| P6: Direction table sort order | sortcode-panel.test.js | 100 | Req 6.4 |
| P7: Summary counts consistency | sortcode-panel.test.js | 100 | Req 6.5 |
| P8: Sort code mapping correctness | sortcode-panel.test.js | 100 | Req 7.2, 7.3 |
| P9: Search filter correctness | sortcode-panel.test.js | 100 | Req 8.1 |
| P10: Toggle filter correctness | sortcode-panel.test.js | 100 | Req 8.2 |

### Generatory fast-check

```javascript
// Generator: random merged chute
const arbMergedChute = fc.record({
  name: fc.stringMatching(/^F-[A-C]-\d{3}$/),
  wipCount: fc.oneof(fc.constant(null), fc.integer({ min: 0, max: 1000 })),
  wipLevel: fc.constantFrom('low', 'medium', 'high', 'critical', 'unknown'),
  slam: fc.oneof(fc.constant(null), fc.integer({ min: 0, max: 200 })),
  recircTotal: fc.integer({ min: 0, max: 50 }),
  stemDirection: fc.oneof(fc.constant(null), fc.stringMatching(/^AMZL-[A-Z]{3}\d-[A-Z]{2}$/)),
  next15: fc.integer({ min: 0, max: 500 }),
  next30: fc.integer({ min: 0, max: 500 }),
  next60: fc.integer({ min: 0, max: 500 }),
  hasData: fc.boolean(),
});

// Generator: random STEM reservation
const arbReservation = fc.record({
  reservationId: fc.uuid(),
  stackingFilters: fc.array(fc.stringMatching(/^AMZL-[A-Z]{3}\d-[A-Z]{2}$/), { minLength: 1, maxLength: 3 }),
  resources: fc.array(fc.record({
    resourceId: fc.uuid(),
    label: fc.stringMatching(/^F-[A-C]-\d{3}$/),
    resourceType: fc.constant('STACKING_AREA'),
  }), { minLength: 0, maxLength: 4 }),
});

// Generator: random Vinyaas SF→sortCodes map
const arbVinyaasMap = fc.dictionary(
  fc.stringMatching(/^AMZL-[A-Z]{3}\d-[A-Z]{2}$/),
  fc.record({
    containerType: fc.constantFrom('PALLET', 'GAYLORD', 'CART', null),
    sortCodes: fc.array(fc.stringMatching(/^SC-\d{3}$/), { minLength: 0, maxLength: 5 }),
  })
);
```
