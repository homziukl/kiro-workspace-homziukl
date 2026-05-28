# Implementation Plan: Car Approval Panels

## Overview

Implementacja dwóch nowych paneli informacyjnych w CAR Standalone:
1. **Overloaded Chutes Panel** — sekcja alertów u góry Dashboard z chute'ami powyżej progu WIP
2. **Sort-Code Overview Panel** — pełnoekranowy widok z tabelą kierunków i sort-code'ów

Podejście inkrementalne: najpierw warstwa danych (StateStore, VinyaasProvider), potem Overloaded Panel z testami, potem Sort-Code Panel z testami, na końcu integracja i wiring.

## Tasks

- [x] 1. Extend data layer with overloaded threshold and sort-code reverse mapping
  - [x] 1.1 Add `overloadedThreshold: 150` to `DEFAULT_SETTINGS` in `state-store.js`
    - Add the new key to the `DEFAULT_SETTINGS` object
    - Ensure `StateStore.getSettings()` returns the threshold with fallback to 150
    - _Requirements: 4.1, 4.2_

  - [x] 1.2 Add `_sfToSortCodes` reverse mapping and `getSortCodesForSF()` to `vinyaas-provider.js`
    - Create `_sfToSortCodes` Map (SF name → string[]) populated during `fetch()`
    - Iterate `elements` rows, extract SF and sort-code columns, build reverse map
    - Export new `getSortCodesForSF(sfName)` method returning array of sort codes
    - _Requirements: 7.1, 7.2_

- [x] 2. Implement Overloaded Chutes Panel module
  - [x] 2.1 Create `car-standalone/js/overloaded-panel.js` with core logic
    - Implement `getOverloadedChutes(merged, threshold)` — filter merged map by `wipCount > threshold`, sort descending
    - Implement `getWipColor(wipCount)` — return `#f39c12` for high (151-300), `#e74c3c` for critical (>300)
    - Implement `getHTML(merged, settings)` — generate HTML string with overloaded chute cards
    - Each card shows: chute name, WIP count, shortened SF, SLAM, recirc, volume bars (next 15/30/60)
    - Empty state: "✅ Brak przeciążonych chute'ów" compact message
    - Null data state: "⚠ Brak danych Foresight" warning
    - Display timestamp of last Foresight refresh
    - Use dark theme colors (#1a1a2e bg, #0f3460 header, #333 borders, #fff text)
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 2.3, 2.4, 3.3, 11.1, 11.3, 11.5_

  - [x] 2.2 Implement `bindEvents(container, showDetailPopup)` in `overloaded-panel.js`
    - Bind click on each chute card to call `showDetailPopup(mc, clientX, clientY)`
    - Copy `stemDirection` to clipboard on click (consistent with Dashboard behavior)
    - _Requirements: 3.1, 3.2_

  - [x]* 2.3 Write property tests for Overloaded Panel (P1-P4) in `car-standalone/tests/overloaded-panel.test.js`
    - **Property 1: Overloaded filter returns exactly chutes above threshold**
    - **Validates: Requirements 1.2, 4.1**
    - **Property 2: Overloaded card HTML contains all required fields**
    - **Validates: Requirements 1.4**
    - **Property 3: WIP level color mapping**
    - **Validates: Requirements 1.5**
    - **Property 4: Overloaded chutes sorted by WIP descending**
    - **Validates: Requirements 1.6**
    - Use fast-check generators for random merged chute maps and thresholds
    - Minimum 100 iterations per property

  - [x]* 2.4 Write unit tests for Overloaded Panel in `car-standalone/tests/overloaded-panel.test.js`
    - Test empty state renders "Brak przeciążonych" message
    - Test null Foresight data renders warning
    - Test timestamp is displayed
    - Test volume bars are rendered for each card
    - Test default threshold is 150
    - Test white text on dark background (font-weight checks)
    - _Requirements: 1.3, 2.3, 2.4, 3.3, 4.2, 11.1_

- [x] 3. Integrate Overloaded Panel into Dashboard
  - [x] 3.1 Modify `dashboard-view.js` to import and render OverloadedPanel
    - Import `OverloadedPanel` from `./overloaded-panel.js`
    - Import `StateStore` for reading `overloadedThreshold`
    - In `render()`: call `OverloadedPanel.getHTML(merged, settings)` and insert HTML before column grid
    - In `_bindEvents()`: call `OverloadedPanel.bindEvents(container, _showDetailPopup)`
    - Panel updates automatically when `render()` is called (every 60s Foresight refresh cycle)
    - _Requirements: 1.1, 2.1, 2.2, 4.3_

  - [x] 3.2 Add threshold slider to Config tab in `overlay-ui.js`
    - Add slider/input for `overloadedThreshold` in the Config section
    - Range: 50-500, step 10, default 150
    - On change: call `StateStore.updateSettings({ overloadedThreshold: value })`
    - Display current value next to slider
    - _Requirements: 4.1, 4.3_

- [x] 4. Checkpoint — Overloaded Panel complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Implement Sort-Code Overview Panel module
  - [x] 5.1 Create `car-standalone/js/sortcode-panel.js` with `buildDirectionTable()` pure function
    - Implement `buildDirectionTable(reservations, resources, vinyaasMap)` as a pure function
    - Build DirectionEntry for each unique stacking filter from reservations
    - Each entry: direction name, chuteCount, chutes[], resourceIds[], containerType, sortCodes[], isUnassigned
    - Default sort: unassigned first, then by chuteCount ascending within each group
    - _Requirements: 6.1, 6.2, 6.3, 6.4_

  - [x] 5.2 Implement `filterEntries()` and summary computation in `sortcode-panel.js`
    - Implement `filterEntries(entries, searchTerm, filter)` — filter by search term (case-insensitive substring match on direction, sort codes, chute labels) and toggle filter ('all', 'unassigned', 'multi')
    - Implement summary computation: totalDirections, assignedCount, unassignedCount, totalChutes
    - _Requirements: 6.5, 8.1, 8.2, 8.3_

  - [x] 5.3 Implement `init()`, `render()`, `refresh()`, `destroy()` lifecycle in `sortcode-panel.js`
    - `init()`: create DOM container in `#car-main`, wire search input and filter toggles
    - `render()`: build direction table from cached STEM/Vinyaas data, render HTML table with summary header
    - Highlight unassigned directions with red left border and "UNASSIGNED" badge
    - Display sort-code badges per direction row (from Vinyaas)
    - Show warning "Dane Vinyaas niedostępne" if Vinyaas data is null
    - Show warning "Dane STEM niedostępne" if STEM data is null
    - `refresh()`: trigger fresh fetch from StemProvider and VinyaasProvider, show loading indicator, disable Refresh button during fetch
    - `destroy()`: remove DOM, clean up listeners
    - Real-time search filtering (within 100ms via input event)
    - Use dark theme colors (#1a1a2e bg, #0f3460 header, #333 borders, #fff text)
    - _Requirements: 6.3, 7.2, 7.3, 8.3, 9.1, 9.2, 9.3, 11.2, 11.4, 11.5_

  - [x] 5.4 Implement chute click → Canvas Map zoom and direction click → clipboard in `sortcode-panel.js`
    - On chute label click: switch to Canvas Map view and call `CanvasRenderer.zoomToElement(chuteName)`
    - On direction name click: copy full stacking filter name to clipboard
    - _Requirements: 10.1, 10.2_

  - [x]* 5.5 Write property tests for Sort-Code Panel (P5-P10) in `car-standalone/tests/sortcode-panel.test.js`
    - **Property 5: Direction table completeness and correctness**
    - **Validates: Requirements 6.1, 6.2, 6.3**
    - **Property 6: Direction table default sort order**
    - **Validates: Requirements 6.4**
    - **Property 7: Summary counts consistency**
    - **Validates: Requirements 6.5**
    - **Property 8: Sort code mapping correctness**
    - **Validates: Requirements 7.2, 7.3**
    - **Property 9: Search filter returns only matching entries**
    - **Validates: Requirements 8.1**
    - **Property 10: Toggle filter returns correct subsets**
    - **Validates: Requirements 8.2**
    - Use fast-check generators for random STEM reservations, resources, and Vinyaas maps
    - Minimum 100 iterations per property

  - [x]* 5.6 Write unit tests for Sort-Code Panel in `car-standalone/tests/sortcode-panel.test.js`
    - Test Sort Codes button exists in status bar
    - Test view switch lifecycle (init/destroy)
    - Test null Vinyaas shows warning
    - Test null STEM shows warning
    - Test refresh button triggers fetch
    - Test loading state during refresh
    - Test chute click switches to Canvas
    - Test direction click copies to clipboard
    - Test white text on dark background
    - _Requirements: 5.1, 5.2, 5.3, 7.3, 9.2, 9.3, 10.1, 10.2, 11.2_

- [x] 6. Checkpoint — Sort-Code Panel module complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 7. Register Sort-Code Panel as new view and wire navigation
  - [x] 7.1 Add "📋 Sort Codes" button to status bar in `index.html`
    - Add `<button class="car-view-btn" data-view="sortcodes">📋 Sort Codes</button>` after the Monitor button
    - _Requirements: 5.1_

  - [x] 7.2 Register `sortcodes` view in `app-init.js`
    - Import `SortCodePanel` from `./sortcode-panel.js`
    - Add `'sortcodes'` case to `_switchView()` — call `SortCodePanel.init()` and `SortCodePanel.render()`
    - In cleanup section of `_switchView()`: call `SortCodePanel.destroy()` when switching away
    - _Requirements: 5.2, 5.3_

- [x] 8. Final checkpoint — Ensure all tests pass
  - Run `npm test` in `car-standalone/` to verify all property and unit tests pass.
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties (P1-P10 from design)
- Unit tests validate specific examples and edge cases
- All code uses existing dark theme (#1a1a2e, #0f3460, #333, #fff) and patterns from `sf-panel.js` / `free-chute-panel.js`
- `getOverloadedChutes()` and `buildDirectionTable()` are pure functions for easy testing
- `fast-check` and `vitest` are already in devDependencies
