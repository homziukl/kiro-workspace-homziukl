---
name: "Database Performance"
version: "1.0.0"
description: "EXPLAIN ANALYZE, index strategies, connection pooling, N+1 prevention, slow query logging, profiling"
tags:
  - database
  - performance
  - explain-analyze
  - indexing
  - connection-pooling
  - query-optimization
  - n-plus-one
---

# Database Performance

## Kiedy używać
Aktywuj ten skill gdy:
- Analiza i optymalizacja wolnych zapytań (EXPLAIN ANALYZE)
- Projektowanie strategii indeksowania (B-tree, GIN, GiST, partial, covering)
- Rozwiązywanie problemów N+1 w ORM (Prisma, Sequelize, SQLAlchemy, Hibernate)
- Konfiguracja connection pooling (PgBouncer, HikariCP)
- Ustawianie slow query logging i profilowania
- Optymalizacja schema i denormalizacja dla wydajności
- Diagnostyka bottleneck'ów bazodanowych pod obciążeniem

## Instrukcje

### EXPLAIN ANALYZE — Reading Query Plans
```sql
-- PostgreSQL: always use ANALYZE for actual execution times
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT o.id, o.total, u.name
FROM orders o
JOIN users u ON u.id = o.user_id
WHERE o.status = 'active'
  AND o.created_at > NOW() - INTERVAL '30 days'
ORDER BY o.created_at DESC
LIMIT 20;
```

Key metrics to check in EXPLAIN output:
```
Seq Scan        → full table scan (bad for large tables — needs index)
Index Scan      → using index (good)
Index Only Scan → all data from index, no table access (best)
Bitmap Scan     → combines multiple index results (OK for medium selectivity)
Nested Loop     → OK for small result sets, bad for large joins
Hash Join       → good for large equi-joins
Sort            → check if using index or in-memory sort
Rows            → estimated vs actual — large difference means stale statistics
Buffers         → shared hit (cache) vs read (disk) — high reads = cold cache
```

```sql
-- MySQL: use EXPLAIN with FORMAT=JSON for detailed analysis
EXPLAIN FORMAT=JSON
SELECT * FROM orders WHERE status = 'active' AND total > 100;
-- Check: "rows_examined_per_scan", "access_type" (ALL=bad, ref/range=good)
```

### Index Strategies

**B-tree (default)** — equality, range, sorting:
```sql
-- Compound index: column order matters! (leftmost prefix rule)
CREATE INDEX idx_orders_status_date ON orders (status, created_at DESC);
-- Supports: WHERE status = 'active' ORDER BY created_at DESC
-- Supports: WHERE status = 'active' AND created_at > '2024-01-01'
-- Does NOT support: WHERE created_at > '2024-01-01' (without status)
```

**Covering index** — all query columns in index (Index Only Scan):
```sql
CREATE INDEX idx_orders_covering ON orders (status, created_at DESC)
  INCLUDE (total, user_id);
-- Query reads only from index, never touches table heap
```

**Partial index** — index subset of rows:
```sql
CREATE INDEX idx_active_orders ON orders (created_at DESC)
  WHERE status = 'active';
-- Smaller index, faster scans — only for queries with status='active'
```

**GIN index** — arrays, JSONB, full-text:
```sql
CREATE INDEX idx_products_tags ON products USING GIN (tags);
-- Supports: WHERE tags @> ARRAY['electronics']
CREATE INDEX idx_data_jsonb ON events USING GIN (metadata jsonb_path_ops);
-- Supports: WHERE metadata @> '{"type": "click"}'
```

### N+1 Query Prevention

The N+1 problem: 1 query for list + N queries for related data.
```typescript
// BAD: N+1 — 1 query for orders + N queries for users
const orders = await db.orders.findMany();
for (const order of orders) {
  order.user = await db.users.findById(order.userId); // N queries!
}

// GOOD: Eager loading — 2 queries total
const orders = await db.orders.findMany({
  include: { user: true },  // Prisma
});

// GOOD: DataLoader pattern — batches N queries into 1
const userLoader = new DataLoader(async (ids) => {
  const users = await db.users.findMany({ where: { id: { in: ids } } });
  return ids.map(id => users.find(u => u.id === id));
});
// Each call: userLoader.load(order.userId) — batched automatically
```

```python
# SQLAlchemy: joinedload vs selectinload
# joinedload: single query with JOIN (good for 1:1)
session.query(Order).options(joinedload(Order.user)).all()

# selectinload: separate SELECT IN query (good for 1:many)
session.query(Order).options(selectinload(Order.items)).all()
```

```java
// JPA/Hibernate: @EntityGraph or JOIN FETCH
@EntityGraph(attributePaths = {"user", "items"})
List<Order> findByStatus(String status);

// Or JPQL
@Query("SELECT o FROM Order o JOIN FETCH o.user WHERE o.status = :status")
List<Order> findActiveOrders(@Param("status") String status);
```

### Connection Pooling

```
Application → Connection Pool → Database
             (reuse connections)
```

**PgBouncer (PostgreSQL)**:
```ini
# pgbouncer.ini
[databases]
mydb = host=localhost port=5432 dbname=mydb

[pgbouncer]
pool_mode = transaction    # release connection after each transaction
max_client_conn = 1000     # max client connections
default_pool_size = 25     # connections per database
min_pool_size = 5          # keep minimum connections warm
reserve_pool_size = 5      # extra connections for burst
```

**HikariCP (Java)**:
```yaml
# application.yml
spring:
  datasource:
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000   # 30s
      idle-timeout: 600000        # 10min
      max-lifetime: 1800000       # 30min
      leak-detection-threshold: 60000  # warn if connection held >60s
```

Pool sizing rule of thumb:
```
optimal_pool_size = (core_count * 2) + effective_spindle_count
# For SSD: ~10-20 connections per CPU core
# For most apps: 20-50 connections is sufficient
```

### Slow Query Logging

```sql
-- PostgreSQL: enable slow query logging
ALTER SYSTEM SET log_min_duration_statement = 200;  -- log queries >200ms
ALTER SYSTEM SET log_statement = 'none';             -- don't log all queries
SELECT pg_reload_conf();

-- Find top slow queries (pg_stat_statements extension)
SELECT query, calls, mean_exec_time, total_exec_time
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 20;
```

```sql
-- MySQL: slow query log
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 0.2;  -- 200ms threshold
-- Analyze with: mysqldumpslow /var/log/mysql/slow.log
```

### Query Optimization Checklist
1. **Check EXPLAIN**: is it using indexes? How many rows scanned?
2. **Add missing indexes**: for WHERE, JOIN, ORDER BY columns
3. **Avoid SELECT ***: fetch only needed columns
4. **Limit result sets**: use LIMIT/OFFSET or cursor pagination
5. **Batch operations**: INSERT ... VALUES (bulk) instead of row-by-row
6. **Denormalize hot paths**: pre-compute aggregates, materialized views
7. **Update statistics**: `ANALYZE table_name` for accurate query plans

## Przykłady

### Example: Optimizing a slow dashboard query
```sql
-- Before: 3.2 seconds (Seq Scan on 10M rows)
SELECT DATE(created_at), COUNT(*), SUM(total)
FROM orders WHERE status = 'completed'
GROUP BY DATE(created_at) ORDER BY 1 DESC LIMIT 30;

-- After: 12ms (Index Scan + covering index)
CREATE INDEX idx_orders_perf ON orders (status, created_at DESC) INCLUDE (total);
-- Same query now uses Index Only Scan
```

### Example: Cursor pagination vs OFFSET
```sql
-- BAD: OFFSET skips rows (slow for deep pages)
SELECT * FROM products ORDER BY id LIMIT 20 OFFSET 10000;  -- scans 10020 rows

-- GOOD: Cursor pagination (constant time)
SELECT * FROM products WHERE id > 10000 ORDER BY id LIMIT 20;  -- scans 20 rows
```

### Example: Materialized view for analytics
```sql
CREATE MATERIALIZED VIEW daily_sales AS
SELECT DATE(created_at) AS day, category, COUNT(*) AS orders, SUM(total) AS revenue
FROM orders JOIN products ON products.id = orders.product_id
WHERE status = 'completed'
GROUP BY DATE(created_at), category;

-- Refresh periodically (not on every query)
REFRESH MATERIALIZED VIEW CONCURRENTLY daily_sales;
```

## Anty-wzorce

1. **Indexing every column**: indexes slow down writes and consume storage — index only queried columns
2. **Ignoring EXPLAIN output**: guessing at performance issues wastes time — always check the query plan
3. **SELECT * in production**: fetching unused columns wastes I/O and memory
4. **No connection pooling**: opening a new connection per request adds 50-100ms overhead
5. **OFFSET for deep pagination**: OFFSET 100000 scans 100000 rows — use cursor/keyset pagination
6. **ORM-generated N+1 queries**: ORMs hide N+1 problems — enable query logging and review
7. **Premature denormalization**: normalize first, denormalize only when you have measured performance data
8. **Stale statistics**: outdated table statistics cause the query planner to choose bad plans — run ANALYZE regularly
