---
name: "Multi-Cloud"
version: "1.0.0"
description: "Cloud-agnostic architecture, abstraction layers, Terraform multi-provider, cost comparison, vendor lock-in avoidance"
tags:
  - multi-cloud
  - cloud-agnostic
  - terraform
  - vendor-lock-in
  - abstraction
  - cost-optimization
---

# Multi-Cloud

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie architektury działającej na wielu cloud providerach (AWS + GCP + Azure)
- Budowanie warstw abstrakcji nad cloud-specific API
- Terraform multi-provider configuration (modules per cloud)
- Porównywanie kosztów i capabilities między providerami
- Strategia unikania vendor lock-in
- Migracja między cloud providerami
- Disaster recovery z failover na inny cloud

## Instrukcje

### Cloud-Agnostic Architecture Layers

```
┌─────────────────────────────────────────┐
│         Application Layer               │
│   (business logic — cloud-agnostic)     │
├─────────────────────────────────────────┤
│         Abstraction Layer               │
│   (interfaces: Storage, Queue, DB)      │
├──────────┬──────────┬───────────────────┤
│   AWS    │   GCP    │   Azure           │
│ Adapter  │ Adapter  │   Adapter         │
├──────────┴──────────┴───────────────────┤
│         Infrastructure (Terraform)      │
└─────────────────────────────────────────┘
```

### Abstraction Layer Pattern
```typescript
// Define cloud-agnostic interface
interface ObjectStorage {
  upload(bucket: string, key: string, data: Buffer): Promise<string>;
  download(bucket: string, key: string): Promise<Buffer>;
  delete(bucket: string, key: string): Promise<void>;
  getSignedUrl(bucket: string, key: string, expiresIn: number): Promise<string>;
}

// AWS implementation
class S3Storage implements ObjectStorage {
  constructor(private s3: S3Client) {}
  async upload(bucket: string, key: string, data: Buffer): Promise<string> {
    await this.s3.send(new PutObjectCommand({ Bucket: bucket, Key: key, Body: data }));
    return `s3://${bucket}/${key}`;
  }
  // ... other methods
}

// GCP implementation
class GCSStorage implements ObjectStorage {
  constructor(private storage: Storage) {}
  async upload(bucket: string, key: string, data: Buffer): Promise<string> {
    await this.storage.bucket(bucket).file(key).save(data);
    return `gs://${bucket}/${key}`;
  }
  // ... other methods
}

// Factory — select based on environment
function createStorage(provider: 'aws' | 'gcp' | 'azure'): ObjectStorage {
  switch (provider) {
    case 'aws': return new S3Storage(new S3Client({}));
    case 'gcp': return new GCSStorage(new Storage());
    case 'azure': return new AzureBlobStorage(BlobServiceClient.fromConnectionString(conn));
  }
}
```

### Terraform Multi-Provider
```hcl
# modules/storage/main.tf — cloud-agnostic module interface
variable "provider_type" { type = string }  # "aws" | "gcp" | "azure"
variable "bucket_name"   { type = string }
variable "region"        { type = string }

module "aws_storage" {
  source = "./aws"
  count  = var.provider_type == "aws" ? 1 : 0
  bucket_name = var.bucket_name
  region      = var.region
}

module "gcp_storage" {
  source = "./gcp"
  count  = var.provider_type == "gcp" ? 1 : 0
  bucket_name = var.bucket_name
  region      = var.region
}

# modules/storage/aws/main.tf
resource "aws_s3_bucket" "this" {
  bucket = var.bucket_name
  tags   = { ManagedBy = "terraform", Cloud = "aws" }
}

# modules/storage/gcp/main.tf
resource "google_storage_bucket" "this" {
  name     = var.bucket_name
  location = var.region
  labels   = { managed-by = "terraform", cloud = "gcp" }
}
```

### Service Equivalence Map
| Capability | AWS | GCP | Azure |
|-----------|-----|-----|-------|
| Compute (serverless) | Lambda | Cloud Functions | Azure Functions |
| Compute (containers) | ECS/Fargate | Cloud Run | Container Apps |
| Kubernetes | EKS | GKE | AKS |
| Object storage | S3 | Cloud Storage | Blob Storage |
| NoSQL DB | DynamoDB | Firestore | Cosmos DB |
| Relational DB | RDS/Aurora | Cloud SQL/AlloyDB | Azure SQL |
| Message queue | SQS | Pub/Sub | Service Bus |
| Event bus | EventBridge | Eventarc | Event Grid |
| CDN | CloudFront | Cloud CDN | Azure CDN |
| DNS | Route 53 | Cloud DNS | Azure DNS |
| IAM | IAM | IAM | Entra ID |
| Monitoring | CloudWatch | Cloud Monitoring | Azure Monitor |
| IaC | CloudFormation | Deployment Manager | ARM/Bicep |

### Cost Comparison Strategy
```markdown
## Cost Comparison Checklist
1. Normalize compute: compare equivalent vCPU/memory configs
2. Include data transfer costs (often the hidden cost difference)
3. Account for committed use discounts (RI, CUD, Savings Plans)
4. Compare managed service pricing (per-request vs per-hour)
5. Factor in support plan costs per tier
6. Include egress costs — moving data OUT of cloud is expensive
7. Use cloud pricing calculators: AWS Calculator, GCP Calculator, Azure Pricing
```

### Vendor Lock-In Risk Assessment
| Risk Level | Service Type | Examples | Mitigation |
|-----------|-------------|----------|------------|
| Low | Compute (VMs, containers) | EC2, GCE, Azure VMs | Standard Docker/K8s |
| Medium | Managed databases | RDS, Cloud SQL, Azure SQL | Standard SQL, pg_dump |
| High | Serverless functions | Lambda, Cloud Functions | Abstraction layer |
| Very High | Proprietary services | DynamoDB, Spanner, Cosmos DB | Data export + migration plan |
| Critical | ML/AI services | SageMaker, Vertex AI | Open-source alternatives (MLflow) |

### Multi-Cloud Networking
```
┌──────────────┐     VPN/Interconnect     ┌──────────────┐
│   AWS VPC    │◄────────────────────────►│   GCP VPC    │
│  10.0.0.0/16 │                          │ 10.1.0.0/16  │
└──────┬───────┘                          └──────┬───────┘
       │           Transit Gateway /              │
       │           Cloud Router                   │
       │                                          │
┌──────┴───────┐                          ┌──────┴───────┐
│  Workloads   │                          │  Workloads   │
└──────────────┘                          └──────────────┘
```

Use **non-overlapping CIDR ranges** across clouds. Prefer **dedicated interconnect** over VPN for production traffic.

## Przykłady

### Example: Active-active multi-cloud
```
Users → Global Load Balancer (Cloudflare / Akamai)
              ├── AWS Region (us-east-1) — primary
              │     └── EKS + RDS (PostgreSQL)
              └── GCP Region (us-central1) — secondary
                    └── GKE + Cloud SQL (PostgreSQL)

Database sync: PostgreSQL logical replication (cross-cloud)
State sync: Redis Enterprise (multi-cloud cluster)
```

### Example: Best-of-breed multi-cloud
```
Frontend: Vercel (edge) → CloudFront (CDN)
Backend API: AWS EKS (mature K8s ecosystem)
ML/AI: GCP Vertex AI (best ML tooling)
Analytics: GCP BigQuery (best analytics engine)
Auth: Azure Entra ID (enterprise SSO)
```

## Anty-wzorce

1. **Multi-cloud for the sake of it**: adds complexity without clear benefit — need a real reason (compliance, best-of-breed, DR)
2. **No abstraction layer**: directly using cloud SDKs everywhere makes migration impossible — abstract at boundaries
3. **Ignoring data gravity**: data transfer between clouds is slow and expensive — keep compute near data
4. **Same architecture on every cloud**: each cloud has strengths — use cloud-native where it matters, abstract where it doesn't
5. **No unified observability**: separate monitoring per cloud creates blind spots — use cross-cloud tools (Datadog, Grafana Cloud)
6. **Overlapping CIDR ranges**: makes VPN/peering impossible — plan IP addressing upfront
7. **No cost governance**: multi-cloud multiplies billing complexity — centralize with FinOps tooling (Kubecost, CloudHealth)
8. **Treating multi-cloud as backup**: failover between clouds requires active testing — it won't "just work"
