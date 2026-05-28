---
name: "Elasticsearch Patterns"
version: "1.0.0"
description: "Mapping, query DSL, aggregations, analyzers, ILM, relevance tuning"
tags:
  - elasticsearch
  - search
  - opensearch
  - query-dsl
  - aggregations
  - full-text-search
  - analytics
---

# Elasticsearch Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie mappings i analyzers dla full-text search
- Budowanie złożonych zapytań z Query DSL (bool, multi_match, nested)
- Implementacja aggregations do analytics i dashboardów
- Tuning relevance (boosting, function_score, custom scoring)
- Konfiguracja Index Lifecycle Management (ILM) dla log/time-series data
- Optymalizacja wydajności (sharding, replicas, bulk indexing)
- Praca z OpenSearch (AWS-managed fork)

## Instrukcje

### Index Mapping Design
```json
// Explicit mapping — always define mappings, don't rely on dynamic mapping
PUT /products
{
  "settings": {
    "number_of_shards": 3,
    "number_of_replicas": 1,
    "analysis": {
      "analyzer": {
        "product_analyzer": {
          "type": "custom",
          "tokenizer": "standard",
          "filter": ["lowercase", "synonym_filter", "stemmer"]
        }
      },
      "filter": {
        "synonym_filter": {
          "type": "synonym",
          "synonyms": ["laptop,notebook", "phone,mobile,cell"]
        }
      }
    }
  },
  "mappings": {
    "properties": {
      "name":        { "type": "text", "analyzer": "product_analyzer",
                       "fields": { "keyword": { "type": "keyword" } } },
      "description": { "type": "text", "analyzer": "product_analyzer" },
      "category":    { "type": "keyword" },
      "price":       { "type": "float" },
      "rating":      { "type": "float" },
      "tags":        { "type": "keyword" },
      "created_at":  { "type": "date" },
      "in_stock":    { "type": "boolean" },
      "specs":       { "type": "nested", "properties": {
        "key":   { "type": "keyword" },
        "value": { "type": "keyword" }
      }}
    }
  }
}
```

### Field Types Cheat Sheet
| Type | Use Case | Searchable | Aggregatable |
|------|----------|-----------|-------------|
| `text` | Full-text search (analyzed) | Yes (fuzzy, match) | No (use `.keyword`) |
| `keyword` | Exact match, filters, aggregations | Yes (term) | Yes |
| `integer/float` | Numeric range queries | Yes (range) | Yes |
| `date` | Time-based queries, ILM | Yes (range) | Yes |
| `boolean` | Flags, filters | Yes (term) | Yes |
| `nested` | Arrays of objects with independent queries | Yes (nested query) | Yes (nested agg) |
| `geo_point` | Location-based search | Yes (geo_distance) | Yes |

### Query DSL — Common Patterns
```json
// Bool query — combine multiple conditions
GET /products/_search
{
  "query": {
    "bool": {
      "must": [
        { "multi_match": {
          "query": "wireless headphones",
          "fields": ["name^3", "description", "tags^2"],
          "type": "best_fields",
          "fuzziness": "AUTO"
        }}
      ],
      "filter": [
        { "term": { "in_stock": true } },
        { "range": { "price": { "gte": 20, "lte": 200 } } },
        { "terms": { "category": ["electronics", "audio"] } }
      ],
      "should": [
        { "term": { "tags": { "value": "bestseller", "boost": 2.0 } } },
        { "range": { "rating": { "gte": 4.0, "boost": 1.5 } } }
      ],
      "minimum_should_match": 0
    }
  },
  "sort": [
    { "_score": "desc" },
    { "created_at": "desc" }
  ],
  "from": 0,
  "size": 20
}
```

```json
// Nested query — query inside nested objects
{
  "query": {
    "nested": {
      "path": "specs",
      "query": {
        "bool": {
          "must": [
            { "term": { "specs.key": "color" } },
            { "term": { "specs.value": "black" } }
          ]
        }
      }
    }
  }
}
```

### Aggregations (Analytics)
```json
// Multi-level aggregation: category → avg price + rating distribution
GET /products/_search
{
  "size": 0,
  "aggs": {
    "by_category": {
      "terms": { "field": "category", "size": 20 },
      "aggs": {
        "avg_price": { "avg": { "field": "price" } },
        "price_ranges": {
          "range": {
            "field": "price",
            "ranges": [
              { "to": 50 },
              { "from": 50, "to": 200 },
              { "from": 200 }
            ]
          }
        },
        "rating_histogram": {
          "histogram": { "field": "rating", "interval": 1 }
        }
      }
    }
  }
}
```

```json
// Date histogram for time-series analytics
{
  "aggs": {
    "orders_over_time": {
      "date_histogram": {
        "field": "created_at",
        "calendar_interval": "week"
      },
      "aggs": {
        "total_revenue": { "sum": { "field": "total" } },
        "avg_order_value": { "avg": { "field": "total" } }
      }
    }
  }
}
```

### Relevance Tuning
```json
// function_score — boost by popularity and recency
{
  "query": {
    "function_score": {
      "query": { "match": { "name": "headphones" } },
      "functions": [
        { "field_value_factor": {
          "field": "sales_count",
          "modifier": "log1p",
          "factor": 0.5
        }},
        { "gauss": {
          "created_at": {
            "origin": "now",
            "scale": "30d",
            "decay": 0.5
          }
        }}
      ],
      "score_mode": "sum",
      "boost_mode": "multiply"
    }
  }
}
```

### Index Lifecycle Management (ILM)
```json
// Manage log indices: hot → warm → cold → delete
PUT _ilm/policy/logs_policy
{
  "policy": {
    "phases": {
      "hot":    { "actions": { "rollover": { "max_size": "50gb", "max_age": "1d" } } },
      "warm":   { "min_age": "7d", "actions": { "shrink": { "number_of_shards": 1 },
                  "forcemerge": { "max_num_segments": 1 } } },
      "cold":   { "min_age": "30d", "actions": { "allocate": { "number_of_replicas": 0 } } },
      "delete": { "min_age": "90d", "actions": { "delete": {} } }
    }
  }
}
```

### Bulk Indexing (performance)
```json
POST /_bulk
{ "index": { "_index": "products", "_id": "1" } }
{ "name": "Widget", "price": 29.99, "category": "electronics" }
{ "index": { "_index": "products", "_id": "2" } }
{ "name": "Gadget", "price": 49.99, "category": "electronics" }
```

Best practices: batch size 5-15MB, use `refresh_interval: -1` during bulk import, then reset.

## Przykłady

### Example: Autocomplete with completion suggester
```json
// Mapping
{ "suggest": { "type": "completion", "analyzer": "simple" } }

// Query
{ "suggest": { "product-suggest": {
  "prefix": "wire",
  "completion": { "field": "suggest", "size": 5, "fuzzy": { "fuzziness": 1 } }
}}}
```

### Example: E-commerce search with facets
Search "laptop" → results + faceted navigation (brand: Apple(12), Dell(8); price: $500-1000(15), $1000+(8); rating: 4+(18)).

### Example: Log analysis pipeline
Filebeat → Logstash (parse, enrich) → Elasticsearch (index with ILM) → Kibana (dashboards).
Index pattern: `logs-app-2024.01.15` with daily rollover.

## Anty-wzorce

1. **Dynamic mapping in production**: auto-detected types are often wrong — always define explicit mappings
2. **Too many shards**: each shard has overhead — aim for 10-50GB per shard, not thousands of tiny shards
3. **Using Elasticsearch as primary database**: ES is a search engine, not a database — no transactions, eventual consistency
4. **Nested objects everywhere**: nested queries are expensive — flatten when possible
5. **No ILM for time-series data**: indices grow forever without lifecycle management
6. **Searching with `match_all` + client-side filtering**: let ES do the filtering — use query DSL
7. **Ignoring `_score` explanation**: use `explain: true` to understand why results rank the way they do
8. **Single index for everything**: separate indices by data type and access pattern for optimal performance
