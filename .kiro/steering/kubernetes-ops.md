---
inclusion: auto
description: "Kubernetes operations best practices — auto-loaded when editing k8s/helm files"
globs: "k8s/**, helm/**, kubernetes/**"
---

# Kubernetes Operations

## Resource Defaults
When creating Kubernetes manifests, always include:
- Resource requests AND limits for every container
- Liveness and readiness probes
- Pod disruption budgets for production workloads
- Anti-affinity rules for high availability
- Specific image tags (never `:latest`)
- Service account (never use `default`)

## Security Defaults
- Network policies: default-deny, then allow specific traffic
- RBAC: least privilege, namespace-scoped Roles over ClusterRoles
- Secrets: use external secret managers (AWS Secrets Manager, Vault) over K8s Secrets
- Pod security: `runAsNonRoot: true`, `readOnlyRootFilesystem: true`
- Image scanning: scan images in CI before deployment

## Deployment Checklist
Before deploying to production:
- [ ] Resource limits set and tested under load
- [ ] Health checks verified (liveness, readiness, startup)
- [ ] Rolling update strategy configured (maxSurge, maxUnavailable)
- [ ] PDB (PodDisruptionBudget) set with minAvailable
- [ ] HPA configured with appropriate metrics and thresholds
- [ ] Network policies applied
- [ ] Monitoring and alerting configured
- [ ] Rollback procedure documented and tested

## Helm Best Practices
- Use `values.yaml` for defaults, override per environment
- Template helpers in `_helpers.tpl` for consistent labels and names
- Always include `NOTES.txt` with post-install instructions
- Pin chart dependencies to specific versions
- Lint before deploy: `helm lint` and `helm template`

## Troubleshooting Quick Reference
```bash
# Pod not starting
kubectl describe pod <name> -n <ns>    # Check events
kubectl logs <name> -n <ns> --previous # Check previous container logs

# Service not reachable
kubectl get endpoints <svc> -n <ns>    # Check if endpoints exist
kubectl port-forward svc/<svc> 8080:80 # Test directly

# Resource issues
kubectl top pods -n <ns>               # Check resource usage
kubectl get events -n <ns> --sort-by='.lastTimestamp'
```
