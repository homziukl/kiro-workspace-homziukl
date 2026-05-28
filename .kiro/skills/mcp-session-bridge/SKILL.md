---
name: "MCP Session Bridge"
version: "2.0.0"
description: "Tworzenie MCP servers typu bridge — łączenie z chronionymi stronami/API używając aktywnej sesji użytkownika (cookies, tokeny, Kerberos/SSO). Obsługuje zarówno JSON API jak i strony SSR (HTML parsing). Odpowiednik Tampermonkey ale dla Kiro."
tags:
  - mcp
  - session
  - bridge
  - api
  - authentication
  - scraping
  - automation
  - kerberos
  - sso
  - html-parsing
---

# MCP Session Bridge

## Kiedy używać
- Kiro ma łączyć się ze stroną/aplikacją wymagającą logowania
- Użytkownik jest już zalogowany w przeglądarce i chce żeby Kiro działał na jego sesji
- Pobieranie danych z chronionych API bez kluczy API (na sesji użytkownika)
- Automatyzacja operacji na stronach z kontrolą dostępu (w tym korporacyjne SSO/Kerberos)
- Strony SSR (server-side rendered) gdzie dane są w HTML, nie w JSON API
- Korporacyjne narzędzia wewnętrzne z autentykacją Kerberos/SAML/SSO
- Zastąpienie ręcznego kopiowania danych ze stron do Kiro

## Koncepcja
MCP Session Bridge to lokalny serwer MCP który działa jako pośrednik między Kiro a chronionym API/stroną.
Użytkownik dostarcza dane sesji (cookies/tokeny z F12), a MCP server używa ich do odpytywania
strony/API w imieniu użytkownika. Kiro wywołuje narzędzia MCP, MCP server dodaje nagłówki autoryzacji
i przekazuje requesty do docelowego serwisu.

```
Kiro IDE → MCP Server (localhost) → Chroniona strona/API (z tokenem użytkownika)
```

## Dwa tryby pracy

### Tryb 1: JSON API (strona ma XHR/Fetch requesty)
- F12 → Sieć → filtr Pobieranie/XHR → widać requesty JSON
- MCP odpytuje API i zwraca JSON bezpośrednio

### Tryb 2: HTML Scraping / SSR (strona NIE ma XHR — tylko HTML/CSS/JS)
- F12 → Sieć → brak XHR, dane są wbudowane w HTML
- MCP pobiera stronę HTML i parsuje dane z DOM (BeautifulSoup)
- Typowe dla korporacyjnych narzędzi wewnętrznych (SSO/Kerberos)
- URL z query params = de facto API, tylko zwraca HTML zamiast JSON

## Instrukcje

### Krok 1: Pozyskanie danych sesji z przeglądarki (F12)

#### Firefox (polskie menu):
1. Otwórz stronę docelową, zaloguj się
2. F12 → zakładka **Sieć**
3. Odśwież stronę (F5)
4. Jeśli widzisz requesty XHR/JSON → Tryb 1 (JSON API)
5. Jeśli widzisz tylko HTML/CSS/JS → Tryb 2 (HTML Scraping)
6. Kliknij na główny request (pierwszy HTML) → zakładka **Cookies** → zanotuj nazwy cookies
7. Prawym klikiem na request → **Kopiuj** → **Kopiuj jako cURL (Windows)**
8. Wklej do Kiro (zamaskuj wrażliwe tokeny jeśli udostępniasz publicznie)

#### Szukanie ukrytego API (zanim przejdziesz do HTML scraping):
1. F12 → **Sieć** → filtr **Wszystko** (nie tylko XHR)
2. Odśwież stronę → szukaj requestów z typem `json`, `fetch`
3. W polu filtra wpisz: `json` albo `api` albo `graphql`
4. F12 → **Konsola** → wpisz: `Object.keys(window).filter(k => k.startsWith('__'))`
5. F12 → **Inspektor** → Ctrl+F → szukaj `application/json` lub `window.__`

### Krok 2: Identyfikacja wzorca autoryzacji

#### Typy autoryzacji (szukaj w nagłówkach cURL):

| Nagłówek | Typ | Trwałość | Typowe dla |
|----------|-----|----------|------------|
| `Cookie: session=...` | Cookie sesyjne | Godziny-dni | Większość stron |
| `Authorization: Bearer eyJ...` | JWT Token | Minuty-godziny | REST API |
| `Cookie: JSESSIONID=...` | Java session | Godziny | Korporacyjne Java apps |
| `Cookie: mid=...` + wiele cookies | Kerberos/SSO session | Godziny | Korporacyjne narzędzia wewnętrzne |
| `X-API-Key: xxx` | Klucz API | Stały | Publiczne API |
| `X-CSRF-Token: xxx` | CSRF token | Per-request | Formularze |
| `Authorization: Basic base64...` | Basic Auth | Stały | Legacy systemy |

#### Kerberos/SSO (korporacyjne narzędzia — NAJCZĘSTSZY PRZYPADEK)

Korporacyjne narzędzia wewnętrzne (np. systemy logistyczne, CRM, panele zarządzania)
zazwyczaj używają Kerberos/SSO/SAML. Rozpoznajesz to po:

- Redirect do `sentry.*.com/SSO/redirect` lub `login.microsoftonline.com` lub `idp.*.com`
- Wiele cookies naraz (nie jeden token, a 5-15 cookies)
- Parametry w URL: `response_type=id_token`, `acr_values=kerberos`, `scope=openid`
- Nagłówki: `sentry_handler_version`, `TomcatSSOFilter`

**Jak to obsłużyć:**
- Kopiujesz WSZYSTKIE cookies z F12 (cały nagłówek Cookie)
- Wklejasz jako jedną wartość env var `BRIDGE_COOKIE`
- Sesja trwa dopóki jest aktywna w przeglądarce (zazwyczaj 8-12h)
- Po wygaśnięciu: zaloguj się ponownie w przeglądarce → skopiuj nowe cookies

### Krok 3: Struktura MCP Session Bridge Server

#### Template A: JSON API (strona ma XHR)

```python
"""MCP Session Bridge — JSON API mode.

Łączy Kiro z chronionym JSON API używając sesji użytkownika.
"""

import asyncio
import json
import os
from typing import Any

import httpx
from mcp.server import Server
from mcp.types import TextContent, Tool
import mcp.server.stdio

BASE_URL = os.getenv("BRIDGE_BASE_URL", "https://app.example.com")
REQUEST_TIMEOUT = 30

app = Server("session-bridge")


def _get_headers() -> dict[str, str]:
    """Build request headers with auth credentials from env vars."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
    }
    if os.getenv("BRIDGE_COOKIE"):
        headers["Cookie"] = os.getenv("BRIDGE_COOKIE")
    if os.getenv("BRIDGE_BEARER_TOKEN"):
        headers["Authorization"] = f"Bearer {os.getenv('BRIDGE_BEARER_TOKEN')}"
    return headers


async def _api_request(
    method: str,
    endpoint: str,
    params: dict | None = None,
    body: dict | None = None,
) -> dict[str, Any]:
    """Execute HTTP request to JSON API."""
    url = f"{BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, verify=True) as client:
        response = await client.request(
            method=method, url=url, headers=_get_headers(),
            params=params, json=body,
        )
        if response.status_code == 401:
            return {"error": "Sesja wygasła. Skopiuj nowe cookies z F12."}
        if response.status_code == 403:
            return {"error": "Brak dostępu. Sprawdź uprawnienia."}
        response.raise_for_status()
        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type:
            return response.json()
        return {"text": response.text[:2000], "status": response.status_code}


@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="get-data",
            description="Pobierz dane z endpointu GET.",
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {"type": "string", "description": "Ścieżka API"},
                    "params": {"type": "object", "description": "Query params (opcjonalne)"},
                },
                "required": ["endpoint"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict):
    try:
        result = await _api_request("GET", arguments["endpoint"], params=arguments.get("params"))
        return [TextContent(type="text", text=json.dumps(result, indent=2, ensure_ascii=False))]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {e}")]


async def main():
    async with mcp.server.stdio.stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
```

#### Template B: HTML Scraping / SSR (strona NIE ma XHR — KERBEROS/SSO)

```python
"""MCP Session Bridge — HTML Scraping mode.

Łączy Kiro z korporacyjną stroną SSR (server-side rendered)
używając cookies z aktywnej sesji Kerberos/SSO.
Dane są parsowane z HTML (BeautifulSoup).
"""

import asyncio
import json
import os
import sys
from typing import Any
from urllib.parse import urlencode

import httpx
from bs4 import BeautifulSoup
from mcp.server import Server
from mcp.types import TextContent, Tool
import mcp.server.stdio

BASE_URL = os.getenv("BRIDGE_BASE_URL", "https://tool.example.com")
REQUEST_TIMEOUT = 30

app = Server("session-bridge-ssr")


def _get_headers() -> dict[str, str]:
    """Build headers mimicking browser request with SSO cookies."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "pl,en-US;q=0.7,en;q=0.3",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }
    if os.getenv("BRIDGE_COOKIE"):
        headers["Cookie"] = os.getenv("BRIDGE_COOKIE")
    return headers


async def _fetch_page(path: str, params: dict | None = None) -> BeautifulSoup:
    """Fetch HTML page and return parsed DOM."""
    url = f"{BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    async with httpx.AsyncClient(
        timeout=REQUEST_TIMEOUT,
        verify=True,
        follow_redirects=True,  # SSO often redirects multiple times
        max_redirects=10,
    ) as client:
        response = await client.get(url, headers=_get_headers(), params=params)

        if response.status_code == 401 or "SSO/redirect" in str(response.url):
            raise PermissionError(
                "Sesja SSO wygasła. Zaloguj się ponownie w przeglądarce, "
                "skopiuj nowe cookies z F12 → Sieć → Cookies i zaktualizuj BRIDGE_COOKIE."
            )
        if response.status_code == 403:
            raise PermissionError("Brak dostępu do tego zasobu.")

        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")


def _extract_table(soup: BeautifulSoup, table_selector: str = "table") -> list[dict]:
    """Extract data from HTML table into list of dicts."""
    table = soup.select_one(table_selector)
    if not table:
        return []

    headers = [th.get_text(strip=True) for th in table.select("thead th, tr:first-child th")]
    if not headers:
        # Fallback: use first row as headers
        first_row = table.select_one("tr")
        if first_row:
            headers = [td.get_text(strip=True) for td in first_row.select("td, th")]

    rows = []
    for tr in table.select("tbody tr, tr")[1:]:  # Skip header row
        cells = [td.get_text(strip=True) for td in tr.select("td")]
        if cells and len(cells) == len(headers):
            rows.append(dict(zip(headers, cells)))
    return rows


def _extract_text_blocks(soup: BeautifulSoup, selector: str) -> list[str]:
    """Extract text content from matching elements."""
    return [el.get_text(strip=True) for el in soup.select(selector) if el.get_text(strip=True)]


def _extract_key_value_pairs(soup: BeautifulSoup) -> dict[str, str]:
    """Extract key-value pairs from common HTML patterns (dt/dd, label/value, th/td)."""
    pairs = {}

    # Pattern: <dt>Key</dt><dd>Value</dd>
    for dt in soup.select("dt"):
        dd = dt.find_next_sibling("dd")
        if dd:
            pairs[dt.get_text(strip=True)] = dd.get_text(strip=True)

    # Pattern: <label>Key</label><span>Value</span>
    for label in soup.select("label"):
        value_el = label.find_next_sibling()
        if value_el:
            pairs[label.get_text(strip=True)] = value_el.get_text(strip=True)

    return pairs


# === TOOLS ===

@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="fetch-page",
            description="Pobierz stronę HTML i wyciągnij dane. Zwraca tekst, tabele lub pary klucz-wartość.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Ścieżka strony (np. /dashboard, /orders?status=open)"
                    },
                    "extract": {
                        "type": "string",
                        "enum": ["tables", "text", "key-value", "raw-html", "all"],
                        "description": "Co wyciągnąć: tables, text, key-value, raw-html, all",
                        "default": "all"
                    },
                    "selector": {
                        "type": "string",
                        "description": "CSS selector do zawężenia (opcjonalny, np. '#main-content', '.data-table')"
                    },
                    "params": {
                        "type": "object",
                        "description": "Query parameters (opcjonalne)",
                        "additionalProperties": {"type": "string"},
                    },
                },
                "required": ["path"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict):
    try:
        if name == "fetch-page":
            soup = await _fetch_page(arguments["path"], arguments.get("params"))

            # Narrow down to selector if provided
            if arguments.get("selector"):
                target = soup.select_one(arguments["selector"])
                if not target:
                    return [TextContent(type="text", text=f"Selector '{arguments['selector']}' not found on page.")]
                soup = target

            extract_mode = arguments.get("extract", "all")
            result = {}

            if extract_mode in ("tables", "all"):
                result["tables"] = _extract_table(soup)
            if extract_mode in ("text", "all"):
                result["text"] = _extract_text_blocks(soup, "p, h1, h2, h3, h4, span, div")[:50]
            if extract_mode in ("key-value", "all"):
                result["key_value"] = _extract_key_value_pairs(soup)
            if extract_mode == "raw-html":
                result["html"] = str(soup)[:5000]

            return [TextContent(type="text", text=json.dumps(result, indent=2, ensure_ascii=False))]

        return [TextContent(type="text", text=f"Unknown tool: {name}")]

    except PermissionError as e:
        return [TextContent(type="text", text=f"AUTH ERROR: {e}")]
    except httpx.ConnectError:
        return [TextContent(type="text", text=f"Connection failed: {BASE_URL}")]
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {type(e).__name__}: {e}")]


async def main():
    async with mcp.server.stdio.stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
```

### Krok 4: Konfiguracja w Kiro

Dodaj do `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "nazwa-serwisu": {
      "command": "python",
      "args": ["sciezka/do/mcp_bridge_nazwa.py"],
      "env": {
        "BRIDGE_BASE_URL": "https://tool.example.com",
        "BRIDGE_COOKIE": "WKLEJ_WSZYSTKIE_COOKIES_Z_F12"
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

Dla Kerberos/SSO: wklej CAŁY nagłówek Cookie (wszystkie cookies naraz, oddzielone `;`).

### Krok 5: Dodawanie specyficznych tools

Generyczny `fetch-page` działa, ale lepsze są specyficzne tools per widok/raport:

```python
Tool(
    name="pobierz-raport-exsd",
    description="Pobierz raport ExSD z work pools i process paths.",
    inputSchema={
        "type": "object",
        "properties": {
            "site_code": {"type": "string", "description": "Kod lokalizacji (np. KTW3)"},
            "date_range": {"type": "string", "enum": ["today", "plus_minus_1_day", "this_week"]},
            "work_pools": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Lista work pools do filtrowania"
            },
        },
        "required": ["site_code"],
    },
)
```

### Krok 6: Obsługa wygasania sesji Kerberos/SSO

Sesje korporacyjne wygasają po 8-12h. Strategie:

**A) Ręczna wymiana cookies (najprostsza, zalecana dla SSO):**
1. MCP zwraca "Sesja SSO wygasła"
2. Użytkownik loguje się ponownie w przeglądarce
3. F12 → Sieć → klik na request → Cookies → kopiuje nowe cookies
4. Aktualizuje `BRIDGE_COOKIE` w `.kiro/settings/mcp.json`
5. Restartuje MCP server (Kiro robi to automatycznie po zmianie config)

**B) browser-cookie3 (automatyczna, Firefox/Chrome):**
```python
import browser_cookie3

def _get_browser_cookies(domain: str) -> str:
    """Extract cookies from Firefox for given domain."""
    try:
        cj = browser_cookie3.firefox(domain_name=domain)
        return "; ".join(f"{c.name}={c.value}" for c in cj)
    except Exception:
        return ""
```

**C) Detekcja wygaśnięcia (w _fetch_page):**
Już wbudowana w template B — sprawdza redirect do SSO i status 401.

## Workflow tworzenia nowego MCP Bridge

1. Użytkownik otwiera stronę w przeglądarce, loguje się
2. F12 → Sieć → sprawdź czy są XHR/JSON requesty
   - **Tak** → Tryb A (JSON API) — kopiuj cURL z XHR requestu
   - **Nie** → Tryb B (HTML Scraping) — kopiuj cURL z głównego HTML requestu
3. Wyciągnij z cURL: base URL, cookies, endpointy
4. Stwórz plik `mcp_bridge_NAZWA.py` z odpowiedniego template (A lub B)
5. Dla HTML Scraping: zidentyfikuj strukturę danych na stronie (tabele, listy, pary klucz-wartość)
6. Zamień generyczne tools na specyficzne per widok/raport
7. Dodaj konfigurację do `.kiro/settings/mcp.json` z cookies w env var
8. Zainstaluj zależności: `pip install mcp httpx beautifulsoup4`
9. Przetestuj: uruchom server, wywołaj tool z Kiro
10. Dodaj obsługę wygasania sesji

## Rozpoznawanie typu strony

| Cecha | JSON API (Tryb A) | HTML SSR (Tryb B) |
|-------|-------------------|-------------------|
| F12 → Sieć → XHR | Widać requesty JSON | Brak lub tylko HTML |
| Dane w odpowiedzi | JSON `{"data": [...]}` | HTML `<table>...</table>` |
| Autentykacja | Bearer token / API key | Cookies (często Kerberos/SSO) |
| URL pattern | `/api/v1/resource` | `/Page?param=value` |
| Content-Type | `application/json` | `text/html` |
| Typowe dla | SPA (React, Vue, Angular) | Korporacyjne narzędzia, legacy apps |
| Zależności Python | `httpx` | `httpx` + `beautifulsoup4` |

## Kerberos/SSO — szczegóły

Korporacyjne narzędzia wewnętrzne najczęściej używają Kerberos/SSO/SAML.
Rozpoznajesz to po:

- Redirect do `sentry.*.com/SSO/redirect`, `login.microsoftonline.com`, `idp.*.com`
- Parametry URL: `response_type=id_token`, `acr_values=kerberos`, `scope=openid`
- Wiele cookies naraz (5-15 cookies, nie jeden token)
- Nagłówki: `sentry_handler_version`, `TomcatSSOFilter`, `X-Amz-*`
- Strona jest SSR (server-side rendered) — dane w HTML, nie w JSON

**Kluczowe zasady dla Kerberos/SSO:**
- Kopiuj WSZYSTKIE cookies, nie tylko jeden — SSO wymaga zestawu cookies
- Sesja trwa 8-12h (zależy od konfiguracji IdP)
- Po wygaśnięciu: zaloguj się ponownie → skopiuj nowe cookies
- `follow_redirects=True` w httpx — SSO robi wiele redirectów
- `max_redirects=10` — SSO chain może mieć 3-5 redirectów

## Bezpieczeństwo

- NIGDY nie commituj cookies/tokenów do git — używaj env vars
- Dodaj `mcp_bridge_*.py` do `.gitignore` jeśli zawiera hardcoded tokeny
- Tokeny sesyjne wygasają — to feature, nie bug (ogranicza okno ataku)
- Używaj `verify=True` w httpx (walidacja SSL)
- Ogranicz scope tools do minimum potrzebnego (least privilege)
- Loguj operacje do stderr (nie stdout — to transport MCP)
- Korporacyjne cookies dają pełny dostęp do konta — traktuj jak hasło

## Anty-wzorce

- Hardcoding cookies w kodzie — używaj env vars
- Jeden mega-tool "zrób wszystko" — dziel na specyficzne tools per widok
- Brak obsługi 401/redirect do SSO — sesja wygaśnie, tool musi to komunikować
- Brak timeout — request może wisieć w nieskończoność
- Ignorowanie rate limiting — zbyt szybkie requesty = ban/alert security
- Stdout logging — crashuje MCP transport, używaj stderr
- Parsowanie HTML regex-em — używaj BeautifulSoup, HTML nie jest regularny
- Brak `follow_redirects=True` dla SSO — request się nie powiedzie

## Zależności

```
pip install mcp httpx beautifulsoup4 python-dotenv
# Opcjonalnie:
pip install browser-cookie3  # automatyczne cookies z przeglądarki
pip install lxml             # szybszy parser HTML (zamiast html.parser)
```

## Porównanie z Tampermonkey

| Aspekt | Tampermonkey | MCP Session Bridge |
|--------|-------------|-------------------|
| Środowisko | Przeglądarka | Kiro IDE (localhost) |
| Dostęp do sesji | Automatyczny (cookies) | Ręczny (kopiuj z F12) lub browser-cookie3 |
| Trigger | Zdarzenia DOM | Wywołanie tool przez Kiro |
| Output | Modyfikacja strony | Dane JSON/tekst do Kiro |
| AI integration | Brak | Natywna — Kiro używa tools |
| Wielokrotne strony | Osobny skrypt per strona | Osobny MCP server per strona |
| SSR/HTML parsing | Natywny (DOM API) | BeautifulSoup (Python) |
| Kerberos/SSO | Automatyczny (przeglądarka) | Cookies z F12 |


## Auto-Cookie z przeglądarki (ZALECANE — domyślny wzorzec)

Zamiast ręcznie kopiować cookies z F12, MCP bridge automatycznie pobiera je z Firefoxa
za pomocą biblioteki `browser-cookie3`. Użytkownik musi być zalogowany w przeglądarce —
MCP server sam wyciągnie aktualne cookies.

### Implementacja auto-cookie

```python
def _get_cookies_from_browser(domain: str) -> str:
    """Auto-fetch cookies from Firefox for given domain."""
    try:
        import browser_cookie3
        from urllib.parse import urlparse
        cj = browser_cookie3.firefox(domain_name=domain)
        cookie_str = "; ".join(f"{c.name}={c.value}" for c in cj)
        if cookie_str:
            print(f"[bridge] Auto-loaded {len(cookie_str.split(';'))} cookies from Firefox", file=sys.stderr)
        return cookie_str
    except Exception as e:
        print(f"[bridge] browser-cookie3 failed: {e}", file=sys.stderr)
        return ""


def _get_cookies() -> str:
    """Get cookies: prefer env var, fallback to auto-fetch from Firefox."""
    env_cookie = os.getenv("BRIDGE_COOKIE", "")
    if env_cookie and env_cookie != "auto":
        return env_cookie
    return _get_cookies_from_browser("amazon.com")  # zmień domenę
```

### Konfiguracja w mcp.json z auto-cookie

```json
{
  "mcpServers": {
    "nazwa-serwisu": {
      "command": "python",
      "args": ["mcp_bridge_nazwa.py"],
      "env": {
        "BRIDGE_BASE_URL": "https://tool.example.com",
        "BRIDGE_COOKIE": "auto"
      }
    }
  }
}
```

Wartość `"auto"` w `BRIDGE_COOKIE` oznacza: pobierz cookies automatycznie z Firefoxa.
Jeśli podasz prawdziwe cookies — zostaną użyte zamiast auto-fetch.

### Wymagania
- Firefox musi być zainstalowany i użytkownik musi być zalogowany na docelowej stronie
- `pip install browser-cookie3` (+ `shadowcopy`, `pycryptodomex` — instalują się automatycznie)
- Firefox nie może być otwarty z zablokowanym profilem (rzadki edge case)

### Obsługiwane przeglądarki
- `browser_cookie3.firefox()` — Firefox (zalecany)
- `browser_cookie3.chrome()` — Chrome/Chromium
- `browser_cookie3.edge()` — Microsoft Edge
- `browser_cookie3.opera()` — Opera

### Kiedy auto-cookie nie zadziała
- Przeglądarka nie jest zainstalowana
- Użytkownik nie jest zalogowany na stronie
- Profil przeglądarki jest zaszyfrowany/zablokowany
- Cookies wygasły (trzeba odświeżyć stronę w przeglądarce)

W takich przypadkach fallback: ręczne wklejenie cookies z F12 do env var.


## Auto-Refresh SSO z Playwright (STANDARD — domyślny wzorzec)

Problem: tokeny SSO (np. `amzn_sso_token`) wygasają co 10-15 minut.
Rozwiązanie: Playwright w tle odwiedza strony co 10 minut, utrzymując sesję SSO aktywną.

### Wspólny moduł `mcp-bridges/shared/cookie_refresher.py`

```python
from cookie_refresher import CookieRefresher

refresher = CookieRefresher(
    urls=["https://tool.example.com/"],  # strony do odświeżania
    interval_minutes=10,                  # co ile minut
    log_prefix="[my-bridge-refresh]",
)
await refresher.start()   # uruchom w tle
# ... MCP server działa ...
await refresher.stop()    # cleanup przy zamknięciu
```

### Integracja z MCP bridge (entry point)

```python
_refresher = None

async def main():
    global _refresher
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "shared"))
        from cookie_refresher import CookieRefresher
        _refresher = CookieRefresher(
            urls=["https://tool.example.com/"],
            interval_minutes=10,
        )
        await _refresher.start()
    except Exception as e:
        print(f"Cookie refresher not available: {e}", file=sys.stderr)

    try:
        async with mcp.server.stdio.stdio_server() as (read, write):
            await app.run(read, write, app.create_initialization_options())
    finally:
        if _refresher:
            await _refresher.stop()
```

### Jak to działa
1. MCP bridge startuje → uruchamia CookieRefresher w tle
2. Refresher co 10 min otwiera headless Firefox (Playwright)
3. Ładuje cookies z browser-cookie3 do Playwright context
4. Odwiedza docelowe URL-e → SSO odświeża tokeny server-side
5. Gdy MCP bridge robi request → browser-cookie3 czyta świeże cookies

### Wymagania
```
pip install playwright browser-cookie3
playwright install firefox
```

### Konfiguracja interwału
Env var `COOKIE_REFRESH_INTERVAL` (minuty, domyślnie 10):
```json
"env": {
    "COOKIE_REFRESH_INTERVAL": "10"
}
```

### Kiedy auto-refresh nie pomoże
- Sesja Kerberos wygasła całkowicie (wymaga ponownego logowania z MFA)
- Firefox nie jest uruchomiony / profil zablokowany
- VPN rozłączony
