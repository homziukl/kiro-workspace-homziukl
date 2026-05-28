# Dokument Projektowy — Integracja Slack i Outlook

## Przegląd (Overview)

Projekt implementuje dwa niezależne bridge'e MCP — Slack Bridge i Outlook Bridge — umożliwiające dystrybucję raportów do kanałów Slack oraz skrzynek e-mail Outlook. Bridge'e działają jako serwery MCP komunikujące się przez stdio, zgodnie z wzorcem istniejących bridge'ów (Rodeo, Rainbow, Quick Suite).

Kluczowe różnice względem istniejących bridge'ów:
- **Brak cookie_refresher** — oba bridge'e używają uwierzytelniania tokenowego (Bot Token / OAuth 2.0), nie sesji przeglądarkowych
- **Brak browser-cookie3** — tokeny czytane z env vars, nie z przeglądarki
- **Orkiestracja cross-bridge** — `distribute_report` w Slack Bridge koordynuje wysyłkę do obu kanałów (Slack + Outlook via HTTP)
- **Integracja z Quick Suite** — opcjonalne harmonogramowanie przez istniejący `quicksuite_create_automation` + `quicksuite_automation_chat`

### Decyzje projektowe

1. **Orkiestracja w Slack Bridge** — `distribute_report` żyje w Slack Bridge, bo Slack jest głównym kanałem dystrybucji. Dla Outlook, tool wykonuje bezpośrednie wywołania HTTP do Graph API (nie przez MCP), czytając credentials z tych samych env vars co Outlook Bridge.
2. **Retry z exponential backoff** — transient errors (5xx) obsługiwane z max 2 retry (1s, 3s). Slack rate limit (429) obsługiwany przez `Retry-After` header.
3. **Token refresh dla Outlook** — OAuth token cache'owany w pamięci z automatycznym odświeżaniem 5 minut przed wygaśnięciem.
4. **Walidacja na granicy** — email format, file size, channel existence — walidowane przed wywołaniem API.

## Architektura

### Diagram komponentów

```mermaid
graph TB
    subgraph "MCP Session (Kiro)"
        K[Kiro Agent]
    end

    subgraph "Slack Bridge (mcp-bridges/slack/)"
        SB[mcp_bridge_slack.py]
        ST1[slack_send_message]
        ST2[slack_upload_file]
        ST3[slack_list_channels]
        ST4[distribute_report]
    end

    subgraph "Outlook Bridge (mcp-bridges/outlook/)"
        OB[mcp_bridge_outlook.py]
        OT1[outlook_send_email]
        OT2[outlook_send_email_with_attachments]
    end

    subgraph "External APIs"
        SLACK[Slack Web API]
        GRAPH[Microsoft Graph API]
        OAUTH[Microsoft Identity Platform]
    end

    subgraph "Quick Suite (existing)"
        QS[mcp_bridge_quicksuite_v2.py]
    end

    K -->|stdio MCP| SB
    K -->|stdio MCP| OB
    K -->|stdio MCP| QS

    SB --> SLACK
    OB --> GRAPH
    OB --> OAUTH
    ST4 -->|"HTTP (httpx)"| GRAPH
    ST4 -.->|"via Kiro agent"| QS
```

### Przepływ dystrybucji raportu

```mermaid
sequenceDiagram
    participant K as Kiro Agent
    participant SB as Slack Bridge
    participant SA as Slack API
    participant GA as Graph API
    participant QS as Quick Suite

    K->>SB: distribute_report(report, channels, emails, schedule?)
    SB->>SB: Validate report_source accessibility

    alt slack_channels provided
        loop Each channel
            SB->>SA: files.uploadV2 (report + comment)
            SA-->>SB: file_id, permalink
        end
    end

    alt email_recipients provided
        SB->>GA: POST /users/{sender}/sendMail (with attachment)
        GA-->>SB: message_id
    end

    alt schedule_cron provided
        SB->>K: Return info for Quick Suite scheduling
        K->>QS: quicksuite_create_automation
        K->>QS: quicksuite_automation_chat (configure trigger)
    end

    SB-->>K: Distribution summary (successes + failures)
```


## Komponenty i interfejsy (Components and Interfaces)

### Slack Bridge — `mcp_bridge_slack.py`

**Lokalizacja:** `mcp-bridges/slack/mcp_bridge_slack.py`
**Zależności:** `mcp`, `httpx`
**Serwer MCP:** `app = Server("slack-bridge")`

#### Konfiguracja (env vars)

| Zmienna | Wymagana | Opis |
|---|---|---|
| `SLACK_BOT_TOKEN` | Tak | Token bota Slack (xoxb-*) |
| `SLACK_TIMEOUT` | Nie | Timeout HTTP w sekundach (domyślnie 30) |
| `OUTLOOK_CLIENT_ID` | Nie* | Client ID Azure AD (dla distribute_report) |
| `OUTLOOK_CLIENT_SECRET` | Nie* | Client Secret Azure AD (dla distribute_report) |
| `OUTLOOK_TENANT_ID` | Nie* | Tenant ID Azure AD (dla distribute_report) |
| `OUTLOOK_SENDER_EMAIL` | Nie* | Adres nadawcy e-mail (dla distribute_report) |

*Wymagane tylko gdy `distribute_report` ma wysyłać e-maile.

#### Narzędzia MCP

**1. `slack_send_message`**
```python
inputSchema = {
    "type": "object",
    "properties": {
        "channel_id": {"type": "string", "description": "Slack channel ID"},
        "text": {"type": "string", "description": "Message text or Block Kit JSON"},
        "thread_ts": {"type": "string", "description": "Thread timestamp (optional)"},
    },
    "required": ["channel_id", "text"],
}
```
- Wywołuje `POST https://slack.com/api/chat.postMessage`
- Obsługuje Block Kit (jeśli `text` jest valid JSON z kluczem `blocks`)
- Zwraca: `{"ok": true, "ts": "...", "channel": "..."}`

**2. `slack_upload_file`**
```python
inputSchema = {
    "type": "object",
    "properties": {
        "channel_id": {"type": "string"},
        "file_source": {"type": "string", "description": "Local path or URL"},
        "filename": {"type": "string"},
        "initial_comment": {"type": "string"},
    },
    "required": ["channel_id", "file_source", "filename"],
}
```
- Dla ścieżek lokalnych: czyta plik z dysku
- Dla URL: pobiera plik przez httpx, potem uploaduje
- Walidacja: max 50 MB
- Wywołuje `POST https://slack.com/api/files.uploadV2`
- Zwraca: `{"file_id": "...", "permalink": "..."}`

**3. `slack_list_channels`**
```python
inputSchema = {
    "type": "object",
    "properties": {
        "filter": {"type": "string", "description": "Name substring filter"},
        "limit": {"type": "integer", "default": 100, "maximum": 500},
    },
}
```
- Wywołuje `GET https://slack.com/api/conversations.list` z cursor pagination
- Zwraca: lista `{"id", "name", "topic", "num_members", "is_private"}`

**4. `distribute_report`**
```python
inputSchema = {
    "type": "object",
    "properties": {
        "report_source": {"type": "string", "description": "File path or URL"},
        "slack_channels": {"type": "array", "items": {"type": "string"}},
        "email_recipients": {"type": "array", "items": {"type": "string"}},
        "subject": {"type": "string"},
        "message_body": {"type": "string"},
        "schedule_cron": {"type": "string", "description": "Cron expression (optional)"},
        "schedule_name": {"type": "string"},
    },
    "required": ["report_source", "subject", "message_body"],
}
```
- Waliduje: co najmniej jeden target (slack_channels lub email_recipients)
- Waliduje: report_source dostępny (plik istnieje / URL zwraca 200)
- Slack: uploaduje plik do każdego kanału
- Outlook: wysyła e-mail z załącznikiem bezpośrednio przez Graph API (httpx)
- Schedule: zwraca info do Kiro agent, który wywołuje Quick Suite bridge
- Zwraca: summary z listą sukcesów i błędów per target

### Outlook Bridge — `mcp_bridge_outlook.py`

**Lokalizacja:** `mcp-bridges/outlook/mcp_bridge_outlook.py`
**Zależności:** `mcp`, `httpx`
**Serwer MCP:** `app = Server("outlook-bridge")`

#### Konfiguracja (env vars)

| Zmienna | Wymagana | Opis |
|---|---|---|
| `OUTLOOK_CLIENT_ID` | Tak | Client ID aplikacji Azure AD |
| `OUTLOOK_CLIENT_SECRET` | Tak | Client Secret aplikacji Azure AD |
| `OUTLOOK_TENANT_ID` | Tak | Tenant ID organizacji |
| `OUTLOOK_SENDER_EMAIL` | Tak | Adres e-mail nadawcy |
| `OUTLOOK_TIMEOUT` | Nie | Timeout HTTP w sekundach (domyślnie 30) |

#### Token Manager

```python
class TokenManager:
    """OAuth 2.0 client credentials token cache with auto-refresh."""
    
    def __init__(self, client_id, client_secret, tenant_id):
        self._token: str | None = None
        self._expires_at: float = 0  # unix timestamp
    
    async def get_token(self) -> str:
        """Return valid token, refreshing if within 5 min of expiry."""
        if self._token and time.time() < (self._expires_at - 300):
            return self._token
        return await self._refresh()
    
    async def _refresh(self) -> str:
        """POST to Microsoft identity platform for new token."""
        # POST https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token
        # grant_type=client_credentials
        # scope=https://graph.microsoft.com/.default
```

#### Narzędzia MCP

**1. `outlook_send_email`**
```python
inputSchema = {
    "type": "object",
    "properties": {
        "recipients": {"type": "array", "items": {"type": "string"}, "description": "Email addresses"},
        "subject": {"type": "string"},
        "body": {"type": "string", "description": "HTML or plain text"},
        "cc": {"type": "array", "items": {"type": "string"}},
        "bcc": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["recipients", "subject", "body"],
}
```
- Waliduje format e-mail (regex) przed wysyłką
- Wywołuje `POST https://graph.microsoft.com/v1.0/users/{sender}/sendMail`
- Obsługuje HTML body (contentType: "HTML")
- Zwraca: message ID

**2. `outlook_send_email_with_attachments`**
```python
inputSchema = {
    "type": "object",
    "properties": {
        "recipients": {"type": "array", "items": {"type": "string"}},
        "subject": {"type": "string"},
        "body": {"type": "string"},
        "cc": {"type": "array", "items": {"type": "string"}},
        "bcc": {"type": "array", "items": {"type": "string"}},
        "attachments": {"type": "array", "items": {"type": "string"}, "description": "File paths or URLs"},
    },
    "required": ["recipients", "subject", "body", "attachments"],
}
```
- Waliduje: łączny rozmiar załączników ≤ 25 MB
- Waliduje: każdy plik/URL dostępny przed wysyłką
- Koduje pliki jako base64
- Wykrywa MIME type na podstawie rozszerzenia:
  - `.pdf` → `application/pdf`
  - `.csv` → `text/csv`
  - `.xlsx` → `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
  - `.html` → `text/html`
- Zwraca: message ID

### Wspólne wzorce (oba bridge'e)

#### Error handling w `call_tool`

```python
@app.call_tool()
async def call_tool(name: str, arguments: dict):
    try:
        # ... dispatch to handler
    except PermissionError as e:
        return [TextContent(type="text", text=f"AUTH ERROR: {e}")]
    except httpx.ConnectError:
        return [TextContent(type="text", text="Connection failed. Check network.")]
    except httpx.HTTPStatusError as e:
        return [TextContent(type="text", text=f"HTTP {e.response.status_code}: {e.response.text[:500]}")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {type(e).__name__}: {e}")]
```

#### Retry logic (transient errors)

```python
async def _request_with_retry(client, method, url, max_retries=2, **kwargs):
    """HTTP request with exponential backoff for 5xx errors."""
    delays = [1, 3]
    for attempt in range(max_retries + 1):
        response = await client.request(method, url, **kwargs)
        if response.status_code < 500 or attempt == max_retries:
            return response
        await asyncio.sleep(delays[attempt])
    return response
```

#### Logging

```python
# Slack Bridge
print(f"[slack-bridge] {msg}", file=sys.stderr)

# Outlook Bridge
print(f"[outlook-bridge] {msg}", file=sys.stderr)
```

#### Entry point

```python
async def main():
    # Validate required env vars
    # Verify auth (Slack: auth.test, Outlook: token request)
    async with mcp.server.stdio.stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
```

## Modele danych (Data Models)

### Slack API — struktury żądań/odpowiedzi

#### chat.postMessage Request
```json
{
    "channel": "C0123456789",
    "text": "Nowy raport dostępny",
    "blocks": [{"type": "section", "text": {"type": "mrkdwn", "text": "..."}}],
    "thread_ts": "1234567890.123456"
}
```

#### files.uploadV2 Request
```json
{
    "channel_id": "C0123456789",
    "file": "<binary>",
    "filename": "report-2024-01.pdf",
    "initial_comment": "Raport za styczeń 2024"
}
```

#### conversations.list Response (per channel)
```json
{
    "id": "C0123456789",
    "name": "reports-daily",
    "topic": {"value": "Daily reports channel"},
    "num_members": 42,
    "is_private": false,
    "is_member": true
}
```

### Microsoft Graph API — struktury żądań/odpowiedzi

#### sendMail Request
```json
{
    "message": {
        "subject": "Raport dzienny — 2024-01-15",
        "body": {
            "contentType": "HTML",
            "content": "<h1>Raport</h1><p>Podsumowanie...</p>"
        },
        "toRecipients": [
            {"emailAddress": {"address": "[email]"}}
        ],
        "ccRecipients": [],
        "bccRecipients": [],
        "attachments": [
            {
                "@odata.type": "#microsoft.graph.fileAttachment",
                "name": "report.pdf",
                "contentType": "application/pdf",
                "contentBytes": "<base64>"
            }
        ]
    }
}
```

#### OAuth Token Request
```
POST https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token
Content-Type: application/x-www-form-urlencoded

client_id={client_id}
&client_secret={client_secret}
&scope=https://graph.microsoft.com/.default
&grant_type=client_credentials
```

#### OAuth Token Response
```json
{
    "access_token": "eyJ0eXAi...",
    "token_type": "Bearer",
    "expires_in": 3599
}
```

### Distribution Job — wewnętrzna struktura

```python
@dataclass
class DeliveryResult:
    """Result of a single delivery attempt."""
    target_type: str          # "slack" | "outlook"
    target_id: str            # channel_id or email address
    success: bool
    message: str              # file_id/permalink or message_id, or error
    
@dataclass  
class DistributionSummary:
    """Summary of a complete distribution job."""
    report_source: str
    total_targets: int
    successful: int
    failed: int
    results: list[DeliveryResult]
    schedule_info: dict | None  # Quick Suite automation details if scheduled
```

### Konfiguracja MCP — wpisy do `mcp.json`

```json
{
    "mcpServers": {
        "slack-bridge": {
            "command": "python",
            "args": ["mcp-bridges/slack/mcp_bridge_slack.py"],
            "env": {
                "SLACK_BOT_TOKEN": "xoxb-your-token-here"
            },
            "disabled": true
        },
        "outlook-bridge": {
            "command": "python",
            "args": ["mcp-bridges/outlook/mcp_bridge_outlook.py"],
            "env": {
                "OUTLOOK_CLIENT_ID": "your-client-id",
                "OUTLOOK_CLIENT_SECRET": "your-client-secret",
                "OUTLOOK_TENANT_ID": "your-tenant-id",
                "OUTLOOK_SENDER_EMAIL": "[email]"
            },
            "disabled": true
        }
    }
}
```

### MIME Type Mapping

```python
MIME_TYPES = {
    ".pdf": "application/pdf",
    ".csv": "text/csv",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".html": "text/html",
    ".htm": "text/html",
    ".json": "application/json",
    ".txt": "text/plain",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}
```

### Email Validation

```python
import re
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
```

## Właściwości poprawności (Correctness Properties)

*Właściwość (property) to cecha lub zachowanie, które powinno być prawdziwe we wszystkich poprawnych wykonaniach systemu — formalny opis tego, co system powinien robić. Właściwości stanowią pomost między specyfikacjami czytelnymi dla człowieka a gwarancjami poprawności weryfikowalnymi maszynowo.*

### Property 1: Credential prefix logging

*For any* credential string (Bot Token or Client ID), the log output SHALL contain only the first N characters (10 for Slack token, 8 for Outlook client_id) and SHALL NOT contain the full credential value.

**Validates: Requirements 1.5, 5.6**

### Property 2: Successful response completeness

*For any* successful MCP tool call, the response SHALL contain all required confirmation fields:
- `slack_send_message`: ts and channel
- `slack_upload_file`: file_id and permalink
- `outlook_send_email` / `outlook_send_email_with_attachments`: message_id
- `distribute_report` with schedule: automation_id, project_arn, and editor link

**Validates: Requirements 2.2, 3.5, 6.3, 9.5**

### Property 3: Block Kit passthrough

*For any* valid Slack Block Kit JSON payload passed as the `text` parameter to `slack_send_message`, the API request body SHALL include the `blocks` field with the parsed JSON content, preserving the original structure.

**Validates: Requirements 2.3**

### Property 4: File content integrity through upload

*For any* file content (from local path or URL), the bytes sent to the Slack `files.uploadV2` API SHALL be identical to the original source bytes.

**Validates: Requirements 3.2, 3.3**

### Property 5: Channel list data completeness

*For any* channel object returned by `slack_list_channels`, the output SHALL include the channel's id, name, topic, and num_members fields.

**Validates: Requirements 4.1**

### Property 6: Channel filter by name substring

*For any* list of channels and any filter string, all channels returned by `slack_list_channels` with that filter SHALL have a name containing the filter substring (case-insensitive).

**Validates: Requirements 4.3**

### Property 7: Pagination collects all channels

*For any* Slack workspace with N channels accessible to the bot (where N exceeds a single page), `slack_list_channels` without a limit SHALL return all N channels by following cursor-based pagination to completion.

**Validates: Requirements 4.5**

### Property 8: Limit parameter caps results

*For any* positive integer L ≤ 500 passed as the `limit` parameter to `slack_list_channels`, the returned list SHALL contain at most L channels. For L > 500, the effective limit SHALL be clamped to 500.

**Validates: Requirements 4.6**

### Property 9: OAuth token auto-refresh

*For any* cached OAuth token with expiry time T, if the current time is greater than T − 300 seconds, calling `get_token()` SHALL trigger a new token request and return a fresh token (not the expired one).

**Validates: Requirements 5.5**

### Property 10: Email address validation

*For any* list of email address strings passed to `outlook_send_email`, all strings that do not match the email regex pattern SHALL be reported in the error response, and the email SHALL NOT be sent.

**Validates: Requirements 6.5**

### Property 11: HTML body content type

*For any* HTML string passed as the `body` parameter to `outlook_send_email`, the Graph API request SHALL set `contentType` to `"HTML"` in the message body.

**Validates: Requirements 6.4**

### Property 12: Base64 attachment round-trip

*For any* binary file content, encoding it as base64 for the Graph API attachment and then decoding the base64 string SHALL produce bytes identical to the original file content.

**Validates: Requirements 7.2, 7.3**

### Property 13: Invalid attachments prevent sending

*For any* list of attachment paths/URLs where at least one is inaccessible, the tool SHALL return an error listing exactly the inaccessible attachments, and SHALL NOT send the email.

**Validates: Requirements 7.5**

### Property 14: MIME type detection from extension

*For any* filename with a known extension (.pdf, .csv, .xlsx, .html), the detected MIME type SHALL match the expected mapping defined in the MIME_TYPES dictionary.

**Validates: Requirements 7.6**

### Property 15: Report source validated before delivery

*For any* `distribute_report` call, if the report_source is inaccessible (file doesn't exist or URL returns non-200), the tool SHALL return an error WITHOUT attempting any Slack or Outlook delivery.

**Validates: Requirements 8.2**

### Property 16: Each target receives delivery attempt

*For any* list of N Slack channels and M email recipients in a `distribute_report` call with a valid report_source, the tool SHALL attempt delivery to all N + M targets (one upload per channel, one email per recipient list).

**Validates: Requirements 8.3, 8.4**

### Property 17: Distribution summary accuracy

*For any* `distribute_report` execution with S successful and F failed deliveries, the returned summary SHALL report `successful == S`, `failed == F`, and `total_targets == S + F`, with one DeliveryResult entry per target.

**Validates: Requirements 8.6**

### Property 18: Cron to human-readable conversion

*For any* valid cron expression passed as `schedule_cron`, the generated Quick Suite automation description SHALL contain a human-readable schedule string that accurately represents the cron timing (e.g., "0 8 * * 1-5" → contains "weekday" and "8:00").

**Validates: Requirements 9.2**

### Property 19: Log prefix consistency

*For any* API call made by either bridge, the stderr log output SHALL contain the correct prefix: `[slack-bridge]` for Slack Bridge calls, `[outlook-bridge]` for Outlook Bridge calls.

**Validates: Requirements 10.1, 10.2**

### Property 20: Configurable timeout applied

*For any* positive integer value set in the SLACK_TIMEOUT or OUTLOOK_TIMEOUT environment variable, the httpx client used by the respective bridge SHALL be configured with that timeout value in seconds. If not set, the default SHALL be 30.

**Validates: Requirements 10.4, 10.5**

### Property 21: Transient error retry with exponential backoff

*For any* HTTP request that receives a transient error (500, 502, or 503), the bridge SHALL retry up to 2 additional times with delays of 1 second and 3 seconds respectively. After the final retry, the last error response SHALL be returned.

**Validates: Requirements 10.6**

## Obsługa błędów (Error Handling)

### Strategia ogólna

Oba bridge'e stosują ten sam wzorzec obsługi błędów co istniejące bridge'e (Rodeo, Rainbow, Quick Suite) — `try/except` w `call_tool` z rozróżnieniem typów wyjątków:

| Wyjątek | Obsługa | Komunikat |
|---|---|---|
| `PermissionError` | Token/credentials invalid | `AUTH ERROR: {details}` |
| `httpx.ConnectError` | Brak połączenia sieciowego | `Connection failed. Check network connectivity.` |
| `httpx.HTTPStatusError` | Błąd HTTP (4xx/5xx) | `HTTP {code}: {response_body[:500]}` |
| `httpx.TimeoutException` | Timeout | `Request timed out after {timeout}s` |
| `FileNotFoundError` | Plik nie istnieje | `File not found: {path}` |
| `ValueError` | Walidacja danych (email, size) | Szczegółowy opis problemu |
| `Exception` | Nieoczekiwany błąd | `Error: {type}: {message}` |

### Slack-specific errors

| Slack error code | Obsługa |
|---|---|
| `invalid_auth` | `PermissionError` — token wygasł/unieważniony |
| `channel_not_found` | Kanał nie istnieje — zwróć komunikat z sugestią |
| `not_in_channel` | Bot nie jest członkiem — zaproś bota |
| `ratelimited` (429) | Czekaj `Retry-After` sekund, retry raz |
| `file_too_large` | Plik > 50 MB — zwróć limit |

### Outlook-specific errors

| Graph API error | Obsługa |
|---|---|
| `InvalidAuthenticationToken` | Token wygasł — auto-refresh |
| `Authorization_RequestDenied` (403) | Brak uprawnień — sprawdź app permissions |
| `MailboxNotFound` (404) | Skrzynka nie istnieje — sprawdź OUTLOOK_SENDER_EMAIL |
| `MessageSizeExceeded` | Załączniki > 25 MB — zwróć limit |
| `InvalidRecipients` | Nieprawidłowe adresy — lista błędnych |

### Retry logic

```python
TRANSIENT_CODES = {500, 502, 503}
MAX_RETRIES = 2
BACKOFF_DELAYS = [1, 3]  # seconds

async def _request_with_retry(client, method, url, **kwargs):
    last_response = None
    for attempt in range(MAX_RETRIES + 1):
        response = await client.request(method, url, **kwargs)
        if response.status_code not in TRANSIENT_CODES:
            return response
        last_response = response
        if attempt < MAX_RETRIES:
            await asyncio.sleep(BACKOFF_DELAYS[attempt])
    return last_response
```

### Slack rate limit handling

```python
if response.status_code == 429:
    retry_after = int(response.headers.get("Retry-After", "5"))
    _log(f"Rate limited. Retrying after {retry_after}s")
    await asyncio.sleep(retry_after)
    response = await client.request(method, url, **kwargs)
```

### Walidacja na granicy (fail-fast)

1. **Email format** — regex check przed wysyłką, lista błędnych adresów w odpowiedzi
2. **File size** — sprawdzenie rozmiaru przed upload/attach (50 MB Slack, 25 MB Outlook)
3. **File existence** — `os.path.isfile()` dla ścieżek lokalnych, HEAD request dla URL
4. **Required targets** — co najmniej jeden z slack_channels/email_recipients w distribute_report
5. **Required env vars** — sprawdzenie na starcie bridge'a, exit(1) jeśli brakuje

## Strategia testowania (Testing Strategy)

### Podejście dualne: testy jednostkowe + testy właściwości

Projekt wymaga dwóch komplementarnych podejść testowych:

1. **Testy jednostkowe (pytest)** — weryfikacja konkretnych przykładów, edge case'ów i warunków błędów
2. **Testy właściwości (Hypothesis)** — weryfikacja uniwersalnych właściwości na losowych danych wejściowych

### Biblioteka property-based testing

**Hypothesis** (Python) — standardowa biblioteka PBT dla Pythona.
- Konfiguracja: minimum 100 iteracji per test (`@settings(max_examples=100)`)
- Każdy test oznaczony komentarzem: `# Feature: slack-outlook-integration, Property {N}: {title}`

### Struktura testów

```
mcp-bridges/
├── slack/
│   ├── mcp_bridge_slack.py
│   └── tests/
│       ├── test_slack_unit.py          # Unit tests
│       └── test_slack_properties.py    # Property-based tests
├── outlook/
│   ├── mcp_bridge_outlook.py
│   └── tests/
│       ├── test_outlook_unit.py        # Unit tests
│       └── test_outlook_properties.py  # Property-based tests
```

### Testy jednostkowe — zakres

**Slack Bridge:**
- Startup z brakującym SLACK_BOT_TOKEN → exit (edge-case 1.3)
- Startup z invalid token → error message (edge-case 1.4)
- send_message do nieistniejącego kanału → error z kodem Slack (edge-case 2.4)
- Rate limit 429 → retry po Retry-After (edge-case 2.5)
- Upload pliku > 50 MB → error (edge-case 3.4)
- Upload z nieistniejącej ścieżki → error (edge-case 3.6)
- list_channels z pustym workspace → sugestia (edge-case 4.4)
- Tool registration — schema validation (examples 2.1, 3.1)

**Outlook Bridge:**
- Startup z brakującymi credentials → exit z listą (edge-case 5.3)
- OAuth token request failure → error z kodem MS (edge-case 5.4)
- Graph API 403/404 → descriptive error (edge-case 6.6)
- Załączniki > 25 MB → error (edge-case 7.4)
- Niedostępny załącznik → error bez wysyłki (edge-case 7.5 — also property 13)
- Tool registration — schema validation (examples 6.1, 7.1)

**Distribute Report:**
- Brak targets (slack_channels i email_recipients puste) → error (edge-case 8.5)
- Wszystkie deliveries failed → error z detalami (edge-case 8.7)
- Quick Suite niedostępny → immediate delivery + warning (edge-case 9.6)
- Niedostępny report_source → error bez prób dostarczenia (also property 15)

### Testy właściwości — mapowanie

Każda właściwość z sekcji Correctness Properties jest implementowana jako JEDEN test Hypothesis:

| Property | Test | Generator |
|---|---|---|
| 1: Credential prefix | `test_credential_prefix_logging` | `st.text(min_size=1)` |
| 2: Response completeness | `test_response_contains_required_fields` | Mock successful API responses |
| 3: Block Kit passthrough | `test_block_kit_json_preserved` | `st.fixed_dictionaries({"blocks": ...})` |
| 4: File content integrity | `test_file_bytes_preserved` | `st.binary(min_size=1, max_size=1024)` |
| 5: Channel data completeness | `test_channel_has_all_fields` | Random channel dicts |
| 6: Filter substring | `test_filter_returns_matching_names` | `st.text()` for filter + channel names |
| 7: Pagination completeness | `test_pagination_collects_all` | `st.integers(1, 1000)` for channel count |
| 8: Limit caps results | `test_limit_caps_channel_count` | `st.integers(1, 1000)` for limit |
| 9: Token auto-refresh | `test_token_refresh_near_expiry` | `st.floats()` for expiry timestamps |
| 10: Email validation | `test_invalid_emails_rejected` | `st.emails()` + `st.text()` mix |
| 11: HTML content type | `test_html_body_sets_content_type` | `st.text()` for HTML body |
| 12: Base64 round-trip | `test_base64_roundtrip` | `st.binary(min_size=1, max_size=10000)` |
| 13: Invalid attachments block send | `test_invalid_attachments_prevent_send` | Lists with mix of valid/invalid paths |
| 14: MIME type detection | `test_mime_type_from_extension` | Filenames with known extensions |
| 15: Report source validation first | `test_invalid_source_blocks_delivery` | Invalid paths/URLs |
| 16: All targets attempted | `test_all_targets_receive_attempt` | `st.lists(st.text())` for channels/emails |
| 17: Summary accuracy | `test_summary_counts_match` | Random success/failure combinations |
| 18: Cron to human-readable | `test_cron_to_readable` | Valid cron expressions |
| 19: Log prefix | `test_log_prefix_correct` | Random API call scenarios |
| 20: Timeout config | `test_timeout_from_env` | `st.integers(1, 300)` for timeout values |
| 21: Retry backoff | `test_retry_with_backoff` | Sequences of 5xx responses |

### Zależności testowe

```
pip install pytest hypothesis httpx-mock
```

### Uruchomienie testów

```bash
# Unit tests
pytest mcp-bridges/slack/tests/test_slack_unit.py -v
pytest mcp-bridges/outlook/tests/test_outlook_unit.py -v

# Property tests
pytest mcp-bridges/slack/tests/test_slack_properties.py -v
pytest mcp-bridges/outlook/tests/test_outlook_properties.py -v

# All tests
pytest mcp-bridges/slack/tests/ mcp-bridges/outlook/tests/ -v
```
