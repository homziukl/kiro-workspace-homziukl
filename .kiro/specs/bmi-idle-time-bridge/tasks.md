# Plan Implementacji: BMI Idle Time MCP Bridge

## Przegląd

Implementacja serwera MCP łączącego Kiro z BMI (bmi.amazon.com) — wzorowanego na istniejącym `mcp_bridge_rainbow.py`. Jeden plik bridge'a (`mcp-bridges/bmi/mcp_bridge_bmi.py`) z cookie managerem, auth checkerem, HTTP helpers i 5 narzędziami MCP. Testy w Hypothesis (PBT) i pytest (unit).

## Zadania

- [x] 1. Utworzenie pliku bridge'a z konfiguracją i cookie managerem
  - [x] 1.1 Utworzenie `mcp-bridges/bmi/mcp_bridge_bmi.py` z docstringiem, importami, konfiguracją (`BASE_URL`, `REQUEST_TIMEOUT`, `app = Server("bmi-bridge")`), stałymi `ESSENTIAL_COOKIE_NAMES` i `DOMAIN_SCORES`, oraz funkcjami cookie managera (`_domain_score`, `_get_cookies_from_browser`, `_get_cookies`, `_build_headers`)
    - Wzoruj się dokładnie na `mcp_bridge_rainbow.py` — ten sam wzorzec, te same konwencje
    - `ESSENTIAL_COOKIE_NAMES`: JSESSIONID, amzn_sso_token, amzn_sso_rfp, WFC_ANALYTICS, WFC_INSTANCE, WFC_USER
    - `DOMAIN_SCORES`: bmi.amazon.com=3, .amazon.com=2
    - `_build_headers` z Referer ustawionym na `{BASE_URL}/`
    - _Wymagania: 1.1, 1.2, 1.3, 1.4_

  - [x] 1.2 Implementacja `_check_auth()` i HTTP helpers (`_api_get`, `_fetch_html`)
    - `_check_auth`: sprawdza HTTP 401, `SSO/redirect`, `sso/login` w URL → `PermissionError`
    - `_api_get`: GET JSON z BMI, zwraca JSON lub `{"text": ..., "status": ...}` dla nie-JSON
    - `_fetch_html`: GET HTML, zwraca `BeautifulSoup`
    - Obie funkcje: `httpx.AsyncClient(verify=False, follow_redirects=True, max_redirects=10)`
    - _Wymagania: 7.1, 7.2, 7.3, 6.1, 6.2, 6.3_

  - [ ]* 1.3 Napisanie testu właściwości dla filtrowania essential cookies
    - **Property 1: Essential cookie filtering**
    - **Waliduje: Wymaganie 1.1**

  - [ ]* 1.4 Napisanie testu właściwości dla domain scoring
    - **Property 2: Domain scoring preference**
    - **Waliduje: Wymaganie 1.4**

  - [ ]* 1.5 Napisanie testu właściwości dla detekcji auth/SSO
    - **Property 10: Auth detection on 401 or SSO redirect URL**
    - **Waliduje: Wymagania 7.1, 7.2**

- [x] 2. Checkpoint — Sprawdź czy cookie manager i auth checker działają
  - Upewnij się że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 3. Implementacja narzędzi MCP (bmi-dashboard, bmi-all-idle-types)
  - [x] 3.1 Dodanie stałych `KNOWN_IDLE_TYPES` i `KNOWN_METRIC_TYPES`, implementacja `list_tools()` z definicjami 5 narzędzi MCP (bmi-dashboard, bmi-all-idle-types, bmi-discover, bmi-session-log, bmi-raw) oraz `call_tool()` z centralnym try/except
    - Schematy inputów z `enum` dla znanych typów, ale akceptacja dowolnych stringów
    - Centralny error handler: PermissionError, ConnectError, HTTPStatusError, Exception
    - _Wymagania: 2.1, 2.2, 2.3, 3.1, 4.1, 5.1, 6.1, 9.1, 9.2_

  - [x] 3.2 Implementacja handlerów `_handle_dashboard` i `_handle_all_idle_types`
    - `_handle_dashboard`: GET `/dashboard/{idle_type}/{metric_type}`, zwraca `{"idle_type": ..., "metric_type": ..., "data": ...}`
    - `_handle_all_idle_types`: iteracja po `KNOWN_IDLE_TYPES`, partial failure resilience (try/except per typ)
    - _Wymagania: 2.1, 2.4, 2.5, 3.1, 3.2, 3.3_

  - [ ]* 3.3 Napisanie testu właściwości dla konstrukcji URL dashboardu
    - **Property 3: Dashboard URL construction accepts any idle/metric type**
    - **Waliduje: Wymagania 2.1, 2.2, 2.3**

  - [ ]* 3.4 Napisanie testu właściwości dla struktury odpowiedzi dashboardu
    - **Property 4: Dashboard response structure**
    - **Waliduje: Wymaganie 2.4**

  - [ ]* 3.5 Napisanie testu właściwości dla pokrycia wszystkich idle types
    - **Property 5: All idle types coverage**
    - **Waliduje: Wymagania 3.1, 3.3**

  - [ ]* 3.6 Napisanie testu właściwości dla partial failure resilience
    - **Property 6: Partial failure resilience**
    - **Waliduje: Wymaganie 3.2**

- [x] 4. Implementacja narzędzi MCP (discover, session-log, raw)
  - [x] 4.1 Implementacja `_handle_discover` — skanowanie HTML + regex na wzorce API
    - Ekstrakcja URL-i z `<a href>`, fetch/axios calls, `<script src>`
    - Zwraca posortowaną listę endpointów, JS bundles, total_found
    - _Wymagania: 4.1, 4.2, 4.3, 4.4_

  - [x] 4.2 Implementacja `_handle_session_log` i `_handle_raw`
    - `_handle_session_log`: GET `/logging/session`, zwraca `{"status": ..., "body": ...}`
    - `_handle_raw`: GET dowolna ścieżka, routing JSON vs nie-JSON (text[:5000])
    - _Wymagania: 5.1, 5.2, 5.3, 6.1, 6.2, 6.3, 6.4_

  - [ ]* 4.3 Napisanie testu właściwości dla discovery (ekstrakcja URL-i z HTML)
    - **Property 7: Discovery extracts API URLs and JS bundle URLs from HTML**
    - **Waliduje: Wymagania 4.2, 4.3**

  - [ ]* 4.4 Napisanie testu właściwości dla invariantu discovery response
    - **Property 8: Discovery response invariant**
    - **Waliduje: Wymaganie 4.4**

  - [ ]* 4.5 Napisanie testu właściwości dla routingu content-type w raw
    - **Property 9: Raw response content-type routing**
    - **Waliduje: Wymagania 6.2, 6.3**

- [x] 5. Checkpoint — Sprawdź czy wszystkie narzędzia MCP działają
  - Upewnij się że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 6. Entry point, cookie refresher i konfiguracja mcp.json
  - [x] 6.1 Implementacja `main()` z integracją cookie refresher i entry point `if __name__ == "__main__"`
    - Import `CookieRefresher` z `shared/cookie_refresher.py`
    - `urls=[f"{BASE_URL}/"]`, `interval_minutes=10`, `log_prefix="[bmi-refresh]"`
    - `mcp.server.stdio.stdio_server()` jako transport
    - Graceful shutdown: `refresher.stop()` w `finally`
    - _Wymagania: 1.5_

  - [x] 6.2 Dodanie wpisu `"bmi"` do `.kiro/settings/mcp.json`
    - Command: ścieżka do Pythona, args: `mcp-bridges/bmi/mcp_bridge_bmi.py`
    - Env: `BMI_BASE_URL`, `BMI_COOKIE=auto`, `PYTHONDONTWRITEBYTECODE=1`
    - _Wymagania: 8.1, 8.2, 8.3_

  - [ ]* 6.3 Napisanie testu właściwości dla formatu wyjątków
    - **Property 11: Exception format — type name and message, no traceback**
    - **Waliduje: Wymaganie 9.2**

  - [ ]* 6.4 Napisanie testów jednostkowych (pytest) w `mcp-bridges/bmi/test_bmi_unit.py`
    - Testy: `test_env_cookie_override`, `test_env_cookie_auto`, `test_default_base_url`, `test_connect_error_message`, `test_session_log_endpoint`, `test_discover_endpoint`
    - Edge case'y: puste cookie jar, brak Firefox, timeout
    - _Wymagania: 1.2, 1.3, 1.6, 8.1, 8.2, 8.3, 9.1_

- [x] 7. Checkpoint końcowy — Pełna walidacja
  - Upewnij się że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

## Uwagi

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie referencuje konkretne wymagania dla traceability
- Checkpointy zapewniają inkrementalną walidację
- Testy właściwości walidują uniwersalne właściwości poprawności (Hypothesis, min. 100 iteracji)
- Testy jednostkowe walidują konkretne przykłady i edge case'y (pytest)
- Język implementacji: Python (zgodnie z designem i wzorcem Rainbow bridge)
