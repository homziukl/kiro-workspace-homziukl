---
name: "DDD Tactical Patterns"
version: "1.0.0"
description: "Aggregates, entities, value objects, domain events, repositories, bounded contexts"
tags:
  - ddd
  - domain-driven-design
  - aggregates
  - bounded-context
  - value-objects
  - domain-events
---

# DDD Tactical Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Modelowanie domeny biznesowej (aggregates, entities, value objects)
- Definiowanie bounded contexts i context mapping
- Implementacja domain events i event handlers
- Projektowanie repositories i domain services
- Refactoring anemic domain model do rich domain model
- Komenda `#architect` aktywuje ten skill

## Instrukcje

### Building Blocks

#### Entity
Has identity, mutable state, lifecycle:
```typescript
class Order {
  constructor(
    public readonly id: OrderId,       // identity
    private status: OrderStatus,
    private items: OrderItem[],
    private readonly createdAt: Date,
  ) {}

  addItem(product: Product, quantity: number): void {
    if (this.status !== 'draft') throw new Error('Cannot modify placed order');
    this.items.push(new OrderItem(product.id, product.price, quantity));
  }
}
```

#### Value Object
No identity, immutable, equality by value:
```typescript
class Money {
  constructor(
    public readonly amount: number,
    public readonly currency: Currency,
  ) {
    if (amount < 0) throw new Error('Amount cannot be negative');
  }

  add(other: Money): Money {
    if (this.currency !== other.currency) throw new Error('Currency mismatch');
    return new Money(this.amount + other.amount, this.currency);
  }

  equals(other: Money): boolean {
    return this.amount === other.amount && this.currency === other.currency;
  }
}
```

#### Aggregate
Consistency boundary — all changes go through aggregate root:
```typescript
class OrderAggregate {
  private items: OrderItem[] = [];
  private status: OrderStatus = 'draft';

  // Only the aggregate root exposes mutation methods
  placeOrder(): void {
    if (this.items.length === 0) throw new Error('Cannot place empty order');
    this.status = 'placed';
    this.addDomainEvent(new OrderPlacedEvent(this.id, this.total()));
  }

  // Invariant: total must be positive
  private total(): Money {
    return this.items.reduce((sum, item) => sum.add(item.subtotal()), Money.zero('USD'));
  }
}
```

Rules:
- One aggregate = one transaction boundary
- Reference other aggregates by ID only (not direct reference)
- Keep aggregates small — prefer more, smaller aggregates
- Eventual consistency between aggregates

#### Domain Event
Something that happened in the domain:
```typescript
class OrderPlacedEvent {
  readonly eventType = 'OrderPlaced';
  constructor(
    public readonly orderId: string,
    public readonly totalAmount: Money,
    public readonly occurredAt: Date = new Date(),
  ) {}
}
```

#### Repository
Persistence abstraction for aggregates:
```typescript
interface OrderRepository {
  findById(id: OrderId): Promise<Order | null>;
  save(order: Order): Promise<void>;
  nextId(): OrderId;
}
// Implementation in infrastructure layer — domain doesn't know about DB
```

#### Domain Service
Logic that doesn't belong to a single aggregate:
```typescript
class PricingService {
  calculateDiscount(customer: Customer, order: Order): Money {
    if (customer.tier === 'gold' && order.total().amount > 100) {
      return order.total().multiply(0.1);  // 10% discount
    }
    return Money.zero(order.total().currency);
  }
}
```

### Bounded Context
```
┌─────────────────┐    ┌─────────────────┐
│  Sales Context   │    │ Shipping Context │
│                  │    │                  │
│  Order (rich)    │    │  Shipment        │
│  Customer        │◄──►│  Address         │
│  Product         │    │  Package         │
│  Price           │    │  TrackingNumber  │
└─────────────────┘    └─────────────────┘
     "Order" means different things in each context
```

Context Mapping patterns:
- **Shared Kernel**: two contexts share a small model
- **Customer-Supplier**: upstream provides, downstream consumes
- **Anti-Corruption Layer**: translate between contexts
- **Published Language**: shared schema (events, API contracts)

### Layered Architecture
```
Presentation  → Controllers, API endpoints
Application   → Use cases, command/query handlers, DTOs
Domain        → Entities, value objects, aggregates, domain events, repositories (interfaces)
Infrastructure → DB implementations, external APIs, messaging
```

Domain layer has ZERO dependencies on infrastructure.

## Przykłady

### Example: E-commerce aggregate design
```
OrderAggregate (root: Order)
  ├── OrderItem (entity, owned by Order)
  ├── ShippingAddress (value object)
  └── Money (value object)

CustomerAggregate (root: Customer)
  ├── CustomerTier (value object)
  └── ContactInfo (value object)

// Order references Customer by ID only
class Order {
  customerId: CustomerId;  // ✅ reference by ID
  // customer: Customer;   // ❌ direct reference
}
```

### Example: Anti-Corruption Layer
```typescript
// Translate external payment API to our domain model
class PaymentACL {
  async processPayment(order: Order): Promise<PaymentResult> {
    // Translate domain → external
    const externalRequest = {
      merchant_ref: order.id.value,
      total_cents: order.total().amount * 100,
      curr: order.total().currency,
    };
    const response = await this.stripeClient.charge(externalRequest);
    // Translate external → domain
    return new PaymentResult(response.status === 'succeeded', response.id);
  }
}
```

## Anty-wzorce

1. **Anemic domain model**: entities with only getters/setters, logic in services — put logic in entities
2. **God aggregate**: one aggregate with 50 entities — keep aggregates small and focused
3. **Direct aggregate references**: `order.customer.address` — use IDs, load separately
4. **Domain logic in application layer**: business rules belong in domain, not in controllers
5. **Leaking infrastructure**: domain layer importing database libraries — invert dependencies
6. **No ubiquitous language**: developers and domain experts using different terms
7. **Premature bounded contexts**: splitting too early — start with modules, split when needed
8. **Ignoring invariants**: aggregates exist to protect business rules — enforce them
