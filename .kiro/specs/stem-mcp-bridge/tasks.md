# Plan implementacji: STEM MCP Bridge

## Przegląd

Implementacja MCP bridge'a dla platformy Amazon STEM — pojedynczy plik Python (`mcp_bridge_stem.py`) komunikujący się z STEM GraphQL API. Bridge udostępnia 3 narzędzia MCP: `stem_get_sortation_rules`, `stem_get_equipment`, `stem_summary`. Wzorzec zgodny z istniejącym bridge'em Dockmaster.

## Zadania

- [x] 1. Utworzenie struktury pliku i konfiguracji globalnej
  - [x] 1.1 Utworzenie pliku `mcp-bridges/stem/mcp_bridge_stem.py` z docstringiem modułu, importami (`asyncio`, `json`, `os`, `sys`, `time`, `httpx`, `mcp.server.Server`, `mcp.types.TextContent`, `mcp.types.Tool`, `mcp.server.stdio`) oraz stałymi globalnymi: `STEM_BASE_URL`, `SITE_CODE`, `REQUEST_TIMEOUT`, `LOG_PREFIX`
    - Wzoruj się na `mcp-bridges/dockmaster/mcp_bridge_dockmaster.py`
    - Zainicjalizuj `app = Server("stem-bridge")`
    - _Requirements: 5.1, 5.4, 7.1, 7.2, 7.3_

  - [x] 1.2 Utworzenie katalogu testów `mcp-bridges/stem/tests/` z plikiem `__init__.py`
    - _Requirements: 7.1_

- [x] 2. Implementacja warstwy autentykacji (cookies + CSRF)
  - [x] 2.1 Implementacja funkcji `_get_cookies() -> str`
    - Sprawdź env var `STEM_COOKIE` — jeśli ustawiony i != "auto", zwróć jego wartość
    - W przeciwnym razie pobierz cookies z Firefoksa przez `browser_cookie3.firefox(domain_name="amazon.com")`
    - Loguj na stderr z prefixem `[stem-bridge]`
    - _Requirements: 1.1, 1.2_

  - [ ]* 2.2 Napisz property test dla `_get_cookies()`
    - **Property 1: Cookie source resolution**
    - **Validates: Requirements 1.2**

  - [x] 2.3 Implementacja funkcji `async _fetch_csrf_token(cookies: str) -> str`
    - GET `{STEM_BASE_URL}/csrfToken` z cookies SSO
    - Sprawdź HTTP 401/403 i redirect do Midway/SSO — zwróć czytelny błąd
    - Loguj request i status na stderr
    - _Requirements: 1.3, 1.5, 6.5_

- [x] 3. Implementacja klienta GraphQL
  - [x] 3.1 Implementacja funkcji `async _graphql_query(query: str, variables: dict, cookies: str, csrf_token: str) -> dict`
    - POST `{STEM_BASE_URL}/graphql` z body `{"query": query, "variables": variables}`
    - Headery: `anti-csrftoken-a2z`, `Content-Type: application/json`, `Accept: */*`, `Cookie`
    - `verify=False`, timeout z `REQUEST_TIMEOUT`
    - Sprawdź `errors` w odpowiedzi JSON — zwróć error messages
    - Obsłuż HTTP 5xx, timeout, connection error z czytelnymi komunikatami
    - Loguj request i status na stderr
    - _Requirements: 1.4, 1.6, 6.1, 6.2, 6.3, 6.4, 7.3_

  - [ ]* 3.2 Napisz property test dla headerów GraphQL
    - **Property 2: GraphQL request headers include CSRF token**
    - **Validates: Requirements 1.4**

- [ ] 4. Checkpoint — weryfikacja warstwy auth i GraphQL
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Implementacja normalizacji danych i narzędzia sortation rules
  - [x] 5.1 Zdefiniowanie stałej `RESERVATIONS_QUERY` z zapytaniem GraphQL Reservations
    - Pola: `reservationId`, `stackingFilters`, `startTime`, `endTime`, `lastUpdateTime`, `userLogin`, `reservationProperties { key value }`, `resources { resourceId label resourceType }`
    - _Requirements: 2.2_

  - [x] 5.2 Implementacja funkcji `_normalize_reservations(raw_reservations: list[dict]) -> list[dict]`
    - Spłaszcz strukturę: `chute` ← `resources[0].label`, `direction` ← `stackingFilters[0]`, `all_directions` ← `stackingFilters`, `reservation_id`, `start_time`/`end_time` (epoch ms → ISO string), `user_login`, `properties` (lista → dict)
    - Obsłuż brakujące pola, puste listy, null values
    - _Requirements: 2.3_

  - [ ]* 5.3 Napisz property test dla normalizacji rezerwacji
    - **Property 3: Reservation normalization produces required fields**
    - **Validates: Requirements 2.3**

  - [x] 5.4 Implementacja handlera `async _handle_sortation_rules(args: dict) -> list[TextContent]`
    - Pobierz cookies, CSRF token, wykonaj GraphQL query
    - Normalizuj rezerwacje
    - Filtruj po `chute` (substring, case-insensitive) jeśli podany
    - Filtruj po `search` (substring w dowolnym polu, case-insensitive) jeśli podany
    - Obsłuż opcjonalny `site_code` override
    - Oblicz statystyki: total, with_directions, without_directions
    - Zwróć JSON jako `TextContent`
    - Obsłuż wyjątki (timeout, connection, auth) z czytelnymi komunikatami
    - _Requirements: 2.1, 2.3, 2.4, 2.5, 2.6, 2.7, 5.2, 5.3, 6.1, 6.2, 6.3, 6.4, 7.5_

  - [ ]* 5.5 Napisz property test dla filtrowania rezerwacji
    - **Property 4: Reservation filtering correctness**
    - **Validates: Requirements 2.4, 2.5**

  - [ ]* 5.6 Napisz property test dla klasyfikacji kierunków
    - **Property 5: Direction classification invariant**
    - **Validates: Requirements 2.6, 4.3**

- [x] 6. Implementacja narzędzia equipment
  - [x] 6.1 Implementacja funkcji `_normalize_equipment(raw_equipment: list[dict]) -> list[dict]`
    - Spłaszcz strukturę do: `name`, `type`, `location`, `status` (+ dodatkowe pola z odkrytego schematu)
    - _Requirements: 3.2_

  - [ ]* 6.2 Napisz property test dla normalizacji equipment
    - **Property 6: Equipment normalization produces required fields**
    - **Validates: Requirements 3.2**

  - [x] 6.3 Implementacja handlera `async _handle_equipment(args: dict) -> list[TextContent]`
    - Pobierz cookies, CSRF token, wykonaj GraphQL query dla equipment
    - Normalizuj dane, filtruj po `equipment_type` i `search`
    - Obsłuż opcjonalny `site_code` override
    - Zwróć JSON z listą i total count
    - Jeśli query equipment nie jest znany — fallback do introspection lub HTML
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 5.2, 5.3, 7.5_

  - [ ]* 6.4 Napisz property test dla filtrowania equipment
    - **Property 7: Equipment filtering correctness**
    - **Validates: Requirements 3.3, 3.4**

  - [ ]* 6.5 Napisz property test dla spójności count equipment
    - **Property 8: Equipment count consistency**
    - **Validates: Requirements 3.5**

- [x] 7. Implementacja narzędzia summary
  - [x] 7.1 Implementacja handlera `async _handle_summary(args: dict) -> list[TextContent]`
    - Pobierz rezerwacje (reużyj logikę z sortation rules)
    - Oblicz: total_reservations, chutes_with_directions, chutes_without_directions
    - Zbuduj listę unassigned_chutes (te bez kierunków — puste/null stackingFilters)
    - Obsłuż opcjonalny `site_code` override
    - Zwróć JSON z podsumowaniem
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.2, 5.3, 7.5_

- [ ] 8. Checkpoint — weryfikacja trzech narzędzi MCP
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Rejestracja narzędzi MCP i wiring
  - [x] 9.1 Implementacja `@app.list_tools()` z definicjami 3 narzędzi
    - `stem_get_sortation_rules` — z parametrami: `site_code`, `chute`, `search`
    - `stem_get_equipment` — z parametrami: `site_code`, `equipment_type`, `search`
    - `stem_summary` — z parametrem: `site_code`
    - Każde narzędzie z opisem i `inputSchema`
    - _Requirements: 2.1, 3.1, 4.1, 7.4_

  - [x] 9.2 Implementacja `@app.call_tool()` z routingiem do handlerów
    - Dispatch na podstawie `name` do `_handle_sortation_rules`, `_handle_equipment`, `_handle_summary`
    - Rzuć `ValueError` dla nieznanego narzędzia
    - _Requirements: 7.4_

  - [x] 9.3 Implementacja funkcji `async main()` i bloku `if __name__ == "__main__"`
    - `mcp.server.stdio.stdio_server()` + `app.run()` + `asyncio.run(main())`
    - _Requirements: 7.2, 7.6_

  - [ ]* 9.4 Napisz property test dla site code resolution
    - **Property 9: Site code resolution**
    - **Validates: Requirements 5.1, 5.2, 5.3**

  - [ ]* 9.5 Napisz property test dla formatu output narzędzi
    - **Property 10: Tool output format**
    - **Validates: Requirements 7.5**

- [ ] 10. Testy jednostkowe
  - [ ]* 10.1 Napisz unit testy w `mcp-bridges/stem/tests/test_unit.py`
    - Testy `_get_cookies()`: env var override, auto-fetch mock, fallback
    - Testy `_fetch_csrf_token()`: success, HTTP error, SSO redirect detection
    - Testy `_graphql_query()`: correct headers, GraphQL errors, HTTP 5xx
    - Testy `_normalize_reservations()`: empty list, missing fields, null stackingFilters
    - Testy handlerów: end-to-end z mocked HTTP, filtry, error handling
    - Testy rejestracji narzędzi: 3 narzędzia zarejestrowane, poprawne nazwy i schematy
    - _Requirements: 1.1–1.6, 2.1–2.7, 3.1–3.6, 4.1–4.4, 5.1–5.4, 6.1–6.5, 7.1–7.7_

- [ ] 11. Finalny checkpoint — pełna weryfikacja
  - Ensure all tests pass, ask the user if questions arise.

## Uwagi

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie odwołuje się do konkretnych wymagań z requirements.md
- Checkpointy zapewniają inkrementalną walidację
- Property tests walidują uniwersalne właściwości poprawności (Hypothesis)
- Unit tests walidują konkretne przykłady i edge cases (pytest)
- Zależności: `pip install mcp httpx browser-cookie3 hypothesis pytest`
