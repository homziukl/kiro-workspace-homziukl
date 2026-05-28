---
name: "GCP Patterns"
version: "1.0.0"
description: "Cloud Run, Cloud Functions, BigQuery, Pub/Sub, Cloud Storage, Firestore, GKE patterns"
tags:
  - gcp
  - google-cloud
  - cloud-run
  - cloud-functions
  - bigquery
  - pubsub
  - firestore
  - gke
---

# GCP Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie architektury na Google Cloud Platform
- Implementacja serverless z Cloud Run lub Cloud Functions
- Analityka danych z BigQuery (SQL analytics, streaming inserts)
- Event-driven messaging z Pub/Sub
- Przechowywanie obiektów w Cloud Storage (lifecycle, signed URLs)
- Bazy danych: Firestore (NoSQL), Cloud SQL, Spanner
- Orkiestracja kontenerów z GKE (Google Kubernetes Engine)
- Pliki `**/gcp/**`, `gcloud*` aktywują ten skill

## Instrukcje

### Cloud Run — Serverless Containers
Cloud Run uruchamia kontenery bez zarządzania infrastrukturą. Idealne dla API, mikroserwisów, web apps.

```dockerfile
# Dockerfile for Cloud Run
FROM node:20-slim
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
EXPOSE 8080
CMD ["node", "server.js"]
```

```bash
# Deploy to Cloud Run
gcloud run deploy my-service \
  --image gcr.io/PROJECT_ID/my-service:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --min-instances 0 \
  --max-instances 10 \
  --set-env-vars "NODE_ENV=production"
```

Best practices:
- Set `--min-instances 1` for latency-sensitive services (avoid cold starts)
- Use Cloud Run Jobs for batch/scheduled work (not long-running containers)
- Configure concurrency (`--concurrency 80`) based on app's thread safety
- Use Cloud Run service-to-service auth with IAM (no API keys)

### Cloud Functions (2nd gen)
```python
import functions_framework
from google.cloud import firestore

@functions_framework.http
def create_user(request):
    """HTTP Cloud Function."""
    data = request.get_json()
    db = firestore.Client()
    doc_ref = db.collection('users').document()
    doc_ref.set({'name': data['name'], 'email': data['email']})
    return {'id': doc_ref.id}, 201

@functions_framework.cloud_event
def process_pubsub(cloud_event):
    """Pub/Sub triggered function."""
    import base64
    message = base64.b64decode(cloud_event.data["message"]["data"]).decode()
    print(f"Received: {message}")
```

### BigQuery — Analytics at Scale
```sql
-- Partitioned table (cost optimization — scan only needed partitions)
CREATE TABLE `project.dataset.events`
PARTITION BY DATE(event_timestamp)
CLUSTER BY user_id, event_type
AS SELECT * FROM `project.dataset.raw_events`;

-- Streaming insert from application
-- Use Storage Write API for high-throughput (not legacy streaming)

-- Cost control: always use LIMIT during exploration
SELECT user_id, COUNT(*) as events
FROM `project.dataset.events`
WHERE DATE(event_timestamp) = CURRENT_DATE()
GROUP BY user_id
ORDER BY events DESC
LIMIT 100;
```

BigQuery best practices:
- **Partition** tables by date/timestamp — reduces scan cost dramatically
- **Cluster** by frequently filtered columns (up to 4)
- Use **materialized views** for repeated aggregations
- Set **slot reservations** for predictable costs (vs on-demand per-TB pricing)
- Use `INFORMATION_SCHEMA` to monitor query costs before running

### Pub/Sub — Messaging
```python
from google.cloud import pubsub_v1
import json

# Publisher
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path('project-id', 'orders')

data = json.dumps({'order_id': '123', 'amount': 99.99}).encode('utf-8')
future = publisher.publish(topic_path, data, event_type='order.created')
print(f"Published message ID: {future.result()}")

# Subscriber (pull)
subscriber = pubsub_v1.SubscriberClient()
subscription_path = subscriber.subscription_path('project-id', 'orders-sub')

def callback(message):
    data = json.loads(message.data.decode('utf-8'))
    print(f"Processing order: {data['order_id']}")
    message.ack()

subscriber.subscribe(subscription_path, callback=callback)
```

Pub/Sub patterns:
- **Fan-out**: one topic, multiple subscriptions (each gets all messages)
- **Dead letter topic**: redirect failed messages after N retries
- **Ordering**: use ordering keys for per-entity ordering (not global)
- **Exactly-once**: enable exactly-once delivery on subscription (Cloud Dataflow)

### Firestore — NoSQL Document DB
```typescript
import { getFirestore, collection, doc, setDoc, query, where, getDocs } from 'firebase/firestore';

const db = getFirestore();

// Write document
await setDoc(doc(db, 'users', 'user123'), {
  name: 'Alice',
  email: 'alice@example.com',
  createdAt: new Date(),
});

// Query with composite index
const q = query(
  collection(db, 'orders'),
  where('userId', '==', 'user123'),
  where('status', '==', 'pending'),
);
const snapshot = await getDocs(q);
```

### GKE — Google Kubernetes Engine
```bash
# Create autopilot cluster (recommended — GCP manages nodes)
gcloud container clusters create-auto my-cluster \
  --region us-central1 \
  --release-channel regular

# Standard cluster (more control)
gcloud container clusters create my-cluster \
  --region us-central1 \
  --num-nodes 3 \
  --machine-type e2-standard-4 \
  --enable-autoscaling --min-nodes 1 --max-nodes 10
```

GKE decision: **Autopilot** (pay per pod, no node management) vs **Standard** (full control, node pools).

### Cloud Storage Lifecycle
```json
{
  "lifecycle": {
    "rule": [
      {"action": {"type": "SetStorageClass", "storageClass": "NEARLINE"}, "condition": {"age": 30}},
      {"action": {"type": "SetStorageClass", "storageClass": "COLDLINE"}, "condition": {"age": 90}},
      {"action": {"type": "Delete"}, "condition": {"age": 365}}
    ]
  }
}
```

## Przykłady

### Example: Event-driven architecture on GCP
```
Cloud Storage (upload) → Pub/Sub → Cloud Function (process)
                                        ↓
                                   BigQuery (analytics)
                                        ↓
                                   Looker Studio (dashboard)
```

### Example: Microservices on Cloud Run
```
Cloud Load Balancer → Cloud Run (API Gateway)
                          ↓
              ┌───────────┼───────────┐
        Cloud Run    Cloud Run    Cloud Run
        (users)      (orders)     (payments)
              ↓           ↓            ↓
          Firestore   Cloud SQL    Cloud SQL
```

## Anty-wzorce

1. **No partitioning in BigQuery**: scanning full tables costs $$$ — always partition by date
2. **Pub/Sub without DLQ**: poison messages block the subscription — configure dead letter topic
3. **Cloud Functions for long tasks**: 9-min timeout limit — use Cloud Run Jobs instead
4. **Firestore deep nesting**: subcollections >3 levels deep become unmanageable — flatten
5. **GKE Standard for small workloads**: node overhead is expensive — use Autopilot or Cloud Run
6. **No IAM least privilege**: over-permissive service accounts — use Workload Identity + minimal roles
7. **Ignoring BigQuery slot costs**: on-demand pricing can spike — set custom cost controls
8. **Cloud Storage without lifecycle**: old objects accumulate cost — automate class transitions
