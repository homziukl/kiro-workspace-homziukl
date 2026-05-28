---
name: "Database Patterns"
version: "1.0.0"
description: "Schema design, migration safety, query optimization, indexing, N+1 prevention"
tags:
  - database
  - sql
  - optimization
  - migrations
  - indexing
---

# Database Patterns

## Kiedy używać
Przy pracy z bazami danych. Aktywuj ten skill gdy:
- Projektujesz schemat bazy danych
- Piszesz lub optymalizujesz zapytania SQL
- Tworzysz migracje (dodawanie/usuwanie kolumn, indeksów)
- Diagnozujesz wolne zapytania (N+1, brak indeksów)
- Konfigurujesz connection pooling lub replikację

## Instrukcje
1. **Schema design**: normalizacja do 3NF, denormalizacja tylko gdy uzasadniona wydajnością
2. **Indexing**: indeksy na kolumnach w WHERE, JOIN, ORDER BY — ale nie na wszystkim (koszt zapisu)
3. **N+1 prevention**: używaj JOIN, eager loading, batch queries zamiast pętli z zapytaniami
4. **Migrations**: zawsze reversible, zero-downtime (add column → backfill → add constraint)
5. **Transactions**: ACID dla operacji wielokrokowych, izolacja READ COMMITTED jako domyślna
6. **Connection pooling**: PgBouncer/HikariCP, max connections = (CPU cores * 2) + disk spindles
7. **Query optimization**: EXPLAIN ANALYZE, unikaj SELECT *, limituj wyniki, używaj indeksów
8. **Soft delete**: `deleted_at` timestamp zamiast fizycznego usuwania (audit trail)
9. **UUID vs auto-increment**: UUID dla publicznych ID (bezpieczeństwo), auto-increment dla wewnętrznych FK
10. **Backup**: regularne backupy, testuj restore, point-in-time recovery

## Przykłady

```sql
-- GOOD: indexed query with EXPLAIN
EXPLAIN ANALYZE
SELECT u.name, COUNT(o.id) as order_count
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE u.created_at > '2024-01-01'
GROUP BY u.name
ORDER BY order_count DESC
LIMIT 20;

-- Create index for this query
CREATE INDEX idx_users_created_at ON users(created_at);
CREATE INDEX idx_orders_user_id ON orders(user_id);
```

```typescript
// GOOD: eager loading (prevents N+1)
const users = await prisma.user.findMany({
  include: { orders: true },
  take: 20,
});

// BAD: N+1 problem
const users = await prisma.user.findMany({ take: 20 });
for (const user of users) {
  user.orders = await prisma.order.findMany({ where: { userId: user.id } });
}
```

```sql
-- Safe migration: add nullable column first, then backfill
ALTER TABLE users ADD COLUMN email_verified boolean;
UPDATE users SET email_verified = false WHERE email_verified IS NULL;
ALTER TABLE users ALTER COLUMN email_verified SET NOT NULL;
ALTER TABLE users ALTER COLUMN email_verified SET DEFAULT false;
```

## Anty-wzorce
- SELECT * w produkcji (pobiera niepotrzebne kolumny)
- Brak indeksów na kolumnach w WHERE/JOIN
- N+1 queries w pętlach (1 query per rekord zamiast batch)
- Migracje z `DROP COLUMN` bez backupu
- Hardcoded connection strings w kodzie
- Brak connection pooling (nowe połączenie per request)
- Fizyczne DELETE bez soft delete (utrata audit trail)
- Brak EXPLAIN ANALYZE przy optymalizacji zapytań
