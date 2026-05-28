---
name: "Structured Logging"
version: "1.0.0"
description: "JSON logging, correlation IDs, error context, log levels, error aggregation (Sentry, Datadog)"
tags:
  - logging
  - structured-logging
  - json-logging
  - correlation-id
  - elk
  - cloudwatch
  - sentry
---

# Structured Logging

## Kiedy używać
Aktywuj ten skill gdy:
- Setting up structured (JSON) logging for applications
- Implementing correlation IDs for request tracing across services
- Choosing log levels and defining logging standards
- Integrating with log aggregation (ELK, CloudWatch, Datadog)
- Setting up log-based alerting and dashboards
- Implementing error tracking (Sentry, Datadog APM)

## Instrukcje

### Structured Log Format
```json
{
  "timestamp": "2025-01-15T10:30:00.123Z",
  "level": "error",
  "message": "Failed to process order",
  "service": "order-service",
  "correlationId": "req-abc-123",
  "userId": "usr-456",
  "orderId": "ord-789",
  "error": {
    "name": "PaymentError",
    "message": "Card declined",
    "code": "CARD_DECLINED",
    "stack": "PaymentError: Card declined\n    at processPayment..."
  },
  "duration_ms": 234,
  "environment": "production"
}
```

### Log Levels
```
FATAL: system is unusable, immediate action required
  → process crash, data corruption, security breach
ERROR: operation failed, requires attention
  → payment failed, external service down, unhandled exception
WARN: unexpected but recoverable, potential issue
  → retry succeeded, deprecated API used, slow query
INFO: significant business events
  → order created, user logged in, deployment completed
DEBUG: detailed diagnostic information
  → function entry/exit, variable values, SQL queries
TRACE: very detailed, high-volume diagnostic
  → HTTP request/response bodies, cache hits/misses

Production: INFO and above (ERROR, WARN, INFO)
Staging: DEBUG and above
Development: TRACE and above
```

### Correlation ID Implementation
```typescript
// Middleware: extract or generate correlation ID
function correlationMiddleware(req, res, next) {
  const correlationId = req.headers['x-correlation-id'] || crypto.randomUUID();
  req.correlationId = correlationId;
  res.setHeader('x-correlation-id', correlationId);

  // Attach to async context (Node.js AsyncLocalStorage)
  asyncLocalStorage.run({ correlationId }, () => next());
}

// Logger automatically includes correlation ID
function getLogger() {
  const store = asyncLocalStorage.getStore();
  return logger.child({ correlationId: store?.correlationId });
}

// Propagate to downstream services
const response = await fetch(serviceUrl, {
  headers: { 'x-correlation-id': req.correlationId },
});
```

### Library Setup
```typescript
// Node.js: pino (fastest JSON logger)
import pino from 'pino';
const logger = pino({
  level: process.env.LOG_LEVEL || 'info',
  formatters: {
    level: (label) => ({ level: label }),
  },
  timestamp: pino.stdTimeFunctions.isoTime,
  redact: ['req.headers.authorization', 'password', 'ssn'],
});

// Python: structlog
import structlog
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
)
log = structlog.get_logger()
log.info("order.created", order_id="ord-789", user_id="usr-456")
```

### Log-Based Alerting
```
Alert rules:
  ERROR rate > 10/min for 5 min → PagerDuty (P2)
  FATAL any occurrence → PagerDuty (P1)
  Specific error code > threshold → Slack notification
  No logs for 5 min (service down) → PagerDuty (P1)

CloudWatch Logs Insights:
  fields @timestamp, @message
  | filter level = "error"
  | stats count() by service, error.code
  | sort count desc
```

## Przykłady

### Example: Express.js with pino
```typescript
import express from 'express';
import pino from 'pino';
import pinoHttp from 'pino-http';

const logger = pino({ level: 'info' });
const app = express();
app.use(pinoHttp({ logger, autoLogging: { ignore: (req) => req.url === '/health' } }));

app.post('/orders', (req, res) => {
  req.log.info({ orderId: order.id, userId: req.user.id }, 'Order created');
  res.status(201).json(order);
});
```

## Anty-wzorce

1. **Unstructured text logs**: `console.log("Error: " + err)` — impossible to query, parse, or alert on
2. **Logging sensitive data**: passwords, tokens, PII in logs — use redaction (pino redact, structlog processors)
3. **No correlation ID**: without it, tracing a request across services is impossible
4. **Logging at wrong level**: INFO for debug details floods logs — use DEBUG/TRACE for diagnostics
5. **No log rotation/retention**: logs grow unbounded — set retention policies (30 days hot, 90 days cold)
6. **console.log in production**: no structure, no levels, no context — use a proper logging library
7. **Logging in hot loops**: logging inside tight loops kills performance — log aggregated results
