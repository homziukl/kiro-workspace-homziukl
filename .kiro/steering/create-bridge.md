---
inclusion: manual
description: "Step-by-step guide do tworzenia nowego MCP Session Bridge"
---

# Create Bridge — Step-by-Step MCP Bridge Creation

## Aktywacja
Użytkownik wpisuje `#create-bridge` aby rozpocząć tworzenie nowego MCP bridge'a.

## Aktywowane Skills
- `mcp-bridge-creator` — templates, architektura, troubleshooting
- `mcp-session-bridge-advanced` — CookieRefresher, JWT, rate limiting

## Step 1: Analiza API
Zapytaj użytkownika:
- Jaki system/API chcesz zintegrować? (URL, nazwa)
- Jaki typ API? (REST, GraphQL, WebSocket, web scraping)
- Jaki typ auth? (cookie/SSO, JWT/OAuth, API key, basic auth)
- Czy masz dostęp do dokumentacji API?
- Czy masz aktywną sesję w przeglądarce?

## Step 2: Wybór template
Na podstawie odpowiedzi wybierz template:
| Typ API | Auth | Template bazowy | Referencja |
|---------|------|-----------------|------------|
| REST | Cookie/SSO | BMI/FCLM pattern | `mcp-bridges/bmi/` |
| REST | API key | Simplified REST | `mcp-bridges/rodeo/` |
| GraphQL | JWT | Engage pattern | `mcp-bridges/engage/` |
| GraphQL | Cookie | Policy pattern | `mcp-bridges/policy/` |
| REST | OAuth2 | Outlook pattern | `mcp-bridges/outlook/` |
| Web scraping | Cookie | QuickSuite pattern | `mcp-bridges/quicksuite/` |
| Messaging | Cookie+token | Slack pattern | `mcp-bridges/slack/` |

## Step 3: Utwórz Python entry point
1. Utwórz folder: `mcp-bridges/{name}/`
2. Utwórz plik: `mcp-bridges/{name}/mcp_bridge_{name}.py`
3. Wypełnij template z odpowiednim auth pattern
4. Skonfiguruj `BASE_URL`, `ESSENTIAL_COOKIE_NAMES`, `REQUEST_TIMEOUT`

## Step 4: Zdefiniuj tools
Dla każdego endpointu API:
1. Dodaj `Tool()` w `@app.list_tools()` z:
   - `name`: kebab-case nazwa operacji
   - `description`: co robi tool (po angielsku)
   - `inputSchema`: JSON Schema parametrów
2. Dodaj handler w `@app.call_tool()` z:
   - HTTP request (GET/POST/PUT/DELETE)
   - Response parsing
   - Error handling

## Step 5: Skonfiguruj env vars
Dodaj do `.env` lub env vars:
```
{NAME}_BASE_URL=https://example.com
{NAME}_TIMEOUT=30
{NAME}_SITE_CODE=XXX  # jeśli multi-site
```

## Step 6: Dodaj do mcp.json (disabled=true)
```json
{
  "mcpServers": {
    "{name}-bridge": {
      "command": "python",
      "args": ["mcp-bridges/{name}/mcp_bridge_{name}.py"],
      "disabled": true,
      "env": {
        "{NAME}_BASE_URL": "https://example.com"
      }
    }
  }
}
```

⚠️ Zawsze startuj z `"disabled": true` — włącz dopiero po przetestowaniu.

## Step 7: Napisz test file
Utwórz `mcp-bridges/{name}/_test_{name}_manual.py`:
- Test connectivity (health check endpoint)
- Test auth (czy cookies/token działają)
- Test jednego tool'a end-to-end

## Step 8: Przetestuj z Kiro
1. Włącz bridge w mcp.json (`"disabled": false`)
2. Restart Kiro
3. Sprawdź czy bridge się ładuje (brak błędów w konsoli)
4. Wywołaj tool z Kiro
5. Jeśli działa — gotowe!
6. Jeśli nie — sprawdź troubleshooting w `mcp-bridge-creator` skill

## Troubleshooting Quick Reference
| Symptom | Sprawdź |
|---------|---------|
| Bridge nie startuje | Python path, dependencies, syntax errors |
| 401/403 | Cookie/token wygasło, zaloguj się w przeglądarce |
| Timeout | Zwiększ `{NAME}_TIMEOUT`, sprawdź network |
| Pusty response | Sprawdź endpoint URL, response format |
| Cookie too large | Filtruj ESSENTIAL_COOKIE_NAMES |
