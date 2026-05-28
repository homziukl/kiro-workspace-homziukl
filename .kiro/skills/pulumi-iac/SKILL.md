---
name: "Pulumi IaC"
version: "1.0.0"
description: "Infrastructure as Code in TypeScript/Python/Go, state management, stack references, policy as code"
tags:
  - pulumi
  - iac
  - infrastructure
  - typescript
  - cloud
  - devops
---

# Pulumi IaC

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik definiuje infrastrukturę za pomocą Pulumi (TS, Python, Go)
- Zarządzanie state i stack references między projektami
- Implementacja policy as code (CrossGuard)
- Migracja z Terraform do Pulumi lub odwrotnie
- Tworzenie reusable infrastructure components

## Instrukcje

### Pulumi vs Terraform
| Aspect | Pulumi | Terraform |
|--------|--------|-----------|
| Language | TypeScript, Python, Go, C#, Java | HCL (domain-specific) |
| State | Pulumi Cloud, S3, local | Terraform Cloud, S3, local |
| Testing | Standard unit test frameworks | terraform test (limited) |
| Loops/Conditions | Native language constructs | count, for_each, dynamic |
| IDE support | Full IntelliSense, type checking | HCL extension |
| Reuse | npm/pip/go packages | Terraform modules |

### Project Structure
```
infrastructure/
├── Pulumi.yaml              # Project definition
├── Pulumi.dev.yaml          # Dev stack config
├── Pulumi.staging.yaml      # Staging stack config
├── Pulumi.prod.yaml         # Production stack config
├── index.ts                 # Entry point
├── src/
│   ├── networking.ts        # VPC, subnets, security groups
│   ├── database.ts          # RDS, DynamoDB
│   ├── compute.ts           # ECS, Lambda, EC2
│   └── monitoring.ts        # CloudWatch, alarms
├── components/              # Reusable components
│   ├── vpc.ts
│   └── ecs-service.ts
└── __tests__/               # Infrastructure tests
    └── networking.test.ts
```

### Basic Patterns (TypeScript)
```typescript
import * as pulumi from "@pulumi/pulumi";
import * as aws from "@pulumi/aws";

// Configuration per stack
const config = new pulumi.Config();
const environment = pulumi.getStack(); // "dev", "staging", "prod"
const instanceType = config.get("instanceType") || "t3.micro";

// Create resources with meaningful names
const vpc = new aws.ec2.Vpc("main-vpc", {
  cidrBlock: "10.0.0.0/16",
  enableDnsHostnames: true,
  tags: {
    Name: `${environment}-vpc`,
    Environment: environment,
    ManagedBy: "pulumi",
  },
});

// Export outputs for other stacks
export const vpcId = vpc.id;
export const vpcCidr = vpc.cidrBlock;
```

### Stack References (Cross-Stack)
```typescript
// In the application stack, reference the networking stack
const networkingStack = new pulumi.StackReference(`org/networking/${environment}`);
const vpcId = networkingStack.getOutput("vpcId");
const subnetIds = networkingStack.getOutput("subnetIds");

// Use outputs from another stack
const service = new aws.ecs.Service("myapp", {
  networkConfiguration: {
    subnets: subnetIds,
  },
});
```

### Component Resources (Reusable)
```typescript
import * as pulumi from "@pulumi/pulumi";
import * as aws from "@pulumi/aws";

interface EcsServiceArgs {
  vpcId: pulumi.Input<string>;
  subnetIds: pulumi.Input<string[]>;
  image: string;
  cpu: number;
  memory: number;
  desiredCount: number;
}

class EcsService extends pulumi.ComponentResource {
  public readonly url: pulumi.Output<string>;

  constructor(name: string, args: EcsServiceArgs, opts?: pulumi.ComponentResourceOptions) {
    super("custom:EcsService", name, {}, opts);

    // Create task definition, service, ALB, etc.
    // All resources are children of this component

    this.registerOutputs({ url: this.url });
  }
}
```

### Policy as Code (CrossGuard)
```typescript
import { PolicyPack, validateResourceOfType } from "@pulumi/policy";
import * as aws from "@pulumi/aws";

new PolicyPack("security-policies", {
  policies: [
    {
      name: "no-public-s3",
      description: "S3 buckets must not be publicly accessible",
      enforcementLevel: "mandatory",
      validateResource: validateResourceOfType(aws.s3.Bucket, (bucket, args, reportViolation) => {
        if (bucket.acl === "public-read" || bucket.acl === "public-read-write") {
          reportViolation("S3 buckets must not have public ACLs");
        }
      }),
    },
    {
      name: "require-tags",
      description: "All resources must have Environment and ManagedBy tags",
      enforcementLevel: "mandatory",
      validateResource: (args, reportViolation) => {
        if (args.props.tags) {
          if (!args.props.tags.Environment) reportViolation("Missing 'Environment' tag");
          if (!args.props.tags.ManagedBy) reportViolation("Missing 'ManagedBy' tag");
        }
      },
    },
  ],
});
```

### State Management
- **Pulumi Cloud** (default): managed state, encryption, history, RBAC
- **S3 backend**: `pulumi login s3://my-state-bucket`
- **Local**: `pulumi login --local` (not recommended for teams)
- Always encrypt secrets: `pulumi config set --secret dbPassword hunter2`

## Przykłady

### Example: Complete ECS Fargate service
```typescript
const cluster = new aws.ecs.Cluster("app-cluster");

const taskDef = new aws.ecs.TaskDefinition("app-task", {
  family: "myapp",
  cpu: "256",
  memory: "512",
  networkMode: "awsvpc",
  requiresCompatibilities: ["FARGATE"],
  executionRoleArn: executionRole.arn,
  containerDefinitions: JSON.stringify([{
    name: "myapp",
    image: "myapp:1.0.0",
    portMappings: [{ containerPort: 8080 }],
    logConfiguration: {
      logDriver: "awslogs",
      options: {
        "awslogs-group": logGroup.name,
        "awslogs-region": "eu-west-1",
        "awslogs-stream-prefix": "myapp",
      },
    },
  }]),
});
```

## Anty-wzorce

1. **Hardcoded values**: use `pulumi.Config()` for environment-specific values
2. **No state locking**: concurrent updates can corrupt state — use managed backends
3. **Secrets in plain text**: always use `--secret` flag for sensitive config
4. **Monolithic stacks**: one giant stack for everything — split by lifecycle (networking, app, monitoring)
5. **No testing**: infrastructure code needs tests too — use `@pulumi/pulumi/testing`
6. **Manual changes**: never modify resources outside Pulumi — state drift causes problems
