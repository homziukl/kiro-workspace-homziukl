---
name: "AWS Patterns"
version: "1.0.0"
description: "Lambda, ECS/Fargate, Step Functions, EventBridge, DynamoDB, serverless architecture patterns"
tags:
  - aws
  - lambda
  - serverless
  - ecs
  - dynamodb
  - cloud
---

# AWS Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik projektuje architekturę na AWS
- Implementacja serverless (Lambda, API Gateway, DynamoDB)
- Konfiguracja ECS/Fargate dla kontenerów
- Orkiestracja workflow z Step Functions
- Event-driven architecture z EventBridge
- Optymalizacja kosztów i wydajności na AWS

## Instrukcje

### Lambda Best Practices
```typescript
// Handler pattern — keep it thin
export const handler = async (event: APIGatewayProxyEvent): Promise<APIGatewayProxyResult> => {
  try {
    // Validate input
    const body = JSON.parse(event.body || '{}');

    // Business logic (in separate module)
    const result = await processOrder(body);

    return { statusCode: 200, body: JSON.stringify(result) };
  } catch (error) {
    console.error('Error processing order:', error);
    return { statusCode: 500, body: JSON.stringify({ error: 'Internal server error' }) };
  }
};
```

Lambda optimization:
- **Cold start**: minimize package size, use layers for shared deps, provision concurrency for critical paths
- **Memory**: more memory = more CPU = faster execution (often cheaper at higher memory)
- **Timeout**: set realistic timeout (not max 15 min), add buffer for retries
- **Connections**: initialize DB connections outside handler (reuse across invocations)
- **Environment variables**: use for configuration, SSM Parameter Store for secrets

### DynamoDB Design Patterns
```
Single Table Design:
- PK (Partition Key) and SK (Sort Key) enable multiple access patterns
- GSI (Global Secondary Index) for additional query patterns
- Overloaded attributes: PK="USER#123", SK="ORDER#456"

Access Pattern → Key Design:
| Access Pattern              | PK          | SK              |
|-----------------------------|-------------|-----------------|
| Get user by ID              | USER#123    | PROFILE         |
| Get user's orders           | USER#123    | ORDER#timestamp |
| Get order by ID             | ORDER#456   | METADATA        |
| Get orders by status (GSI)  | STATUS#open | ORDER#timestamp |
```

DynamoDB best practices:
- Design for access patterns first, not data normalization
- Use single-table design when access patterns are known
- Partition key should distribute evenly (avoid hot partitions)
- Use TTL for automatic data expiration
- Enable point-in-time recovery for production tables
- Use on-demand capacity for unpredictable workloads, provisioned for steady

### Step Functions Patterns
```json
{
  "Comment": "Order processing workflow",
  "StartAt": "ValidateOrder",
  "States": {
    "ValidateOrder": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:validate-order",
      "Next": "ProcessPayment",
      "Catch": [{
        "ErrorEquals": ["ValidationError"],
        "Next": "OrderFailed"
      }]
    },
    "ProcessPayment": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:process-payment",
      "Retry": [{
        "ErrorEquals": ["PaymentTimeout"],
        "IntervalSeconds": 5,
        "MaxAttempts": 3,
        "BackoffRate": 2.0
      }],
      "Next": "SendConfirmation"
    }
  }
}
```

### EventBridge Patterns
```typescript
// Event producer
const eventBridge = new EventBridgeClient({});
await eventBridge.send(new PutEventsCommand({
  Entries: [{
    Source: 'com.myapp.orders',
    DetailType: 'OrderCreated',
    Detail: JSON.stringify({ orderId: '123', amount: 99.99 }),
    EventBusName: 'my-event-bus',
  }],
}));

// Event rule (infrastructure)
const rule = new aws.cloudwatch.EventRule("order-created", {
  eventBusName: eventBus.name,
  eventPattern: JSON.stringify({
    source: ["com.myapp.orders"],
    "detail-type": ["OrderCreated"],
  }),
});
```

### ECS/Fargate vs Lambda Decision
| Factor | Lambda | ECS/Fargate |
|--------|--------|-------------|
| Duration | < 15 min | Unlimited |
| Startup | Cold start (100ms-10s) | Always running |
| Scaling | Automatic (1000 concurrent) | HPA, target tracking |
| Cost model | Per invocation + duration | Per vCPU + memory/hour |
| Best for | Event-driven, sporadic | Long-running, steady traffic |
| Complexity | Low (no infra) | Medium (task defs, networking) |

### Cost Optimization
- **Right-sizing**: use Compute Optimizer recommendations
- **Reserved Instances**: 1-3 year commitment for steady workloads (30-60% savings)
- **Spot Instances**: for fault-tolerant workloads (60-90% savings)
- **Savings Plans**: flexible commitment across compute services
- **S3 lifecycle**: move old data to Glacier/Deep Archive automatically
- **Lambda**: optimize memory (use AWS Lambda Power Tuning)
- **DynamoDB**: on-demand for variable, provisioned + auto-scaling for steady

## Przykłady

### Example: Serverless API architecture
```
API Gateway → Lambda → DynamoDB
     ↓
EventBridge → Lambda (async processing)
     ↓
SQS (DLQ) → Lambda (retry/alert)
     ↓
SNS → Email notification
```

## Anty-wzorce

1. **Lambda monolith**: one Lambda doing everything — decompose by function
2. **Synchronous chains**: Lambda → Lambda → Lambda — use Step Functions or EventBridge
3. **No DLQ**: failed events disappear — always configure Dead Letter Queues
4. **Scan instead of Query**: DynamoDB Scan reads entire table — design keys for Query access
5. **Hardcoded ARNs**: use environment variables or SSM Parameter Store
6. **No cost alerts**: set billing alarms — surprise bills are real
7. **Over-provisioning**: running m5.xlarge for a blog — right-size based on actual usage
