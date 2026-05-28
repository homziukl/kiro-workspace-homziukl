---
name: "Database Migrations"
version: "1.0.0"
description: "Migration patterns for Prisma, Drizzle, Django, golang-migrate, Flyway — safe migrations, zero-downtime, rollback"
tags:
  - migrations
  - database
  - zero-downtime
  - rollback
  - schema-changes
---

# Database Migrations

## Kiedy używać
Przy zmianach schematu bazy danych. Aktywuj ten skill gdy:
- Dodajesz/usuwasz kolumny lub tabele
- Zmieniasz typy danych lub constraints
- Planujesz zero-downtime migration
- Potrzebujesz strategii rollback
- Pracujesz z Prisma, Django, Flyway, golang-migrate lub Drizzle

## Instrukcje
1. **Always reversible**: każda migracja powinna mieć `down` / rollback
2. **Zero-downtime pattern**: add column (nullable) → deploy new code → backfill → add constraint
3. **Never drop in one step**: rename → deprecate → migrate data → drop (w osobnych deploymentach)
4. **Backward compatible**: nowy kod musi działać ze starym schematem (i odwrotnie)
5. **Small migrations**: jedna zmiana per migracja, nie łącz wielu zmian
6. **Test migrations**: uruchom migrację na kopii produkcyjnej bazy przed deploymentem
7. **Lock awareness**: `ALTER TABLE` może lockować tabelę — używaj `CONCURRENTLY` dla indeksów
8. **Data migrations**: oddziel schema migrations od data migrations
9. **Naming**: timestamp prefix + opisowa nazwa (`20241215_add_email_verified_to_users`)
10. **Backup**: ZAWSZE backup przed migracją na produkcji

## Przykłady

```sql
-- Zero-downtime: add column safely
-- Step 1: Add nullable column (no lock)
ALTER TABLE users ADD COLUMN email_verified boolean;

-- Step 2: Backfill data (batched, no lock)
UPDATE users SET email_verified = false WHERE email_verified IS NULL;

-- Step 3: Add constraint (after all rows filled)
ALTER TABLE users ALTER COLUMN email_verified SET NOT NULL;
ALTER TABLE users ALTER COLUMN email_verified SET DEFAULT false;
```

```sql
-- Safe index creation (no table lock)
CREATE INDEX CONCURRENTLY idx_users_email ON users(email);
```

```python
# Django migration with RunPython
from django.db import migrations

def backfill_email_verified(apps, schema_editor):
    User = apps.get_model("users", "User")
    User.objects.filter(email_verified__isnull=True).update(email_verified=False)

class Migration(migrations.Migration):
    dependencies = [("users", "0005_add_email_verified")]
    operations = [
        migrations.RunPython(backfill_email_verified, migrations.RunPython.noop),
    ]
```

```typescript
// Prisma migration
// prisma/migrations/20241215_add_email_verified/migration.sql
ALTER TABLE "users" ADD COLUMN "email_verified" BOOLEAN;
-- Backfill in separate step
UPDATE "users" SET "email_verified" = false WHERE "email_verified" IS NULL;
ALTER TABLE "users" ALTER COLUMN "email_verified" SET NOT NULL;
ALTER TABLE "users" ALTER COLUMN "email_verified" SET DEFAULT false;
```

```go
// golang-migrate
// migrations/000001_add_email_verified.up.sql
ALTER TABLE users ADD COLUMN email_verified boolean;

// migrations/000001_add_email_verified.down.sql
ALTER TABLE users DROP COLUMN email_verified;
```

## Anty-wzorce
- `DROP COLUMN` bez backupu (nieodwracalna utrata danych)
- `ALTER TABLE ... NOT NULL` bez backfill (fail na istniejących NULL rows)
- `CREATE INDEX` bez `CONCURRENTLY` (lockuje tabelę na produkcji)
- Schema + data migration w jednym kroku (trudne do rollback)
- Brak `down` migration (nie można cofnąć zmian)
- Migracja na produkcji bez testu na kopii bazy
- Duże data migrations bez batching (timeout, lock)
- Zmiana typu kolumny bez pośredniego kroku (data loss risk)
