---
inclusion: auto
description: "REST conventions, GraphQL, gRPC, pagination, rate limiting, OpenAPI"
globs:
  - "**/routes/**"
  - "**/api/**"
  - "**/controllers/**"
  - "**/resolvers/**"
---

# API Design — projektowanie API

## REST Conventions
- Endpointy: rzeczowniki w liczbie mnogiej, kebab-case: `/api/v1/user-profiles`
- GET (pobierz), POST (utwórz), PUT (zastąp), PATCH (aktualizuj), DELETE (usuń)
- Zagnieżdżone zasoby: `/api/v1/users/{id}/orders`
- Filtrowanie: `?status=active&sort=-created_at&limit=20&offset=0`
- Wersjonowanie: `/api/v1/...` w URL path

## Error Response Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": [
      { "field": "email", "message": "Must be a valid email address" }
    ]
  }
}
```

## Pagination
- Offset-based: `?page=1&limit=20` — prosty, ale wolny dla dużych zbiorów
- Cursor-based: `?cursor=abc123&limit=20` — wydajny, stabilny przy zmianach danych
- Response: `{ "data": [...], "meta": { "total": 100, "page": 1, "limit": 20, "hasMore": true } }`

## Rate Limiting
- Headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`
- Status 429 Too Many Requests z `Retry-After` header
- Strategie: fixed window, sliding window, token bucket

## Authentication
- Bearer token w `Authorization` header: `Authorization: Bearer <token>`
- API keys dla server-to-server: `X-API-Key` header
- OAuth 2.0 + PKCE dla third-party integrations

## OpenAPI / Swagger
- Schema-first: definiuj OpenAPI spec przed implementacją
- Generuj typy z OpenAPI spec (openapi-typescript, openapi-generator)
- Automatyczna dokumentacja: Swagger UI, Redoc
