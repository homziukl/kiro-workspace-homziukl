---
name: "MCP Session Bridge Advanced"
version: "1.0.0"
description: "Zaawansowane wzorce sesji MCP: CookieRefresher (Playwright), JWT refresh, Kerberos/SSO, rate limiting, retry, multi-site, cookie size management"
tags:
  - mcp
  - session
  - playwright
  - authentication
  - advanced
---

# MCP Session Bridge Advanced

## Kiedy używać
- Sesja cookie wygasa zbyt szybko i potrzebujesz auto-refresh
- Integrujesz system z Kerberos/SSO authentication
- Potrzebujesz rate limiting i retry logic w bridge'u
- Bridge obsługuje wiele site'ów/instancji jednocześnie
- Cookies przekraczają limit 4KB i trzeba zarządzać rozmiarem

## Instrukcje

### CookieRefresher (Playwright)

Shared utility w `mcp-bridges/shared/cookie_refresher.py` — headless browser odświeża sesję:

```python
from playwright.async_api import async_playwright

class CookieRefresher:
    def __init__(self, login_url: str, domain: str, refresh_interval: int = 300):
        self.login_url = login_url
        self.domain = domain
        self.refresh_interval = refresh_interval  # seconds
        self._cookies = {}
        self._browser = None

    async def start(self):
        """Start headless browser and login."""
        pw = await async_playwright().start()
        self._browser = await pw.chromium.launch(headless=True)
        context = await self._browser.new_context()
        page = await context.new_page()
        await page.goto(self.login_url)
        # Wait for SSO redirect to complete
        await page.wait_for_url(f"*{self.domain}*", timeout=30000)
        self._cookies = {c['name']: c['value']
                         for c in await context.cookies()
                         if self.domain in c.get('domain', '')}

    async def refresh(self):
        """Refresh cookies by navigating to login URL."""
        if self._browser:
            context = self._browser.contexts[0]
            page = context.pages[0]
            await page.reload()
            self._cookies = {c['name']: c['value']
                             for c in await context.cookies()
                             if self.domain in c.get('domain', '')}

    @property
    def cookies(self) -> dict[str, str]:
        return self._cookies.copy()

    async def stop(self):
        if self._browser:
            await self._browser.close()
```

### JWT Token Auto-Refresh

Wzorzec z bridge'ów Engage/Policy — token z konfigurowalnym TTL:

```python
import time

class TokenManager:
    def __init__(self, token_url: str, refresh_before: int = 300):
        self._token = None
        self._expires_at = 0
        self.token_url = token_url
        self.refresh_before = refresh_before  # refresh N seconds before expiry

    async def get_token(self, client: httpx.AsyncClient) -> str:
        if time.time() > (self._expires_at - self.refresh_before):
            await self._refresh(client)
        return self._token

    async def _refresh(self, client: httpx.AsyncClient):
        resp = await client.post(self.token_url, json={"grant_type": "refresh"})
        data = resp.json()
        self._token = data["access_token"]
        self._expires_at = time.time() + data.get("expires_in", 2700)
```

### Rate Limiting i Retry

```python
import asyncio
from functools import wraps

class RateLimiter:
    def __init__(self, max_requests: int = 10, window: float = 1.0):
        self.semaphore = asyncio.Semaphore(max_requests)
        self.window = window

    async def acquire(self):
        await self.semaphore.acquire()
        asyncio.get_event_loop().call_later(self.window, self.semaphore.release)

async def retry_with_backoff(func, max_retries=3, base_delay=1.0):
    for attempt in range(max_retries):
        try:
            return await func()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:  # Rate limited
                delay = base_delay * (2 ** attempt)
                await asyncio.sleep(delay)
            elif e.response.status_code >= 500:  # Server error
                delay = base_delay * (2 ** attempt)
                await asyncio.sleep(delay)
            else:
                raise
    raise Exception(f"Max retries ({max_retries}) exceeded")
```

### Multi-Site Configuration

```python
SITES = {
    "site1": {"base_url": "https://site1.example.com", "code": "S1"},
    "site2": {"base_url": "https://site2.example.com", "code": "S2"},
}

def get_site_config(site_code: str) -> dict:
    site = SITES.get(site_code)
    if not site:
        available = ", ".join(SITES.keys())
        raise ValueError(f"Unknown site: {site_code}. Available: {available}")
    return site
```

### Cookie Size Management

```python
ESSENTIAL_COOKIE_NAMES = {"JSESSIONID", "session_token", "auth_token"}
MAX_COOKIE_SIZE = 4000  # bytes, leave margin below 4KB

def filter_cookies(all_cookies: dict[str, str]) -> dict[str, str]:
    """Filter to essential cookies, respecting size limit."""
    filtered = {k: v for k, v in all_cookies.items() if k in ESSENTIAL_COOKIE_NAMES}
    total_size = sum(len(f"{k}={v}") for k, v in filtered.items())
    if total_size > MAX_COOKIE_SIZE:
        # Sort by priority (JSESSIONID first) and truncate
        priority = ["JSESSIONID", "session_token", "auth_token"]
        result = {}
        current_size = 0
        for name in priority:
            if name in filtered:
                entry_size = len(f"{name}={filtered[name]}")
                if current_size + entry_size <= MAX_COOKIE_SIZE:
                    result[name] = filtered[name]
                    current_size += entry_size
        return result
    return filtered
```

## Przykłady

### Bridge z CookieRefresher
```python
refresher = CookieRefresher("https://sso.example.com/login", "example.com")
await refresher.start()

# In tool handler:
cookies = refresher.cookies
async with httpx.AsyncClient(cookies=cookies) as client:
    resp = await client.get("https://api.example.com/data")
```

### Bridge z JWT + Rate Limiting
```python
token_mgr = TokenManager("https://auth.example.com/token")
rate_limiter = RateLimiter(max_requests=5, window=1.0)

async def make_request(client, url):
    await rate_limiter.acquire()
    token = await token_mgr.get_token(client)
    return await client.get(url, headers={"Authorization": f"Bearer {token}"})
```

### Multi-Site Bridge
```python
@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    site = get_site_config(arguments.get("site", "default"))
    cookies = _load_cookies_for_domain(site["base_url"])
    async with httpx.AsyncClient(base_url=site["base_url"], cookies=cookies) as client:
        # ... handle tool
```

## Anty-wzorce
- **Brak auto-refresh** — sesje wygasają; zawsze implementuj refresh mechanism
- **Synchroniczny refresh** — blokuje MCP transport; używaj async i background tasks
- **Brak rate limiting** — API może zbanować; zawsze dodaj rate limiter
- **Ignorowanie cookie size** — przeglądarki mają limit 4KB; filtruj do essentials
- **Hardcoded site URLs** — używaj env vars lub config dict dla multi-site
- **Brak graceful shutdown** — zamykaj browser/connections w finally/atexit
