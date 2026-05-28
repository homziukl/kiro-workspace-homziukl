# Design Document — DAS Bundle and Bridges

## Overview

Projekt DAS (Direction Advisory Simulator) składa się z 10 modułów ES (`storage.js`, `constraint-config.js`, `direction-map.js`, `mcp-client.js`, `dashboard.js`, `simulator.js`, `timeline.js`, `report.js`, `export.js`, `app-entry.js`) ładowanych dynamicznie przez `das-bundle.js`. Obecna architektura wymaga serwera HTTP — otwieranie `index.html` z `file://` kończy się błędem CORS przy `import()`.

Celem jest:

1. **Bundling** — zastąpienie dynamicznego `import()` jednym plikiem IIFE generowanym przez esbuild (wzorzec z `dea-report/js/dea-bundle.js`).
2. **MCP Bridge** — dodanie warstwy komunikacyjnej (`window.__DAS_MCP_CALL__`, `window.__DAS_MCP_REQUEST__`, `window.__DAS_BRIDGE_REGISTER__`) umożliwiającej Kiro lub zewnętrznym narzędziom przekazywanie danych do aplikacji.
3. **Fallback** — zachowanie istniejącego trybu ręcznego wklejania JSON jako fallback gdy bridge nie jest podłączony.

Wzorzec bundlowania jest już sprawdzony w projekcie `dea-report/` — esbuild generuje tam plik `dea-bundle.js` w formacie IIFE z globalnym `DEA`. DAS zastosuje identyczny wzorzec z globalnym `DAS`.

## Architecture

### Diagram przepływu danych

```mermaid
graph TD
    subgraph "index.html (file:// lub http://)"
        HTML["index.html<br/>&lt;script src='js/das-bundle.js' defer&gt;"]
    end

    subgraph "das-bundle.js (IIFE, window.DAS)"
        AE["app-entry.js<br/>(punkt wejścia)"]
        ST["storage.js"]
        CC["constraint-config.js"]
        DM["direction-map.js"]
        MC["mcp-client.js"]
        DB["dashboard.js"]
        SIM["simulator.js"]
        TL["timeline.js"]
        RP["report.js"]
        EX["export.js"]
        BR["bridge.js<br/>(NOWY)"]
    end

    subgraph "Zewnętrzne"
        KIRO["Kiro IDE<br/>(MCP Bridge Handler)"]
        MANUAL["Operator<br/>(ręczne wklejanie JSON)"]
    end

    HTML --> AE
    AE --> ST & CC & DM & MC & DB & SIM & TL & RP & EX
    AE --> BR
    BR -->|"window.__DAS_MCP_CALL__"| MC
    BR -->|"window.__DAS_MCP_REQUEST__"| KIRO
    KIRO -->|"window.__DAS_BRIDGE_REGISTER__"| BR
    MANUAL -->|"setManualData()"| MC
    MC --> ST
```

### Diagram procesu budowania

```mermaid
graph LR
    SRC["js/app-entry.js<br/>+ wszystkie moduły ES"]
    ESBUILD["esbuild<br/>--bundle --format=iife<br/>--global-name=DAS"]
    BUNDLE["js/das-bundle.js<br/>(IIFE, window.DAS)"]
    MAP["js/das-bundle.js.map"]

    SRC --> ESBUILD --> BUNDLE & MAP
```

### Kluczowe decyzje architektoniczne

1. **esbuild jako bundler** — identyczny wybór jak w `dea-report/`. esbuild jest już w ekosystemie projektu, jest szybki (< 100ms build) i generuje czytelny output IIFE.

2. **Nowy moduł `bridge.js`** — wydzielenie logiki bridge do osobnego modułu zamiast rozbudowy `mcp-client.js`. Powód: separation of concerns — `mcp-client.js` jest data store, `bridge.js` jest warstwą komunikacyjną.

3. **Globalne API na `window`** — bridge eksponuje 3 funkcje globalne (`__DAS_MCP_CALL__`, `__DAS_MCP_REQUEST__`, `__DAS_BRIDGE_REGISTER__`). Prefiks `__DAS_` zapobiega kolizjom z innymi skryptami.

4. **Zachowanie modułów ES** — pliki źródłowe pozostają modułami ES. Testy (vitest) importują bezpośrednio z modułów ES. Bundle jest artefaktem produkcyjnym.

## Components and Interfaces

### 1. bridge.js (NOWY moduł)

Warstwa komunikacyjna między aplikacją DAS a zewnętrznymi źródłami danych (Kiro, MCP servers).

```javascript
// ─── Typy ───────────────────────────────────────────────────────────────

/**
 * @typedef {'connected' | 'disconnected' | 'error'} BridgeStatus
 */

/**
 * @typedef {function(string, string, object): Promise<*>} BridgeHandler
 * Funkcja obsługująca żądania MCP.
 * Parametry: (source, toolName, args) → Promise<data>
 */

// ─── Stałe ──────────────────────────────────────────────────────────────

/** Timeout dla żądań bridge (ms) */
const BRIDGE_TIMEOUT = 30000;

/** Prefiks logów */
const LOG_PREFIX = '[DAS][Bridge]';

// ─── Stan wewnętrzny ────────────────────────────────────────────────────

/** @type {BridgeStatus} */
let _bridgeStatus = 'disconnected';

/** @type {BridgeHandler|null} */
let _bridgeHandler = null;

/** @type {Array<function(BridgeStatus): void>} */
let _statusListeners = [];

// ─── Interfejs publiczny ────────────────────────────────────────────────

/**
 * Pobierz aktualny status bridge.
 * @returns {BridgeStatus}
 */
export function getBridgeStatus();

/**
 * Zarejestruj listener na zmianę statusu bridge.
 * @param {function(BridgeStatus): void} listener
 * @returns {function(): void} unsubscribe function
 */
export function onBridgeStatusChange(listener);

/**
 * Inicjalizuj bridge — rejestruje globalne funkcje na window.
 * Wywoływane raz podczas startu aplikacji.
 */
export function initBridge();
```

#### Globalne API (rejestrowane przez `initBridge()`)

```javascript
/**
 * window.__DAS_MCP_CALL__(source, toolName, data)
 *
 * Callback wywoływany przez zewnętrzny bridge (Kiro) do przekazania danych.
 * Waliduje source, zapisuje dane w Data_Store, aktualizuje timestamp.
 *
 * @param {string} source — jedno z: 'ssp', 'stem', 'foresight', 'vinyaas', 'quicksight', 'skeds'
 * @param {string} toolName — nazwa narzędzia MCP (np. 'ssp_get_outbound_loads')
 * @param {*} data — payload danych
 * @returns {boolean} true jeśli dane zostały przyjęte, false jeśli odrzucone
 */

/**
 * window.__DAS_MCP_REQUEST__(source, toolName, args)
 *
 * Żądanie danych z MCP_Server przez bridge.
 * Jeśli bridge handler jest zarejestrowany — forwarduje żądanie.
 * Jeśli nie — odrzuca z błędem 'Bridge not connected'.
 *
 * @param {string} source — jedno z MCP_SOURCES
 * @param {string} toolName — nazwa narzędzia MCP
 * @param {object} args — argumenty żądania
 * @returns {Promise<*>} dane z MCP_Server
 */

/**
 * window.__DAS_BRIDGE_REGISTER__(handler)
 *
 * Rejestracja zewnętrznego bridge handlera (np. przez Kiro).
 * Ustawia status na 'connected'.
 *
 * @param {BridgeHandler} handler — funkcja obsługująca żądania
 * @returns {function(): void} unregister function (ustawia status na 'disconnected')
 */
```

### 2. mcp-client.js (modyfikacje)

Istniejący moduł — dodanie integracji z bridge:

```javascript
// Nowe eksporty (dodane do istniejących):

/**
 * Pobierz dane ze wszystkich źródeł MCP przez bridge.
 * Dla każdego źródła wywołuje window.__DAS_MCP_REQUEST__.
 * Zwraca obiekt z wynikami i błędami per source.
 *
 * @returns {Promise<{ results: Record<string, *>, errors: Record<string, string> }>}
 */
export async function fetchAllViaBridge();
```

### 3. app-entry.js (modyfikacje)

Dodanie importu i inicjalizacji bridge:

```javascript
// Nowe importy:
import { initBridge, getBridgeStatus, onBridgeStatusChange } from './bridge.js';

// W funkcji init():
// 1. Wywołanie initBridge() — rejestruje globalne API
// 2. Podpięcie onBridgeStatusChange() do aktualizacji UI panelu Data Sources
// 3. Modyfikacja handlera btn-refresh — jeśli bridge connected, użyj fetchAllViaBridge()
```

### 4. Konfiguracja esbuild (package.json)

```json
{
  "scripts": {
    "build": "esbuild js/app-entry.js --bundle --format=iife --global-name=DAS --outfile=js/das-bundle.js --sourcemap --target=es2020 --log-level=info",
    "dev": "esbuild js/app-entry.js --bundle --format=iife --global-name=DAS --outfile=js/das-bundle.js --sourcemap --target=es2020 --watch"
  },
  "devDependencies": {
    "esbuild": "^0.25.0"
  }
}
```

### 5. index.html (modyfikacje)

Jedyna zmiana — upewnienie się że `<script src="js/das-bundle.js" defer></script>` jest jedynym tagiem script (bez `type="module"`). Obecny `index.html` już spełnia ten warunek.

## Data Models

### BridgeStatus

```typescript
type BridgeStatus = 'connected' | 'disconnected' | 'error';
```

### BridgeHandler

```typescript
type BridgeHandler = (source: string, toolName: string, args: object) => Promise<any>;
```

### BridgeCallResult

```typescript
interface BridgeCallResult {
  accepted: boolean;
  source: string;
  toolName: string;
  timestamp: string;
  error?: string;
}
```

### FetchAllResult

```typescript
interface FetchAllResult {
  results: Record<string, any>;   // source → data
  errors: Record<string, string>; // source → error message
  timestamp: string;
}
```

### MCP_SOURCES (istniejący, bez zmian)

```typescript
const MCP_SOURCES = {
  SSP: 'ssp',
  STEM: 'stem',
  FORESIGHT: 'foresight',
  VINYAAS: 'vinyaas',
  QUICKSIGHT: 'quicksight',
  SKEDS: 'skeds',
};
```

### Mapowanie source → toolName (istniejące w mcp-client.js)

```typescript
const SOURCE_DEFAULT_TOOLS: Record<string, string> = {
  ssp: 'ssp_get_outbound_loads',
  stem: 'stem_get_sortation_rules',
  foresight: 'foresight_projections',
  vinyaas: 'vinyaas_stacking_filters',
  quicksight: 'quicksight_get_constraints',
  skeds: 'skeds_get_schedule',
};
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Bundle exports completeness

*For any* named export from `app-entry.js`, the bundled `DAS` global object SHALL contain a property with the same name and the property SHALL be a function (for function exports) or the same value (for constant exports).

**Validates: Requirements 2.2, 10.1**

### Property 2: Round-trip — ES module ≡ bundle output

*For any* pure function exported by `app-entry.js` and *for any* valid input arguments, calling the function via the ES module import SHALL produce an identical result to calling the same function via the `DAS` global from the bundle.

**Validates: Requirements 10.2**

### Property 3: Bridge callback stores and persists valid data

*For any* valid MCP source value (one of: ssp, stem, foresight, vinyaas, quicksight, skeds), *for any* non-null toolName string, and *for any* non-null data object, calling `window.__DAS_MCP_CALL__(source, toolName, data)` SHALL result in the data being stored in the in-memory Data_Store AND persisted to localStorage cache, with an updated timestamp for that source.

**Validates: Requirements 4.2, 4.6**

### Property 4: Bridge callback rejects invalid sources

*For any* string that is NOT one of the valid MCP source values (ssp, stem, foresight, vinyaas, quicksight, skeds), calling `window.__DAS_MCP_CALL__(invalidSource, toolName, data)` SHALL return false and SHALL NOT modify the Data_Store.

**Validates: Requirements 4.3, 4.4**

### Property 5: Bridge request forwarding round-trip

*For any* valid source, toolName, and args object, when a bridge handler is registered that returns a transformed response, calling `window.__DAS_MCP_REQUEST__(source, toolName, args)` SHALL resolve with the exact value returned by the handler, and the resolved data SHALL be stored in the Data_Store.

**Validates: Requirements 5.2**

### Property 6: Bridge error logging on failure

*For any* failed bridge request (handler throws or rejects), the Data_Store error log SHALL contain an entry with the correct `source`, a non-empty `message`, and a valid ISO timestamp.

**Validates: Requirements 5.5**

### Property 7: Bridge status invariant

*For any* sequence of bridge operations (register, unregister, successful requests, failed requests), the bridge status SHALL always be one of exactly three values: `'connected'`, `'disconnected'`, or `'error'`.

**Validates: Requirements 6.1**

### Property 8: Manual data round-trip for valid JSON

*For any* valid JSON object or array, calling `setManualData(source, JSON.stringify(data))` with a valid source SHALL result in the data being retrievable via the corresponding getter function (e.g. `getSSPLoads()` for source 'ssp'), and the retrieved data SHALL be deeply equal to the original data.

**Validates: Requirements 7.2**

### Property 9: Manual data rejection for invalid JSON

*For any* string that is NOT valid JSON (e.g. random non-JSON strings, truncated JSON, XML), calling `setManualData(source, invalidString)` SHALL throw an Error with a message containing the word "JSON" or "parse".

**Validates: Requirements 7.3**

## Error Handling

### Bridge Errors

| Scenariusz | Zachowanie | Logowanie |
|---|---|---|
| `__DAS_MCP_CALL__` z nieprawidłowym `source` | Zwraca `false`, dane ignorowane | `console.error` z opisem |
| `__DAS_MCP_CALL__` z `data === null/undefined` | Zwraca `false`, dane ignorowane | `console.warn` z opisem |
| `__DAS_MCP_REQUEST__` bez zarejestrowanego handlera | Promise rejected z `'Bridge not connected'` | Error dodany do `_errors[]` |
| `__DAS_MCP_REQUEST__` timeout (30s) | Promise rejected z `'Request timeout'` | Error dodany do `_errors[]` |
| Handler rzuca wyjątek | Promise rejected z oryginalnym błędem | Error dodany do `_errors[]`, status → `'error'` |
| `setManualData` z nieprawidłowym JSON | Rzuca `Error('Invalid JSON: ...')` | `console.error` z opisem |
| `setManualData` z `null` (nie-obiekt) | Rzuca `Error('Manual data must be an object or array')` | `console.error` |
| localStorage quota exceeded | `saveJSON` zwraca `false`, dane w pamięci OK | `console.warn` |

### Build Errors

| Scenariusz | Zachowanie |
|---|---|
| Błąd składni w module ES | esbuild wyświetla lokalizację błędu, exit code ≠ 0 |
| Brakujący import | esbuild wyświetla ścieżkę i nazwę, exit code ≠ 0 |
| Cykliczna zależność | esbuild obsługuje cykliczne zależności (tree-shaking) |

### Graceful Degradation

Aplikacja działa w trzech trybach, od najlepszego do najgorszego:

1. **Bridge connected** — pełna automatyzacja, dane pobierane przez `__DAS_MCP_REQUEST__`
2. **Bridge disconnected, cache available** — dane z localStorage, UI pokazuje "stale" timestamps
3. **Bridge disconnected, no cache** — ręczne wklejanie JSON, UI pokazuje "Nie połączono"

Przejścia między trybami są automatyczne i nie wymagają przeładowania strony.

## Testing Strategy

### Podejście dwutorowe

1. **Testy jednostkowe (vitest)** — weryfikacja konkretnych przykładów, edge cases, integracji komponentów
2. **Testy property-based (fast-check + vitest)** — weryfikacja uniwersalnych właściwości na losowych danych

Oba podejścia są komplementarne: testy jednostkowe łapią konkretne bugi, testy property-based weryfikują ogólną poprawność.

### Konfiguracja property-based testing

- **Biblioteka**: `fast-check` (już w devDependencies)
- **Framework**: `vitest` (już skonfigurowany)
- **Minimum iteracji**: 100 per property test
- **Tag format**: `Feature: das-bundle-and-bridges, Property {number}: {property_text}`

### Plan testów

#### Property-Based Tests (9 properties)

| Property | Plik testowy | Opis |
|---|---|---|
| 1 | `tests/bundle-exports.test.js` | Bundle exports completeness |
| 2 | `tests/bundle-roundtrip.test.js` | ES module ≡ bundle output (pure functions) |
| 3 | `tests/bridge.test.js` | Bridge callback stores valid data |
| 4 | `tests/bridge.test.js` | Bridge callback rejects invalid sources |
| 5 | `tests/bridge.test.js` | Bridge request forwarding round-trip |
| 6 | `tests/bridge.test.js` | Bridge error logging on failure |
| 7 | `tests/bridge.test.js` | Bridge status invariant |
| 8 | `tests/mcp-client-manual.test.js` | Manual data round-trip |
| 9 | `tests/mcp-client-manual.test.js` | Manual data rejection |

#### Unit Tests (example-based)

| Obszar | Plik testowy | Scenariusze |
|---|---|---|
| Bridge init | `tests/bridge.test.js` | Globalne funkcje zarejestrowane na window |
| Bridge register/unregister | `tests/bridge.test.js` | Status transitions: disconnected → connected → disconnected |
| Bridge timeout | `tests/bridge.test.js` | Request timeout po 30s (z fake timers) |
| Bridge null data | `tests/bridge.test.js` | __DAS_MCP_CALL__ z null/undefined data |
| Refresh button | `tests/app-integration.test.js` | Button disabled during fetch, re-enabled after |
| Refresh partial failure | `tests/app-integration.test.js` | 3/6 sources fail, 3/6 succeed |
| Build output | `tests/build.test.js` | IIFE format, DAS global, source map |

#### Smoke Tests

| Obszar | Weryfikacja |
|---|---|
| package.json | build script, dev script, esbuild w devDependencies |
| index.html | Jeden `<script>` tag, brak `type="module"`, defer attribute |
| Bundle content | Brak zewnętrznych URL (CDN), zawiera identyfikatory z każdego modułu |

#### Integration Tests

| Obszar | Weryfikacja |
|---|---|
| npm run build | Produkuje das-bundle.js i das-bundle.js.map |
| Bundle w DOM | DOMContentLoaded → init() wywołane |
| fetchAllViaBridge | 6 żądań do 6 źródeł, wyniki w Data_Store |

### Struktura plików testowych

```
direction-advisory-simulator/
  tests/
    bridge.test.js          ← Property 3-7 + unit tests bridge
    bundle-exports.test.js  ← Property 1
    bundle-roundtrip.test.js ← Property 2
    mcp-client-manual.test.js ← Property 8-9
    app-integration.test.js ← Integration tests (refresh, UI)
    build.test.js           ← Build output verification
```
