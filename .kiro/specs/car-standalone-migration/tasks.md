# Implementation Plan: CAR Standalone Migration

## Overview

Migracja Chute Auto-Reassign (CAR) z Tampermonkey userscriptu na standalone HTML + bridge. Podejście inkrementalne: najpierw bridge i warstwa komunikacji, potem migracja modułów w kolejności zależności, na końcu UI i inicjalizacja. Wzorzec oparty na istniejącym DAS (Direction Advisory Simulator).

Język: JavaScript (inline w HTML). Testy: Vitest + fast-check. Środowisko testowe: happy-dom.

## Tasks

- [x] 1. Set up project structure and test infrastructure
  - [x] 1.1 Create `car-standalone/` directory with `package.json`, `vitest.config.js`, and test setup
    - Create `car-standalone/package.json` with vitest, fast-check, happy-dom dependencies (follow DAS pattern)
    - Create `car-standalone/vitest.config.js` with happy-dom environment, `tests/**/*.test.js` include pattern
    - Create `car-standalone/tests/setup.js` with DOM environment setup
    - _Requirements: 1.1, 1.2_

  - [x] 1.2 Create Tampermonkey bridge userscript `tampermonkey/car-bridge.user.js`
    - Create new file based on DAS bridge pattern (`direction-advisory-simulator/tampermonkey/das-bridge.user.js`)
    - Userscript header: `@match *://drive.corp.amazon.com/*`, `@grant GM_xmlhttpRequest`, `@grant GM_setValue`, `@grant GM_getValue`, `@grant GM_registerMenuCommand`, `@grant unsafeWindow`
    - Add all `@connect` domains: `stem-eu.corp.amazon.com`, `sort-eu.aka.amazon.com`, `vinyaas-ui-eu.amazon.com`, `trans-logistics-eu.amazon.com`, `us-east-1.quicksight.aws.amazon.com`, `grafana-prod.prod.eu-west-1.grafana.insights.aft.amazon.dev`, `raw.githubusercontent.com`
    - Implement `gmFetch(opts)` wrapper returning Promise with `{status, responseText, responseHeaders}`
    - Implement bridge handler function supporting three types: `http` (proxy GM_xmlhttpRequest), `storage_get` (GM_getValue), `storage_set` (GM_setValue)
    - Register bridge via `pageWindow.__CAR_BRIDGE_REGISTER__(handler)` with polling (check every 500ms, timeout 30s)
    - Add GM_registerMenuCommand entries for manual refresh
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 3.3, 10.1, 10.6_

- [x] 2. Implement BridgeClient module
  - [x] 2.1 Create BridgeClient module in `car-standalone/js/bridge-client.js`
    - Implement `initBridge()` — register global APIs on window: `__CAR_BRIDGE_REGISTER__`, `__CAR_BRIDGE_REQUEST__`, `__CAR_STORAGE_GET__`, `__CAR_STORAGE_SET__`
    - Implement `__CAR_BRIDGE_REGISTER__(handler)` — accept bridge handler, set status to 'connected', return unregister function
    - Implement `__CAR_BRIDGE_REQUEST__(method, url, options)` — forward HTTP request to bridge handler with 30s timeout, return Promise
    - Implement `__CAR_STORAGE_GET__(key)` — forward storage read to bridge handler, return Promise
    - Implement `__CAR_STORAGE_SET__(key, value)` — forward storage write to bridge handler, return Promise
    - Implement `getBridgeStatus()`, `onBridgeStatusChange(listener)`, `getBridgeErrors()`
    - Implement 30s bridge detection timeout with error state
    - Implement `_resetBridge()` for test cleanup
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 2.5, 2.6_

  - [ ]* 2.2 Write property test: HTTP request round-trip fidelity
    - **Property 1: HTTP request round-trip fidelity**
    - Generate random HTTP request configs with `fc.record({method, url, headers, body})`
    - Assert bridge forwards all fields unchanged and response is returned without modification
    - **Validates: Requirements 2.2, 2.3**

  - [ ]* 2.3 Write property test: Bridge request timeout enforcement
    - **Property 4: Bridge request timeout enforcement**
    - Generate random delays with `fc.nat({max: 60000})`
    - Assert requests exceeding 30s are rejected with timeout error
    - **Validates: Requirements 10.5**

  - [ ]* 2.4 Write property test: Concurrent bridge requests independence
    - **Property 5: Concurrent bridge requests independence**
    - Generate arrays of 2-10 concurrent requests with `fc.array(fc.record({...}), {minLength:2, maxLength:10})`
    - Assert each request resolves/rejects independently without blocking others
    - **Validates: Requirements 10.6**

  - [ ]* 2.5 Write unit tests for BridgeClient
    - Test initBridge registers all 4 global functions on window
    - Test bridge registration sets status to 'connected'
    - Test bridge unregistration sets status to 'disconnected'
    - Test status change listeners are notified
    - Test error logging records source, message, timestamp
    - Test 30s bridge detection timeout displays error
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 2.5, 2.6_

- [x] 3. Implement StorageCache module
  - [x] 3.1 Create StorageCache module in `car-standalone/js/storage-cache.js`
    - Implement `StorageCache.init()` — async load all 16 storage keys from bridge into in-memory Map
    - Keys: `car_rules`, `car_audit_log`, `car_snapshots`, `car_settings`, `car_lock_info`, `car_proposals`, `car_rejected_cooldowns`, `car_distance_data`, `car_cluster_threshold`, `car_commercial_identifiers`, `car_low_volume_threshold`, `car_autodetect_settings`, `car_shipmap_data_v2`, `car_viz_viewport`, `car_viz_mode`, `car_show_clusters`
    - Implement `StorageCache.get(key, fallback)` — synchronous read from cache, return fallback if null/undefined
    - Implement `StorageCache.set(key, value)` — write to cache + async fire-and-forget persist to bridge with 1 retry on failure
    - Implement `StorageCache._reset()` for test cleanup
    - _Requirements: 3.4, 3.5, 16.1, 16.3_

  - [ ]* 3.2 Write property test: Storage round-trip preservation
    - **Property 2: Storage round-trip preservation**
    - Generate random key-value pairs with `fc.tuple(fc.string(), fc.jsonValue())`
    - Assert `storageSet(key, JSON.stringify(value))` then `storageGet(key)` returns exact same string
    - Assert `JSON.parse()` of result produces deeply equal object
    - **Validates: Requirements 3.1, 3.2, 3.3, 5.5, 11.3, 16.2**

  - [ ]* 3.3 Write property test: Corrupted storage graceful fallback
    - **Property 7: Corrupted storage graceful fallback**
    - Generate random keys from CAR key set and corrupted values with `fc.oneof(fc.constant(null), fc.constant(undefined), fc.constant(''), fc.string())`
    - Assert reading module falls back to default value without throwing
    - **Validates: Requirements 16.3**

  - [ ]* 3.4 Write unit tests for StorageCache
    - Test init loads all 16 keys from bridge
    - Test get returns cached value
    - Test get returns fallback for missing keys
    - Test set updates cache immediately and persists async
    - Test set retries once on persist failure
    - _Requirements: 3.4, 3.5, 16.1, 16.3_

- [x] 4. Checkpoint — Verify bridge and storage layer
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Migrate StateStore module
  - [x] 5.1 Create adapted StateStore in `car-standalone/js/state-store.js`
    - Copy StateStore module from original `tampermonkey/chute-auto-reassign.user.js` (lines ~423-445)
    - Replace `ld(key)` / `sv(key, value)` helpers (GM_getValue/GM_setValue) with `StorageCache.get(key)` / `StorageCache.set(key, value)`
    - Preserve all existing methods: `getRules`, `setRules`, `getAuditLog`, `setAuditLog`, `getSnapshots`, `setSnapshots`, `getSettings`, `setSettings`, `getProposals`, `setProposals`, `getCooldowns`, `setCooldowns`, `getLockInfo`, `setLockInfo`
    - Ensure synchronous read interface is preserved (reads from StorageCache)
    - _Requirements: 3.4, 3.5, 16.1, 16.2_

- [x] 6. Migrate Data Providers (HTTP I/O layer)
  - [x] 6.1 Migrate ForesightProvider to `car-standalone/js/foresight-provider.js`
    - Copy ForesightProvider from original script (lines ~40-218)
    - Replace `unsafeWindow.fetch()` calls with `BridgeClient.httpRequest()` (via `__CAR_BRIDGE_REQUEST__`)
    - Preserve GraphQL queries for projections and SF stats
    - Implement stale data preservation on fetch failure
    - _Requirements: 7.1, 7.8, 15.2_

  - [x] 6.2 Migrate StemClient to `car-standalone/js/stem-client.js`
    - Copy StemClient from original script (lines ~222-419)
    - Replace `gmReq()` calls with `BridgeClient.httpRequest()`
    - Preserve CSRF token fetching, GraphQL queries, and mutations (AddReservations, RemoveReservations)
    - Preserve retry logic for mutations
    - _Requirements: 7.2, 9.5, 15.3_

  - [x] 6.3 Migrate VinyaasProvider to `car-standalone/js/vinyaas-provider.js`
    - Copy VinyaasProvider from original script (lines ~2679-2759)
    - Replace `_gmReq()` with `BridgeClient.httpRequest()`
    - Preserve stale data on failure
    - _Requirements: 7.3, 7.8_

  - [x] 6.4 Migrate GrafanaProvider to `car-standalone/js/grafana-provider.js`
    - Copy GrafanaProvider from original script (lines ~2763-2919)
    - Replace `_gmReq()` with `BridgeClient.httpRequest()`
    - Preserve stale data on failure
    - _Requirements: 7.4, 7.8_

  - [x] 6.5 Migrate VistaProvider to `car-standalone/js/vista-provider.js`
    - Copy VistaProvider from original script (lines ~2923-3032)
    - Replace `_gmReq()` with `BridgeClient.httpRequest()`
    - Preserve stale data on failure
    - _Requirements: 7.5, 7.8_

  - [x] 6.6 Migrate SSPProvider to `car-standalone/js/ssp-provider.js`
    - Copy SSPProvider from original script (lines ~3036-3107)
    - Replace `_gmReq()` with `BridgeClient.httpRequest()`
    - Preserve stale data on failure
    - _Requirements: 7.6, 7.8_

  - [x] 6.7 Migrate QuickSightProvider to `car-standalone/js/quicksight-provider.js`
    - Copy QuickSightProvider from original script (lines ~3111-3208)
    - Replace `_gmReq()` with `BridgeClient.httpRequest()`
    - Preserve stale data on failure
    - _Requirements: 7.7, 7.8_

  - [ ]* 6.8 Write property test: Provider failure preserves stale data
    - **Property 3: Provider failure preserves stale data**
    - For each provider, simulate successful fetch followed by failed fetch
    - Assert previously fetched data is retained and not cleared or corrupted
    - **Validates: Requirements 7.8, 15.2**

  - [ ]* 6.9 Write unit tests for Data Providers
    - Test each provider fetches via BridgeClient.httpRequest (1 test per provider, 7 total)
    - Test StemClient CSRF token flow and mutation retry logic
    - Test stale data preservation on HTTP error for each provider
    - _Requirements: 7.1-7.8, 9.5_

- [x] 7. Checkpoint — Verify data provider layer
  - Ensure all tests pass, ask the user if questions arise.

- [x] 8. Migrate storage-dependent modules
  - [x] 8.1 Migrate DistanceManager to `car-standalone/js/distance-manager.js`
    - Copy DistanceManager from original script (lines ~785-935)
    - Replace `GM_getValue`/`GM_setValue` for `car_distance_data` with `StorageCache.get`/`StorageCache.set`
    - Replace shipmap data fetch (`GM_xmlhttpRequest` to GitHub) with `BridgeClient.httpRequest()`
    - Replace shipmap cache (`GM_getValue`/`GM_setValue` for `car_shipmap_data_v2`) with `StorageCache.get`/`StorageCache.set`
    - _Requirements: 8.9, 5.6_

  - [x] 8.2 Migrate ClusterAnalyzer to `car-standalone/js/cluster-analyzer.js`
    - Copy ClusterAnalyzer from original script (lines ~939-1050)
    - Replace `GM_getValue`/`GM_setValue` for `car_cluster_threshold` with `StorageCache.get`/`StorageCache.set`
    - _Requirements: 8.10_

  - [x] 8.3 Migrate ContainerValidator to `car-standalone/js/container-validator.js`
    - Copy ContainerValidator from original script (lines ~1054-1171)
    - Replace `GM_getValue`/`GM_setValue` for `car_commercial_identifiers` with `StorageCache.get`/`StorageCache.set`
    - _Requirements: 8.11_

  - [x] 8.4 Migrate VolumeAnalyzer to `car-standalone/js/volume-analyzer.js`
    - Copy VolumeAnalyzer from original script (lines ~1175-1233)
    - Replace `GM_getValue`/`GM_setValue` for `car_low_volume_threshold` with `StorageCache.get`/`StorageCache.set`
    - _Requirements: 8.12_

  - [x] 8.5 Migrate AutoDetector to `car-standalone/js/auto-detector.js`
    - Copy AutoDetector from original script (lines ~1655-1970)
    - Replace `GM_getValue`/`GM_setValue` for `car_autodetect_settings` with `StorageCache.get`/`StorageCache.set`
    - _Requirements: 8.3_

- [x] 9. Copy pure logic modules (unchanged)
  - [x] 9.1 Copy core logic modules to `car-standalone/js/`
    - Copy RuleEngine (unchanged) — _Requirements: 8.1_
    - Copy ProposalEngine (unchanged) — _Requirements: 8.2_
    - Copy ActionExecutor (unchanged, delegates to StemClient) — _Requirements: 9.5_
    - Copy MainLoop (unchanged, delegates to providers) — _Requirements: 9.1_
    - Copy ChangeLimitGuard (unchanged) — _Requirements: 8.6_
    - Copy SnapshotManager (unchanged, delegates to StateStore) — _Requirements: 8.7_
    - Copy SingleInstanceLock (unchanged, delegates to StateStore) — _Requirements: 8.8_
    - Copy ReasoningEngine (unchanged) — _Requirements: 8.4_
    - Copy ProposalReasoning (unchanged) — _Requirements: 8.5_
    - Copy DataMerger (unchanged) — _Requirements: 13.1, 13.2, 13.3_

  - [ ]* 9.2 Write property test: DataMerger merge completeness
    - **Property 6: DataMerger merge completeness**
    - Generate random combinations of provider data (Foresight chutes, STEM reservations, Vinyaas config, Grafana recirc, Vista containers, SSP gates) and shipmap elements
    - Assert `DataMerger.merge()` produces a Map where every shipmap element with a matching chute label has fields populated from all available data sources
    - **Validates: Requirements 13.1**

- [x] 10. Checkpoint — Verify all modules work with bridge layer
  - Ensure all tests pass, ask the user if questions arise.

- [x] 11. Migrate UI modules
  - [x] 11.1 Migrate OverlayUI to `car-standalone/js/overlay-ui.js`
    - Copy OverlayUI from original script (lines ~1974-2582)
    - Replace `GM_getValue`/`GM_setValue` for `car_viz_mode`, `car_show_clusters` with `StorageCache.get`/`StorageCache.set`
    - Change mount point from Foresight DOM injection to `#car-main` container in standalone HTML
    - Preserve all tabs: status, proposals, audit, debug
    - Preserve draggable, collapsible behavior
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

  - [x] 11.2 Migrate CanvasRenderer to `car-standalone/js/canvas-renderer.js`
    - Copy CanvasRenderer from original script (lines ~3210-3457)
    - Replace `GM_getValue`/`GM_setValue` for `car_viz_viewport` with `StorageCache.get`/`StorageCache.set`
    - Change mount point to `#car-main` container
    - Preserve zoom, pan, heatmap rendering, chute positioning
    - _Requirements: 5.1, 5.2, 5.3, 5.5_

  - [x] 11.3 Copy remaining UI modules to `car-standalone/js/`
    - Copy DashboardView (unchanged logic, mount to `#car-main`) — _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
    - Copy TooltipManager (unchanged) — _Requirements: 5.4_
    - Copy SFPanel (unchanged, mount to Canvas Map view) — _Requirements: 12.1, 12.2_
    - Copy FreeChutePanel (unchanged, mount as modal) — _Requirements: 12.3, 12.4_

  - [x] 11.4 Migrate `_loadShipmapAndStartViz` function
    - Copy from original script (lines ~4266-4316)
    - Replace `GM_xmlhttpRequest` (GitHub fetch) with `BridgeClient.httpRequest()`
    - Replace `GM_getValue`/`GM_setValue` (shipmap cache) with `StorageCache.get`/`StorageCache.set`
    - _Requirements: 5.6_

- [x] 12. Create standalone HTML skeleton with inline CSS
  - [x] 12.1 Create `car-standalone/index.html` with HTML structure and inline CSS
    - Create HTML5 document with `<meta charset="UTF-8">`, viewport meta, title "Chute Auto-Reassign — KTW3"
    - Add `<div id="car-app">` with `<div id="car-status-bar">` (bridge status indicator, view switcher) and `<div id="car-main">` (mount point)
    - Inline all CSS from original script's `GM_addStyle()` calls: OverlayUI styles, DashboardView styles, CanvasRenderer styles, SFPanel styles, FreeChutePanel styles
    - Include dark mode support with same color scheme as original
    - Use readable text colors: font-weight 600+ for labels, 700-800 for values, black (#000) light / white (#fff) dark
    - _Requirements: 1.1, 1.2, 1.4, 14.1, 14.2, 14.3, 14.4_

  - [x] 12.2 Add view switching controls to status bar
    - Implement view switcher buttons: Dashboard, Canvas Map, Monitor
    - Implement view switching logic: show/hide appropriate containers
    - Persist last active view to `car_viz_mode` via StorageCache
    - Restore last view on load
    - Monitor Overlay available as overlay on top of Dashboard and Canvas Map
    - _Requirements: 11.1, 11.2, 11.3, 11.4_

  - [x] 12.3 Add bridge connection status indicator
    - Display connection status: "Disconnected" (red), "Connected" (green), "Error" (yellow)
    - Listen to BridgeClient status changes
    - Show error overlay with installation instructions if bridge not detected in 30s
    - Show disconnection warning during operation with reconnect attempt
    - Show data freshness indicators per data source
    - _Requirements: 2.5, 2.6, 15.1, 15.4_

- [x] 13. Wire initialization flow
  - [x] 13.1 Create async initialization sequence in `car-standalone/js/app-init.js`
    - Implement `initApp()`: call `BridgeClient.initBridge()` → wait for bridge connection → call `StorageCache.init()` → restore all module state
    - After StorageCache init: call `SingleInstanceLock.acquireLock()`, `DistanceManager._restore()`, `ClusterAnalyzer._restore()`, `ContainerValidator._restore()`, `VolumeAnalyzer._restore()`, `AutoDetector._restore()`
    - After module restore: determine viz mode from StorageCache, init appropriate UI (DashboardView / CanvasRenderer+OverlayUI / OverlayUI)
    - Start MainLoop after UI init
    - Handle bridge timeout: show error overlay, do not start MainLoop
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 2.5, 8.8_

  - [x] 13.2 Inline all modules into `car-standalone/index.html`
    - Combine all JS modules (BridgeClient, StorageCache, StateStore, all providers, all core logic, all UI, app-init) into single `<script>` block in index.html
    - Preserve IIFE module pattern from original script
    - Ensure correct dependency order: BridgeClient → StorageCache → StateStore → Providers → Core Logic → UI → Init
    - Call `initApp()` at the end of the script block
    - _Requirements: 1.1, 1.2_

  - [ ]* 13.3 Write integration tests
    - Test full initialization cycle: bridge connect → StorageCache init → module restore → UI render
    - Test MainLoop executes one cycle: fetch all providers → DataMerger merge → UI update
    - Test proposal flow: generate proposal → accept → execute via bridge → audit log entry
    - Test bridge reconnection: disconnect → reconnect → resume operations
    - Test backward compatibility: load data in original script format, verify all modules work
    - _Requirements: 9.1, 13.2, 15.1, 16.1, 16.2_

- [x] 14. Final checkpoint — Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate 7 universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- This is a pure migration — no new features, all business logic modules remain unchanged
- Modules are developed as separate `.js` files for testability, then inlined into `index.html` in task 13.2
- The DAS project (`direction-advisory-simulator/`) serves as the reference implementation for bridge pattern
