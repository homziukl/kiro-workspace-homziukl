---
name: "Grafana as Code"
version: "1.0.0"
description: "Grafana dashboard JSON/YAML provisioning, alerting rules, variables, panel types, and infrastructure-as-code patterns"
tags:
  - grafana
  - monitoring
  - dashboards
  - provisioning
  - alerting
  - observability
---

# Grafana as Code

## Kiedy używać
Aktywuj ten skill gdy:
- Creating Grafana dashboards as JSON/YAML (version-controlled)
- Setting up Grafana provisioning (datasources, dashboards, alerting)
- Configuring Grafana alerting rules and notification channels
- Using template variables for dynamic dashboards
- Choosing panel types (time series, stat, table, heatmap, logs)
- Automating dashboard deployment with Terraform or Grafonnet

## Instrukcje

### Dashboard JSON Structure
```json
{
  "dashboard": {
    "title": "Service Health",
    "uid": "service-health-v1",
    "tags": ["production", "sre"],
    "timezone": "browser",
    "refresh": "30s",
    "time": { "from": "now-6h", "to": "now" },
    "templating": {
      "list": [
        {
          "name": "service",
          "type": "query",
          "datasource": "Prometheus",
          "query": "label_values(up, service)",
          "multi": true,
          "includeAll": true
        }
      ]
    },
    "panels": []
  }
}
```

### Panel Types and When to Use
```
Time Series: metrics over time (latency, throughput, error rate)
Stat: single big number with optional sparkline (current value)
Gauge: value against min/max range (CPU %, disk usage)
Bar Gauge: horizontal bars for comparison across instances
Table: tabular data, logs, top-N lists
Heatmap: distribution over time (latency percentiles)
Logs: log lines from Loki/Elasticsearch
Alert List: active alerts summary
```

### Provisioning Directory Structure
```
grafana/
├── provisioning/
│   ├── datasources/
│   │   └── prometheus.yaml
│   ├── dashboards/
│   │   └── default.yaml      # dashboard provider config
│   └── alerting/
│       └── rules.yaml
├── dashboards/
│   ├── service-health.json
│   ├── infrastructure.json
│   └── business-metrics.json
└── docker-compose.yaml
```

### Alerting Rules
```yaml
# provisioning/alerting/rules.yaml
apiVersion: 1
groups:
  - orgId: 1
    name: SRE Alerts
    folder: Production
    interval: 1m
    rules:
      - uid: high-error-rate
        title: High Error Rate
        condition: C
        data:
          - refId: A
            datasourceUid: prometheus
            model:
              expr: rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m])
          - refId: C
            datasourceUid: __expr__
            model:
              type: threshold
              conditions:
                - evaluator: { type: gt, params: [0.05] }
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Error rate above 5% for {{ $labels.service }}"
```

### Template Variables
```
Variable types:
  Query: dynamic values from datasource (label_values, metric names)
  Custom: static list of values (env: prod, staging, dev)
  Interval: auto-calculated time interval ($__interval)
  Datasource: switch between Prometheus instances

Usage in queries:
  rate(http_requests_total{service=~"$service"}[$__rate_interval])
  Multi-value: service=~"$service" (regex match for multiple selections)
```

## Przykłady

### Example: Prometheus time series panel
```json
{
  "type": "timeseries",
  "title": "Request Rate by Service",
  "datasource": "Prometheus",
  "targets": [
    {
      "expr": "sum(rate(http_requests_total{service=~\"$service\"}[5m])) by (service)",
      "legendFormat": "{{ service }}"
    }
  ],
  "fieldConfig": {
    "defaults": {
      "unit": "reqps",
      "thresholds": {
        "steps": [
          { "color": "green", "value": null },
          { "color": "yellow", "value": 100 },
          { "color": "red", "value": 500 }
        ]
      }
    }
  }
}
```

## Anty-wzorce

1. **Manual dashboard creation only**: always export to JSON and version control — manual dashboards are lost on Grafana upgrades
2. **No template variables**: hardcoded service/env names make dashboards inflexible — use variables
3. **Too many panels per dashboard**: 10-15 max — split into focused dashboards with links
4. **Alert on every metric**: alert fatigue — only alert on actionable, customer-impacting metrics
5. **No dashboard UID**: without stable UID, provisioning creates duplicates — always set `uid`
6. **Ignoring refresh interval**: 5s refresh on 100 panels kills Prometheus — use 30s-1m for overview dashboards
