---
name: "ETL Patterns"
version: "1.0.0"
description: "ETL/ELT pipeline, batch (Spark, dbt), stream (Kafka Streams, Flink), data quality, idempotent, orchestration (Airflow, Dagster)"
tags:
  - etl
  - elt
  - data-pipeline
  - airflow
  - dagster
  - dbt
  - kafka-streams
  - data-quality
---

# ETL Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Designing ETL/ELT data pipelines (batch or streaming)
- Choosing pipeline orchestration (Airflow, Dagster, Prefect)
- Implementing data transformations with dbt or Spark
- Building streaming pipelines (Kafka Streams, Flink)
- Implementing data quality checks and validation
- Ensuring idempotent and fault-tolerant pipeline execution

## Instrukcje

### ETL vs ELT
```
ETL (Extract → Transform → Load):
  Transform before loading into target
  Best for: data warehouses, complex transformations, data cleansing
  Tools: Spark, custom Python scripts, Talend

ELT (Extract → Load → Transform):
  Load raw data first, transform in target system
  Best for: cloud data warehouses (BigQuery, Snowflake, Redshift)
  Tools: dbt, SQL transformations, Fivetran + dbt

Modern approach: ELT with dbt
  1. Extract: Fivetran/Airbyte → raw data in warehouse
  2. Load: raw tables in staging schema
  3. Transform: dbt models (SQL) → clean tables in production schema
```

### Pipeline Orchestration
```
Apache Airflow:
  DAG-based, Python, mature ecosystem
  Best for: complex dependencies, large teams, established

Dagster:
  Asset-based, type-safe, modern UI
  Best for: data-aware orchestration, software-defined assets

Prefect:
  Flow-based, Python-native, cloud-first
  Best for: simple pipelines, quick setup

Key concepts:
  DAG: Directed Acyclic Graph of tasks
  Idempotency: re-running produces same result
  Backfill: re-process historical data
  SLA: alert if pipeline doesn't complete on time
```

### dbt Transformation
```sql
-- models/staging/stg_orders.sql
WITH source AS (
    SELECT * FROM {{ source('raw', 'orders') }}
),
cleaned AS (
    SELECT
        id AS order_id,
        customer_id,
        CAST(total_amount AS DECIMAL(10,2)) AS total_amount,
        CAST(created_at AS TIMESTAMP) AS created_at
    FROM source
    WHERE id IS NOT NULL
)
SELECT * FROM cleaned

-- models/marts/fct_daily_revenue.sql
SELECT
    DATE_TRUNC('day', created_at) AS date,
    COUNT(*) AS order_count,
    SUM(total_amount) AS revenue
FROM {{ ref('stg_orders') }}
GROUP BY 1
```

### Data Quality
```
Checks at each stage:
  Extract: row count, schema validation, freshness
  Transform: null checks, range validation, referential integrity
  Load: row count match, duplicate detection, data type validation

dbt tests:
  - unique: column has no duplicates
  - not_null: column has no nulls
  - accepted_values: column values in allowed set
  - relationships: foreign key exists in referenced table

Great Expectations (Python):
  expect_column_values_to_not_be_null("email")
  expect_column_values_to_be_between("age", 0, 150)
  expect_column_values_to_match_regex("email", r"^[\w.]+@[\w.]+$")
```

### Idempotent Pipeline Design
```
Principles:
  1. Use MERGE/UPSERT instead of INSERT (handle re-runs)
  2. Partition by date — overwrite entire partition on re-run
  3. Use watermarks for streaming (handle late-arriving data)
  4. Store processing state (last processed offset/timestamp)
  5. Deduplication key: natural key or event ID
```

## Przykłady

### Example: Airflow DAG
```python
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

with DAG('daily_revenue', start_date=datetime(2025, 1, 1),
         schedule_interval='@daily', catchup=False) as dag:

    extract = PythonOperator(task_id='extract', python_callable=extract_orders)
    transform = PythonOperator(task_id='transform', python_callable=transform_data)
    load = PythonOperator(task_id='load', python_callable=load_to_warehouse)
    quality = PythonOperator(task_id='quality_check', python_callable=run_dq_checks)

    extract >> transform >> load >> quality
```

## Anty-wzorce

1. **Non-idempotent pipelines**: re-running creates duplicates — always use UPSERT or partition overwrite
2. **No data quality checks**: garbage in, garbage out — validate at every stage
3. **Monolithic pipeline**: one giant script — break into small, testable, reusable steps
4. **No monitoring/alerting**: pipeline fails silently — alert on failure, SLA breach, data quality issues
5. **Hardcoded credentials**: use secrets manager — never embed DB passwords in pipeline code
6. **No backfill support**: pipelines must handle historical re-processing — parameterize by date range
