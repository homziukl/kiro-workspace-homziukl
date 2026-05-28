# Implementation Plan: Quick Suite MCP Bridge

## Overview

Implementacja MCP bridge'a łączącego Kiro IDE z Amazon Quick Suite. Bridge działa w modelu hybrydowym: web session (cookies SSO + httpx) dla większości narzędzi oraz boto3 API dla Action Connectors. Jeden plik Python, 12 narzędzi MCP, transport stdio — spójnie z istniejącymi bridge'ami (Rodeo, Rainbow).

## Tasks

- [x] 1. Scaffold projektu i bazowa struktura bridge'a
  - [x] 1.1 Utworzenie pliku `mcp-bridges/quicksuite/mcp_bridge_quicksuite.py` ze szkieletem: importy, stałe konfiguracyjne (env vars), logger stderr z prefixem `[quicksuite-bridge]`, instancja `Server("quicksuite-bridge")`, pusta funkcja `main()` z inicjalizacją MCP stdio
    - Zdefiniuj stałe: `QUICKSUITE_BASE_URL`, `QUICKSUITE_COOKIE`, `QUICKSUITE_TIMEOUT`, `QUICKSUITE_AWS_ACCOUNT_ID`
    - Logger: `print(..., file=sys.stderr)` z prefixem `[quicksuite-bridge]`
    - Entry point: `if __name__ == "__main__": asyncio.run(main())`
    - _Requirements: 10.1, 10.2, 10.3, 10.5, 10.6, 9.1_

  - [x] 1.2 Implementacja Cookie Manager — funkcje `_get_cookies_from_browser()` i `_get_cookies()`
    - `_get_cookies_from_browser()`: użyj `browser_cookie3.firefox(domain_name="aws.amazon.com")`, filtruj do domeny quicksight, zwróć string `"name1=val1; name2=val2"`
    - `_get_cookies()`: sprawdź `QUICKSUITE_COOKIE` env var, fallback do `_get_cookies_from_browser()`
    - Loguj liczbę cookies i rozmiar do stderr przy starcie
    - _Requirements: 1.1, 1.2, 1.4_

  - [x] 1.3 Implementacja `_get_headers()` — budowanie nagłówków HTTP
    - Zwróć dict z kluczami: `User-Agent`, `Accept`, `Referer`, `Cookie` (jeśli niepusty)
    - User-Agent: standardowy Firefox UA string
    - _Requirements: 1.5_

  - [ ]* 1.4 Property test: Cookie domain filtering (Property 1)
    - **Property 1: Cookie domain filtering**
    - Test z Hypothesis: dla dowolnego zestawu cookies z różnymi domenami, filtrowanie zwraca tylko cookies z domeny Quick Suite
    - **Validates: Requirements 1.1**

  - [ ]* 1.5 Property test: HTTP headers contain required keys (Property 2)
    - **Property 2: HTTP headers contain required keys**
    - Test z Hypothesis: dla dowolnego cookie string, `_get_headers()` zawiera `User-Agent`, `Accept`, `Referer`; gdy cookie niepusty — także `Cookie`
    - **Validates: Requirements 1.5**

- [x] 2. HTTP Client i obsługa błędów
  - [x] 2.1 Implementacja `_fetch_json()` i `_fetch_html()` — async HTTP client z httpx
    - `_fetch_json(path, method, json_body, params)`: request do Quick Suite, parsuj JSON, loguj do stderr
    - `_fetch_html(path, params)`: request, parsuj BeautifulSoup
    - Timeout z `QUICKSUITE_TIMEOUT` (domyślnie 45s)
    - Detekcja SSO expiry: HTTP 401/403 lub redirect do SSO → raise `PermissionError`
    - _Requirements: 9.1, 9.4, 1.3, 10.3_

  - [x] 2.2 Implementacja warstwowej obsługi błędów w dispatcherze `call_tool()`
    - `PermissionError` → komunikat o wygaśnięciu SSO
    - `httpx.ConnectError` → komunikat o problemie sieciowym
    - `httpx.TimeoutException` → komunikat o timeout z wartością
    - `botocore.ClientError` → format `"AWS ERROR [{code}]: {message}"`
    - Catch-all `Exception` → `"Error: {type}: {message}"`
    - _Requirements: 9.2, 9.3, 1.3, 6.5_

  - [ ]* 2.3 Property test: HTTP error responses include status code (Property 3)
    - **Property 3: HTTP error responses include status code and descriptive message**
    - Test z Hypothesis: dla dowolnego kodu 4xx/5xx, error handler produkuje niepusty komunikat zawierający kod statusu
    - **Validates: Requirements 1.3, 2.3**

  - [ ]* 2.4 Property test: boto3 error mapping preserves code and message (Property 5)
    - **Property 5: boto3 error mapping preserves error code and message**
    - Test z Hypothesis: dla dowolnego `ClientError`, user-facing message zawiera oryginalny error code i message
    - **Validates: Requirements 6.5**

- [x] 3. Checkpoint — Weryfikacja fundamentów
  - Ensure all tests pass, ask the user if questions arise.
  - Sprawdź: bridge startuje, cookies się ładują, HTTP client działa, błędy są obsługiwane poprawnie

- [x] 4. Response Formatters i Discovery Cache
  - [x] 4.1 Implementacja klasy `DiscoveryCache` z TTL
    - `__init__(ttl_seconds=300)`, `get()` → dane lub None, `set(data)` → zapis z timestamp
    - _Requirements: 8.3_

  - [ ]* 4.2 Property test: Discovery cache respects TTL (Property 6)
    - **Property 6: Discovery cache respects TTL**
    - Test z Hypothesis: `set()` + natychmiastowy `get()` zwraca dane (round-trip); po upływie TTL `get()` zwraca None
    - **Validates: Requirements 8.3**

  - [x] 4.3 Implementacja formatterów odpowiedzi
    - `_format_chat_response(raw)` — Markdown z tabelami jeśli structured data
    - `_format_spaces_list(raw)` — tabela Markdown
    - `_format_research_results(raw)` — structured Markdown
    - `_format_flow_status(raw)` — status wykonania
    - `_format_search_results(results)` — title, snippet, source, score
    - `_format_connectors(connectors)` — lista connectorów
    - _Requirements: 2.4, 7.2_

  - [ ]* 4.4 Property test: Formatter output contains all required fields (Property 4)
    - **Property 4: Formatter output contains all required fields from input data**
    - Test z Hypothesis: dla dowolnego rekordu z polami, formatter produkuje Markdown zawierający każdą wartość pola
    - **Validates: Requirements 2.4, 6.3, 7.2**

- [x] 5. Web Session Tool Handlers — Chat, Spaces, Research
  - [x] 5.1 Implementacja `_handle_chat()` — narzędzie `quicksuite_chat`
    - Przyjmij `message`, opcjonalne `agent_id`, `space_id`
    - POST do chat API, parsuj odpowiedź, formatuj Markdown
    - Obsłuż błędy i pusty response
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [x] 5.2 Implementacja `_handle_list_spaces()` i `_handle_space_details()` — narzędzia Spaces
    - `quicksuite_list_spaces`: GET listing, parsuj metadata (name, description, data_sources, status)
    - `quicksuite_space_details(space_id)`: GET detail, zwróć data sources, connectors, members
    - Obsłuż brak dostępu (404/403) z czytelnym komunikatem
    - _Requirements: 3.1, 3.2, 3.3, 3.4_

  - [x] 5.3 Implementacja `_handle_research()` — narzędzie `quicksuite_research`
    - Przyjmij `query`, opcjonalne `space_id`
    - POST query, czekaj max 55s (poniżej 60s timeout Quick Suite)
    - Formatuj wyniki jako Markdown
    - Obsłuż timeout z sugestią podziału zapytania
    - _Requirements: 4.1, 4.2, 4.3, 4.4_

  - [ ]* 5.4 Unit testy dla Chat, Spaces, Research handlers
    - Test: chat zwraca sformatowany Markdown
    - Test: list_spaces parsuje metadata poprawnie
    - Test: space_details obsługuje brak dostępu
    - Test: research timeout zwraca sugestię
    - _Requirements: 2.1–2.5, 3.1–3.4, 4.1–4.4_

- [x] 6. Web Session Tool Handlers — Flows, Index, Discovery
  - [x] 6.1 Implementacja handlerów Quick Flows — `_handle_list_flows()`, `_handle_trigger_flow()`, `_handle_create_flow()`
    - `quicksuite_list_flows`: GET listing, zwróć name, description, status
    - `quicksuite_trigger_flow(flow_id, input_params)`: POST trigger, zwróć status i output
    - `quicksuite_create_flow(description)`: POST natural language description
    - Obsłuż błędy trigger/create z descriptive message
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

  - [x] 6.2 Implementacja `_handle_search_index()` — narzędzie `quicksuite_search_index`
    - Przyjmij `query`, zwróć wyniki z title, snippet, source, relevance_score
    - Formatuj jako Markdown
    - Obsłuż brak wyników z sugestią alternatywnych terminów
    - _Requirements: 7.1, 7.2, 7.3_

  - [x] 6.3 Implementacja `_handle_discover()` — narzędzie `quicksuite_discover` z cache
    - Agreguj info z wielu endpointów: spaces, flows, agents, data_sources
    - Użyj `DiscoveryCache` (TTL 5 min)
    - Zwróć structured overview jako Markdown
    - _Requirements: 8.1, 8.2, 8.3_

  - [ ]* 6.4 Unit testy dla Flows, Index, Discovery handlers
    - Test: list_flows zwraca poprawną listę
    - Test: trigger_flow obsługuje błąd
    - Test: search_index bez wyników zwraca sugestię
    - Test: discover używa cache (drugie wywołanie nie robi HTTP)
    - _Requirements: 5.1–5.5, 7.1–7.3, 8.1–8.3_

- [x] 7. Checkpoint — Weryfikacja web session tools
  - Ensure all tests pass, ask the user if questions arise.
  - Sprawdź: wszystkie 9 web session tools zarejestrowane i działają z mockami

- [x] 8. boto3 Handler — Action Connectors
  - [x] 8.1 Implementacja boto3 layer — `_get_boto3_client()`, `_boto3_available()`, handlery connectorów
    - `_get_boto3_client()`: twórz boto3 QuickSight client, zwróć None jeśli brak credentials
    - `_boto3_available()`: sprawdź czy boto3 tools powinny być zarejestrowane
    - `_handle_list_connectors()`: `list_action_connectors()` via boto3
    - `_handle_create_connector(name, endpoint_url, auth_method, connector_type)`: `create_action_connector()`, zwróć connector_id i status
    - `_handle_delete_connector(connector_id)`: `delete_action_connector()`
    - Graceful degradation: brak credentials → skip tools + warning stderr
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_

  - [ ]* 8.2 Unit testy dla boto3 handlers
    - Test: list_connectors zwraca sformatowaną listę
    - Test: create_connector zwraca ID i status
    - Test: delete_connector obsługuje nieistniejący connector
    - Test: brak AWS credentials → tools nie rejestrowane, warning w stderr
    - Test: ClientError → czytelny komunikat z kodem i wiadomością
    - _Requirements: 6.1–6.6_

- [x] 9. Tool Registry i MCP Server wiring
  - [x] 9.1 Implementacja `list_tools()` — rejestracja wszystkich narzędzi MCP z inputSchema
    - Zarejestruj 9 web session tools (zawsze)
    - Zarejestruj 3 boto3 tools (warunkowo — tylko gdy `_boto3_available()`)
    - Każde narzędzie z poprawnym `inputSchema` (JSON Schema) zgodnym z design doc
    - _Requirements: 2.1, 3.1, 3.3, 4.1, 5.1, 5.2, 5.5, 6.1, 6.2, 6.4, 7.1, 8.1, 10.6_

  - [x] 9.2 Implementacja `call_tool()` dispatcher — routing do handlerów
    - Mapowanie nazwy narzędzia → handler function
    - Warstwowa obsługa błędów (z task 2.2)
    - _Requirements: 10.6, 9.1_

  - [x] 9.3 Implementacja `main()` — pełna inicjalizacja bridge'a
    - Załaduj cookies, zaloguj stats
    - Zainicjalizuj boto3 client (opcjonalnie)
    - Uruchom `CookieRefresher` z `mcp-bridges/shared/cookie_refresher.py`
    - Start MCP stdio server loop
    - _Requirements: 10.2, 10.4, 10.6, 1.4_

  - [ ]* 9.4 Unit testy dla tool registry i server wiring
    - Test: list_tools zwraca 12 narzędzi (z boto3) lub 9 (bez boto3)
    - Test: call_tool routuje poprawnie do handlerów
    - Test: main() inicjalizuje wszystkie komponenty
    - _Requirements: 10.2, 10.6_

- [x] 10. Final checkpoint — Pełna weryfikacja
  - Ensure all tests pass, ask the user if questions arise.
  - Sprawdź: bridge startuje, wszystkie 12 narzędzi zarejestrowane, property testy przechodzą, unit testy przechodzą, obsługa błędów działa poprawnie

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties (6 properties from design)
- Unit tests validate specific examples and edge cases
- Język implementacji: Python (zgodnie z design doc)
- Plik docelowy: `mcp-bridges/quicksuite/mcp_bridge_quicksuite.py`
- Testy: `test_quicksuite_bridge.py` (unit) + `test_quicksuite_properties.py` (PBT)
