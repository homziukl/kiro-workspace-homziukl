---
name: "Service Mesh Patterns"
version: "1.0.0"
description: "Istio, Linkerd, mTLS, traffic management, circuit breaking, observability in service mesh"
tags:
  - service-mesh
  - istio
  - linkerd
  - mtls
  - traffic-management
  - sidecar
  - envoy
---

# Service Mesh Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Implementacja service mesh dla mikroserwisów (Istio, Linkerd)
- Konfiguracja mTLS (mutual TLS) między serwisami
- Traffic management: canary deployments, traffic splitting, mirroring
- Circuit breaking, retry policies, timeouts na poziomie mesh
- Observability: distributed tracing, metrics, access logs via mesh
- Zero-trust networking w Kubernetes
- Pliki `**/mesh/**` aktywują ten skill

## Instrukcje

### Service Mesh Architecture
```
┌─────────────────────────────────────────────┐
│                Control Plane                 │
│  (Istiod / Linkerd Control Plane)           │
│  - Certificate Authority (mTLS)             │
│  - Configuration (routing rules)            │
│  - Service Discovery                        │
└──────────────────┬──────────────────────────┘
                   │ pushes config
    ┌──────────────┼──────────────┐
    ▼              ▼              ▼
┌────────┐   ┌────────┐   ┌────────┐
│ Pod A  │   │ Pod B  │   │ Pod C  │
│┌──────┐│   │┌──────┐│   │┌──────┐│
││Sidecar││◄─►││Sidecar││◄─►││Sidecar││  ← Data Plane
││(Envoy)││   ││(Envoy)││   ││(Envoy)││    (all traffic flows
│├──────┤│   │├──────┤│   │├──────┤│     through sidecars)
││ App  ││   ││ App  ││   ││ App  ││
│└──────┘│   │└──────┘│   │└──────┘│
└────────┘   └────────┘   └────────┘
```

### Istio — Installation & Configuration
```bash
# Install Istio with default profile
istioctl install --set profile=default -y

# Enable sidecar injection for namespace
kubectl label namespace default istio-injection=enabled

# Verify installation
istioctl verify-install
istioctl analyze
```

### mTLS (Mutual TLS)
```yaml
# PeerAuthentication — enforce mTLS for entire mesh
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: default
  namespace: istio-system  # mesh-wide
spec:
  mtls:
    mode: STRICT  # STRICT = only mTLS, PERMISSIVE = both, DISABLE = off

---
# Per-namespace override (e.g., allow plaintext for legacy service)
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: legacy-exception
  namespace: legacy-ns
spec:
  mtls:
    mode: PERMISSIVE
```

mTLS modes:
- **STRICT**: all traffic must be mTLS — zero-trust, recommended for production
- **PERMISSIVE**: accept both mTLS and plaintext — use during migration
- **DISABLE**: no mTLS — only for debugging

### Traffic Management
```yaml
# VirtualService — canary deployment (90/10 split)
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: orders-service
spec:
  hosts: [orders-service]
  http:
    - route:
        - destination:
            host: orders-service
            subset: stable
          weight: 90
        - destination:
            host: orders-service
            subset: canary
          weight: 10

---
# DestinationRule — define subsets
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: orders-service
spec:
  host: orders-service
  subsets:
    - name: stable
      labels:
        version: v1
    - name: canary
      labels:
        version: v2
  trafficPolicy:
    connectionPool:
      tcp:
        maxConnections: 100
      http:
        h2UpgradePolicy: DEFAULT
        http1MaxPendingRequests: 100
        http2MaxRequests: 1000
```

### Traffic Mirroring (Shadow Traffic)
```yaml
# Mirror production traffic to new version for testing
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: orders-service
spec:
  hosts: [orders-service]
  http:
    - route:
        - destination:
            host: orders-service
            subset: stable
      mirror:
        host: orders-service
        subset: canary
      mirrorPercentage:
        value: 100.0  # mirror 100% of traffic
```

### Circuit Breaking & Resilience
```yaml
# DestinationRule with circuit breaking
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: payments-service
spec:
  host: payments-service
  trafficPolicy:
    connectionPool:
      tcp:
        maxConnections: 50
      http:
        http1MaxPendingRequests: 100
        http2MaxRequests: 500
        maxRequestsPerConnection: 10
    outlierDetection:
      consecutive5xxErrors: 5        # trip after 5 consecutive 5xx
      interval: 10s                   # check every 10s
      baseEjectionTime: 30s          # eject for 30s
      maxEjectionPercent: 50         # max 50% of hosts ejected

---
# VirtualService with retries and timeouts
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: payments-service
spec:
  hosts: [payments-service]
  http:
    - timeout: 5s
      retries:
        attempts: 3
        perTryTimeout: 2s
        retryOn: gateway-error,connect-failure,refused-stream
      route:
        - destination:
            host: payments-service
```

### Authorization Policies
```yaml
# Allow only specific services to call payments
apiVersion: security.istio.io/v1beta1
kind: AuthorizationPolicy
metadata:
  name: payments-policy
  namespace: default
spec:
  selector:
    matchLabels:
      app: payments-service
  rules:
    - from:
        - source:
            principals: ["cluster.local/ns/default/sa/orders-service"]
      to:
        - operation:
            methods: ["POST"]
            paths: ["/api/v1/charge"]
```

### Linkerd — Lightweight Alternative
```bash
# Install Linkerd
linkerd install --crds | kubectl apply -f -
linkerd install | kubectl apply -f -

# Inject sidecar into deployment
kubectl get deploy orders -o yaml | linkerd inject - | kubectl apply -f -

# Dashboard
linkerd viz install | kubectl apply -f -
linkerd viz dashboard
```

Linkerd vs Istio:
| Feature | Istio | Linkerd |
|---------|-------|---------|
| Proxy | Envoy (C++) | linkerd2-proxy (Rust) |
| Resource usage | Higher | Lower (~10MB per proxy) |
| Features | Full-featured | Focused (mTLS, observability, retries) |
| Complexity | High | Low |
| Best for | Enterprise, complex routing | Simplicity, performance |

### Observability via Mesh
```yaml
# Istio telemetry — custom metrics
apiVersion: telemetry.istio.io/v1alpha1
kind: Telemetry
metadata:
  name: mesh-default
  namespace: istio-system
spec:
  tracing:
    - providers:
        - name: jaeger
      randomSamplingPercentage: 10  # sample 10% of traces
  metrics:
    - providers:
        - name: prometheus
```

Mesh provides automatically:
- **Metrics**: request rate, error rate, latency (RED) per service pair
- **Traces**: distributed tracing with span propagation (requires header forwarding)
- **Access logs**: structured logs for every request through the mesh

## Przykłady

### Example: Progressive delivery with Istio
```
Step 1: Deploy v2 with 0% traffic
Step 2: Mirror 100% traffic to v2 (shadow testing)
Step 3: Route 5% traffic to v2 (canary)
Step 4: Monitor error rate — if OK, increase to 25%, 50%, 100%
Step 5: Remove v1
```

### Example: Zero-trust mesh
```
1. Enable STRICT mTLS mesh-wide
2. Deny all traffic by default (AuthorizationPolicy DENY)
3. Explicitly allow service-to-service communication
4. Use RequestAuthentication for external JWT validation
5. Monitor with Kiali service graph
```

## Anty-wzorce

1. **Mesh for 2-3 services**: overhead not justified — use simple HTTP + retries instead
2. **PERMISSIVE mTLS in production**: plaintext traffic defeats the purpose — use STRICT
3. **No resource limits on sidecars**: Envoy can consume significant CPU/memory — set limits
4. **Ignoring sidecar startup ordering**: app starts before sidecar is ready — use holdApplicationUntilProxyStarts
5. **Too aggressive circuit breaking**: ejecting hosts too quickly causes cascading failures — tune thresholds
6. **No header propagation**: distributed tracing breaks without forwarding trace headers (x-request-id, traceparent)
7. **Mesh-wide retry storms**: retries at every hop multiply load exponentially — set retries only at edge
8. **Skipping canary validation**: traffic splitting without monitoring is blind deployment — always check metrics
