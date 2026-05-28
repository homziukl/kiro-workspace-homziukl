---
name: "Structured Error Logging"
version: "1.0.0"
description: "JSON logging, correlation IDs, error context, log levels, error aggregation (Sentry, Datadog)"
tags:
  - logging
  - structured-logging
  - json-logs
  - correlation-id
  - sentry
  - datadog
  - observability
---

# Structured Error Logging

## Kiedy używać
Aktywuj ten skill gdy:
- Implementacja structured logging (JSON format)
- Propagacja correlation IDs przez distributed system
- Konfiguracja error aggregation (Sentry, Datadog, New Relic)
- Definiowanie log levels i error context strategy
- Pliki `**/logging/**`, `**/tracing/**` aktywują ten skill

## Instrukcje

### Structured Log Format (JSON)
```json
{
  "timestamp": "2024-01-15T10:30:00.123Z",
  "level": "error",
  "message": "Payment processing failed",
  "service": "payment-service",
  "traceId": "abc-123-def-456",
  "spanId": "span-789",
  "userId": "user-42",
  "orderId": "order-123",
  "error": {
    "type": "PaymentGatewayError",
    "message": "Card declined",
    "code": "CARD_DECLINED",
    "stack": "PaymentGatewayError: Card declined\n    at processPayment..."
  },
  "context": {
    "amount": 9999,
    "currency": "usd",
    "gateway": "stripe",
    "attempt": 2
  }
}
```

### Log Levels
| Level | When | Example |
|-------|------|---------|
| FATAL | App cannot continue | Database connection permanently lost |
| ERROR | Operation failed, needs attention | Payment failed after all retries |
| WARN | Unexpected but recoverable | Cache miss, fallback used |
| INFO | Normal business events | Order created, user logged in |
| DEBUG | Development troubleshooting | SQL query, request/response body |
| TRACE | Very detailed flow | Function entry/exit, variable values |

Production: INFO and above. Debug: DEBUG and above. Never TRACE in production.

### Correlation ID Propagation
```typescript
import { AsyncLocalStorage } from 'async_hooks';
import { v4 as uuid } from 'uuid';

const context = new AsyncLocalStorage<{ traceId: string }>();

// Middleware: extract or generate correlation ID
app.use((req, res, next) => {
  const traceId = req.headers['x-trace-id'] as string || uuid();
  res.setHeader('x-trace-id', traceId);
  context.run({ traceId }, () => next());
});

// Logger: automatically includes traceId
function log(level: string, message: string, data?: Record<string, any>) {
  const ctx = context.getStore();
  console.log(JSON.stringify({
    timestamp: new Date().toISOString(),
    level,
    message,
    traceId: ctx?.traceId,
    ...data,
  }));
}

// Usage anywhere in the request lifecycle
log('info', 'Order created', { orderId: '123', userId: '42' });
```

### Sentry Integration
```typescript
import * as Sentry from '@sentry/node';

Sentry.init({
  dsn: process.env.SENTRY_DSN,
  environment: process.env.NODE_ENV,
  tracesSampleRate: 0.1,  // 10% of transactions
  beforeSend(event) {
    // Scrub PII
    if (event.user) { delete event.user.email; }
    return event;
  },
});

// Capture with context
try {
  await processOrder(order);
} catch (error) {
  Sentry.withScope((scope) => {
    scope.setTag('order_id', order.id);
    scope.setContext('order', { amount: order.amount, items: order.items.length });
    scope.setUser({ id: order.userId });
    Sentry.captureException(error);
  });
  throw error;
}
```

### Python Structured Logging
```python
import structlog
import logging

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
)

log = structlog.get_logger()

# Bind context for entire request
structlog.contextvars.bind_contextvars(trace_id=trace_id, user_id=user_id)

log.info("order_created", order_id="123", amount=99.99)
log.error("payment_failed", order_id="123", error_code="CARD_DECLINED")
```

### Error Context Best Practices
```
ALWAYS include:
  - timestamp (ISO 8601)
  - log level
  - service name
  - trace/correlation ID
  - error type and message

INCLUDE when available:
  - user ID (anonymized if needed)
  - request ID
  - relevant entity IDs (order, product, etc.)
  - operation context (what was being attempted)
  - retry attempt number

NEVER include:
  - Passwords, tokens, API keys
  - Full credit card numbers
  - PII without consent (email, phone, address)
  - Request/response bodies with sensitive data
```

## Przykłady

### Example: Error aggregation dashboard
```
Sentry/Datadog Error Dashboard:
  - Error rate: 0.5% (target: <1%)
  - Top errors: PaymentGatewayTimeout (45%), ValidationError (30%), DbConnectionError (25%)
  - New errors this week: 2
  - Resolved this week: 5
  - Alert: PaymentGatewayTimeout spike at 14:30 UTC
```

## Anty-wzorce

1. **Unstructured logs**: `console.log("error happened")` — use JSON structured logging
2. **No correlation ID**: can't trace request across services — propagate trace ID in headers
3. **Logging PII**: passwords, tokens in logs — scrub sensitive data before logging
4. **Too verbose in production**: DEBUG level in prod fills storage — use INFO+ in production
5. **No error grouping**: every occurrence is a separate alert — use Sentry/Datadog for deduplication
6. **Logging without context**: "Error occurred" with no details — include entity IDs, operation, attempt
7. **No log rotation**: logs fill disk → service crashes — configure rotation and retention
8. **Alerting on every error**: alert fatigue → real issues ignored — alert on rate changes, not individual errors
