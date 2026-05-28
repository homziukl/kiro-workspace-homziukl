---
name: "API Versioning"
version: "1.0.0"
description: "URL versioning, header versioning, content negotiation, deprecation strategy, migration guides, backward compatibility"
tags:
  - api-versioning
  - backward-compatibility
  - deprecation
  - content-negotiation
  - api-evolution
---

# API Versioning

## Kiedy używać
Aktywuj ten skill gdy:
- Choosing an API versioning strategy (URL, header, query param)
- Planning breaking changes with backward compatibility
- Implementing deprecation notices and sunset headers
- Designing migration paths between API versions
- Managing multiple API versions simultaneously
- Setting up content negotiation for versioned responses

## Instrukcje

### Versioning Strategies
```
URL Path Versioning (most common):
  GET /api/v1/users
  GET /api/v2/users
  Pros: explicit, easy to route, cacheable
  Cons: URL changes, client updates needed

Header Versioning:
  GET /api/users
  Accept: application/vnd.myapi.v2+json
  Pros: clean URLs, content negotiation
  Cons: harder to test (curl needs headers), less discoverable

Query Parameter:
  GET /api/users?version=2
  Pros: easy to test, backward compatible
  Cons: not RESTful, caching complications

Date-based (Stripe style):
  Stripe-Version: 2024-01-15
  Pros: granular, automatic pinning
  Cons: complex server-side, many versions to maintain
```

### Breaking vs Non-Breaking Changes
```
Non-breaking (safe to deploy):
  ✓ Adding new optional fields to response
  ✓ Adding new endpoints
  ✓ Adding new optional query parameters
  ✓ Adding new enum values (if client handles unknown)
  ✓ Relaxing validation (accepting more input)

Breaking (requires new version):
  ✗ Removing or renaming fields
  ✗ Changing field types (string → number)
  ✗ Adding required fields to request
  ✗ Changing URL structure
  ✗ Changing error response format
  ✗ Tightening validation (rejecting previously valid input)
```

### Deprecation Strategy
```
Phase 1 — Announce (3-6 months before):
  - Add Deprecation header: Deprecation: true
  - Add Sunset header: Sunset: Sat, 01 Mar 2025 00:00:00 GMT
  - Document in changelog and migration guide
  - Notify consumers via email/webhook

Phase 2 — Warn (1-3 months before):
  - Log deprecated endpoint usage
  - Return Warning header: Warning: 299 - "API v1 deprecated, migrate to v2"
  - Contact high-traffic consumers directly

Phase 3 — Sunset:
  - Return 410 Gone with migration instructions
  - Keep docs available for reference
  - Monitor for stragglers
```

### Migration Guide Template
```markdown
# Migration Guide: v1 → v2

## Breaking Changes
1. `GET /users` response: `name` split into `firstName` + `lastName`
2. `POST /orders` requires `currency` field (was defaulting to USD)
3. Error format changed from `{ error: string }` to `{ code, message, details }`

## Step-by-Step Migration
1. Update base URL from `/api/v1` to `/api/v2`
2. Update User model to use firstName/lastName
3. Add currency field to order creation
4. Update error handling for new format

## Compatibility Period
- v1 available until 2025-03-01
- v1 responses include Deprecation and Sunset headers
```

## Przykłady

### Example: Express.js version routing
```typescript
import v1Router from './routes/v1';
import v2Router from './routes/v2';

app.use('/api/v1', deprecationMiddleware('2025-03-01'), v1Router);
app.use('/api/v2', v2Router);

function deprecationMiddleware(sunsetDate: string) {
  return (req, res, next) => {
    res.set('Deprecation', 'true');
    res.set('Sunset', new Date(sunsetDate).toUTCString());
    res.set('Link', '</api/v2>; rel="successor-version"');
    next();
  };
}
```

## Anty-wzorce

1. **No versioning from day one**: add versioning before first public release — retrofitting is painful
2. **Too many active versions**: maintain max 2-3 versions — each version is maintenance cost
3. **Silent breaking changes**: never change behavior without version bump — breaks client trust
4. **No deprecation period**: give consumers 3-6 months minimum to migrate
5. **Versioning internal APIs**: internal microservice APIs rarely need versioning — use contract testing instead
6. **Version per endpoint**: version the entire API, not individual endpoints — consistency matters
