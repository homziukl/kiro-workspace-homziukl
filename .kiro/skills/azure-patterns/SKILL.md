---
name: "Azure Patterns"
version: "1.0.0"
description: "Azure Functions, Cosmos DB, Service Bus, Blob Storage, AKS, Azure DevOps patterns"
tags:
  - azure
  - azure-functions
  - cosmos-db
  - service-bus
  - blob-storage
  - aks
  - azure-devops
---

# Azure Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie architektury na Microsoft Azure
- Implementacja serverless z Azure Functions
- Bazy danych: Cosmos DB (multi-model, global distribution), Azure SQL
- Messaging z Service Bus (queues, topics) lub Event Grid
- Przechowywanie obiektów w Blob Storage (tiers, lifecycle)
- Orkiestracja kontenerów z AKS (Azure Kubernetes Service)
- CI/CD z Azure DevOps (Pipelines, Boards, Repos)
- Pliki `**/azure/**`, `az*` aktywują ten skill

## Instrukcje

### Azure Functions
```csharp
// HTTP trigger (C#)
[Function("CreateOrder")]
public async Task<HttpResponseData> CreateOrder(
    [HttpTrigger(AuthorizationLevel.Function, "post")] HttpRequestData req)
{
    var order = await req.ReadFromJsonAsync<Order>();
    await _orderService.CreateAsync(order);

    var response = req.CreateResponse(HttpStatusCode.Created);
    await response.WriteAsJsonAsync(order);
    return response;
}

// Service Bus trigger
[Function("ProcessOrder")]
public async Task ProcessOrder(
    [ServiceBusTrigger("orders", Connection = "ServiceBusConnection")] string message)
{
    var order = JsonSerializer.Deserialize<Order>(message);
    await _processor.ProcessAsync(order);
}
```

```typescript
// TypeScript (Node.js v4 model)
import { app, HttpRequest, HttpResponseInit } from '@azure/functions';

app.http('createOrder', {
  methods: ['POST'],
  handler: async (request: HttpRequest): Promise<HttpResponseInit> => {
    const order = await request.json() as Order;
    await orderService.create(order);
    return { status: 201, jsonBody: order };
  },
});
```

Function best practices:
- **Durable Functions** for orchestration (fan-out/fan-in, human interaction, chaining)
- **Consumption plan** for sporadic workloads, **Premium** for VNET + no cold start
- Use **managed identity** instead of connection strings
- Set `FUNCTIONS_WORKER_RUNTIME` and `WEBSITE_RUN_FROM_PACKAGE=1`

### Cosmos DB — Global Multi-Model Database
```typescript
import { CosmosClient } from '@azure/cosmos';

const client = new CosmosClient({ endpoint: ENDPOINT, key: KEY });
const container = client.database('mydb').container('orders');

// Create item — always include partition key
const { resource } = await container.items.create({
  id: 'order-123',
  customerId: 'cust-456',  // partition key
  amount: 99.99,
  status: 'pending',
});

// Query within partition (efficient — single partition read)
const { resources } = await container.items
  .query({
    query: 'SELECT * FROM c WHERE c.customerId = @custId AND c.status = @status',
    parameters: [
      { name: '@custId', value: 'cust-456' },
      { name: '@status', value: 'pending' },
    ],
  })
  .fetchAll();
```

Cosmos DB best practices:
- **Partition key** is the most critical design decision — choose high cardinality (e.g., customerId, tenantId)
- **Cross-partition queries** are expensive — design data model to avoid them
- Use **change feed** for event-driven patterns (materialized views, denormalization)
- **RU (Request Unit)** budgeting: 1 RU = 1 point read of 1KB item
- **Serverless** tier for dev/test, **autoscale** for production with variable load
- Enable **multi-region writes** only if needed (adds complexity + cost)

### Service Bus — Enterprise Messaging
```csharp
// Send message to queue
var client = new ServiceBusClient(connectionString);
var sender = client.CreateSender("orders");

await sender.SendMessageAsync(new ServiceBusMessage(
    JsonSerializer.Serialize(order))
{
    ContentType = "application/json",
    Subject = "order.created",
    SessionId = order.CustomerId,  // for ordered processing per customer
    TimeToLive = TimeSpan.FromHours(24),
});

// Receive with sessions (ordered per session)
var processor = client.CreateSessionProcessor("orders", new ServiceBusSessionProcessorOptions());
processor.ProcessMessageAsync += async args =>
{
    var order = JsonSerializer.Deserialize<Order>(args.Message.Body);
    await ProcessOrder(order);
    await args.CompleteMessageAsync(args.Message);
};
```

Service Bus vs Event Grid vs Event Hubs:
| Feature | Service Bus | Event Grid | Event Hubs |
|---------|------------|------------|------------|
| Pattern | Command/message | Event notification | Event streaming |
| Ordering | Sessions (FIFO) | No | Per partition |
| Throughput | Medium | High | Very high |
| Use case | Order processing | Webhooks, reactions | Telemetry, logs |

### Blob Storage — Object Storage
```python
from azure.storage.blob import BlobServiceClient, generate_blob_sas, BlobSasPermissions
from datetime import datetime, timedelta

blob_service = BlobServiceClient.from_connection_string(conn_str)
container = blob_service.get_container_client("uploads")

# Upload with metadata
blob = container.get_blob_client("reports/2024/q1.pdf")
with open("q1.pdf", "rb") as data:
    blob.upload_blob(data, overwrite=True, metadata={"department": "finance"})

# Generate SAS URL (time-limited access)
sas_token = generate_blob_sas(
    account_name="myaccount",
    container_name="uploads",
    blob_name="reports/2024/q1.pdf",
    account_key=account_key,
    permission=BlobSasPermissions(read=True),
    expiry=datetime.utcnow() + timedelta(hours=1),
)
url = f"https://myaccount.blob.core.windows.net/uploads/reports/2024/q1.pdf?{sas_token}"
```

Storage tiers: **Hot** (frequent access) → **Cool** (30+ days) → **Cold** (90+ days) → **Archive** (180+ days, hours to rehydrate).

### AKS — Azure Kubernetes Service
```bash
# Create AKS cluster with managed identity
az aks create \
  --resource-group myRG \
  --name myAKS \
  --node-count 3 \
  --node-vm-size Standard_D4s_v3 \
  --enable-managed-identity \
  --enable-cluster-autoscaler \
  --min-count 1 --max-count 10 \
  --network-plugin azure \
  --generate-ssh-keys

# Enable workload identity (pod-level Azure auth)
az aks update --resource-group myRG --name myAKS --enable-oidc-issuer --enable-workload-identity
```

### Azure DevOps Pipelines
```yaml
# azure-pipelines.yml
trigger:
  branches:
    include: [main]

pool:
  vmImage: 'ubuntu-latest'

stages:
  - stage: Build
    jobs:
      - job: BuildAndTest
        steps:
          - task: NodeTool@0
            inputs: { versionSpec: '20.x' }
          - script: npm ci && npm test
          - task: Docker@2
            inputs:
              command: buildAndPush
              repository: myacr.azurecr.io/myapp
              tags: $(Build.BuildId)

  - stage: Deploy
    dependsOn: Build
    condition: succeeded()
    jobs:
      - deployment: DeployToAKS
        environment: production
        strategy:
          runOnce:
            deploy:
              steps:
                - task: KubernetesManifest@0
                  inputs:
                    action: deploy
                    manifests: k8s/*.yaml
```

## Przykłady

### Example: Event-driven microservices on Azure
```
API Management → Azure Functions (API)
                      ↓
              Service Bus (commands)
                      ↓
              Azure Functions (workers)
                      ↓
              Cosmos DB (state) + Change Feed → Event Grid → downstream
```

### Example: Data pipeline
```
Blob Storage (raw) → Event Grid trigger → Azure Functions (transform)
                                               ↓
                                         Azure SQL / Synapse Analytics
                                               ↓
                                         Power BI (dashboards)
```

## Anty-wzorce

1. **Cross-partition Cosmos DB queries**: scanning all partitions is slow and expensive — design for single-partition reads
2. **Connection strings in code**: use Managed Identity + Key Vault — never hardcode secrets
3. **Consumption plan for latency-critical**: cold starts add 1-10s — use Premium plan
4. **No dead-letter queue on Service Bus**: poison messages block processing — always configure DLQ
5. **Blob Storage all in Hot tier**: old data costs 10x more than Archive — use lifecycle management
6. **AKS without autoscaler**: over-provisioned nodes waste money — enable cluster autoscaler
7. **No resource locks on production**: accidental deletion happens — use CanNotDelete locks
8. **Ignoring Azure Advisor**: free recommendations for cost, security, performance — review weekly
