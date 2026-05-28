---
name: "CQRS Patterns"
version: "1.0.0"
description: "Command/query separation, read model optimization, event-driven CQRS, materialized views"
tags:
  - cqrs
  - command-query
  - read-model
  - materialized-views
  - event-driven
  - architecture
---

# CQRS Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Separacja modelu zapisu od modelu odczytu
- Optymalizacja read models (materialized views, denormalized data)
- Implementacja command handlers i query handlers
- Event-driven CQRS z event sourcing
- Skalowanie odczytów niezależnie od zapisów
- Komenda `#architect` aktywuje ten skill

## Instrukcje

### CQRS Core Concept
```
Traditional:  [Client] → [Single Model] → [Database]

CQRS:         [Client] → [Command Handler] → [Write DB]
              [Client] → [Query Handler]   → [Read DB]
```

Separate the write side (commands that change state) from the read side (queries that return data).

### Command Side
```typescript
// Command: intent to change state
interface PlaceOrderCommand {
  type: 'PlaceOrder';
  customerId: string;
  items: Array<{ productId: string; quantity: number }>;
}

// Command Handler: validates and executes
class PlaceOrderHandler {
  async handle(command: PlaceOrderCommand): Promise<void> {
    const customer = await this.customerRepo.findById(command.customerId);
    if (!customer.isActive) throw new Error('Customer is inactive');

    const order = Order.create(command.customerId, command.items);
    await this.orderRepo.save(order);
    await this.eventBus.publish(order.domainEvents);
  }
}
```

### Query Side
```typescript
// Query: request for data
interface GetOrderSummaryQuery {
  orderId: string;
}

// Query Handler: reads from optimized read model
class GetOrderSummaryHandler {
  async handle(query: GetOrderSummaryQuery): Promise<OrderSummaryDto> {
    // Read from denormalized view optimized for this query
    return this.readDb.orderSummaries.findById(query.orderId);
  }
}
```

### Read Model Projection
```typescript
// Projection: builds read model from events
class OrderSummaryProjection {
  async handle(event: DomainEvent): Promise<void> {
    switch (event.eventType) {
      case 'OrderPlaced':
        await this.readDb.orderSummaries.insert({
          orderId: event.aggregateId,
          customerName: event.data.customerName,
          totalAmount: event.data.totalAmount,
          status: 'placed',
          itemCount: event.data.items.length,
        });
        break;
      case 'OrderShipped':
        await this.readDb.orderSummaries.update(
          event.aggregateId,
          { status: 'shipped', shippedAt: event.timestamp }
        );
        break;
    }
  }
}
```

### Materialized Views
```sql
-- Denormalized read model for dashboard
CREATE TABLE order_dashboard AS
SELECT
  o.id, o.status, o.created_at,
  c.name AS customer_name, c.tier AS customer_tier,
  SUM(oi.quantity * oi.price) AS total_amount,
  COUNT(oi.id) AS item_count
FROM orders o
JOIN customers c ON o.customer_id = c.id
JOIN order_items oi ON o.id = oi.order_id
GROUP BY o.id, c.name, c.tier;
```

Refresh strategies:
- **Synchronous**: update on every write (consistent but slower writes)
- **Asynchronous**: update via events (eventually consistent but faster writes)
- **Periodic**: rebuild on schedule (simplest but stale data)

### When to Use CQRS

| Use CQRS When | Don't Use When |
|----------------|----------------|
| Read/write patterns differ significantly | Simple CRUD with same model |
| Need to scale reads independently | Small application, low traffic |
| Complex domain with rich business rules | Team unfamiliar with the pattern |
| Multiple read representations needed | Single read representation sufficient |
| Event sourcing is already in use | No audit trail requirement |

## Przykłady

### Example: E-commerce with CQRS
Write side: `OrderAggregate` with business rules (stock check, pricing, discounts).
Read side: `OrderListView` (denormalized for listing), `OrderDetailView` (full details), `SalesReportView` (aggregated metrics).
Each read model optimized for its specific query pattern.

### Example: Simple CQRS without event sourcing
```typescript
// Write: normalized relational model
await db.orders.insert(order);
await db.orderItems.insertMany(items);

// After write: update read model
await db.orderSummaries.upsert({
  orderId: order.id,
  customerName: customer.name,
  total: items.reduce((s, i) => s + i.price * i.qty, 0),
});
```

## Anty-wzorce

1. **CQRS everywhere**: not every module needs CQRS — use it where read/write asymmetry exists
2. **Synchronous read model updates**: defeats the purpose — use async projections
3. **Shared database for read/write**: loses the scaling benefit — separate stores
4. **No eventual consistency handling**: UI must handle stale reads gracefully
5. **Command returning data**: commands should return void or ID only — query separately
6. **Tight coupling between sides**: read and write models should evolve independently
7. **No idempotent projections**: replaying events must produce the same read model
8. **Skipping validation in commands**: commands must validate business rules before persisting
