---
name: "Microservices Advanced"
version: "1.0.0"
description: "Service decomposition, saga pattern, circuit breakers, API gateway, service mesh, distributed tracing"
tags:
  - microservices
  - saga
  - circuit-breaker
  - api-gateway
  - service-mesh
  - distributed-tracing
---

# Microservices Advanced

## Kiedy używać
Aktywuj ten skill gdy:
- Dekompozycja monolitu na mikroserwisy
- Implementacja saga pattern (choreography vs orchestration)
- Konfiguracja circuit breakers i resilience patterns
- Projektowanie API gateway i service mesh
- Distributed tracing i observability w mikroserwisach
- Komenda `#architect` aktywuje ten skill

## Instrukcje

### Service Decomposition Strategies

#### By Business Capability
```
E-commerce:
  ├── Order Service      (order lifecycle)
  ├── Inventory Service  (stock management)
  ├── Payment Service    (payment processing)
  ├── Shipping Service   (delivery tracking)
  └── Notification Service (email, SMS, push)
```

#### By Subdomain (DDD)
- Core domain → custom-built, competitive advantage
- Supporting domain → custom or buy, necessary but not differentiating
- Generic domain → buy or open-source (auth, email, payments)

### Saga Pattern

#### Choreography (event-driven, no coordinator)
```
OrderService → OrderCreated event
  → PaymentService listens → PaymentProcessed event
    → InventoryService listens → StockReserved event
      → ShippingService listens → ShipmentCreated event
```
Compensation: each service publishes failure event, others compensate.

#### Orchestration (central coordinator)
```typescript
class OrderSaga {
  async execute(order: Order): Promise<void> {
    try {
      await this.paymentService.charge(order.total);
      await this.inventoryService.reserve(order.items);
      await this.shippingService.schedule(order);
    } catch (error) {
      // Compensate in reverse order
      await this.shippingService.cancel(order.id);
      await this.inventoryService.release(order.items);
      await this.paymentService.refund(order.total);
      throw error;
    }
  }
}
```

| Approach | Pros | Cons |
|----------|------|------|
| Choreography | Loose coupling, simple | Hard to track, complex flows |
| Orchestration | Clear flow, easy to debug | Central point of failure |

### Circuit Breaker Pattern
```
States: CLOSED → OPEN → HALF_OPEN → CLOSED

CLOSED:    requests pass through, failures counted
           → if failures > threshold → OPEN
OPEN:      requests fail immediately (fast fail)
           → after timeout → HALF_OPEN
HALF_OPEN: limited requests pass through
           → if success → CLOSED
           → if failure → OPEN
```

```typescript
// Using resilience4j (Java) or similar
const breaker = new CircuitBreaker({
  failureThreshold: 5,       // open after 5 failures
  successThreshold: 3,       // close after 3 successes in half-open
  timeout: 30000,            // 30s before trying half-open
  fallback: () => cachedData, // return cached data when open
});

const result = await breaker.execute(() => externalService.call());
```

### Resilience Patterns Summary
| Pattern | Purpose |
|---------|---------|
| Circuit Breaker | Stop cascading failures |
| Retry with backoff | Handle transient failures |
| Bulkhead | Isolate failures to one pool |
| Timeout | Prevent indefinite waiting |
| Fallback | Provide degraded response |
| Rate Limiter | Protect from overload |

### Distributed Tracing
```
Request → API Gateway (trace-id: abc123)
  → Order Service (span: create-order, parent: root)
    → Payment Service (span: process-payment, parent: create-order)
    → Inventory Service (span: reserve-stock, parent: create-order)
```

Propagate trace context via headers:
```
traceparent: 00-abc123-span456-01
```

Tools: OpenTelemetry, Jaeger, Zipkin, AWS X-Ray.

### Inter-Service Communication
| Pattern | Use When |
|---------|----------|
| Sync (REST/gRPC) | Need immediate response, simple request-reply |
| Async (events/MQ) | Fire-and-forget, eventual consistency OK |
| Saga | Multi-service transaction |
| API Gateway | Client-facing aggregation, auth, rate limiting |

## Przykłady

### Example: Strangler Fig migration
```
Phase 1: Route /api/orders → monolith (all traffic)
Phase 2: Route /api/orders → new Order Service (10% canary)
Phase 3: Route /api/orders → new Order Service (100%)
Phase 4: Remove order code from monolith
```

### Example: Service mesh with Istio
```yaml
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
spec:
  hosts: [order-service]
  http:
    - route:
        - destination: { host: order-service, subset: v2 }
          weight: 10
        - destination: { host: order-service, subset: v1 }
          weight: 90
```

## Anty-wzorce

1. **Distributed monolith**: services tightly coupled, must deploy together — defeats the purpose
2. **Shared database**: services sharing tables — use database-per-service
3. **Synchronous chains**: A → B → C → D synchronously — one failure breaks all
4. **No circuit breakers**: cascading failures take down entire system
5. **Nano-services**: too many tiny services — overhead exceeds benefit
6. **No distributed tracing**: impossible to debug cross-service issues
7. **Big bang migration**: rewrite everything at once — use strangler fig pattern
8. **Ignoring data consistency**: distributed transactions are hard — design for eventual consistency
