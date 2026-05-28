# Implementation Plan: PHC Planner

## Overview

Implementacja narzędzia PHC Planner jako pojedynczego pliku HTM z bundlowanym JavaScript, z osobnym plikiem `phc-core.js` do testowania via vitest + fast-check. Zadania są uporządkowane od fundamentów (config, validator) przez logikę biznesową (engine) po UI i integrację. Każdy krok buduje na poprzednich — brak orphaned code.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create `phc-planner/` directory with `package.json` (vitest + fast-check as devDependencies, `"type": "module"`)
  - Create `phc-planner/vitest.config.js` with test include pattern `tests/**/*.test.js`
  - Create `phc-planner/phc-core.js` skeleton with empty namespace objects: `config`, `validator`, `parser`, `engine`, `renderer`, `storage` — all exported as named exports
  - Create empty `phc-planner/tests/` directory
  - Verify setup by running `npm install` and `npx vitest --run` (should pass with 0 tests)
  - _Requirements: 19.1_

- [ ] 2. Implement PHC.config — default rates, constants, limits
  - [~] 2.1 Implement config object in `phc-core.js`
    - Define `DEFAULT_RATES` object: ship (610), tso (190), pick, packSingleMedium, packSingleMedium2, packSingleMediumMix, packSingleNoSLAM, p2r — all with sensible defaults
    - Define constants: `DEFAULT_EFFECTIVE_HOURS` (9.3), `MAX_AFE_WALLS` (10), `MAX_PACKERS_PER_WALL` (6), `AFE_INDUCTERS_PER_WALL` (1), `AFE_REBINNERS_PER_WALL` (2)
    - Define `RISK_MULTIPLIERS`: none (1.0), low (1.0), medium (1.10), high (1.20)
    - _Requirements: 7.2, 8.2, 9.3, 14.2, 18.1_

  - [ ]* 2.2 Write unit tests for config defaults
    - Verify all default rate values match requirements (SHIP 610, TSO 190)
    - Verify constants (MAX_AFE_WALLS=10, MAX_PACKERS_PER_WALL=6, DEFAULT_EFFECTIVE_HOURS=9.3)
    - Verify RISK_MULTIPLIERS values (none=1.0, low=1.0, medium=1.10, high=1.20)
    - _Requirements: 7.2, 8.2, 14.2, 18.1_

- [ ] 3. Implement PHC.validator — input validation
  - [~] 3.1 Implement validator functions in `phc-core.js`
    - Implement `validateNumericField(value, opts)` — validates single numeric input, returns `{ valid, value, error }`
    - Implement `validateAFEWalls(walls)` — validates 0-10 range
    - Implement `validatePackersPerWall(packers)` — validates 1-6 range
    - Implement `validateInputData(inputData)` — validates complete InputData object, returns `{ valid, errors[] }`
    - Handle edge cases: negative values, NaN, Infinity, non-numeric strings, null, undefined
    - _Requirements: 21.1, 21.2, 21.3, 21.4_

  - [ ]* 3.2 Write property test for invalid input rejection
    - **Property 12: Invalid input rejection**
    - Generate random negative numbers, NaN, Infinity, non-numeric strings
    - Assert `validateNumericField(value, { min: 0 })` returns `{ valid: false }` for all invalid inputs
    - **Validates: Requirements 21.1, 21.4**

  - [ ]* 3.3 Write unit tests for validator edge cases
    - Test AFE walls validation: 0 (valid), 10 (valid), 11 (invalid), -1 (invalid)
    - Test packers per wall: 1 (valid), 6 (valid), 7 (invalid), 0 (invalid)
    - Test required fields detection (Plan, Scheduled Hours missing)
    - Test decimal separator handling
    - _Requirements: 21.1, 21.2, 21.3, 21.4_

- [ ] 4. Checkpoint — Ensure config and validator tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 5. Implement PHC.engine — core calculation functions
  - [~] 5.1 Implement HC calculation functions in `phc-core.js`
    - Implement `calculateAvailableHC(scheduledHours, absence, effectiveHours)` — returns `(scheduledHours - absence) / effectiveHours`
    - Implement `calculateMiscHC(miscData, effectiveHours)` — sums all MISC hours, divides by effectiveHours
    - Implement `calculateNetAvailableHC(availableHC, miscHC)` — returns `availableHC - miscHC`
    - Implement `calculateShipHC(plan, shipRate, effectiveHours)` — returns `Math.ceil(plan / shipRate / effectiveHours)`
    - Implement `calculateTsoHC(rodeoTSO, tsoRate, effectiveHours)` — returns `Math.ceil(rodeoTSO / tsoRate / effectiveHours)`
    - _Requirements: 1.2, 4.2, 4.3, 7.1, 8.1_

  - [ ]* 5.2 Write property test for HC calculation formula
    - **Property 1: HC calculation formula correctness**
    - Generate random volume (1-100000), rate (1-1000), hours (0.1-12)
    - Assert `calculateShipHC(volume, rate, hours) === Math.ceil(volume / rate / hours)`
    - Apply same property to `calculateTsoHC` and `calculatePackSubPathHC`
    - **Validates: Requirements 7.1, 8.1, 10.2**

  - [ ]* 5.3 Write property test for Available HC calculation
    - **Property 2: Available HC calculation**
    - Generate random scheduledHours (0-1000), absence (0-scheduledHours), effectiveHours (0.1-12)
    - Assert `calculateAvailableHC(scheduledHours, absence, effectiveHours) === (scheduledHours - absence) / effectiveHours`
    - **Validates: Requirements 1.2**

  - [ ]* 5.4 Write property test for MISC HC chain
    - **Property 3: MISC HC and Net Available HC chain**
    - Generate random MISC fields (0-100 each), effectiveHours (0.1-12)
    - Assert chain invariant: `netAvailableHC === availableHC - (sum(miscHours) / effectiveHours)`
    - **Validates: Requirements 4.2, 4.3**

  - [~] 5.5 Implement AFE, PACK, P2R, PICK calculation functions
    - Implement `calculateAfeHC(walls, packersPerWall)` — returns `{ total, inducters, rebinners, packers }` where total = walls × (1 + 2 + packersPerWall)
    - Implement `calculatePackSubPathHC(volume, rate, effectiveHours)` — returns `Math.ceil(volume / rate / effectiveHours)`
    - Implement `calculatePackHC(packData, effectiveHours)` — sums all 4 sub-paths
    - Implement `calculateP2rPackers(pickers)` — returns `(pickers * 2) - 1`
    - Implement `calculateP2rHC(p2rData)` — per floor: pickers + packers, sum all floors
    - Implement `calculatePickHC(downstreamHC, downstreamRates, pickRate, effectiveHours)` — based on downstream throughput
    - _Requirements: 9.2, 10.2, 10.4, 11.2, 11.3, 12.1, 12.2_

  - [ ]* 5.6 Write property test for AFE HC
    - **Property 4: AFE HC deterministic calculation**
    - Generate random walls (0-10), packersPerWall (1-6)
    - Assert total = walls × (1 + 2 + packersPerWall), inducters = walls × 1, rebinners = walls × 2, packers = walls × packersPerWall
    - **Validates: Requirements 9.2**

  - [ ]* 5.7 Write property test for P2R picker/packer ratio
    - **Property 5: P2R picker/packer ratio**
    - Generate random pickers (1-50)
    - Assert `calculateP2rPackers(pickers) === (pickers * 2) - 1`
    - Assert total P2R HC = sum(pickers_i + packers_i) for each floor
    - **Validates: Requirements 11.2, 11.3**

- [ ] 6. Implement PHC.engine — risk, backlog, indirect adjustments
  - [~] 6.1 Implement adjustment functions in `phc-core.js`
    - Implement `applyRiskMultiplier(baseHC, riskLevel)` — returns `{ adjustedHC: Math.ceil(baseHC * multiplier), riskBonus }`
    - Implement `applyBacklogConstraint(requiredHC, backlog, rate, effectiveHours)` — returns `{ constrainedHC: min(requiredHC, ceil(backlog/rate/hours)), backlogLimited }`
    - Implement `applyIndirectRoles(totalHC, indirectCount, flowLeadCount)` — returns `{ productiveHC, indirectHC, flowLeadHC, totalHC }`
    - _Requirements: 13.3, 14.2, 15.2_

  - [ ]* 6.2 Write property test for risk multiplier
    - **Property 7: Risk multiplier application**
    - Generate random baseHC (0-200), risk level from {none, low, medium, high}
    - Assert `adjustedHC === Math.ceil(baseHC * multiplier)` and `riskBonus === adjustedHC - baseHC`
    - **Validates: Requirements 14.2**

  - [ ]* 6.3 Write property test for backlog constraint
    - **Property 8: Backlog constraint**
    - Generate random backlog (1-100000), rate (1-1000), hours (0.1-12), requiredHC (0-100)
    - Assert `constrainedHC === min(requiredHC, Math.ceil(backlog / rate / hours))`
    - **Validates: Requirements 15.2**

  - [ ]* 6.4 Write property test for indirect roles invariant
    - **Property 6: Indirect roles invariant**
    - Generate random totalHC (0-100), indirectCount (0-totalHC), flowLeadCount (0-remaining)
    - Assert `productiveHC + indirectHC + flowLeadHC === totalHC`
    - **Validates: Requirements 13.3, 13.4**

- [ ] 7. Checkpoint — Ensure all engine calculation tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 8. Implement PHC.engine.allocate — main allocation orchestrator
  - [~] 8.1 Implement the `allocate(inputData)` function in `phc-core.js`
    - Phase 1: Calculate availableHC, miscHC, netAvailableHC
    - Phase 2: Calculate required HC per department in dependency order (SHIP → TSO → AFE → PACK → P2R → PICK)
    - Phase 3: Apply CRISP risk multipliers (Priority 1), then plan execution (Priority 2), then proportional reduction if HC insufficient (Priority 3)
    - Apply backlog constraints per department
    - Apply indirect roles deduction per department
    - TSO draws from SHIP pool
    - Return complete `AllocationResult` with departments, warnings, planStatus, planRealizationPct
    - _Requirements: 8.4, 14.3, 15.2, 16.1, 16.2, 16.3_

  - [ ]* 8.2 Write property test for allocation sum invariant
    - **Property 9: Allocation sum invariant**
    - Generate full random InputData (all fields with valid ranges)
    - Assert `totalAllocated + unallocated === netAvailableHC` — no HC created or destroyed
    - **Validates: Requirements 16.2, 17.3**

  - [ ]* 8.3 Write property test for shortage warning correctness
    - **Property 13: Shortage warning correctness**
    - Generate random availableHC and minRequiredHC
    - Assert: when availableHC < minRequiredHC → shortage warning produced; when availableHC ≥ minRequiredHC → no shortage warning
    - **Validates: Requirements 1.5, 12.4**

  - [ ]* 8.4 Write integration tests for allocation scenarios
    - Test happy path: HC sufficient for full plan
    - Test HC shortage: proportional reduction across departments
    - Test CRISP risk: medium/high risk paths get extra HC
    - Test backlog limited: low backlog caps department HC
    - Test zero AFE walls: no AFE allocation
    - Test all MISC consumed: net HC = 0
    - Test TSO from SHIP pool: TSO draws from SHIP
    - _Requirements: 16.1, 16.2, 16.3, 16.4_

- [ ] 9. Implement PHC.parser — JSON export/import with round-trip
  - [~] 9.1 Implement parser functions in `phc-core.js`
    - Implement `exportToJSON(inputData)` — serializes InputData to JSON string
    - Implement `importFromJSON(jsonString)` — deserializes with schema validation, returns `{ valid, data, errors[] }`
    - Validate all required fields, types, and ranges on import
    - Handle malformed JSON, missing fields, wrong types gracefully
    - _Requirements: 22.1, 22.2, 22.3_

  - [ ]* 9.2 Write property test for JSON round-trip
    - **Property 11: JSON export/import round-trip**
    - Generate full random valid InputData objects
    - Assert `importFromJSON(exportToJSON(inputData)).data` is deeply equal to original inputData
    - **Validates: Requirements 22.4**

  - [ ]* 9.3 Write unit tests for parser edge cases
    - Test invalid JSON string → rejection with error
    - Test missing required fields → rejection with specific error messages
    - Test wrong types (string where number expected) → rejection
    - Test valid import → data matches original
    - _Requirements: 22.3_

- [ ] 10. Implement PHC.renderer — result table generation
  - [~] 10.1 Implement renderer functions in `phc-core.js`
    - Implement `renderAllocationTable(result, darkMode)` — generates HTML table with columns: Departament, Wymagany HC, Przydzielony HC, Różnica, Status
    - Implement `renderComparisonTable(amPHC, result, darkMode)` — AM PHC vs Algorithm PHC with highlighted differences
    - Implement `renderWarnings(result, darkMode)` — generates warnings and recommendations HTML
    - Implement `getStatusColor(required, allocated)` — returns green (#27ae60) when OK, orange (#f39c12) when shortage <10%, red (#e74c3c) when shortage ≥10%
    - Include PACK sub-path breakdown and AFE role breakdown (inducter/rebinner/packer) in table
    - Use dark mode aware colors: `darkMode ? '#fff' : '#000'` for text, font-weight ≥600 for labels, ≥700 for values
    - _Requirements: 6.2, 17.1, 17.2, 17.3, 17.4, 17.5_

  - [ ]* 10.2 Write property test for status color mapping
    - **Property 10: Status color mapping**
    - Generate random required (1-200), allocated (0-200)
    - Assert: green when allocated ≥ required, orange when shortage <10%, red when shortage ≥10%
    - **Validates: Requirements 17.5**

  - [ ]* 10.3 Write unit tests for renderer output
    - Test allocation table contains expected department names
    - Test PACK sub-path breakdown appears in output
    - Test AFE role breakdown (inducters/rebinners/packers) appears
    - Test summary row with Total Available HC, Total Allocated HC, Unallocated HC, Plan Realization %
    - Test dark mode vs light mode color differences
    - _Requirements: 17.1, 17.2, 17.3_

- [ ] 11. Implement PHC.storage — localStorage persistence
  - [~] 11.1 Implement storage functions in `phc-core.js`
    - Implement `saveRates(rates)` — saves custom rates to localStorage
    - Implement `loadRates()` — loads rates from localStorage, falls back to config defaults
    - Implement `saveInputData(inputData)` — saves last input data to localStorage
    - Implement `loadInputData()` — loads last input data, returns null if not found
    - Handle localStorage unavailable (private browsing) — graceful fallback without persistence
    - Handle corrupted data — fallback to defaults with warning
    - _Requirements: 18.4, 20.3_

  - [ ]* 11.2 Write unit tests for storage with mocked localStorage
    - Test save/load rates cycle — loaded rates match saved
    - Test save/load inputData cycle — loaded data matches saved
    - Test fallback to defaults when localStorage is empty
    - Test graceful handling when localStorage throws (quota exceeded, private browsing)
    - Test corrupted data detection and fallback
    - _Requirements: 18.4, 20.3_

- [ ] 12. Checkpoint — Ensure all core logic tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 13. Build the HTML structure and CSS for phc-planner.htm
  - [~] 13.1 Create `phc-planner/phc-planner.htm` with HTML structure
    - Create complete HTML document with `<meta charset="UTF-8">`, viewport meta, lang="pl"
    - Build Input_Panel with collapsible sections: ALPS, Rozkłady zmian, Wolumen pracy (RODEO/EULER/Gambler), MISC, FCLM Rate, PHC od AM-ów, Ryzyko (CRISP), Backlog
    - Each section has appropriate input fields per requirements (numeric inputs with labels)
    - Build Result_Panel area for allocation table, comparison table, warnings
    - Add action buttons: "Oblicz alokację", "Kopiuj wynik", "Zapisz HTML", "Eksportuj dane", "Importuj dane"
    - Add editable rate fields per department (SHIP, TSO, PICK, PACK sub-paths, P2R)
    - Add AFE walls input (0-10) and packers per wall input (1-6)
    - Add indirect roles and flow lead fields per department
    - _Requirements: 1.1, 2.1, 2.3, 3.1, 4.1, 5.1, 6.1, 9.1, 9.3, 10.1, 11.1, 13.1, 13.2, 14.1, 15.1, 18.2, 19.6, 19.7_

  - [~] 13.2 Implement CSS styles in `<style>` block
    - Dark mode theme with readable colors: white text (#fff) on dark background, font-weight ≥600 for labels, ≥700 for values
    - Status colors: green (#27ae60), orange (#f39c12), red (#e74c3c)
    - Collapsible sections with toggle arrows
    - Responsive layout for screens ≥1024px
    - Card-based layout with sections, consistent with workspace style (dea-report)
    - Input field styling with focus states and validation error borders (red)
    - _Requirements: 19.2, 19.3, 19.4, 19.5, 19.7_

- [ ] 14. Wire PHC.app — inline JavaScript in phc-planner.htm
  - [~] 14.1 Copy core logic from `phc-core.js` into inline `<script>` block as PHC namespace
    - Paste all logic from `phc-core.js` into single `<script>` block using `var PHC = {};` namespace pattern
    - Organize with region comments: `// ═══ PHC.config ═══`, `// ═══ PHC.validator ═══`, etc.
    - Verify all functions are accessible as `PHC.config.*`, `PHC.validator.*`, `PHC.engine.*`, etc.
    - _Requirements: 19.1_

  - [~] 14.2 Implement PHC.app — UI wiring and event handlers
    - Implement `PHC.app.init()` — called on DOMContentLoaded, loads saved rates and input data from localStorage, populates form
    - Implement form reading: collect all input fields into InputData object
    - Implement "Oblicz alokację" button handler: read form → validate → allocate → render results
    - Implement real-time recalculation: when rate fields change, recalculate allocation (Req 18.3)
    - Implement Available HC display as read-only computed field (Req 1.3)
    - Implement MISC summary display: Available HC, MISC HC, Net Available HC (Req 4.4)
    - Implement total volume reference display: RODEO + EULER + Gambler (Req 3.4)
    - Implement minimum required HC display with shortage warning (Req 1.4, 1.5)
    - Implement collapsible section toggle handlers
    - Implement validation error display (red borders, error messages below fields)
    - _Requirements: 1.2, 1.3, 1.4, 1.5, 2.2, 3.4, 4.4, 5.2, 5.3, 18.3, 19.7, 21.1, 21.2, 21.3, 21.4_

  - [~] 14.3 Implement export/import and clipboard functionality
    - Implement "Kopiuj wynik" button: copy allocation table HTML to clipboard (Req 20.1)
    - Implement "Zapisz HTML" button: generate standalone HTML file with results and trigger download (Req 20.2)
    - Implement "Eksportuj dane" button: call PHC.parser.exportToJSON, trigger JSON file download (Req 22.1)
    - Implement "Importuj dane" button: file input for JSON, call PHC.parser.importFromJSON, populate form (Req 22.2)
    - Implement localStorage auto-save on input change (Req 20.3)
    - _Requirements: 20.1, 20.2, 20.3, 22.1, 22.2_

- [ ] 15. Checkpoint — Ensure HTM file works end-to-end from file://
  - Ensure all tests pass, ask the user if questions arise.
  - Verify phc-planner.htm opens correctly in browser from file:// protocol
  - Verify all sections are collapsible, inputs accept values, allocation calculates correctly

- [ ] 16. Final integration and polish
  - [~] 16.1 Implement comparison view: AM PHC vs Algorithm PHC
    - Wire PHC od AM-ów input section to comparison table renderer
    - Display side-by-side comparison with highlighted differences when both AM PHC and algorithm result are available
    - _Requirements: 6.2_

  - [~] 16.2 Implement FCLM Rate comparison display
    - Show default rate vs FCLM rate from previous week per direction
    - Allow overriding default rates with FCLM values
    - _Requirements: 5.2, 5.3_

  - [~] 16.3 Verify phc-core.js and phc-planner.htm are in sync
    - Ensure all functions in `phc-core.js` match the inline code in `phc-planner.htm`
    - Run full test suite against `phc-core.js` to confirm logic correctness
    - _Requirements: 19.1_

- [ ] 17. Final checkpoint — Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.
  - Run `npx vitest --run` in `phc-planner/` — all property tests and unit tests green
  - Verify phc-planner.htm works standalone from file:// with dark mode, collapsible sections, allocation calculation, export/import

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate the 13 universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- The dual-file approach (phc-core.js + phc-planner.htm) enables testing while keeping the single-file HTM deliverable
- All code is JavaScript — no build step, no bundler, no external dependencies in the HTM file
