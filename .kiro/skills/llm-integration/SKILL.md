---
name: "LLM Integration"
version: "1.0.0"
description: "API integration (OpenAI, Anthropic, Bedrock), token management, streaming, function calling, and structured output"
tags:
  - llm
  - openai
  - anthropic
  - bedrock
  - token-management
  - function-calling
  - streaming
---

# LLM Integration

## Kiedy używać
Aktywuj ten skill gdy:
- Integrujesz API LLM (OpenAI, Anthropic Claude, Amazon Bedrock)
- Zarządzasz tokenami: counting, budgeting, context window optimization
- Implementujesz streaming responses dla lepszego UX
- Konfigurujesz function calling / tool use
- Potrzebujesz structured output (JSON mode, schema validation)
- Projektujesz retry logic, fallback strategies, rate limiting

## Instrukcje

### API Integration Patterns
1. Abstrakcja providera: wrapper class ukrywający różnice między OpenAI/Anthropic/Bedrock
2. Client initialization: singleton pattern, reuse HTTP connections, configure timeouts
3. Retry logic: exponential backoff z jitter, max 3-5 retries, różne strategie per error type
4. Rate limiting: token bucket, respect `Retry-After` headers, queue requests
5. Fallback chain: primary model → fallback model → cached response → graceful degradation
6. Environment config: API keys w env vars / secrets manager, nigdy w kodzie
7. Async by default: `asyncio` / `aiohttp` dla concurrent requests

### Token Management
1. Counting: `tiktoken` (OpenAI), `anthropic.count_tokens()` — licz PRZED wysłaniem
2. Context window budget: system prompt (fixed) + history (sliding) + user input + output reserve
3. Truncation strategy: sliding window na historii, summarize starsze wiadomości
4. Cost tracking: log tokens per request, aggregate per user/feature, set budgets
5. Prompt optimization: shorter prompts = lower cost + lower latency, measure impact
6. Caching: semantic cache (embedding similarity), exact match cache, TTL per use case
7. Batch API: OpenAI Batch API dla non-real-time — 50% cost reduction

### Streaming
1. Server-Sent Events (SSE): standard dla LLM streaming, `text/event-stream` content type
2. OpenAI: `stream=True` → iterate over chunks, each chunk has `delta.content`
3. Anthropic: `with client.messages.stream()` → `async for text in stream.text_stream`
4. Bedrock: `invoke_model_with_response_stream()` → parse event stream
5. Error handling: stream can break mid-response — buffer partial content, retry from last point
6. Backpressure: client-side buffering, don't overwhelm UI with rapid updates
7. Token counting: accumulate tokens from stream chunks for accurate billing

### Function Calling / Tool Use
1. OpenAI: `tools` parameter z JSON Schema, model returns `tool_calls` w response
2. Anthropic: `tools` z `input_schema`, model returns `tool_use` content blocks
3. Bedrock: `toolConfig` w `converse` API, model returns `toolUse` w response
4. Validation: zawsze waliduj tool arguments przed wykonaniem (Pydantic/Zod)
5. Error handling: tool execution failure → return error message → let model retry
6. Parallel tools: OpenAI supports parallel tool calls — handle multiple results
7. Security: whitelist allowed tools, validate arguments, sandbox execution

### Structured Output
1. OpenAI JSON mode: `response_format={"type": "json_object"}` — gwarantuje valid JSON
2. OpenAI Structured Outputs: `response_format` z JSON Schema — gwarantuje schema compliance
3. Anthropic: XML tags w prompt + post-processing, lub tool use z schema
4. Pydantic integration: define output schema as Pydantic model, validate response
5. Retry on parse failure: jeśli output nie pasuje do schema, retry z error message w prompt
6. Instructor library: automatic retry + validation dla structured outputs (OpenAI/Anthropic)
7. Fallback: jeśli structured output fails, extract z free-text z regex/parsing

### Provider-Specific Notes
1. OpenAI: GPT-4o (best quality), GPT-4o-mini (cost-effective), o1/o3 (reasoning)
2. Anthropic: Claude Sonnet (balanced), Claude Haiku (fast/cheap), Claude Opus (best quality)
3. Bedrock: multi-model access, VPC endpoints, IAM auth, no API key management
4. Model selection: latency vs quality vs cost — profile per use case
5. Context windows: GPT-4o (128K), Claude (200K), Gemini (1M+) — bigger ≠ better

## Przykłady

### Provider-agnostic wrapper
```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass
class LLMResponse:
    content: str
    tokens_used: int
    model: str
    cost_usd: float

class LLMProvider(ABC):
    @abstractmethod
    async def complete(self, messages: list[dict], **kwargs) -> LLMResponse: ...

class OpenAIProvider(LLMProvider):
    async def complete(self, messages, **kwargs):
        response = await self.client.chat.completions.create(
            model=self.model, messages=messages, **kwargs
        )
        return LLMResponse(
            content=response.choices[0].message.content,
            tokens_used=response.usage.total_tokens,
            model=self.model,
            cost_usd=self._calculate_cost(response.usage),
        )
```

### Streaming with error handling
```python
async def stream_response(client, messages):
    buffer = []
    try:
        async with client.messages.stream(
            model="claude-sonnet-4-20250514", max_tokens=4096, messages=messages
        ) as stream:
            async for text in stream.text_stream:
                buffer.append(text)
                yield text
    except Exception as e:
        partial = "".join(buffer)
        logger.error(f"Stream interrupted after {len(partial)} chars: {e}")
        raise
```

### Function calling with validation
```python
from pydantic import BaseModel

class SearchQuery(BaseModel):
    query: str
    max_results: int = 10
    filters: dict[str, str] = {}

tools = [{
    "type": "function",
    "function": {
        "name": "search_documents",
        "parameters": SearchQuery.model_json_schema(),
    }
}]

# Validate tool call arguments
for tool_call in response.choices[0].message.tool_calls:
    args = SearchQuery.model_validate_json(tool_call.function.arguments)
    result = await search_documents(**args.model_dump())
```

## Anty-wzorce

1. **Hardcoded API keys**: klucze w kodzie źródłowym — fix: env vars, secrets manager
2. **Brak retry logic**: jeden failed request = crash — fix: exponential backoff z jitter
3. **Ignorowanie token limits**: wysyłanie za dużo kontekstu → truncation/error — fix: licz tokeny przed wysłaniem
4. **Brak cost tracking**: niespodziewane rachunki — fix: loguj tokeny, ustaw budgets i alerty
5. **Synchronous calls**: blokowanie event loop — fix: async/await, concurrent requests
6. **Brak fallback**: jeden provider down = app down — fix: fallback chain, cached responses
7. **Trusting model output**: brak walidacji structured output — fix: Pydantic validation, retry on failure
8. **Over-prompting**: zbyt długie system prompts zwiększające koszt — fix: optymalizuj, mierz impact
