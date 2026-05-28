---
inclusion: auto
description: "Multi-stage builds, security hardening, compose, health checks"
globs:
  - "**/Dockerfile*"
  - "**/docker-compose*.yml"
  - "**/.dockerignore"
---

# Docker Patterns — konteneryzacja

## Multi-Stage Builds
```dockerfile
# Stage 1: Build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production
COPY . .
RUN npm run build

# Stage 2: Production
FROM node:20-alpine AS production
WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
USER node
EXPOSE 3000
CMD ["node", "dist/main.js"]
```

## Security Hardening
- Nie uruchamiaj jako root — `USER node` lub `USER appuser`
- Używaj Alpine images — mniejsze, mniej podatności
- Skanuj obrazy: `docker scout`, `trivy`, `snyk container`
- Nie kopiuj `.env`, `.git`, `node_modules` — użyj `.dockerignore`
- Pinuj wersje bazowych obrazów: `node:20.11-alpine` nie `node:latest`

## Docker Compose Patterns
- `depends_on` z `condition: service_healthy` — czekaj na gotowość
- Health checks: `healthcheck: test: ["CMD", "curl", "-f", "http://localhost:3000/health"]`
- Named volumes dla persystencji danych
- Networks: izoluj serwisy w osobnych sieciach
- `.env` file dla zmiennych środowiskowych

## Layer Optimization
- Kopiuj `package*.json` PRZED kodem źródłowym — cache dependencies
- Grupuj RUN commands: `RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*`
- `.dockerignore`: node_modules, .git, .env, dist, coverage, *.md

## Resource Limits
- `deploy.resources.limits` w compose: CPU i memory limits
- `--memory` i `--cpus` w docker run
- Monitoring: `docker stats` dla real-time usage
