# Requirements Document

## Introduction

Projekt Direction Advisory Simulator (DAS) działa obecnie jako zestaw modułów ES (`import`/`export`) ładowanych dynamicznie przez `das-bundle.js`. Przy otwieraniu `index.html` z dysku (`file://`) przeglądarka blokuje import modułów ES z powodu CORS, co wymusza użycie serwera HTTP. Celem jest:

1. **JS Bundle** — zbudowanie jednego pliku `das-bundle.js` zawierającego cały kod aplikacji (analogicznie do `dea-report/js/dea-bundle.js`), tak aby `index.html` działał bezpośrednio z dysku bez serwera.
2. **Działające MCP Bridge** — uzupełnienie `mcp-client.js` o mechanizm bridge, który umożliwi komunikację z serwerami MCP (SSP, STEM, Foresight, Vinyaas, QuickSight, SKEDS) z poziomu przeglądarki, z zachowaniem fallbacku na ręczne wklejanie danych.

## Glossary

- **DAS**: Direction Advisory Simulator — aplikacja webowa do symulacji i walidacji advisory kierunków na site KTW3
- **Bundle**: Pojedynczy plik JavaScript zawierający cały kod aplikacji, wygenerowany przez bundler (esbuild), gotowy do uruchomienia z `file://`
- **MCP_Bridge**: Warstwa komunikacyjna umożliwiająca przeglądarce wysyłanie żądań do serwerów MCP; w kontekście `file://` bridge działa przez Kiro (IDE) lub ręczne wklejanie danych
- **MCP_Server**: Serwer implementujący Model Context Protocol, udostępniający narzędzia (tools) do pobierania danych z systemów operacyjnych (SSP, STEM, Foresight itd.)
- **MCP_Source**: Jedno ze źródeł danych: SSP, STEM, Foresight, Vinyaas, QuickSight, SKEDS
- **Data_Store**: Wewnętrzny magazyn danych w `mcp-client.js` przechowujący dane z MCP_Source w pamięci i localStorage
- **Bundler**: Narzędzie (esbuild) kompilujące moduły ES do jednego pliku IIFE
- **IIFE**: Immediately Invoked Function Expression — wzorzec opakowujący kod w samowywołującą się funkcję, kompatybilny z `file://`
- **App_Entry**: Moduł `app-entry.js` — punkt wejścia aplikacji, importujący i re-eksportujący wszystkie moduły DAS
- **DAS_Namespace**: Obiekt `window.DAS` eksponujący kluczowe funkcje aplikacji do debugowania z konsoli przeglądarki
- **Fallback_Mode**: Tryb pracy bez połączenia z MCP_Server — dane wklejane ręcznie przez operatora w formacie JSON
- **Bridge_Callback**: Funkcja `window.__DAS_MCP_CALL__` wywoływana przez bridge do komunikacji z MCP_Server

## Requirements

### Requirement 1: Konfiguracja bundlera

**User Story:** Jako developer, chcę mieć skonfigurowany bundler w projekcie DAS, aby móc generować plik bundle jednym poleceniem.

#### Acceptance Criteria

1. THE Bundler SHALL be configured as an npm script `build` in `package.json` using esbuild
2. WHEN the `npm run build` command is executed, THE Bundler SHALL produce a single file `js/das-bundle.js` from `js/app-entry.js`
3. THE Bundler SHALL output the bundle in IIFE format with the global name `DAS`
4. THE Bundler SHALL target `es2020` to ensure compatibility with modern browsers
5. THE Bundler SHALL include a source map file `js/das-bundle.js.map` for debugging
6. IF the build fails due to a syntax or import error, THEN THE Bundler SHALL display a descriptive error message and exit with a non-zero code

### Requirement 2: Struktura pliku bundle

**User Story:** Jako developer, chcę aby wygenerowany bundle zawierał cały kod aplikacji w jednym pliku, aby `index.html` działał z `file://`.

#### Acceptance Criteria

1. THE Bundle SHALL contain all code from modules: storage.js, constraint-config.js, direction-map.js, mcp-client.js, dashboard.js, simulator.js, timeline.js, report.js, export.js, app-entry.js
2. THE Bundle SHALL expose the DAS_Namespace on `window.DAS` with all exported functions from App_Entry
3. WHEN `index.html` is opened via `file://` protocol, THE Bundle SHALL load and initialize the application without errors
4. THE Bundle SHALL register a `DOMContentLoaded` event listener that calls the `init()` function
5. THE Bundle SHALL NOT depend on any external CDN or network resources at runtime

### Requirement 3: Kompatybilność index.html z bundle

**User Story:** Jako operator, chcę otworzyć `index.html` bezpośrednio z dysku i korzystać z pełnej funkcjonalności aplikacji.

#### Acceptance Criteria

1. THE `index.html` SHALL reference `js/das-bundle.js` via a single `<script>` tag with `defer` attribute
2. THE `index.html` SHALL NOT contain any `<script type="module">` tags
3. WHEN `index.html` is loaded via `file://`, THE DAS application SHALL render all UI panels (summary bar, timeline, simulation, direction map, config, history, report, data sources)
4. WHEN `index.html` is loaded via `http://`, THE DAS application SHALL function identically to the `file://` version

### Requirement 4: MCP Bridge — callback interface

**User Story:** Jako developer integrujący DAS z Kiro, chcę mieć zdefiniowany interfejs bridge, aby Kiro mogło przekazywać dane z MCP_Server do aplikacji.

#### Acceptance Criteria

1. THE MCP_Bridge SHALL expose a global function `window.__DAS_MCP_CALL__` that accepts parameters `(source, toolName, data)`
2. WHEN `window.__DAS_MCP_CALL__` is called with valid source, toolName, and data, THE Data_Store SHALL store the data and update the corresponding MCP_Source timestamp
3. THE MCP_Bridge SHALL validate that `source` is one of the defined MCP_Source values (ssp, stem, foresight, vinyaas, quicksight, skeds)
4. IF `source` is not a valid MCP_Source value, THEN THE MCP_Bridge SHALL log an error and ignore the call
5. IF `data` is null or undefined, THEN THE MCP_Bridge SHALL log a warning and ignore the call
6. WHEN data is received via Bridge_Callback, THE Data_Store SHALL persist the data to localStorage cache

### Requirement 5: MCP Bridge — request interface

**User Story:** Jako developer, chcę aby aplikacja mogła żądać danych z MCP_Server przez bridge, aby panel "Odśwież dane" działał automatycznie.

#### Acceptance Criteria

1. THE MCP_Bridge SHALL expose a function `window.__DAS_MCP_REQUEST__` that accepts parameters `(source, toolName, args)` and returns a Promise
2. WHEN `window.__DAS_MCP_REQUEST__` is called and an external bridge handler is registered, THE MCP_Bridge SHALL forward the request to the handler and resolve the Promise with the response data
3. WHEN `window.__DAS_MCP_REQUEST__` is called and no external bridge handler is registered, THE MCP_Bridge SHALL reject the Promise with a descriptive error message indicating that the bridge is not connected
4. THE MCP_Bridge SHALL set a timeout of 30 seconds for each request; IF the timeout is exceeded, THEN THE MCP_Bridge SHALL reject the Promise with a timeout error
5. WHEN a request fails, THE MCP_Bridge SHALL record the error in the Data_Store error log with source, message, and timestamp

### Requirement 6: MCP Bridge — status i diagnostyka

**User Story:** Jako operator, chcę widzieć status połączenia z MCP bridge w panelu "Źródła danych", aby wiedzieć czy dane są aktualne.

#### Acceptance Criteria

1. THE MCP_Bridge SHALL track connection status as one of: 'connected', 'disconnected', 'error'
2. WHEN an external bridge handler registers via `window.__DAS_BRIDGE_REGISTER__`, THE MCP_Bridge SHALL update status to 'connected'
3. WHEN the bridge handler is removed or a request fails with a connection error, THE MCP_Bridge SHALL update status to 'disconnected' or 'error'
4. THE Data_Sources panel SHALL display the bridge connection status with a color-coded indicator (green for connected, yellow for stale, red for error, gray for disconnected)
5. WHEN the bridge status changes, THE Data_Sources panel SHALL update the status indicator within 1 second

### Requirement 7: Fallback na ręczne wklejanie danych

**User Story:** Jako operator bez dostępu do MCP bridge, chcę wklejać dane ręcznie w formacie JSON, aby korzystać z aplikacji offline.

#### Acceptance Criteria

1. WHILE the MCP_Bridge status is 'disconnected', THE DAS application SHALL display the manual data paste area prominently in the Data Sources panel
2. WHEN an operator pastes valid JSON into the manual data area and clicks "Wklej dane", THE Data_Store SHALL parse and store the data for the selected MCP_Source
3. IF the pasted JSON is invalid, THEN THE DAS application SHALL display a descriptive error message below the paste area
4. THE Fallback_Mode SHALL work identically whether `index.html` is opened via `file://` or `http://`

### Requirement 8: Przycisk "Odśwież dane" z bridge

**User Story:** Jako operator, chcę kliknąć "Odśwież dane" i automatycznie pobrać aktualne dane ze wszystkich źródeł MCP, aby nie wklejać danych ręcznie.

#### Acceptance Criteria

1. WHEN the operator clicks "Odśwież dane" and the MCP_Bridge status is 'connected', THE DAS application SHALL request data from all 6 MCP_Source endpoints via the bridge
2. WHEN all requests complete successfully, THE DAS application SHALL update the summary bar, timeline, alerts, and data source timestamps
3. IF one or more requests fail, THEN THE DAS application SHALL display which sources failed and still process data from successful sources
4. WHILE data is being fetched, THE "Odśwież dane" button SHALL be disabled and display a loading indicator
5. WHEN the MCP_Bridge status is 'disconnected', THE "Odśwież dane" button SHALL still be clickable but SHALL use cached data from localStorage and display a notification that bridge is not connected

### Requirement 9: Skrypt build w CI/development workflow

**User Story:** Jako developer, chcę mieć skrypt `npm run build` oraz `npm run dev` do budowania i rozwijania aplikacji.

#### Acceptance Criteria

1. THE `package.json` SHALL contain a `build` script that generates the production bundle
2. THE `package.json` SHALL contain a `dev` script that watches for file changes and rebuilds the bundle automatically
3. WHEN `npm run build` completes successfully, THE Bundler SHALL log the output file size and build time
4. THE `esbuild` package SHALL be added to `devDependencies` in `package.json`

### Requirement 10: Round-trip — moduły ES i bundle

**User Story:** Jako developer, chcę mieć pewność że bundle zawiera dokładnie ten sam kod co moduły ES, aby testy jednostkowe na modułach ES były reprezentatywne dla bundle.

#### Acceptance Criteria

1. THE Bundle SHALL export all functions that are exported by App_Entry module
2. FOR ALL exported functions from App_Entry, THE Bundle SHALL produce identical results when called with the same arguments as the corresponding ES module function (round-trip property)
3. WHEN a new function is added to App_Entry exports, THE Bundle SHALL automatically include it after rebuild without manual configuration changes
