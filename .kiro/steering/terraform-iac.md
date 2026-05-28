---
inclusion: auto
description: "Terraform moduły, state management, provider patterns, best practices"
globs:
  - "**/*.tf"
  - "**/*.tfvars"
  - "**/terraform/**"
---

# Terraform IaC — Infrastructure as Code

## Struktura modułów
```
terraform/
├── modules/
│   ├── networking/
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── outputs.tf
│   ├── compute/
│   └── database/
├── environments/
│   ├── dev/
│   │   ├── main.tf
│   │   ├── terraform.tfvars
│   │   └── backend.tf
│   ├── staging/
│   └── prod/
└── modules.tf
```

## State Management
- Remote state: S3 + DynamoDB (locking), Terraform Cloud, GCS
- State locking — zapobiega równoczesnym zmianom
- Nigdy nie edytuj state ręcznie — `terraform state mv`, `terraform import`
- Osobny state per environment (dev/staging/prod)

## Best Practices
- `terraform fmt` — formatowanie kodu
- `terraform validate` — walidacja składni
- `terraform plan` przed każdym `apply`
- Taguj wszystkie zasoby: Name, Environment, Team, ManagedBy
- Używaj `data` sources zamiast hardcoded IDs
- Variables z `description` i `validation` blocks
- Outputs dla wartości potrzebnych innym modułom
