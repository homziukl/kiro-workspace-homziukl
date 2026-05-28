---
name: "Docker Patterns"
version: "1.0.0"
description: "Multi-stage builds, security hardening, compose orchestration, health checks, layer caching"
tags:
  - docker
  - containers
  - dockerfile
  - compose
  - security
---

# Docker Patterns

## Kiedy używać
Przy pracy z kontenerami Docker. Aktywuj ten skill gdy:
- Piszesz lub optymalizujesz Dockerfile
- Konfigurujesz docker-compose dla development/production
- Hardenujesz obraz pod kątem bezpieczeństwa
- Optymalizujesz rozmiar obrazu i czas budowania
- Konfigurujesz health checks i resource limits

## Instrukcje
1. **Multi-stage builds**: oddziel build stage od runtime — mniejszy obraz, mniej podatności
2. **Base image**: używaj slim/alpine wariantów, pinuj wersje (`node:20-alpine`, nie `node:latest`)
3. **Layer caching**: kopiuj package.json PRZED kodem źródłowym (cache dependencies)
4. **Non-root user**: `USER node` lub `USER 1000` — NIGDY nie uruchamiaj jako root
5. **Health checks**: `HEALTHCHECK CMD curl -f http://localhost:3000/health || exit 1`
6. **.dockerignore**: wykluczaj node_modules, .git, .env, testy, dokumentację
7. **Resource limits**: `mem_limit`, `cpus` w compose, `--memory` w docker run
8. **Compose**: `depends_on` z `condition: service_healthy`, named volumes, networks
9. **Security scanning**: `docker scout cves` lub Trivy na obrazach
10. **Labels**: `LABEL maintainer`, `version`, `description` dla metadata

## Przykłady

```dockerfile
# Multi-stage build — Node.js
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build

FROM node:20-alpine AS runtime
WORKDIR /app
RUN addgroup -g 1001 appgroup && adduser -u 1001 -G appgroup -s /bin/sh -D appuser
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
USER appuser
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s CMD wget -qO- http://localhost:3000/health || exit 1
CMD ["node", "dist/main.js"]
```

```yaml
# docker-compose.yml
services:
  app:
    build: .
    ports:
      - "3000:3000"
    environment:
      - DATABASE_URL=postgres://user:pass@db:5432/mydb
    depends_on:
      db:
        condition: service_healthy
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: '0.5'

  db:
    image: postgres:16-alpine
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user"]
      interval: 10s
      timeout: 5s
      retries: 3

volumes:
  pgdata:
```

## Anty-wzorce
- Uruchamianie kontenerów jako root
- Używanie `latest` tag zamiast pinowanej wersji
- Kopiowanie całego kontekstu przed instalacją dependencies (psuje cache)
- Brak .dockerignore (kopiowanie node_modules, .git do obrazu)
- Brak health checks (orchestrator nie wie czy serwis działa)
- Secrets w ENV lub ARG w Dockerfile (widoczne w `docker history`)
- Jeden duży RUN z wieloma komendami bez cleanup (`apt-get clean`)
- Brak multi-stage build (obraz z kompilatorem i dev dependencies w produkcji)
