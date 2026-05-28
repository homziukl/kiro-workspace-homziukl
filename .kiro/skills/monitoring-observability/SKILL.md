---
name: "Monitoring & Observability"
version: "1.0.0"
description: "Prometheus, Grafana, Datadog, OpenTelemetry, SLI/SLO definition, alerting strategies"
tags:
  - monitoring
  - observability
  - prometheus
  - grafana
  - opentelemetry
  - slo
  - alerting
---

# Monitoring & Observability

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik konfiguruje monitoring (Prometheus, Grafana, Datadog)
- Definiowanie SLI/SLO/SLA dla serwisów
- Implementacja OpenTelemetry (traces, metrics, logs)
- Projektowanie strategii alertingu
- Troubleshooting problemów z wydajnością lub dostępnością
- Tworzenie dashboardów operacyjnych

## Instrukcje

### Three Pillars of Observability
1. **Metrics**: numerical measurements over time (counters, gauges, histograms)
2. **Logs**: discrete events with context (structured JSON preferred)
3. **Traces**: request flow across services (distributed tracing)

### Four Golden Signals (Google SRE)
Monitor these for every service:
1. **Latency**: time to serve a request (p50, p95, p99)
2. **Traffic**: demand on the system (requests/sec, concurrent users)
3. **Errors**: rate of failed requests (5xx, timeouts, business errors)
4. **Saturation**: how "full" the system is (CPU, memory, disk, connections)

### SLI/SLO/SLA Definitions
```
SLI (Service Level Indicator): measurable metric
  Example: "Percentage of requests completing in <200ms"

SLO (Service Level Objective): target for the SLI
  Example: "99.9% of requests complete in <200ms over 30 days"

SLA (Service Level Agreement): contractual commitment with consequences
  Example: "99.9% uptime or customer gets service credits"

Error Budget = 1 - SLO
  Example: 99.9% SLO → 0.1% error budget → 43.2 minutes/month of allowed downtime
```

### SLO Examples by Service Type
| Service Type | SLI | SLO Target |
|---|---|---|
| API endpoint | Latency p99 < 200ms | 99.9% |
| Web page | Time to Interactive < 3s | 99.5% |
| Background job | Completion within SLA | 99.0% |
| Database | Query latency p95 < 50ms | 99.95% |
| Payment processing | Success rate | 99.99% |

### Prometheus Metrics Types
```
# Counter: only goes up (requests, errors, bytes)
http_requests_total{method="GET", status="200"} 1234

# Gauge: goes up and down (temperature, queue size, active connections)
active_connections 42

# Histogram: distribution of values (latency, request size)
http_request_duration_seconds_bucket{le="0.1"} 500
http_request_duration_seconds_bucket{le="0.5"} 900
http_request_duration_seconds_bucket{le="1.0"} 950
```

### OpenTelemetry Setup (Node.js)
```typescript
import { NodeSDK } from '@opentelemetry/sdk-node';
import { OTLPTraceExporter } from '@opentelemetry/exporter-trace-otlp-http';
import { OTLPMetricExporter } from '@opentelemetry/exporter-metrics-otlp-http';
import { getNodeAutoInstrumentations } from '@opentelemetry/auto-instrumentations-node';

const sdk = new NodeSDK({
  traceExporter: new OTLPTraceExporter({ url: 'http://otel-collector:4318/v1/traces' }),
  metricReader: new PeriodicExportingMetricReader({
    exporter: new OTLPMetricExporter({ url: 'http://otel-collector:4318/v1/metrics' }),
  }),
  instrumentations: [getNodeAutoInstrumentations()],
});
sdk.start();
```

### Alerting Best Practices
- **Alert on symptoms, not causes**: "error rate > 1%" not "CPU > 80%"
- **Every alert must be actionable**: if you can't do anything, it's not an alert
- **Severity levels**: P1 (page immediately), P2 (page during business hours), P3 (ticket)
- **Alert fatigue kills**: too many alerts = all alerts ignored
- **Include runbook link**: every alert should link to a runbook with steps to resolve

### Alert Template
```yaml
# Prometheus alerting rule
groups:
  - name: api-alerts
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) / rate(http_requests_total[5m]) > 0.01
        for: 5m                    # Must persist for 5 minutes
        labels:
          severity: critical
        annotations:
          summary: "High error rate on {{ $labels.service }}"
          description: "Error rate is {{ $value | humanizePercentage }} (threshold: 1%)"
          runbook: "https://wiki.example.com/runbooks/high-error-rate"
```

### Dashboard Design Principles
- **USE method** per resource: Utilization, Saturation, Errors
- **RED method** per service: Rate, Errors, Duration
- Top row: key SLOs and error budget remaining
- Second row: golden signals (latency, traffic, errors, saturation)
- Lower rows: detailed breakdowns (per endpoint, per instance)
- Time range: default 6h, with 24h and 7d options

## Przykłady

### Example: SLO dashboard layout
```
┌─────────────────────────────────────────────────┐
│ SLO Status: 99.92% (target: 99.9%) ✅          │
│ Error Budget Remaining: 68% (13.2 min left)     │
├────────────────────┬────────────────────────────┤
│ Latency p99: 145ms │ Error Rate: 0.08%          │
│ Traffic: 1.2k rps  │ Saturation: CPU 45%        │
├────────────────────┴────────────────────────────┤
│ [Latency distribution chart over time]          │
│ [Error rate by endpoint]                        │
│ [Traffic pattern with anomaly detection]        │
└─────────────────────────────────────────────────┘
```

## Anty-wzorce

1. **Monitoring without SLOs**: collecting metrics without knowing what "good" looks like
2. **Alert on every metric**: CPU > 80% alert at 3 AM — is it actually a problem?
3. **No distributed tracing**: can't follow a request across microservices
4. **Dashboard overload**: 50 panels nobody looks at — focus on golden signals
5. **Logs without structure**: grep-ing through unstructured text — use structured JSON logging
6. **No error budget**: shipping features without tracking reliability impact
7. **Monitoring as afterthought**: add observability from day one, not after the first outage
