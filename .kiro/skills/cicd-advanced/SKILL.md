---
name: "CI/CD Advanced"
version: "1.0.0"
description: "Multi-environment pipelines, canary deployments, blue-green, feature flags, automated rollback"
tags:
  - cicd
  - deployment
  - pipeline
  - canary
  - blue-green
  - devops
---

# CI/CD Advanced

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik projektuje pipeline CI/CD dla wielu środowisk
- Implementacja canary lub blue-green deployments
- Konfiguracja automated rollback na podstawie metryk
- Integracja feature flags z procesem deployment
- Optymalizacja czasu pipeline (caching, parallelism)

## Instrukcje

### Multi-Environment Pipeline
```
Feature Branch → PR → main → staging → production

Stages:
1. BUILD: compile, lint, unit tests, SAST scan
2. TEST: integration tests, contract tests, E2E tests
3. STAGING: deploy to staging, smoke tests, manual QA
4. CANARY: deploy to 5% of production traffic
5. PRODUCTION: progressive rollout (25% → 50% → 100%)
```

### Deployment Strategies

#### Blue-Green Deployment
```
Before:  [Blue (v1)] ← Load Balancer ← Traffic
After:   [Blue (v1)]
         [Green (v2)] ← Load Balancer ← Traffic

Steps:
1. Deploy v2 to Green environment (identical to Blue)
2. Run smoke tests against Green
3. Switch load balancer to Green
4. Monitor for errors (5-15 minutes)
5. If OK: decommission Blue. If not: switch back to Blue (instant rollback)
```

#### Canary Deployment
```
Phase 1: [v1: 95%] [v2: 5%]   ← Monitor for 15 min
Phase 2: [v1: 75%] [v2: 25%]  ← Monitor for 15 min
Phase 3: [v1: 50%] [v2: 50%]  ← Monitor for 15 min
Phase 4: [v1: 0%]  [v2: 100%] ← Full rollout

Automated rollback if:
- Error rate > baseline + 1%
- Latency p99 > baseline + 50ms
- Any SEV1/SEV2 alert fires
```

#### Rolling Update
```
Pods: [v1] [v1] [v1] [v1]
Step 1: [v2] [v1] [v1] [v1]  ← Replace one at a time
Step 2: [v2] [v2] [v1] [v1]
Step 3: [v2] [v2] [v2] [v1]
Step 4: [v2] [v2] [v2] [v2]  ← Complete
```

### GitHub Actions Pipeline Example
```yaml
name: Deploy
on:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20', cache: 'npm' }
      - run: npm ci
      - run: npm run lint
      - run: npm run test
      - run: npm run build
      - uses: actions/upload-artifact@v4
        with: { name: build, path: dist/ }

  deploy-staging:
    needs: build
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - uses: actions/download-artifact@v4
      - run: ./deploy.sh staging
      - run: ./smoke-tests.sh staging

  deploy-production:
    needs: deploy-staging
    runs-on: ubuntu-latest
    environment: production    # Requires approval
    steps:
      - uses: actions/download-artifact@v4
      - run: ./deploy.sh production --canary 5
      - run: sleep 900  # Monitor for 15 minutes
      - run: ./check-metrics.sh production
      - run: ./deploy.sh production --promote 100
```

### Automated Rollback
```yaml
# After canary deployment, check metrics
- name: Verify canary health
  run: |
    ERROR_RATE=$(curl -s "$PROMETHEUS_URL/api/v1/query?query=rate(http_errors[5m])")
    if (( $(echo "$ERROR_RATE > 0.01" | bc -l) )); then
      echo "Error rate too high: $ERROR_RATE"
      ./deploy.sh production --rollback
      exit 1
    fi
```

### Pipeline Optimization
- **Caching**: cache node_modules, pip packages, Docker layers
- **Parallelism**: run lint, unit tests, and type check in parallel
- **Incremental builds**: only rebuild what changed (Nx, Turborepo)
- **Skip unnecessary**: don't run E2E tests for docs-only changes
- **Artifact reuse**: build once, deploy the same artifact to all environments

### Feature Flags Integration
```
Deploy flow with feature flags:
1. Deploy code with feature behind flag (OFF by default)
2. Enable flag for internal users → test in production
3. Enable flag for 5% of users → canary
4. Enable flag for 100% → full rollout
5. Remove flag and dead code → cleanup

Benefits:
- Decouple deployment from release
- Instant rollback (toggle flag OFF)
- A/B testing built into deployment
- Trunk-based development (no long-lived branches)
```

## Przykłady

### Example: Canary with automated rollback
```
14:00 — Deploy v2.3.1 to canary (5% traffic)
14:00 — Automated metrics check starts
14:05 — Error rate: 0.08% (baseline: 0.05%) ✅ Within threshold
14:10 — Latency p99: 180ms (baseline: 150ms) ✅ Within threshold
14:15 — Promote to 25%
14:20 — Error rate: 0.12% (baseline: 0.05%) ⚠️ Elevated
14:25 — Error rate: 0.15% (baseline: 0.05%) ❌ Exceeds threshold
14:25 — AUTOMATED ROLLBACK initiated
14:26 — Traffic shifted back to v2.3.0
14:27 — Error rate returns to baseline ✅
14:30 — Incident ticket created, team notified
```

## Anty-wzorce

1. **No staging environment**: deploying directly to production without testing
2. **Manual deployments**: "SSH into server and pull latest" — automate everything
3. **No rollback plan**: every deployment must have a tested rollback mechanism
4. **Big bang releases**: deploying 3 months of changes at once — deploy small, deploy often
5. **Ignoring metrics during deploy**: not monitoring error rate and latency during rollout
6. **Long-lived feature branches**: merge conflicts, integration hell — use trunk-based + feature flags
7. **No deployment approval for production**: at least one human approval for prod deployments
