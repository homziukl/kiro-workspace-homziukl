---
name: "API Design"
version: "1.0.0"
description: "REST conventions, error handling, pagination, versioning, authentication, OpenAPI"
tags:
  - api
  - rest
  - graphql
  - openapi
  - pagination
---

# API Design

## Kiedy używać
Przy projektowaniu lub implementacji API. Aktywuj ten skill gdy:
- Tworzysz nowe REST/GraphQL/gRPC endpointy
- Projektujesz strukturę odpowiedzi i błędów
- Implementujesz paginację, filtrowanie, sortowanie
- Konfigurujesz wersjonowanie API
- Piszesz dokumentację OpenAPI/Swagger

## Instrukcje
1. **REST naming**: rzeczowniki w liczbie mnogiej (`/users`, `/orders`), HTTP verbs dla akcji (GET/POST/PUT/DELETE)
2. **Response envelope**: spójny format `{ data, error, meta }` dla wszystkich odpowiedzi
3. **Error format**: `{ error: { code: "VALIDATION_ERROR", message: "...", details: [...] } }` z HTTP status codes
4. **Pagination**: cursor-based (preferowane) lub offset-based, zawsze z `meta: { total, page, limit, hasNext }`
5. **Versioning**: URL prefix (`/api/v1/`) lub header (`Accept: application/vnd.api.v1+json`)
6. **Authentication**: Bearer token w header `Authorization: Bearer <token>`, nie w query params
7. **Rate limiting**: headers `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`
8. **Idempotency**: POST z `Idempotency-Key` header dla operacji tworzących zasoby
9. **Filtering**: query params `?status=active&sort=-created_at&fields=id,name`
10. **Documentation**: OpenAPI 3.0 spec, generowana z kodu lub utrzymywana ręcznie

## Przykłady

```typescript
// Spójny response envelope
interface ApiResponse<T> {
  data: T | null;
  error: ApiError | null;
  meta?: PaginationMeta;
}

// Success response
{ "data": { "id": 1, "name": "John" }, "error": null }

// Error response
{
  "data": null,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input",
    "details": [{ "field": "email", "message": "Invalid email format" }]
  }
}

// Paginated response
{
  "data": [...],
  "error": null,
  "meta": { "total": 150, "page": 2, "limit": 20, "hasNext": true }
}
```

```typescript
// RESTful route design
GET    /api/v1/users          // list (with pagination)
GET    /api/v1/users/:id      // get one
POST   /api/v1/users          // create
PUT    /api/v1/users/:id      // full update
PATCH  /api/v1/users/:id      // partial update
DELETE /api/v1/users/:id      // delete
```

## Anty-wzorce
- Verby w URL (`/api/getUsers`, `/api/createUser`) — używaj HTTP methods
- Niespójne formaty odpowiedzi między endpointami
- Zwracanie 200 OK z błędem w body (używaj właściwych HTTP status codes)
- Token w query params (`?token=abc`) — widoczny w logach i historii przeglądarki
- Brak paginacji na listach (zwracanie tysięcy rekordów naraz)
- Brak wersjonowania API (breaking changes bez ostrzeżenia)
- Zagnieżdżone URL głębiej niż 2 poziomy (`/users/:id/orders/:oid/items/:iid`)
- Brak dokumentacji OpenAPI/Swagger
