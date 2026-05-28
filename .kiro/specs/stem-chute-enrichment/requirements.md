# Requirements Document

## Introduction

Wzbogacenie chute bubbles w Ship Map Builder o dane sortacji z STEM (System for Tracking Equipment and Maintenance). Obecnie userscript wyświetla na bąbelkach chutów dane z SSP, YMS, Vista i FMC, ale brakuje informacji o przypisanych kierunkach/trasach z systemu STEM.

Skrypt działa na domenie `stem-eu.corp.amazon.com` (jest w `@match`), więc ma dostęp do sesji SSO i może bezpośrednio odpytywać GraphQL API STEM-a bez potrzeby zewnętrznego bridge'a. Dane STEM obejmują dwa źródła:
- **Reservations** — chuty z aktywnymi rezerwacjami (przypisanymi kierunkami/stackingFilters), ale NIE zawierają pustych chutów
- **Resources** — pełna lista zasobów (chutów, lane'ów itp.) z właściwościami, niezależnie od rezerwacji

Celem jest wyświetlenie na każdym chute bubble informacji o przypisanym kierunku (route/direction) ze STEM, a dla chutów bez przypisania — wyraźne oznaczenie braku kierunku.

## Glossary

- **Ship_Map_Builder**: userscript Tampermonkey renderujący interaktywną mapę ship-floor z elementami (chute, stage, dockDoor) na canvas HTML5
- **STEM**: System for Tracking Equipment and Maintenance — korporacyjna platforma Amazon do zarządzania konfiguracją sortowania
- **STEM_GraphQL_API**: endpoint `https://stem-eu.corp.amazon.com/graphql` przyjmujący zapytania GraphQL
- **CSRF_Token**: token anti-CSRF pobierany z `/csrfToken`, wymagany w headerze `anti-csrftoken-a2z` przy zapytaniach GraphQL
- **Reservation**: reguła sortowania w STEM — przypisanie kierunku (stackingFilter) do zasobu (chute/lane)
- **stackingFilter**: kierunek/trasa przypisana do chute'a w regule sortowania (np. kod kierunku wysyłki)
- **Resource**: zasób w STEM (chute, lane, sorter itp.) z właściwościami — dostępny przez query `Resources`
- **Chute**: zjazd/destination na sorterze, identyfikowany przez label (np. `CH-001`)
- **Element**: obiekt na mapie Ship Map Builder z polami: id, name, type, chute, x, y, w, h
- **MatchIndex**: moduł O(1) lookup w Ship Map Builder dopasowujący labele danych do elementów mapy po name/chute/suffix
- **Chute_Bubble**: wizualna reprezentacja elementu typu chute na canvas — prostokąt z nagłówkiem, labelem i badge'ami danych
- **STEM_Overlay**: warstwa danych STEM wyświetlana na chute bubbles, analogiczna do istniejących overlayów (YMS, Vista, Focus)
- **Site_Code**: trzyliterowy kod identyfikujący magazyn Amazon (np. KTW3), przekazywany jako `nodeId` w GraphQL

## Requirements

### Requirement 1: Pobieranie tokenu CSRF z STEM

**User Story:** Jako użytkownik Ship Map Builder, chcę aby skrypt automatycznie pobierał token CSRF z STEM, abym nie musiał ręcznie konfigurować autoryzacji do API GraphQL.

#### Acceptance Criteria

1. WHEN the STEM data fetch cycle starts, THE Ship_Map_Builder SHALL fetch a CSRF token from `/csrfToken` endpoint using a GET request with the current session cookies
2. THE Ship_Map_Builder SHALL cache the CSRF token and reuse it for subsequent GraphQL requests within the same fetch cycle
3. IF the CSRF token fetch fails with HTTP 401 or 403, THEN THE Ship_Map_Builder SHALL log a warning to console and skip the STEM data fetch cycle without affecting other data sources
4. IF the CSRF token fetch fails with a network error, THEN THE Ship_Map_Builder SHALL log the error and retry on the next scheduled refresh cycle

### Requirement 2: Pobieranie rezerwacji (Reservations) z STEM GraphQL

**User Story:** Jako użytkownik Ship Map Builder, chcę aby skrypt pobierał reguły sortowania (reservations) z STEM, abym widział które chuty mają przypisane kierunki.

#### Acceptance Criteria

1. THE Ship_Map_Builder SHALL query the STEM_GraphQL_API with the `Reservations` query using `nodeId` set to the configured Site_Code
2. THE GraphQL request SHALL include the CSRF token in the `anti-csrftoken-a2z` header and `Content-Type: application/json`
3. WHEN reservations are returned, THE Ship_Map_Builder SHALL extract for each reservation: chute label (from `resources[0].label`), all stacking filters (from `stackingFilters`), start time, end time, and user login
4. THE Ship_Map_Builder SHALL normalize each stacking filter using the existing `simplifyStackingFilter()` function to produce a short direction label
5. IF the GraphQL response contains errors, THEN THE Ship_Map_Builder SHALL log the error messages to console and treat the response as empty
6. IF the GraphQL request times out after 30 seconds, THEN THE Ship_Map_Builder SHALL log a timeout warning and skip the current STEM fetch cycle

### Requirement 3: Pobieranie pełnej listy zasobów (Resources) z STEM GraphQL

**User Story:** Jako użytkownik Ship Map Builder, chcę aby skrypt pobierał pełną listę zasobów (chutów) z STEM, abym widział również chuty bez aktywnych rezerwacji.

#### Acceptance Criteria

1. THE Ship_Map_Builder SHALL query the STEM_GraphQL_API with the `Resources` query using `nodeId` set to the configured Site_Code
2. THE Ship_Map_Builder SHALL request resources filtered by `resourceType: "CHUTE"` to limit the response to chute resources
3. WHEN resources are returned, THE Ship_Map_Builder SHALL extract for each resource: label, resourceType, and properties (as key-value pairs)
4. THE Ship_Map_Builder SHALL merge Resources data with Reservations data to produce a complete chute map: chutes with directions (from Reservations) and chutes without directions (from Resources minus Reservations)
5. IF the Resources query fails, THEN THE Ship_Map_Builder SHALL fall back to using only Reservations data and log a warning

### Requirement 4: Mapowanie danych STEM na elementy mapy

**User Story:** Jako użytkownik Ship Map Builder, chcę aby dane STEM były automatycznie dopasowane do elementów na mapie, abym widział informacje o kierunkach bezpośrednio na odpowiednich chute bubbles.

#### Acceptance Criteria

1. THE Ship_Map_Builder SHALL use the existing MatchIndex module to match STEM chute labels to map elements by name and chute field
2. WHEN STEM data is fetched, THE Ship_Map_Builder SHALL build a `stemElementMap` keyed by element key (name or id), containing: direction label, all directions, reservation status (assigned/unassigned), start time, end time, and user login
3. THE Ship_Map_Builder SHALL store the `stemElementMap` on the State object, consistent with the existing `vistaElementMap` and `ymsLocMap` patterns
4. WHEN a STEM chute label matches multiple map elements, THE Ship_Map_Builder SHALL apply the STEM data to each matched element
5. WHEN a map element matches no STEM chute label, THE Ship_Map_Builder SHALL not display any STEM overlay on that element

### Requirement 5: Wyświetlanie kierunku STEM na chute bubbles

**User Story:** Jako użytkownik Ship Map Builder, chcę widzieć przypisany kierunek (route) z STEM bezpośrednio na bąbelku chute'a, abym szybko identyfikował konfigurację sortowania bez otwierania STEM-a.

#### Acceptance Criteria

1. WHEN a chute element has STEM data with an assigned direction, THE Ship_Map_Builder SHALL display a STEM badge on the chute bubble showing the simplified direction label
2. THE STEM badge SHALL be rendered below existing badges (header, chute label, trailer icon, Vista badge) in the `_drawElements()` method, following the existing layering order
3. THE STEM badge SHALL use a distinct color (not conflicting with existing YMS blue, Vista green/yellow/red, or Focus mode colors) to visually distinguish STEM data from other overlays
4. WHEN a chute element has STEM data with no assigned direction (unassigned chute), THE Ship_Map_Builder SHALL display a visual indicator showing the chute is unassigned (e.g., "⊘ brak" or similar short label)
5. THE STEM badge SHALL only be rendered when the element width is at least 60 pixels and height is at least 28 pixels, consistent with existing badge rendering thresholds
6. WHILE a highlight (SSP search) is active, THE Ship_Map_Builder SHALL hide the STEM badge on non-highlighted elements, consistent with existing overlay behavior
7. WHILE Focus mode is active, THE Ship_Map_Builder SHALL hide the STEM badge, consistent with existing overlay behavior

### Requirement 6: Cykliczne odświeżanie danych STEM

**User Story:** Jako użytkownik Ship Map Builder, chcę aby dane STEM były automatycznie odświeżane, abym zawsze widział aktualną konfigurację sortowania.

#### Acceptance Criteria

1. THE Ship_Map_Builder SHALL fetch STEM data (Reservations and Resources) on a configurable refresh interval, with a default of 120000 milliseconds (2 minutes)
2. THE Ship_Map_Builder SHALL register the STEM refresh timer using the existing Lifecycle module for proper cleanup on page unload
3. THE Ship_Map_Builder SHALL perform the initial STEM data fetch during the startup sequence, after the map elements are loaded
4. WHEN a STEM fetch cycle completes, THE Ship_Map_Builder SHALL update the `stemElementMap` on State and trigger a canvas re-render via `R.requestRender()`
5. THE Ship_Map_Builder SHALL store the last STEM update timestamp on State as `stemLastUpdated` for display in the status panel
6. WHILE a STEM fetch is in progress, THE Ship_Map_Builder SHALL set `stemLoading` flag to true on State to prevent concurrent fetches

### Requirement 7: Tooltip z danymi STEM

**User Story:** Jako użytkownik Ship Map Builder, chcę widzieć szczegółowe dane STEM w tooltipie po najechaniu na chute, abym mógł sprawdzić pełne informacje o rezerwacji.

#### Acceptance Criteria

1. WHEN the user hovers over a chute element with STEM data, THE Ship_Map_Builder SHALL include a STEM section in the tooltip showing: direction label, all assigned directions (if multiple), reservation time range, and user login
2. THE STEM tooltip section SHALL be visually separated from other tooltip sections (YMS, Vista, FMC) using a section header (e.g., "── STEM ──")
3. WHEN the chute has no STEM reservation (unassigned), THE tooltip STEM section SHALL display "Brak przypisania" or equivalent indicator
4. THE STEM tooltip section SHALL use a distinct color for the header, consistent with the STEM badge color on the bubble

### Requirement 8: Konfiguracja STEM w CONFIG

**User Story:** Jako deweloper, chcę aby parametry STEM były konfigurowalne w obiekcie CONFIG, abym mógł łatwo dostosować zachowanie bez edycji kodu.

#### Acceptance Criteria

1. THE Ship_Map_Builder SHALL define STEM configuration in the CONFIG object including: `stemRefreshInterval` (default 120000ms), `stemEnabled` flag (default true), and `stemGraphqlUrl` (default `/graphql`)
2. THE Ship_Map_Builder SHALL respect the `stemEnabled` flag — WHEN set to false, THE Ship_Map_Builder SHALL skip all STEM data fetching and rendering
3. THE Ship_Map_Builder SHALL use the configured Site_Code (`CONFIG.warehouseId`) as the `nodeId` for STEM GraphQL queries, consistent with other data sources
