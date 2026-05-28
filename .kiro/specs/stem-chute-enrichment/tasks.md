# Implementation Plan: STEM Chute Enrichment

## Overview

Rozszerzenie Ship Map Builder o moduł danych STEM — pobieranie rezerwacji i zasobów z STEM GraphQL API, mapowanie na elementy mapy, wyświetlanie kierunków sortacji na chute bubbles, tooltipach i HUD. Wszystkie zmiany w jednym pliku: `Ship Map Builder.user`.

## Tasks

- [x] 1. Dodanie konfiguracji STEM do CONFIG i State
  - [x] 1.1 Rozszerzenie obiektu CONFIG.data o pola STEM
    - Dodaj `stemRefreshInterval: 120000`, `stemEnabled: true`, `stemGraphqlUrl: '/graphql'` do obiektu `CONFIG.data` (okolice linii 126-130 w `Ship Map Builder.user`)
    - _Requirements: 8.1, 8.3_
  - [x] 1.2 Rozszerzenie obiektu State o pola STEM
    - Dodaj `stemElementMap: {}`, `stemLastUpdated: null`, `stemLoading: false` do obiektu `State` (okolice linii 460-465 w `Ship Map Builder.user`, po polach `vistaEnabled`)
    - _Requirements: 4.3, 6.5, 6.6_

- [-] 2. Implementacja modułu STEM (data source)
  - [x] 2.1 Utworzenie modułu `const STEM = { ... }` z metodami pomocniczymi
    - Utwórz moduł `STEM` po module `VISTA` (okolice linii 943) z metodami: `_csrfToken: null`, `_fetchCsrf()` (GET `/csrfToken` z `credentials: 'same-origin'`), `_gql(query, variables)` (POST `/graphql` z CSRF header i 30s AbortController timeout), helper `epochMsToTime(ms)`
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.2_
  - [x] 2.2 Implementacja GraphQL queries i metody `_mergeData()`
    - Dodaj stałe `STEM_RESERVATIONS_QUERY` i `STEM_RESOURCES_QUERY` (identyczne z design doc)
    - Implementuj `_mergeData(reservations, resources)` — buduje mapę `chuteLabel → StemChuteData` z merge reservations (assigned=true) + resources (assigned=false dla chutów bez rezerwacji)
    - Użyj `simplifyStackingFilter()` do normalizacji stackingFilters
    - _Requirements: 2.1, 2.3, 2.4, 3.1, 3.2, 3.3, 3.4_
  - [x] 2.3 Implementacja `fetchData()` z error handling
    - Implementuj `fetchData(retryCount=0)`: ustaw `stemLoading=true`, pobierz CSRF (jeśli brak), `Promise.allSettled` dla obu queries, merge, iteruj po merged map z `MatchIndex.getMatching(chuteLabel)`, buduj `State.stemElementMap`, ustaw `stemLastUpdated`, `stemLoading=false`, `R.requestRender()`
    - Obsłuż fallback: Resources fail → użyj tylko Reservations; Reservations fail → wszystkie chuty unassigned; oba fail → zachowaj poprzedni stemElementMap
    - CSRF 403 retry (max 1): wyczyść token, wywołaj ponownie
    - _Requirements: 2.5, 2.6, 3.5, 4.1, 4.2, 4.4, 4.5, 6.4, 6.6_
  - [x] 2.4 Implementacja `startAutoRefresh()` i `stopAutoRefresh()`
    - Wzorzec identyczny jak `VISTA.startAutoRefresh()`: `stopAutoRefresh()` → clearInterval, `fetchData()` natychmiast, `setInterval(fetchData, CONFIG.data.stemRefreshInterval)`
    - _Requirements: 6.1, 6.2_
  - [ ] 2.5 Write property test for merge completeness (Property 6)
    - **Property 6: Merge completeness — union of reservations and resources**
    - **Validates: Requirements 3.4**
  - [ ] 2.6 Write property test for reservation normalization (Property 3)
    - **Property 3: Reservation normalization produces all required fields**
    - **Validates: Requirements 2.3**
  - [ ] 2.7 Write property test for stemElementMap fields (Property 8)
    - **Property 8: stemElementMap entries contain all required fields**
    - **Validates: Requirements 4.2**

- [x] 3. Checkpoint — Moduł STEM kompletny
  - Ensure all tests pass, ask the user if questions arise.

- [-] 4. Rendering — STEM badge na chute bubbles
  - [x] 4.1 Dodanie STEM badge w `_drawElements()`
    - W metodzie `_drawElements()` (okolice linii 2170-2190), po bloku Vista badge a przed blokiem Focus badge, dodaj nowy blok renderujący STEM badge
    - Warunki widoczności: `!isHL && !dimmed && !searchDimmed && !focusData && el.w >= 60 && el.h >= 28`
    - Kolor: `#00bcd4` (teal) dla assigned, `#78909C` dla unassigned
    - Label: `🔀{direction}` dla assigned, `🔀⊘` dla unassigned
    - Pozycja Y: pod Vista badge (jeśli widoczny) lub na pozycji Vista badge (jeśli nie)
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_
  - [ ] 4.2 Write property test for badge visibility conditions (Property 10)
    - **Property 10: Badge visibility conditions**
    - **Validates: Requirements 5.5, 5.6, 5.7**
  - [ ] 4.3 Write property test for badge content (Property 9)
    - **Property 9: Badge content reflects assigned/unassigned status**
    - **Validates: Requirements 5.1, 5.4**

- [-] 5. Rendering — STEM sekcja w tooltip i HUD
  - [x] 5.1 Dodanie sekcji STEM w `_drawTooltip()`
    - W metodzie `_drawTooltip()` (okolice linii 2260), po sekcji Vista a przed sekcją FMC, dodaj sekcję STEM
    - Header: `── STEM ──` w kolorze `#5a6a7a`
    - Assigned: `🔀 {direction}` (#00bcd4), opcjonalnie dodatkowe kierunki, czas, login
    - Unassigned: `⊘ Brak przypisania` (#78909C)
    - _Requirements: 7.1, 7.2, 7.3, 7.4_
  - [x] 5.2 Dodanie STEM status badge w `_drawHUD()`
    - W metodzie `_drawHUD()` (okolice linii 2350), po Vista badge a przed FMC badge, dodaj `🔀STEM` badge w kolorze `#00bcd4`
    - Renderuj tylko gdy `State.stemLastUpdated` jest ustawiony
    - _Requirements: 6.5_
  - [ ] 5.3 Write property test for tooltip content (Property 12)
    - **Property 12: Tooltip content reflects assigned/unassigned status**
    - **Validates: Requirements 7.1, 7.3**

- [-] 6. Integracja — startup, refresh, stemEnabled
  - [x] 6.1 Dodanie STEM do `_initDataPanel()` — startup i refresh
    - W `_initDataPanel()` (okolice linii 2934): dodaj `if (CONFIG.data.stemEnabled) STEM.fetchData();` do onclick `b-refresh`
    - W sekwencji startowej: dodaj `if (CONFIG.data.stemEnabled) setTimeout(() => STEM.startAutoRefresh(), 5000);` po `VISTA.startAutoRefresh()`
    - _Requirements: 6.1, 6.2, 6.3_
  - [x] 6.2 Dodanie STEM do dashboard refresh button
    - W `_initDashboard()` (okolice linii 5107): dodaj `if (CONFIG.data.stemEnabled) STEM.fetchData();` do onclick `dash-refresh`
    - _Requirements: 6.1_
  - [x] 6.3 Implementacja stemEnabled kill switch
    - Upewnij się, że wszystkie punkty integracji (fetchData, badge, tooltip, HUD, startup) sprawdzają `CONFIG.data.stemEnabled` przed wykonaniem
    - _Requirements: 8.2_
  - [ ] 6.4 Write property test for stemEnabled kill switch (Property 13)
    - **Property 13: stemEnabled kill switch**
    - **Validates: Requirements 8.2**

- [x] 7. Final checkpoint — Pełna integracja STEM
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Wszystkie zmiany w jednym pliku: `Ship Map Builder.user`
- Moduł STEM używa same-origin `fetch()` (nie GM_xmlhttpRequest) — skrypt działa na domenie STEM
- Kolor STEM: teal/cyan `#00bcd4` — odróżnia się od YMS (blue), Vista (green/yellow/red), FMC (purple)
- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties from the design document
