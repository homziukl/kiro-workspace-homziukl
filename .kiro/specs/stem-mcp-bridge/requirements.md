# Requirements Document

## Introduction

MCP Session Bridge dla Amazon STEM (stem-eu.corp.amazon.com) — moduł łączący Kiro z platformą STEM w celu odpytywania danych o sprzęcie (Equipment) i regułach sortowania (Sortation Rules / Reservations) dla danego site'u.

STEM to korporacyjna aplikacja React/SPA chroniona przez SSO (Midway), która udostępnia dane przez **GraphQL API** (`https://stem-eu.corp.amazon.com/graphql`). Autoryzacja wymaga cookies SSO + tokenu CSRF pobieranego z dedykowanego endpointu.

Bridge działa analogicznie do istniejących bridge'ów w `mcp-bridges/` — używa cookies z Firefoksa (browser_cookie3), httpx do requestów HTTP i protokołu MCP (stdio) do komunikacji z Kiro.

## Glossary

- **Bridge**: moduł MCP łączący Kiro z zewnętrznym systemem webowym przez sesję przeglądarkową (cookies SSO)
- **STEM**: System for Tracking Equipment and Maintenance — korporacyjna platforma Amazon do zarządzania sprzętem i konfiguracją sortowania w FC
- **GraphQL_API**: endpoint `https://stem-eu.corp.amazon.com/graphql` przyjmujący zapytania GraphQL (POST JSON)
- **CSRF_Token**: token anti-CSRF pobierany z `https://stem-eu.corp.amazon.com/csrfToken`, wymagany w headerze `anti-csrftoken-a2z`
- **Reservation**: reguła sortowania (rezerwacja) w STEM — definiuje przypisanie kierunku (stackingFilter) do zasobu (chute/lane)
- **stackingFilter**: kierunek/lane przypisany do chute'a w regule sortowania (np. kod kierunku wysyłki)
- **Chute**: zjazd/destination na sorterze, identyfikowany przez `resources[].label`
- **Equipment**: sprzęt zainstalowany na site'cie (sortery, konwejery, skanery, wagi, drukarki etykiet itp.)
- **Site_Code**: trzyliterowy kod identyfikujący magazyn Amazon (np. KTW3, WRO5), przekazywany jako `nodeId` w GraphQL
- **SSO_Session**: sesja uwierzytelniania Single Sign-On (Midway) używana do autoryzacji requestów do STEM
- **MCP_Server**: serwer protokołu Model Context Protocol udostępniający narzędzia przez stdio

## Requirements

### Requirement 1: Uwierzytelnianie sesji STEM z CSRF

**User Story:** Jako użytkownik Kiro, chcę aby bridge automatycznie pobierał cookies SSO i token CSRF, abym nie musiał ręcznie konfigurować autoryzacji.

#### Acceptance Criteria

1. WHEN the Bridge starts, THE Bridge SHALL attempt to auto-fetch SSO cookies from Firefox using browser_cookie3 filtered to the `amazon.com` domain
2. WHERE the environment variable STEM_COOKIE is set to a value other than "auto", THE Bridge SHALL use the environment variable value instead of auto-fetching cookies from Firefox
3. BEFORE making any GraphQL request, THE Bridge SHALL fetch a CSRF token from `https://stem-eu.corp.amazon.com/csrfToken` using a GET request with SSO cookies
4. WHEN making GraphQL requests, THE Bridge SHALL include the CSRF token in the `anti-csrftoken-a2z` header, along with `Content-Type: application/json` and `Accept: */*`
5. IF the SSO session has expired (HTTP 401/403 or redirect to Midway/SSO detected in response URL), THEN THE Bridge SHALL return a descriptive error message indicating that the user needs to re-authenticate in Firefox
6. THE Bridge SHALL use `httpx` with `verify=False` for all HTTP requests, consistent with existing bridges

### Requirement 2: Pobieranie reguł sortowania (Reservations) przez GraphQL

**User Story:** Jako użytkownik Kiro, chcę odpytywać reguły sortowania (reservations) z STEM, abym mógł szybko sprawdzić konfigurację sortowania — które chuty mają przypisane kierunki, a które nie.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `stem_get_sortation_rules` that fetches reservations via GraphQL query `Reservations` with variable `nodeId` set to the site code
2. THE GraphQL query SHALL request fields: `reservationId`, `stackingFilters`, `startTime`, `endTime`, `lastUpdateTime`, `userLogin`, `reservationProperties { key value }`, `resources { resourceId label resourceType }`
3. WHEN the reservations are returned, THE Bridge SHALL normalize each reservation into a flat structure containing: chute label (from `resources[0].label`), stacking filter / direction (from `stackingFilters[0]`), reservation ID, start/end time, and user login
4. THE Bridge SHALL support an optional `chute` parameter to filter results by chute label using case-insensitive substring matching
5. THE Bridge SHALL support an optional `search` parameter to filter reservations by any field using case-insensitive substring matching
6. WHEN the reservations list is returned, THE Bridge SHALL include the total count of reservations, count of chutes with directions assigned, and count of chutes without directions (empty stackingFilters)
7. IF the GraphQL response contains errors, THEN THE Bridge SHALL return the error messages from the response

### Requirement 3: Pobieranie danych o sprzęcie (Equipment) przez GraphQL

**User Story:** Jako użytkownik Kiro, chcę odpytywać listę sprzętu zainstalowanego na site'cie z STEM, abym mógł szybko sprawdzić konfigurację sprzętową bez otwierania przeglądarki.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `stem_get_equipment` that fetches equipment data via the STEM GraphQL API
2. WHEN the equipment data is fetched, THE Bridge SHALL normalize it into a structured JSON format containing at minimum: equipment name, type, location, and status
3. THE Bridge SHALL support an optional `equipment_type` parameter to filter results by equipment type
4. THE Bridge SHALL support an optional `search` parameter to filter equipment by name or location using case-insensitive substring matching
5. WHEN the equipment list is returned, THE Bridge SHALL include the total count of matching equipment items in the response
6. IF the equipment GraphQL query is not yet known, THE Bridge SHALL attempt to discover it by introspecting the GraphQL schema or fall back to fetching the equipment page HTML

### Requirement 4: Podsumowanie danych STEM

**User Story:** Jako użytkownik Kiro, chcę uzyskać szybkie podsumowanie reguł sortowania, abym miał ogólny obraz konfiguracji site'u — ile chutów ma kierunki, ile nie.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `stem_summary` that returns an aggregated overview including: total reservations, chutes with directions, chutes without directions, and list of unassigned chutes
2. WHEN the summary is generated, THE Bridge SHALL fetch reservations via GraphQL
3. THE Bridge SHALL calculate chutes without directions as those where `stackingFilters` is empty or null
4. IF the GraphQL request fails, THEN THE Bridge SHALL return an error message with details

### Requirement 5: Konfiguracja site'u

**User Story:** Jako użytkownik Kiro, chcę łatwo przełączać się między site'ami, abym mógł sprawdzać dane STEM dla różnych magazynów.

#### Acceptance Criteria

1. THE Bridge SHALL use the environment variable STEM_SITE_CODE to determine the default site code, with a fallback value of "KTW3"
2. EACH MCP tool SHALL accept an optional `site_code` parameter that overrides the default site code for that single request
3. THE Bridge SHALL pass the site code as `nodeId` variable in GraphQL queries
4. THE Bridge SHALL use the environment variable STEM_BASE_URL to allow overriding the base URL, with a default of `https://stem-eu.corp.amazon.com`

### Requirement 6: Obsługa błędów i logowanie

**User Story:** Jako użytkownik Kiro, chcę otrzymywać czytelne komunikaty błędów, abym wiedział co poszło nie tak i jak to naprawić.

#### Acceptance Criteria

1. THE Bridge SHALL log all HTTP requests and response status codes to stderr with a `[stem-bridge]` prefix
2. IF an HTTP request fails with a network error (connection refused, DNS failure, timeout), THEN THE Bridge SHALL return an error message including the error type and suggest checking VPN/network connectivity
3. IF an HTTP request times out, THEN THE Bridge SHALL use a configurable timeout (default 45 seconds) via the STEM_TIMEOUT environment variable
4. IF the STEM GraphQL endpoint returns an HTTP 5xx error, THEN THE Bridge SHALL return an error message indicating that STEM is experiencing issues and suggest retrying later
5. IF the CSRF token fetch fails, THEN THE Bridge SHALL return an error indicating CSRF token retrieval failed and suggest re-authenticating in Firefox

### Requirement 7: Struktura i uruchomienie bridge'a

**User Story:** Jako deweloper, chcę aby bridge był spójny z istniejącymi bridge'ami w projekcie, abym mógł go łatwo utrzymywać i rozszerzać.

#### Acceptance Criteria

1. THE Bridge SHALL be implemented as a single Python file `mcp_bridge_stem.py` in the `mcp-bridges/stem/` directory
2. THE Bridge SHALL use the `mcp` library with Server and stdio transport, consistent with existing bridges (Dockmaster, SSP, Vista)
3. THE Bridge SHALL use `httpx` for async HTTP requests — no HTML parsing library needed (GraphQL returns JSON)
4. THE Bridge SHALL define tools via `@app.list_tools()` and `@app.call_tool()` decorators following the existing bridge pattern
5. THE Bridge SHALL return all tool results as `TextContent` with JSON-serialized data
6. WHEN the Bridge starts, THE Bridge SHALL register all available tools and start the MCP stdio server loop via `asyncio.run(main())`
7. THE Bridge SHALL be runnable with: `python mcp_bridge_stem.py` after installing dependencies: `pip install mcp httpx browser-cookie3`
