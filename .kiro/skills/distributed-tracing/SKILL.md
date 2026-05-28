---
name: "Distributed Tracing"
version: "1.0.0"
description: "OpenTelemetry, Jaeger, AWS X-Ray, span design, context propagation, sampling, trace debugging"
tags:
  - opentelemetry
  - tracing
  - jaeger
  - xray
  - observability
  - spans
  - context-propagation
---

# Distributed Tracing

## Kiedy używać
Aktywuj ten skill gdy:
- Implementing distributed tracing across microservices
- Setting up OpenTelemetry SDK and exporters
- Designing span hierarchies and naming conventions
- Configuring trace sampling strategies
- Debugging latency issues using traces
- Integrating with Jaeger, AWS X-Ray, Datadog APM, or Tempo

## Instrukcje

### OpenTelemetry Setup
```typescript
// Node.js: @opentelemetry/sdk-node
import { NodeSDK } from '@opentelemetry/sdk-node';
import { OTLPTraceExporter } from '@opentelemetry/exporter-trace-otlp-http';
import { getNodeAutoInstrumentations } from '@opentelemetry/auto-instrumentations-node';

const sdk = new NodeSDK({
  traceExporter: new OTLPTraceExporter({
    url: 'http://otel-collector:4318/v1/traces',
  }),
  instrumentations: [getNodeAutoInstrumentations()],
  serviceName: 'order-service',
});
sdk.start();
```

### Span Design
```
Naming convention: <component>.<operation>
  HTTP: GET /api/users/:id
  DB: db.query SELECT users
  Cache: cache.get user:123
  Queue: queue.publish order.created
  External: external.payment.charge

Span attributes (semantic conventions):
  http.method, http.url, http.status_code
  db.system, db.statement, db.name
  messaging.system, messaging.destination
  rpc.service, rpc.method

Span hierarchy:
  [HTTP Request] ← root span
    ├── [Auth Middleware] ← child span
    ├── [DB Query: get user] ← child span
    ├── [External: payment API] ← child span
    │   └── [HTTP Client: POST /charge] ← grandchild
    └── [Queue: publish order.created] ← child span
```

### Context Propagation
```
W3C Trace Context (standard):
  traceparent: 00-<trace-id>-<span-id>-<flags>
  tracestate: vendor=value

Propagation across services:
  HTTP: traceparent header (automatic with OTel instrumentation)
  Message queues: trace context in message headers/attributes
  gRPC: metadata headers

Cross-language: OTel SDKs in all languages propagate W3C format
```

### Sampling Strategies
```
Head-based sampling (at trace start):
  AlwaysOn: 100% — development, low-traffic services
  TraceIdRatio: 10% — high-traffic production
  ParentBased: follow parent's sampling decision

Tail-based sampling (at collector):
  Sample all errors (status_code >= 500)
  Sample slow traces (duration > 2s)
  Sample by attribute (specific user, feature flag)
  Drop health check traces

Recommended: ParentBased + tail-based at collector
  → consistent sampling within a trace
  → keep interesting traces (errors, slow)
```

### Debugging with Traces
```
Latency investigation:
  1. Find slow trace in Jaeger/X-Ray
  2. Identify longest span (bottleneck)
  3. Check span attributes (query, URL, error)
  4. Compare with normal traces (same endpoint, different duration)

Error investigation:
  1. Filter traces by error status
  2. Find the span where error originated
  3. Check span events (exception details)
  4. Follow the trace upstream to find root cause
```

## Przykłady

### Example: Custom span with attributes
```typescript
import { trace, SpanStatusCode } from '@opentelemetry/api';

const tracer = trace.getTracer('order-service');

async function processOrder(orderId: string) {
  return tracer.startActiveSpan('order.process', async (span) => {
    span.setAttribute('order.id', orderId);
    try {
      const result = await chargePayment(orderId);
      span.setAttribute('payment.amount', result.amount);
      span.setStatus({ code: SpanStatusCode.OK });
      return result;
    } catch (error) {
      span.setStatus({ code: SpanStatusCode.ERROR, message: error.message });
      span.recordException(error);
      throw error;
    } finally {
      span.end();
    }
  });
}
```

## Anty-wzorce

1. **No sampling in production**: 100% sampling at high traffic overwhelms storage — use 1-10% with tail-based for errors
2. **Too many spans**: creating spans for every function call adds overhead — span per I/O operation or business step
3. **Missing context propagation**: traces break at service boundaries — ensure headers are forwarded
4. **Generic span names**: "process" or "handle" — use descriptive names with operation type
5. **No error recording on spans**: set error status AND record exception — both are needed for debugging
6. **Ignoring trace context in async**: message queues and background jobs must propagate trace context
