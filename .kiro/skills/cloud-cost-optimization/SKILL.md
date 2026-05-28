---
name: "Cloud Cost Optimization"
version: "1.0.0"
description: "AWS Cost Explorer, reserved instances, spot instances, right-sizing, cost tags, savings plans"
tags:
  - cost-optimization
  - finops
  - reserved-instances
  - spot-instances
  - right-sizing
  - savings-plans
  - cloud-costs
---

# Cloud Cost Optimization

## Kiedy używać
Aktywuj ten skill gdy:
- Analiza i redukcja kosztów cloud (AWS, GCP, Azure)
- Planowanie Reserved Instances, Savings Plans, Committed Use Discounts
- Right-sizing instancji (compute, database, storage)
- Implementacja cost tagging strategy
- Spot/Preemptible instances dla fault-tolerant workloads
- FinOps practices: budgets, alerts, showback/chargeback
- Audyt kosztów infrastruktury (`#cost-review`)

## Instrukcje

### FinOps Framework
```
┌─────────────────────────────────────────┐
│              FinOps Lifecycle            │
│                                         │
│   Inform → Optimize → Operate → Repeat  │
│                                         │
│   Inform: visibility, tagging, reports  │
│   Optimize: right-size, commit, clean   │
│   Operate: budgets, alerts, governance  │
└─────────────────────────────────────────┘
```

### Cost Tagging Strategy
```json
{
  "required_tags": {
    "Environment": "production | staging | development",
    "Team": "platform | backend | frontend | data | ml",
    "Project": "project-name",
    "CostCenter": "CC-1234",
    "Owner": "team-lead@company.com",
    "ManagedBy": "terraform | manual | cdk"
  },
  "enforcement": "AWS Config rule / Azure Policy / GCP Org Policy"
}
```

Tag enforcement:
- **AWS**: AWS Config rule `required-tags` + SCP to deny untagged resource creation
- **GCP**: Organization Policy + labels on all resources
- **Azure**: Azure Policy `require tag` + deny effect

### Right-Sizing
```bash
# AWS — check underutilized instances
aws ce get-rightsizing-recommendation \
  --service EC2 \
  --configuration '{"RecommendationTarget":"SAME_INSTANCE_FAMILY","BenefitsConsidered":true}'

# Key metrics to check:
# - CPU utilization < 20% average → downsize
# - Memory utilization < 30% → downsize
# - Network throughput < 10% of capacity → smaller instance
# - Storage IOPS < 20% of provisioned → switch to gp3 or reduce IOPS
```

Right-sizing decision matrix:
| Avg CPU | Avg Memory | Action |
|---------|-----------|--------|
| < 10% | < 20% | Terminate or move to serverless |
| < 20% | < 30% | Downsize by 1-2 instance sizes |
| 20-60% | 30-70% | Optimal — consider commitment |
| > 80% | > 80% | Upsize or add auto-scaling |

### Reserved Instances & Savings Plans

**AWS Savings Plans** (recommended over RIs):
| Type | Flexibility | Discount |
|------|------------|----------|
| Compute Savings Plan | Any instance family, region, OS, tenancy | 20-40% |
| EC2 Instance Savings Plan | Specific instance family + region | 30-50% |
| SageMaker Savings Plan | SageMaker instances | 20-40% |

**GCP Committed Use Discounts (CUDs)**:
- 1-year: ~20-28% discount
- 3-year: ~40-52% discount
- Spend-based (flexible) or resource-based (specific vCPU/memory)

**Azure Reservations**:
- 1-year: ~20-40% discount
- 3-year: ~40-60% discount
- Exchange and refund policies available

### Spot / Preemptible Instances
```yaml
# AWS EKS with Spot instances (Karpenter)
apiVersion: karpenter.sh/v1beta1
kind: NodePool
metadata:
  name: spot-pool
spec:
  template:
    spec:
      requirements:
        - key: karpenter.sh/capacity-type
          operator: In
          values: ["spot"]
        - key: node.kubernetes.io/instance-type
          operator: In
          values: ["m5.large", "m5.xlarge", "m5a.large", "m5a.xlarge"]
      # Diversify instance types to reduce interruption risk
  disruption:
    consolidationPolicy: WhenUnderutilized
```

Spot best practices:
- **Diversify** across instance types and AZs (reduces interruption probability)
- **Handle interruptions**: 2-minute warning (AWS), 30s (GCP) — graceful shutdown
- Use for: batch processing, CI/CD runners, stateless workers, dev/test
- Avoid for: databases, stateful services, single-instance workloads

### Storage Cost Optimization
```
S3 Storage Classes (AWS):
Standard → Intelligent-Tiering → Infrequent Access → Glacier → Deep Archive
  $0.023/GB    auto-tier           $0.0125/GB      $0.004/GB   $0.00099/GB

Lifecycle policy:
- 0-30 days: Standard (frequent access)
- 30-90 days: Infrequent Access
- 90-365 days: Glacier Instant Retrieval
- 365+ days: Deep Archive
- Delete after: N days (if applicable)
```

```python
# Find and clean unused resources
# EBS volumes not attached to any instance
aws ec2 describe-volumes \
  --filters "Name=status,Values=available" \
  --query "Volumes[*].{ID:VolumeId,Size:Size,Created:CreateTime}" \
  --output table

# Elastic IPs not associated
aws ec2 describe-addresses \
  --query "Addresses[?AssociationId==null].{IP:PublicIp,AllocId:AllocationId}"

# Old snapshots (>90 days)
aws ec2 describe-snapshots --owner-ids self \
  --query "Snapshots[?StartTime<='$(date -d '-90 days' +%Y-%m-%d)']"
```

### Budget & Alerts
```bash
# AWS Budget with alert
aws budgets create-budget --account-id 123456789012 --budget '{
  "BudgetName": "monthly-total",
  "BudgetLimit": {"Amount": "10000", "Unit": "USD"},
  "TimeUnit": "MONTHLY",
  "BudgetType": "COST"
}' --notifications-with-subscribers '[{
  "Notification": {
    "NotificationType": "ACTUAL",
    "ComparisonOperator": "GREATER_THAN",
    "Threshold": 80,
    "ThresholdType": "PERCENTAGE"
  },
  "Subscribers": [{"SubscriptionType": "EMAIL", "Address": "team@company.com"}]
}]'
```

### Cost Optimization Checklist
```markdown
## Weekly
- [ ] Review cost anomaly alerts
- [ ] Check for untagged resources
- [ ] Review idle/unused resources

## Monthly
- [ ] Right-sizing recommendations review
- [ ] Savings Plan / RI coverage analysis
- [ ] Storage lifecycle policy audit
- [ ] Data transfer cost review

## Quarterly
- [ ] Commitment purchase/renewal decisions
- [ ] Architecture review for cost efficiency
- [ ] Negotiate Enterprise Discount Program (EDP)
- [ ] Review and update budgets
```

## Przykłady

### Example: Quick wins (typical 20-40% savings)
```
1. Delete unused resources: unattached EBS, old snapshots, idle LBs
2. Right-size over-provisioned instances (CPU < 20%)
3. Enable S3 Intelligent-Tiering on all buckets
4. Switch gp2 → gp3 EBS volumes (20% cheaper, better performance)
5. Use Graviton/ARM instances (20% cheaper than x86)
6. Schedule dev/test environments off-hours (evenings, weekends)
7. Purchase Compute Savings Plan for steady-state baseline
```

### Example: Cost allocation report
```
| Team      | Service    | Monthly Cost | % of Total | Trend  |
|-----------|-----------|-------------|-----------|--------|
| Platform  | EKS       | $12,500     | 35%       | ↑ +8%  |
| Backend   | RDS       | $8,200      | 23%       | → flat |
| Data      | EMR/S3    | $6,800      | 19%       | ↓ -5%  |
| Frontend  | CloudFront| $3,100      | 9%        | → flat |
| ML        | SageMaker | $5,400      | 15%       | ↑ +22% |
```

## Anty-wzorce

1. **No tagging**: impossible to attribute costs to teams/projects — enforce tags from day 1
2. **Over-committing**: buying 3-year RIs for volatile workloads — start with 1-year, cover only baseline
3. **Ignoring data transfer**: inter-region and internet egress costs add up fast — keep traffic local
4. **Dev environments 24/7**: paying for idle resources nights and weekends — schedule stop/start
5. **Single large instance**: one m5.4xlarge instead of auto-scaling group — scale horizontally
6. **No budget alerts**: surprise bills at month end — set alerts at 50%, 80%, 100% of budget
7. **Optimizing too early**: premature optimization before understanding usage patterns — observe 2-4 weeks first
8. **Ignoring Graviton/ARM**: same performance at 20% lower cost — test compatibility and switch
