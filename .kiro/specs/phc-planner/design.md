# Design Document — PHC Planner

## Overview

PHC Planner to narzędzie webowe do tworzenia optymalnej alokacji headcount (PHC) na zmianę w magazynie fulfillment. Narzędzie konsoliduje dane z wielu źródeł (ALPS, RODEO, EULER, Gambler, FCLM, CRISP) i generuje optymalny rozkład osób na departamenty.

Narzędzie jest zaimplementowane jako **pojedynczy plik HTM z całym JavaScript inline** w jednym bloku `<script>` — zero zewnętrznych plików JS, zero kroków budowania. Otwierany bezpośrednio z dysku (`file://`), analogicznie do prostych narzędzi Tampermonkey czy single-page tools. Logiczna separacja kodu jest zachowana poprzez namespace `PHC` z sub-obiektami (PHC.config, PHC.validator, PHC.parser, PHC.engine, PHC.renderer, PHC.storage), zorganizowanymi jako sekcje w jednym dużym bloku skryptu z komentarzami regionów.

### Kluczowe decyzje projektowe

1. **Pojedynczy plik HTM — all-in-one** — HTML + CSS + JS w jednym pliku, zero zależności, zero bundlowania, otwierany z dysku
2. **Namespace PHC z sub-obiektami** — logiczna separacja kodu jako `PHC.config`, `PHC.validator`, `PHC.engine` itd. w jednym `<script>` bloku
3. **Brak kroku budowania** — nie ma bundlera, nie ma npm build, nie ma osobnych plików JS — po prostu otwórz .htm
4. **Allocation Engine jako pure functions** — łatwe do testowania, bez side-effects
5. **localStorage** — persystencja rate'ów i danych wejściowych między sesjami
6. **Dark mode** — zgodnie z konwencjami workspace (czytelne kolory, font-weight ≥600)
7. **Priority-based allocation** — algorytm 3-fazowy: (1) CRISP risk mitigation, (2) plan execution, (3) closest possible result
8. **Testowanie via extraction** — dla vitest/fast-check, funkcje z PHC namespace są wyeksportowane z osobnego pliku `phc-core.js`, który jest też wklejony inline w HTM

## Architecture

### Struktura pliku HTM

```mermaid
graph TD
    subgraph "phc-planner.htm — Single File"
        HTML["HTML Structure<br/>Input Panel + Result Panel"]
        CSS["&lt;style&gt; block<br/>Dark mode, layout, colors"]
        
        subgraph "Single &lt;script&gt; block"
            NS["var PHC = {};"]
            CONFIG["// ═══ PHC.config ═══<br/>Default rates, constants"]
            VALIDATOR["// ═══ PHC.validator ═══<br/>Input validation"]
            PARSER["// ═══ PHC.parser ═══<br/>JSON import/export"]
            ENGINE["// ═══ PHC.engine ═══<br/>Allocation Engine"]
            RENDERER["// ═══ PHC.renderer ═══<br/>Result table generation"]
            STORAGE["// ═══ PHC.storage ═══<br/>localStorage persistence"]
            APP["// ═══ PHC.app ═══<br/>UI wiring, event handlers"]
        end
    end

    HTML --> CSS
    CSS --> NS
    NS --> CONFIG --> VALIDATOR --> PARSER --> ENGINE --> RENDERER --> STORAGE --> APP
    ENGINE -.-> CONFIG
    ENGINE -.-> VALIDATOR
    RENDERER -.-> CONFIG
    APP -.-> ENGINE
    APP -.-> RENDERER
    APP -.-> STORAGE
    APP -.-> PARSER
    APP -.-> VALIDATOR
```

### Data Flow

```mermaid
flowchart LR
    A[User Input<br/>ALPS, RODEO, MISC...] --> B[PHC.validator]
    B --> C[InputData object]
    C --> D[PHC.engine.allocate]
    D --> E[AllocationResult]
    E --> F[PHC.renderer]
    F --> G[Result Panel HTML]
    C --> H[PHC.storage<br/>localStorage]
    C --> I[PHC.parser<br/>JSON export]
    I --> J[JSON file]
    J --> K[PHC.parser<br/>JSON import]
    K --> C
```

### Organizacja kodu w pliku HTM

Cały JavaScript jest w jednym bloku `<script>` na końcu `<body>`. Kod jest zorganizowany w sekcje za pomocą komentarzy regionów i namespace `PHC`:

```html
<script>
// ╔══════════════════════════════════════════════════════════════╗
// ║  PHC Planner — All-in-one JavaScript                        ║
// ╚══════════════════════════════════════════════════════════════╝

var PHC = {};

// ═══════════════════════════════════════════════════════════════
// SECTION: PHC.config — Default rates, constants, limits
// ═══════════════════════════════════════════════════════════════
PHC.config = { ... };

// ═══════════════════════════════════════════════════════════════
// SECTION: PHC.validator — Input validation
// ═══════════════════════════════════════════════════════════════
PHC.validator = { ... };

// ═══════════════════════════════════════════════════════════════
// SECTION: PHC.parser — JSON import/export, round-trip
// ═══════════════════════════════════════════════════════════════
PHC.parser = { ... };

// ═══════════════════════════════════════════════════════════════
// SECTION: PHC.engine — Allocation Engine (pure functions)
// ═══════════════════════════════════════════════════════════════
PHC.engine = { ... };

// ═══════════════════════════════════════════════════════════════
// SECTION: PHC.renderer — Result table generation
// ═══════════════════════════════════════════════════════════════
PHC.renderer = { ... };

// ═══════════════════════════════════════════════════════════════
// SECTION: PHC.storage — localStorage persistence
// ═══════════════════════════════════════════════════════════════
PHC.storage = { ... };

// ═══════════════════════════════════════════════════════════════
// SECTION: PHC.app — UI wiring, event handlers, initialization
// ═══════════════════════════════════════════════════════════════
PHC.app = { ... };

// ═══════════════════════════════════════════════════════════════
// BOOT
// ═══════════════════════════════════════════════════════════════
document.addEventListener('DOMContentLoaded', function() {
  PHC.app.init();
});
</script>
```

### File Structure

```
phc-planner/
├── phc-planner.htm          ← Main deliverable (single file, open from disk)
├── phc-core.js              ← Extracted pure logic for testing (PHC.config, .validator, .parser, .engine, .renderer, .storage)
├── package.json             ← vitest + fast-check dev dependencies
├── vitest.config.js         ← Test runner config
└── tests/
    ├── engine.test.js       ← Property + unit tests for PHC.engine
    ├── validator.test.js    ← Property + unit tests for PHC.validator
    ├── parser.test.js       ← Property + unit tests for PHC.parser
    ├── renderer.test.js     ← Property + unit tests for PHC.renderer
    └── storage.test.js      ← Unit tests for PHC.storage (mocked localStorage)
```

**Ważne:** `phc-core.js` zawiera dokładnie ten sam kod co sekcje PHC.* w pliku HTM, ale z `export` na końcu. Przy zmianach w logice — edytujemy `phc-core.js` i kopiujemy do HTM (lub odwrotnie). Głównym deliverable jest `phc-planner.htm`.

### Sekcje namespace

| Sekcja | Odpowiedzialność |
|---|---|
| `PHC.config` | Domyślne rate'y (SHIP 610, TSO 190, etc.), stałe (Effective_Hours 9.3), limity walidacji |
| `PHC.validator` | Walidacja danych wejściowych: typy, zakresy, wymagane pola, spójność |
| `PHC.parser` | Serializacja/deserializacja InputData do/z JSON, walidacja schematu przy imporcie |
| `PHC.engine` | Algorytm alokacji — pure functions, obliczenia HC per departament, optymalizacja |
| `PHC.renderer` | Generowanie HTML tabel wynikowych, kolorowanie statusów, ostrzeżenia |
| `PHC.storage` | Zapis/odczyt z localStorage (rate'y, ostatnie dane wejściowe) |
| `PHC.app` | Wiring UI — event handlery, DOM references, inicjalizacja formularza |

## Components and Interfaces

### PHC.config

```javascript
PHC.config = {
  // Default rates (UPH)
  DEFAULT_RATES: {
    ship: 610,
    tso: 190,
    pick: /* configurable */,
    packSingleMedium: /* configurable */,
    packSingleMedium2: /* configurable */,
    packSingleMediumMix: /* configurable */,
    packSingleNoSLAM: /* configurable */,
    p2r: /* configurable */,
  },

  // Constants
  DEFAULT_EFFECTIVE_HOURS: 9.3,
  MAX_AFE_WALLS: 10,
  MAX_PACKERS_PER_WALL: 6,
  AFE_INDUCTERS_PER_WALL: 1,
  AFE_REBINNERS_PER_WALL: 2,

  // CRISP risk multipliers
  RISK_MULTIPLIERS: {
    none: 1.0,
    low: 1.0,
    medium: 1.10,  // +10%
    high: 1.20,    // +20%
  },
};
```

### PHC.validator

```javascript
PHC.validator = {
  /**
   * Validate a single numeric input field.
   * @param {*} value - Raw input value
   * @param {object} opts - { min, max, required, fieldName }
   * @returns {{ valid: boolean, value: number|null, error: string|null }}
   */
  validateNumericField: function(value, opts) { ... },

  /**
   * Validate the complete InputData object.
   * @param {object} inputData - Full input data
   * @returns {{ valid: boolean, errors: string[] }}
   */
  validateInputData: function(inputData) { ... },

  /**
   * Validate AFE walls count (0-10).
   */
  validateAFEWalls: function(walls) { ... },

  /**
   * Validate packers per wall (1-6).
   */
  validatePackersPerWall: function(packers) { ... },
};
```

### PHC.parser

```javascript
PHC.parser = {
  /**
   * Serialize InputData to JSON string.
   * @param {InputData} inputData
   * @returns {string} JSON string
   */
  exportToJSON: function(inputData) { ... },

  /**
   * Deserialize JSON string to InputData, with schema validation.
   * @param {string} jsonString
   * @returns {{ valid: boolean, data: InputData|null, errors: string[] }}
   */
  importFromJSON: function(jsonString) { ... },
};
```

### PHC.engine

```javascript
PHC.engine = {
  /**
   * Calculate Available HC from ALPS data.
   * @param {number} scheduledHours
   * @param {number} absence
   * @param {number} effectiveHours
   * @returns {number} Available HC (rounded)
   */
  calculateAvailableHC: function(scheduledHours, absence, effectiveHours) { ... },

  /**
   * Calculate MISC HC equivalent.
   * @param {MISCData} miscData
   * @param {number} effectiveHours
   * @returns {number} MISC HC
   */
  calculateMiscHC: function(miscData, effectiveHours) { ... },

  /**
   * Calculate Net Available HC.
   * @param {number} availableHC
   * @param {number} miscHC
   * @returns {number} Net Available HC
   */
  calculateNetAvailableHC: function(availableHC, miscHC) { ... },

  /**
   * Calculate required HC for SHIP department.
   * @param {number} plan - Total plan units
   * @param {number} shipRate - SHIP UPH rate
   * @param {number} effectiveHours
   * @returns {number} Required HC (ceil)
   */
  calculateShipHC: function(plan, shipRate, effectiveHours) { ... },

  /**
   * Calculate required HC for TSO department.
   * @param {number} rodeoTSO - RODEO TSO volume
   * @param {number} tsoRate - TSO UPH rate
   * @param {number} effectiveHours
   * @returns {number} Required HC (ceil)
   */
  calculateTsoHC: function(rodeoTSO, tsoRate, effectiveHours) { ... },

  /**
   * Calculate required HC for AFE department.
   * @param {number} walls - Number of open walls (0-10)
   * @param {number} packersPerWall - Packers per wall (1-6)
   * @returns {{ total: number, inducters: number, rebinners: number, packers: number }}
   */
  calculateAfeHC: function(walls, packersPerWall) { ... },

  /**
   * Calculate required HC for a single PACK sub-path.
   * @param {number} volume - Volume for this sub-path
   * @param {number} rate - UPH rate for this sub-path
   * @param {number} effectiveHours
   * @returns {number} Required HC (ceil)
   */
  calculatePackSubPathHC: function(volume, rate, effectiveHours) { ... },

  /**
   * Calculate required HC for all PACK sub-paths.
   * @param {PackData} packData - Volume and rate per sub-path
   * @param {number} effectiveHours
   * @returns {{ subPaths: object, total: number }}
   */
  calculatePackHC: function(packData, effectiveHours) { ... },

  /**
   * Calculate required HC for P2R (picker/packer ratio).
   * @param {P2RData} p2rData - Pickers per floor
   * @returns {{ floors: object, totalPickers: number, totalPackers: number, total: number }}
   */
  calculateP2rHC: function(p2rData) { ... },

  /**
   * Calculate P2R packers from pickers count.
   * Formula: (pickers * 2) - 1
   * @param {number} pickers
   * @returns {number} packers
   */
  calculateP2rPackers: function(pickers) { ... },

  /**
   * Calculate required HC for PICK based on downstream departments.
   * @param {object} downstreamHC - { afe, pack, tso } HC values
   * @param {object} downstreamRates - rates for downstream departments
   * @param {number} pickRate - PICK UPH rate
   * @param {number} effectiveHours
   * @returns {number} Required HC (ceil)
   */
  calculatePickHC: function(downstreamHC, downstreamRates, pickRate, effectiveHours) { ... },

  /**
   * Apply CRISP risk multiplier to a department's HC.
   * @param {number} baseHC - Base required HC
   * @param {string} riskLevel - 'none'|'low'|'medium'|'high'
   * @returns {{ adjustedHC: number, riskBonus: number }}
   */
  applyRiskMultiplier: function(baseHC, riskLevel) { ... },

  /**
   * Apply backlog constraint to a department's HC.
   * @param {number} requiredHC - Required HC from plan
   * @param {number} backlog - Available backlog (units)
   * @param {number} rate - Department UPH rate
   * @param {number} effectiveHours
   * @returns {{ constrainedHC: number, backlogLimited: boolean }}
   */
  applyBacklogConstraint: function(requiredHC, backlog, rate, effectiveHours) { ... },

  /**
   * Apply indirect roles deduction.
   * @param {number} totalHC - Total department HC
   * @param {number} indirectCount - Number of indirect roles
   * @param {number} flowLeadCount - Number of flow leads
   * @returns {{ productiveHC: number, indirectHC: number, flowLeadHC: number, totalHC: number }}
   */
  applyIndirectRoles: function(totalHC, indirectCount, flowLeadCount) { ... },

  /**
   * Main allocation function — orchestrates the full algorithm.
   * @param {InputData} inputData - All input data
   * @returns {AllocationResult} Complete allocation result
   */
  allocate: function(inputData) { ... },
};
```

### PHC.renderer

```javascript
PHC.renderer = {
  /**
   * Generate the main allocation result table HTML.
   * @param {AllocationResult} result
   * @param {boolean} darkMode
   * @returns {string} HTML string
   */
  renderAllocationTable: function(result, darkMode) { ... },

  /**
   * Generate comparison table: AM PHC vs Algorithm PHC.
   * @param {object} amPHC - AM's manual allocation
   * @param {AllocationResult} result - Algorithm result
   * @param {boolean} darkMode
   * @returns {string} HTML string
   */
  renderComparisonTable: function(amPHC, result, darkMode) { ... },

  /**
   * Generate warnings and recommendations HTML.
   * @param {AllocationResult} result
   * @param {boolean} darkMode
   * @returns {string} HTML string
   */
  renderWarnings: function(result, darkMode) { ... },

  /**
   * Get status color based on difference percentage.
   * @param {number} required - Required HC
   * @param {number} allocated - Allocated HC
   * @returns {string} CSS color (#27ae60, #f39c12, #e74c3c)
   */
  getStatusColor: function(required, allocated) { ... },
};
```

### PHC.storage

```javascript
PHC.storage = {
  /**
   * Save rates to localStorage.
   * @param {object} rates
   */
  saveRates: function(rates) { ... },

  /**
   * Load rates from localStorage, falling back to defaults.
   * @returns {object} rates
   */
  loadRates: function() { ... },

  /**
   * Save last input data to localStorage.
   * @param {InputData} inputData
   */
  saveInputData: function(inputData) { ... },

  /**
   * Load last input data from localStorage.
   * @returns {InputData|null}
   */
  loadInputData: function() { ... },
};
```

## Data Models

### InputData

Centralny obiekt danych wejściowych — zbiera wszystkie dane z formularza.

```javascript
/**
 * @typedef {object} InputData
 * @property {ALPSData} alps - Dane z systemu ALPS
 * @property {ShiftData} shifts - Dane o rozkładach zmian
 * @property {VolumeData} volume - Dane o wolumenie pracy (RODEO, EULER, Gambler)
 * @property {MISCData} misc - Dodatkowe dane wpływające na HC
 * @property {FCLMRateData} fclmRates - Rate vs poprzedni tydzień
 * @property {AMPHCData} amPHC - PHC od AM-ów (do porównania)
 * @property {DepartmentInputs} departments - Dane per departament
 * @property {RiskData} risk - Dane o ryzyku (CRISP)
 * @property {BacklogData} backlog - Backlog per ścieżka
 * @property {RatesConfig} rates - Aktualne rate'y (domyślne lub nadpisane)
 * @property {number} effectiveHours - Efektywne godziny (domyślnie 9.3)
 */

/**
 * @typedef {object} ALPSData
 * @property {number} plan - Plan w jednostkach
 * @property {number} hoursNeeded - Godziny potrzebne
 * @property {number} scheduledHours - Dostępne godziny (ile osób przyjdzie)
 * @property {number} absence - Estymowana absencja w godzinach
 * @property {number} tph - Rate na osobę
 * @property {number} bl - Backlog na koniec zmiany
 */

/**
 * @typedef {object} ShiftData
 * @property {Array<{type: string, count: number, hours: number}>} schedules
 */

/**
 * @typedef {object} VolumeData
 * @property {number} rodeoCE - Dostępna praca CE
 * @property {number} rodeoTSO - Dostępna praca TSO
 * @property {number} euler - Oczekiwana praca
 * @property {number} gambler - Potencjalna praca
 */

/**
 * @typedef {object} MISCData
 * @property {number} daTransfers - Godziny na DA Transfers
 * @property {number} inboundTransfers - Godziny na Inbound Transfers
 * @property {number} supportICQA - Godziny na Support (ICQA)
 * @property {number} vretTransfers - Godziny na Vret Transfers
 * @property {number} vetVto - Godziny na VET/VTO
 * @property {number} afm - Godziny na AFM
 * @property {number} adminFacilitiesSupport - Godziny na Admin/Facilities/Support
 * @property {number} dilution - Godziny na Dilution
 * @property {number} facilities5S - Godziny na Facilities 5S
 * @property {number} shiftSwap - Godziny na Shift Swap
 * @property {number} training - Godziny na Training
 */

/**
 * @typedef {object} DepartmentInputs
 * @property {object} afe - { walls: number, packersPerWall: number }
 * @property {object} pack - { subPaths: { singleMedium, singleMedium2, singleMediumMix, singleNoSLAM } }
 * @property {object} p2r - { floors: { floor2, floor3, floor4 }, pickerPackerRatioOverride: number|null }
 * @property {object} indirect - { perDepartment: { ship, tso, pick, pack, afe, p2r } }
 * @property {object} flowLeads - { perDepartment: { ship, tso, pick, pack, afe, p2r } }
 */

/**
 * @typedef {object} RiskData
 * @property {object} perPath - { ship, tso, pick, pack, afe, p2r } each: 'none'|'low'|'medium'|'high'
 */

/**
 * @typedef {object} BacklogData
 * @property {object} perPath - { ship, tso, pick, pack, afe, p2r } each: number (units)
 */

/**
 * @typedef {object} RatesConfig
 * @property {number} ship - SHIP UPH (default 610)
 * @property {number} tso - TSO UPH (default 190)
 * @property {number} pick - PICK UPH
 * @property {object} pack - { singleMedium, singleMedium2, singleMediumMix, singleNoSLAM }
 * @property {number} p2r - P2R UPH
 */
```

### AllocationResult

Wynik algorytmu alokacji.

```javascript
/**
 * @typedef {object} AllocationResult
 * @property {number} availableHC - Dostępny HC (z ALPS)
 * @property {number} miscHC - HC zabrany przez MISC
 * @property {number} netAvailableHC - Net Available HC do alokacji
 * @property {DepartmentAllocation[]} departments - Alokacja per departament
 * @property {number} totalAllocated - Suma przydzielonych HC
 * @property {number} unallocated - Nieprzydzielone HC
 * @property {number} planRealizationPct - Procent realizacji planu
 * @property {string} planStatus - 'full'|'partial'|'unrealizable'
 * @property {Warning[]} warnings - Ostrzeżenia i rekomendacje
 */

/**
 * @typedef {object} DepartmentAllocation
 * @property {string} name - Nazwa departamentu
 * @property {number} requiredHC - Wymagany HC (z planu)
 * @property {number} riskAdjustedHC - HC po korekcie ryzyka
 * @property {number} backlogConstrainedHC - HC ograniczony backlogiem
 * @property {number} allocatedHC - Finalnie przydzielony HC
 * @property {number} productiveHC - HC produkcyjny (po odjęciu indirect)
 * @property {number} indirectHC - HC indirect
 * @property {number} flowLeadHC - HC flow lead
 * @property {number} difference - Różnica (allocated - required)
 * @property {string} status - 'ok'|'shortage'|'excess'
 * @property {number} riskBonus - Dodatkowy HC z powodu ryzyka
 * @property {object|null} breakdown - Rozbicie (np. AFE: inducters/rebinners/packers)
 */

/**
 * @typedef {object} Warning
 * @property {string} type - 'shortage'|'excess'|'backlog'|'risk'|'dependency'
 * @property {string} department - Nazwa departamentu
 * @property {string} message - Treść ostrzeżenia
 * @property {string|null} recommendation - Rekomendacja
 */
```

## Allocation Engine — Algorithm Design

### Faza 1: Obliczenie dostępnego HC

```
1. availableHC = (scheduledHours - absence) / effectiveHours
2. miscHC = sum(all MISC hours) / effectiveHours
3. netAvailableHC = availableHC - miscHC
```

### Faza 2: Obliczenie wymaganego HC per departament

Kolejność obliczeń jest istotna ze względu na zależności:

```mermaid
flowchart TD
    SHIP[SHIP<br/>plan / rate / hours] --> TSO[TSO<br/>rodeoTSO / rate / hours<br/>pobiera z puli SHIP]
    AFE[AFE<br/>walls × staff per wall] --> PICK
    PACK[PACK<br/>4 sub-paths sum] --> PICK
    TSO --> PICK[PICK<br/>zależy od AFE+PACK+TSO]
    P2R[P2R<br/>picker/packer ratio<br/>per floor]
```

1. **SHIP**: `ceil(plan / shipRate / effectiveHours)`
2. **TSO**: `ceil(rodeoTSO / tsoRate / effectiveHours)` — pobiera z puli SHIP
3. **AFE**: `walls × (1 inducter + 2 rebinners + packersPerWall)`
4. **PACK**: `sum(ceil(volume_i / rate_i / effectiveHours))` for each sub-path
5. **P2R**: per floor: `pickers + ((pickers × 2) - 1)` packers, sum all floors
6. **PICK**: obliczany na podstawie przepustowości downstream (AFE + PACK + TSO)

### Faza 3: Optymalizacja alokacji (3 priorytety)

```
Priority 1: CRISP Risk Mitigation
  - Dla każdej ścieżki z ryzykiem medium/high:
    adjustedHC = ceil(requiredHC × riskMultiplier)
  - Te osoby są rezerwowane NAJPIERW

Priority 2: Plan Execution
  - Przydziel HC do departamentów według planu
  - Respektuj zależności (PICK po AFE+PACK+TSO)
  - Respektuj ograniczenia backlogu

Priority 3: Closest Possible Result (gdy HC nie wystarcza)
  - Proporcjonalna redukcja HC na departamentach
  - Zachowaj minimalne obsady na departamentach krytycznych
  - Raportuj % realizacji planu
```

### Backlog Constraint

Dla każdego departamentu:
```
maxSensibleHC = ceil(backlog / rate / effectiveHours)
if requiredHC > maxSensibleHC:
  constrainedHC = maxSensibleHC
  warning: "Backlog na {dept} uzasadnia max {maxSensibleHC} osób"
```

### Indirect Roles Deduction

Po alokacji, dla każdego departamentu:
```
productiveHC = allocatedHC - indirectCount - flowLeadCount
totalHC = productiveHC + indirectCount + flowLeadCount
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: HC calculation formula correctness

*For any* positive volume, positive rate, and positive effectiveHours, the function `PHC.engine.calculateShipHC(plan, rate, effectiveHours)` (and analogous department HC functions) SHALL return `Math.ceil(volume / rate / effectiveHours)`. This applies uniformly to SHIP (Req 7.1), TSO (Req 8.1), and each PACK sub-path (Req 10.2).

**Validates: Requirements 7.1, 8.1, 10.2**

### Property 2: Available HC calculation

*For any* non-negative scheduledHours, non-negative absence (where absence ≤ scheduledHours), and positive effectiveHours, `PHC.engine.calculateAvailableHC(scheduledHours, absence, effectiveHours)` SHALL return `(scheduledHours - absence) / effectiveHours`.

**Validates: Requirements 1.2**

### Property 3: MISC HC and Net Available HC chain

*For any* valid MISCData (all fields ≥ 0) and positive effectiveHours, `PHC.engine.calculateMiscHC(miscData, effectiveHours)` SHALL return `sum(all MISC hours) / effectiveHours`, and `PHC.engine.calculateNetAvailableHC(availableHC, miscHC)` SHALL return `availableHC - miscHC`. The chain invariant holds: `netAvailableHC = availableHC - (sum(miscHours) / effectiveHours)`.

**Validates: Requirements 4.2, 4.3**

### Property 4: AFE HC deterministic calculation

*For any* walls count (0–10) and packersPerWall (1–6), `PHC.engine.calculateAfeHC(walls, packersPerWall)` SHALL return `walls × (1 + 2 + packersPerWall)` as total, with breakdown: `inducters = walls × 1`, `rebinners = walls × 2`, `packers = walls × packersPerWall`.

**Validates: Requirements 9.2**

### Property 5: P2R picker/packer ratio

*For any* positive number of pickers, `PHC.engine.calculateP2rPackers(pickers)` SHALL return `(pickers × 2) - 1`. The total P2R HC across all floors SHALL equal `sum(pickers_i + packers_i)` for each floor i.

**Validates: Requirements 11.2, 11.3**

### Property 6: Indirect roles invariant

*For any* department allocation with totalHC ≥ 0, indirectCount ≥ 0, and flowLeadCount ≥ 0, the invariant `productiveHC + indirectHC + flowLeadHC = totalHC` SHALL hold, where `productiveHC = totalHC - indirectCount - flowLeadCount`.

**Validates: Requirements 13.3, 13.4**

### Property 7: Risk multiplier application

*For any* baseHC ≥ 0 and risk level in {none, low, medium, high}, `PHC.engine.applyRiskMultiplier(baseHC, riskLevel)` SHALL return `adjustedHC = Math.ceil(baseHC × multiplier)` where multiplier is 1.0 for none/low, 1.10 for medium, 1.20 for high. The riskBonus SHALL equal `adjustedHC - baseHC`.

**Validates: Requirements 14.2**

### Property 8: Backlog constraint

*For any* positive backlog, positive rate, positive effectiveHours, and requiredHC ≥ 0, `PHC.engine.applyBacklogConstraint(requiredHC, backlog, rate, effectiveHours)` SHALL return `constrainedHC = min(requiredHC, Math.ceil(backlog / rate / effectiveHours))`. The result SHALL never exceed the backlog-justified HC.

**Validates: Requirements 15.2**

### Property 9: Allocation sum invariant

*For any* valid complete InputData, after running `PHC.engine.allocate(inputData)`, the invariant `totalAllocated + unallocated = netAvailableHC` SHALL hold. No HC is created or destroyed during allocation.

**Validates: Requirements 16.2, 17.3**

### Property 10: Status color mapping

*For any* required HC > 0 and allocated HC ≥ 0, `PHC.renderer.getStatusColor(required, allocated)` SHALL return green (#27ae60) when allocated ≥ required, orange (#f39c12) when shortage is < 10%, and red (#e74c3c) when shortage is ≥ 10%.

**Validates: Requirements 17.5**

### Property 11: JSON export/import round-trip

*For any* valid InputData object, `PHC.parser.importFromJSON(PHC.parser.exportToJSON(inputData)).data` SHALL be deeply equal to the original inputData. The round-trip preserves all fields, types, and values.

**Validates: Requirements 22.4**

### Property 12: Invalid input rejection

*For any* negative number or non-numeric value, `PHC.validator.validateNumericField(value, { min: 0 })` SHALL return `{ valid: false }`. The validator SHALL reject all values that are not finite non-negative numbers.

**Validates: Requirements 21.1, 21.4**

### Property 13: Shortage warning correctness

*For any* availableHC and minRequiredHC where availableHC < minRequiredHC, the system SHALL produce a shortage warning. Conversely, when availableHC ≥ minRequiredHC, no shortage warning SHALL be produced.

**Validates: Requirements 1.5, 12.4**

## Error Handling

### Input Validation Errors

| Error | Handling |
|---|---|
| Negative numeric value | Red border on field, error message below, value not passed to engine |
| AFE walls > 10 | Error message "Maksymalna liczba ścianek to 10", field clamped to 10 |
| Packers per wall > 6 | Error message, field clamped to 6 |
| Required fields empty (Plan, Scheduled Hours) | Info banner "Uzupełnij wymagane pola", allocation not triggered |
| Non-numeric input | Field cleared, error message "Tylko wartości liczbowe" |
| JSON import invalid structure | Error message with details, import rejected, form unchanged |
| JSON import invalid types | Error message per field, import rejected |

### Calculation Edge Cases

| Edge Case | Handling |
|---|---|
| effectiveHours = 0 | Prevented by validation (min 0.1) |
| rate = 0 | Prevented by validation (min 1) |
| All MISC hours = 0 | miscHC = 0, netAvailableHC = availableHC |
| 0 AFE walls | afeHC = 0, no AFE allocation |
| 0 pickers on P2R floor | 0 packers, floor skipped |
| netAvailableHC < 0 | Warning "Niedobór HC — MISC przekracza dostępne godziny", allocation with 0 HC |
| backlog = 0 | maxSensibleHC = 0, warning "Brak backlogu na ścieżce" |

### localStorage Errors

| Error | Handling |
|---|---|
| localStorage unavailable (private browsing) | Graceful fallback — app works without persistence, warning displayed |
| Corrupted localStorage data | Fallback to defaults, warning "Dane lokalne uszkodzone — przywrócono domyślne" |
| localStorage quota exceeded | Warning, continue without saving |

## Testing Strategy

### Dual-File Approach for Testing

Ponieważ główny deliverable to pojedynczy plik HTM z inline JS, a vitest wymaga modułów ES, stosujemy podejście z dwoma plikami:

1. **`phc-core.js`** — zawiera całą logikę biznesową (PHC.config, PHC.validator, PHC.parser, PHC.engine, PHC.renderer, PHC.storage) jako ES module z named exports
2. **`phc-planner.htm`** — zawiera ten sam kod wklejony inline w `<script>` bloku, plus HTML/CSS/UI wiring

```javascript
// phc-core.js — testable module
// Contains the same logic as inline in phc-planner.htm

const config = { ... };
const validator = { ... };
const parser = { ... };
const engine = { ... };
const renderer = { ... };
const storage = { ... };

export { config, validator, parser, engine, renderer, storage };
```

Testy importują z `phc-core.js`:

```javascript
// tests/engine.test.js
import { engine, config } from '../phc-core.js';
```

W pliku HTM ten sam kod jest wklejony jako `PHC.config = { ... }`, `PHC.engine = { ... }` itd. Synchronizacja między plikami jest ręczna — edytujemy `phc-core.js` i kopiujemy do HTM (lub odwrotnie). Alternatywnie, prosty skrypt może automatycznie wklejać zawartość `phc-core.js` do HTM.

### Test Framework

- **vitest** — test runner (zgodnie z dea-report)
- **fast-check** — property-based testing library (już w workspace)
- Testy w katalogu `phc-planner/tests/`

### Test Pyramid

```
┌─────────────────────┐
│   E2E (manual)      │  ← Ręczne testy w przeglądarce (file://)
├─────────────────────┤
│  Integration Tests  │  ← engine.allocate() end-to-end z różnymi scenariuszami
├─────────────────────┤
│  Property Tests     │  ← 13 properties × 100+ iterations = ~1300 test cases
├─────────────────────┤
│    Unit Tests       │  ← Specific examples, edge cases per function
└─────────────────────┘
```

### Unit Tests

Pokrycie per sekcja namespace:

| Sekcja | Testy |
|---|---|
| `config` | Default values verification |
| `validator` | Valid/invalid inputs, edge cases (0, max, negative, NaN, strings) |
| `parser` | Valid JSON import, invalid JSON rejection, schema validation |
| `engine` | Each calculation function with specific examples, edge cases |
| `renderer` | HTML output contains expected elements, color mapping |
| `storage` | Save/load cycle, fallback on missing data (mocked localStorage) |

### Property-Based Tests

Każdy test property-based:
- Minimum **100 iteracji** (konfiguracja fast-check `{ numRuns: 100 }`)
- Komentarz referencyjny do property z design document
- Tag format: `Feature: phc-planner, Property {N}: {title}`

| Property | Test File | Generator Strategy |
|---|---|---|
| P1: HC calculation formula | `engine.test.js` | Random volume (1-100000), rate (1-1000), hours (1-12) |
| P2: Available HC | `engine.test.js` | Random scheduledHours (0-1000), absence (0-scheduledHours), hours (0.1-12) |
| P3: MISC HC chain | `engine.test.js` | Random MISC fields (0-100 each), hours (0.1-12) |
| P4: AFE HC | `engine.test.js` | Random walls (0-10), packers (1-6) |
| P5: P2R ratio | `engine.test.js` | Random pickers (1-50) per floor |
| P6: Indirect invariant | `engine.test.js` | Random totalHC (0-100), indirect (0-totalHC), flowLead (0-remaining) |
| P7: Risk multiplier | `engine.test.js` | Random baseHC (0-200), risk level from enum |
| P8: Backlog constraint | `engine.test.js` | Random backlog (0-100000), rate (1-1000), hours (0.1-12), requiredHC (0-100) |
| P9: Allocation sum | `engine.test.js` | Full random InputData generator |
| P10: Status color | `renderer.test.js` | Random required (1-200), allocated (0-200) |
| P11: JSON round-trip | `parser.test.js` | Full random InputData generator |
| P12: Invalid input rejection | `validator.test.js` | Random negative numbers, strings, NaN, Infinity |
| P13: Shortage warning | `engine.test.js` | Random availableHC and minRequiredHC |

### Integration Tests

| Scenario | Description |
|---|---|
| Happy path | Pełne dane wejściowe, HC wystarcza na plan |
| HC shortage | Net Available HC < suma wymaganego HC |
| CRISP risk | Ścieżki z ryzykiem medium/high |
| Backlog limited | Niski backlog na jednej ścieżce |
| Zero AFE walls | Brak AFE, cały HC na inne departamenty |
| All MISC consumed | MISC HC = Available HC, net = 0 |
| TSO from SHIP pool | Weryfikacja że TSO pobiera z puli SHIP |

### PBT Library Configuration

```javascript
// vitest.config.js
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    include: ['tests/**/*.test.js'],
  },
});
```

```javascript
// Example property test structure
import fc from 'fast-check';
import { engine } from '../phc-core.js';

describe('Feature: phc-planner, Property 1: HC calculation formula', () => {
  it('ceil(volume / rate / hours) for any positive inputs', () => {
    fc.assert(
      fc.property(
        fc.integer({ min: 1, max: 100000 }),
        fc.integer({ min: 1, max: 1000 }),
        fc.float({ min: 0.1, max: 12, noNaN: true }),
        (volume, rate, hours) => {
          const result = engine.calculateShipHC(volume, rate, hours);
          expect(result).toBe(Math.ceil(volume / rate / hours));
        }
      ),
      { numRuns: 100 }
    );
  });
});
```