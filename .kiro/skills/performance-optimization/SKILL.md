---
name: "Performance Optimization"
version: "1.0.0"
description: "Profiling techniques, caching, lazy loading, bundle optimization, query optimization"
tags:
  - performance
  - optimization
  - profiling
  - caching
  - bundle-size
---

# Performance Optimization

## Kiedy używać
Przy optymalizacji wydajności aplikacji. Aktywuj ten skill gdy:
- Aplikacja jest wolna (długi czas ładowania, wolne API)
- Chcesz zoptymalizować bundle size (frontend)
- Diagnozujesz wolne zapytania do bazy danych
- Konfigurujesz caching (Redis, CDN, browser cache)
- Mierzysz Core Web Vitals (LCP, FID, CLS)

## Instrukcje
1. **Measure first**: ZAWSZE profiluj przed optymalizacją — nie zgaduj, mierz (Lighthouse, EXPLAIN ANALYZE)
2. **Bundle optimization**: code splitting, tree shaking, dynamic imports, analyze z `webpack-bundle-analyzer`
3. **Lazy loading**: ładuj komponenty/moduły on-demand, `React.lazy()` + `Suspense`
4. **Image optimization**: WebP/AVIF, responsive images (`srcset`), lazy loading, CDN
5. **Caching layers**: browser cache (Cache-Control) → CDN → Redis → application cache → DB cache
6. **Database**: indeksy, EXPLAIN ANALYZE, unikaj N+1, connection pooling, read replicas
7. **API optimization**: paginacja, partial responses (fields), compression (gzip/brotli), HTTP/2
8. **Memoization**: React.memo, useMemo, useCallback — ale tylko gdy profiling potwierdzi potrzebę
9. **Core Web Vitals**: LCP <2.5s, FID <100ms, CLS <0.1 — mierz z Lighthouse/Web Vitals
10. **Backend**: async I/O, connection pooling, batch operations, background jobs dla ciężkich operacji

## Przykłady

```typescript
// Code splitting with dynamic import
const AdminPanel = lazy(() => import('./AdminPanel'));

function App() {
  return (
    <Suspense fallback={<Loading />}>
      {isAdmin && <AdminPanel />}
    </Suspense>
  );
}
```

```typescript
// API: partial response with field selection
// GET /api/users?fields=id,name,email&limit=20
app.get('/api/users', (req, res) => {
  const fields = req.query.fields?.split(',') || ['*'];
  const limit = Math.min(parseInt(req.query.limit) || 20, 100);
  const users = await db.select(fields).from('users').limit(limit);
  res.json({ data: users });
});
```

```sql
-- Before: full table scan (2.3s)
SELECT * FROM orders WHERE status = 'pending';

-- After: indexed query (12ms)
CREATE INDEX idx_orders_status ON orders(status);
SELECT id, user_id, total FROM orders WHERE status = 'pending';
```

## Anty-wzorce
- Optymalizacja bez profilowania ("premature optimization is the root of all evil")
- React.memo/useMemo na wszystkim (overhead > benefit dla prostych komponentów)
- Cache bez invalidation strategy (stale data)
- SELECT * w produkcji (pobiera niepotrzebne kolumny)
- Brak paginacji na listach (zwracanie tysięcy rekordów)
- Synchroniczne operacje blokujące (duże pliki, ciężkie obliczenia w request handler)
- Brak compression na API responses
- Ładowanie wszystkich JS/CSS na starcie zamiast code splitting
