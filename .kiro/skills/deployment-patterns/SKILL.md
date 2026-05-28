---
name: "Deployment Patterns"
version: "1.0.0"
description: "Blue-green deployment, canary releases, rolling updates, rollback, health checks, monitoring"
tags:
  - deployment
  - ci-cd
  - blue-green
  - canary
  - rollback
---

# Deployment Patterns

## Kiedy używać
Przy planowaniu i implementacji strategii deploymentu. Aktywuj ten skill gdy:
- Konfigurujesz pipeline CI/CD
- Wybierasz strategię deploymentu (blue-green, canary, rolling)
- Implementujesz health checks i monitoring
- Planujesz procedury rollback
- Konfigurujesz zero-downtime deployment

## Instrukcje
1. **Blue-green**: dwa identyczne środowiska, przełączanie ruchu po weryfikacji nowego
2. **Canary**: stopniowe kierowanie ruchu (1% → 10% → 50% → 100%), monitoring na każdym etapie
3. **Rolling update**: stopniowa wymiana instancji, `maxUnavailable: 1`, `maxSurge: 1`
4. **Health checks**: liveness (czy proces żyje), readiness (czy może obsługiwać ruch), startup (czy się uruchomił)
5. **Rollback**: automatyczny rollback gdy health check fails, zachowaj N poprzednich wersji
6. **Monitoring**: metryki (latency, error rate, throughput), alerty na anomalie, dashboardy
7. **Feature flags**: oddziel deployment od release, włączaj/wyłączaj funkcje bez redeployu
8. **Database migrations**: uruchamiaj PRZED deploymentem nowego kodu, backward-compatible
9. **Secrets management**: env variables, secrets manager (AWS/Vault), rotacja kluczy
10. **Smoke tests**: automatyczne testy po deployu (health, critical paths, API responses)

## Przykłady

```yaml
# Kubernetes rolling update
apiVersion: apps/v1
kind: Deployment
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
      maxSurge: 1
  template:
    spec:
      containers:
        - name: app
          image: myapp:v2.1.0
          livenessProbe:
            httpGet:
              path: /health
              port: 3000
            initialDelaySeconds: 10
            periodSeconds: 15
          readinessProbe:
            httpGet:
              path: /ready
              port: 3000
            initialDelaySeconds: 5
            periodSeconds: 10
```

```yaml
# GitHub Actions deployment pipeline
name: Deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci && npm test
      - run: npm run build
      - name: Deploy to staging
        run: ./deploy.sh staging
      - name: Smoke tests
        run: npm run test:smoke -- --url=$STAGING_URL
      - name: Deploy to production
        run: ./deploy.sh production
      - name: Post-deploy verification
        run: npm run test:smoke -- --url=$PROD_URL
```

## Anty-wzorce
- Deploy bezpośrednio na produkcję bez staging
- Brak health checks (nie wiesz czy nowa wersja działa)
- Brak procedury rollback (gdy coś pójdzie nie tak)
- Migracje bazy danych niekompatybilne wstecz (blokują rollback)
- Deploy w piątek po południu (brak zespołu do reakcji na problemy)
- Brak smoke tests po deployu (zakładanie że "pewnie działa")
- Ręczny deployment zamiast zautomatyzowanego pipeline
- Feature flags nigdy nie usuwane (tech debt)
