---
name: "Caching Patterns"
version: "1.0.0"
description: "Cache-aside, write-through, write-behind, invalidation, CDN, HTTP caching, stale-while-revalidate, multi-layer, stampede prevention"
tags:
  - caching
  - cache-invalidation
  - cdn
  - http-caching
  - stale-while-revalidate
  - stampede
---

# Caching Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie strategii cache'owania (application, HTTP, CDN)
- Wybór wzorca: cache-aside, write-through, write-behind
- Cache invalidation strategies (TTL, event-based, tag-based)
- CDN configuration (CloudFront, Cloudflare, Fastly)
- HTTP caching headers (Cache-Control, ETag, stale-while-revalidate)
- Multi-layer caching (browser → CDN → app cache → DB)
- Cache stampede prevention

## Instrukcje

### Caching Strategies Overview
```
Cache-Aside (Lazy Loading):
  Read: check cache → miss → read DB → populate cache
  Write: write DB → invalidate cache
  Best for: read-heavy, tolerance for stale data

Write-Through:
  Read: check cache → miss → read DB → populate cache
  Write: write cache AND DB simultaneously
  Best for: data consistency critical, write frequency manageable

Write-Behind (Write-Back):
  Read: check cache → miss → read DB → populate cache
  Write: write cache → async flush to DB (batched)
  Best for: write-heavy, tolerance for data loss risk

Read-Through:
  Read: cache handles DB fetch transparently
  Write: write DB → cache auto-updates
  Best for: simple API, cache library supports it
```

### HTTP Caching Headers
```
Cache-Control: public, max-age=3600, stale-while-revalidate=86400
  public: CDN and browser can cache
  max-age=3600: fresh for 1 hour
  stale-while-revalidate=86400: serve stale for 24h while revalidating in background

Cache-Control: private, no-cache
  private: only browser cache (not CDN)
  no-cache: always revalidate with server (still caches, but checks freshness)

Cache-Control: no-store
  Never cache — for sensitive data (banking, PII)

ETag: "abc123"
  Content hash — client sends If-None-Match, server returns 304 Not Modified if unchanged

Common patterns:
  Static assets (JS/CSS/images): max-age=31536000, immutable (hash in filename)
  API responses: max-age=0, stale-while-revalidate=60
  HTML pages: no-cache (always revalidate)
  User-specific data: private, no-cache
```

### CDN Caching
```typescript
// CloudFront cache behavior
const behavior = {
  pathPattern: '/api/*',
  cachePolicyId: 'CachingOptimized',
  originRequestPolicyId: 'AllViewer',
  viewerProtocolPolicy: 'redirect-to-https',
  compress: true,
  ttl: {
    default: 86400,  // 24 hours
    max: 604800,     // 7 days
    min: 0,
  },
};

// Cache key: URL + selected headers + query strings
// Vary header: Cache-Control: public, Vary: Accept-Encoding, Accept-Language
```

CDN invalidation:
- **Path invalidation**: `/*` or `/api/products/*` — takes 1-15 minutes
- **Cache tags**: tag responses, invalidate by tag — instant (Fastly, Cloudflare)
- **Versioned URLs**: `/v2/api/products` — no invalidation needed

### Multi-Layer Caching
```
Browser Cache (L1) → CDN (L2) → App Cache/Redis (L3) → Database (L4)

Layer strategy:
  L1 Browser: short TTL (5 min) for dynamic, long for static assets
  L2 CDN: medium TTL (1 hour), geographic distribution
  L3 Redis: application-level, fine-grained invalidation
  L4 Database: source of truth, query cache for repeated queries
```

### Cache Stampede Prevention
```typescript
// Problem: popular key expires → 1000 requests hit DB simultaneously

// Solution 1: Mutex lock
async function getWithLock(key: string, fetchFn: () => Promise<string>) {
  const cached = await redis.get(key);
  if (cached) return cached;

  const lockKey = `lock:${key}`;
  const acquired = await redis.set(lockKey, '1', 'NX', 'EX', 10);
  if (acquired) {
    const value = await fetchFn();
    await redis.set(key, value, 'EX', 3600);
    await redis.del(lockKey);
    return value;
  }
  await sleep(50);
  return getWithLock(key, fetchFn); // retry
}

// Solution 2: Stale-while-revalidate (application level)
// Store with logical expiry, serve stale while refreshing in background

// Solution 3: Probabilistic early expiration
// Refresh before TTL with increasing probability as expiry approaches
```

### Cache Invalidation Patterns
```
1. TTL-based: set expiry, accept staleness within window
2. Event-based: invalidate on write (publish event → cache subscriber deletes)
3. Tag-based: group keys by tag, invalidate entire tag group
4. Version-based: include version in cache key, bump version on change
```

## Przykłady

### Example: E-commerce caching strategy
```
Product listing: CDN (1h) + Redis (5min) — high traffic, moderate freshness
Product detail: CDN (10min) + Redis (1min) — price changes need fast propagation
Cart: No CDN, Redis only (session-based) — user-specific, real-time
Checkout: No cache — always fresh pricing and inventory
Static assets: CDN (1 year) + immutable + content hash in filename
```

## Anty-wzorce

1. **Caching everything**: not all data benefits from caching — cache hot, read-heavy data
2. **No TTL**: cache grows unbounded, stale data forever — always set expiration
3. **Cache and DB inconsistency**: write DB but forget to invalidate cache — use write-through or event-based invalidation
4. **Caching user-specific data in CDN**: one user sees another's data — use `Cache-Control: private` or `Vary: Cookie`
5. **No cache stampede protection**: popular key expires → thundering herd — use locks or stale-while-revalidate
6. **Caching errors**: 500 response cached → all users see error — never cache error responses
7. **Over-caching in development**: stale data during development is confusing — disable cache in dev
8. **No monitoring**: cache hit ratio unknown — track hit/miss ratio, eviction rate, memory usage
