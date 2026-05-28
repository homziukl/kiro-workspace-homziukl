# Requirements Document

## Introduction

MCP Session Bridge dla Amazon Quick Suite — moduł łączący Kiro z platformą Amazon Quick Suite (ewolucja QuickSight) poprzez sesję przeglądarkową (cookies SSO). Bridge umożliwia odpytywanie agentów czatowych Quick Suite, przeglądanie Spaces, uruchamianie Quick Research oraz interakcję z Quick Flows — wszystko z poziomu Kiro IDE.

Quick Suite to agentyczna platforma AI łącząca: Quick Research (deep research), Quick Sight (dashboardy BI), Quick Flows (automatyzacja workflow), Quick Automate (multi-agent), Chat Agents, Quick Index (repozytorium wiedzy) i Spaces (grupowanie danych i integracji).

Bridge działa analogicznie do istniejących bridge'ów (Rodeo, Rainbow) — używa cookies z Firefoksa (browser_cookie3) lub zmiennej środowiskowej, komunikuje się z web UI Quick Suite przez HTTP, parsuje odpowiedzi i udostępnia narzędzia przez protokół MCP (stdio).

## Glossary

- **Bridge**: moduł MCP łączący Kiro z zewnętrznym systemem webowym przez sesję przeglądarkową
- **Quick_Suite**: platforma Amazon Quick Suite (dawniej QuickSight) — agentyczna platforma AI do analizy danych, automatyzacji i badań
- **Chat_Agent**: agent czatowy w Quick Suite z dostępem do Spaces i narzędzi
- **Space**: kontener w Quick Suite grupujący źródła danych, integracje i usługi
- **Quick_Research**: moduł deep research w Quick Suite do badań na danych enterprise i zewnętrznych
- **Quick_Flow**: workflow automatyzacji tworzony w Quick Suite za pomocą języka naturalnego
- **Quick_Index**: zunifikowane repozytorium wiedzy z możliwością wyszukiwania
- **Action_Connector**: konektor w Quick Suite łączący z zewnętrznymi serwisami (zarządzany przez API boto3)
- **SSO_Session**: sesja uwierzytelniania Single Sign-On używana do autoryzacji requestów
- **Cookie_Refresher**: komponent odświeżający cookies SSO w tle (istniejący moduł shared)
- **MCP_Server**: serwer protokołu Model Context Protocol udostępniający narzędzia przez stdio

## Requirements

### Requirement 1: Uwierzytelnianie sesji Quick Suite

**User Story:** Jako użytkownik Kiro, chcę aby bridge automatycznie pobierał cookies SSO z mojej przeglądarki Firefox, abym nie musiał ręcznie kopiować tokenów sesji.

#### Acceptance Criteria

1. WHEN the Bridge starts, THE Bridge SHALL attempt to auto-fetch SSO cookies from Firefox using browser_cookie3 filtered to the Quick Suite domain
2. WHERE the environment variable QUICKSUITE_COOKIE is set, THE Bridge SHALL use the environment variable value instead of auto-fetching cookies from Firefox
3. IF the SSO session has expired (HTTP 401/403 or SSO redirect detected), THEN THE Bridge SHALL return a descriptive error message indicating that the user needs to re-authenticate in Firefox
4. THE Bridge SHALL log the number of loaded cookies and their total size to stderr on startup
5. WHEN cookies are loaded, THE Bridge SHALL construct HTTP headers mimicking a standard Firefox browser request including User-Agent, Accept, and Referer headers

### Requirement 2: Odpytywanie Chat Agentów

**User Story:** Jako użytkownik Kiro, chcę wysyłać pytania do agentów czatowych Quick Suite, aby uzyskiwać odpowiedzi oparte o dane z podłączonych Spaces i narzędzi.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `quicksuite_chat` that accepts a message string and an optional agent/topic identifier
2. WHEN a chat message is sent, THE Bridge SHALL submit the message to the Quick Suite web chat interface via HTTP POST and return the agent response as text
3. IF the Chat_Agent returns an error or empty response, THEN THE Bridge SHALL return a descriptive error message including the HTTP status code
4. WHEN the response contains structured data (tables, lists), THE Bridge SHALL format the response as readable Markdown text
5. THE Bridge SHALL support specifying which Space context to use for the chat query via an optional space_id parameter

### Requirement 3: Przeglądanie Spaces

**User Story:** Jako użytkownik Kiro, chcę przeglądać dostępne Spaces w Quick Suite, abym wiedział jakie źródła danych i integracje są dostępne.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `quicksuite_list_spaces` that returns a list of available Spaces with their names, descriptions, and connected data sources
2. WHEN the list of Spaces is fetched, THE Bridge SHALL parse the HTML response and extract Space metadata into a structured format
3. THE Bridge SHALL expose an MCP tool named `quicksuite_space_details` that accepts a space_id and returns detailed information about a specific Space including its data sources, connectors, and members
4. IF a requested Space does not exist or the user lacks access, THEN THE Bridge SHALL return a clear error message indicating the access issue

### Requirement 4: Quick Research

**User Story:** Jako użytkownik Kiro, chcę uruchamiać Quick Research z poziomu Kiro, aby przeprowadzać deep research na danych enterprise i zewnętrznych bez przełączania się do przeglądarki.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `quicksuite_research` that accepts a research query string and an optional Space context
2. WHEN a research query is submitted, THE Bridge SHALL send the query to the Quick Research interface and return the research results as formatted Markdown
3. WHILE a research query is being processed, THE Bridge SHALL wait for the response up to 55 seconds (below the Quick Suite 60-second timeout)
4. IF the research query times out, THEN THE Bridge SHALL return an error message indicating the timeout and suggest breaking the query into smaller parts

### Requirement 5: Interakcja z Quick Flows

**User Story:** Jako użytkownik Kiro, chcę przeglądać istniejące Quick Flows i wyzwalać ich uruchomienie, abym mógł automatyzować zadania bez przełączania się do UI Quick Suite.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `quicksuite_list_flows` that returns a list of available Quick Flows with their names, descriptions, and status
2. THE Bridge SHALL expose an MCP tool named `quicksuite_trigger_flow` that accepts a flow_id and optional input parameters to trigger execution of an existing Quick Flow
3. WHEN a Quick Flow is triggered, THE Bridge SHALL return the execution status and any immediate output from the flow
4. IF a Quick Flow fails to trigger or returns an error, THEN THE Bridge SHALL return a descriptive error message including the failure reason
5. THE Bridge SHALL expose an MCP tool named `quicksuite_create_flow` that accepts a natural language description and submits it to the Quick Flows creation interface to create a new flow

### Requirement 6: Zarządzanie Action Connectors (boto3 API)

**User Story:** Jako użytkownik Kiro, chcę zarządzać Action Connectors w Quick Suite programowo, abym mógł dodawać i konfigurować integracje z zewnętrznymi serwisami MCP.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `quicksuite_list_connectors` that uses boto3 QuickSight API to list all Action Connectors in the account
2. THE Bridge SHALL expose an MCP tool named `quicksuite_create_connector` that accepts connector configuration (name, type, endpoint URL, authentication method) and creates a new Action Connector via boto3 API
3. WHEN a connector is created, THE Bridge SHALL return the connector ID and status
4. THE Bridge SHALL expose an MCP tool named `quicksuite_delete_connector` that accepts a connector_id and deletes the Action Connector via boto3 API
5. IF a boto3 API call fails, THEN THE Bridge SHALL return the AWS error code and message in a readable format
6. WHERE AWS credentials are not configured, THE Bridge SHALL skip boto3-based tools and log a warning to stderr instead of failing entirely

### Requirement 7: Quick Index — wyszukiwanie w repozytorium wiedzy

**User Story:** Jako użytkownik Kiro, chcę przeszukiwać Quick Index, aby szybko znajdować informacje w zunifikowanym repozytorium wiedzy Quick Suite.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `quicksuite_search_index` that accepts a search query string and returns matching results from Quick Index
2. WHEN search results are returned, THE Bridge SHALL format each result with its title, snippet, source, and relevance score as Markdown
3. IF no results are found, THEN THE Bridge SHALL return a message indicating no matches and suggest alternative search terms

### Requirement 8: Odkrywanie dostępnych narzędzi (Discovery)

**User Story:** Jako użytkownik Kiro, chcę zobaczyć jakie narzędzia i dashboardy są dostępne w Quick Suite, abym wiedział co mogę odpytywać przez bridge.

#### Acceptance Criteria

1. THE Bridge SHALL expose an MCP tool named `quicksuite_discover` that returns a summary of available Quick Suite capabilities for the current user including accessible Spaces, Flows, Agents, and data sources
2. WHEN discovery is performed, THE Bridge SHALL aggregate information from multiple Quick Suite pages into a single structured overview
3. THE Bridge SHALL cache the discovery results for 5 minutes to avoid excessive requests to Quick Suite

### Requirement 9: Obsługa błędów i logowanie

**User Story:** Jako użytkownik Kiro, chcę otrzymywać czytelne komunikaty błędów, abym wiedział co poszło nie tak i jak to naprawić.

#### Acceptance Criteria

1. THE Bridge SHALL log all HTTP requests and responses (status codes) to stderr with a `[quicksuite-bridge]` prefix
2. IF an HTTP request fails with a network error, THEN THE Bridge SHALL return an error message including the error type and suggest checking network connectivity
3. IF the Quick Suite web UI returns unexpected HTML structure, THEN THE Bridge SHALL return a partial result with a warning that the page structure may have changed
4. THE Bridge SHALL handle connection timeouts gracefully with a configurable timeout (default 45 seconds) via the QUICKSUITE_TIMEOUT environment variable

### Requirement 10: Struktura i uruchomienie bridge'a

**User Story:** Jako deweloper, chcę aby bridge był spójny z istniejącymi bridge'ami w projekcie, abym mógł go łatwo utrzymywać i rozszerzać.

#### Acceptance Criteria

1. THE Bridge SHALL be implemented as a single Python file `mcp_bridge_quicksuite.py` in the `mcp-bridges/quicksuite/` directory
2. THE Bridge SHALL use the `mcp` library with Server and stdio transport, consistent with existing bridges (Rodeo, Rainbow)
3. THE Bridge SHALL use `httpx` for async HTTP requests and `BeautifulSoup` for HTML parsing
4. THE Bridge SHALL use the shared `CookieRefresher` from `mcp-bridges/shared/cookie_refresher.py` for background SSO session keep-alive
5. THE Bridge SHALL be configurable via environment variables: QUICKSUITE_BASE_URL, QUICKSUITE_COOKIE, QUICKSUITE_TIMEOUT, QUICKSUITE_AWS_ACCOUNT_ID
6. WHEN the Bridge starts, THE Bridge SHALL register all available tools and start the MCP stdio server loop
