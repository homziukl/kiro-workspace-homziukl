---
trigger: manual
command: "#k8s-deploy"
description: "Kubernetes deployment workflow — Helm, manifest validation, rollout strategy, verification"
globs: []
---

# Kubernetes Deployment Workflow

## Activation
User types `#k8s-deploy` to start a guided Kubernetes deployment.

## Step 1: Deployment Context
Ask the user:
- What are you deploying? (new service, update, config change)
- Which cluster and namespace? (dev, staging, production)
- Deployment method? (Helm, kubectl apply, ArgoCD, Flux)
- Is this a breaking change? (DB migration, API change, config change)

## Step 2: Pre-Deployment Checks
- [ ] Image built and pushed to registry with specific tag
- [ ] Manifests/Helm values validated (`helm lint`, `kubectl --dry-run`)
- [ ] Resource limits set (CPU, memory)
- [ ] Health checks configured (liveness, readiness)
- [ ] Secrets and ConfigMaps up to date
- [ ] Network policies reviewed
- [ ] PDB (PodDisruptionBudget) configured

## Step 3: Deploy
For Helm:
```bash
helm upgrade --install <release> <chart> \
  -n <namespace> \
  -f values-<env>.yaml \
  --set image.tag=<version> \
  --wait --timeout 5m
```

For kubectl:
```bash
kubectl apply -f manifests/ -n <namespace>
kubectl rollout status deployment/<name> -n <namespace> --timeout=5m
```

## Step 4: Verify
- [ ] Pods running and ready: `kubectl get pods -n <ns>`
- [ ] No restart loops: `kubectl get pods -n <ns> -w`
- [ ] Endpoints registered: `kubectl get endpoints <svc> -n <ns>`
- [ ] Smoke test passing: `curl <service-url>/health`
- [ ] Metrics normal: check dashboard for error rate and latency
- [ ] Logs clean: `kubectl logs -l app=<name> -n <ns> --tail=50`

## Step 5: Rollback (if needed)
```bash
# Helm rollback
helm rollback <release> <revision> -n <namespace>

# kubectl rollback
kubectl rollout undo deployment/<name> -n <namespace>
```

## Step 6: Post-Deployment
- [ ] Update deployment log / changelog
- [ ] Notify team of successful deployment
- [ ] Monitor for 15-30 minutes post-deploy
- [ ] Close deployment ticket
