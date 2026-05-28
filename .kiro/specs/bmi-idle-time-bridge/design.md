# Dokument Projektowy — BMI Idle Time MCP Bridge

## Przegląd

BMI Idle Time MCP Bridge to serwer MCP łączący Kiro z aplikacją BMI (bmi.amazon.com) — wewnętrznym narzędziem Amazon do monitorowania metryk idle time w FC. Bridge umożliwia pobieranie danych dashboardów, odkrywanie endpointów API, logowanie sesji i surowy dostęp do dowolnych ścieżek BMI.

Bridge jest wzorowany na istniejącym `mcp_bridge_rainbow.py` — wykorzystuje ten sam wzorzec: auto-cookie z Firefox (browser-cookie3), filtrowanie essential cookies z domain scoring, detekcję wygaśnięcia SSO, cookie refresher w tle (Playwright), oraz transport MCP stdio.

### Kluczowe decyzje projektowe

1. **Jeden plik bridge'a** — cała logika w `mcp-bridges/bmi/mcp_bridge_bmi.py`, zgodnie z konwencją workspace
2. **Reużycie shared/cookie_refresher.py** — bez duplikacji logiki odświeżania sesji
3. **httpx async** — spójność z pozostałymi bridge'ami (async client, verify=False dla wewnętrznych certyfikatów)
4. **Elastyczne idle/metric types** — znane typy jako enum w schemacie MCP, ale akceptacja dowolnych stringów od użytkownika
5. **BeautifulSoup do discovery** — skanowanie HTML + regex na wzorce API, identycznie jak w Rainbow

## Architektura

```mermaid
graph TD
    subgraph Kiro IDE
        K[Kiro MCP Client]
    end

    subgraph "mcp-bridges/bmi/"
        B[mcp_bridge_bmi.py]
        CM[Cookie Manager]
        AH[Auth Checker]
        HH[HTTP Helpers]
        T[MCP Tools]
    end

    subgraph "mcp-bridges/shared/"
        CR[cookie_refresher.py]
    end

    subgraph External
        FF[Firefox cookies DB]
        BMI[bmi.amazon.com]
        SSO[Sentry SSO / Midway]
    end

    K <-->|stdio JSON-RPC| B
    B --> CM
    B --> AH
    B --> HH
    B --> T
    B --> CR
    CM -->|browser-cookie3| FF
    CR -->|Playwright headless| BMI
    HH -->|httpx async| BMI
    BMI -->|JWT auth| SSO
```

### Przepływ danych

1. Kiro wysyła żądanie MCP (np. `bmi-dashboard`) przez stdio
2. Bridge buduje nagłówki HTTP z auto-cookie (Firefox) lub ręcznym cookie z env
3. httpx wysyła request do `bmi.amazon.com` z pełnymi nagłówkami
4. `_check_auth()` weryfikuje czy odpowiedź nie jest przekierowaniem SSO
5. Dane JSON/HTML wracają do Kiro jako `TextContent`
6. W tle `CookieRefresher` co N minut odwiedza BMI headless Firefoxem, utrzymując sesję

## Komponenty i interfejsy

### 1. Konfiguracja (`CONFIGURATION`)

```python
BASE_URL = os.getenv("BMI_BASE_URL", "https://bmi.amazon.com")
REQUEST_TIMEOUT = int(os.getenv("BMI_TIMEOUT", "30"))
app = Server("bmi-bridge")
```

Zmienne środowiskowe:
- `BMI_BASE_URL` — bazowy URL (domyślnie `https://bmi.amazon.com`)
- `BMI_COOKIE` — `"auto"` (domyślnie) lub ręczny cookie string
- `BMI_TIMEOUT` — timeout requestów w sekundach (domyślnie 30)

### 2. Cookie Manager

```python
ESSENTIAL_COOKIE_NAMES = {
    "JSESSIONID", "amzn_sso_token", "amzn_sso_rfp",
    "WFC_ANALYTICS", "WFC_INSTANCE", "WFC_USER",
}

DOMAIN_SCORES = {
    "bmi.amazon.com": 3,
    ".amazon.com": 2,
}
```

Funkcje:
- `_domain_score(domain: str) -> int` — scoring domeny dla priorytetyzacji cookies
- `_get_cookies_from_browser() -> str` — ekstrakcja essential cookies z Firefox via browser-cookie3
- `_get_cookies() -> str` — dispatcher: env cookie lub auto z przeglądarki
- `_build_headers(accept: str) -> dict` — budowanie pełnych nagłówków HTTP z cookie

Logika domain scoring: gdy istnieją dwa cookies o tej samej nazwie (np. `JSESSIONID` z `bmi.amazon.com` i `.amazon.com`), wybierany jest ten z wyższym score — bardziej specyficzna domena wygrywa.

### 3. Auth Checker

```python
def _check_auth(response: httpx.Response) -> None:
    """Raise PermissionError if SSO session expired."""
```

Sprawdza:
- HTTP 401 → sesja wygasła
- URL zawiera `"SSO/redirect"` lub `"sso/login"` → przekierowanie do logowania
- Wywoływana na KAŻDEJ odpowiedzi przed przetworzeniem body

### 4. HTTP Helpers

```python
async def _api_get(path: str) -> Any:
    """GET JSON from BMI API."""

async def _fetch_html(path: str) -> BeautifulSoup:
    """Fetch HTML page for endpoint discovery."""
```

Obie funkcje:
- Budują pełny URL z `BASE_URL + path`
- Używają `httpx.AsyncClient(verify=False, follow_redirects=True)`
- Wywołują `_check_auth()` na odpowiedzi
- `_api_get` zwraca JSON lub `{"text": ..., "status": ...}` dla nie-JSON
- `_fetch_html` zwraca sparsowany `BeautifulSoup`

### 5. MCP Tools

| Tool | Opis | Wymagane parametry |
|------|------|--------------------|
| `bmi-dashboard` | Pobierz dane dashboardu dla idle type + metric type | `idle_type`, `metric_type` |
| `bmi-all-idle-types` | Pobierz dane dla wszystkich znanych idle types | `metric_type` |
| `bmi-discover` | Skanuj stronę BMI i znajdź endpointy API | — |
| `bmi-session-log` | Zaloguj sesję w BMI (`/logging/session`) | — |
| `bmi-raw` | Pobierz dowolny endpoint BMI | `path` |

### 6. Znane typy idle i metryk

```python
KNOWN_IDLE_TYPES = [
    "UNKNOWN_IDLE",
    "SCHEDULED_BREAK",
    "UNSCHEDULED_BREAK",
    "SYSTEM_IDLE",
    "TRAINING",
    "MEETING",
]

KNOWN_METRIC_TYPES = [
    "MEAN_DURATION",
    "TOTAL_DURATION",
    "COUNT",
    "PERCENTAGE",
]
```

Listy te służą jako `enum` w schemacie MCP (podpowiedzi dla Kiro), ale bridge akceptuje dowolne stringi — BMI może mieć więcej typów niż tu wymienione.

### 7. Cookie Refresher Integration

```python
async def main():
    # Import shared cookie refresher
    from cookie_refresher import CookieRefresher
    refresher = CookieRefresher(
        urls=[f"{BASE_URL}/"],
        interval_minutes=10,
        log_prefix="[bmi-refresh]",
    )
    await refresher.start()
    # ... run MCP server ...
    await refresher.stop()
```

### 8. Konfiguracja mcp.json

```json
{
  "bmi": {
    "command": "C:\\Users\\lddzieci\\AppData\\Local\\Programs\\Python\\Python312\\python.exe",
    "args": ["mcp-bridges/bmi/mcp_bridge_bmi.py"],
    "env": {
      "BMI_BASE_URL": "https://bmi.amazon.com",
      "BMI_COOKIE": "auto",
      "PYTHONDONTWRITEBYTECODE": "1"
    },
    "disabled": false,
    "autoApprove": []
  }
}
```

## Modele danych

### Dashboard Response

```python
# Odpowiedź z bmi-dashboard
{
    "idle_type": "UNKNOWN_IDLE",
    "metric_type": "MEAN_DURATION",
    "data": { ... }  # JSON z BMI API
}
```

### All Idle Types Response

```python
# Odpowiedź z bmi-all-idle-types
{
    "metric_type": "MEAN_DURATION",
    "results": {
        "UNKNOWN_IDLE": { ... },       # dane lub {"error": "..."}
        "SCHEDULED_BREAK": { ... },
        ...
    }
}
```

### Discover Response

```python
{
    "discovered_endpoints": ["/dashboard/...", "/logging/...", ...],
    "js_bundles": ["https://bmi.amazon.com/static/app.js", ...],
    "total_found": 12
}
```

### Session Log Response

```python
{
    "status": 200,
    "body": { ... }  # lub tekst odpowiedzi
}
```

### Raw Response

```python
# Dla JSON content-type:
{ ... }  # sparsowany JSON

# Dla nie-JSON:
{
    "text": "...",  # pierwsze 5000 znaków
    "status": 200
}
```

### Error Response (wspólny wzorzec)

```python
# PermissionError (SSO)
"AUTH ERROR: Sesja SSO wygasła. Odśwież BMI w przeglądarce i spróbuj ponownie."

# ConnectError
"Connection failed — sprawdź VPN."

# HTTPStatusError
"HTTP {status_code}: {response_text[:500]}"

# Inne wyjątki
"Error: {ExceptionType}: {message}"
```


## Właściwości poprawności (Correctness Properties)

*Właściwość (property) to cecha lub zachowanie, które powinno być prawdziwe we wszystkich poprawnych wykonaniach systemu — formalny opis tego, co system powinien robić. Właściwości stanowią pomost między specyfikacjami czytelnymi dla człowieka a gwarancjami poprawności weryfikowalnymi maszynowo.*

### Property 1: Essential cookie filtering

*For any* cookie jar containing cookies with arbitrary names and values, the `_get_cookies_from_browser()` function should return only cookies whose names are in the `ESSENTIAL_COOKIE_NAMES` set (JSESSIONID, amzn_sso_token, amzn_sso_rfp, WFC_ANALYTICS, WFC_INSTANCE, WFC_USER).

**Validates: Requirements 1.1**

### Property 2: Domain scoring preference

*For any* set of cookies where two or more cookies share the same name but have different domains, the cookie manager should select the cookie from the domain with the highest score (bmi.amazon.com=3 > .amazon.com=2 > other=0).

**Validates: Requirements 1.4**

### Property 3: Dashboard URL construction accepts any idle/metric type

*For any* pair of non-empty strings (idle_type, metric_type), the dashboard tool should construct a URL matching the pattern `{BASE_URL}/dashboard/{idle_type}/{metric_type}` — the bridge should never reject a type string.

**Validates: Requirements 2.1, 2.2, 2.3**

### Property 4: Dashboard response structure

*For any* successful dashboard request with idle_type and metric_type, the returned JSON should contain exactly the keys `idle_type`, `metric_type`, and `data`, where `idle_type` and `metric_type` match the input values.

**Validates: Requirements 2.4**

### Property 5: All idle types coverage

*For any* metric_type string, the `bmi-all-idle-types` tool should return a result object with a key for every idle type in `KNOWN_IDLE_TYPES` — no known type should be missing from the result.

**Validates: Requirements 3.1, 3.3**

### Property 6: Partial failure resilience

*For any* subset of idle types that fail during `bmi-all-idle-types`, the result should still contain entries for all known idle types — successful ones with data, failed ones with an `"error"` key — and the total number of keys should equal `len(KNOWN_IDLE_TYPES)`.

**Validates: Requirements 3.2**

### Property 7: Discovery extracts API URLs and JS bundle URLs from HTML

*For any* HTML document containing `<a href="...">` links with `/dashboard/`, `/logging/`, or `/api/` paths, and `<script src="...">` tags, the discovery function should extract all matching API paths and all script src URLs.

**Validates: Requirements 4.2, 4.3**

### Property 8: Discovery response invariant

*For any* discovery result, the `total_found` field should equal the length of the `discovered_endpoints` list, and the `discovered_endpoints` list should be sorted in ascending order.

**Validates: Requirements 4.4**

### Property 9: Raw response content-type routing

*For any* HTTP response, if the content-type contains `"json"` then the raw tool should return parsed JSON; otherwise it should return a dict with `"text"` (max 5000 characters) and `"status"` keys, where `len(text) <= 5000`.

**Validates: Requirements 6.2, 6.3**

### Property 10: Auth detection on 401 or SSO redirect URL

*For any* HTTP response with status 401, or with a URL containing `"SSO/redirect"` or `"sso/login"`, the `_check_auth()` function should raise a `PermissionError`.

**Validates: Requirements 7.1, 7.2**

### Property 11: Exception format — type name and message, no traceback

*For any* exception raised during a tool call, the error response text should contain the exception type name and message, but should not contain the word `"Traceback"` or stack frame references.

**Validates: Requirements 9.2**

## Obsługa błędów

### Wzorzec centralny

Wszystkie narzędzia MCP są owinięte w blok `try/except` w `call_tool()` — identycznie jak w Rainbow bridge:

```python
@app.call_tool()
async def call_tool(name: str, arguments: dict):
    try:
        # dispatch to handler
    except PermissionError as e:
        return [TextContent(type="text", text=f"AUTH ERROR: {e}")]
    except httpx.ConnectError:
        return [TextContent(type="text", text="Connection failed — sprawdź VPN.")]
    except httpx.HTTPStatusError as e:
        return [TextContent(type="text", text=f"HTTP {e.response.status_code}: {e.response.text[:500]}")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {type(e).__name__}: {e}")]
```

### Hierarchia błędów

| Typ wyjątku | Komunikat | Akcja użytkownika |
|---|---|---|
| `PermissionError` | AUTH ERROR: Sesja SSO wygasła... | Odśwież BMI w przeglądarce |
| `httpx.ConnectError` | Connection failed — sprawdź VPN | Sprawdź połączenie VPN |
| `httpx.HTTPStatusError` | HTTP {code}: {body[:500]} | Zależy od kodu HTTP |
| `Exception` (inne) | Error: {Type}: {message} | Zgłoś problem |

### Logowanie

- Wszystkie błędy logowane na `stderr` via `_log()` — stdout zarezerwowany dla transportu MCP
- Cookie extraction failures logowane z opisem (`browser-cookie3 failed: {e}`)
- Cookie refresher failures logowane z prefixem `[bmi-refresh]`

### Resilience w bmi-all-idle-types

Przy pobieraniu danych dla wielu idle types, pojedynczy błąd nie przerywa całej operacji:

```python
for idle_type in KNOWN_IDLE_TYPES:
    try:
        data = await _api_get(f"dashboard/{idle_type}/{metric_type}")
        results[idle_type] = data
    except Exception as e:
        results[idle_type] = {"error": str(e)}
```

## Strategia testowania

### Podejście dualne

Testy dzielą się na dwa komplementarne typy:

1. **Testy jednostkowe (unit tests)** — konkretne przykłady, edge case'y, integracja
2. **Testy właściwości (property-based tests)** — uniwersalne właściwości na losowych danych

### Biblioteka PBT

**Hypothesis** (Python) — standardowa biblioteka property-based testing dla Pythona.

Konfiguracja: minimum 100 iteracji per test (`@settings(max_examples=100)`).

### Testy właściwości (property-based)

Każdy test właściwości:
- Referencja do property z design doc w komentarzu
- Format tagu: `# Feature: bmi-idle-time-bridge, Property {N}: {title}`
- Minimum 100 iteracji
- Jedna właściwość = jeden test

Przykładowe testy:

```python
from hypothesis import given, strategies as st, settings

# Feature: bmi-idle-time-bridge, Property 1: Essential cookie filtering
@settings(max_examples=100)
@given(cookie_names=st.lists(st.text(min_size=1, max_size=30), min_size=0, max_size=20))
def test_essential_cookie_filtering(cookie_names):
    """Only essential cookies should pass through the filter."""
    ...

# Feature: bmi-idle-time-bridge, Property 2: Domain scoring preference
@settings(max_examples=100)
@given(domain=st.sampled_from(["bmi.amazon.com", ".amazon.com", "other.com", ""]))
def test_domain_scoring(domain):
    """Higher-specificity domains should always win."""
    ...
```

### Testy jednostkowe

Testy jednostkowe pokrywają:
- Konkretne przykłady (1.2, 1.3, 1.5, 4.1, 5.1, 5.2, 8.1, 8.2, 8.3)
- Edge case'y (1.6, 2.5, 5.3, 6.4, 9.1)
- Integracja cookie refresher (start/stop lifecycle)

Przykłady:
- `test_env_cookie_override()` — BMI_COOKIE="manual_value" → użyj wartości z env
- `test_env_cookie_auto()` — BMI_COOKIE="auto" → wywołaj browser extraction
- `test_connect_error_message()` — ConnectError → komunikat o VPN
- `test_default_base_url()` — domyślny URL to https://bmi.amazon.com

### Struktura plików testowych

```
mcp-bridges/bmi/
├── mcp_bridge_bmi.py          # główny bridge
├── test_bmi_properties.py     # testy właściwości (Hypothesis)
├── test_bmi_unit.py           # testy jednostkowe (pytest)
└── _test_bmi_discover.py      # istniejący skrypt manualny
```

### Uruchomienie testów

```bash
# Wszystkie testy
pytest mcp-bridges/bmi/ -v

# Tylko testy właściwości
pytest mcp-bridges/bmi/test_bmi_properties.py -v

# Tylko testy jednostkowe
pytest mcp-bridges/bmi/test_bmi_unit.py -v
```
