# Design Document — Quick Suite MCP Bridge

## Overview

Quick Suite MCP Bridge to moduł łączący Kiro IDE z platformą Amazon Quick Suite (ewolucja QuickSight) poprzez hybrydowe podejście:

1. **Web Session Bridge** — komunikacja z wewnętrznym API Quick Suite przez cookies SSO z Firefoksa (chat agents, spaces, research, flows, index search, discovery)
2. **boto3 API** — zarządzanie Action Connectors przez oficjalne AWS SDK (stabilne, dobrze udokumentowane)

Bridge udostępnia 10 narzędzi MCP przez transport stdio, spójnie z istniejącymi bridge'ami (Rodeo, Rainbow).

### Kluczowe decyzje architektoniczne

| Decyzja | Wybór | Uzasadnienie |
|---------|-------|--------------|
| Podejście hybrydowe | Web session + boto3 | Web UI API dla funkcji niedostępnych w boto3; boto3 dla stabilnych operacji CRUD |
| Autentykacja web | Cookies SSO z Firefox | Spójne z Rodeo/Rainbow; Quick Suite web UI akceptuje cookies sesyjne |
| Autentykacja boto3 | IAM credentials (env/profile) | Standard AWS SDK; niezależne od sesji przeglądarkowej |
| HTTP client | httpx (async) | Spójne z istniejącymi bridge'ami; async dla timeoutów |
| Parsowanie odpowiedzi | JSON (API) + BeautifulSoup (HTML fallback) | Quick Suite zwraca głównie JSON z XHR; HTML jako fallback |
| Cache discovery | TTL 5 min (in-memory) | Unikanie nadmiernych requestów; prosty dict z timestamp |
| Graceful degradation boto3 | Skip tools + warning | Brak AWS credentials nie blokuje web session tools |

### Diagram architektury

```mermaid
graph TB
    subgraph "Kiro IDE"
        K[Kiro MCP Client]
    end

    subgraph "Quick Suite MCP Bridge"
        S[MCP Server<br/>stdio transport]
        WH[Web Session Handler<br/>cookies + httpx]
        BH[boto3 Handler<br/>IAM credentials]
        CR[CookieRefresher<br/>shared module]
        DC[Discovery Cache<br/>TTL 5 min]
    end

    subgraph "Amazon Quick Suite"
        WUI[Web UI API<br/>us-east-1.quicksight.aws.amazon.com]
        API[boto3 QuickSight API<br/>quicksight.us-east-1.amazonaws.com]
    end

    K <-->|stdio| S
    S --> WH
    S --> BH
    WH --> CR
    WH --> DC
    WH -->|HTTP + cookies| WUI
    BH -->|AWS SDK| API
```


## Architecture

### Wzorzec: Single-File Hybrid Bridge

Bridge implementowany jako jeden plik Python (`mcp_bridge_quicksuite.py`) z dwoma kanałami komunikacji:

```mermaid
graph LR
    subgraph "mcp_bridge_quicksuite.py"
        direction TB
        INIT[Initialization<br/>cookies + boto3 client]
        TOOLS[Tool Registry<br/>@app.list_tools]
        DISPATCH[Tool Dispatcher<br/>@app.call_tool]
        
        subgraph "Web Session Layer"
            COOKIES[Cookie Manager]
            HTTP[HTTP Client<br/>httpx async]
            PARSE[Response Parser<br/>JSON + BS4]
        end
        
        subgraph "boto3 Layer"
            B3[boto3 QuickSight Client]
            ERR[AWS Error Mapper]
        end
        
        subgraph "Shared"
            CACHE[Discovery Cache]
            LOG[Logger<br/>stderr]
        end
    end
    
    INIT --> TOOLS --> DISPATCH
    DISPATCH --> HTTP
    DISPATCH --> B3
    HTTP --> PARSE
    B3 --> ERR
```

### Przepływ requestu

1. Kiro wysyła request MCP (stdio) → `call_tool(name, arguments)`
2. Dispatcher kieruje do odpowiedniego handlera na podstawie nazwy narzędzia
3. **Web tools** (chat, spaces, research, flows, index, discover):
   - Buduje headers z cookies SSO
   - Wysyła HTTP request do Quick Suite web UI
   - Parsuje odpowiedź (JSON z XHR lub HTML fallback)
   - Formatuje wynik jako Markdown
4. **boto3 tools** (connectors):
   - Wywołuje odpowiednią metodę boto3 QuickSight client
   - Mapuje AWS errors na czytelne komunikaty
   - Zwraca wynik jako JSON/Markdown
5. Wynik wraca przez MCP stdio do Kiro

### Obsługa autentykacji Quick Suite Web UI

Quick Suite web UI to React SPA komunikujące się z backendem przez XHR/fetch. Requesty mogą wymagać:
- Cookies sesyjne SSO (jak w Rodeo/Rainbow)
- Nagłówki CSRF (jeśli wymagane — do zbadania przy implementacji)

Strategia: zaczynamy od podejścia cookie-based (jak Rodeo), monitorujemy odpowiedzi. Jeśli Quick Suite wymaga dodatkowych nagłówków (np. CSRF token), dodajemy ekstrakcję z początkowej strony.

## Components and Interfaces

### 1. Cookie Manager (`_get_cookies_from_browser`, `_get_cookies`)

Odpowiedzialność: pozyskiwanie i zarządzanie cookies SSO.

```python
def _get_cookies_from_browser() -> str:
    """Auto-fetch SSO cookies from Firefox for quicksight.aws.amazon.com domain."""
    # Uses browser_cookie3.firefox(domain_name="aws.amazon.com")
    # Filters to quicksight-relevant domains
    # Returns cookie string: "name1=val1; name2=val2"

def _get_cookies() -> str:
    """Get cookies: prefer QUICKSUITE_COOKIE env var, fallback to Firefox."""
    # 1. Check QUICKSUITE_COOKIE env var
    # 2. Fallback to _get_cookies_from_browser()
```

### 2. HTTP Client (`_fetch_json`, `_fetch_html`)

Odpowiedzialność: komunikacja HTTP z Quick Suite web UI.

```python
async def _fetch_json(path: str, method: str = "GET",
                      json_body: dict | None = None,
                      params: dict | None = None) -> dict:
    """Fetch JSON from Quick Suite API endpoint.
    
    Handles: SSO expiry detection, HTTP errors, timeouts.
    Logs request/response to stderr with [quicksuite-bridge] prefix.
    """

async def _fetch_html(path: str, params: dict | None = None) -> BeautifulSoup:
    """Fetch and parse HTML page from Quick Suite (fallback for non-JSON endpoints)."""
```

### 3. boto3 Handler (`_get_boto3_client`, `_boto3_available`)

Odpowiedzialność: zarządzanie Action Connectors przez AWS SDK.

```python
def _get_boto3_client():
    """Create boto3 QuickSight client. Returns None if credentials unavailable."""

def _boto3_available() -> bool:
    """Check if boto3 tools should be registered (credentials present)."""

async def _handle_list_connectors(arguments: dict) -> list[TextContent]:
    """List Action Connectors via boto3 list_action_connectors."""

async def _handle_create_connector(arguments: dict) -> list[TextContent]:
    """Create Action Connector via boto3 create_action_connector."""

async def _handle_delete_connector(arguments: dict) -> list[TextContent]:
    """Delete Action Connector via boto3 delete_action_connector."""
```

### 4. Tool Handlers (Web Session)

Każdy handler odpowiada jednemu narzędziu MCP:

```python
async def _handle_chat(arguments: dict) -> list[TextContent]:
    """Send message to Quick Suite chat agent, return response."""

async def _handle_list_spaces(arguments: dict) -> list[TextContent]:
    """List available Spaces with metadata."""

async def _handle_space_details(arguments: dict) -> list[TextContent]:
    """Get detailed info about a specific Space."""

async def _handle_research(arguments: dict) -> list[TextContent]:
    """Submit Quick Research query, wait for results (max 55s)."""

async def _handle_list_flows(arguments: dict) -> list[TextContent]:
    """List available Quick Flows."""

async def _handle_trigger_flow(arguments: dict) -> list[TextContent]:
    """Trigger execution of a Quick Flow."""

async def _handle_create_flow(arguments: dict) -> list[TextContent]:
    """Create new Quick Flow from natural language description."""

async def _handle_search_index(arguments: dict) -> list[TextContent]:
    """Search Quick Index knowledge repository."""

async def _handle_discover(arguments: dict) -> list[TextContent]:
    """Aggregate discovery info with 5-min cache."""
```

### 5. Discovery Cache

```python
class DiscoveryCache:
    """Simple in-memory cache with TTL for discovery results."""
    
    def __init__(self, ttl_seconds: int = 300):
        self._data: dict | None = None
        self._timestamp: float = 0
        self._ttl = ttl_seconds
    
    def get(self) -> dict | None:
        """Return cached data if still valid, else None."""
    
    def set(self, data: dict) -> None:
        """Store data with current timestamp."""
```

### 6. Response Formatter

```python
def _format_chat_response(raw: dict) -> str:
    """Format chat agent response as Markdown."""

def _format_spaces_list(raw: list[dict]) -> str:
    """Format spaces list as Markdown table."""

def _format_research_results(raw: dict) -> str:
    """Format research results as structured Markdown."""

def _format_flow_status(raw: dict) -> str:
    """Format flow execution status."""

def _format_search_results(results: list[dict]) -> str:
    """Format index search results with title, snippet, source, score."""

def _format_connectors(connectors: list[dict]) -> str:
    """Format boto3 connector list as Markdown."""
```

### 7. MCP Server & Entry Point

```python
app = Server("quicksuite-bridge")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """Register all available tools. Skip boto3 tools if no AWS credentials."""

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Dispatch tool calls to appropriate handlers with error handling."""

async def main():
    """Initialize bridge: cookies, boto3 client, cookie refresher, MCP server."""
```

### Diagram sekwencji — przykład: quicksuite_chat

```mermaid
sequenceDiagram
    participant K as Kiro
    participant B as Bridge
    participant QS as Quick Suite Web UI

    K->>B: call_tool("quicksuite_chat", {message, space_id})
    B->>B: _get_headers() (cookies + UA)
    B->>QS: POST /chat/send {message, space_id}
    QS-->>B: JSON {response, metadata}
    B->>B: _format_chat_response(json)
    B-->>K: TextContent(markdown)
```


## Data Models

### Konfiguracja (zmienne środowiskowe)

| Zmienna | Domyślna | Opis |
|---------|----------|------|
| `QUICKSUITE_BASE_URL` | `https://us-east-1.quicksight.aws.amazon.com` | Base URL Quick Suite |
| `QUICKSUITE_COOKIE` | _(auto-fetch z Firefox)_ | Ręczne cookies SSO |
| `QUICKSUITE_TIMEOUT` | `45` | Timeout HTTP w sekundach |
| `QUICKSUITE_AWS_ACCOUNT_ID` | _(wymagane dla boto3)_ | AWS Account ID dla QuickSight API |
| `AWS_PROFILE` / `AWS_ACCESS_KEY_ID` | _(standardowe AWS)_ | Credentials dla boto3 |

### Struktury danych wewnętrzne

```python
# Space metadata (parsed from Quick Suite response)
SpaceInfo = {
    "space_id": str,        # Unique identifier
    "name": str,            # Display name
    "description": str,     # Space description
    "data_sources": list[str],  # Connected data source names
    "status": str,          # "active" | "inactive"
}

# Flow metadata
FlowInfo = {
    "flow_id": str,
    "name": str,
    "description": str,
    "status": str,          # "active" | "draft" | "error"
    "last_run": str | None, # ISO timestamp or None
}

# Chat response
ChatResponse = {
    "message": str,         # Agent's text response
    "sources": list[str],   # Referenced data sources
    "has_structured_data": bool,
    "tables": list[dict],   # Extracted tables if any
}

# Search result from Quick Index
SearchResult = {
    "title": str,
    "snippet": str,
    "source": str,          # Origin (space name, data source)
    "relevance_score": float,
}

# Discovery overview (cached)
DiscoveryInfo = {
    "spaces": list[SpaceInfo],
    "flows": list[FlowInfo],
    "agents": list[str],    # Available agent names
    "data_sources": list[str],
    "cached_at": str,       # ISO timestamp
}

# Action Connector (boto3)
ConnectorInfo = {
    "connector_id": str,
    "name": str,
    "type": str,            # "MCP" | "API" | etc.
    "endpoint_url": str,
    "auth_method": str,     # "OAUTH_3LO" | "API_KEY" | "NONE" | etc.
    "status": str,
}
```

### MCP Tool Schemas

Każde narzędzie MCP ma zdefiniowany `inputSchema` (JSON Schema):

```python
# quicksuite_chat
{
    "type": "object",
    "properties": {
        "message": {"type": "string", "description": "Message to send to the chat agent"},
        "agent_id": {"type": "string", "description": "Optional agent/topic identifier"},
        "space_id": {"type": "string", "description": "Optional Space context for the query"},
    },
    "required": ["message"],
}

# quicksuite_list_spaces
{
    "type": "object",
    "properties": {},  # No required parameters
}

# quicksuite_space_details
{
    "type": "object",
    "properties": {
        "space_id": {"type": "string", "description": "Space ID to get details for"},
    },
    "required": ["space_id"],
}

# quicksuite_research
{
    "type": "object",
    "properties": {
        "query": {"type": "string", "description": "Research query"},
        "space_id": {"type": "string", "description": "Optional Space context"},
    },
    "required": ["query"],
}

# quicksuite_list_flows
{
    "type": "object",
    "properties": {},
}

# quicksuite_trigger_flow
{
    "type": "object",
    "properties": {
        "flow_id": {"type": "string", "description": "Flow ID to trigger"},
        "input_params": {"type": "object", "description": "Optional input parameters"},
    },
    "required": ["flow_id"],
}

# quicksuite_create_flow
{
    "type": "object",
    "properties": {
        "description": {"type": "string", "description": "Natural language description of the flow"},
    },
    "required": ["description"],
}

# quicksuite_list_connectors (boto3)
{
    "type": "object",
    "properties": {},
}

# quicksuite_create_connector (boto3)
{
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "Connector name"},
        "connector_type": {"type": "string", "description": "Connector type (e.g., MCP)"},
        "endpoint_url": {"type": "string", "description": "Endpoint URL"},
        "auth_method": {
            "type": "string",
            "enum": ["OAUTH_3LO", "OAUTH_2LO_DCR", "API_KEY", "BASIC_AUTH", "NONE"],
            "description": "Authentication method",
        },
    },
    "required": ["name", "endpoint_url", "auth_method"],
}

# quicksuite_delete_connector (boto3)
{
    "type": "object",
    "properties": {
        "connector_id": {"type": "string", "description": "Connector ID to delete"},
    },
    "required": ["connector_id"],
}

# quicksuite_search_index
{
    "type": "object",
    "properties": {
        "query": {"type": "string", "description": "Search query"},
    },
    "required": ["query"],
}

# quicksuite_discover
{
    "type": "object",
    "properties": {},
}
```

### Mapowanie narzędzi na kanały

| Narzędzie MCP | Kanał | Endpoint / API |
|---------------|-------|----------------|
| `quicksuite_chat` | Web Session | POST do chat API |
| `quicksuite_list_spaces` | Web Session | GET spaces listing |
| `quicksuite_space_details` | Web Session | GET space detail page |
| `quicksuite_research` | Web Session | POST research query |
| `quicksuite_list_flows` | Web Session | GET flows listing |
| `quicksuite_trigger_flow` | Web Session | POST flow trigger |
| `quicksuite_create_flow` | Web Session | POST flow creation |
| `quicksuite_list_connectors` | boto3 | `list_action_connectors()` |
| `quicksuite_create_connector` | boto3 | `create_action_connector()` |
| `quicksuite_delete_connector` | boto3 | `delete_action_connector()` |
| `quicksuite_search_index` | Web Session | POST/GET search API |
| `quicksuite_discover` | Web Session (cached) | Aggregacja wielu endpointów |


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Cookie domain filtering

*For any* set of browser cookies with various domains, the cookie filtering function should return only cookies whose domain matches the Quick Suite target domain (e.g., `quicksight.aws.amazon.com` or `.aws.amazon.com`) and exclude all others.

**Validates: Requirements 1.1**

### Property 2: HTTP headers contain required keys

*For any* cookie string (including empty string), the `_get_headers()` function should return a dict containing at minimum the keys: `User-Agent`, `Accept`, `Referer`. When the cookie string is non-empty, the dict should also contain the `Cookie` key with the exact cookie value.

**Validates: Requirements 1.5**

### Property 3: HTTP error responses include status code and descriptive message

*For any* HTTP response with status code 401, 403, or any 4xx/5xx code, and for any response URL containing an SSO redirect pattern, the error handling logic should produce an error message that contains the numeric status code (or "SSO" for redirects) and is non-empty.

**Validates: Requirements 1.3, 2.3**

### Property 4: Formatter output contains all required fields from input data

*For any* structured data record containing named fields (e.g., a search result with title, snippet, source, score; or a connector with ID and status; or a table with headers and rows), the corresponding formatter function should produce a Markdown string that contains every field value from the input record.

**Validates: Requirements 2.4, 6.3, 7.2**

### Property 5: boto3 error mapping preserves error code and message

*For any* AWS `ClientError` exception with an error code string and error message string, the boto3 error handler should produce a user-facing message that contains both the original error code and the original error message.

**Validates: Requirements 6.5**

### Property 6: Discovery cache respects TTL

*For any* cached discovery result, calling `get()` before the TTL (5 minutes) has elapsed should return the cached data, and calling `get()` after the TTL has elapsed should return `None`. Additionally, calling `set()` followed immediately by `get()` should always return the data that was set (round-trip).

**Validates: Requirements 8.3**

## Error Handling

### Strategia warstwowa

Bridge stosuje warstwowe podejście do obsługi błędów, spójne z istniejącymi bridge'ami:

```
Layer 1: Tool Dispatcher (call_tool)
  ├── PermissionError  → "AUTH ERROR: ..." (SSO expiry)
  ├── httpx.ConnectError → "Connection failed: ..." + network suggestion
  ├── httpx.TimeoutException → "Timeout: ..." + timeout value
  ├── httpx.HTTPStatusError → "HTTP {code}: ..." + response excerpt
  ├── botocore.ClientError → "AWS ERROR [{code}]: {message}"
  └── Exception (catch-all) → "Error: {type}: {message}"

Layer 2: HTTP Client (_fetch_json, _fetch_html)
  ├── 401/403 → raise PermissionError (SSO expiry)
  ├── SSO redirect in URL → raise PermissionError
  └── Unexpected HTML → return partial + warning

Layer 3: boto3 Handler
  ├── No credentials → skip tool registration + log warning
  ├── ClientError → format AWS error code + message
  └── EndpointConnectionError → "AWS API unreachable"
```

### Scenariusze błędów i odpowiedzi

| Scenariusz | Wykrycie | Odpowiedź użytkownika |
|------------|----------|----------------------|
| SSO wygasło | HTTP 401/403 lub redirect do SSO | "Sesja SSO wygasła. Zaloguj się ponownie w Firefox i zrestartuj bridge." |
| Brak sieci | `httpx.ConnectError` | "Nie można połączyć z Quick Suite. Sprawdź połączenie sieciowe." |
| Timeout | `httpx.TimeoutException` | "Zapytanie przekroczyło limit czasu ({timeout}s). Spróbuj uprościć zapytanie." |
| Brak AWS credentials | `botocore.NoCredentialsError` | _(boto3 tools nie rejestrowane, warning w stderr)_ |
| AWS API error | `botocore.ClientError` | "AWS ERROR [{code}]: {message}" |
| Nieoczekiwany HTML | Brak oczekiwanych elementów | Częściowy wynik + "⚠️ Struktura strony mogła się zmienić" |
| Pusty response | Brak danych w odpowiedzi | "Brak wyników" + sugestia alternatywna |
| Quick Flow error | Error w response body | "Flow '{name}' failed: {reason}" |

### Logowanie

Wszystkie requesty i odpowiedzi logowane do stderr z prefixem `[quicksuite-bridge]`:

```
[quicksuite-bridge] GET /spaces → 200 (342ms)
[quicksuite-bridge] POST /chat/send → 200 (1523ms)
[quicksuite-bridge] GET /flows → 403 (SSO redirect detected)
[quicksuite-bridge] boto3 list_action_connectors → OK (3 connectors)
[quicksuite-bridge] boto3 create_action_connector → ClientError [ResourceExistsException]
```

## Testing Strategy

### Podejście dualne: Unit Tests + Property-Based Tests

Bridge wymaga dwóch komplementarnych podejść testowych:

1. **Unit tests** — konkretne przykłady, edge cases, integracja komponentów
2. **Property-based tests** — uniwersalne właściwości weryfikowane na losowych danych

### Biblioteka PBT

**Hypothesis** (Python) — standardowa biblioteka property-based testing dla Pythona.

```
pip install hypothesis
```

Konfiguracja: minimum 100 iteracji na property test (`@settings(max_examples=100)`).

### Property-Based Tests

Każdy test PBT odpowiada dokładnie jednej Correctness Property z tego dokumentu.

```python
# Feature: quicksuite-mcp-bridge, Property 1: Cookie domain filtering
@given(cookies=st.lists(st.tuples(
    st.text(min_size=1),  # cookie name
    st.text(min_size=1),  # cookie value
    st.sampled_from([".aws.amazon.com", ".google.com", ".example.com", "quicksight.aws.amazon.com"])
)))
@settings(max_examples=100)
def test_cookie_domain_filtering(cookies):
    ...

# Feature: quicksuite-mcp-bridge, Property 2: HTTP headers contain required keys
@given(cookie_str=st.text())
@settings(max_examples=100)
def test_headers_contain_required_keys(cookie_str):
    ...

# Feature: quicksuite-mcp-bridge, Property 3: HTTP error responses include status code
@given(status_code=st.sampled_from([401, 403, 404, 500, 502, 503]))
@settings(max_examples=100)
def test_error_responses_include_status_code(status_code):
    ...

# Feature: quicksuite-mcp-bridge, Property 4: Formatter output contains all fields
@given(data=st.fixed_dictionaries({
    "title": st.text(min_size=1, alphabet=st.characters(whitelist_categories=("L", "N"))),
    "snippet": st.text(min_size=1),
    "source": st.text(min_size=1, alphabet=st.characters(whitelist_categories=("L", "N"))),
    "score": st.floats(min_value=0, max_value=1),
}))
@settings(max_examples=100)
def test_formatter_contains_all_fields(data):
    ...

# Feature: quicksuite-mcp-bridge, Property 5: boto3 error mapping preserves code and message
@given(
    error_code=st.text(min_size=1, alphabet=st.characters(whitelist_categories=("L",))),
    error_message=st.text(min_size=1),
)
@settings(max_examples=100)
def test_boto3_error_preserves_code_and_message(error_code, error_message):
    ...

# Feature: quicksuite-mcp-bridge, Property 6: Discovery cache respects TTL
@given(data=st.dictionaries(st.text(min_size=1), st.text()))
@settings(max_examples=100)
def test_cache_set_then_get_roundtrip(data):
    ...
```

### Unit Tests

Unit testy pokrywają:

- **Przykłady (examples):** rejestracja narzędzi MCP (2.1, 2.5, 3.1, 3.3, 4.1, 5.1, 5.2, 5.5, 6.1, 6.2, 6.4, 7.1, 8.1), konfiguracja env vars (1.2, 9.4, 10.5), startup (1.4, 10.6)
- **Edge cases:** brak wyników wyszukiwania (7.3), timeout research (4.4), flow trigger error (5.4), brak dostępu do Space (3.4), network error (9.2), nieoczekiwany HTML (9.3)
- **Integracja:** graceful degradation boto3 bez credentials (6.6), cookie env var override (1.2)

### Struktura plików testowych

```
mcp-bridges/quicksuite/
├── mcp_bridge_quicksuite.py          # Main bridge
├── test_quicksuite_bridge.py         # Unit tests
└── test_quicksuite_properties.py     # Property-based tests (Hypothesis)
```

### Uruchomienie testów

```bash
# Unit tests
pytest mcp-bridges/quicksuite/test_quicksuite_bridge.py -v

# Property tests
pytest mcp-bridges/quicksuite/test_quicksuite_properties.py -v --hypothesis-show-statistics
```
