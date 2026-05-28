# Requirements Document — CAR Standalone Migration

## Introduction

Migracja istniejącego skryptu Tampermonkey **Chute Auto-Reassign (CAR)** (~4320 linii, ~30 modułów) z hostowania na stronie Foresight (`sort-eu.aka.amazon.com/foresight/`) do samodzielnej aplikacji HTML hostowanej na Amazon Drive (`drive.corp.amazon.com`). Architektura oparta na wzorcu WatchSorter 2.0 (Direction Advisory Simulator): standalone HTML z inline JS/CSS + Tampermonkey bridge do obsługi cross-origin requests i persistent storage.

Jest to **czysta migracja architekturalna** — bez nowych funkcji, jedynie zmiana sposobu hostowania i komunikacji z API.

## Glossary

- **CAR**: Chute Auto-Reassign — system automatycznego przesuwania kierunków (stacking filters) między chutami sortera
- **Bridge**: Tampermonkey userscript działający na domenie `drive.corp.amazon.com`, udostępniający GM_xmlhttpRequest i GM_setValue/GM_getValue stronie HTML
- **Standalone_App**: Samodzielna aplikacja HTML z inline JS/CSS, hostowana na Amazon Drive
- **GM_API**: Zestaw API Tampermonkey: GM_xmlhttpRequest (cross-origin HTTP), GM_setValue/GM_getValue (persistent storage), GM_addStyle (CSS injection)
- **Dashboard_View**: Widok kolumnowy z listą chutów pogrupowanych po kierunkach, statusami i propozycjami
- **Canvas_Map**: Pełnoekranowa mapa heatmap chutów z pozycjami z shipmap, zoom/pan, tooltipami
- **Monitor_Overlay**: Kompaktowy panel nakładkowy z zakładkami: status, propozycje, audit log, debug
- **Stacking_Filter**: Kierunek sortacji (np. AMZL-DAH1-ND) przypisany do chuta w STEM
- **STEM**: Sort-center Equipment Management — system zarządzania przypisaniami chutów
- **Foresight**: System prognoz sortacji — dane o WIP, pojemności, wolumenach per chute
- **Proposal**: Propozycja zmiany przypisania chuta wygenerowana przez RuleEngine lub AutoDetector
- **Operating_Mode**: Tryb pracy CAR: ADVISOR (propozycje), DRY_RUN (logowanie), AUTO (auto-wykonanie)
- **Data_Provider**: Moduł pobierający dane z zewnętrznego API (ForesightProvider, StemProvider, VinyaasProvider, GrafanaProvider, VistaProvider, SSPProvider, QuickSightProvider)
- **StateStore**: Moduł persystencji danych przez GM_setValue/GM_getValue (reguły, audit log, snapshoty, ustawienia, propozycje, cooldowny)

## Requirements

### Requirement 1: Standalone HTML Application Structure

**User Story:** As a KTW3 operator, I want to access CAR as a standalone HTML page on Amazon Drive, so that I don't need the Foresight page open to use the tool.

#### Acceptance Criteria

1. THE Standalone_App SHALL be a single HTML file with all JavaScript and CSS inlined
2. WHEN the Standalone_App is loaded in a browser, THE Standalone_App SHALL render the user interface without requiring any external JavaScript or CSS files
3. THE Standalone_App SHALL be hosted at `https://drive.corp.amazon.com/personal/homziukl/Ai Sorter/index.html`
4. THE Standalone_App SHALL NOT depend on any DOM elements or scripts from the Foresight page

### Requirement 2: Tampermonkey Bridge for Cross-Origin Requests

**User Story:** As a KTW3 operator, I want the standalone app to communicate with Amazon internal APIs through a Tampermonkey bridge, so that cross-origin restrictions are bypassed.

#### Acceptance Criteria

1. THE Bridge SHALL be a Tampermonkey userscript matching `drive.corp.amazon.com` domain
2. THE Bridge SHALL expose GM_xmlhttpRequest to the Standalone_App via a well-defined interface
3. WHEN the Standalone_App sends a cross-origin request through the Bridge, THE Bridge SHALL forward the request using GM_xmlhttpRequest and return the response
4. THE Bridge SHALL support all connected domains: `stem-eu.corp.amazon.com`, `sort-eu.aka.amazon.com`, `vinyaas-ui-eu.amazon.com`, `trans-logistics-eu.amazon.com`, `us-east-1.quicksight.aws.amazon.com`, `grafana-prod.prod.eu-west-1.grafana.insights.aft.amazon.dev`, `raw.githubusercontent.com`
5. IF the Bridge is not detected within 30 seconds, THEN THE Standalone_App SHALL display a clear error message indicating the bridge is required
6. WHEN the Bridge connects to the Standalone_App, THE Standalone_App SHALL update its connection status indicator to "connected"

### Requirement 3: Persistent Storage via Bridge

**User Story:** As a KTW3 operator, I want my settings, rules, and audit logs to persist between sessions, so that I don't lose configuration when I close the browser.

#### Acceptance Criteria

1. THE Bridge SHALL expose GM_setValue and GM_getValue to the Standalone_App via the bridge interface
2. WHEN the Standalone_App requests to store data, THE Bridge SHALL persist the data using GM_setValue with the same key namespace as the original script (prefixed with `car_`)
3. WHEN the Standalone_App requests to read data, THE Bridge SHALL retrieve the data using GM_getValue and return it to the Standalone_App
4. THE StateStore module SHALL use the Bridge for all persistence operations instead of calling GM_setValue/GM_getValue directly
5. THE Standalone_App SHALL preserve all existing storage keys: `car_rules`, `car_audit_log`, `car_snapshots`, `car_settings`, `car_lock_info`, `car_proposals`, `car_rejected_cooldowns`, `car_distance_data`, `car_cluster_threshold`, `car_commercial_identifiers`, `car_low_volume_threshold`, `car_autodetect_settings`, `car_shipmap_data_*`, `car_viz_viewport`

### Requirement 4: Dashboard View Migration

**User Story:** As a KTW3 operator, I want the Dashboard View to work identically in the standalone app, so that I can monitor chute assignments in the column-based layout.

#### Acceptance Criteria

1. THE Standalone_App SHALL render the Dashboard_View with the same column-based layout as the original script
2. WHEN Foresight and STEM data are loaded, THE Dashboard_View SHALL display chutes grouped by stacking filter with WIP counts, capacity percentages, and divert statuses
3. THE Dashboard_View SHALL support sorting and filtering chutes by direction, WIP level, and status
4. WHEN a proposal exists for a chute, THE Dashboard_View SHALL display the proposal indicator with accept/reject controls
5. THE Dashboard_View SHALL update automatically when new data arrives from the Bridge

### Requirement 5: Canvas Map Migration

**User Story:** As a KTW3 operator, I want the Canvas Map (fullscreen heatmap) to work identically in the standalone app, so that I can visualize chute positions and statuses spatially.

#### Acceptance Criteria

1. THE Standalone_App SHALL render the Canvas_Map using HTML5 Canvas with the same zoom, pan, and rendering logic as the original script
2. WHEN shipmap data is loaded, THE Canvas_Map SHALL position chutes, gates, boxes, and bags according to their coordinates
3. THE Canvas_Map SHALL color-code chutes based on WIP thresholds (low, medium, high) using the same color scheme as the original script
4. WHEN the user hovers over a chute on the Canvas_Map, THE TooltipManager SHALL display chute details including label, direction, WIP count, capacity, and container count
5. THE Canvas_Map SHALL persist viewport state (zoom level, pan position) using the Bridge storage
6. THE Canvas_Map SHALL load shipmap element data from GitHub via the Bridge and cache it in persistent storage

### Requirement 6: Monitor Overlay Migration

**User Story:** As a KTW3 operator, I want the Monitor Overlay (compact panel) to work identically in the standalone app, so that I can monitor CAR status, proposals, and audit log in a compact view.

#### Acceptance Criteria

1. THE Standalone_App SHALL render the Monitor_Overlay as a draggable, collapsible panel with tabs: status, proposals, audit, debug
2. WHEN the MainLoop is running, THE Monitor_Overlay status tab SHALL display cycle count, last cycle time, operating mode, and data freshness indicators
3. THE Monitor_Overlay proposals tab SHALL list active proposals with accept/reject/details controls
4. THE Monitor_Overlay audit tab SHALL display the audit log with timestamps, actions, and results
5. THE Monitor_Overlay debug tab SHALL display debug entries and console output

### Requirement 7: Data Provider Migration

**User Story:** As a KTW3 operator, I want all data providers to fetch data through the bridge, so that the standalone app has access to the same data sources as the original script.

#### Acceptance Criteria

1. THE ForesightProvider SHALL fetch facility projections and SF statistics via the Bridge using the same GraphQL queries as the original script
2. THE StemProvider SHALL fetch sortation rules and execute mutations (add/remove reservations) via the Bridge using the same GraphQL queries as the original script
3. THE VinyaasProvider SHALL fetch node configuration and stacking filter definitions via the Bridge
4. THE GrafanaProvider SHALL fetch recirculation data from Grafana via the Bridge
5. THE VistaProvider SHALL fetch container counts per location via the Bridge
6. THE SSPProvider SHALL fetch outbound dock data and gate-to-direction mappings via the Bridge
7. THE QuickSightProvider SHALL fetch historical volume data via the Bridge
8. IF a Data_Provider request fails, THEN THE Standalone_App SHALL log the error and continue operating with stale data

### Requirement 8: Core Logic Module Migration

**User Story:** As a KTW3 operator, I want all core logic modules to function identically in the standalone app, so that proposal generation, rule evaluation, and safety checks work the same way.

#### Acceptance Criteria

1. THE RuleEngine SHALL evaluate rules and generate triggered actions identically to the original script
2. THE ProposalEngine SHALL generate, score, and manage proposals identically to the original script
3. THE AutoDetector SHALL detect scenarios (high WIP, commercial on cart, far from gate) identically to the original script
4. THE ReasoningEngine SHALL generate reasoning text for proposals identically to the original script
5. THE ProposalReasoning SHALL generate full justification text identically to the original script
6. THE ChangeLimitGuard SHALL enforce change limits per cycle identically to the original script
7. THE SnapshotManager SHALL create and restore STEM snapshots identically to the original script
8. THE SingleInstanceLock SHALL prevent multiple CAR instances from running simultaneously
9. THE DistanceManager SHALL load, cache, and query gate-to-chute distances identically to the original script
10. THE ClusterAnalyzer SHALL analyze direction clustering identically to the original script
11. THE ContainerValidator SHALL validate commercial container assignments identically to the original script
12. THE VolumeAnalyzer SHALL analyze low-volume directions identically to the original script

### Requirement 9: MainLoop and Operating Modes

**User Story:** As a KTW3 operator, I want the main loop and operating modes to work identically in the standalone app, so that I can run CAR in ADVISOR, DRY_RUN, or AUTO mode.

#### Acceptance Criteria

1. THE MainLoop SHALL execute periodic cycles (fetch data → evaluate rules → generate proposals → optionally execute) at the same intervals as the original script
2. WHEN the Operating_Mode is ADVISOR, THE MainLoop SHALL generate proposals without executing them
3. WHEN the Operating_Mode is DRY_RUN, THE MainLoop SHALL log proposed actions without executing them
4. WHEN the Operating_Mode is AUTO, THE MainLoop SHALL execute approved proposals automatically via the ActionExecutor
5. THE ActionExecutor SHALL execute STEM mutations (add/remove reservations) via the Bridge with the same retry and error handling logic as the original script

### Requirement 10: Bridge Communication Protocol

**User Story:** As a developer, I want a well-defined communication protocol between the standalone app and the bridge, so that the integration is reliable and maintainable.

#### Acceptance Criteria

1. THE Bridge SHALL register itself with the Standalone_App by calling a global registration function on the window object
2. THE Standalone_App SHALL expose a global API for the Bridge to register: `window.__CAR_BRIDGE_REGISTER__(handler)`
3. THE Standalone_App SHALL expose a global API for requesting data: `window.__CAR_BRIDGE_REQUEST__(method, url, options)`
4. THE Standalone_App SHALL expose a global API for storage operations: `window.__CAR_STORAGE_GET__(key)` and `window.__CAR_STORAGE_SET__(key, value)`
5. WHEN a bridge request times out after 30 seconds, THE Standalone_App SHALL reject the request with a timeout error
6. THE Bridge SHALL support concurrent requests without blocking

### Requirement 11: View Switching

**User Story:** As a KTW3 operator, I want to switch between Dashboard View, Canvas Map, and Monitor Overlay, so that I can use the view most appropriate for my current task.

#### Acceptance Criteria

1. THE Standalone_App SHALL provide controls to switch between Dashboard_View, Canvas_Map, and Monitor_Overlay
2. WHEN the user switches views, THE Standalone_App SHALL preserve the state of the previous view
3. THE Standalone_App SHALL remember the last active view in persistent storage and restore it on next load
4. THE Monitor_Overlay SHALL be available as an overlay on top of both Dashboard_View and Canvas_Map

### Requirement 12: SFPanel and FreeChutePanel Migration

**User Story:** As a KTW3 operator, I want the SF Panel (stacking filter sidebar) and Free Chute Panel (unassigned chutes modal) to work in the standalone app, so that I can browse directions and find available chutes.

#### Acceptance Criteria

1. THE SFPanel SHALL render as a left sidebar in Canvas_Map view with stacking filter overview, search, and sorting
2. WHEN the user selects a stacking filter in the SFPanel, THE Canvas_Map SHALL highlight chutes assigned to that filter
3. THE FreeChutePanel SHALL render as a modal showing chutes with no direction assigned
4. THE FreeChutePanel SHALL support filtering by chute type (cart, ampale, pallet) and sorting by location

### Requirement 13: DataMerger Migration

**User Story:** As a developer, I want the DataMerger to combine data from all providers into a unified chute model, so that UI components have a single source of truth.

#### Acceptance Criteria

1. THE DataMerger SHALL merge data from ForesightProvider, StemProvider, VinyaasProvider, GrafanaProvider, VistaProvider, and SSPProvider into a unified per-chute data structure
2. WHEN any Data_Provider updates its data, THE DataMerger SHALL re-merge and notify dependent UI components
3. THE DataMerger SHALL preserve the same merged data schema as the original script

### Requirement 14: CSS and Styling Migration

**User Story:** As a KTW3 operator, I want the standalone app to look and feel the same as the original script, so that the transition is seamless.

#### Acceptance Criteria

1. THE Standalone_App SHALL include all CSS styles inline within the HTML file
2. THE Standalone_App SHALL use the same color scheme, font sizes, and layout as the original script
3. THE Standalone_App SHALL support dark mode with the same dark mode styling as the original script
4. THE Standalone_App SHALL use readable text colors: minimum font-weight 600 for labels, 700-800 for numeric values, black (#000) in light mode and white (#fff) in dark mode for text

### Requirement 15: Error Handling and Resilience

**User Story:** As a KTW3 operator, I want the standalone app to handle errors gracefully, so that a single API failure doesn't crash the entire application.

#### Acceptance Criteria

1. IF the Bridge disconnects during operation, THEN THE Standalone_App SHALL display a disconnection warning and attempt to reconnect
2. IF a Data_Provider fails to fetch data, THEN THE Standalone_App SHALL continue operating with the last successfully fetched data
3. IF a STEM mutation fails, THEN THE ActionExecutor SHALL log the error, mark the proposal as failed, and continue with the next proposal
4. THE Standalone_App SHALL display data freshness indicators showing the age of each data source

### Requirement 16: Backward Compatibility of Stored Data

**User Story:** As a KTW3 operator, I want my existing CAR settings and data to be available in the standalone app, so that I don't need to reconfigure everything.

#### Acceptance Criteria

1. THE Standalone_App SHALL read existing data stored by the original Tampermonkey script using the same GM_setValue/GM_getValue keys
2. WHEN the Standalone_App writes data, THE data format SHALL be compatible with the original script's expected format
3. THE Standalone_App SHALL handle missing or corrupted stored data gracefully by falling back to default values
