# Design Document — STEM MCP Bridge

## Overview

STEM MCP Bridge to moduł MCP łączący Kiro z platformą Amazon STEM (System for Tracking Equipment and Maintenance) w celu odpytywania danych o regułach sortowania (Reservations) i sprzęcie (Equipment) dla danego site'u.

Bridge komunikuje się z STEM przez **GraphQL API** (`https://stem-eu.corp.amazon.com/graphql`), a nie przez scraping HTML. Autoryzacja wymaga dwóch elementów: cookies SSO z Firefoksa + token CSRF pobierany z dedykowanego endpointu.

Moduł jest implementowany jako pojedynczy plik Python (`mcp_bridge_stem.py`) w katalogu `mcp-bridges/stem/`, zgodnie z wzorcem istniejących bridge'ów (Dockmaster, SSP, Vista). Udostępnia 3 narzędzia MCP: `stem_get_sortation_rules`, `stem_get_equipment`, `stem_summary`.

### Kluczowe decyzje projektowe

1. **GraphQL zamiast HTML scraping** — STEM to aplikacja React/SPA, dane dostępne wyłącznie przez GraphQL API. Nie potrzebujemy `beautifulsoup4`.
2. **CSRF token jako osobny krok** — przed każdym zapytaniem GraphQL pobieramy token z `/csrfToken` i dołączamy go w headerze `anti-csrftoken-a2z`.
3. **Jeden plik, zero zależności ponad standard** — `mcp`, `httpx`, `browser_cookie3` — identyczny zestaw jak Dockmaster.
4. **Normalizacja do płaskich struktur** — zagnieżdżone odpowiedzi GraphQL (resources, stackingFilters, reservationProperties) spłaszczamy do czytelnych obiektów JSON.

## Architecture

### Diagram przepływu danych

```mermaid
sequenceDiagram
    participant Kiro as Kiro (MCP Client)
    participant Bridge as STEM Bridge (stdio)
    participant CSRF as STEM /csrfToken
    participant GQL as STEM /graphql

    Kiro->>Bridge: call_tool("stem_get_sortation_rules", {})
    Bridge->>Bridge: _get_cookies() (browser_cookie3 / env)
    Bridge->>CSRF: GET /csrfToken (+ SSO cookies)
    CSRF-->>Bridge: CSRF token string
    Bridge->>GQL: POST /graphql (Reservations query, CSRF header)
    GQL-->>Bridge: JSON { data: { reservations: [...] } }
    Bridge->>Bridge: _normalize_reservations()
    Bridge-->>Kiro: TextContent(JSON)
```

### Diagram komponentów

```mermaid
graph TD
    A[MCP Server - app] --> B[list_tools / call_tool]
    B --> C[_handle_sortation_rules]
    B --> D[_handle_equipment]
    B --> E[_handle_summary]
    C --> F[_graphql_query]
    D --> F
    E --> F
    F --> G[_fetch_csrf_token]
    F --> H[_get_cookies]
    G --> I[httpx GET /csrfToken]
    H --> J[browser_cookie3.firefox]
    H --> K[env STEM_COOKIE]
```

### Warstwy aplikacji

1. **Transport** — MCP stdio (Server + stdio_server)
2. **Tool dispatch** — `list_tools()` / `call_tool()` — routing do handlerów
3. **Handlery** — `_handle_sortation_rules`, `_handle_equipment`, `_handle_summary` — logika biznesowa, filtrowanie, agregacja
4. **GraphQL client** — `_graphql_query()` — wykonanie zapytania z CSRF + cookies
5. **Auth** — `_get_cookies()`, `_fetch_csrf_token()` — zarządzanie sesją

## Components and Interfaces

### 1. Konfiguracja (stałe globalne)

```python
STEM_BASE_URL = os.getenv("STEM_BASE_URL", "https://stem-eu.corp.amazon.com")
SITE_CODE = os.getenv("STEM_SITE_CODE", "KTW3")
REQUEST_TIMEOUT = int(os.getenv("STEM_TIMEOUT", "45"))
LOG_PREFIX = "[stem-bridge]"
```

### 2. Auth helpers

#### `_get_cookies() -> str`
Pobiera cookies SSO. Jeśli `STEM_COOKIE` env var jest ustawiony (i != "auto"), używa go. W przeciwnym razie pobiera cookies z Firefoksa przez `browser_cookie3.firefox(domain_name="amazon.com")`.

#### `_fetch_csrf_token(cookies: str) -> str`
Wykonuje `GET {STEM_BASE_URL}/csrfToken` z cookies SSO. Zwraca token jako string. Rzuca wyjątek jeśli request się nie powiedzie.

### 3. GraphQL client

#### `_graphql_query(query: str, variables: dict, cookies: str, csrf_token: str) -> dict`
Wykonuje `POST {STEM_BASE_URL}/graphql` z:
- Body: `{"query": query, "variables": variables}`
- Headers: `anti-csrftoken-a2z: {csrf_token}`, `Content-Type: application/json`, `Accept: */*`, `Cookie: {cookies}`
- `verify=False`, timeout z konfiguracji

Zwraca sparsowany JSON response. Sprawdza obecność `errors` w odpowiedzi.

### 4. Normalizacja danych

#### `_normalize_reservations(raw_reservations: list[dict]) -> list[dict]`
Przekształca surowe rezerwacje GraphQL na płaskie struktury:
- `chute` ← `resources[0].label` (lub `""` jeśli brak)
- `resource_id` ← `resources[0].resourceId`
- `resource_type` ← `resources[0].resourceType`
- `direction` ← `stackingFilters[0]` (lub `""` jeśli brak/pusta lista)
- `all_directions` ← `stackingFilters` (pełna lista)
- `reservation_id` ← `reservationId`
- `start_time` ← `startTime` (epoch ms → ISO string)
- `end_time` ← `endTime` (epoch ms → ISO string)
- `last_update` ← `lastUpdateTime` (epoch ms → ISO string lub null)
- `user_login` ← `userLogin`
- `properties` ← `reservationProperties` (lista {key, value} → dict)

#### `_normalize_equipment(raw_equipment: list[dict]) -> list[dict]`
Przekształca surowe dane o sprzęcie na płaskie struktury (format zależny od odkrytego schematu GraphQL).

### 5. Tool handlery

#### `_handle_sortation_rules(args: dict) -> list[TextContent]`
1. Pobiera cookies i CSRF token
2. Wykonuje GraphQL query `Reservations` z `nodeId = site_code`
3. Normalizuje rezerwacje
4. Filtruje po `chute` (substring, case-insensitive) jeśli podany
5. Filtruje po `search` (substring w dowolnym polu, case-insensitive) jeśli podany
6. Oblicza statystyki: total, with_directions, without_directions
7. Zwraca JSON z listą i statystykami

#### `_handle_equipment(args: dict) -> list[TextContent]`
1. Pobiera cookies i CSRF token
2. Wykonuje GraphQL query dla equipment z `nodeId = site_code`
3. Normalizuje dane
4. Filtruje po `equipment_type` i `search` jeśli podane
5. Zwraca JSON z listą i total count

#### `_handle_summary(args: dict) -> list[TextContent]`
1. Pobiera rezerwacje (reużywa logikę z sortation rules)
2. Oblicza: total reservations, chutes with directions, chutes without directions
3. Buduje listę unassigned chutes (te bez kierunków)
4. Zwraca JSON z podsumowaniem

### 6. MCP Tool definitions

```python
Tool(
    name="stem_get_sortation_rules",
    description="Fetch sortation rules (reservations) from STEM. Shows chute-to-direction mappings.",
    inputSchema={
        "type": "object",
        "properties": {
            "site_code": {"type": "string", "description": "Site code override (default from env)"},
            "chute": {"type": "string", "description": "Filter by chute label (substring match)"},
            "search": {"type": "string", "description": "Search across all fields (substring match)"},
        },
    },
)

Tool(
    name="stem_get_equipment",
    description="Fetch equipment list from STEM for a site.",
    inputSchema={
        "type": "object",
        "properties": {
            "site_code": {"type": "string", "description": "Site code override"},
            "equipment_type": {"type": "string", "description": "Filter by equipment type"},
            "search": {"type": "string", "description": "Search by name or location"},
        },
    },
)

Tool(
    name="stem_summary",
    description="Get STEM sortation summary: total rules, chutes with/without directions, unassigned list.",
    inputSchema={
        "type": "object",
        "properties": {
            "site_code": {"type": "string", "description": "Site code override"},
        },
    },
)
```

## Data Models

### GraphQL Query — Reservations

```graphql
query Reservations($nodeId: String!) {
  reservations(nodeId: $nodeId) {
    reservationId
    stackingFilters
    startTime
    endTime
    lastUpdateTime
    userLogin
    reservationProperties {
      key
      value
    }
    resources {
      resourceId
      label
      resourceType
    }
  }
}
```

### Normalized Reservation (output)

```json
{
  "chute": "CH-01",
  "direction": "WAW1",
  "all_directions": ["WAW1"],
  "resource_id": "uuid-123",
  "resource_type": "STACKING_AREA",
  "reservation_id": "uuid-456",
  "start_time": "2024-01-15T06:00:00",
  "end_time": "2024-01-15T18:00:00",
  "last_update": "2024-01-15T05:30:00",
  "user_login": "jkowalski",
  "properties": {"key1": "value1"}
}
```

### Tool Response — stem_get_sortation_rules

```json
{
  "site": "KTW3",
  "total": 120,
  "with_directions": 95,
  "without_directions": 25,
  "reservations": [
    { "chute": "CH-01", "direction": "WAW1", "..." : "..." }
  ]
}
```

### Tool Response — stem_summary

```json
{
  "site": "KTW3",
  "total_reservations": 120,
  "chutes_with_directions": 95,
  "chutes_without_directions": 25,
  "unassigned_chutes": ["CH-05", "CH-12", "CH-33"]
}
```

### Tool Response — stem_get_equipment

```json
{
  "site": "KTW3",
  "total": 45,
  "equipment": [
    { "name": "Sorter-A1", "type": "SORTER", "location": "Floor 2", "status": "ACTIVE" }
  ]
}
```

### Error Response

```json
{
  "error": true,
  "message": "SSO session expired. Please re-authenticate in Firefox and retry.",
  "error_type": "AUTH_EXPIRED"
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Cookie source resolution

*For any* non-empty, non-"auto" string set as the `STEM_COOKIE` environment variable, the `_get_cookies()` function should return that exact string without calling `browser_cookie3`.

**Validates: Requirements 1.2**

### Property 2: GraphQL request headers include CSRF token

*For any* CSRF token string and any GraphQL query, the constructed HTTP request should include the header `anti-csrftoken-a2z` with the token value, `Content-Type: application/json`, and `Accept: */*`.

**Validates: Requirements 1.4**

### Property 3: Reservation normalization produces required fields

*For any* valid GraphQL reservation object (with `reservationId`, `stackingFilters`, `startTime`, `endTime`, `userLogin`, `resources`), the normalized output should contain all required fields: `chute`, `direction`, `reservation_id`, `start_time`, `end_time`, `user_login`.

**Validates: Requirements 2.3**

### Property 4: Reservation filtering correctness

*For any* list of normalized reservations and any filter string (chute or search), all returned results should satisfy the filter condition: for chute filter — the `chute` field contains the filter substring (case-insensitive); for search filter — at least one field in the reservation contains the search substring (case-insensitive).

**Validates: Requirements 2.4, 2.5**

### Property 5: Direction classification invariant

*For any* list of reservations, the count of chutes with directions plus the count of chutes without directions should equal the total count, where a chute is classified as "without direction" if and only if its `stackingFilters` is empty, null, or contains only empty strings.

**Validates: Requirements 2.6, 4.3**

### Property 6: Equipment normalization produces required fields

*For any* valid equipment object from the GraphQL response, the normalized output should contain at minimum: `name`, `type`, `location`, and `status` fields.

**Validates: Requirements 3.2**

### Property 7: Equipment filtering correctness

*For any* list of normalized equipment items and any filter (equipment_type or search), all returned results should satisfy the filter: for equipment_type — the `type` field matches; for search — the `name` or `location` field contains the search substring (case-insensitive).

**Validates: Requirements 3.3, 3.4**

### Property 8: Equipment count consistency

*For any* filtered equipment list, the `total` field in the response should equal the length of the returned `equipment` array.

**Validates: Requirements 3.5**

### Property 9: Site code resolution

*For any* tool call, if a `site_code` parameter is provided, it should be used as `nodeId` in the GraphQL query; otherwise the default from `STEM_SITE_CODE` env var (or "KTW3" fallback) should be used as `nodeId`.

**Validates: Requirements 5.1, 5.2, 5.3**

### Property 10: Tool output format

*For any* successful tool invocation, the result should be a `TextContent` object whose `text` field is valid JSON that can be parsed without errors.

**Validates: Requirements 7.5**

## Error Handling

### Strategia obsługi błędów

Bridge stosuje warstwową obsługę błędów — każdy poziom przechwytuje i opakowuje błędy w czytelne komunikaty JSON:

### 1. Błędy autentykacji (Auth errors)

| Warunek | Akcja |
|---------|-------|
| HTTP 401/403 z STEM | Zwróć `{"error": true, "message": "SSO session expired...", "error_type": "AUTH_EXPIRED"}` |
| Redirect do Midway/SSO w URL odpowiedzi | Jak wyżej — wykrycie przez sprawdzenie `response.url` |
| CSRF token fetch failure | Zwróć `{"error": true, "message": "CSRF token fetch failed...", "error_type": "CSRF_FAILED"}` |
| browser_cookie3 failure | Zwróć `{"error": true, "message": "Cannot read Firefox cookies...", "error_type": "COOKIE_ERROR"}` |

### 2. Błędy sieciowe (Network errors)

| Warunek | Akcja |
|---------|-------|
| `httpx.ConnectError` | Zwróć komunikat z sugestią sprawdzenia VPN |
| `httpx.TimeoutException` | Zwróć komunikat z informacją o timeout (konfigurowalny przez `STEM_TIMEOUT`) |
| DNS failure | Zwróć komunikat z sugestią sprawdzenia sieci |

### 3. Błędy GraphQL

| Warunek | Akcja |
|---------|-------|
| HTTP 5xx | Zwróć komunikat "STEM experiencing issues, retry later" |
| `errors` w JSON response | Wyciągnij i zwróć messages z tablicy `errors` |
| Brak `data` w response | Zwróć komunikat o nieoczekiwanym formacie odpowiedzi |

### 4. Logowanie

Wszystkie requesty HTTP i ich statusy logowane na `stderr` z prefixem `[stem-bridge]`:
```python
print(f"[stem-bridge] GET {url} -> {response.status_code}", file=sys.stderr)
```

### Wzorzec obsługi w handlerach

```python
async def _handle_sortation_rules(args: dict) -> list[TextContent]:
    try:
        cookies = _get_cookies()
        csrf = await _fetch_csrf_token(cookies)
        data = await _graphql_query(RESERVATIONS_QUERY, {"nodeId": site_code}, cookies, csrf)
        # ... normalize, filter, return
    except httpx.TimeoutException:
        return [TextContent(type="text", text=json.dumps({
            "error": True, "message": "Request timed out...", "error_type": "TIMEOUT"
        }))]
    except httpx.ConnectError:
        return [TextContent(type="text", text=json.dumps({
            "error": True, "message": "Cannot connect to STEM...", "error_type": "NETWORK"
        }))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({
            "error": True, "message": str(e), "error_type": "UNKNOWN"
        }))]
```

## Testing Strategy

### Podejście dualne: unit tests + property-based tests

Bridge wymaga dwóch komplementarnych strategii testowania:

1. **Unit tests** (pytest) — konkretne przykłady, edge cases, integracja
2. **Property-based tests** (Hypothesis) — uniwersalne właściwości na losowych danych

### Biblioteka PBT

**Hypothesis** — standardowa biblioteka property-based testing dla Pythona.

```
pip install hypothesis pytest
```

### Konfiguracja PBT

- Minimum **100 iteracji** na test (Hypothesis default: 100, ustawiamy `@settings(max_examples=200)`)
- Każdy test property oznaczony komentarzem: `# Feature: stem-mcp-bridge, Property N: <opis>`

### Unit tests — zakres

| Obszar | Testy |
|--------|-------|
| `_get_cookies()` | env var override, auto-fetch mock, fallback behavior |
| `_fetch_csrf_token()` | success, HTTP error, SSO redirect detection |
| `_graphql_query()` | correct headers, GraphQL errors in response, HTTP 5xx |
| `_normalize_reservations()` | empty list, missing fields, null stackingFilters |
| `_handle_sortation_rules()` | end-to-end with mocked HTTP, chute filter, search filter |
| `_handle_equipment()` | end-to-end with mocked HTTP, type filter |
| `_handle_summary()` | aggregation correctness, unassigned chutes list |
| Tool registration | all 3 tools registered, correct names and schemas |
| Error handling | 401/403, timeout, connection error, CSRF failure |

### Property-based tests — mapowanie

| Property | Test |
|----------|------|
| Property 1: Cookie source resolution | `# Feature: stem-mcp-bridge, Property 1: Cookie source resolution` — generuj losowe stringi cookie, ustaw env var, sprawdź że _get_cookies() zwraca ten string |
| Property 2: GraphQL request headers | `# Feature: stem-mcp-bridge, Property 2: GraphQL request headers include CSRF token` — generuj losowe tokeny CSRF, sprawdź że request zawiera wymagane headery |
| Property 3: Reservation normalization | `# Feature: stem-mcp-bridge, Property 3: Reservation normalization produces required fields` — generuj losowe obiekty rezerwacji, sprawdź że output ma wszystkie wymagane pola |
| Property 4: Reservation filtering | `# Feature: stem-mcp-bridge, Property 4: Reservation filtering correctness` — generuj losowe listy rezerwacji i filtry, sprawdź że wyniki spełniają warunek filtra |
| Property 5: Direction classification | `# Feature: stem-mcp-bridge, Property 5: Direction classification invariant` — generuj losowe listy rezerwacji z różnymi stackingFilters, sprawdź invariant with + without = total |
| Property 6: Equipment normalization | `# Feature: stem-mcp-bridge, Property 6: Equipment normalization produces required fields` — generuj losowe obiekty equipment, sprawdź wymagane pola |
| Property 7: Equipment filtering | `# Feature: stem-mcp-bridge, Property 7: Equipment filtering correctness` — generuj losowe listy equipment i filtry, sprawdź warunek filtra |
| Property 8: Equipment count | `# Feature: stem-mcp-bridge, Property 8: Equipment count consistency` — generuj losowe listy, sprawdź total == len(list) |
| Property 9: Site code resolution | `# Feature: stem-mcp-bridge, Property 9: Site code resolution` — generuj losowe site codes, sprawdź że nodeId w query odpowiada podanemu/domyślnemu |
| Property 10: Tool output format | `# Feature: stem-mcp-bridge, Property 10: Tool output format` — generuj losowe poprawne dane wejściowe, sprawdź że output jest valid JSON w TextContent |

### Struktura plików testowych

```
mcp-bridges/stem/
├── mcp_bridge_stem.py          # główny bridge
└── tests/
    ├── test_unit.py             # unit tests (pytest)
    └── test_properties.py       # property-based tests (hypothesis)
```

### Strategia generatorów (Hypothesis)

```python
from hypothesis import strategies as st

# Generator losowej rezerwacji GraphQL
reservation_strategy = st.fixed_dictionaries({
    "reservationId": st.uuids().map(str),
    "stackingFilters": st.lists(st.text(min_size=0, max_size=10), max_size=5),
    "startTime": st.integers(min_value=0, max_value=2000000000000),
    "endTime": st.integers(min_value=0, max_value=2000000000000),
    "lastUpdateTime": st.one_of(st.none(), st.integers(min_value=0, max_value=2000000000000)),
    "userLogin": st.text(min_size=1, max_size=20, alphabet=st.characters(whitelist_categories=("L", "N"))),
    "reservationProperties": st.one_of(st.none(), st.lists(
        st.fixed_dictionaries({"key": st.text(min_size=1, max_size=10), "value": st.text(max_size=50)}),
        max_size=5
    )),
    "resources": st.lists(st.fixed_dictionaries({
        "resourceId": st.uuids().map(str),
        "label": st.text(min_size=1, max_size=20),
        "resourceType": st.sampled_from(["STACKING_AREA", "CHUTE", "LANE"]),
    }), min_size=0, max_size=3),
})
```
