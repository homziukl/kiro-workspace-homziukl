---
name: "Project Guidelines Example"
version: "1.0.0"
description: "Template for creating project-specific skills with custom conventions"
tags:
  - template
  - guidelines
  - project
  - conventions
  - onboarding
---

# Project Guidelines Example

## Kiedy używać
Jako szablon do tworzenia project-specific skills. Aktywuj gdy:
- Tworzysz nowy skill specyficzny dla projektu
- Definiujesz konwencje kodowania dla zespołu
- Dokumentujesz tech stack i deployment procedures
- Onboardujesz nowego członka zespołu
- Standaryzujesz workflow w projekcie

## Instrukcje

### Jak stworzyć project-specific skill

1. **Skopiuj ten szablon** do `.kiro/skills/my-project/SKILL.md`
2. **Dostosuj frontmatter**: zmień name, description, tags
3. **Wypełnij sekcje** poniżej swoimi konwencjami
4. **Usuń przykłady** i zastąp własnymi

### Sekcje do wypełnienia

#### Tech Stack
Opisz stack technologiczny projektu:
- Frontend: framework, state management, styling
- Backend: język, framework, ORM, baza danych
- Infrastructure: hosting, CI/CD, monitoring
- Narzędzia: linter, formatter, test runner

#### Konwencje kodowania
Opisz specyficzne dla projektu konwencje:
- Struktura folderów i nazewnictwo plików
- Wzorce komponentów (jeśli frontend)
- Wzorce API (jeśli backend)
- Obsługa błędów i logowanie

#### Deployment
Opisz proces deployment:
- Środowiska (dev, staging, prod)
- Pipeline CI/CD
- Zmienne środowiskowe
- Rollback procedure

#### Testing
Opisz strategię testowania:
- Unit tests: framework, konwencje, coverage target
- Integration tests: setup, fixtures
- E2E tests: narzędzie, scenariusze krytyczne

## Przykłady

```markdown
# Przykład: E-commerce Project Guidelines

---
name: "E-Commerce Guidelines"
version: "1.0.0"
description: "Konwencje i procedury dla projektu e-commerce"
tags:
  - e-commerce
  - next.js
  - prisma
---

## Tech Stack
- Frontend: Next.js 14 (App Router), Tailwind CSS, Zustand
- Backend: Next.js API Routes + tRPC
- Database: PostgreSQL + Prisma ORM
- Auth: NextAuth.js z Google/GitHub providers
- Hosting: Vercel (frontend), Supabase (database)
- CI/CD: GitHub Actions

## Konwencje
- Komponenty: `src/components/{feature}/{ComponentName}.tsx`
- API: `src/app/api/{resource}/route.ts`
- Prisma models: `prisma/schema.prisma` (jeden plik)
- Env vars: `.env.local` (dev), Vercel dashboard (prod)

## Deployment
1. Push to `main` → auto-deploy to production (Vercel)
2. Push to `develop` → auto-deploy to preview
3. PR → preview deployment + automated tests
4. Rollback: Vercel dashboard → Deployments → Promote previous

## Testing
- Unit: Vitest + React Testing Library
- E2E: Playwright (checkout flow, auth flow)
- Coverage target: 80% na business logic
```

```markdown
# Przykład: Microservices Project Guidelines

---
name: "Microservices Guidelines"
version: "1.0.0"
description: "Konwencje dla architektury mikroserwisowej"
tags:
  - microservices
  - golang
  - kubernetes
---

## Tech Stack
- Services: Go 1.22, Chi router, sqlx
- Message broker: NATS JetStream
- Database: PostgreSQL (per service), Redis (cache)
- Infrastructure: Kubernetes (EKS), Terraform, ArgoCD
- Monitoring: Prometheus + Grafana, Jaeger (tracing)

## Konwencje
- Każdy serwis: `services/{name}/` z własnym go.mod
- Shared libs: `pkg/` (auth, logging, middleware)
- Proto files: `proto/{service}.proto`
- Migrations: `services/{name}/migrations/`

## Deployment
1. PR merge → GitHub Actions → build Docker image → push to ECR
2. ArgoCD detects new image → rolling update in K8s
3. Health checks: /healthz (liveness), /readyz (readiness)
4. Rollback: `kubectl rollout undo deployment/{name}`
```

## Anty-wzorce
- Zbyt ogólne guidelines — "pisz czysty kod" nie pomaga. Podaj konkretne przykłady
- Brak aktualizacji — guidelines muszą ewoluować z projektem
- Zbyt restrykcyjne — guidelines to wskazówki, nie prawo. Dopuszczaj wyjątki z uzasadnieniem
- Duplikacja z globalnymi steering files — project skill uzupełnia, nie powtarza globalne reguły
- Brak przykładów — abstrakcyjne reguły bez kodu są trudne do zastosowania
