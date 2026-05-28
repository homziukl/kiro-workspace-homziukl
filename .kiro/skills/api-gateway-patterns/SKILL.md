---
name: "API Gateway Patterns"
version: "1.0.0"
description: "Kong, AWS API Gateway, Traefik, rate limiting, auth at gateway, request/response transformation"
tags:
  - api-gateway
  - kong
  - traefik
  - rate-limiting
  - authentication
  - reverse-proxy
  - load-balancing
---

# API Gateway Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie API gateway jako single entry point dla mikroserwisów
- Konfiguracja rate limiting, throttling, quota management
- Implementacja auth na poziomie gateway (JWT validation, API keys, OAuth)
- Request/response transformation (header injection, body mapping)
- Wybór gateway: Kong vs AWS API Gateway vs Traefik vs Envoy vs NGINX
- Pliki `**/gateway/**` aktywują ten skill

## Instrukcje

### API Gateway Responsibilities
```
Client → API Gateway → Microservices
              │
              ├── Authentication & Authorization
              ├── Rate Limiting & Throttling
              ├── Request/Response Transformation
              ├── Load Balancing
              ├── Circuit Breaking
              ├── Caching
              ├── Logging & Monitoring
              ├── SSL Termination
              └── API Versioning
```

### Kong Gateway
```yaml
# kong.yml — declarative configuration
_format_version: "3.0"

services:
  - name: users-service
    url: http://users-svc:3000
    routes:
      - name: users-route
        paths: ["/api/v1/users"]
        methods: ["GET", "POST", "PUT", "DELETE"]
        strip_path: true

  - name: orders-service
    url: http://orders-svc:3000
    routes:
      - name: orders-route
        paths: ["/api/v1/orders"]
        strip_path: true

plugins:
  # Global rate limiting
  - name: rate-limiting
    config:
      minute: 100
      hour: 5000
      policy: redis
      redis_host: redis

  # JWT authentication
  - name: jwt
    config:
      claims_to_verify: ["exp"]
      header_names: ["Authorization"]

  # Request transformer
  - name: request-transformer
    service: users-service
    config:
      add:
        headers: ["X-Request-ID:$(uuid)"]

  # Response rate limiting headers
  - name: response-ratelimiting
    config:
      header_name: X-RateLimit-Remaining
```

Kong plugin categories:
- **Authentication**: JWT, OAuth2, API Key, LDAP, mTLS
- **Traffic control**: rate-limiting, request-size-limiting, proxy-cache
- **Transformation**: request-transformer, response-transformer, correlation-id
- **Observability**: prometheus, datadog, opentelemetry
- **Security**: bot-detection, ip-restriction, cors

### AWS API Gateway
```yaml
# SAM template — REST API
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31

Resources:
  MyApi:
    Type: AWS::Serverless::Api
    Properties:
      StageName: prod
      Auth:
        DefaultAuthorizer: MyCognitoAuthorizer
        Authorizers:
          MyCognitoAuthorizer:
            UserPoolArn: !GetAtt UserPool.Arn
      Cors:
        AllowMethods: "'GET,POST,PUT,DELETE'"
        AllowHeaders: "'Content-Type,Authorization'"
        AllowOrigin: "'https://myapp.com'"
      MethodSettings:
        - HttpMethod: '*'
          ResourcePath: '/*'
          ThrottlingBurstLimit: 100
          ThrottlingRateLimit: 50

  UsersFunction:
    Type: AWS::Serverless::Function
    Properties:
      Handler: users.handler
      Runtime: nodejs20.x
      Events:
        GetUsers:
          Type: Api
          Properties:
            RestApiId: !Ref MyApi
            Path: /users
            Method: GET
```

AWS API Gateway types:
| Type | Use Case | Protocol | Cost Model |
|------|----------|----------|------------|
| REST API | Full-featured, caching, WAF | REST | Per request + cache |
| HTTP API | Simple proxy, low latency | REST | Per request (cheaper) |
| WebSocket API | Real-time, bidirectional | WebSocket | Per message + connection |

### Traefik
```yaml
# docker-compose.yml with Traefik
services:
  traefik:
    image: traefik:v3.0
    command:
      - "--api.insecure=true"
      - "--providers.docker=true"
      - "--entrypoints.web.address=:80"
      - "--entrypoints.websecure.address=:443"
      - "--certificatesresolvers.letsencrypt.acme.email=admin@example.com"
      - "--certificatesresolvers.letsencrypt.acme.storage=/letsencrypt/acme.json"
      - "--certificatesresolvers.letsencrypt.acme.httpchallenge.entrypoint=web"
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - letsencrypt:/letsencrypt

  users-api:
    image: users-api:latest
    labels:
      - "traefik.http.routers.users.rule=Host(`api.example.com`) && PathPrefix(`/users`)"
      - "traefik.http.routers.users.tls.certresolver=letsencrypt"
      - "traefik.http.services.users.loadbalancer.server.port=3000"
      # Rate limiting middleware
      - "traefik.http.middlewares.users-ratelimit.ratelimit.average=100"
      - "traefik.http.middlewares.users-ratelimit.ratelimit.burst=50"
      - "traefik.http.routers.users.middlewares=users-ratelimit"
```

### Rate Limiting Strategies
```
1. Fixed Window:    [----100 req----][----100 req----]
                    |    1 minute   ||    1 minute   |
   Problem: burst at window boundary (200 req in 1 second)

2. Sliding Window:  [----100 req----|----100 req----]
                         ← 1 minute →
   Better: smooth distribution, no boundary burst

3. Token Bucket:    Bucket capacity: 100 tokens
                    Refill rate: 10 tokens/second
                    Allows burst up to capacity, then steady rate

4. Leaky Bucket:    Queue capacity: 100 requests
                    Drain rate: 10 req/second
                    Smooths traffic, drops excess
```

### Auth at Gateway
```
Client → Gateway (JWT validation) → Service (trusts gateway)
              │
              ├── Validate JWT signature (public key / JWKS)
              ├── Check expiration (exp claim)
              ├── Verify audience (aud claim)
              ├── Extract claims → forward as headers
              │     X-User-ID: 123
              │     X-User-Role: admin
              │     X-Tenant-ID: acme
              └── Reject invalid tokens (401)
```

⚠️ Services behind gateway should still validate authorization (role/permission checks) — gateway handles authentication only.

### Request/Response Transformation
```yaml
# Kong request-transformer example
plugins:
  - name: request-transformer
    config:
      add:
        headers:
          - "X-Request-ID:$(uuid)"
          - "X-Forwarded-Service:users"
        querystring:
          - "version:v2"
      remove:
        headers:
          - "X-Internal-Debug"
      rename:
        headers:
          - "X-Custom-Auth:Authorization"
```

### Gateway Selection Guide
| Feature | Kong | AWS API GW | Traefik | Envoy |
|---------|------|-----------|---------|-------|
| Deployment | Self-hosted / Cloud | Managed | Self-hosted | Self-hosted |
| Config | Declarative YAML | CloudFormation | Docker labels | xDS API |
| Plugins | 100+ (Lua) | Limited | Middlewares | Filters (C++/Wasm) |
| Best for | Feature-rich API mgmt | AWS serverless | Docker/K8s routing | Service mesh data plane |
| Learning curve | Medium | Low | Low | High |

## Przykłady

### Example: Multi-service gateway
```
Internet → Kong Gateway (api.example.com)
               ├── /api/v1/users    → users-service:3000
               ├── /api/v1/orders   → orders-service:3000
               ├── /api/v1/payments → payments-service:3000
               └── /ws              → websocket-service:8080

Plugins applied:
  Global: rate-limiting, cors, prometheus, bot-detection
  /payments: extra JWT validation + IP restriction
  /ws: no rate-limiting (WebSocket)
```

## Anty-wzorce

1. **Business logic in gateway**: gateway should route and protect, not process — keep it thin
2. **No rate limiting**: one client can overwhelm all services — always set limits
3. **Gateway as single point of failure**: no HA/redundancy — deploy multiple instances behind LB
4. **Auth only at gateway**: services trust blindly — services should still check authorization
5. **No circuit breaking**: slow backend cascades to all clients — configure timeouts and circuit breakers
6. **Hardcoded service URLs**: use service discovery (DNS, Consul) — not static IPs
7. **No API versioning strategy**: breaking changes affect all clients — version via path or header
8. **Logging sensitive data**: gateway sees all traffic — mask PII, tokens, passwords in logs
