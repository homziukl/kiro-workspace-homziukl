---
name: "PostgreSQL Patterns"
version: "1.0.0"
description: "EXPLAIN ANALYZE, index types, partitioning, CTEs, window functions, JSONB"
tags:
  - postgresql
  - sql
  - optimization
  - indexing
  - jsonb
---

# PostgreSQL Patterns

## Kiedy używać
Przy pracy z PostgreSQL. Aktywuj ten skill gdy:
- Optymalizujesz wolne zapytania SQL
- Projektujesz indeksy (B-tree, GIN, GiST)
- Używasz zaawansowanych features (CTEs, window functions, JSONB)
- Konfigurujesz partitioning dla dużych tabel
- Analizujesz query plan z EXPLAIN ANALYZE

## Instrukcje
1. **EXPLAIN ANALYZE**: zawsze analizuj query plan przed i po optymalizacji
2. **Index types**: B-tree (domyślny, equality/range), GIN (full-text, JSONB, arrays), GiST (geometry, ranges)
3. **Partial indexes**: `CREATE INDEX ... WHERE condition` — indeksuj tylko potrzebne wiersze
4. **Covering indexes**: `INCLUDE (col)` — dodaj kolumny do indeksu aby uniknąć table lookup
5. **CTEs**: `WITH cte AS (...)` dla czytelności, ale uwaga — CTE fence w starszych wersjach
6. **Window functions**: `ROW_NUMBER()`, `RANK()`, `LAG()`, `LEAD()` — analityka bez GROUP BY
7. **JSONB**: `jsonb` typ dla semi-structured data, GIN index dla szybkiego wyszukiwania
8. **Partitioning**: `PARTITION BY RANGE/LIST/HASH` dla tabel >100M wierszy
9. **Connection pooling**: PgBouncer w transaction mode, max connections = CPU cores * 2 + disks
10. **Vacuum**: `autovacuum` enabled, monitoruj dead tuples, `VACUUM ANALYZE` po dużych zmianach

## Przykłady

```sql
-- EXPLAIN ANALYZE — always check query plan
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT u.name, COUNT(o.id) as order_count
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE u.created_at > '2024-01-01'
GROUP BY u.name
ORDER BY order_count DESC
LIMIT 20;
```

```sql
-- Partial index (only active users)
CREATE INDEX idx_users_active_email ON users(email)
WHERE is_active = true;

-- Covering index (avoids table lookup)
CREATE INDEX idx_orders_user_status ON orders(user_id, status)
INCLUDE (total, created_at);
```

```sql
-- Window function: rank users by order count
SELECT
    name,
    order_count,
    RANK() OVER (ORDER BY order_count DESC) as rank,
    order_count::float / SUM(order_count) OVER () * 100 as percentage
FROM (
    SELECT u.name, COUNT(o.id) as order_count
    FROM users u LEFT JOIN orders o ON o.user_id = u.id
    GROUP BY u.name
) sub;
```

```sql
-- JSONB queries with GIN index
CREATE INDEX idx_products_metadata ON products USING GIN (metadata);

SELECT * FROM products
WHERE metadata @> '{"category": "electronics"}'
AND metadata->>'brand' = 'Apple';
```

```sql
-- CTE for readability
WITH monthly_revenue AS (
    SELECT date_trunc('month', created_at) as month,
           SUM(total) as revenue
    FROM orders
    WHERE status = 'completed'
    GROUP BY 1
)
SELECT month, revenue,
       revenue - LAG(revenue) OVER (ORDER BY month) as growth
FROM monthly_revenue
ORDER BY month;
```

## Anty-wzorce
- Brak EXPLAIN ANALYZE przy optymalizacji (zgadywanie zamiast mierzenia)
- Indeks na każdej kolumnie (overhead na INSERT/UPDATE)
- `SELECT *` w produkcji (pobiera niepotrzebne kolumny)
- Brak indeksu na FK kolumnach (wolne JOINy)
- JSONB zamiast normalized columns dla structured data (trudne do indeksowania)
- Brak connection pooling (nowe połączenie per request)
- Ignorowanie autovacuum (table bloat, wolne zapytania)
- Brak partial indexes (indeksowanie całej tabeli gdy potrzebny podzbiór)
