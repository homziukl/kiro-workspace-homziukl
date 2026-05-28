---
name: "Data Engineering"
version: "1.0.0"
description: "ETL/ELT, data lake, stream processing (Kafka, Kinesis), data quality, governance"
tags:
  - data-engineering
  - etl
  - kafka
  - data-lake
  - stream-processing
  - data-quality
---

# Data Engineering

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie ETL/ELT pipelines
- Praca z data lake / data warehouse architecture
- Stream processing z Apache Kafka, AWS Kinesis, Flink
- Implementacja data quality checks i data governance
- Batch vs stream processing decisions
- Praca z plikami w `**/etl/**`, `**/pipelines/**`, `**/data-processing/**`

## Instrukcje

### ETL vs ELT

| Aspect | ETL | ELT |
|--------|-----|-----|
| Transform | Before loading (in pipeline) | After loading (in warehouse) |
| Best for | Structured data, compliance | Large volumes, cloud DW |
| Tools | Airflow, Luigi, Prefect | dbt, Snowflake, BigQuery |
| Flexibility | Schema-on-write | Schema-on-read |

### Data Lake Architecture (Medallion)
```
Bronze (Raw)     → Raw data as-is from sources (JSON, CSV, Parquet)
Silver (Cleaned) → Deduplicated, validated, typed, joined
Gold (Business)  → Aggregated, business-ready, optimized for queries
```

### Apache Kafka Patterns
```
Producer → Topic (partitioned) → Consumer Group

Key concepts:
- Topic: named stream of records
- Partition: ordered, immutable sequence (parallelism unit)
- Consumer Group: each partition consumed by one consumer in group
- Offset: position in partition (consumer tracks progress)
```

```typescript
// Producer: send events to topic
await producer.send({
  topic: 'order-events',
  messages: [{ key: orderId, value: JSON.stringify(event) }],
});

// Consumer: process events
await consumer.subscribe({ topic: 'order-events', fromBeginning: false });
await consumer.run({
  eachMessage: async ({ topic, partition, message }) => {
    const event = JSON.parse(message.value.toString());
    await processEvent(event);
  },
});
```

### Stream Processing Patterns
| Pattern | Description | Use Case |
|---------|-------------|----------|
| Filter | Drop events not matching criteria | Remove test data |
| Map | Transform each event | Enrich with lookup data |
| Aggregate | Combine events in window | Count per minute |
| Join | Combine two streams | Enrich orders with customer data |
| Windowing | Group by time window | Tumbling, sliding, session windows |

### Data Quality Framework
```python
# Great Expectations example
expectation_suite = context.create_expectation_suite("orders")
validator = context.get_validator(batch_request, expectation_suite)

validator.expect_column_values_to_not_be_null("order_id")
validator.expect_column_values_to_be_between("amount", min_value=0, max_value=100000)
validator.expect_column_values_to_be_in_set("status", ["pending", "shipped", "delivered"])
validator.expect_column_values_to_be_unique("order_id")
```

Dimensions: completeness, accuracy, consistency, timeliness, uniqueness, validity.

### Data Governance
- **Catalog**: metadata registry (what data exists, where, who owns it)
- **Lineage**: track data from source to destination (impact analysis)
- **Access control**: who can read/write what data (RBAC, column-level)
- **PII handling**: masking, encryption, retention policies
- **Schema registry**: versioned schemas for events (Avro, Protobuf)

### Batch vs Stream Decision
| Factor | Batch | Stream |
|--------|-------|--------|
| Latency | Minutes to hours | Seconds to milliseconds |
| Complexity | Lower | Higher |
| Cost | Lower (scheduled) | Higher (always running) |
| Use case | Reports, ML training | Real-time dashboards, alerts |

## Przykłady

### Example: Airflow DAG
```python
from airflow import DAG
from airflow.operators.python import PythonOperator

with DAG('daily_etl', schedule='@daily', catchup=False) as dag:
    extract = PythonOperator(task_id='extract', python_callable=extract_from_api)
    transform = PythonOperator(task_id='transform', python_callable=clean_and_validate)
    load = PythonOperator(task_id='load', python_callable=load_to_warehouse)
    quality = PythonOperator(task_id='quality_check', python_callable=run_expectations)

    extract >> transform >> load >> quality
```

### Example: dbt model (ELT transform)
```sql
-- models/gold/order_summary.sql
{{ config(materialized='incremental', unique_key='order_id') }}

SELECT
  o.id AS order_id,
  c.name AS customer_name,
  SUM(oi.quantity * oi.price) AS total_amount,
  COUNT(oi.id) AS item_count
FROM {{ ref('silver_orders') }} o
JOIN {{ ref('silver_customers') }} c ON o.customer_id = c.id
JOIN {{ ref('silver_order_items') }} oi ON o.id = oi.order_id
{% if is_incremental() %}
WHERE o.updated_at > (SELECT MAX(updated_at) FROM {{ this }})
{% endif %}
GROUP BY o.id, c.name
```

## Anty-wzorce

1. **No idempotency**: rerunning pipeline creates duplicates — use upsert or dedup
2. **No data quality checks**: garbage in, garbage out — validate at every stage
3. **Monolithic pipeline**: one giant job — break into stages with checkpoints
4. **No schema evolution**: breaking changes kill consumers — use schema registry
5. **Ignoring backpressure**: producer faster than consumer — use buffering and rate limiting
6. **No monitoring**: silent failures — alert on data freshness, volume, quality
7. **Storing PII in data lake without governance**: compliance risk — mask, encrypt, control access
8. **No lineage tracking**: can't trace data issues — implement end-to-end lineage
