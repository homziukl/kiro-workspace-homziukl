---
name: "Event-Driven Patterns"
version: "1.0.0"
description: "Event bus, MQ (RabbitMQ, SQS, Kafka), event sourcing integration, DLQ, exactly-once delivery"
tags:
  - event-driven
  - message-queue
  - rabbitmq
  - sqs
  - kafka
  - dlq
  - exactly-once
---

# Event-Driven Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie event-driven architecture (pub/sub, event bus)
- Wybór message broker: RabbitMQ vs SQS vs Kafka vs NATS
- Implementacja exactly-once / at-least-once delivery semantics
- Dead Letter Queue (DLQ) handling i poison message recovery
- Event sourcing integration z message queues
- Pliki `**/events/**`, `**/queues/**` aktywują ten skill

## Instrukcje

### Message Broker Comparison
| Feature | RabbitMQ | SQS | Kafka | NATS |
|---------|----------|-----|-------|------|
| Model | Queue + Exchange | Queue | Log (append-only) | Pub/Sub + Queue |
| Ordering | Per-queue FIFO | FIFO (optional) | Per-partition | Per-subject |
| Retention | Until consumed | 14 days max | Configurable (days/size) | JetStream: configurable |
| Throughput | ~50K msg/s | ~3K msg/s (FIFO) | ~1M msg/s | ~10M msg/s |
| Best for | Complex routing | AWS serverless | Event streaming, replay | Microservices, low latency |

### Event Bus Pattern
```typescript
// Simple in-process event bus
type EventHandler<T = any> = (event: T) => Promise<void>;

class EventBus {
  private handlers = new Map<string, EventHandler[]>();

  on(eventType: string, handler: EventHandler) {
    const existing = this.handlers.get(eventType) || [];
    this.handlers.set(eventType, [...existing, handler]);
  }

  async emit(eventType: string, data: any) {
    const handlers = this.handlers.get(eventType) || [];
    await Promise.allSettled(handlers.map(h => h(data)));
  }
}

// Usage
const bus = new EventBus();
bus.on('order.created', async (order) => await sendConfirmationEmail(order));
bus.on('order.created', async (order) => await updateInventory(order));
bus.on('order.created', async (order) => await notifyWarehouse(order));
await bus.emit('order.created', { id: '123', items: [...] });
```

### RabbitMQ Patterns
```python
import pika, json

# Publisher with exchange routing
connection = pika.BlockingConnection(pika.ConnectionParameters('localhost'))
channel = connection.channel()

# Topic exchange — route by pattern
channel.exchange_declare(exchange='events', exchange_type='topic', durable=True)

channel.basic_publish(
    exchange='events',
    routing_key='order.created',
    body=json.dumps({'order_id': '123', 'amount': 99.99}),
    properties=pika.BasicProperties(
        delivery_mode=2,  # persistent
        content_type='application/json',
        message_id='msg-uuid-123',  # for idempotency
    ),
)

# Consumer with manual ack
def callback(ch, method, properties, body):
    event = json.loads(body)
    try:
        process_order(event)
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception:
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        # Goes to DLQ if configured

channel.basic_qos(prefetch_count=10)
channel.basic_consume(queue='order-processing', on_message_callback=callback)
```

### SQS + Lambda (AWS)
```typescript
// SQS producer
import { SQSClient, SendMessageCommand } from '@aws-sdk/client-sqs';

const sqs = new SQSClient({});
await sqs.send(new SendMessageCommand({
  QueueUrl: process.env.ORDER_QUEUE_URL,
  MessageBody: JSON.stringify({ orderId: '123' }),
  MessageGroupId: 'orders',           // FIFO queue
  MessageDeduplicationId: 'order-123', // exactly-once within 5 min
}));

// Lambda consumer (event source mapping)
export const handler = async (event: SQSEvent) => {
  for (const record of event.Records) {
    const order = JSON.parse(record.body);
    await processOrder(order);
    // SQS auto-deletes on successful Lambda return
  }
};
```

### Kafka Consumer Group
```java
Properties props = new Properties();
props.put("bootstrap.servers", "localhost:9092");
props.put("group.id", "order-processors");
props.put("enable.auto.commit", "false");  // manual commit for at-least-once

KafkaConsumer<String, String> consumer = new KafkaConsumer<>(props);
consumer.subscribe(List.of("orders"));

while (true) {
    ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(100));
    for (ConsumerRecord<String, String> record : records) {
        processOrder(record.value());
    }
    consumer.commitSync();  // commit after processing batch
}
```

### Dead Letter Queue (DLQ)
```
Main Queue → Consumer → Process
                ↓ (failure after N retries)
            Dead Letter Queue → Alert → Manual review / Replay

DLQ rules:
1. Set max receive count (e.g., 3 retries before DLQ)
2. Monitor DLQ depth — alert if > 0
3. Provide replay mechanism (move messages back to main queue)
4. Log failure reason with each DLQ message
5. Set DLQ retention longer than main queue (for investigation)
```

### Delivery Guarantees
```
At-most-once:  Fire and forget. Message may be lost.
               Use: logs, metrics, non-critical notifications

At-least-once: Retry until acknowledged. Message may be duplicated.
               Use: most business events (with idempotent consumers)

Exactly-once:  Each message processed exactly once.
               Use: financial transactions, inventory updates
               Implementation: idempotent consumer + deduplication
               
               Kafka: enable.idempotence=true + transactional producer
               SQS FIFO: MessageDeduplicationId (5-min window)
               RabbitMQ: publisher confirms + consumer dedup
```

### Outbox Pattern (reliable event publishing)
```
1. Write to DB + outbox table in same transaction
2. Background worker reads outbox, publishes to queue
3. Mark outbox entry as published

BEGIN TRANSACTION;
  INSERT INTO orders (id, ...) VALUES ('123', ...);
  INSERT INTO outbox (id, event_type, payload) 
    VALUES (uuid(), 'order.created', '{"id":"123",...}');
COMMIT;

-- Worker polls outbox, publishes, marks done
```

## Przykłady

### Example: Order processing pipeline
```
Order API → SQS (orders) → Lambda (validate)
                                ↓
                          SQS (validated-orders) → Lambda (process payment)
                                                        ↓
                                                  SNS (order-completed) → fan-out
                                                        ├── SQS → Lambda (send email)
                                                        ├── SQS → Lambda (update inventory)
                                                        └── SQS → Lambda (analytics)
```

## Anty-wzorce

1. **No DLQ**: poison messages block the queue forever — always configure dead letter handling
2. **Auto-ack before processing**: message lost if consumer crashes — use manual acknowledgment
3. **Synchronous event chains**: A → B → C → D creates tight coupling — use async pub/sub
4. **No idempotency**: at-least-once delivery means duplicates — consumers must be idempotent
5. **Unbounded queues**: queue grows without limit → memory exhaustion — set max length, alert on depth
6. **No monitoring**: silent message loss — track: queue depth, consumer lag, DLQ size, processing latency
7. **Large messages in queue**: >256KB messages slow everything — store payload in S3/GCS, send reference
8. **No schema evolution**: changing event format breaks consumers — use versioned schemas (Avro, Protobuf)
