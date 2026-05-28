---
name: "Service Communication"
version: "1.0.0"
description: "Sync (REST, gRPC, GraphQL), async (event-driven, MQ, pub/sub), saga, idempotency, outbox, DLQ"
tags:
  - service-communication
  - messaging
  - event-driven
  - idempotency
  - outbox-pattern
  - dead-letter-queue
---

# Service Communication

## Kiedy używać
Aktywuj ten skill gdy:
- Wybór komunikacji między serwisami (sync vs async)
- Implementacja idempotency w API i event handlers
- Transactional outbox pattern (reliable event publishing)
- Dead letter queue (DLQ) handling
- Praca z plikami w `**/services/**`, `**/microservices/**`, `**/proto/**`
- Projektowanie event-driven architecture

## Instrukcje

### Sync vs Async Communication

| Aspect | Synchronous | Asynchronous |
|--------|-------------|--------------|
| Coupling | Temporal (both must be up) | Decoupled (producer doesn't wait) |
| Latency | Immediate response | Eventually processed |
| Failure | Cascading (caller blocked) | Isolated (message queued) |
| Use case | Query, real-time validation | Events, background processing |
| Protocols | REST, gRPC, GraphQL | Kafka, RabbitMQ, SQS, EventBridge |

### Idempotency
Same request processed multiple times produces the same result:
```typescript
// Idempotency key in header
async function processPayment(req: Request): Promise<Response> {
  const idempotencyKey = req.headers['idempotency-key'];

  // Check if already processed
  const existing = await db.idempotencyKeys.findOne({ key: idempotencyKey });
  if (existing) return existing.response;  // return cached response

  // Process and store result
  const result = await paymentGateway.charge(req.body);
  await db.idempotencyKeys.insert({
    key: idempotencyKey,
    response: result,
    expiresAt: addDays(new Date(), 7),
  });
  return result;
}
```

### Transactional Outbox Pattern
Reliably publish events alongside database writes:
```sql
-- In a single transaction:
BEGIN;
  INSERT INTO orders (id, customer_id, total) VALUES (...);
  INSERT INTO outbox (id, aggregate_id, event_type, payload)
    VALUES (uuid(), order_id, 'OrderPlaced', '{"total": 99.99}');
COMMIT;

-- Separate process polls outbox and publishes to message broker
-- Then marks outbox entry as published
```

Why: avoids dual-write problem (DB write succeeds but event publish fails).

### Dead Letter Queue (DLQ)
```
Main Queue → Consumer → Process
                ↓ (failure after N retries)
           Dead Letter Queue → Alert → Manual review / Reprocess
```

```typescript
// Consumer with retry and DLQ
async function handleMessage(message: Message): Promise<void> {
  try {
    await processOrder(message.body);
    await message.ack();
  } catch (error) {
    if (message.retryCount >= 3) {
      await dlq.send(message);  // move to DLQ
      await message.ack();       // remove from main queue
      await alertOps(error, message);
    } else {
      await message.nack();      // retry
    }
  }
}
```

### Event-Driven Patterns
| Pattern | Description |
|---------|-------------|
| Event Notification | Minimal event, consumer fetches details |
| Event-Carried State Transfer | Event contains full data, no callback needed |
| Event Sourcing | Events are the source of truth |
| CQRS | Separate read/write models via events |

### Request-Reply over Messaging
```
Requester → Request Queue → Responder
Requester ← Reply Queue   ← Responder
(correlation-id links request to reply)
```

### Pub/Sub vs Point-to-Point
| Pattern | Delivery | Use Case |
|---------|----------|----------|
| Pub/Sub (topic) | All subscribers get message | Events, notifications |
| Point-to-Point (queue) | One consumer gets message | Task distribution, work queue |

## Przykłady

### Example: Reliable order processing
```
1. API receives order → saves to DB + outbox (single transaction)
2. Outbox relay reads outbox → publishes OrderPlaced to Kafka
3. Payment Service consumes → processes payment (idempotent)
4. Inventory Service consumes → reserves stock (idempotent)
5. If payment fails → publishes PaymentFailed → compensating actions
```

### Example: API with idempotency middleware
```typescript
app.post('/api/orders', idempotencyMiddleware, async (req, res) => {
  const order = await orderService.create(req.body);
  res.status(201).json(order);
});
```

## Anty-wzorce

1. **Dual writes**: writing to DB and publishing event separately — use outbox pattern
2. **No idempotency**: duplicate messages cause duplicate processing
3. **Ignoring DLQ**: failed messages disappear — always configure DLQ with alerting
4. **Synchronous everything**: one slow service blocks the entire chain
5. **No correlation IDs**: can't trace request across services — propagate trace context
6. **Large event payloads**: events with 10MB data — use event notification + API callback
7. **No message ordering guarantee**: when order matters, use partition keys
8. **No backpressure handling**: consumer overwhelmed — use rate limiting and buffering
