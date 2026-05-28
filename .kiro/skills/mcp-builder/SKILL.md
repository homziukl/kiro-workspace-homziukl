---
name: "MCP Builder"
version: "1.0.0"
description: "Tworzenie MCP servers: Python/TypeScript, API integration, tool definition, testing"
tags:
  - mcp
  - development
  - integration
  - api
---

# MCP Builder

## Kiedy używać
- Tworzenie nowego MCP (Model Context Protocol) server
- Integracja zewnętrznego API jako MCP tool
- Definiowanie custom tools dla AI assistants
- Testowanie i debugowanie MCP servers

## Instrukcje
1. **Architektura MCP server:**
   - Server = zbiór tools (narzędzi) dostępnych dla AI
   - Każdy tool: name, description, input schema (JSON Schema), handler
   - Transport: stdio (local) lub SSE/HTTP (remote)
   - Protocol: JSON-RPC 2.0
2. **Wybór języka:**
   - **Python:** `mcp` package — szybki prototyping, bogaty ekosystem
   - **TypeScript:** `@modelcontextprotocol/sdk` — type safety, Node.js ecosystem
3. **Definiowanie tools:**
   - Name: krótka, opisowa (kebab-case: `search-docs`, `create-issue`)
   - Description: jasna, 1-2 zdania — AI używa tego do decyzji kiedy użyć tool
   - Input schema: JSON Schema z required fields i descriptions
   - Handler: async function, zwraca string lub structured content
4. **Best practices:**
   - Jeden tool = jedna odpowiedzialność
   - Waliduj input przed przetworzeniem
   - Zwracaj czytelne error messages
   - Loguj operacje (debug, nie w stdout — to transport channel)
   - Timeout na external API calls
   - Rate limiting jeśli tool odpytuje external service
5. **Testing:**
   - Unit tests dla handlerów (bez MCP transport)
   - Integration tests z MCP Inspector
   - Manual testing z Claude Desktop lub innym klientem

## Przykłady
```python
# Python MCP Server
from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.server.stdio

app = Server("my-api-server")

@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="search-docs",
            description="Search documentation by keyword. Returns matching sections.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query keyword"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max results to return",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "search-docs":
        results = await search_documentation(arguments["query"], arguments.get("limit", 5))
        return [TextContent(type="text", text=format_results(results))]
    raise ValueError(f"Unknown tool: {name}")

async def main():
    async with mcp.server.stdio.stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

```typescript
// TypeScript MCP Server
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';

const server = new Server({ name: 'my-api-server', version: '1.0.0' }, {
  capabilities: { tools: {} }
});

server.setRequestHandler('tools/list', async () => ({
  tools: [{
    name: 'search-docs',
    description: 'Search documentation by keyword',
    inputSchema: {
      type: 'object',
      properties: {
        query: { type: 'string', description: 'Search query' },
        limit: { type: 'number', description: 'Max results', default: 5 }
      },
      required: ['query']
    }
  }]
}));

server.setRequestHandler('tools/call', async (request) => {
  const { name, arguments: args } = request.params;
  if (name === 'search-docs') {
    const results = await searchDocs(args.query, args.limit ?? 5);
    return { content: [{ type: 'text', text: JSON.stringify(results) }] };
  }
  throw new Error(`Unknown tool: ${name}`);
});

const transport = new StdioServerTransport();
await server.connect(transport);
```

```json
// Claude Desktop config (~/.config/claude/claude_desktop_config.json)
{
  "mcpServers": {
    "my-api-server": {
      "command": "python",
      "args": ["path/to/server.py"]
    }
  }
}
```

## Anty-wzorce
- Tool descriptions zbyt ogólne — AI nie wie kiedy użyć ("does stuff")
- Brak input validation — AI może wysłać unexpected input
- Logging do stdout — to transport channel, użyj stderr lub file
- Zbyt wiele tools w jednym server — max 10-15, podziel na osobne serwery
- Brak error handling — unhandled exception crashuje server
- Synchronous blocking calls — zawsze async, szczególnie dla HTTP
