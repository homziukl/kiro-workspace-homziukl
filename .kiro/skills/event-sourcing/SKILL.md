---
name: "Event Sourcing"
version: "1.0.0"
description: "Event store, event versioning, projections, snapshots, eventual consistency"
tags:
  - event-sourcing
  - cqrs
  - event-store
  - projections
  - eventual-consistency
  - architecture
---

# Event Sourcing

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie systemu z pełną historią zmian (audit trail)
- Implementacja event store i event streams
- Tworzenie projections (read models) z event stream
- Wersjonowanie eventów (schema evolution)
- Implementacja snapshots dla wydajności
- Praca z eventual consistency i kompensacja
- Komenda `#architect` aktywuje ten skill

## Instrukcje

### Core Concept
Instead of storing current state, store the sequence of events that led to it:
```
Traditional: Account { balance: 150 }
Event Sourced: [
  AccountOpened { amount: 0 },
  MoneyDeposited { amount: 200 },
  MoneyWithdrawn { amount: 50 }
]
// Current state = replay all events → balance: 150
```

### Event Structure
```typescript
interface DomainEvent {
  eventId: string;          // unique ID (UUID)
  eventType: string;        // "OrderPlaced", "ItemShipped"
  aggregateId: string;      // which entity this belongs to
  aggregateType: string;    // "Order", "Account"
  version: number;          // sequence number within aggregate
  timestamp: Date;          // when it happened
  data: Record<string, unknown>;  // event payload
  metadata: {               // cross-cutting concerns
    correlationId: string;
    causationId: string;
    userId: string;
  };
}
```

### Event Store Operations
```typescript
interface EventStore {
  // Append events to a stream (optimistic concurrency via expectedVersion)
  append(streamId: string, events: DomainEvent[], expectedVersion: number): Promise<void>;

  // Read all events for an aggregate
  readStream(streamId: string, fromVersion?: number): Promise<DomainEvent[]>;

  // Subscribe to all events (for projections)
  subscribeAll(fromPosition: number, handler: (event: DomainEvent) => Promise<void>): Subscription;
}
```

### Aggregate with Event Sourcing
```typescript
class OrderAggregate {
  private uncommittedEvents: DomainEvent[] = [];
  private state: OrderState = { status: 'draft', items: [], total: 0 };

  // Rebuild state from events
  static fromEvents(events: DomainEvent[]): OrderAggregate {
    const aggregate = new OrderAggregate();
    events.forEach(e => aggregate.apply(e));
    return aggregate;
  }

  // Command: validate business rules, then emit event
  placeOrder(customerId: string, items: OrderItem[]): void {
    if (this.state.status !== 'draft') throw new Error('Order already placed');
    if (items.length === 0) throw new Error('Order must have items');
    this.emit({ eventType: 'OrderPlaced', data: { customerId, items } });
  }

  // Apply event to state (pure function, no side effects)
  private apply(event: DomainEvent): void {
    switch (event.eventType) {
      case 'OrderPlaced':
        this.state.status = 'placed';
        this.state.items = event.data.items;
        break;
      case 'OrderShipped':
        this.state.status = 'shipped';
        break;
    }
  }

  private emit(event: Partial<DomainEvent>): void {
    const fullEvent = { ...event, version: this.version + 1 } as DomainEvent;
    this.apply(fullEvent);
    this.uncommittedEvents.push(fullEvent);
  }
}
```

### Projections (Read Models)
```typescript
// Projection: subscribe to events, build read-optimized view
class OrderListProjection {
  async handle(event: DomainEvent): Promise<void> {
    switch (event.eventType) {
      case 'OrderPlaced':
        await this.db.orderList.insert({
          id: event.aggregateId,
          customer: event.data.customerName,
          total: event.data.total,
          status: 'placed',
          createdAt: event.timestamp,
        });
        break;
      case 'OrderShipped':
        await this.db.orderList.update(event.aggregateId, { status: 'shipped' });
        break;
    }
  }
}
```

Projections are disposable — you can delete and rebuild from events at any time.

### Snapshots
For aggregates with many events, periodically save a snapshot:
```typescript
// Save snapshot every 100 events
if (aggregate.version % 100 === 0) {
  await snapshotStore.save(aggregate.id, aggregate.version, aggregate.state);
}

// Load: snapshot + events after snapshot
const snapshot = await snapshotStore.load(aggregateId);
const events = await eventStore.readStream(aggregateId, snapshot?.version ?? 0);
const aggregate = OrderAggregate.fromSnapshot(snapshot, events);
```

### Event Versioning
Events are immutable — when schema changes, use upcasting:
```typescript
// V1: { amount: 100 }
// V2: { amount: 100, currency: 'USD' }

class MoneyDepositedUpcaster {
  canUpcast(event: DomainEvent): boolean {
    return event.eventType === 'MoneyDeposited' && event.schemaVersion === 1;
  }
  upcast(event: DomainEvent): DomainEvent {
    return { ...event, data: { ...event.data, currency: 'USD' }, schemaVersion: 2 };
  }
}
```

### When to Use Event Sourcing

| Good Fit | Bad Fit |
|----------|---------|
| Audit trail required (finance, healthcare) | Simple CRUD with no history needs |
| Complex domain with rich business rules | Mostly read-heavy with simple writes |
| Need to replay/rebuild state | Team unfamiliar with the pattern |
| Temporal queries ("what was state at time X?") | Real-time consistency required everywhere |

## Przykłady

### Example: Banking account
Events: `AccountOpened`, `MoneyDeposited`, `MoneyWithdrawn`, `AccountClosed`.
Projections: `AccountBalanceView` (current balance), `TransactionHistoryView` (list of transactions), `MonthlyStatementView` (aggregated by month).

### Example: Event store table schema (PostgreSQL)
```sql
CREATE TABLE events (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  stream_id VARCHAR(255) NOT NULL,
  version INTEGER NOT NULL,
  event_type VARCHAR(255) NOT NULL,
  data JSONB NOT NULL,
  metadata JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (stream_id, version)  -- optimistic concurrency
);
CREATE INDEX idx_events_stream ON events (stream_id, version);
```

## Anty-wzorce

1. **Mutable events**: events are facts — never update or delete them
2. **Large event payloads**: events should contain only what changed, not full state
3. **No snapshots for long-lived aggregates**: replaying 10,000 events is slow
4. **Coupling projections to event schema**: use upcasters for schema evolution
5. **Synchronous projections**: projections should be async — don't block writes
6. **No idempotency**: event handlers must handle duplicate delivery gracefully
7. **Event sourcing for simple CRUD**: massive overhead for basic data management
8. **Skipping correlation/causation IDs**: makes debugging distributed flows impossible
