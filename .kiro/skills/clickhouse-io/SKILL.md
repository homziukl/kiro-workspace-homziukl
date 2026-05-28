---
name: "ClickHouse IO"
version: "1.0.0"
description: "ClickHouse analytics, queries, data engineering"
tags:
  - clickhouse
  - analytics
  - data-engineering
  - olap
  - sql
---

# ClickHouse IO

## Kiedy używać
Przy pracy z ClickHouse — analityczną bazą danych kolumnową. Aktywuj gdy:
- Projektujesz schemat tabel z silnikami MergeTree
- Piszesz zapytania analityczne (aggregacje, window functions)
- Konfigurujesz materialized views do pre-agregacji
- Optymalizujesz wydajność zapytań (partycjonowanie, indeksy)
- Implementujesz pipeline ingestion danych
- Konfigurujesz TTL (Time-To-Live) dla automatycznego usuwania starych danych

## Instrukcje
1. **Silniki tabel**: MergeTree (domyślny), ReplacingMergeTree (deduplikacja), AggregatingMergeTree (pre-agregacja), CollapsingMergeTree (mutable data)
2. **ORDER BY**: klucz sortowania = klucz primary key w ClickHouse. Wybieraj kolumny od najczęściej filtrowanych do najrzadziej
3. **PARTITION BY**: partycjonuj po dacie (toYYYYMM, toDate). Max ~1000 partycji. Nie partycjonuj po kolumnach o wysokiej kardynalności
4. **Materialized Views**: twórz MV dla częstych agregacji — dane pre-obliczone przy INSERT, zapytania instant
5. **Typy danych**: LowCardinality(String) zamiast String dla kolumn z < 10k unikalnych wartości. Nullable tylko gdy naprawdę potrzebne (overhead)
6. **Ingestion**: batch INSERT (min. 1000 wierszy), unikaj pojedynczych INSERT. Używaj Buffer engine lub Kafka engine dla streamingu
7. **TTL**: `TTL created_at + INTERVAL 90 DAY` — automatyczne usuwanie starych danych. TTL na kolumnach do zerowania wartości
8. **Indeksy**: skip index (minmax, set, bloom_filter) dla kolumn nie w ORDER BY. Nie twórz indeksów na kolumnach w ORDER BY (redundantne)
9. **JOINy**: preferuj subqueries i IN nad JOIN. Jeśli JOIN konieczny — mniejsza tabela po prawej stronie
10. **Monitoring**: `system.query_log`, `system.parts`, `system.merges` — monitoruj rozmiar partów i czas merge

## Przykłady

```sql
-- Tabela z MergeTree, partycjonowaniem i TTL
CREATE TABLE events (
    event_date Date,
    event_time DateTime,
    user_id UInt64,
    event_type LowCardinality(String),
    properties String,
    revenue Decimal(18, 2)
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_type, user_id, event_time)
TTL event_date + INTERVAL 1 YEAR
SETTINGS index_granularity = 8192;

-- Materialized View dla dziennych agregacji
CREATE MATERIALIZED VIEW daily_revenue_mv
ENGINE = SummingMergeTree()
PARTITION BY toYYYYMM(event_date)
ORDER BY (event_date, event_type)
AS SELECT
    event_date,
    event_type,
    count() AS events_count,
    sum(revenue) AS total_revenue,
    uniq(user_id) AS unique_users
FROM events
GROUP BY event_date, event_type;

-- Zapytanie z arrayJoin i window function
SELECT
    user_id,
    event_type,
    revenue,
    runningAccumulate(sumState(revenue)) OVER (
        PARTITION BY user_id ORDER BY event_time
    ) AS cumulative_revenue
FROM events
WHERE event_date >= today() - 30;
```

## Anty-wzorce
- Pojedyncze INSERT zamiast batch (każdy INSERT tworzy nowy part → overhead merge)
- Partycjonowanie po kolumnie o wysokiej kardynalności (user_id) — tysiące partycji, degradacja wydajności
- Nullable wszędzie — dodaje overhead storage i query. Używaj domyślnych wartości (0, '') gdy możliwe
- JOIN dużych tabel bez filtrowania — ClickHouse nie ma query planner jak PostgreSQL
- UPDATE/DELETE jako główny pattern — ClickHouse to append-only, mutacje są kosztowne
- Brak ORDER BY w definicji tabeli — klucz sortowania jest kluczowy dla wydajności zapytań
- Ignorowanie `system.query_log` — to główne narzędzie do optymalizacji zapytań
