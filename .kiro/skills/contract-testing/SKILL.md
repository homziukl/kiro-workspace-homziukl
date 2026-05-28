---
name: "Contract Testing"
version: "1.0.0"
description: "Pact, Spring Cloud Contract, consumer-driven contracts, provider verification, contract evolution"
tags:
  - contract-testing
  - pact
  - consumer-driven
  - api-testing
  - microservices
  - spring-cloud-contract
---

# Contract Testing

## Kiedy używać
Aktywuj ten skill gdy:
- Testowanie integracji między mikroserwisami bez uruchamiania wszystkich serwisów
- Implementacja consumer-driven contracts (CDC) z Pact lub Spring Cloud Contract
- Weryfikacja provider API spełnia oczekiwania konsumentów
- Ewolucja kontraktów API bez łamania istniejących konsumentów
- Konfiguracja Pact Broker do zarządzania kontraktami
- Testowanie kompatybilności wstecznej API
- Komenda `#qa-plan` aktywuje ten skill w kontekście strategii testowania

## Instrukcje

### Consumer-Driven Contracts (CDC) — Concept
Consumer defines expectations → generates contract → provider verifies against it.
This inverts the traditional approach: instead of provider dictating the API, consumers declare what they need.

```
Consumer Test → Pact File (contract) → Pact Broker → Provider Verification
```

### Pact (JavaScript/TypeScript)
```typescript
// Consumer test — defines expectations
import { PactV3, MatchersV3 } from '@pact-foundation/pact';
const { like, eachLike, string } = MatchersV3;

const provider = new PactV3({
  consumer: 'OrderService',
  provider: 'ProductService',
});

describe('Product API', () => {
  it('returns product by ID', async () => {
    await provider
      .given('product with ID 42 exists')
      .uponReceiving('a request for product 42')
      .withRequest({ method: 'GET', path: '/products/42' })
      .willRespondWith({
        status: 200,
        body: {
          id: like(42),
          name: string('Widget'),
          price: like(9.99),
          tags: eachLike('electronics'),
        },
      })
      .executeTest(async (mockServer) => {
        const client = new ProductClient(mockServer.url);
        const product = await client.getProduct(42);
        expect(product.name).toBeDefined();
      });
  });
});
```

### Spring Cloud Contract (Java/Kotlin)
```groovy
// Contract DSL — src/test/resources/contracts/shouldReturnProduct.groovy
Contract.make {
    description "should return product by ID"
    request {
        method GET()
        url '/products/42'
        headers { contentType applicationJson() }
    }
    response {
        status OK()
        body([
            id: 42,
            name: $(regex('[A-Za-z ]+')),
            price: $(regex('[0-9]+\\.[0-9]{2}'))
        ])
        headers { contentType applicationJson() }
    }
}
```

```java
// Provider base test class
@SpringBootTest(webEnvironment = MOCK)
@AutoConfigureMockMvc
public abstract class ContractVerifierBase {
    @Autowired MockMvc mockMvc;

    @BeforeEach
    void setup() {
        RestAssuredMockMvc.mockMvc(mockMvc);
        // Seed test data for provider states
        productRepository.save(new Product(42, "Widget", 9.99));
    }
}
```

### Pact Broker — Contract Management
```yaml
# docker-compose.yml for Pact Broker
services:
  pact-broker:
    image: pactfoundation/pact-broker:latest
    ports: ["9292:9292"]
    environment:
      PACT_BROKER_DATABASE_URL: "sqlite:///pact_broker.sqlite3"
```

```bash
# Publish consumer contract
pact-broker publish ./pacts \
  --consumer-app-version=$(git rev-parse --short HEAD) \
  --branch=$(git branch --show-current) \
  --broker-base-url=http://localhost:9292

# Verify provider against published contracts
npx pact-provider-verifier \
  --provider-base-url=http://localhost:3000 \
  --pact-broker-base-url=http://localhost:9292 \
  --provider=ProductService \
  --provider-app-version=$(git rev-parse --short HEAD)
```

### Can-I-Deploy — Safe Deployment Check
```bash
# Before deploying consumer, check if provider is compatible
pact-broker can-i-deploy \
  --pacticipant=OrderService \
  --version=$(git rev-parse --short HEAD) \
  --to-environment=production
```

### Contract Evolution Strategy
1. **Additive changes** (safe): add new fields, new endpoints — no contract break
2. **Breaking changes** (dangerous): remove fields, rename fields, change types
3. **Migration path**: version the contract, support both old and new simultaneously
4. **Deprecation**: mark old fields as deprecated, give consumers time to migrate

### Provider States
```typescript
// Provider state setup — seed data for specific scenarios
app.post('/_pact/provider-states', (req, res) => {
  const { state } = req.body;
  switch (state) {
    case 'product with ID 42 exists':
      db.products.insert({ id: 42, name: 'Widget', price: 9.99 });
      break;
    case 'no products exist':
      db.products.deleteAll();
      break;
  }
  res.status(200).end();
});
```

### CI/CD Integration
```yaml
# GitHub Actions — consumer pipeline
- name: Run consumer contract tests
  run: npm test -- --testPathPattern=pact
- name: Publish contracts
  run: npx pact-broker publish ./pacts --consumer-app-version=${{ github.sha }}
- name: Can I deploy?
  run: npx pact-broker can-i-deploy --pacticipant=OrderService --version=${{ github.sha }} --to=production
```

## Przykłady

### Example: E-commerce microservices
- OrderService (consumer) → ProductService (provider): product details contract
- OrderService (consumer) → PaymentService (provider): payment processing contract
- NotificationService (consumer) → OrderService (provider): order events contract
- Each pair has independent contracts managed in Pact Broker

### Example: GraphQL contract testing
```typescript
// Consumer defines expected query and response shape
provider
  .uponReceiving('a GraphQL query for user')
  .withRequest({
    method: 'POST',
    path: '/graphql',
    body: { query: '{ user(id: "1") { name email } }' },
  })
  .willRespondWith({
    status: 200,
    body: { data: { user: { name: like('Alice'), email: string() } } },
  });
```

### Example: Async/message contract (Pact)
```typescript
// Consumer expects a message with specific shape
const messagePact = new MessageConsumerPact({
  consumer: 'NotificationService',
  provider: 'OrderService',
});
messagePact
  .expectsToReceive('an order placed event')
  .withContent({ orderId: like('abc-123'), total: like(99.99) })
  .verify(async (message) => {
    const handler = new OrderEventHandler();
    await handler.handle(message);
  });
```

## Anty-wzorce

1. **Testing implementation, not contract**: contract should describe WHAT, not HOW — don't assert internal fields
2. **Overly strict matchers**: use `like()`, `eachLike()` instead of exact values — contracts should be flexible
3. **No Pact Broker**: sharing pact files via git is fragile — use a broker for versioning and can-i-deploy
4. **Skipping provider states**: provider tests without proper data setup produce false positives
5. **Contract per endpoint instead of per consumer**: one consumer may use only 3 of 20 endpoints — test only what's used
6. **No CI integration**: contracts not verified on every build lose their value quickly
7. **Ignoring can-i-deploy**: deploying without checking compatibility defeats the purpose of CDC
8. **Testing third-party APIs with contracts**: you can't make external providers verify your contracts — use integration tests instead
