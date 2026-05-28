---
name: "Kubernetes Patterns"
version: "1.0.0"
description: "Pod design patterns, Helm charts, operators, Istio service mesh, network policies, RBAC, resource management"
tags:
  - kubernetes
  - k8s
  - helm
  - containers
  - orchestration
  - devops
---

# Kubernetes Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik pracuje z plikami `k8s/**`, `helm/**`, `kubernetes/**`
- Projektowanie deploymentów, services, ingress w Kubernetes
- Tworzenie lub modyfikacja Helm charts
- Konfiguracja network policies, RBAC, resource limits
- Troubleshooting problemów z podami, serwisami, ingress
- Migracja aplikacji do Kubernetes

## Instrukcje

### Pod Design Patterns

#### Sidecar Pattern
Container pomocniczy w tym samym podzie — dzieli sieć i storage:
```yaml
spec:
  containers:
    - name: app
      image: myapp:1.0
      ports:
        - containerPort: 8080
    - name: log-shipper          # Sidecar: ships logs to central system
      image: fluentbit:latest
      volumeMounts:
        - name: logs
          mountPath: /var/log/app
  volumes:
    - name: logs
      emptyDir: {}
```
Use cases: log shipping, proxy (Envoy), config reload, TLS termination.

#### Init Container Pattern
Runs before main containers — setup, migration, dependency check:
```yaml
spec:
  initContainers:
    - name: db-migration
      image: myapp-migrate:1.0
      command: ['./migrate', '--up']
    - name: wait-for-db
      image: busybox
      command: ['sh', '-c', 'until nc -z db-service 5432; do sleep 2; done']
  containers:
    - name: app
      image: myapp:1.0
```

### Resource Management
Always set requests AND limits:
```yaml
resources:
  requests:           # Scheduler uses this for placement
    cpu: "250m"       # 0.25 CPU core
    memory: "256Mi"   # 256 MiB RAM
  limits:             # Container gets killed if exceeds
    cpu: "500m"       # 0.5 CPU core
    memory: "512Mi"   # 512 MiB RAM
```
Rules:
- requests = what you typically need (for scheduling)
- limits = maximum allowed (for protection)
- CPU limit: 2-4x request. Memory limit: 1.5-2x request
- No limits = pod can consume entire node resources (dangerous)

### Helm Chart Structure
```
mychart/
├── Chart.yaml          # Chart metadata (name, version, dependencies)
├── values.yaml         # Default configuration values
├── templates/
│   ├── deployment.yaml # Deployment template
│   ├── service.yaml    # Service template
│   ├── ingress.yaml    # Ingress template
│   ├── configmap.yaml  # ConfigMap template
│   ├── _helpers.tpl    # Template helpers (labels, names)
│   └── NOTES.txt       # Post-install instructions
└── charts/             # Dependency charts
```

### Network Policies
Default deny all, then allow specific traffic:
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
spec:
  podSelector: {}          # Apply to all pods in namespace
  policyTypes:
    - Ingress
    - Egress
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-frontend-to-backend
spec:
  podSelector:
    matchLabels:
      app: backend
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app: frontend
      ports:
        - port: 8080
```

### RBAC Best Practices
```yaml
# Role: namespace-scoped permissions
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: app-deployer
  namespace: production
rules:
  - apiGroups: ["apps"]
    resources: ["deployments"]
    verbs: ["get", "list", "update", "patch"]  # No create/delete
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["get", "list", "watch"]            # Read-only for pods
```
Principles:
- Least privilege: only permissions needed for the task
- Namespace isolation: use Roles (not ClusterRoles) when possible
- Service accounts: one per application, never use default
- Audit: regularly review who has what access

### Health Checks
```yaml
livenessProbe:            # Is the container alive? (restart if not)
  httpGet:
    path: /healthz
    port: 8080
  initialDelaySeconds: 15
  periodSeconds: 10
  failureThreshold: 3

readinessProbe:           # Is the container ready for traffic? (remove from LB if not)
  httpGet:
    path: /ready
    port: 8080
  initialDelaySeconds: 5
  periodSeconds: 5

startupProbe:             # Is the container still starting? (don't check liveness yet)
  httpGet:
    path: /healthz
    port: 8080
  failureThreshold: 30
  periodSeconds: 10
```

### Deployment Strategies
```yaml
# Rolling update (default) — gradual replacement
strategy:
  type: RollingUpdate
  rollingUpdate:
    maxSurge: 25%          # Max extra pods during update
    maxUnavailable: 25%    # Max pods unavailable during update

# Recreate — kill all, then create new (downtime)
strategy:
  type: Recreate
```

### HPA (Horizontal Pod Autoscaler)
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: myapp-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: myapp
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

## Przykłady

### Example: Production-ready deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: myapp
  labels:
    app: myapp
    version: v1.2.3
spec:
  replicas: 3
  selector:
    matchLabels:
      app: myapp
  template:
    metadata:
      labels:
        app: myapp
    spec:
      serviceAccountName: myapp-sa
      containers:
        - name: myapp
          image: myapp:1.2.3    # Always use specific tags, never :latest
          ports:
            - containerPort: 8080
          resources:
            requests: { cpu: "250m", memory: "256Mi" }
            limits: { cpu: "500m", memory: "512Mi" }
          livenessProbe:
            httpGet: { path: /healthz, port: 8080 }
          readinessProbe:
            httpGet: { path: /ready, port: 8080 }
          env:
            - name: DB_HOST
              valueFrom:
                secretKeyRef:
                  name: db-credentials
                  key: host
      topologySpreadConstraints:
        - maxSkew: 1
          topologyKey: topology.kubernetes.io/zone
          whenUnsatisfiable: DoNotSchedule
```

## Anty-wzorce

1. **No resource limits**: pods can consume entire node — always set requests and limits
2. **Using :latest tag**: non-deterministic deployments — always use specific image tags
3. **No health checks**: K8s can't detect unhealthy pods — add liveness and readiness probes
4. **Default service account**: overly permissive — create dedicated service accounts
5. **No network policies**: all pods can talk to all pods — implement default-deny
6. **Secrets in ConfigMaps**: use Secrets (or external secret managers) for sensitive data
7. **Single replica**: no high availability — minimum 2 replicas for production
8. **No PDB (PodDisruptionBudget)**: node drain can kill all pods — set minAvailable
