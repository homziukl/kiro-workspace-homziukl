# Implementation Plan: DEA Report Automation

## Overview

Automated pipeline for generating weekly DEA (Delivery Excellence Analysis) reports for EU11 region. The implementation follows a dependency-driven order: config → processor → reporter → fetcher → MCP bridge → web UI, ensuring each component builds on the previous one with no orphaned code.

Stack: JavaScript modules (config, processor, reporter, fetcher) + Python MCP Bridge (Skynet) + HTML Web UI. Testing with fast-check (PBT) and Vitest/Jest.

## Tasks

- [x] 1. Set up project structure and testing framework
  - Create directory structure: `dea-report/js/`, `dea-report/tests/`, `mcp-bridges/skynet/`
  - Initialize `package.json` with dependencies: `fast-check`, `vitest` (or jest)
  - Create placeholder module files: `config.js`, `processor.js`, `reporter.js`, `fetcher.js`
  - Create placeholder test files: `config.test.js`, `processor.test.js`, `reporter.test.js`
  - Set up vitest config for running tests from `dea-report/tests/`
  - _Requirements: 6.1, 6.5, 7.1_

- [ ] 2. Implement Config Module (`config.js`)
  - [x] 2.1 Implement core configuration and PDD date calculation
    - Define `EU11_FC_LIST` constant with all 9 FCs: BRQ2, KTW3, KTW5, LCJ2, POZ1, POZ2, PRG2, SZZ1, WRO2
    - Implement `getDefaultConfig()` returning `DEAConfig` object with region, year, reportWeek, fcList, targets
    - Implement `calculatePDDDates(week, year)` using ISO 8601 week date calculation — returns `{start, end}` ISO date strings
    - Implement `getWeekNumber(date)` returning ISO week number for a given Date
    - Export all functions and constants as ES modules
    - _Requirements: 6.1, 6.2, 6.3, 6.5_

  - [x]* 2.2 Write property test for PDD date calculation (Property 9)
    - **Property 9: PDD date calculation from week/year**
    - For any valid ISO week (1-53) and year (2020-2030), `calculatePDDDates` start falls on Monday, end falls on Sunday, and `getWeekNumber(pddStart)` returns the original week number
    - Use fast-check arbitrary: `fc.integer({min:1, max:53})` × `fc.integer({min:2020, max:2030})`
    - **Validates: Requirements 6.2**

  - [x]* 2.3 Write unit tests for Config Module
    - Test default config values (region=EU11, 9 FCs)
    - Test PDD date edge cases: week 1 (year boundary), week 53 (long year), leap year
    - Test `getWeekNumber` round-trip consistency
    - _Requirements: 6.1, 6.2, 6.3, 6.5_

- [ ] 3. Implement Data Processor — core calculations (`processor.js`)
  - [x] 3.1 Implement BPS calculation functions
    - Implement `calculatePreSlam(ib, ob)` → IB Excellence + OB Excellence
    - Implement `calculatePostSlam(ship)` → Ship Excellence
    - Implement `calculateTotalFC(preSlam, postSlam)` → Pre-SLAM + Post-SLAM
    - Implement `validateBPSRange(value)` → true if 0 ≤ value ≤ 1000, reject NaN/Infinity
    - Implement `validateSumConsistency(preSlam, postSlam, total, tolerance=0.01)` → boolean
    - _Requirements: 2.1, 2.2, 2.3, 8.2, 8.4_

  - [x]* 3.2 Write property test for BPS sum chain (Property 2)
    - **Property 2: BPS sum chain invariant**
    - For any valid IB, OB, Ship BPS values (0-1000): Pre-SLAM = IB+OB, Post-SLAM = Ship, Total = Pre+Post within 0.01 tolerance
    - Use fast-check: `fc.float({min:0, max:1000, noNaN:true})`
    - **Validates: Requirements 2.1, 2.3, 8.4**

  - [x]* 3.3 Write property test for BPS range validation (Property 11)
    - **Property 11: BPS range validation**
    - For any numeric value, validator returns true iff value ∈ [0, 1000]; rejects negative, >1000, NaN, Infinity
    - Use fast-check: `fc.oneof(fc.float({min:-1000, max:2000}), fc.constant(NaN), fc.constant(Infinity))`
    - **Validates: Requirements 8.2**

  - [x] 3.4 Implement delta calculation functions
    - Implement `calculateWoW(current, previous)` → BPS delta
    - Implement `calculateYoY(current, previousYear)` → `{bps, pct}` with division-by-zero handling
    - Implement `calculateYTD(currentYtd, prevYtd)` → `{bps, pct}` with division-by-zero handling
    - Implement `calculateAverage(values)` → sum / length
    - _Requirements: 2.4, 2.5, 2.6, 2.7_

  - [x]* 3.5 Write property test for delta calculations (Property 3)
    - **Property 3: Delta calculations correctness**
    - For any two BPS values: WoW/YoY/YTD BPS delta = current - previous; percentage = ((current-previous)/previous)×100 when previous≠0; graceful handling when previous=0
    - **Validates: Requirements 2.4, 2.5, 2.6**

  - [x]* 3.6 Write property test for average calculation (Property 4)
    - **Property 4: Average calculation correctness**
    - For any array of 5 BPS values, 5WKs average = sum/5; for 4 values, 4WKs average = sum/4
    - **Validates: Requirements 2.7**

  - [x]* 3.7 Write property test for precision preservation (Property 12)
    - **Property 12: Precision preservation**
    - For any BPS input with 6+ decimal places, after processing through calculatePreSlam, calculateWoW, calculateYoY, calculateAverage, output preserves at least 6 significant decimal digits
    - **Validates: Requirements 8.5**

- [x] 4. Checkpoint — Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 5. Implement Data Processor — aggregation and validation (`processor.js`)
  - [x] 5.1 Implement region aggregate and FC completeness
    - Implement `calculateRegionAggregate(fcMetrics)` → aggregated FCMetrics for EU11
    - Implement `validateFCCompleteness(data, expectedFCs)` → array of missing FC names
    - Implement `processAllData(raw, config)` → full `ProcessedData` object with fcMetrics, regionMetrics, highlights, lowlights
    - Implement `detectHighlights(data, config)` and `detectLowlights(data, config)` for auto-detection
    - _Requirements: 2.8, 8.1, 8.3_

  - [x]* 5.2 Write property test for region aggregate bounds (Property 5)
    - **Property 5: Region aggregate bounds**
    - For any set of 1-9 FC metrics, EU11 aggregate for each metric (Pre-SLAM, Post-SLAM, Total) is between min and max of individual FCs (inclusive)
    - **Validates: Requirements 2.8**

  - [x]* 5.3 Write property test for FC completeness validation (Property 10)
    - **Property 10: FC completeness validation**
    - For any subset of EU11 FC list (0-9 FCs), missing FCs + present FCs = full EU11 list
    - Use fast-check: `fc.subarray(EU11_FC_LIST)`
    - **Validates: Requirements 8.1, 8.3**

  - [x]* 5.4 Write property test for data serialization round trip (Property 1)
    - **Property 1: Data serialization round trip**
    - For any valid RawDataSet, JSON.stringify → JSON.parse produces equivalent object with all metadata preserved
    - **Validates: Requirements 1.7**

- [ ] 6. Implement Report Generator (`reporter.js`)
  - [x] 6.1 Implement formatting utilities and table generators
    - Implement `formatBPS(value, decimals)`, `formatDelta(value)` (+/- prefix), `formatPercent(value)`
    - Implement `getCellColor(value, target, isLowerBetter)` → conditional color for HTML cells
    - Implement `generateWBRTable(data)` → HTML table with columns: FC, Pre-SLAM WK, Pre-SLAM 4WKs, Post-SLAM WK, Post-SLAM 4WKs, Total WK, Total 4WKs, YTD
    - Implement `generatePostSlamTable(data)` → HTML table with columns: FC, WK, WoW bps, 5WKs, YoY WK, YoY bps, YoY %, YTD prev, YTD curr, YTD bps, YTD %
    - Implement `generatePreSlamTable(data)` → HTML table with identical structure to Post SLAM
    - Each table must include EU11 summary row first, then all FC rows
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [x] 6.2 Implement full report generation
    - Implement `generateHighlightsSection(highlights)`, `generateLowlightsSection(lowlights)`
    - Implement `generateMissCategorizationSection(categories)` with editable template
    - Implement `generateComplianceSection(compliance)` for PSDC, Stage Audit, RTT, VAST, DACS
    - Implement `generateFullReport(data, options)` → complete HTML email report with title "EU11 DEA Weekly Report – WK{N}"
    - Implement `copyReportToClipboard(html)` using Clipboard API
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_

  - [x]* 6.3 Write property test for table columns (Property 6)
    - **Property 6: Report tables contain all required columns**
    - For any valid ProcessedData, WBR table contains all 8 required columns; Post SLAM and Pre SLAM tables contain all 11 required columns
    - **Validates: Requirements 3.1, 3.2, 3.3**

  - [x]* 6.4 Write property test for table rows and EU11 first (Property 7)
    - **Property 7: Report tables contain all FCs with EU11 summary first**
    - For any ProcessedData with N FCs, each table has N+1 data rows, EU11 summary row appears before all FC rows
    - **Validates: Requirements 3.4, 3.5**

  - [x]* 6.5 Write property test for report sections (Property 8)
    - **Property 8: Full report contains all required sections**
    - For any valid ProcessedData, generated HTML contains "PERFORMANCE OVERVIEW", "Highlights", "Lowlights", "Miss Categorization"
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4**

  - [x]* 6.6 Write unit tests for Report Generator
    - Test formatBPS precision, formatDelta +/- prefix, formatPercent formatting
    - Test getCellColor logic (green/red based on target)
    - Test report title format: "EU11 DEA Weekly Report – WK{N}"
    - _Requirements: 3.1, 4.5_

- [x] 7. Checkpoint — Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 8. Implement Skynet MCP Bridge (`mcp_bridge_skynet.py`)
  - [x] 8.1 Implement MCP Bridge core with cookie management
    - Create `mcp_bridge_skynet.py` following workspace MCP Session Bridge pattern (browser_cookie3 + shared/cookie_refresher)
    - Implement `SkynetBridge` class with `BASE_URL`, `_get_cookies()`, `_parse_csv()`
    - Implement `fetch_csv_report()` with parameters: report_type, region, year, time_granularity, pdd_start, pdd_end, ios_split
    - Implement error handling: PermissionError (expired SSO), httpx errors (401, 5xx, timeout), CSV parse errors
    - _Requirements: 1.1, 1.6_

  - [x] 8.2 Implement MCP tools for Skynet data fetching
    - Implement `skynet_dea_weekly` tool — Weekly Post Slam Per FC in BPS
    - Implement `skynet_dea_ytd` tool — YTD Post Slam Per FC in BPS
    - Implement `skynet_dea_5wks` tool — Last 5 Weeks data
    - Implement `skynet_dea_compliance` tool — PSDC, Stage Audit, RTT, VAST, DACS
    - Register all tools with MCP server (FastMCP or stdio pattern)
    - _Requirements: 1.2, 1.3, 1.4, 1.5, 5.1, 5.2, 5.3, 5.4, 5.5_

  - [x]* 8.3 Write unit tests for MCP Bridge (`test_skynet.py`)
    - Test CSV parsing with sample Skynet CSV data
    - Test cookie loading error handling
    - Test HTTP error responses (401, 500, timeout)
    - Test partial compliance data handling
    - _Requirements: 1.6, 5.6_

- [ ] 9. Implement Data Fetcher (`fetcher.js`)
  - [x] 9.1 Implement data fetching orchestration
    - Implement `fetchWeeklyData(config)` — calls skynet_dea_weekly MCP tool
    - Implement `fetchYTDData(year, region)` — calls skynet_dea_ytd for both current and previous year
    - Implement `fetchLast5Weeks(config)` — calls skynet_dea_5wks
    - Implement `fetchComplianceData(config)` — calls skynet_dea_compliance for all 5 metrics
    - Implement `fetchAllReports(config)` — orchestrates all fetches, returns `RawDataSet` with metadata (timestamp, reportWeek, source)
    - Handle partial failures: if compliance data unavailable, continue with available data
    - _Requirements: 1.2, 1.3, 1.4, 1.5, 1.7, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6_

- [ ] 10. Implement Web UI (`index.html`)
  - [x] 10.1 Build the HTML interface and wire all components
    - Create `index.html` with configuration panel: year selector, week selector, region selector, target inputs
    - Add "Generuj raport" button with progress bar showing fetch stages (Skynet Weekly, YTD, 5WKs, Compliance)
    - Add report preview area rendering the generated HTML report
    - Add "Kopiuj do schowka" and "Zapisz HTML" buttons
    - Wire UI to: config.js (configuration) → fetcher.js (data fetch) → processor.js (processing) → reporter.js (report generation)
    - Implement error display with stage information and retry guidance
    - Add fallback mode: manual CSV paste when MCP Bridge is unavailable
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 6.1, 6.4, 6.6_

- [ ] 11. Integration wiring and end-to-end validation
  - [x] 11.1 Wire full pipeline and verify end-to-end flow
    - Ensure config.js → fetcher.js → processor.js → reporter.js pipeline works end-to-end
    - Create sample test data (mock Skynet CSV responses) for offline testing
    - Verify report output matches expected format from existing Excel template (`DEA 2025 v3 - workbook - wk14.xlsx`)
    - Verify all 9 FCs appear in tables with EU11 summary row first
    - _Requirements: 2.1-2.8, 3.1-3.5, 4.1-4.6_

  - [ ]* 11.2 Write integration tests for full pipeline
    - Test: sample raw data → processAllData → generateFullReport → valid HTML output
    - Test: missing FC data → warnings in report, partial results generated
    - Test: missing YoY data → "N/A" displayed in YoY columns
    - _Requirements: 2.1-2.8, 3.1-3.5, 8.1, 8.3_

- [x] 12. Final checkpoint — Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests use fast-check library with minimum 100 iterations per property
- Python MCP Bridge follows the existing workspace pattern (browser_cookie3 + shared/cookie_refresher)
- The Web UI is a standalone HTML file — no build step required for the frontend
- Checkpoints ensure incremental validation at key milestones
