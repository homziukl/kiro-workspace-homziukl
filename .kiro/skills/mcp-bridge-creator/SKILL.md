---
name: "MCP Bridge Creator"
version: "1.0.0"
description: "Kompletny guide do budowy MCP Session Bridge — od analizy API do działającego serwera MCP, bazujący na wzorcach 10 istniejących bridge'ów"
tags:
  - mcp
  - bridge
  - api-integration
  - session
  - automation
---

# MCP Bridge Creator

## Kiedy używać
- Tworzysz nowy MCP bridge do połączenia Kiro z zewnętrznym API/systemem
- Chcesz zintegrować chronioną stronę/API używając aktywnej sesji użytkownika
- Potrzebujesz template do szybkiego scaffoldu bridge'a
- Debugujesz istniejący bridge (cookie expiration, timeouts, auth)

## Instrukcje

### Architektura MCP Bridge

Każdy bridge to Python script działający jako MCP server via stdio:

```
Kiro IDE ←→ MCP stdio ←→ Python Bridge ←→ httpx ←→ External API
```

Kluczowe elementy:
1. **Entry point**: `mcp_bridge_{name}.py` — główny plik
2. **Server**: `mcp.server.Server("{name}-bridge")`
3. **Tools**: `@app.list_tools()` i `@app.call_tool()`
4. **HTTP client**: `httpx.AsyncClient` z cookies
5. **Config**: env vars (`{NAME}_BASE_URL`, `{NAME}_TIMEOUT`)

### Wzorce auth (z analizy 10 bridge'ów)

| Wzorzec | Bridge'e | Implementacja |
|---------|----------|---------------|
| Cookie (browser-cookie3) | bmi, fclm, rodeo, rainbow | Auto-pobieranie z Firefox/Chrome |
| Cookie (Playwright refresh) | shared/cookie_refresher | Headless browser odświeża sesję |
| JWT token (auto-refresh) | engage, policy | Token z 45min TTL, auto-rotation |
| OAuth2 (client credentials) | outlook | Microsoft Graph API, tenant config |
| Cookie + custom token | slack | Enterprise Slack: cookie + xoxc token |

### Template: REST API Bridge

```python
"""MCP Session Bridge — {ServiceName}.

Auth: cookies auto-pobierane z Firefox (browser-cookie3).
Uruchomienie: python mcp_bridge_{name}.py
Zależności: pip install mcp httpx browser-cookie3
"""
import asyncio, json, os, sys
from typing import Any
import httpx
from mcp.server import Server
from mcp.types import TextContent, Tool
import mcp.server.stdio

BASE_URL = os.getenv("{NAME}_BASE_URL", "https://example.com")
REQUEST_TIMEOUT = int(os.getenv("{NAME}_TIMEOUT", "30"))
app = Server("{name}-bridge")

def _log(msg: str) -> None:
    print(f"[{name}-bridge] {msg}", file=sys.stderr)

# Cookie management
ESSENTIAL_COOKIE_NAMES = {"JSESSIONID", "session_token"}

def _load_cookies() -> dict[str, str]:
    import browser_cookie3
    jar = browser_cookie3.firefox(domain_name="example.com")
    return {c.name: c.value for c in jar if c.name in ESSENTIAL_COOKIE_NAMES}

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(name="search", description="Search for items",
             inputSchema={"type": "object", "properties": {
                 "query": {"type": "string", "description": "Search query"}
             }, "required": ["query"]}),
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    cookies = _load_cookies()
    async with httpx.AsyncClient(base_url=BASE_URL, cookies=cookies,
                                  timeout=REQUEST_TIMEOUT) as client:
        if name == "search":
            resp = await client.get("/api/search", params={"q": arguments["query"]})
            resp.raise_for_status()
            return [TextContent(type="text", text=json.dumps(resp.json(), indent=2))]
    return [TextContent(type="text", text=f"Unknown tool: {name}")]

async def main():
    async with mcp.server.stdio.stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
```

### Konfiguracja mcp.json

```json
{
  "mcpServers": {
    "{name}-bridge": {
      "command": "python",
      "args": ["mcp-bridges/{name}/mcp_bridge_{name}.py"],
      "disabled": true,
      "env": {
        "{NAME}_BASE_URL": "https://example.com",
        "{NAME}_TIMEOUT": "30"
      }
    }
  }
}
```

### Testowanie

Wzorzec test file: `mcp-bridges/{name}/_test_{name}_manual.py`

```python
"""Manual test — run outside MCP to verify API connectivity."""
import asyncio, json
from mcp_bridge_{name} import _load_cookies
import httpx

async def test():
    cookies = _load_cookies()
    async with httpx.AsyncClient(base_url="https://example.com",
                                  cookies=cookies, timeout=30) as client:
        resp = await client.get("/api/health")
        print(f"Status: {resp.status_code}")
        print(json.dumps(resp.json(), indent=2))

asyncio.run(test())
```

### Troubleshooting

| Problem | Przyczyna | Rozwiązanie |
|---------|-----------|-------------|
| 401/403 po kilku minutach | Cookie wygasło | Użyj CookieRefresher z shared/ |
| Cookie za duże (>4KB) | Za dużo cookies | Filtruj ESSENTIAL_COOKIE_NAMES |
| Timeout na dużych zapytaniach | Domyślny timeout za krótki | Zwiększ `{NAME}_TIMEOUT` |
| SSO redirect loop | Brak SSO cookie | Zaloguj się w przeglądarce najpierw |
| CORS errors | Bridge nie jest przeglądarką | httpx nie ma CORS — to problem inny |
| Rate limiting | Za dużo requestów | Dodaj retry z exponential backoff |

## Przykłady

### REST Bridge (wzorzec BMI/FCLM/Rodeo)
- Cookie-based auth z browser-cookie3
- GET/POST endpoints z JSON body
- Site-specific URL configuration
- Referencja: `mcp-bridges/bmi/`, `mcp-bridges/fclm/`, `mcp-bridges/rodeo/`

### GraphQL Bridge (wzorzec Engage/Policy)
- JWT token z auto-refresh (45min TTL)
- GraphQL queries z variables
- AppSync endpoint
- Referencja: `mcp-bridges/engage/`, `mcp-bridges/policy/`

### OAuth Bridge (wzorzec Outlook)
- OAuth2 client credentials flow
- Microsoft Graph API
- Tenant/client_id/secret configuration
- Referencja: `mcp-bridges/outlook/`

### Messaging Bridge (wzorzec Slack)
- Cookie + xoxc token
- Enterprise workspace configuration
- Long-running connections
- Referencja: `mcp-bridges/slack/`

## Anty-wzorce
- **Hardcoded cookies** — nigdy nie wklejaj cookies do kodu; użyj browser-cookie3 lub env vars
- **Brak timeout** — zawsze ustawiaj timeout na httpx client (domyślnie 30s)
- **Stdout logging** — stdout to MCP transport; loguj TYLKO na stderr (`print(..., file=sys.stderr)`)
- **Brak error handling** — zawsze obsługuj `httpx.HTTPStatusError` i zwracaj czytelny komunikat
- **Zbyt szerokie cookies** — filtruj do ESSENTIAL_COOKIE_NAMES, nie wysyłaj wszystkich cookies
- **Brak disabled=true w mcp.json** — nowe bridge'e powinny startować jako disabled
