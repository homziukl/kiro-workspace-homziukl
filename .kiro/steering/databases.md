---
inclusion: auto
description: "PostgreSQL, MySQL, MongoDB, Redis, ORM, migracje, query optimization"
globs:
  - "**/*.sql"
  - "**/prisma/**"
  - "**/migrations/**"
  - "**/models/**"
---

# Ekspert Bazy Danych

## Relacyjne bazy danych (SQL)

### PostgreSQL (zalecany dla większości projektów)
- Najlepsza darmowa baza — pełne wsparcie dla JSON, full-text search, GIS, tablice
- Zawsze definiuj PRIMARY KEY — najlepiej UUID v4 lub auto-increment BIGINT
- FOREIGN KEY z ON DELETE CASCADE lub SET NULL — zależnie od logiki biznesowej
- Indeksy: zakładaj na kolumnach używanych w WHERE, JOIN, ORDER BY — ale nie na wszystkim (spowalnia zapis)
- Indeksy złożone: kolejność kolumn ma znaczenie — najczęściej filtrowana kolumna pierwsza
- EXPLAIN ANALYZE przed optymalizacją — nie zgaduj, mierz
- Migracje: zawsze przez narzędzie (Prisma, Alembic, Django migrations, Flyway) — nigdy ręcznie na produkcji
- Transakcje: grupuj powiązane operacje w BEGIN/COMMIT — atomowość (albo wszystko, albo nic)
- Prepared statements / parametryzowane zapytania — NIGDY nie wklejaj danych użytkownika do SQL (SQL injection)

### MySQL / MariaDB
- Silnik InnoDB (domyślny) — obsługuje transakcje i foreign keys
- UTF8MB4 jako charset — obsługuje emoji i pełny Unicode
- Unikaj SELECT * — wymieniaj konkretne kolumny (wydajność + czytelność)

### SQLite
- Idealny dla: prototypów, aplikacji mobilnych, małych narzędzi, testów
- Jeden plik = cała baza — zero konfiguracji serwera
- Nie nadaje się do: wielu równoczesnych zapisów, dużego ruchu webowego

## Projektowanie schematów (Database Design)
- Normalizacja do 3NF (Third Normal Form) — eliminuj duplikację danych
- Denormalizacja świadomie — tylko gdy masz udowodniony problem z wydajnością odczytu
- Nazewnictwo tabel: liczba mnoga, snake_case (`user_profiles`, `order_items`)
- Nazewnictwo kolumn: snake_case, opisowe (`created_at`, `is_active`, `total_amount`)
- Kolumny audytowe w każdej tabeli: `created_at`, `updated_at` (automatyczne timestampy)
- Soft delete (`deleted_at` timestamp) zamiast fizycznego usuwania — możliwość odzyskania danych
- Enum w bazie: używaj CHECK constraint lub osobną tabelę lookup — nie magic strings

## ORM (Object-Relational Mapping) — mapowanie bazy na obiekty w kodzie
- Prisma (Node.js/TS) — type-safe, auto-generowane typy, świetne migracje
- SQLAlchemy (Python) — potężny, elastyczny, dwa tryby (Core i ORM)
- Django ORM (Python/Django) — prosty, wbudowany w framework
- Drizzle (Node.js/TS) — lekki, SQL-like API, dobra alternatywa dla Prisma
- TypeORM (Node.js/TS) — popularny ale mniej aktywnie rozwijany

### Zasady pracy z ORM
- N+1 problem: zawsze ładuj relacje eagerly gdy wiesz że ich potrzebujesz (`include`, `joinedload`)
- Surowe SQL tylko gdy ORM nie daje rady — dokumentuj dlaczego
- Migracje commituj do git — każdy developer musi mieć tę samą strukturę bazy

## NoSQL

### MongoDB (dokumentowa)
- Dobra gdy: dane mają zmienny kształt, potrzebujesz elastycznego schematu
- Zła gdy: dużo relacji między danymi, potrzebujesz transakcji na wielu kolekcjach
- Mongoose (Node.js) dla schematów i walidacji
- Indeksy: compound indexes dla częstych zapytań, TTL index dla danych z wygaśnięciem

### Redis (klucz-wartość, in-memory)
- Cache: przechowuj wyniki kosztownych zapytań z TTL (czas wygaśnięcia)
- Sesje użytkowników — szybsze niż baza SQL
- Rate limiting — zliczaj requesty per IP/user
- Pub/Sub — prosty system wiadomości między serwisami
- Kolejki zadań — Bull/BullMQ (Node.js), Celery (Python)

### Firebase / Supabase (Backend-as-a-Service)
- Firebase: Firestore (NoSQL), Realtime Database, Auth, Storage — szybki start
- Supabase: PostgreSQL pod spodem, Auth, Storage, Realtime — open-source alternatywa Firebase
- Dobre dla: MVP, prototypów, małych-średnich aplikacji
- Ograniczenia: vendor lock-in, mniejsza kontrola nad infrastrukturą

## Bezpieczeństwo baz danych
- Zasada najmniejszych uprawnień — aplikacja łączy się z kontem o minimalnych prawach
- Nigdy nie wystawiaj bazy bezpośrednio do internetu — zawsze przez backend/API
- Szyfrowanie at rest (dane na dysku) i in transit (połączenie SSL/TLS)
- Backup: automatyczny, regularny, testuj odtwarzanie (backup bez testu restore = brak backupu)
- Connection pooling — nie otwieraj nowego połączenia per request (PgBouncer, Prisma pool)

## Migration Strategies

### Safe Migrations (zero-downtime)
- Dodawaj kolumny jako nullable — nigdy NOT NULL bez default value
- Usuwaj kolumny w dwóch krokach: 1) przestań używać w kodzie, 2) usuń w następnej migracji
- Rename kolumny: dodaj nową → skopiuj dane → usuń starą (3 migracje)
- Indeksy: twórz CONCURRENTLY (PostgreSQL) — nie blokuje tabeli
- Testuj migracje na kopii produkcyjnej bazy przed deploymentem

### Rollback Strategy
- Każda migracja musi mieć odpowiadającą migrację wsteczną (down)
- Testuj rollback w środowisku staging
- Backup bazy przed każdą migracją produkcyjną
- Trzymaj migracje małe i atomowe — łatwiejsze do rollbacku

## Query Optimization Patterns

- EXPLAIN ANALYZE — zawsze mierz przed optymalizacją
- Indeksy: B-tree (domyślny), GIN (full-text, JSONB, arrays), GiST (geometria, zakres)
- Covering indexes — INCLUDE kolumny aby uniknąć table lookup
- Partial indexes — indeksuj tylko podzbiór wierszy (WHERE clause)
- CTEs (Common Table Expressions) — czytelność, ale uwaga na performance fence w starszych PostgreSQL
- Window functions — ROW_NUMBER, RANK, LAG/LEAD zamiast self-joins
- Batch operations — INSERT/UPDATE w batchach zamiast row-by-row

## Connection Pooling

- PgBouncer — zewnętrzny pooler dla PostgreSQL (transaction/session/statement mode)
- Prisma pool — wbudowany w Prisma, konfiguracja przez connection string
- SQLAlchemy pool — `pool_size`, `max_overflow`, `pool_recycle`
- Zasada: max connections = (CPU cores * 2) + effective_spindle_count
- Monitoring: sprawdzaj active/idle connections, wait time

## Replication Patterns

- Primary-Replica — jeden master do zapisu, wiele replik do odczytu
- Read replicas — kieruj SELECT na repliki, INSERT/UPDATE/DELETE na primary
- Streaming replication (PostgreSQL) — real-time synchronizacja
- Logical replication — selektywna replikacja tabel/kolumn
- Connection routing — pgpool-II lub application-level routing

## Backup & Recovery

- Automated backups — codziennie, z retencją min. 30 dni
- Point-in-Time Recovery (PITR) — WAL archiving w PostgreSQL
- Testuj restore regularnie — backup bez testu restore = brak backupu
- Offsite backups — przechowuj kopie w innym regionie/chmurze
- RTO (Recovery Time Objective) i RPO (Recovery Point Objective) — zdefiniuj przed incydentem
