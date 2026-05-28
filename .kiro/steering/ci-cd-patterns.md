---
inclusion: auto
description: "GitHub Actions, pipeline design, deployment strategies, secrets"
globs:
  - "**/.github/workflows/**"
  - "**/Jenkinsfile"
  - "**/.gitlab-ci.yml"
---

# CI/CD Patterns — Continuous Integration & Deployment

## GitHub Actions Workflow
```yaml
name: CI
on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
      - run: npm ci
      - run: npm run lint

  test:
    runs-on: ubuntu-latest
    needs: lint
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
      - run: npm ci
      - run: npm test -- --coverage
      - uses: codecov/codecov-action@v4

  build:
    runs-on: ubuntu-latest
    needs: test
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npm run build
```

## Pipeline Design
- Kolejność: lint → test → build → deploy
- Każdy krok musi przejść aby następny się uruchomił
- Cache dependencies: `actions/cache` dla node_modules, pip cache
- Matrix builds: testuj na wielu wersjach Node/Python/Go

## Deployment Strategies
- Blue-Green: dwa identyczne środowiska, przełączanie ruchu
- Canary: stopniowe kierowanie ruchu (1% → 10% → 50% → 100%)
- Rolling: aktualizacja instancji po kolei
- Feature flags: deploy kodu bez aktywacji funkcji

## Secrets Management
- GitHub Secrets dla credentials
- Environment-specific secrets (staging vs production)
- Nigdy nie loguj secrets w CI output
- Rotuj secrets regularnie
