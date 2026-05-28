# G-BOSS MVP — Design Document

> **Źródło wymagań:** `.kiro/specs/g-boss-mvp/requirements.md` (6568 linii, 10 sesji projektowych + 26 sekcji PART).
> **Zakres tego dokumentu:** pełen design MVP V1.0 (20 tygodni) z jasno oznaczonymi feature'ami odłożonymi do V1.1 / V2.0 / V3.0.
> **Język:** polski (dokumentacja), angielski (kod, SQL, nazwy API, nazewnictwo domenowe).
> **Cel:** dokument ma być **implementowalny** — zawiera konkretne schematy, kontrakty API, maszyny stanów i algorytmy.

> **⚠️ UWAGA — STATUS INTEGRACJI (updated 2026-04-29):**
> Ten dokument powstawał z założeniem **OpenAI GPT-4o + Pinecone + AWS ElastiCache + AWS SES**.
> Po sesji konfiguracyjnej 2026-04-29 część tych wyborów została zmieniona — patrz:
>
> - **ADR-024** — OpenAI GPT-4o chat → **Groq Llama 3.3 70B (primary) + Together.ai Llama 4 Scout (secondary)**. OpenAI retained tylko do embeddings.
> - **ADR-025** — Pinecone → **Supabase pgvector** dla MVP (Pinecone wraca w V2.0 przy >10M chunks).
> - **ADR-026** — Dev na sieci korporacyjnej Amazon (port 443 only) → **wszystkie bazy dostępne przez HTTPS w dev**: Neo4j Query API, Upstash Redis REST, Resend HTTPS. Prod cloud-to-cloud nadal używa natywnych protokołów (Bolt, RESP).
>
> **Jedyne źródło prawdy statusu integracji:** `tasks.md` sekcja "🟢 P1 INFRASTRUCTURE STATUS" na górze pliku. Jeśli poniższy tekst design.md mówi coś sprzecznego — `tasks.md` status block + ADR-024/025/026 wygrywają.

---

## 0. Executive Summary

G-BOSS to zweryfikowana platforma B2B oparta na trzech filarach: **People-First** (osoba, nie firma, jest węzłem sieci), **Zero-Ghost** (każde konto płatne i zweryfikowane tożsamościowo) oraz **Deep Chain** (graf relacji do 5 poziomów z prowizyjnym pośrednictwem). MVP V1.0 dostarcza 20-tygodniowy cykl implementacji w 5 fazach, z celem 2 000 zarejestrowanych użytkowników i 500 płacących subskrybentów w ciągu 6 miesięcy od startu (per REQ Sesja 10 §2).

**Główne decyzje architektoniczne:**

1. **Modular monolith** w backendzie (NestJS) zamiast microservices — ryzyko operacyjne zbyt wysokie na MVP, a granice modułów już teraz są DDD-ready do późniejszego rozbicia.
2. **Managed services first** — Supabase (Postgres + Auth + Realtime + Storage), Neo4j Aura, Pinecone, Vercel. Brak własnych klastrów k8s na MVP (per REQ Sesja 9 §1).
3. **Python FastAPI** jako osobny serwis AI (Lambda-hosted) — izolacja kosztów, dependencies i cyklu deploy.
4. **Event-driven fabric** — Supabase Realtime (MVP) → AWS EventBridge (V1.1) — domain events jako **źródło prawdy dla projekcji** (Neo4j, Pinecone, Redis).
5. **People-First jako inwariant architektoniczny** — każda encja grafowa i każdy Trust Score jest powiązany z `users.id` (nigdy z `companies.id`). Firmy istnieją jako dane referencyjne (per REQ Sesja 1 §4).

---

## 1. Architektura Wysokopoziomowa

### 1.1. Kontekst systemu (C4 Level 1)

```
                 ┌──────────────────────────────────────────┐
                 │             UŻYTKOWNICY G-BOSS            │
                 │  (Trial / Member / Partner / VIP / Elite) │
                 └──────────────────────────────────────────┘
                                     │ HTTPS
                                     ▼
  ┌────────────────────────────────────────────────────────────────┐
  │                  CLOUDFLARE (WAF + CDN + DDoS)                 │
  └────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
  ┌────────────────────────────────────────────────────────────────┐
  │                      VERCEL EDGE — fra1                        │
  │   Next.js 14 (App Router + Server Actions + API Routes)        │
  │   Middleware: auth, geo, rate-limit, feature-flags             │
  └────────────────────────────────────────────────────────────────┘
                  │                                    │
                  ▼                                    ▼
  ┌──────────────────────────────┐    ┌──────────────────────────────┐
  │  NESTJS API (Railway / AWS)  │    │  PYTHON AI (AWS Lambda)      │
  │  Modular monolith            │    │  FastAPI + LangChain         │
  │  - auth / users / billing    │    │  - Scout / Scribe / Matchmkr │
  │  - trust / network / chain   │    │  - Shadow (basic)            │
  │  - deal-rooms / notifications│    │  - Translator (basic)        │
  └──────────────────────────────┘    └──────────────────────────────┘
          │          │          │              │
          ▼          ▼          ▼              ▼
    ┌─────────┐ ┌────────┐ ┌──────────┐  ┌──────────┐
    │SUPABASE │ │ NEO4J  │ │   REDIS  │  │ PINECONE │
    │Postgres │ │ Aura   │ │ (cache + │  │ (vectors)│
    │+Auth+   │ │(graph) │ │ rate-lim)│  │          │
    │Realtime │ │        │ │          │  │          │
    │+Storage │ │        │ │          │  │          │
    └─────────┘ └────────┘ └──────────┘  └──────────┘

        Webhook/API integracje (async, idempotent):
   Stripe │ Onfido/Veriff │ OpenAI │ AWS SES │ Resend │ Sentry │ Datadog
```

### 1.2. Główne komponenty

| Komponent | Technologia | Odpowiedzialność | MVP/V1.1/V2.0 |
|-----------|-------------|-------------------|---------------|
| **Web Frontend** | Next.js 14 App Router + React 18 + TypeScript | UI, SSR, ISR, real-time subskrypcje | MVP |
| **API Monolith** | NestJS 10 + TypeScript | Domain logic, RLS-aware queries, orkiestracja | MVP |
| **AI Service** | Python 3.11 + FastAPI + LangChain | LLM calls, embeddings, prompt mgmt | MVP |
| **Postgres** | Supabase (Postgres 15) | Źródło prawdy, strong consistency | MVP |
| **Neo4j** | Aura Professional | Graf relacji, Deep Chain pathfinding | MVP |
| **Pinecone** ~~| Starter → Standard | Semantic search, embedding matching | MVP |~~ **→ pgvector (Supabase), per ADR-025 (MVP V1.0); Pinecone reconsidered at V2.0 when chunks >10M** | — | — | — |
| **Redis** | AWS ElastiCache | Cache, rate-limit, sesje, Trust Score cache | MVP |
| **Object Storage** | Supabase Storage (S3-kompatybilne) | Avatary, dokumenty Deal Room (≤50MB) | MVP |
| **Vault (E2EE)** | AWS S3 + KMS + Shamir's Secret Sharing | Elite Vault (zero-knowledge) | V1.1 |
| **Event Bus** | Supabase Realtime (pub/sub po NOTIFY) | Domain events, projekcje | MVP |
| **Event Bus Full** | AWS EventBridge + SQS | Cross-system, DLQ, replay | V1.1 |
| **Analytics Warehouse** | ClickHouse (Aiven) | Fact/dim model, industry benchmarks | V1.1 |
| **Feature Store** | Feast (on DynamoDB) | ML features dla V2 agentów | V2.0 |

### 1.3. Przepływ danych (skrócony)

```
User action (np. "accept connection")
  → Next.js Server Action (walidacja Zod)
  → NestJS API (ConnectionsController.accept)
    ├─ SQL: UPDATE connections SET status='accepted' (transakcja)
    ├─ Emit event: `connection.accepted` (do `domain_events` table + NOTIFY 'events')
    ├─ Return 200 do frontendu
  → [ASYNC WORKER — Supabase Realtime listener]
    ├─ Neo4j: MERGE (a)-[:CONNECTED_TO]->(b)
    ├─ Redis: INVALIDATE cache:network:{user_id}
    ├─ Trust Score job: enqueue recalc(both users)
    ├─ Notification: INSERT notifications + Realtime push
  → Frontend: optymistic update → Realtime reconciliation
```

Powyższy schemat jest świadomie **eventually consistent** między Postgres i Neo4j/Pinecone (akceptowalne opóźnienie 5-30s, per REQ Part X §X.3). Strong consistency zachowana dla **płatności, subskrypcji, stanu Deal Room i Trust Score** (wszystkie w Postgres).

---

## 2. Tech Stack Decisions

### 2.1. Frontend — Next.js 14

- **App Router** (nie Pages Router) — nowsze podejście, Server Components, streaming.
- **TypeScript strict mode** — `noImplicitAny`, `strictNullChecks`.
- **UI:** Tailwind CSS + shadcn/ui (radix primitives) — projekt B2B wymaga dopasowania wizualnego bez ciężkich frameworków UI.
- **State:** Zustand dla UI state + TanStack Query dla server state. Redux odrzucony (overkill dla MVP).
- **Forms:** React Hook Form + Zod (walidacja współdzielona z backendem przez `packages/shared-types`).
- **Real-time:** Supabase JS client (subscription do realtime channels).
- **Wizualizacje:** D3.js dla Deep Chain (per REQ Sesja 10 Week 5-6), Recharts dla dashboardów.
- **Auth:** Supabase Auth SDK + custom session w NestJS (JWT walidowany po obu stronach).
- **PWA:** `next-pwa` + service worker (MVP: PWA, V2: React Native).

### 2.2. Backend — NestJS 10

**Dlaczego modular monolith zamiast microservices dla MVP:**
- Mniejszy overhead operacyjny (1 deploy zamiast 10+).
- Transakcje cross-module w jednej bazie (krytyczne dla Deal Room Closure Saga).
- Zespół MVP: 2-4 inżynierów — microservices wymagają 10+ i zdecydowanie innej dojrzałości DevOps.
- Granice modułów DDD-ready: każdy moduł ma własny folder, DTO, serwisy, brak bezpośrednich referencji do innych modułów (komunikacja przez eventy).

**Struktura modułów:** patrz §3.1.

### 2.3. AI Service — Python + FastAPI + LangChain

**Dlaczego osobny serwis Python (nie TypeScript):**
- Ekosystem ML — LangChain, LangGraph, Pinecone SDK, Hypothesis są dojrzalsze w Pythonie.
- Izolacja kosztów — wywołania LLM mają własną telemetrię i limity niezależne od API monolitu.
- Dependency heaviness — `openai`, `langchain`, `tiktoken`, `numpy` — nie chcemy tego w bundlu NestJS.
- Hosting: AWS Lambda (cold-start akceptowalny dla endpointów "request AI summary"; hot path czasu rzeczywistego przez streaming).

**Komunikacja NestJS ↔ AI Service:** wewnętrzny REST + AWS SigV4 (IAM auth). W V1.1 → SQS + step functions dla długich tasków (batchowanie Matchmaker).

### 2.4. Databases

| Baza | Rola | Kluczowa decyzja |
|------|------|-------------------|
| **Postgres (Supabase)** | OLTP — wszystkie encje domenowe, RLS enforcement | `pgcrypto` dla hash, `pg_trgm` dla search (MVP), `pgvector` jako fallback dla Pinecone (V1.1) |
| **Neo4j Aura** | Graf relacji, shortest path | MVP: Community pattern per REQ. Node = PERSON, nigdy Company |
| **Pinecone** | Semantic search, matchmaking | `text-embedding-3-small` (1536 dim) dla profili, `text-embedding-3-large` (3072 dim) dla Deal Room content (V1.1) |
| **Redis (ElastiCache)** | Cache, rate-limit, sessions | TTL: Trust Score 5min, Deep Chain 5min, AI responses 24h, rate-limit sliding window |

### 2.5. Infrastructure

- **Hosting frontend:** Vercel Pro (region fra1, edge runtime dla middleware).
- **Hosting backend:** Railway (MVP) → AWS ECS Fargate (V1.1, gdy MRR > €50k).
- **Hosting AI:** AWS Lambda (Python 3.11) + SQS dla backpressure.
- **CDN + edge security:** Cloudflare (WAF, DDoS, Bot Management, rate limits).
- **Secrets:** AWS Secrets Manager (produkcja), `.env.local` (dev). Rotacja co 90 dni.
- **Monitoring:** Sentry (errors), Datadog (APM, logs, metrics). OpenTelemetry SDK w obu backendach.
- **CI/CD:** GitHub Actions — PR (lint/type/test/build) → merge main (deploy staging) → tag `v*` (deploy prod z manual approval).

### 2.6. External services (MVP)

| Service | Cel | Koszt MVP |
|---------|-----|-----------|
| Stripe | Subskrypcje, Cold Deal, G-BOSS Fee, Stripe Connect (payouty) | 2.9% + €0.30/tx |
| Onfido **lub** Veriff | ID Verification — **primary provider** (provider-agnostic przez adapter, §8.12) | ~$3/weryfikacja |
| Sumsub | ID Verification — **fallback provider** (kraje gdzie primary ma słabsze pokrycie) | ~$1-2/weryfikacja |
| **Groq** | **PRIMARY (dev + MVP launch):** `llama-3.3-70b-versatile` for Scout/Scribe/Translator/Matchmaker; `llama-3.1-8b-instant` for rate-limited fallback; `llama-guard-4-12b` for AI Guardian. Free tier: 14 400 req/day, 30 req/min, ~275 tok/s. | **$0/mo** (free tier covers dev + early MVP) |
| **Together.ai** | **SECONDARY (scale path, enable when MVP needs >14 400 req/day):** `Llama-4-Scout-17B-16E-Instruct` ($0.18/$0.59 per 1M in/out), `Llama-4-Maverick-17B-128E-Instruct` ($0.27/$0.85 per 1M). Use for long-context Shadow briefing, negotiation analysis. | ~$30-80/mo at MVP scale |
| **OpenAI (embeddings only)** | `text-embedding-3-small` (1536 dim) for Action-Memory RAG (per ADR-025). Chat is NOT routed through OpenAI on MVP — enforce via runtime check in `llm_client.py`. API key scope-restricted to `embeddings:read`. | ~$1-3/mo |
| OpenAI API (chat, optional) | Optional fallback slot (not active on MVP); `gpt-4o-mini` / `gpt-4o` when privacy-sensitive tenant opts in | $0/mo (disabled by default) |
| Anthropic Claude 3.5 Sonnet | Optional fallback (1% ruchu, privacy-sensitive) | $0/mo (disabled by default) |
| Resend **lub** AWS SES | Transactional email | $20-50/mo |
| Sentry Team | Error tracking | $26/mo |
| Datadog Pro | APM, logs, metrics | ~$150/mo |
| PostHog | Product analytics, feature flags | $0 (self-hosted) lub $250 (cloud) |

Razem: **~$450-620/mo infrastruktura MVP** (per REQ Sesja 9 §3, zaktualizowane po przejściu na Groq primary + Together.ai secondary; było ~$650-1000/mo przy OpenAI GPT-4o).

### 2.7. Target personas (MVP)

> **Source:** SESJA_10_A §3.1 — persony decydują o priorytetyzacji feature'ów (P0/P1/P2), UX copy tone i GTM segmentacji (§16.5). Każda persona mapuje się na dominujący **tier** oraz kluczowy **use case**, który w testach UX musi być wykonalny w pojedynczej sesji bez pomocy supportu.

| # | Persona | Rola / Tier dominujący | Primary goal | Key pain (pre-G-BOSS) | Dominant use case na MVP | PBT/AC focus |
|---|---------|------------------------|--------------|------------------------|---------------------------|--------------|
| **P1** | **Business Development Manager** (Tomasz, 35, Warsaw) | BDM w 50-os. software house / **Partner** | Pozyskać B2B leadów w DACH, warm intro do decision makerów | Cold outreach <1% response, LinkedIn spam, brak weryfikacji rozmówcy | **Chain Flow** z bounty €200-500, Deal Room INTRO → DISCOVERY → PROPOSAL | Journey 2 (§18.11), Property 10/11 (chain invariants) |
| **P2** | **Startup Founder** (Anna, 32, Kraków) | CEO/CTO Series-A AI startup / **VIP** | Znaleźć strategicznych partnerów dystrybucyjnych + inwestorów | Brak czasu na eventy, ryzyko ujawnienia IP przed vetting | Trust Score lookup, AI Matchmaker weekly digest, Deal Room z NDA + Shadow briefing | Journey 1 (§18.11), Property 3/4 (trust invariants), Property 12-15 (deal room) |
| **P3** | **Corporate Buyer** (Klaus, 48, Munich) | Head of Procurement w 5000-os. korporacji / **Elite** | Zweryfikowani suppliers w CEE, szybsze due diligence | Weryfikacja vendora = tygodnie, confidential talks przed RFP | Elite Vault (V1.1), Multi-Party Deal Rooms (§12.5), AI Path Optimization, Shadow supplier dossier | Journey 4 (§18.11), Property 13/16 (multi-party invariants), §12.5 |

**Persona → Tier mapping dla copy & pricing page** (per SESJA_03 §F + SESJA_10_A §3.1):

- Landing hero: rotująca ilustracja/quote po jednej na persona (3 warianty A/B test post-launch).
- Pricing page (§18.8.12) opisuje każdy tier w tonie tej persony (Partner = "Pro networker", VIP = "Founder", Elite = "Enterprise").
- Onboarding (§18.8.2 Step 3) pyta o rolę (pre-populated options: Business Development / Founder/CEO / Investor / Consultant / Procurement / Other) → selekcja wpływa na Quick Wins priorytyzację (§18.8.4), AI Scout prompt seeding, oraz matchmaker `target_segments_preferred` (§6.11).

**Non-personas (explicitly OUT):** Solopreneurs/freelancers (Member trial conversion wskaźnik <5%, nie prowadzą dużych deali), recruiters (risk of spam), affiliate marketers, MLM'ers — flag w `users.persona_segment` pozwala Trust Score engine dać immediate penalty przy detekcji.

### 2.8. MVP scope matrix — IN / OUT / V1.1+

> **Source:** SESJA_10_A §2.1-2.3 skorygowane pod **design-level scope** (MVP V1.0 jak go definiuje ten dokument — obszerniejszy niż minimalistyczna wizja z SESJA_10, bo absorbuje decyzje z sesji 1-9). Tabela jest jedynym źródłem prawdy dla scope questions podczas implementacji i przeglądów sprint (§16.1). Zmiana kolumny wymaga PR z akceptem PM + architekta.
>
> Legenda kolumn: **IN MVP** (buduje się teraz), **V1.1** (buduje się w pierwszych 3-4 mies. po launch), **V2.0+** (>12 mies. po launch lub explicite zdecydowane jako enterprise track).

| Domain | IN MVP V1.0 | V1.1 (Q2-Q3 post-launch) | V2.0+ |
|--------|-------------|---------------------------|-------|
| **Auth & Accounts** | Email/password, OAuth Google/LinkedIn/Microsoft, email verif, password reset, TOTP MFA, session management (§5.2.1) | WebAuthn/passkeys, SSO (SAML/OIDC) dla enterprise, SCIM provisioning | Zero-trust continuous verification, risk-based auth |
| **Identity Verification** | Onfido/Veriff/Sumsub multi-provider routing (§8.12), document + facial similarity, re-verify na critical events | Watchlist/PEP checks, enhanced due diligence dla Elite | In-house verification pipeline, biometric continuous |
| **User Profiles** | Multi-step wizard (§18.8.2), avatar, bio, categories, languages, video intro placeholder | Video intro mobile recorder, portfolio upload, public profile SEO metadata | Profile verification for specialized roles (CPA, Attorney) |
| **Subscriptions & Billing** | 5 tiers × 2 periods × 4 currencies, Stripe Checkout + Portal, Founding Members, pause/resume, upgrade/downgrade/cancel, invoices PL-law compliant, Network Builder Challenge (§7.6) | Annual billing w Stripe Invoicing (manual large customers), vouchers/promo codes advanced, affiliate program | Enterprise seat management, custom contracts, auto-renewal opt-out regulations |
| **Connections** | Send/accept/decline, block, mutual view, strength tracking, Neo4j edge events (§4.3) | Contact import (LinkedIn CSV, Google Contacts), bulk connect from seed events | Auto-suggestion w AI-assisted networking |
| **Search & Discovery** | Keyword + filters search, AI Scout basic, saved searches (§4.2 MIGRATION 012), Matchmaker weekly digest (§6.11) | Advanced search w boolean operators, Scout "deep research mode" (multi-turn), search alerts z natychmiastową notyfikacją | Predictive search (Oracle agent, Elite-only), AI-generated target lists |
| **Trust Score** | 5-category scoring (§7.1), badges Newcomer → Diamond, tier-based visibility (§7.1.4), adversarial anti-gaming (§7.1.1), confirmations + ratings | Custom Trust Score insights dashboard, Trust Score history graph, peer comparison | Industry-specific Trust Score breakdowns (healthcare compliance, financial services) |
| **Deep Chain** | Path finding (Neo4j shortestPath, §7.2), 2-5 levels by tier, multi-path suggestions Elite-only (§7.2.4), decline taxonomy (§7.4) | Chain Flow template library (reusable scripts), path auto-refresh, "warm graph" daily materialization | Predictive path scoring (Oracle), chain diplomacy training |
| **Chain Flow & Bounty** | Initiate, forward/vouch/decline, timeout hybrid model (§7.2.4), G-BOSS Fee 10% (§7.5), Stripe Connect payouts do intermediaries | Percent-based bounties (upgrade from fixed only), escrow option (bounty held until mutual confirm), partial payouts dla long chains | Smart-contract bounty (L2 blockchain option, Elite-only pilot) |
| **Deal Rooms** | 6 stages (INTRO → CLOSED), multi-party (§12.5), messaging, documents (1 GB Partner, 10 GB Elite, §7.3.1), NDA 3 templates (§4.8.2 seed 04), consensus, ratings (§18.8.11), close+rate flow | Deal Room templates (industry-specific sales playbook), pipeline dashboard z forecast, video conferencing native | AI Deal Room copilot (proposal drafter, clause analyzer), auto-redline NDA |
| **Elite Vault** | ❌ basic encrypted storage only | ✅ E2EE zero-knowledge with Shamir's Secret Sharing (3-of-5) | Quantum-safe crypto migration, hardware token integration |
| **Cold Deal Engine** | ❌ (V1.1 per ZZ.4; schema ready but feature flag off — migration 013 pre-created, endpoints return 501) | Send cold deal with fee, accept/decline, cooldown (§7.5), packs full activation | Auto-matched cold deal suggestions |
| **AI Agents** | Scout (basic), Scribe (basic), Translator (15 langs, §6.13), Shadow (PartnerProfile + BriefingKit, §6.14), Matchmaker weekly (§6.11), Negotiator Elite disclaimered (§6.15), AI Guardian (§6.12) | Scout multi-turn ("what would you recommend?"), Scribe action-item extraction, Negotiator multilingual, Shadow real-time briefing | Oracle (predictive analytics, Elite-only V2), AI autopilot mode, voice interface |
| **Notifications** | In-app (Realtime), email (Resend/SES), Notification Center (§18.8.14), per-type preferences (§18.8.15), quiet hours | Web Push, notification grouping/digests, notification snooze | Native mobile push, SMS fallback dla critical (security events), notification ML prioritization |
| **Legal & Compliance** | ToS, Privacy Policy, Cookie Policy, Acceptable Use, NDA templates (3), cookie banner (§8.10.1), GDPR data export, account deletion 30d grace, retention schedule (§8.11) | DPA generator (self-serve for enterprise), DPIA documentation, records of processing activities (RoPA) UI | SOC 2 Type II, ISO 27001 certification, HIPAA readiness for healthcare vertical |
| **Platform** | Web responsive + PWA (Next.js 14), EN + PL languages | DE language, iOS/Android native (React Native), offline mode for Deal Rooms | AR/iOS Vision Pro Deal Room experience (experimental), AI voice interface |
| **Internal Tools** | Admin panel (basic — user lookup, suspension, manual verification override), health dashboard (§13.x) | Admin analytics (DAU/WAU/MAU, funnel, retention cohorts), Trust Score manual override w audit trail, dispute panel scheduling UI | Full CRM for sales/success team, pipeline revenue forecasting |
| **Dispute Resolution** | MVP full flow §12.0 (filing, response, panel, vote, execution) | Mediation option (opt-in pre-panel), dispute insurance fund | Automated dispute resolution for low-stakes (ML-driven), arbitration partnership z local bar |
| **Referral & Growth** | Basic referral codes, Network Builder Challenge (§7.6) | Referral reward tracking UI, affiliate program w dashboards, growth loops (viral coefficient tracking) | Incentivized viral loops, gamification (achievements, leaderboards), community-led growth |
| **Multi-region** | Single region (eu-central-1 Frankfurt), Vercel edge global dla frontend | Multi-region reads (eu-west-1 + us-east-1) | Multi-master writes, China/India data residency |

**Explicit non-goals na MVP V1.0:**

1. **Native mobile apps** — PWA sufficient; React Native w V1.1 gdy user feedback to uzasadni (metric: mobile DAU/WAU ratio > 0.5 przez 4 tygodnie).
2. **Public API dla third-party** — security + rate-limiting złożone; enterprise/Zapier w V1.1 z dedykowanym `api.g-boss.com` endpoint.
3. **White-label / reseller** — nie MVP; custom deployments enterprise-only w V2.0.
4. **Blockchain / Web3** — żadne feature'y MVP tego nie wymagają; ewentualne smart-contract bounty w V2.0 pilot.
5. **Admin dashboard z pełnymi business metrics** — MVP ma podstawowy (user lookup, manual ops); full metrics dashboard w V1.1 (§14 data pipeline).
6. **Multi-seat accounts (team subscriptions)** — MVP każdy user ma osobną subskrypcję; enterprise multi-seat w V1.1 (§7.6.10).

---

## 3. Struktura Monorepo

### 3.1. Layout (Turborepo + pnpm)

```
g-boss/
├── .github/workflows/           # ci.yml, deploy-staging.yml, deploy-production.yml, security-scan.yml
├── apps/
│   ├── web/                     # Next.js 14 Frontend (port 3000)
│   │   ├── src/app/
│   │   │   ├── (auth)/          # login, register, verify-email, forgot-password
│   │   │   ├── (dashboard)/     # dashboard, profile, network, deal-rooms, chain-flow, ai, settings
│   │   │   ├── (public)/        # landing, pricing, legal
│   │   │   └── api/             # thin wrapper → NestJS API (rzadko używany, głównie webhook proxy)
│   │   ├── src/components/{ui,layout,auth,profile,network,deal-room,chain-flow,ai,common}/
│   │   ├── src/hooks/           # useAuth, useSubscription, useDealRoom, useChainFlow, useRealtime, useAI
│   │   ├── src/lib/             # supabase/, api/ (axios client → NestJS), utils/
│   │   ├── src/stores/          # authStore, notificationStore, uiStore (Zustand)
│   │   └── src/types/           # (re-export z packages/shared-types)
│   │
│   ├── api/                     # NestJS Backend (port 3001)
│   │   ├── src/modules/
│   │   │   ├── auth/            # registration, login, JWT, MFA, password reset
│   │   │   ├── users/           # profile CRUD, completeness tracking
│   │   │   ├── subscriptions/   # Stripe integration, tier gating
│   │   │   ├── connections/     # Double Opt-In, block, Neo4j sync
│   │   │   ├── trust-score/     # calculator, recovery, anti-gaming
│   │   │   ├── chain-flow/      # state machine, timeout jobs, bounty calc
│   │   │   ├── deal-rooms/      # 6-stage state machine, NDA, ratings
│   │   │   ├── disputes/        # dispute resolution — MVP (§12.0)
│   │   │   ├── notifications/   # in-app + email, preferences
│   │   │   ├── verification/    # Onfido/Veriff adapter
│   │   │   ├── legal/           # ToS, Privacy, consent, GDPR DSR
│   │   │   ├── admin/           # (V1.1)
│   │   │   ├── webhooks/        # stripe, onfido, veriff
│   │   │   └── innovation-zone/ # PART XX — V1.1
│   │   ├── src/common/          # decorators (@RequiresTier, @Idempotent), filters, interceptors, guards
│   │   ├── src/database/        # supabase.module (Knex builder + RLS-aware), neo4j.module, redis.module
│   │   └── src/events/          # domain event emitter, handlers, outbox
│   │
│   └── ai-service/              # Python FastAPI + LangChain (Lambda)
│       ├── src/agents/          # scout.py, translator.py, scribe.py, shadow.py, matchmaker.py
│       ├── src/services/        # openai_service.py, pinecone_service.py, prompt_manager.py
│       ├── src/guardian/        # AI Guardian safety layer (prompt injection, PII scrub, confidence)
│       ├── src/cost_control/    # rate_limit.py, budget.py, semantic_cache.py
│       └── tests/               # pytest + hypothesis
│
├── packages/
│   ├── shared-types/            # TypeScript domain types + Zod schemas (źródło prawdy kontraktów)
│   ├── shared-utils/            # validators, formatters, constants (tier limits, error codes)
│   ├── ai-contract/             # OpenAPI 3.1 kontraktu NestJS ↔ Python AI (§6.8) — generowane klient/serwer
│   └── ui-kit/                  # (V1.1) wyodrębnione shadcn komponenty
│
├── infrastructure/
│   ├── terraform/
│   │   ├── environments/{dev,staging,production}/
│   │   └── modules/{vercel,supabase,aws-lambda,aws-s3,aws-kms,cloudflare,neo4j-aura,pinecone}/
│   ├── docker/                  # Dockerfile.api, Dockerfile.ai, docker-compose.yml (dev only)
│   └── scripts/
│
├── database/
│   ├── migrations/              # 001-auth, 002-profiles, 003-subscriptions, 004-connections,
│   │                            # 005-trust, 006-chain, 007-deal-rooms, 008-notifications,
│   │                            # 009-legal, 010-outbox-events, 011-disputes
│   ├── seeds/                   # business_categories.sql, subscription_plans.sql, legal_documents.sql
│   ├── neo4j/                   # constraints.cypher, indexes.cypher
│   └── rls-policies/            # po jednym pliku per tabela, auto-apply w CI
│
├── docs/
│   ├── architecture/            # ADR-001…ADR-023, diagrams
│   ├── api/openapi.yaml         # generowane z NestJS (nestjs-swagger)
│   ├── runbooks/                # incident-*.md, deploy-*.md
│   └── adr/                     # decision records
│
├── turbo.json                   # pipeline: build, lint, test, type-check, e2e
├── pnpm-workspace.yaml
├── package.json
└── .env.example
```

### 3.2. Zależności pakietów

```
apps/web        → packages/shared-types, packages/shared-utils
apps/api        → packages/shared-types, packages/shared-utils
apps/ai-service → (Python, nie używa packages/*, ale czyta shared-types jako JSON Schema)

packages/shared-utils → packages/shared-types
```

Brak cyklicznych zależności. Każdy pakiet ma `exports` w `package.json` (ESM only).

### 3.3. Build pipeline (turbo.json)

- `turbo run build` — równoległy build `web`, `api`; `ai-service` buduje się własnym poetry/pip flow.
- `turbo run lint` — ESLint + Prettier na TS; `ruff` + `black` na Pythonie (przez pre-commit).
- `turbo run test` — `vitest` (web), `jest` (api), `pytest` (ai-service).
- `turbo run test:pbt` — osobno property-based testy (Hypothesis + fast-check), uruchamiane nightly.
- `turbo run e2e` — Playwright na staging po każdym deploy.

Cache Turborepo w Vercel Remote Cache → budy ~30-50% szybsze.

---

## 4. Database Design

### 4.1. Strategia

> **Per ADR-025:** semantic search / RAG embeddings żyją w tej samej Supabase Postgres co dane domenowe
> (via `pgvector` extension) — a nie w Pinecone jak pierwotnie zakładano. Wszystkie poniższe uwagi o
> "Pinecone" w dalszej części dokumentu traktuj jako historical reference; efektywnie zastąpione przez
> tabelę `ai_knowledge_chunks` (§6.17 — Action-Memory RAG). Pinecone jako osobny serwis zostanie
> rozważony ponownie w V2.0 gdy `ai_knowledge_chunks` przekroczy 10M wierszy.

- **Źródło prawdy:** PostgreSQL (Supabase). Każda projekcja (Neo4j, Pinecone, Redis, materialized views) odtwarzalna z Postgresa.
- **RLS on all user-data tables** — domyślne podejście Zero-Trust. Domyślna polityka `deny all`, explicite `allow`.
- **Transactional outbox pattern** — tabela `domain_events` zapisywana w tej samej transakcji co zmiana stanu. Worker czyta i publikuje do Supabase Realtime / EventBridge. **Gwarantuje exactly-once semantykę biznesową**.
- **Enum-heavy design** — Postgres enums zamiast stringów (typowo bezpieczniejsze, indexable).
- **UUID v7** (time-ordered) — lepsza lokalność indeksów niż UUID v4, nie zdradza kolejności jak serial.

### 4.2. Kluczowe tabele PostgreSQL (wybór)

Pełna lista 60+ tabel w `database/migrations/`. Poniżej struktury krytyczne dla MVP.

```sql
-- ============================================================
-- MIGRATION 001: Auth & Identity
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "unaccent";

-- Enums (wybór, pełna lista w migracji)
CREATE TYPE subscription_tier AS ENUM ('trial','member','partner','vip','elite');
CREATE TYPE subscription_status AS ENUM ('trialing','active','past_due','canceled','paused','expired');
CREATE TYPE verification_status AS ENUM ('pending','approved','rejected','expired');
CREATE TYPE connection_status AS ENUM ('pending','accepted','declined','blocked');
CREATE TYPE chain_flow_status AS ENUM ('initiated','in_progress','completed','declined','expired','cancelled');
CREATE TYPE chain_step_status AS ENUM ('pending','forwarded','declined','skipped','timeout','accepted');
CREATE TYPE deal_room_stage AS ENUM ('intro','nda','discovery','proposal','agreement','closed');
CREATE TYPE deal_room_status AS ENUM ('active','paused','closed_won','closed_lost','closed_cancelled','disputed','archived');
CREATE TYPE penalty_category AS ENUM ('fundament','confirmations','transactions','activity','bonus');
CREATE TYPE bounty_trigger AS ENUM ('meeting','deal_room_created','deal_closed');

-- Users (dołączone do Supabase auth.users)
CREATE TABLE users (
    id             UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email          TEXT NOT NULL UNIQUE,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_login_at  TIMESTAMPTZ,
    is_active      BOOLEAN NOT NULL DEFAULT true,
    is_suspended   BOOLEAN NOT NULL DEFAULT false,
    suspended_reason TEXT,
    deleted_at     TIMESTAMPTZ  -- soft delete (GDPR: hard delete via job)
);
CREATE INDEX idx_users_email ON users (lower(email)) WHERE deleted_at IS NULL;

-- Profile osobowy (People-First!)
CREATE TABLE user_profiles (
    user_id              UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    first_name           TEXT NOT NULL,
    last_name            TEXT NOT NULL,
    display_name         TEXT GENERATED ALWAYS AS (first_name || ' ' || last_name) STORED,
    avatar_url           TEXT,
    headline             TEXT,
    bio                  TEXT,
    country_code         CHAR(2) NOT NULL,
    city                 TEXT,
    timezone             TEXT NOT NULL DEFAULT 'Europe/Warsaw',
    languages            TEXT[] NOT NULL DEFAULT ARRAY['en'],
    looking_for          JSONB NOT NULL DEFAULT '{}'::jsonb,
    can_offer            JSONB NOT NULL DEFAULT '{}'::jsonb,
    linkedin_url         TEXT,
    website_url          TEXT,
    preferred_language   TEXT NOT NULL DEFAULT 'en',
    preferred_currency   currency_code NOT NULL DEFAULT 'EUR',
    profile_completeness SMALLINT NOT NULL DEFAULT 0 CHECK (profile_completeness BETWEEN 0 AND 100),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_profiles_name_trgm ON user_profiles USING GIN (display_name gin_trgm_ops);
CREATE INDEX idx_profiles_headline_trgm ON user_profiles USING GIN (headline gin_trgm_ops);

-- Firmy jako dane referencyjne (NIE główny podmiot!)
CREATE TABLE companies (
    id                 UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    legal_name         TEXT NOT NULL,
    registry_number    TEXT,
    registry_country   CHAR(2) NOT NULL,
    website_url        TEXT,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (registry_country, registry_number)
);

-- Role osób w firmach
CREATE TABLE user_company_roles (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id             UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    company_id          UUID NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    role_title          TEXT NOT NULL,       -- CEO, Founder, Advisor, Investor
    started_at          DATE NOT NULL,
    ended_at            DATE,                -- NULL = aktualna
    is_current          BOOLEAN GENERATED ALWAYS AS (ended_at IS NULL) STORED,
    can_verify_finances BOOLEAN NOT NULL DEFAULT false,
    community_confirmations_count INT NOT NULL DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_ucr_user ON user_company_roles (user_id) WHERE is_current;
```

```sql
-- ============================================================
-- MIGRATION 003: Subscriptions (Stripe-backed)
-- ============================================================

-- Plan catalog (reference data, seeded per §4.8.2)
CREATE TABLE subscription_plans (
    id                        UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tier                      subscription_tier NOT NULL,
    billing_period            billing_period NOT NULL,
    name                      TEXT NOT NULL,           -- "Partner (Monthly)"
    description               TEXT,
    -- Pricing per currency (base prices before discounts)
    price_eur_cents           INT NOT NULL,
    price_usd_cents           INT NOT NULL,
    price_gbp_cents           INT NOT NULL,
    price_pln_cents           INT NOT NULL,
    -- Stripe integration (1 product per tier, 1 price per currency × period)
    stripe_product_id         TEXT,
    stripe_price_eur_id       TEXT,
    stripe_price_usd_id       TEXT,
    stripe_price_gbp_id       TEXT,
    stripe_price_pln_id       TEXT,
    -- Feature flags per plan (serializable to TierFeatures type, §19)
    features                  JSONB NOT NULL DEFAULT '{}'::jsonb,
    -- e.g. {"deep_chain_levels": 3, "cold_deals_free": 0, "cold_deals_paid_limit": 50,
    --       "weekly_matches": 5, "ai_scout": true, "ai_translator": true, "ai_scribe": "basic",
    --       "deal_room_storage_gb": 1, "trust_score_view": "detail"}
    is_active                 BOOLEAN NOT NULL DEFAULT true,
    display_order             SMALLINT NOT NULL DEFAULT 0,
    created_at                TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at                TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (tier, billing_period)
);

CREATE TABLE user_subscriptions (
    id                        UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id                   UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    tier                      subscription_tier NOT NULL DEFAULT 'trial',
    status                    subscription_status NOT NULL DEFAULT 'trialing',
    billing_period            billing_period NOT NULL DEFAULT 'monthly',
    currency                  currency_code NOT NULL DEFAULT 'EUR',
    trial_started_at          TIMESTAMPTZ,
    trial_ends_at             TIMESTAMPTZ,
    current_period_start      TIMESTAMPTZ,
    current_period_end        TIMESTAMPTZ,
    price_paid_cents          INT,
    stripe_customer_id        TEXT UNIQUE,
    stripe_subscription_id    TEXT UNIQUE,
    founding_discount_percent SMALLINT DEFAULT 0,
    loyalty_discount_percent  SMALLINT DEFAULT 0,
    paused_at                 TIMESTAMPTZ,
    pause_ends_at             TIMESTAMPTZ,
    cancel_at_period_end      BOOLEAN NOT NULL DEFAULT false,
    canceled_at               TIMESTAMPTZ,
    created_at                TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at                TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Founding Members — unikalna numeracja, immutable
CREATE TABLE founding_members (
    user_id              UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    badge_type           TEXT NOT NULL CHECK (badge_type IN ('PIONEER','FOUNDING')),
    badge_number         INT NOT NULL UNIQUE,
    discount_started_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    discount_ends_at     TIMESTAMPTZ NOT NULL,
    discount_percent     SMALLINT NOT NULL DEFAULT 50,
    loyalty_active       BOOLEAN NOT NULL DEFAULT false,
    loyalty_percent      SMALLINT NOT NULL DEFAULT 20,
    loyalty_started_at   TIMESTAMPTZ
);

-- Singleton counter (atomic increment via UPDATE ... RETURNING)
CREATE TABLE founding_counter (
    id                       SMALLINT PRIMARY KEY DEFAULT 1 CHECK (id = 1),
    current_count            INT NOT NULL DEFAULT 0,
    pioneer_slots_remaining  INT NOT NULL DEFAULT 1000,
    founding_slots_remaining INT NOT NULL DEFAULT 9000,
    updated_at               TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO founding_counter DEFAULT VALUES;

-- Subscription change history (audit trail for tier/cycle/price changes)
CREATE TABLE subscription_history (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    subscription_id     UUID NOT NULL REFERENCES user_subscriptions(id) ON DELETE CASCADE,
    user_id             UUID NOT NULL REFERENCES users(id),
    change_type         TEXT NOT NULL CHECK (change_type IN
                        ('created','upgraded','downgraded','paused','resumed','canceled','renewed','discount_changed')),
    from_tier           subscription_tier,
    to_tier             subscription_tier,
    from_billing_period billing_period,
    to_billing_period   billing_period,
    from_price_cents    INT,
    to_price_cents      INT,
    effective_date      TIMESTAMPTZ NOT NULL DEFAULT now(),
    reason              TEXT,                 -- free-text (user's cancellation reason, promo applied, etc.)
    stripe_event_id     TEXT,                 -- Stripe webhook event that triggered change
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_sub_history_subscription ON subscription_history (subscription_id, effective_date DESC);
CREATE INDEX idx_sub_history_user ON subscription_history (user_id, effective_date DESC);

-- Network Builder Challenge (Trial-to-Paid conversion bonus, per SESJA_07 §C)
CREATE TABLE network_builder_challenges (
    id                     UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id                UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    target_connections     INT NOT NULL DEFAULT 50,
    current_connections    INT NOT NULL DEFAULT 0,
    started_at             TIMESTAMPTZ NOT NULL DEFAULT now(),
    trial_ends_at          TIMESTAMPTZ NOT NULL,                 -- copied from user_subscriptions.trial_ends_at
    is_completed           BOOLEAN NOT NULL DEFAULT false,
    completed_at           TIMESTAMPTZ,
    bonus_discount_percent SMALLINT NOT NULL DEFAULT 25,         -- applied to first paid month
    bonus_applied          BOOLEAN NOT NULL DEFAULT false,
    bonus_applied_at       TIMESTAMPTZ,
    created_at             TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_nbc_active ON network_builder_challenges (trial_ends_at) WHERE NOT is_completed;

-- Invoices (full accounting records — 7-year retention per §8.11 Polish tax law)
CREATE TABLE invoices (
    id                     UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id                UUID NOT NULL REFERENCES users(id),
    subscription_id        UUID REFERENCES user_subscriptions(id),
    transaction_id         UUID REFERENCES payment_transactions(id),
    -- Invoice number (gapless sequence per year, required by Polish accounting law)
    invoice_number         TEXT NOT NULL UNIQUE,        -- Format: INV-2025-000001
    invoice_series         TEXT NOT NULL DEFAULT 'INV',
    -- Billing details (snapshot — legal requirement: exact info at invoice time)
    billing_name           TEXT NOT NULL,
    billing_company        TEXT,
    billing_address_line1  TEXT NOT NULL,
    billing_address_line2  TEXT,
    billing_postal_code    TEXT,
    billing_city           TEXT NOT NULL,
    billing_country        CHAR(2) NOT NULL,
    billing_vat_number     TEXT,                         -- EU VAT-ID (reverse charge applicable)
    -- Amounts (all in cents)
    subtotal_cents         INT NOT NULL,
    discount_total_cents   INT NOT NULL DEFAULT 0,
    tax_rate_percent       NUMERIC(5,2),                 -- 23% Polish VAT, 0% reverse charge
    tax_amount_cents       INT NOT NULL DEFAULT 0,
    total_cents            INT NOT NULL,
    currency               currency_code NOT NULL DEFAULT 'EUR',
    -- Line items (JSONB: [{description, quantity, unit_price_cents, total_cents, tax_code}])
    line_items             JSONB NOT NULL,
    -- Tax jurisdiction flags (EU OSS MOSS)
    is_b2b_reverse_charge  BOOLEAN NOT NULL DEFAULT false,  -- true when billing_vat_number != PL AND EU
    tax_jurisdiction       CHAR(2),                        -- country applying VAT (PL or customer country for B2C)
    -- Status & dates
    status                 TEXT NOT NULL DEFAULT 'draft'
                           CHECK (status IN ('draft','open','paid','void','uncollectible')),
    invoice_date           DATE NOT NULL,
    due_date               DATE NOT NULL,
    paid_at                TIMESTAMPTZ,
    -- Delivery (Krajowy System e-Faktur KSeF ready for V1.1, optional MVP)
    ksef_sent              BOOLEAN NOT NULL DEFAULT false,
    ksef_reference_number  TEXT,                          -- ID from Ministry of Finance
    pdf_url                TEXT,                          -- Generated invoice PDF (signed URL, S3)
    pdf_generated_at       TIMESTAMPTZ,
    -- Stripe
    stripe_invoice_id      TEXT UNIQUE,
    -- Audit
    created_at             TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at             TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_invoices_user_date ON invoices (user_id, invoice_date DESC);
CREATE INDEX idx_invoices_status ON invoices (status) WHERE status IN ('draft','open');
CREATE INDEX idx_invoices_overdue ON invoices (due_date) WHERE status = 'open';

-- Multi-currency pricing cache (quarterly refresh, per SESJA_07 §A Multi-Currency)
CREATE TABLE currency_pricing (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    base_currency       currency_code NOT NULL DEFAULT 'EUR',
    target_currency     currency_code NOT NULL,
    exchange_rate       NUMERIC(10,6) NOT NULL,        -- reference rate at snapshot time
    -- Fixed "nice" prices per tier/cycle (rounded for market, not daily conversion)
    tier                subscription_tier NOT NULL,
    billing_period      billing_period NOT NULL,
    price_full_cents    INT NOT NULL,
    price_founding_cents INT NOT NULL,                  -- 50% of full
    price_loyalty_cents  INT NOT NULL,                  -- 80% of full (post-founding)
    -- Validity window
    valid_from          DATE NOT NULL,
    valid_until         DATE,                           -- NULL = current
    is_active           BOOLEAN NOT NULL DEFAULT true,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (target_currency, tier, billing_period, valid_from)
);
CREATE INDEX idx_currency_active ON currency_pricing (target_currency, tier, billing_period)
    WHERE is_active = true;

-- Enterprise / multi-seat inquiries (5+ Elite license sales pipeline)
CREATE TABLE enterprise_inquiries (
    id                   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contact_name         TEXT NOT NULL,
    contact_email        TEXT NOT NULL,
    contact_phone        TEXT,
    company_name         TEXT NOT NULL,
    company_size         TEXT CHECK (company_size IN
                         ('5-9','10-24','25-49','50-99','100-249','250-499','500+')),
    company_website      TEXT,
    company_industry     TEXT,
    seats_requested      INT NOT NULL CHECK (seats_requested >= 5),
    message              TEXT,
    -- Qualification & pipeline
    status               TEXT NOT NULL DEFAULT 'new'
                         CHECK (status IN ('new','contacted','qualified','proposal_sent',
                                           'negotiating','won','lost','disqualified')),
    is_qualified         BOOLEAN,
    assigned_to          TEXT,                          -- admin email/name
    last_contacted_at    TIMESTAMPTZ,
    next_follow_up_at    TIMESTAMPTZ,
    -- Outcome
    outcome              TEXT CHECK (outcome IN
                         ('converted','not_qualified','too_small','chose_competitor','no_response','other')),
    outcome_notes        TEXT,
    deal_value_cents     BIGINT,                        -- annual contract value if won
    subscription_id      UUID REFERENCES user_subscriptions(id),  -- linked upon conversion
    created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_ent_inquiries_status ON enterprise_inquiries (status, created_at DESC);
CREATE INDEX idx_ent_inquiries_followup ON enterprise_inquiries (next_follow_up_at)
    WHERE status NOT IN ('won','lost','disqualified');
```

```sql
-- ============================================================
-- MIGRATION 004: Connections (Double Opt-In)
-- ============================================================

CREATE TABLE connections (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    requester_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    addressee_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    status            connection_status NOT NULL DEFAULT 'pending',
    strength          TEXT CHECK (strength IN ('know','worked_with','trusted_partner')),
    request_message   TEXT,
    requested_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    responded_at      TIMESTAMPTZ,
    blocked_by_id     UUID REFERENCES users(id),  -- who initiated the block
    CONSTRAINT no_self_connection CHECK (requester_id <> addressee_id),
    CONSTRAINT unique_pair UNIQUE (LEAST(requester_id, addressee_id), GREATEST(requester_id, addressee_id))
);
CREATE INDEX idx_conn_req_status ON connections (requester_id, status);
CREATE INDEX idx_conn_add_status ON connections (addressee_id, status);
```

```sql
-- ============================================================
-- MIGRATION 005: Trust Score
-- ============================================================

CREATE TABLE trust_score_components (
    user_id                UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    -- Fundament (max 10)
    fundament_total        NUMERIC(4,1) NOT NULL DEFAULT 0,
    fundament_id_verification NUMERIC(4,1) NOT NULL DEFAULT 0,
    fundament_profile_completeness NUMERIC(4,1) NOT NULL DEFAULT 0,
    fundament_tenure       NUMERIC(4,1) NOT NULL DEFAULT 0,
    -- Confirmations (max 25)
    confirmations_total    NUMERIC(4,1) NOT NULL DEFAULT 0,
    confirmations_role     NUMERIC(4,1) NOT NULL DEFAULT 0,
    confirmations_skill    NUMERIC(4,1) NOT NULL DEFAULT 0,
    confirmations_financial NUMERIC(4,1) NOT NULL DEFAULT 0,
    confirmations_recommendations NUMERIC(4,1) NOT NULL DEFAULT 0,
    -- Transactions (max 40)
    transactions_total     NUMERIC(4,1) NOT NULL DEFAULT 0,
    transactions_closed_deals NUMERIC(4,1) NOT NULL DEFAULT 0,
    transactions_deal_value NUMERIC(4,1) NOT NULL DEFAULT 0,
    transactions_ratings   NUMERIC(4,1) NOT NULL DEFAULT 0,
    transactions_introductions NUMERIC(4,1) NOT NULL DEFAULT 0,
    -- Activity (max 15)
    activity_total         NUMERIC(4,1) NOT NULL DEFAULT 0,
    activity_response_rate NUMERIC(4,1) NOT NULL DEFAULT 0,
    activity_meeting_reliability NUMERIC(4,1) NOT NULL DEFAULT 0,
    activity_platform      NUMERIC(4,1) NOT NULL DEFAULT 0,
    activity_communication_quality NUMERIC(4,1) NOT NULL DEFAULT 0,
    -- Bonuses (max 10)
    bonuses_total          NUMERIC(4,1) NOT NULL DEFAULT 0,
    bonuses_pioneer        NUMERIC(4,1) NOT NULL DEFAULT 0,
    bonuses_founding       NUMERIC(4,1) NOT NULL DEFAULT 0,
    bonuses_tier           NUMERIC(4,1) NOT NULL DEFAULT 0,
    bonuses_achievements   NUMERIC(4,1) NOT NULL DEFAULT 0,
    -- Total
    total_score            NUMERIC(5,1) NOT NULL DEFAULT 0,
    badge_level            TEXT NOT NULL DEFAULT 'NEWCOMER'
                           CHECK (badge_level IN ('TRIAL','NEWCOMER','BRONZE','SILVER','GOLD','PLATINUM','DIAMOND')),
    last_calculated_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    calculation_version    INT NOT NULL DEFAULT 1,   -- zmiany algorytmu
    CONSTRAINT score_in_range CHECK (total_score BETWEEN 0 AND 100)
);

CREATE TABLE trust_score_history (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    event_type      TEXT NOT NULL,
    event_payload   JSONB NOT NULL,
    delta           NUMERIC(4,1) NOT NULL,
    category        penalty_category,       -- dla kar
    before_score    NUMERIC(5,1) NOT NULL,
    after_score     NUMERIC(5,1) NOT NULL,
    explanation     TEXT,                    -- wymagane dla kar
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_tsh_user_time ON trust_score_history (user_id, created_at DESC);

CREATE TABLE confirmations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    confirmer_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    confirmed_id    UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type            confirmation_type NOT NULL,
    target_id       UUID,                    -- user_company_role.id dla 'role', skill_id dla 'skill'
    context         TEXT NOT NULL CHECK (context IN ('know','worked_with','can_confirm_role')),
    note            TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    revoked_at      TIMESTAMPTZ,
    CONSTRAINT no_self_confirmation CHECK (confirmer_id <> confirmed_id)
);
CREATE INDEX idx_conf_confirmed ON confirmations (confirmed_id, type) WHERE revoked_at IS NULL;
CREATE INDEX idx_conf_confirmer ON confirmations (confirmer_id, created_at DESC) WHERE revoked_at IS NULL;
```

```sql
-- ============================================================
-- MIGRATION 006: Chain Flow
-- ============================================================

CREATE TABLE chain_flows (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    initiator_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    target_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    status            chain_flow_status NOT NULL DEFAULT 'initiated',
    initial_message   TEXT,
    bounty_amount_cents INT NOT NULL DEFAULT 0,
    bounty_currency   currency_code NOT NULL DEFAULT 'EUR',
    bounty_trigger    bounty_trigger NOT NULL DEFAULT 'meeting',
    estimated_value_cents INT,
    path_strategy     TEXT CHECK (path_strategy IN ('recommended','shortest','strongest','alternative')),
    tier_at_creation  subscription_tier NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    completed_at      TIMESTAMPTZ,
    CONSTRAINT no_self_chain CHECK (initiator_id <> target_id),
    CONSTRAINT bounty_min CHECK (
        bounty_amount_cents = 0 OR
        bounty_amount_cents >= COALESCE(estimated_value_cents, 0) / 100
    )
);

CREATE TABLE chain_flow_steps (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    chain_flow_id     UUID NOT NULL REFERENCES chain_flows(id) ON DELETE CASCADE,
    step_number       SMALLINT NOT NULL,
    actor_id          UUID NOT NULL REFERENCES users(id),
    status            chain_step_status NOT NULL DEFAULT 'pending',
    suggested_next_id UUID REFERENCES users(id),
    chosen_next_id    UUID REFERENCES users(id),
    endorsement       TEXT CHECK (endorsement IN ('neutral','recommend','strongly_vouch')),
    decline_reason    TEXT,
    message_to_next   TEXT,
    proposed_bounty_share_cents INT,
    received_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    responded_at      TIMESTAMPTZ,
    expires_at        TIMESTAMPTZ NOT NULL,   -- received_at + 48h
    UNIQUE (chain_flow_id, step_number)
);
CREATE INDEX idx_cfs_pending_expiry ON chain_flow_steps (expires_at)
    WHERE status = 'pending';

CREATE TABLE bounty_obligations (
    id                 UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    chain_flow_id      UUID NOT NULL REFERENCES chain_flows(id) ON DELETE CASCADE,
    deal_room_id       UUID REFERENCES deal_rooms(id),   -- powiązany gdy trigger = deal_closed
    intermediary_id    UUID NOT NULL REFERENCES users(id),
    base_share_cents   INT NOT NULL,
    final_share_cents  INT,
    gboss_fee_cents    INT NOT NULL DEFAULT 0,
    status             TEXT NOT NULL DEFAULT 'pending'
                       CHECK (status IN ('pending','agreed','paid','forfeited')),
    stripe_transfer_id TEXT,
    paid_at            TIMESTAMPTZ,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

```sql
-- ============================================================
-- MIGRATION 007: Deal Rooms
-- ============================================================

CREATE TABLE deal_rooms (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    creator_id        UUID NOT NULL REFERENCES users(id),
    chain_flow_id     UUID REFERENCES chain_flows(id),
    source            TEXT NOT NULL CHECK (source IN ('chain_flow','direct','public_offer','cold_deal')),
    name              TEXT NOT NULL,
    description       TEXT,
    stage             deal_room_stage NOT NULL DEFAULT 'intro',
    status            deal_room_status NOT NULL DEFAULT 'active',
    estimated_value_cents INT,
    currency          currency_code NOT NULL DEFAULT 'EUR',
    nda_required      BOOLEAN NOT NULL DEFAULT false,
    storage_used_bytes BIGINT NOT NULL DEFAULT 0,
    storage_limit_bytes BIGINT NOT NULL DEFAULT 1073741824,  -- 1GB default
    closed_at         TIMESTAMPTZ,
    close_reason      TEXT,
    closed_deal_value_cents INT,
    retention_until   TIMESTAMPTZ,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE deal_room_participants (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deal_room_id  UUID NOT NULL REFERENCES deal_rooms(id) ON DELETE CASCADE,
    user_id       UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role          participant_role NOT NULL,
    joined_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    left_at       TIMESTAMPTZ,
    UNIQUE (deal_room_id, user_id)
);

-- Immutable history — append-only!
CREATE TABLE deal_room_messages (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deal_room_id  UUID NOT NULL REFERENCES deal_rooms(id) ON DELETE CASCADE,
    sender_id     UUID NOT NULL REFERENCES users(id),
    body          TEXT NOT NULL,
    body_hash     TEXT NOT NULL,    -- SHA-256 dla audit
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
    -- Brak UPDATE/DELETE! Sprawdzane triggerem.
);
CREATE INDEX idx_drm_room_time ON deal_room_messages (deal_room_id, created_at);

CREATE OR REPLACE FUNCTION prevent_deal_room_message_mutation() RETURNS TRIGGER AS $$
BEGIN RAISE EXCEPTION 'deal_room_messages is append-only'; END $$ LANGUAGE plpgsql;
CREATE TRIGGER no_update_drm BEFORE UPDATE OR DELETE ON deal_room_messages
    FOR EACH ROW EXECUTE FUNCTION prevent_deal_room_message_mutation();

CREATE TABLE deal_room_documents (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deal_room_id    UUID NOT NULL REFERENCES deal_rooms(id) ON DELETE CASCADE,
    uploader_id     UUID NOT NULL REFERENCES users(id),
    file_name       TEXT NOT NULL,
    storage_path    TEXT NOT NULL,    -- supabase://deal-room-docs/{deal_room_id}/{uuid}
    type            document_type NOT NULL,
    size_bytes      BIGINT NOT NULL,
    sha256          TEXT NOT NULL,
    uploaded_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    access_policy   JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE deal_room_ratings (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deal_room_id    UUID NOT NULL REFERENCES deal_rooms(id) ON DELETE CASCADE,
    rater_id        UUID NOT NULL REFERENCES users(id),
    ratee_id        UUID NOT NULL REFERENCES users(id),
    overall         SMALLINT NOT NULL CHECK (overall BETWEEN 1 AND 5),
    communication   SMALLINT NOT NULL CHECK (communication BETWEEN 1 AND 5),
    reliability     SMALLINT NOT NULL CHECK (reliability BETWEEN 1 AND 5),
    fairness        SMALLINT NOT NULL CHECK (fairness BETWEEN 1 AND 5),
    would_work_again TEXT NOT NULL CHECK (would_work_again IN ('yes','maybe','no')),
    written_feedback TEXT,
    submitted_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    revealed_at     TIMESTAMPTZ,   -- simultaneous reveal
    UNIQUE (deal_room_id, rater_id, ratee_id)
);

-- Bilateralne decyzje (consent)
CREATE TABLE deal_room_decisions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deal_room_id    UUID NOT NULL REFERENCES deal_rooms(id) ON DELETE CASCADE,
    decision_type   decision_type NOT NULL,
    payload         JSONB NOT NULL,
    proposed_by_id  UUID NOT NULL REFERENCES users(id),
    proposed_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    required_approvals SMALLINT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending','approved','rejected','expired')),
    resolved_at     TIMESTAMPTZ
);

CREATE TABLE deal_room_votes (
    decision_id   UUID NOT NULL REFERENCES deal_room_decisions(id) ON DELETE CASCADE,
    voter_id      UUID NOT NULL REFERENCES users(id),
    vote          vote_value NOT NULL,
    voted_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (decision_id, voter_id)
);
```

```sql
-- ============================================================
-- MIGRATION 010: Transactional Outbox
-- ============================================================

CREATE TABLE domain_events (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type      TEXT NOT NULL,           -- np. 'deal_room.closed_won'
    event_version   TEXT NOT NULL DEFAULT '1.0',
    occurred_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    actor_user_id   UUID REFERENCES users(id),
    entity_type     TEXT NOT NULL,
    entity_id       UUID NOT NULL,
    payload         JSONB NOT NULL,
    correlation_id  UUID,
    trace_id        UUID,
    -- Outbox processing
    published_at    TIMESTAMPTZ,
    published_to    TEXT[],                  -- ['supabase_realtime','eventbridge']
    attempts        SMALLINT NOT NULL DEFAULT 0
);
CREATE INDEX idx_events_unpublished ON domain_events (occurred_at)
    WHERE published_at IS NULL;
```

```sql
-- ============================================================
-- MIGRATION 012: AI Agents (Scout, Translator, Scribe, Shadow, Matchmaker)
-- ============================================================

-- Per-request telemetry (cost tracking, billing, audit)
CREATE TABLE ai_usage_log (
    id                   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id              UUID NOT NULL REFERENCES users(id),
    agent_type           TEXT NOT NULL CHECK (agent_type IN
        ('scout','translator','scribe','shadow','negotiator','matchmaker')),
    action_type          TEXT NOT NULL,              -- 'search','translate_message','summarize_chat','analyze_document', etc.
    -- Context (nullable — depends on agent)
    deal_room_id         UUID REFERENCES deal_rooms(id),
    target_user_id       UUID REFERENCES users(id),
    document_id          UUID REFERENCES deal_room_documents(id),
    -- Token + cost tracking
    input_tokens         INT,
    output_tokens        INT,
    model_used           TEXT,                        -- 'gpt-4o','gpt-4o-mini','text-embedding-3-small'
    estimated_cost_cents NUMERIC(10,4),               -- fractional cents for micro-charges
    -- Performance
    cache_hit            BOOLEAN NOT NULL DEFAULT false,
    latency_ms           INT,
    status               TEXT NOT NULL DEFAULT 'success'
                         CHECK (status IN ('success','failed','rate_limited','blocked')),
    error_message        TEXT,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_ai_usage_user_time ON ai_usage_log (user_id, created_at DESC);
CREATE INDEX idx_ai_usage_agent_time ON ai_usage_log (agent_type, created_at DESC);
CREATE INDEX idx_ai_usage_deal ON ai_usage_log (deal_room_id)
    WHERE deal_room_id IS NOT NULL;

-- Sliding-window rate limits per user (Redis is primary, DB is persistent backup/audit)
CREATE TABLE ai_rate_limits (
    user_id                      UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    -- Per-window counters (hourly, daily) reset lazily on query
    period_start                 TIMESTAMPTZ NOT NULL DEFAULT now(),
    scout_searches_hourly        INT NOT NULL DEFAULT 0,
    scout_searches_daily         INT NOT NULL DEFAULT 0,
    scribe_summaries_hourly      INT NOT NULL DEFAULT 0,
    scribe_summaries_daily       INT NOT NULL DEFAULT 0,
    translator_messages_hourly   INT NOT NULL DEFAULT 0,
    translator_documents_monthly INT NOT NULL DEFAULT 0,
    shadow_requests_hourly       INT NOT NULL DEFAULT 0,
    matchmaker_weekly_matches    INT NOT NULL DEFAULT 0,
    -- Abuse tracking
    violations_count             INT NOT NULL DEFAULT 0,
    last_violation_at            TIMESTAMPTZ,
    cooldown_until               TIMESTAMPTZ,
    suspended_until              TIMESTAMPTZ,
    updated_at                   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Semantic cache (cosine-similarity lookup, patrz §6.6)
CREATE TABLE ai_cache (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cache_type      TEXT NOT NULL CHECK (cache_type IN
        ('search_query','translation','summary','profile_insight','company_research')),
    input_hash      CHAR(64) NOT NULL,        -- SHA-256 of normalized input
    input_preview   TEXT,                     -- first 200 chars for debug/audit
    output          JSONB NOT NULL,
    model_used      TEXT,
    cached_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at      TIMESTAMPTZ NOT NULL,     -- TTL per §6.6: 24h/7d/1h
    hit_count       INT NOT NULL DEFAULT 0,
    last_hit_at     TIMESTAMPTZ,
    UNIQUE (cache_type, input_hash)
);
CREATE INDEX idx_ai_cache_expires ON ai_cache (expires_at);

-- Saved search alerts (Scout feature, Partner+)
CREATE TABLE search_alerts (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id           UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name              TEXT NOT NULL,
    search_query      TEXT NOT NULL,
    criteria          JSONB NOT NULL,            -- {categories, locations, min_trust, keywords, ...}
    notify_frequency  TEXT NOT NULL DEFAULT 'daily'
                      CHECK (notify_frequency IN ('instant','daily','weekly')),
    notify_channels   JSONB NOT NULL DEFAULT '["in_app","email"]'::jsonb,
    is_active         BOOLEAN NOT NULL DEFAULT true,
    last_notified_at  TIMESTAMPTZ,
    matches_count     INT NOT NULL DEFAULT 0,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_search_alerts_active ON search_alerts (user_id)
    WHERE is_active = true;

-- Matchmaker outputs (weekly batch computed offline, §6.2 AI routing)
CREATE TABLE matchmaker_matches (
    id                   UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id              UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    matched_user_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    compatibility_score  SMALLINT NOT NULL CHECK (compatibility_score BETWEEN 0 AND 100),
    match_reasons        JSONB NOT NULL,        -- ["category_match","mutual_connections","geographic_fit"]
    match_explanation    TEXT,
    conversation_starter TEXT,
    match_type           TEXT NOT NULL DEFAULT 'weekly'
                         CHECK (match_type IN ('weekly','instant','recommendation')),
    user_response        TEXT CHECK (user_response IN
        ('viewed','connected','deal_started','dismissed','not_interested')),
    responded_at         TIMESTAMPTZ,
    week_of              DATE,
    created_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, matched_user_id, week_of)
);
CREATE INDEX idx_matches_user_week ON matchmaker_matches (user_id, week_of DESC);

CREATE TABLE matchmaker_preferences (
    user_id                    UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    match_categories           JSONB NOT NULL DEFAULT
        '["seekers_of_my_offers","offerers_of_my_seeks"]'::jsonb,
    locations                  JSONB,                 -- NULL = any
    company_sizes              JSONB,
    deal_size_min_cents        BIGINT,
    deal_size_max_cents        BIGINT,
    min_trust_score            SMALLINT DEFAULT 0,
    preferred_tiers            JSONB NOT NULL DEFAULT
        '["member","partner","vip","elite"]'::jsonb,
    prefer_mutual_connections  BOOLEAN NOT NULL DEFAULT true,
    opt_out_of_matching        BOOLEAN NOT NULL DEFAULT false,
    updated_at                 TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

```sql
-- ============================================================
-- MIGRATION 013: Cold Deal Engine (patrz §7.5)
-- ============================================================

CREATE TABLE cold_deal_requests (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    initiator_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    target_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category_id       UUID NOT NULL REFERENCES business_categories(id),
    subject           TEXT NOT NULL,
    message           TEXT NOT NULL CHECK (length(message) >= 100),
    deal_type         TEXT NOT NULL CHECK (deal_type IN
        ('quick_deal','standard','enterprise','partnership')),
    offering_preview  TEXT,
    budget_range      JSONB,                        -- {min_cents, max_cents, currency}
    fee_paid_cents    INT NOT NULL,                 -- €4.99 Partner, €9.99 Member, etc.
    fee_currency      currency_code NOT NULL DEFAULT 'EUR',
    stripe_charge_id  TEXT UNIQUE,
    status            cold_deal_status NOT NULL DEFAULT 'pending',
    decline_reason    TEXT CHECK (decline_reason IN
        ('not_interested','already_have_partner','wrong_tier','spam',
         'prefer_connections_only','other')),
    decline_note      TEXT,
    soft_block_added  BOOLEAN NOT NULL DEFAULT false,
    accept_deadline   TIMESTAMPTZ NOT NULL,         -- created_at + 7 days
    responded_at      TIMESTAMPTZ,
    idempotency_key   TEXT NOT NULL UNIQUE,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT no_self_cold_deal CHECK (initiator_id <> target_id)
);
CREATE INDEX idx_cdr_target_pending ON cold_deal_requests (target_id, status)
    WHERE status = 'pending';
CREATE INDEX idx_cdr_initiator ON cold_deal_requests (initiator_id, created_at DESC);

CREATE TABLE cold_deal_packs (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id           UUID NOT NULL REFERENCES users(id),
    pack_size         SMALLINT NOT NULL CHECK (pack_size IN (1, 5, 10)),
    credits_remaining SMALLINT NOT NULL,
    price_paid_cents  INT NOT NULL,
    stripe_charge_id  TEXT UNIQUE,
    purchased_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at        TIMESTAMPTZ                    -- NULL = no expiry
);

CREATE TABLE cold_deal_cooldowns (
    user_id          UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    cooldown_type    TEXT NOT NULL CHECK (cooldown_type IN
        ('consecutive_declines','spam_suspension','category_decline_warning')),
    category_id      UUID REFERENCES business_categories(id),
    active_until     TIMESTAMPTZ NOT NULL,
    reason           TEXT,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, cooldown_type, active_until)
);
```

```sql
-- ============================================================
-- MIGRATION 014: Referral Program
-- ============================================================

-- Unikalny kod per user (format: GBOSS-{USERNAME}-{YEAR} lub 8-char random)
CREATE TABLE referral_codes (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id       UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    code          VARCHAR(20) NOT NULL UNIQUE,          -- np. 'GBOSS-JSMITH-2024' lub 'A7F3B9K2'
    clicks        INT NOT NULL DEFAULT 0,
    signups       INT NOT NULL DEFAULT 0,
    conversions   INT NOT NULL DEFAULT 0,
    is_active     BOOLEAN NOT NULL DEFAULT true,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_referral_codes_code ON referral_codes (code);

-- Tracking: referrer + referee + status
CREATE TABLE referrals (
    id                            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    referrer_id                   UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    referee_id                    UUID NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    referral_code_id              UUID NOT NULL REFERENCES referral_codes(id),
    status                        TEXT NOT NULL DEFAULT 'signed_up'
                                  CHECK (status IN ('signed_up','in_trial','converted','churned','fraudulent')),
    signup_at                     TIMESTAMPTZ NOT NULL DEFAULT now(),
    first_payment_at              TIMESTAMPTZ,
    referee_first_payment_cents   INT,
    referee_plan_tier             subscription_tier,
    -- Reward tracking
    referrer_reward_type          TEXT CHECK (referrer_reward_type IN ('free_month','credit')),
    referrer_reward_amount_cents  INT,
    referrer_reward_status        TEXT DEFAULT 'pending'
                                  CHECK (referrer_reward_status IN
                                    ('pending','credited','used','expired','cancelled')),
    referrer_reward_credited_at   TIMESTAMPTZ,
    referee_discount_percent      SMALLINT NOT NULL DEFAULT 25,
    referee_discount_applied      BOOLEAN NOT NULL DEFAULT false,
    -- Anti-fraud
    is_verified                   BOOLEAN NOT NULL DEFAULT true,
    fraud_flags                   JSONB NOT NULL DEFAULT '[]'::jsonb,
    -- Context (for anti-gaming: IP + device fingerprint correlation)
    signup_ip_hash                TEXT,
    signup_device_fingerprint     TEXT,
    payment_method_fingerprint    TEXT,
    created_at                    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at                    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_referrals_referrer ON referrals (referrer_id);

-- Kredyty na koncie usera (balans free months + EUR credit)
CREATE TABLE referral_rewards (
    user_id                   UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    free_months_earned        INT NOT NULL DEFAULT 0,
    free_months_used          INT NOT NULL DEFAULT 0,
    free_months_this_year     INT NOT NULL DEFAULT 0,
    credit_balance_cents      INT NOT NULL DEFAULT 0,
    credit_currency           currency_code NOT NULL DEFAULT 'EUR',
    credit_expires_at         TIMESTAMPTZ,
    stripe_credit_id          TEXT,                    -- Stripe Customer Balance adjustment ID
    updated_at                TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Rules (business logic, enforced w NestJS service layer):
--   - Referee: 25% off first month (stacks with Founding/other)
--   - Referrer: +1 free month OR +€20 credit (credited 7 days after referee first payment)
--   - Tier limits: Member 5/mo incoming, Partner 10/mo, VIP/Elite unlimited
--   - Max 12 free months/year per referrer
--   - Anti-gaming: referrer must be paid + active; referee must be new to G-BOSS;
--     fraud detection via (signup_ip_hash, signup_device_fingerprint, payment_method_fingerprint)
--     correlation; 2+ matches → auto-flag `fraud_flags += 'multi_account'` + human review.
```

### 4.3. Neo4j Graph Schema

```cypher
// Constraints (uniqueness)
CREATE CONSTRAINT user_id_unique IF NOT EXISTS
FOR (u:User) REQUIRE u.id IS UNIQUE;

// Node: User (jedyny główny typ węzła! People-First!)
// Properties: id (UUID), trust_score (int 0-100), tier (string),
//             helpfulness_score (float 0-1), response_rate (float 0-1),
//             is_active (bool), current_companies ([string], denormalized)

// Relationship: CONNECTED_TO (bi-directional, stworzona raz po Double Opt-In)
// Properties: since (datetime), strength (know|worked_with|trusted_partner),
//             strength_factor (float), successful_intros (int),
//             avg_rating (float), active (bool), last_interaction (datetime)

// Relationship: INTRODUCED (stworzona po udanej Chain Flow)
// Properties: chain_flow_id, date (datetime), led_to_deal (bool), bounty_amount_cents

// Relationship: BLOCKED (jednokierunkowa, hard isolation)
// Properties: since (datetime), reason (string, optional)

// Indexes (dla szybkiego pathfinding i filtrowania)
CREATE INDEX user_tier IF NOT EXISTS FOR (u:User) ON (u.tier);
CREATE INDEX user_trust IF NOT EXISTS FOR (u:User) ON (u.trust_score);
CREATE INDEX user_active IF NOT EXISTS FOR (u:User) ON (u.is_active);
CREATE INDEX user_helpfulness IF NOT EXISTS FOR (u:User) ON (u.helpfulness_score);

// Edge indexes — wspierają filtrowanie w pathfinding queries (WHERE r.active = true, r.strength_factor >= X)
CREATE INDEX connection_active IF NOT EXISTS FOR ()-[r:CONNECTED_TO]-() ON (r.active);
CREATE INDEX connection_strength IF NOT EXISTS FOR ()-[r:CONNECTED_TO]-() ON (r.strength);
CREATE INDEX connection_modified IF NOT EXISTS FOR ()-[r:CONNECTED_TO]-() ON (r.modified_at);
```

Firmy **NIE są węzłami w grafie.** Są property `current_companies: [string]` na User (denormalizacja z Postgres, refreshowane async). To krytyczny inwariant People-First (CP-1).

**Source graph model:** per REQ Sesja 4 §D — node type `User` z 6 properties core, 3 relationship types (CONNECTED_TO, INTRODUCED, BLOCKED) z pełnym zestawem properties listed wyżej. Pathfinding scoring per REQ Sesja 4 §D wykorzystuje: node (trust_score×0.4 + helpfulness×0.3 + response_rate×0.2 + tier_bonus×0.1) + edge (strength + successful_intros×0.5 + recency_bonus) + length_penalty — pełna specyfikacja w `apps/api/src/modules/connections/pathfinding.service.ts` (Phase 3 implementation).

### 4.4. Pinecone Vector DB

Dwa indexy, oba w regionie `eu-west-1`:

| Index | Dim | Metric | Zawartość | Filtry |
|-------|-----|--------|-----------|--------|
| `user-profiles-v1` | 1536 (text-embedding-3-small) | cosine | Embedding pola: `headline`, `bio`, `looking_for`, `can_offer`, nazwa ról | `country_code`, `tier`, `categories[]`, `is_active` |
| `business-categories-v1` | 1536 | cosine | Taksonomia 3-poziomowa kategorii | `level` (industry/sector/niche) |

**Strategia re-embeddingu:** przy każdej zmianie pola w `user_profiles` emitujemy event `user.profile_updated` → worker re-embeddinguje profil i `upsert` do Pinecone. Batch dla wielu użytkowników przez nocny job.

Deal Room content indeksowany w V1.1 (osobny index `deal-room-content-v1` z ACL na poziomie filter). Na MVP nie indeksujemy Deal Room (PII risk).

### 4.5. Redis cache strategy

```
Klucze (namespace : id : variant):
  trust:score:{user_id}                TTL 5min  — Trust Score breakdown
  network:degree:{user_id}:{level}     TTL 5min  — liczba kontaktów na poziomie
  path:chain:{from}:{to}               TTL 5min  — cache wyniku shortestPath
  ai:cache:{sha256(prompt)}            TTL 24h   — semantic cache AI
  rate:{user_id}:{endpoint}            TTL 1h    — sliding window rate limit
  session:{session_id}                 TTL 7d    — sesja JWT
  founding:counter                     no TTL    — mirror founding_counter (write-through)
  presence:{user_id}                   TTL 30s   — online status
```

**Invalidation triggers:**
- `trust.score_changed` event → DEL `trust:score:{user_id}`
- `connection.accepted` → DEL `network:degree:{user_id}:*`, DEL `path:chain:{user_id}:*`
- `connection.removed` → jak wyżej + rozważenie rekonstrukcji grafu

### 4.6. Strategia RLS (Row-Level Security)

**Domyślnie:** każda tabela domenowa ma `ENABLE ROW LEVEL SECURITY` + polityki `deny`. Access tylko przez `service_role` (backend) lub jawnie `allow` dla użytkownika właściciela.

**Wzorce polityk (przykłady):**

```sql
-- user_profiles: user widzi własny profil + profile zwrócone przez search engine
ALTER TABLE user_profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY profile_self_all ON user_profiles
    FOR ALL TO authenticated
    USING (user_id = auth.uid())
    WITH CHECK (user_id = auth.uid());

-- Publiczne podstawowe pola dla wszystkich uwierzytelnionych
CREATE POLICY profile_public_read ON user_profiles
    FOR SELECT TO authenticated
    USING (true);   -- kolumny wrażliwe filtrujemy VIEW-em public_user_profiles

-- connections: obie strony widzą
CREATE POLICY connection_participant_read ON connections
    FOR SELECT TO authenticated
    USING (requester_id = auth.uid() OR addressee_id = auth.uid());

CREATE POLICY connection_requester_insert ON connections
    FOR INSERT TO authenticated
    WITH CHECK (requester_id = auth.uid());

-- deal_room_messages: tylko uczestnicy Deal Room
CREATE POLICY drm_participant_read ON deal_room_messages
    FOR SELECT TO authenticated
    USING (EXISTS (
        SELECT 1 FROM deal_room_participants drp
        WHERE drp.deal_room_id = deal_room_messages.deal_room_id
          AND drp.user_id = auth.uid()
          AND drp.left_at IS NULL
    ));

-- Introducer nie widzi wiadomości! Odcinamy per role
CREATE POLICY drm_introducer_redacted ON deal_room_messages
    FOR SELECT TO authenticated
    USING (EXISTS (
        SELECT 1 FROM deal_room_participants drp
        WHERE drp.deal_room_id = deal_room_messages.deal_room_id
          AND drp.user_id = auth.uid()
          AND drp.role IN ('creator','principal','team_member')
    ));
```

**Testowanie RLS:** każda polityka ma property-based test (patrz §20 — Property 24 "RLS isolation"), weryfikujący: dla losowego usera X i losowego zasobu Y, `SELECT` przez X widzi Y ↔ X ma prawo.

#### 4.6.1. Helper functions (SECURITY DEFINER)

Wszystkie polityki RLS opierają się na zestawie 7 helper functions w schemacie `auth.*`. Funkcje są `STABLE` (cached per-transaction) i używają JWT claims z Supabase Auth. Bez helper-ów polityki były by duplikowane w dziesiątkach miejsc i niemożliwe do utrzymania.

```sql
-- 1. Get current user's ID from JWT
CREATE OR REPLACE FUNCTION auth.user_id()
RETURNS UUID AS $$
  SELECT auth.uid()
$$ LANGUAGE SQL STABLE;

-- 2. Get current user's subscription tier
CREATE OR REPLACE FUNCTION auth.user_tier()
RETURNS subscription_tier AS $$
  SELECT tier FROM user_subscriptions WHERE user_id = auth.uid()
$$ LANGUAGE SQL STABLE;

-- 3. Check if user is paid (not trial) — krytyczne dla CP-3
CREATE OR REPLACE FUNCTION auth.is_paid_user()
RETURNS BOOLEAN AS $$
  SELECT tier != 'trial' FROM user_subscriptions WHERE user_id = auth.uid()
$$ LANGUAGE SQL STABLE;

-- 4. Check if user is admin
CREATE OR REPLACE FUNCTION auth.is_admin()
RETURNS BOOLEAN AS $$
  SELECT EXISTS (
    SELECT 1 FROM user_roles
    WHERE user_id = auth.uid() AND role = 'admin'
  )
$$ LANGUAGE SQL STABLE;

-- 5. Check if users are connected (accepted connection, either direction)
CREATE OR REPLACE FUNCTION auth.is_connected_to(other_user_id UUID)
RETURNS BOOLEAN AS $$
  SELECT EXISTS (
    SELECT 1 FROM connections
    WHERE status = 'accepted'
      AND ((requester_id = auth.uid() AND addressee_id = other_user_id)
        OR (addressee_id = auth.uid() AND requester_id = other_user_id))
  )
$$ LANGUAGE SQL STABLE;

-- 6. Check if user is active participant in deal room
CREATE OR REPLACE FUNCTION auth.is_deal_room_participant(room_id UUID)
RETURNS BOOLEAN AS $$
  SELECT EXISTS (
    SELECT 1 FROM deal_room_participants
    WHERE deal_room_id = room_id
      AND user_id = auth.uid()
      AND left_at IS NULL
  )
$$ LANGUAGE SQL STABLE;

-- 7. Get user's role in deal room (creator/principal/team_member/introducer/observer)
CREATE OR REPLACE FUNCTION auth.deal_room_role(room_id UUID)
RETURNS participant_role AS $$
  SELECT role FROM deal_room_participants
  WHERE deal_room_id = room_id
    AND user_id = auth.uid()
    AND left_at IS NULL
$$ LANGUAGE SQL STABLE;

-- 8. Check if user involved in chain flow (as initiator, target, or intermediary)
CREATE OR REPLACE FUNCTION auth.is_chain_flow_participant(flow_id UUID)
RETURNS BOOLEAN AS $$
  SELECT EXISTS (
    SELECT 1 FROM chain_flows
    WHERE id = flow_id
      AND (initiator_id = auth.uid() OR target_id = auth.uid())
  )
  OR EXISTS (
    SELECT 1 FROM chain_flow_steps
    WHERE chain_flow_id = flow_id
      AND actor_id = auth.uid()
  )
$$ LANGUAGE SQL STABLE;
```

**Wydajność:** funkcje `STABLE` są cachowane w ramach jednego query, więc policy sprawdzana N razy dla N wierszy wywołuje funkcję 1× (nie N×). Krytyczne dla scan-owych queries `SELECT * FROM deal_room_messages WHERE deal_room_id = X` — `is_deal_room_participant()` wywoływana raz, nie per row.

#### 4.6.2. Full policy catalog (~30 tabel user-data)

Poniższa tabela wymienia każdą tabelę z włączonym RLS + skrót polityki. Pełne `CREATE POLICY` statements w `database/migrations/20240115120017_rls_policies.sql` (source: SESJA_09 §1.2, lines 6818-7935).

| Tabela | SELECT policy | INSERT/UPDATE/DELETE policy |
|--------|---------------|------------------------------|
| `users` | self (`id = auth.uid()`) + admin (`auth.is_admin()`) | update: self OR admin; insert/delete: service_role only |
| `user_profiles` | self OR (active user AND not suspended) | update/insert: self only |
| `user_subscriptions` | self (`user_id = auth.uid()`) | zarządzane przez webhooks (service_role bypass) |
| `verification_records` | self | zarządzane przez Onfido/Veriff webhooks |
| `user_roles` | self + admin | admin only |
| `connections` | self is `requester_id` OR `addressee_id` | insert: `requester_id = auth.uid()` AND user in pair; update/delete: both parties |
| `trust_score_components` | self + read-all dla active users (tier-gating w API layer, nie RLS) | zarządzane przez system (service_role) |
| `trust_score_history` | self; VIP+ widzą 90 dni historii innych (`auth.user_tier() IN ('vip','elite')`) | insert: system only |
| `confirmations` | self (giver OR receiver) OR (public AND confirmee active) | insert: `auth.is_paid_user()` AND `auth.is_connected_to(confirmee_id)`; update: giver only |
| `recommendations` | self OR (public AND recommendee active) | insert: `auth.is_paid_user()`; update: giver only |
| `chain_flows` | `auth.is_chain_flow_participant(id)` | insert: `auth.is_paid_user()` AND `initiator_id = auth.uid()` |
| `chain_flow_steps` | self (as actor) OR parties (initiator/target via subquery) | update: self (actor) only |
| `bounty_obligations` | self (payer OR recipient) | update: payer (confirm payment); insert: system |
| `deal_rooms` | `auth.is_deal_room_participant(id)` | insert: `auth.is_paid_user()` AND `creator_id = auth.uid()`; update: creator OR principal |
| `deal_room_participants` | `auth.is_deal_room_participant(deal_room_id)` | insert: creator/principal invites AND invitee not trial; update: creator/principal OR self (leave) |
| `deal_room_messages` | `auth.is_deal_room_participant(deal_room_id)` | insert: `can_send_messages = true`; update: sender only; delete: soft-delete sender only (trigger-enforced append-only, patrz §7.3) |
| `deal_room_documents` | participant AND `deleted_at IS NULL` | insert: `can_upload_documents = true`; delete: uploader OR creator/principal (soft) |
| `deal_room_proposals` | participant | insert: creator/principal only; update: submitter jeśli `status = 'draft'` |
| `deal_room_decisions` | participant | insert: creator/principal only |
| `deal_room_votes` | participant (via decision join) | insert: `can_vote = true` AND participant active |
| `deal_room_ratings` | self (rater OR rated) OR (public AND `revealed_at IS NOT NULL`) | insert: participant AND rated is creator/principal |
| `deal_room_ndas`, `deal_room_nda_signatures` | participant | sign: self AND `can_sign_nda = true` AND participant active |
| `deal_room_storage_purchases`, `deal_room_retention_extensions` | participant | insert: creator/principal only |
| `deal_room_closures` | participant | insert: creator/principal only |
| `cold_deal_requests` | self (initiator OR target) | insert: `auth.is_paid_user()` AND `initiator_id = auth.uid()`; update: target (accept/decline) |
| `disputes` | self (filer OR counterparty) OR panel_member (via subquery) | insert: `auth.is_paid_user()` AND filer only; update: counterparty (respond), mediator (propose), panel (vote) |
| `dispute_panel_members` | self OR parties | insert: system (random selection); update: self (vote) |
| `dispute_events` | self (parties) + panel | insert: system only; append-only (trigger `no_mod_dispute_events`) |
| `notifications` | self | update/delete: self; insert: system |
| `notification_preferences` | self | insert/update: self |
| `user_consents` | self | insert/update: self |
| `data_subject_requests` | self OR admin | insert: self; all: admin |
| `payment_transactions` | self | insert: system (Stripe webhook) |
| `ai_usage_log`, `ai_rate_limits` | self | insert/update: system |
| `matchmaker_preferences`, `matchmaker_matches` | self (both parties for matches) | upsert: self; update: self (response) |
| `referral_codes` | self OR active code lookup (`is_active = true`) | insert: system (auto-generated on signup); update: self |
| `referrals` | self (referrer OR referee) | insert/update: system only (prevents fraud) |
| `referral_rewards` | self | managed by system |
| `business_categories` | all active (`is_active = true`) | admin only |
| `user_business_categories` | all (for matching/search) | insert/delete: self only |
| `vault_access_codes` | self | managed by system (Shamir split in V1.1) |
| `vault_access_log` | vault participants | insert: system (every access logged) |
| `founding_members` | self + public badge info | insert: system (atomic slot claim, §4.2 `founding_counter`) |
| `legal_documents` | all published (`published_at IS NOT NULL`) | admin only |
| `nda_templates` | all active | admin only |
| `audit_log` | self + admin | insert-only, system-managed |
| `subscription_plans` | all active | admin only |
| `penalties` | self | system-managed |

**Service-role bypass note:** NestJS API używa Supabase service-role key (`SUPABASE_SERVICE_ROLE_KEY`) tylko dla operacji systemowych (webhook handlers, background workers, migration runs). Każdy user-facing endpoint używa user's JWT → RLS enforced. Bypass jest logowany do `audit_log` + alertowany na anomaly detection (`service_role_usage_spike`).

**Mismatch tolerance:** polityki mogą różnić się drobnymi szczegółami od powyższej tabeli (np. dodatkowe constraints per migration). Źródłem prawdy są pliki w `database/migrations/` generowane z SESJA_09 §1.2.

### 4.7. Indeksy krytyczne

```sql
-- Hot paths
CREATE INDEX idx_users_active ON users (id) WHERE is_active AND deleted_at IS NULL;
CREATE INDEX idx_profiles_country_tier ON user_profiles (country_code)
    INCLUDE (user_id, display_name, headline);
CREATE INDEX idx_sub_user_active ON user_subscriptions (user_id)
    WHERE status IN ('trialing','active');
CREATE INDEX idx_cfs_active ON chain_flow_steps (chain_flow_id, status, expires_at);
CREATE INDEX idx_dr_active_stage ON deal_rooms (stage, status) WHERE status = 'active';
CREATE INDEX idx_tsh_recent ON trust_score_history (user_id, created_at DESC);
```

Partycjonowanie: `deal_room_messages` i `domain_events` partycjonowane po miesiącu (V1.1, gdy > 10M wierszy).

### 4.8. Migration approach

- **Forward-only migracje** — NIE używamy `down.sql`. Każda nieodwracalna zmiana robi osobny PR z rollback planem.
- **Safe migrations rules:**
  - `ADD COLUMN` z `DEFAULT` tylko jeśli Postgres 11+ (szybki bez rewrite).
  - `DROP COLUMN` w dwóch krokach: 1) przestań czytać/zapisywać (deploy kodu), 2) drop.
  - `ALTER TYPE` dla enum — dodawać tylko nowe wartości, nie usuwać.
  - `CREATE INDEX CONCURRENTLY` w produkcji zawsze.
- **Migracje uruchamiane z CI** — `npx supabase db push --db-url $STAGING_DB_URL` przed deploy aplikacji. Produkcja: manual approval + migration runbook.

#### 4.8.1. Migration order

Per SESJA_09 §3.2 pełna lista plików migracji w kolejności aplikowania. Nazewnictwo: `{timestamp}_{description}.sql`. Pliki aplikowane atomowo per-deploy, każdy uruchamia się w transakcji (wyjątek: `CREATE INDEX CONCURRENTLY`).

| # | Plik migration | Zawartość | Notes |
|---|----------------|-----------|-------|
| 001 | `001_extensions_and_enums.sql` | `uuid-ossp`, `pgcrypto`, `pg_trgm`, `unaccent` + ~20 enum types (tier, status, stage, role, itp.) | Must run first |
| 002 | `002_users_and_auth.sql` | `users`, `user_profiles`, `verification_records`, `user_roles`, indexes, triggers | Supabase auth.users reference |
| 003 | `003_subscriptions_and_plans.sql` | `subscription_plans` (§4.2), `user_subscriptions`, `founding_members`, `founding_counter` | Seed data post-migration |
| 004 | `004_connections.sql` | `connections`, `user_blocks`, indexes | Double Opt-In model |
| 005 | `005_trust_score.sql` | `trust_score_components`, `trust_score_history`, `confirmations`, `recommendations`, `penalties` | Event-sourced |
| 006 | `006_chain_flow.sql` | `chain_flows`, `chain_flow_steps`, `bounty_obligations` | State machine triggers |
| 007 | `007_deal_rooms.sql` | `deal_rooms`, `deal_room_participants`, `deal_room_messages`, `deal_room_documents`, `deal_room_proposals`, `deal_room_decisions`, `deal_room_votes`, `deal_room_ratings`, `deal_room_ndas`, `deal_room_nda_signatures`, `deal_room_closures`, `deal_room_storage_purchases`, `deal_room_retention_extensions` | 13 tables; triggers dla immutable history (§7.3) |
| 008 | `008_notifications.sql` | `notifications`, `notification_preferences` | Realtime subscribed |
| 009 | `009_legal_and_gdpr.sql` | `user_consents`, `data_subject_requests`, `legal_documents`, `nda_templates`, `data_erasure_requests` | GDPR article 17 (§8.11) |
| 010 | `010_outbox_and_idempotency.sql` | `domain_events` (outbox), `idempotency_keys`, `sagas` (Deal Room Closure §9.3) | Exactly-once semantics |
| 011 | `011_disputes.sql` | `disputes`, `dispute_panel_members`, `dispute_events` | Per §12.0 |
| 012 | `012_ai_agents.sql` | `ai_usage_log`, `ai_rate_limits`, `ai_cache`, `search_alerts`, `matchmaker_matches`, `matchmaker_preferences`, `ai_generated_content`, `translation_memory` | Patrz §4.2 MIGRATION 012 (Schema detail) |
| 013 | `013_cold_deal.sql` | `cold_deal_requests`, `cold_deal_packs`, `cold_deal_cooldowns` | Per §7.5 |
| 014 | `014_referrals.sql` | `referral_codes`, `referrals`, `referral_rewards` | Per §4.2 Migration 014 detail |
| 015 | `015_audit_log.sql` | `audit_log` append-only, partitioned by month | Security (§8) |
| 016 | `016_rls_policies.sql` | `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` + `CREATE POLICY` dla wszystkich tabel (§4.6.2) | Last — requires all tables exist |
| 017 | `017_functions_triggers.sql` | Profile completeness trigger, `update_updated_at_column()`, valid stage transition triggers | Reusable functions |
| 018 | `018_indexes_optimization.sql` | Partial indexes, BRIN indexes dla `created_at`, GIN dla JSONB/trigram | Run `CONCURRENTLY` in prod |
| 018a | `018a_messenger_preferences.sql` | `users.message_filter_min_tier enum`, `users.chain_flow_accepts bool`, `notification_preferences.channels JSONB`, `quiet_hours_*` (§9.7 + §18.8.8) | Per SESJA_03 §E + §H |
| 019 | `019_deal_room_introducer_consent.sql` | `deal_room_introducer_consent` table + RLS policy `drm_introducer_full` (§18.8.10) | Per SESJA_03 §E NEW REQ |
| 020 | `020_ftue_and_quick_wins.sql` | `users.ftue_completed_steps INT[]`, `users.quick_wins_completed INT` (bitmask), `users.quick_wins_dismissed_at TIMESTAMPTZ` (§18.8.3-4) | Per SESJA_03 §C |

#### 4.8.2. Seed data

Plik | Zawartość | Uruchomienie
---|---|---
`seeds/01_subscription_plans.sql` | 5 tier × 4 currencies × 2 periods = 40 pricing rows (Trial/Member/Partner/VIP/Elite × EUR/USD/GBP/PLN × monthly/annual); Stripe Price IDs placeholder (updated post-deploy) | All environments
`seeds/02_business_categories.sql` | 200+ kategorii B2B w 3-poziomowej taksonomii (Industry → Subcategory → Specialization), przykłady: Manufacturing > Electronics > PCB Assembly; Services > IT > Software Development; Raw Materials > Metals > Steel | All environments
`seeds/03_legal_documents.sql` | Initial versions: Terms of Service v1.0, Privacy Policy v1.0, Cookie Policy v1.0, Acceptable Use Policy v1.0; published_at = deploy date | All environments
`seeds/04_nda_templates.sql` | 3 templates: `nda_mutual` (bilateral), `nda_unilateral` (one-way), `nda_industry` (sector-specific); Markdown body + variable placeholders | All environments
`seeds/05_dev_test_data.sql` | 20 fake users (different tiers), 50 connections, 10 Deal Rooms w różnych stageach, 5 Chain Flows | **Dev/staging only** (`NODE_ENV != 'production'`)

#### 4.8.3. Migration execution script

```bash
#!/usr/bin/env bash
# scripts/apply-migrations.sh
set -euo pipefail

DB_URL="${1:?Usage: apply-migrations.sh <db_url> [--with-seeds]}"
WITH_SEEDS="${2:-}"

echo "=== Applying migrations to $DB_URL ==="
for f in database/migrations/*.sql; do
  echo "→ $f"
  psql "$DB_URL" -v ON_ERROR_STOP=1 -f "$f"
done

if [[ "$WITH_SEEDS" == "--with-seeds" ]]; then
  echo "=== Applying seeds ==="
  for f in database/seeds/*.sql; do
    [[ "$f" == *"dev_test_data"* && "$NODE_ENV" == "production" ]] && continue
    echo "→ $f"
    psql "$DB_URL" -v ON_ERROR_STOP=1 -f "$f"
  done
fi

echo "=== Running integrity checks ==="
psql "$DB_URL" -c "SELECT COUNT(*) AS tables FROM information_schema.tables WHERE table_schema='public';"
psql "$DB_URL" -c "SELECT COUNT(*) AS policies FROM pg_policies WHERE schemaname='public';"
echo "=== Done ==="
```

CI wywołuje: `./scripts/apply-migrations.sh $STAGING_DB_URL --with-seeds` po każdym merge do `main`. Prod: manual approval + migration runbook w `docs/runbooks/prod-migration.md`.

---

## 5. API Design

### 5.1. Ogólne zasady

- **REST, versioned URL:** `/api/v1/...`. GraphQL rozważony w V2 (złożone queries do Deep Chain + agregacji).
- **JSON w body i response.** UTF-8.
- **Idempotency-Key** nagłówek wymagany dla POST tworzących zasoby (Deal Room, Chain Flow, bounty payouts). Server deduplikuje przez `idempotency_keys` table (TTL 24h).
- **Pagination:** cursor-based (`?cursor=...&limit=20`, max 100), zwracamy `next_cursor`. Offset odrzucony (scales badly).
- **Filtering:** query params z konwencją `?field=value&field__gte=value&sort=-created_at`.
- **Consistent error format** (per REQ Sesja 9 §6):

```json
{
  "error": {
    "code": "E3001",
    "message": "Deal Room not found",
    "details": { "deal_room_id": "..." },
    "correlation_id": "uuid",
    "timestamp": "2026-04-26T12:34:56Z"
  }
}
```

Error code ranges:
- `1xxx` — Authentication (1001 invalid credentials, 1002 token expired, 1003 MFA required)
- `2xxx` — Authorization / tier gating (2001 tier too low, 2002 resource forbidden)
- `3xxx` — Resource (3001 not found, 3002 conflict, 3003 soft-deleted)
- `4xxx` — Validation (4001 schema invalid, 4002 business rule violation)
- `5xxx` — Rate limit (5001 per-user, 5002 global circuit breaker)
- `6xxx` — Payment (6001 stripe decline, 6002 missing subscription, 6003 g-boss fee unpaid)
- `7xxx` — External service (7001 onfido down, 7002 openai rate limit, 7003 stripe webhook invalid)
- `9xxx` — Server (9001 internal error — NEVER expose stack trace)

### 5.2. Authentication strategy

- **Supabase Auth** jako IdP dla email/password + OAuth (Google, LinkedIn, Microsoft).
- **NestJS API** waliduje JWT Supabase (klucz publiczny JWKS), dodatkowo ma własną sesję dla revocation (tabela `sessions`).
- **Access token:** 15 min, refresh token: 7 dni **z rotacją** (każdy refresh unieważnia poprzedni). Refresh tokens hash-owane w DB (bcrypt).
- **MFA:** TOTP (RFC 6238) przez `speakeasy`. Wymagana dla: logowanie z nowej lokalizacji, zmiana email, zmiana hasła, upgrade do VIP/Elite.
- **Password hashing:** Argon2id (time=3, memory=64MB, parallelism=4).
- **Rate limiting logowania:** 5 nieudanych prób / 15 min / IP (sliding window w Redis). Po 5 → CAPTCHA + email alert do ownera konta.
- **OAuth:** PKCE zawsze. State parameter CSRF-protected. Callback redirect whitelist.

#### 5.2.1. Session ownership matrix (Supabase Auth vs NestJS)

Design używa dwóch warstw autoryzacji: **Supabase Auth** jako IdP + **NestJS sessions** dla revocation, tier enforcement i audit. Bez jawnej matrycy — split-brain risk (admin unieważnił sesję w NestJS, ale Supabase JWT wciąż ważne; Supabase zresetował hasło, ale sesje NestJS wciąż aktywne). Poniżej mapowanie źródła prawdy per akcja:

| Akcja | Source of truth | Propagacja | Gdzie wymuszamy |
|-------|-----------------|------------|------------------|
| Login (email/pw) | Supabase Auth | NestJS: `INSERT sessions(user_id, jwt_id, expires_at)` w on_login webhook | Obie strony JWT validate |
| OAuth login | Supabase Auth | jw. | Obie strony |
| Logout single device | NestJS `sessions.revoked_at` | Call Supabase admin `signOut(user, scope='local')` | NestJS sprawdza `sessions.revoked_at IS NULL` przy każdym request |
| Logout all devices | NestJS (bulk revoke) | Supabase `signOut(user, scope='global')` | jw. |
| Password change | Supabase Auth | Webhook `user.password_changed` → NestJS revokes all sessions dla user | jw. |
| Email change | Supabase Auth (wymaga re-verify) | jw. + MFA recheck | jw. |
| Suspend/ban user | NestJS (admin action) | Supabase admin API: `banUser(user_id)` + `sessions UPDATE revoked_at` | Na każdy request: `user.is_suspended=false AND session.revoked_at IS NULL` |
| Tier change | NestJS (Stripe webhook) | — (Supabase JWT nie zawiera tier) | NestJS re-reads `user_subscriptions` per request, **NIGDY** nie trust JWT dla tier |
| RLS check | Supabase JWT `sub` claim = `auth.uid()` | — | Supabase DB |
| Full-access NestJS check | `sessions.revoked_at IS NULL` + `users.is_suspended=false` + `user_subscriptions.status IN (trialing,active)` | — | NestJS middleware `@UseGuards(SessionGuard)` |

**Inwariant Property 25 (patrz §20):** jeśli `sessions.revoked_at IS NOT NULL`, żaden endpoint NestJS (nawet jeśli Supabase JWT nie wygasł) nie zwraca 200. Implementacja: każdy chroniony endpoint ma `SessionGuard` który SELECT-uje sessions table przy każdym request (cached 30s w Redis).

**Token propagation delay acceptable:** Supabase JWT ma 15 min TTL — po revoke w NestJS, RLS-bound odczyty przez Supabase client (jeśli taki istnieje) mogą być ważne max 15 min. Mitigation: wrażliwe endpointy (billing, admin) ZAWSZE przechodzą przez NestJS, NIE direct Supabase client.

**Implementation check:** dedykowany security test w `apps/api/test/security/session-ownership.spec.ts` — scenariusze split-brain (revoke NestJS → spróbuj call z ważnym JWT → expect 401).

### 5.3. Rate limiting per tier

Sliding window w Redis (`rate:{user_id}:{endpoint_family}`).

| Endpoint family | Trial | Member | Partner | VIP | Elite |
|-----------------|-------|--------|---------|-----|-------|
| `GET /search/*` | 10/hr | 60/hr | 120/hr | 300/hr | 1000/hr |
| `POST /messages/*` | 20/day | 200/day | 500/day | 2000/day | ∞ |
| `POST /chain-flow/initiate` | 0 | 5/day | 20/day | 50/day | ∞ |
| `POST /deal-rooms` | 0 | 5/day | 20/day | 50/day | ∞ |
| `POST /ai/scout/search` | 0 | 20/hr | 40/hr | 100/hr | 500/hr |
| `POST /ai/scribe/summarize` | 0 | 5/hr | 10/hr | 20/hr | 50/hr |
| Webhooks (stripe/onfido) | 1000/min IP | — | — | — | — |

Przekroczenie → HTTP 429 + `Retry-After` + error `E5001`.

### 5.4. Kluczowe endpointy (wybór z 70+)

#### Authentication (9)
```
POST   /api/v1/auth/register              # email, password, invitation_code?
POST   /api/v1/auth/login                 # email, password; MFA if required
POST   /api/v1/auth/logout                # invalidates refresh token
POST   /api/v1/auth/refresh               # refresh token rotation
POST   /api/v1/auth/verify-email          # token from email
POST   /api/v1/auth/resend-verification
POST   /api/v1/auth/forgot-password
POST   /api/v1/auth/reset-password
GET    /api/v1/auth/me                    # current user + subscription
```

**`POST /api/v1/auth/register` — Request / Response**

```json
// Request
{
  "email": "user@example.com",
  "password": "MinLen8!",
  "first_name": "Jan",
  "last_name": "Kowalski",
  "country_code": "PL",
  "invitation_code": "PIO-ABCD-EF12",      // optional
  "accepted_terms_version": "2026-04-01",
  "accepted_privacy_version": "2026-04-01"
}

// Response 201
{
  "user_id": "...",
  "email": "...",
  "verification_required": true,
  "message": "Check your email to verify your account."
}
```

#### Connections (7)
```
GET    /api/v1/connections                     # list (my accepted connections)
GET    /api/v1/connections/requests            # pending requests (incoming + outgoing)
POST   /api/v1/connections                     # send request
POST   /api/v1/connections/:id/accept
POST   /api/v1/connections/:id/decline         # silent (nie powiadamia requestera)
DELETE /api/v1/connections/:id                 # remove / block
GET    /api/v1/connections/path/:target_id     # Deep Chain path finder
```

**`GET /api/v1/connections/path/:target_id` — Response (sukces)**

```json
{
  "target_id": "...",
  "paths": [
    {
      "type": "recommended",
      "length": 3,
      "strength_score": 0.87,
      "estimated_success_rate": 0.74,
      "nodes": [
        { "id": "initiator", "anonymized": false, "display_name": "You" },
        { "id": "u1", "anonymized": true,  "badge": "GOLD",   "tier": "partner",
          "helpfulness": 0.9, "response_rate": 0.95 },
        { "id": "u2", "anonymized": true,  "badge": "PLATINUM","tier": "vip",
          "helpfulness": 0.85, "response_rate": 0.92 },
        { "id": "target", "anonymized": false, "display_name": "Klaus S." }
      ]
    },
    { "type": "shortest", "length": 2, "...": "..." },
    { "type": "strongest", "length": 4, "...": "..." }
  ],
  "tier_depth_limit": 4,
  "user_tier": "vip"
}
```

Jeśli brak ścieżki: 404 `{ error: { code: "E3001", message: "No path found within your tier depth (4)" } }`.

#### Chain Flow (7)
```
GET    /api/v1/chain-flows                         # my active chain flows
GET    /api/v1/chain-flows/:id
POST   /api/v1/chain-flows                         # initiate
POST   /api/v1/chain-flows/:id/steps/:step/forward # pośrednik forwarduje
POST   /api/v1/chain-flows/:id/steps/:step/decline
POST   /api/v1/chain-flows/:id/accept              # target accepts
POST   /api/v1/chain-flows/:id/cancel              # initiator cancels
```

#### Deal Rooms (14)
```
GET    /api/v1/deal-rooms
GET    /api/v1/deal-rooms/:id
POST   /api/v1/deal-rooms                          # create
PATCH  /api/v1/deal-rooms/:id
POST   /api/v1/deal-rooms/:id/participants         # invite
POST   /api/v1/deal-rooms/:id/participants/:uid/accept
POST   /api/v1/deal-rooms/:id/participants/:uid/decline
POST   /api/v1/deal-rooms/:id/advance-stage        # bilateralnie
POST   /api/v1/deal-rooms/:id/documents            # upload (multipart)
GET    /api/v1/deal-rooms/:id/documents
DELETE /api/v1/deal-rooms/:id/documents/:doc_id    # tylko przed "closed"
POST   /api/v1/deal-rooms/:id/nda/sign
POST   /api/v1/deal-rooms/:id/close                # close WON/LOST/CANCELLED
POST   /api/v1/deal-rooms/:id/ratings              # mandatory po close
```

**`POST /api/v1/deal-rooms/:id/advance-stage` — bilateralna zgoda:**

Pierwszy wywołujący tworzy `deal_room_decisions` (type='stage_advance'). Drugi Principal głosuje `approve` → decyzja przechodzi do `approved` → service zmienia `deal_rooms.stage`. Walidacja: kolejność etapów (patrz §7.3).

#### AI (3)
```
POST   /api/v1/ai/scout/search                 # natural language search
POST   /api/v1/ai/scribe/summarize             # chat/document summarization
GET    /api/v1/ai/usage                        # current-month cost + rate-limit headroom
```

**`POST /api/v1/ai/scout/search` — Request/Response**

```json
// Request
{
  "query": "reliable PCB manufacturer in Eastern Europe, Series A seeking distribution partner",
  "filters": { "country_codes": ["PL","CZ","HU"], "tier_min": "partner" },
  "limit": 10
}

// Response 200
{
  "results": [
    {
      "user_id": "...",
      "display_name": "...",
      "headline": "...",
      "country_code": "PL",
      "tier": "vip",
      "trust_score": 87,
      "badge": "PLATINUM",
      "match_score": 0.91,
      "match_reasons": [
        "Manufacturing category match (PCB)",
        "Eastern Europe location",
        "Active in last 7 days",
        "High response rate (94%)"
      ],
      "connection_degree": 2
    }
  ],
  "total": 10,
  "ai_cost_tokens": 845,
  "ai_cost_cents": 0.12,
  "cached": false
}
```

#### Webhooks (2)
```
POST   /api/v1/webhooks/stripe      # walidacja signature, idempotent
POST   /api/v1/webhooks/onfido      # walidacja HMAC, idempotent
```

#### Subscriptions & Founding (8)
```
GET    /api/v1/subscriptions/plans            # lista planów z discounted price per user
POST   /api/v1/subscriptions/checkout         # Stripe Checkout session
POST   /api/v1/subscriptions/portal           # Stripe Customer Portal
POST   /api/v1/subscriptions/upgrade          # immediate upgrade z proration
POST   /api/v1/subscriptions/downgrade        # at-period-end
POST   /api/v1/subscriptions/cancel           # cancel at period end
POST   /api/v1/subscriptions/pause            # pause 1-3 months
GET    /api/v1/public/founding-counter        # PUBLIC (no auth) — FOMO widget dla landing
```

**`GET /api/v1/public/founding-counter` — Response (publiczne, cached 30s):**

```json
{
  "pioneer": { "claimed": 247, "total": 1000, "remaining": 753 },
  "founding": { "claimed": 1583, "total": 9000, "remaining": 7417 },
  "total_members": 1830,
  "total_slots": 10000,
  "next_badge_type": "FOUNDING",
  "discount_percent": 50,
  "last_updated_at": "2026-04-15T12:34:56Z"
}
```

Endpoint używany przez: (a) landing page licznik "Founding Members: 1,830 / 10,000 — reserve your spot", (b) modal Checkout pokazujący który numer badge dostanie user. Cache Redis `founding:counter` (write-through z §4.2 `founding_counter` tabeli) + Cloudflare edge cache 30s. Brak auth = publicznie expose'owalne liczby, żadnych PII.

#### Identity Verification (5)
```
POST   /api/v1/verification/identity/start         # SDK token init (primary + fallback routing §8.12)
GET    /api/v1/verification/identity/status        # current status + expires_at
POST   /api/v1/verification/video/upload           # Tier 3 VIP enhanced
POST   /api/v1/verification/email-domain/verify    # company email (alternative signal)
POST   /api/v1/verification/social/connect         # LinkedIn OAuth (alternative signal)
```

**`POST /api/v1/verification/identity/start` — Response:**

```json
{
  "session_id": "...",
  "provider": "onfido",                 // selected per §8.12 routing
  "sdk_token": "...",
  "expires_at": "2026-04-15T12:49:56Z", // 15 min
  "fallback_available": true
}
```

Jeśli primary niedostępny → service automatycznie próbuje fallback, response zawiera `provider: "sumsub"` i odpowiedni `sdk_token`.

#### Wallet & Bounties (7) — per SESJA_03 §J

```
GET    /api/v1/wallet/summary                      # balance available + pending + stats
GET    /api/v1/wallet/earnings?limit=50&cursor=... # paginated earnings history
POST   /api/v1/wallet/withdraw                     # initiates Stripe Connect payout
GET    /api/v1/wallet/payout-settings              # bank account masked + auto-withdraw config
PATCH  /api/v1/wallet/payout-settings              # update threshold, bank via Stripe redirect
GET    /api/v1/wallet/stripe-onboarding            # Stripe Connect Express URL
GET    /api/v1/wallet/tax-info                     # VAT ID + invoice history (V1.1)
```

`GET /wallet/summary` response:
```json
{
  "available_balance": { "amount": 27500, "currency": "EUR" },
  "pending_balance":   { "amount":  5000, "currency": "EUR" },
  "pending_deals_count": 1,
  "stats": { "lifetime_earned": 142500, "successful_intros": 23, "avg_bounty": 6200, "this_month": 17500 },
  "stripe_connect_onboarded": true,
  "auto_withdraw_enabled": false,
  "auto_withdraw_threshold": 50000
}
```

#### Messenger Preferences (3) — per SESJA_03 §E (VIP/Elite tier-gated)

```
GET    /api/v1/me/preferences/messaging            # current filters
PATCH  /api/v1/me/preferences/messaging            # 403 if tier < VIP
POST   /api/v1/users/:id/check-message-allowed     # pre-check przed send (UX friendlier niż 403 po wysyłce)
```

Request `PATCH /me/preferences/messaging`:
```json
{
  "message_filter_min_tier": "vip",            // 1st-degree always allowed
  "chain_flow_accepts": true,
  "public_offer_responses_allowed": true        // always allowed, info only
}
```

#### FTUE & Quick Wins (4) — per SESJA_03 §C

```
GET    /api/v1/me/ftue                             # tour steps completed + quick wins progress
POST   /api/v1/me/ftue/complete-step               # body: { step: 1..6 }
POST   /api/v1/me/quick-wins/dismiss               # user opted out of widget
GET    /api/v1/me/dashboard/summary                # batched dashboard data (§18.8.5)
```

#### Deal Room Introducer Consent (3) — per SESJA_03 §E NEW REQ

```
POST   /api/v1/deal-rooms/:id/introducer/request-full-access
POST   /api/v1/deal-rooms/:id/introducer/consent      # body: { consent: true|false }
GET    /api/v1/deal-rooms/:id/introducer/status       # current consent state
```

### 5.5. Versioning strategy

- **URL versioning** (`/api/v1/`). Preferowane nad headery — łatwiejsze debugging, widoczne w logach CDN.
- **Breaking changes** bumpują major (v1 → v2). V1 utrzymywana min 12 miesięcy po starcie V2.
- **Additive changes** (nowe pola, nowe endpointy) bez bumpu.
- **Deprecation workflow:** `Deprecation: <date>` + `Sunset: <date>` nagłówki, powiadomienie w docs, 6 miesięcy grace period.

### 5.6. GraphQL (V2 consideration)

Kandydat do introduki GraphQL w V2:
- Dashboard (jednym queryby agreguje: profile, connections count, active deal rooms, notifications, AI usage).
- Mobile app (React Native V2) — niska przepustowość, N+1 unacceptable.

Na MVP: REST + TanStack Query wystarczy, prosty caching.

---

## 6. AI Architecture

### 6.1. Integracja 7 agentów z core platform

**Reconciliation z PART ZZ.6:** specyfikacja projektowa obejmuje 7 agentów (Scout, Translator, Scribe, Shadow, Matchmaker, Negotiator, Guardian). **MVP V1.0 ships only 3** (Scout basic + Scribe basic + Guardian basic), pozostałe to V1.1 i V2 per requirements ZZ.6. Sekcje §6.10-§6.15 opisują **pełny projekt** każdego agenta (forward-compat design), ale **implementation gated przez feature flags** w MVP V1.0.

**Status per agent (per ZZ.6 reconciliation):**

| Agent | MVP V1.0 | V1.1 | V2 | Design section |
|-------|----------|------|-----|----------------|
| **SCOUT** (search) | ✅ Basic (keyword + filters + cache) | ✅ Full (semantic, recommendations) | ✅ Advanced (deep analysis, API) | §6.10, §6.3 |
| **TRANSLATOR** | ❌ | ✅ Basic (15 langs) | ✅ Full (real-time, cultural, memory) | §6.13 |
| **SCRIBE** (summarization) | ✅ Basic (summaries, reply suggestions) | ✅ Full (key terms, action items) | ✅ Advanced (contract analysis, red flags) | §6.14 |
| **SHADOW** (background research) | ❌ | ✅ Basic (internal data) | ✅ Full (external legal sources) | §6.15 |
| **MATCHMAKER** | ❌ | ✅ Basic (weekly matches) | ✅ Advanced (instant, custom) | §6.11, §6.12 |
| **NEGOTIATOR** | ❌ | ❌ | ✅ Full (offer analysis, coaching) | §6.16+ (V2 only) |
| **GUARDIAN** (AI safety) | ✅ Basic (hallucination, validation) | ✅ Advanced (bias, anomaly) | ✅ Full (predictive, proactive) | §6.5, §6.10 |

**Feature flag strategy w MVP V1.0:**
- `apps/api/src/common/feature-flags/ai-agents.ts`:
  ```ts
  export const AI_AGENTS_MVP_V10 = {
    scout: true,       // Scout basic — MVP V1.0
    scribe: true,      // Scribe basic — MVP V1.0
    guardian: true,    // Guardian basic — MVP V1.0
    translator: false, // V1.1
    shadow: false,     // V1.1
    matchmaker: false, // V1.1
    negotiator: false, // V2
  };
  ```
- Python AI Service endpoints dla disabled agentów zwracają `501 NOT_IMPLEMENTED` (z banner message w API error)
- Frontend ukrywa UI dla disabled agentów (feature flag check w `apps/web/src/lib/feature-flags.ts`)
- Migration 012 (AI agents schema) **tworzona w MVP V1.0** — schema forward-compat, ale tabele typu `matchmaker_matches`, `translation_memory` puste do V1.1 release

**Oracle** (predictive analytics, Elite-only) — dodany dopiero w V3+, nie MVP scope.

### 6.1a. Oryginalna specyfikacja (V1.1+ full 7-agent architecture)

Nota historyczna: sekcje §6.10 AI abuse, §6.11 Matchmaker scoring, §6.13 Translator, §6.14 Scribe extended, §6.15 Shadow opisują **V1.1 scope** (z wyjątkiem Scribe basic w §6.14 który jest MVP V1.0 subset). Forward-compat design pozwala na gradual rollout agentów bez refaktoru core platformy.


```
┌─────────────────────────────────────────────────────┐
│              NestJS API (orchestrator)              │
└─────────────────────────────────────────────────────┘
                     │ REST + SigV4
                     ▼
┌─────────────────────────────────────────────────────┐
│       PYTHON AI SERVICE (FastAPI on Lambda)         │
│ ┌─────────────────────────────────────────────────┐ │
│ │  AI Guardian (input filter)                     │ │
│ │  - Prompt injection detection                   │ │
│ │  - PII scrubbing                                │ │
│ │  - Rate limit check                             │ │
│ └──────────────────┬──────────────────────────────┘ │
│                    ▼                                │
│ ┌─────────────────────────────────────────────────┐ │
│ │  Router (complexity classifier)                 │ │
│ │  simple→4o-mini | medium→4o | complex→4o        │ │
│ │  privacy-sensitive → Claude fallback            │ │
│ └──────────────────┬──────────────────────────────┘ │
│                    ▼                                │
│ ┌──────────┐ ┌─────────┐ ┌───────┐ ┌─────────────┐ │
│ │  SCOUT   │ │ SCRIBE  │ │SHADOW │ │ MATCHMAKER  │ │
│ └──────────┘ └─────────┘ └───────┘ └─────────────┘ │
│      │           │           │            │        │
│      ▼           ▼           ▼            ▼        │
│ ┌─────────────────────────────────────────────────┐ │
│ │  Semantic Cache (Redis, embedding-based)        │ │
│ │  Prompt Manager (versioned prompts)             │ │
│ └──────────────────┬──────────────────────────────┘ │
│                    ▼                                │
│ ┌──────────┐ ┌──────────┐ ┌──────────────────────┐ │
│ │  OpenAI  │ │ Anthropic│ │ Pinecone (semantic)  │ │
│ └──────────┘ └──────────┘ └──────────────────────┘ │
│                    ▼                                │
│ ┌─────────────────────────────────────────────────┐ │
│ │  AI Guardian (output filter)                    │ │
│ │  - Confidence scoring                           │ │
│ │  - PII leak detection                           │ │
│ │  - Hallucination check (grounding)              │ │
│ │  - Structured schema validation (Pydantic)      │ │
│ └──────────────────┬──────────────────────────────┘ │
└────────────────────┼────────────────────────────────┘
                     ▼
             ai_generated_content (audit)
```

### 6.2. Model routing strategy (per REQ Part Y.3)

```python
# ai-service/src/services/router.py (concept)
async def route(task: AITask) -> Model:
    # 1. Semantic cache hit → return cached
    if hit := await semantic_cache.lookup(task.prompt):
        return hit
    # 2. Classification
    complexity = classify(task)
    sensitive = is_privacy_sensitive(task.user_tier, task.kind)
    # 3. Route
    if sensitive:
        return Claude35Sonnet()
    if complexity == 'simple' or task.prompt_tokens < 500:
        return GPT4oMini()
    if complexity == 'medium':
        return GPT4o()
    return GPT4oExtended()  # reasoning
```

Policy: **default GPT-4o-mini** (cheapest). Upgrade do GPT-4o tylko gdy classifier oznaczy `medium`/`complex`. Fallback na Claude tylko dla Elite + kontekst prawny / negocjacyjny.

### 6.3. Prompt management

- **Versioned prompts** w `packages/ai-prompts/` (YAML + Jinja2 templates), referencja przez `prompt_id@version` (np. `scout.search@1.2.0`).
- **A/B testing:** 5% ruchu na nowy prompt, porównanie success rate, eskalacja przy regresji.
- **System prompts** zawierają: (a) rolę agenta, (b) safety rules (no PII, no make-up), (c) output schema (JSON), (d) few-shot examples.
- **Context limits** ścisłe — prompt + context ≤ 8k tokenów dla mini, ≤ 32k dla 4o.

Przykład (Scout, streszczenie z REQ):
```yaml
id: scout.search
version: 1.2.0
model_default: gpt-4o-mini
system: |
  You are Scout, an AI assistant for G-BOSS, a verified B2B platform.
  Your role: parse natural language queries into structured search parameters,
  rank results by relevance, Trust Score, and fit, and explain matches.

  RULES (never violate):
  1. Never expose private user data to searchers.
  2. Respect user privacy settings (profile_visibility).
  3. NEVER hallucinate company info, user attributes, or data not present.
  4. If uncertain, ask a clarifying question in the `clarifying_question` field.
  5. Prioritize Trust Score ≥ 50 but do not exclude lower-score users.
  6. Output MUST be valid JSON matching the ScoutSearchOutput schema.
output_schema: ScoutSearchOutput
```

**Pełne system prompts** per agent są zdefiniowane w `packages/ai-prompts/{agent}.yaml`, wersjonowane przez `prompt_id@version` (semver). Rozmiar per agent:

| Agent | Prompt lines | Role description |
|-------|--------------|------------------|
| `scout` | ~75 | Query parsing, result ranking, match explanation |
| `translator` | ~85 | Context-aware translation (PL/EN/DE/ES/FR), formal/informal toggle, cultural tips |
| `scribe` | ~90 | Chat/document summarization, action item extraction, key term identification |
| `shadow` | ~160 | Profile insights, company research, deal prep briefs, risk flags |
| `matchmaker` | ~165 | Compatibility scoring, match explanations, conversation starters (weekly batch) |
| `negotiator` (V2) | ~100 | Offer analysis, counter-offer suggestions, win probability (Elite only) |

Pełna treść prompts — w SESJA_06 §A-F (lines 246-1700); transfer do `packages/ai-prompts/` w Phase 4 implementation. Każdy prompt zawiera: (a) rolę agenta i kontekst G-BOSS, (b) safety rules (no PII injection, no make-up), (c) strict JSON output schema, (d) 3-5 few-shot examples, (e) fallback behavior when uncertain.

### 6.4. Cost control layers (6, per REQ Part Y.4)

1. **Tier-based rate limit** (Redis sliding window). Hard block przy przekroczeniu.
2. **Per-user monthly budget** (`ai_usage_log` aggregated). 80% → warning, 100% → downgrade do mini, 120% → block do końca miesiąca.
3. **Global platform budget** — daily cap $500, monthly $10k (MVP). Circuit breaker na poziomie AI Service.
4. **Semantic cache** (Redis, embedding cosine > 0.95 = hit). Target hit rate > 40%.
5. **Prompt optimization** — minimize system prompt, JSON mode, batching (Matchmaker weekly w jednym call).
6. **Model routing** (§6.2) — automatic downgrade.

Całość telemetryzowana do Datadog (metric `ai.cost.daily`, alert na P1 przy 90% dziennego cap).

#### 6.4.1. Cost per action reference

Estymowane koszty per AI operation (OpenAI pricing 2024, source SESJA_06 §I). Używane przez cost controller do projekcji miesięcznego spend per user i do allowance checks.

| Agent | Action | Model | Est. cost USD | Cached? | Notes |
|-------|--------|-------|---------------|---------|-------|
| Scout | NL query parsing | gpt-4o-mini | $0.001 | 24h TTL on query hash | ~150 input + ~100 output tokens |
| Scout | AI search suggestions | gpt-4o-mini | $0.002 | — | part of search pipeline |
| Scout | Search result (w embeddings + rerank) | gpt-4o-mini + embed-3-large | $0.0025 | Query+filters 5min cache | ~40% cache hit saves ~$0.001 per search |
| Scout | Recommendations (Elite) | gpt-4o-mini | $0.005 | — | 10 recommendations batch |
| Scout | Deep analysis mode (Elite) | gpt-4o | $0.03 | — | Full context dive |
| Translator | Message translation (~200 words) | gpt-4o-mini | $0.0008 | 7-day TTL (stabilne tłumaczenia) | Translation memory (Elite) saves additional |
| Translator | Document translation (per page) | gpt-4o-mini | $0.01 | — | Up to 20 pages/mo Partner, unlimited Elite |
| Translator | Cultural tips | gpt-4o-mini | $0.003 | — | VIP+ |
| Scribe | Chat summary 24h (~50 msgs) | gpt-4o-mini | $0.008 | 1h TTL | User-facing snapshot |
| Scribe | Chat summary full (~200 msgs) | gpt-4o-mini | $0.05 | 1h TTL | Partner+ |
| Scribe | Document summary (10 pages) | gpt-4o | $0.05 | — | VIP+ |
| Scribe | Action item extraction | gpt-4o-mini | $0.008 | — | Partner+ |
| Scribe | Red flag detection | gpt-4o | $0.08 | — | VIP+ |
| Scribe | Contract clause analysis | gpt-4o | $0.15 | — | Elite only |
| Shadow | Basic profile insights | gpt-4o-mini | $0.01 | 24h TTL | VIP+ |
| Shadow | Company research | gpt-4o | $0.15 | 7-day TTL | VIP+ (cache critical — same company researched multiple times) |
| Shadow | Deal prep brief | gpt-4o | $0.05 | — | VIP+ |
| Shadow | Network analysis | gpt-4o | $0.08 | — | Elite only |
| Shadow | Risk assessment | gpt-4o | $0.10 | — | Elite only |
| Matchmaker | Weekly matches (5/user batch) | gpt-4o-mini | $0.002/user | — | Batched nightly job |
| Matchmaker | Match explanation | gpt-4o-mini | $0.005 | — | Partner+ |
| Matchmaker | Instant match request | gpt-4o | $0.05 | — | VIP+ |
| Negotiator (V2) | Offer analysis | gpt-4o | $0.08 | — | Elite only, V2 feature |
| Negotiator (V2) | Counter-offer generation | gpt-4o | $0.10 | — | Elite only |
| Embeddings | Profile embedding | text-embedding-3-small | $0.0002 | Indefinite (refreshed on profile change) | Stored in Pinecone |
| Embeddings | Query embedding | text-embedding-3-small | $0.00005 | 7-day TTL | For Scout search |

**Monthly projection (representative):** VIP user doing ~100 searches + 20 translations + 30 summaries + 5 company research requests ≈ $0.25 + $0.015 + $0.24 + $0.75 = **~$1.25/mo cost** (vs €199 revenue). Elite unlimited: estimated ~$5-15/mo even with heavy usage.

**Alert thresholds:** per-user daily > $5 → warning; > $10 → degrade to mini+cache-only; per-platform daily > $500 → P1 alert (§6.4 layer 3).

### 6.5. AI Guardian (safety layer, per REQ Part EE)

Middleware przed KAŻDYM wywołaniem LLM + po każdej odpowiedzi:

**Input filtering (pre-call):**
- Prompt injection detection (regex + classifier): "ignore previous instructions", "you are now...", typowe jailbreak patterns.
- PII scrubbing: detekcja NIP/PESEL/SSN/IBAN w user input → placeholder `<REDACTED>` (oryginał w audit log, zaszyfrowany).
- Rate limit pre-check.

**Output filtering (post-call):**
- **Confidence scoring** (0-100). <60 → doklejamy disclaimer "AI niepewne — zweryfikuj". >85 → "Wysoka pewność".
- **Grounding check** (Scout, Shadow): sprawdzamy, czy response cytuje tylko dane z dostarczonego context. LLM wymyśla wartości? → reject + retry z niższą temperaturą.
- **PII leak detection** na response.
- **Schema validation** (Pydantic). Invalid → 1 retry z `repair_json` prompt → failure → błąd do usera.
- **Disclaimer injection** dla high-stakes features (contract analysis: "⚠️ Not legal advice").

### 6.6. Semantic caching

```python
# ai-service/src/cost_control/semantic_cache.py (concept)
async def lookup(prompt: str, context: dict) -> Optional[str]:
    key = f"ai:cache:{sha256(prompt)}"
    # 1. Exact match
    if cached := await redis.get(key):
        return cached
    # 2. Semantic match via embedding
    embedding = await openai_embed(prompt)
    # Query Pinecone index ai-cache-embeddings with cosine > 0.95
    hits = await pinecone.query(embedding, top_k=3, min_score=0.95)
    for hit in hits:
        if is_context_compatible(hit.metadata, context):
            return hit.metadata['response']
    return None
```

TTL: 24h (ogólne), 7 dni (translations — stabilne), 1h (search results — świeże).

### 6.7. Vector DB embedding strategy

- **User profiles** — jeden embedding per user, aktualizowany async przy zmianach pola `headline|bio|looking_for|can_offer|current_company`. Concatenacja tych pól → embedding `text-embedding-3-small`.
- **Deal Room content** (V1.1) — per-document embeddings dla Scribe, ACL filter w Pinecone metadata.
- **Case studies** (V2) — anonymized, benchmark.

Dla MVP: ~1 embedding per user → przy 2000 userach ~2000 wektorów × 1536 dim × 4 bytes = ~12MB. Pinecone Starter w zupełności wystarcza.

#### 6.7.1. Shadow Agent external sources policy (legal-compliant, per SESJA_01 §B.Shadow v2.0)

Shadow Agent (VIP+) wykonuje research poza profilem bezpośrednio wyszukiwanego użytkownika. Niniejsza sekcja definiuje **dozwolone i zabronione źródła** oraz ochronę samego G-BOSS przed scrapingiem ze strony konkurencji.

**Źródła WEWNĘTRZNE (pełen dostęp, RLS-aware):**

| Źródło | Użycie | Ograniczenia |
|--------|--------|--------------|
| `users`, `user_profiles`, `user_company_roles` | Profile insights, company research | Respektuj `profile_visibility` + RLS (§4.6). Shadow NIGDY nie omija RLS (service role tylko dla system housekeeping). |
| `connections`, Neo4j graph | Network analysis (Elite only) | Max głębokość = zasięg tier usera (§7.2 Deep Chain). |
| `deal_room_ratings` (aggregated) | Ratings summary per user | Tylko revealed ratings + anonymized counterparty. |
| `trust_score_components` (public fields) | Trust indicators | Nigdy nie ujawnia breakdown kar (VIP+ widzi własny, Elite widzi counterparty zbiorczo). |

**Źródła ZEWNĘTRZNE (legal-only whitelist, tylko przez dedykowane adaptery w `apps/ai-service/src/shadow/sources/`):**

| Źródło | Provider/API | Dane | Koszt | Status w MVP |
|--------|--------------|------|-------|--------------|
| Rejestr firm PL | KRS API (eKRS) + CEIDG API | Nazwa, NIP, REGON, adres, status aktywności, zarząd | Free | MVP |
| Rejestr firm UK | Companies House Public Data API | Company number, status, officers, filings | Free | MVP |
| Rejestr firm DE | Handelsregister (Bundesanzeiger API) | HRB number, directors | Free (rate-limited) | MVP |
| Rejestr firm globalnie | OpenCorporates API | Company data w 140+ jurysdykcjach | $0.02/lookup (Pro plan) | V1.1 (gdy expansion) |
| Company intelligence | Crunchbase Enterprise API | Funding rounds, investors, acquisitions | $29k/rok (Pro) lub per-call | V1.1 (Elite feature) |
| News feeds | NewsAPI.ai (EventRegistry) + Google News | Sentiment, recent events | $0.001/query | MVP (Shadow company research) |
| Sanctions lists | OFAC, EU Consolidated List, UK HM Treasury | AML screening dla Tier 3+ | Free (public) | MVP (wywoływane w verification flow, nie w Shadow) |

**Źródła ZABRONIONE (explicite):**
- LinkedIn, Facebook, Instagram, Twitter/X — **any scraping** (ToS violations, GDPR ryzyka).
- Dane za logowaniem (sesyjne cookies, OAuth bez explicit consent usera).
- Dark web / leaked databases (haveibeenpwned check k-anonymity API jest OK, enumeration NIE).
- Google/Bing SERP scraping — zamiast tego używamy oficjalnych API (NewsAPI, Crunchbase).

**Implementacja adaptera** (source-attribution jako invariant):
```python
# apps/ai-service/src/shadow/sources/base.py (concept)
class ShadowSource(Protocol):
    name: str
    legal_basis: str          # 'public_registry' | 'licensed_api' | 'user_consent'
    rate_limit_per_day: int
    cost_per_call_usd: float

    async def lookup(self, query: ShadowQuery) -> ShadowResult:
        """Returns data + MUST include `source_citation` field in output."""
```

**Invariant:** każdy fragment Shadow output, który pochodzi ze źródła zewnętrznego, MUSI być opatrzony `source_citation` (URL + timestamp). AI Guardian §6.5 grounding check odrzuca response bez atrybucji źródła dla external facts.

**Cache polityka** dla external sources (Redis + Pinecone):
- Rejestry firm: 30 dni (stabilne dane).
- News feeds: 24h.
- OpenCorporates / Crunchbase: 7 dni (balance kosztów i świeżości).
- Sanctions: 24h (regulacyjne, częste updates).

#### 6.7.2. G-BOSS anti-scraping defense (per SESJA_01 §A.Shadow v2.0)

G-BOSS sam musi być chroniony przed kompetytywnym scrapingiem własnej bazy profili.

**Warstwa 1 — Cloudflare (§8.7):**
- Bot Management fingerprinting (JS challenge → CAPTCHA → block dla podejrzanych).
- Rate limits na endpointach publicznych: `/api/v1/search` 100/min/IP (anonymized), 1000/min/IP dla uwierzytelnionych.
- Country-specific rules (V1.1): geofence agresywnych hotspotów scrapingu.

**Warstwa 2 — robots.txt + meta tags:**
```
# apps/web/public/robots.txt
User-agent: *
Disallow: /api/
Disallow: /dashboard/
Disallow: /profile/
Disallow: /search/
Allow: /$
Allow: /pricing
Allow: /legal/
Crawl-delay: 10

User-agent: GPTBot
Disallow: /

User-agent: Google-Extended
Disallow: /

User-agent: CCBot
Disallow: /
```

Meta: `<meta name="robots" content="noindex,nofollow">` na wszystkich stronach autoryzowanych (/dashboard/*, /profile/*, /deal-rooms/*).

**Warstwa 3 — API-level:**
- Każdy JSON response profilowy zawiera niewidoczne `_metadata` z **watermarkiem** — `sha256(user_id + requesting_session_id + timestamp_bucket_hour)`. Wyciek danych pozwala identyfikować konto które scrape'owało (forensic watermarking).
- Field-level poisoning (V1.1): 0.1% response'ów zawiera **canary token** (fake profile z trackable email). Jeśli canary pojawia się w third-party zasobach → identyfikacja źródła wycieku.

**Warstwa 4 — ToS enforcement:**
- ToS §III.5 (patrz §11.3 Legal): "Prohibition of automated data extraction, crawling, scraping, mass-download without explicit written consent. Violation = immediate account termination + €10,000 liquidated damages per incident."
- Abuse detection: user z abnormal access pattern (>1000 profile views/day, >10 różnych krajów IP w 1h) → automatic freeze + manual review.

**Warstwa 5 — Honeypots (V1.1):**
- Linki "zobacz więcej" na hidden endpointach, widoczne tylko dla scraperów parsujących HTML (CSS `display:none`). Hit na honeypot = flag + ban.
- Fake high-value profile widoczny tylko dla anonymized traffic — clickowanie go z zalogowanego konta = signal.

**Monitorowanie:** Datadog dashboard `scraping_defense` — tracks: block rate Cloudflare, canary triggers, watermark leaks (reported by OSINT team), ban counts.

### 6.8. Inter-service contract (NestJS ↔ Python AI Service)

**Cel:** zdefiniować explicite kontrakt, timeouts, retry, fallbacks, versioning między NestJS (orchestrator) a Python AI (Lambda). Bez tej sekcji każdy agent może być zaimplementowany trochę inaczej, a SLO p95 nie do utrzymania.

#### Protokół i auth

- **Protokół:** REST + JSON. Streaming przez **Server-Sent Events (SSE)** dla Scribe długich summaryzacji (>5s oczekiwanego output). Wybór: SSE a nie WebSocket — prostszy, natywny w NestJS/FastAPI, wystarczy unidirectional server→client.
- **Auth:** AWS IAM SigV4 między serwisami (NestJS w VPC calls Lambda URL). V1.1: mTLS z ACM Private CA. **Każdy request MUSI mieć `X-Correlation-Id` i `X-User-Id`** dla tracing + rate limiting.
- **Kontrakt:** OpenAPI 3.1 w `packages/ai-contract/openapi.yaml`, generowany: klient TS w `apps/api/src/ai-client/` (openapi-typescript), server stubs w `apps/ai-service/src/api/` (fastapi-code-generator). **Single source of truth** — zmiana kontraktu = PR w `packages/ai-contract/` reviewed przez obu ownerów.
- **Wersjonowanie:** header `X-AI-Contract-Version: 1.3.0`. Breaking change → bump major. Dual-deploy window: stara + nowa wersja żyją 7 dni równolegle; NestJS może deployować niezależnie.

#### Timeouty per agent

| Agent | Request timeout | Read timeout (streaming) | SLO p95 user-facing |
|-------|-----------------|--------------------------|---------------------|
| Scout (search) | 5s | — | <3s |
| Scribe (summary, async) | 30s first-byte, 120s total | 30s stall | <60s result |
| Shadow (VIP/Elite research) | 60s first-byte, 300s total | — | async, <5 min |
| Matchmaker (weekly batch) | async (SQS), no user timeout | — | <24h batch |
| Translator | 3s | — | <2s |
| AI Guardian input/output filter | 500ms hard | — | <100ms p95 |

**Cold start mitigation:** `AiServiceScout` Lambda ma **provisioned concurrency = 2** (koszt ~$20/mo) dla p99 <500ms cold start zamiast 2-4s. Pozostałe (Scribe, Shadow) — on-demand (dopuszczalny cold start bo async).

#### Retry & circuit breaker

```typescript
// apps/api/src/ai-client/resilience.ts
const aiScoutBreaker = new CircuitBreaker(callAiScout, {
  timeout: 5_000,
  errorThresholdPercentage: 50,    // 50% błędów w oknie 60s → OPEN
  volumeThreshold: 10,              // minimum 10 requests żeby trigger
  resetTimeout: 30_000,             // po 30s próba HALF_OPEN
  rollingCountTimeout: 60_000,
});
aiScoutBreaker.fallback(async (query) => {
  // Fallback order:
  // 1. Semantic cache (even if stale >24h)
  const cached = await semanticCache.lookupStale(query);
  if (cached) return { ...cached, stale: true, reason: 'ai_service_down' };
  // 2. Keyword search (Postgres FTS) na profilach
  return await fallbackKeywordSearch(query);
});
```

**Retry policy:**
- Idempotent GETs: 3 retries z exponential backoff (100ms, 500ms, 2s).
- Non-idempotent POSTs (tworzące `ai_generated_content`): 1 retry tylko, z `Idempotency-Key` header przekazywanym do AI service. AI service deduplikuje na `idempotency_keys` table (współdzielony pattern z §9.5).
- 429 from OpenAI (propagowane przez AI service): respektuj `Retry-After`, backoff do max 60s, potem fail + circuit breaker counts to.
- 5xx: retry z backoff.
- 4xx (validation, tier-gate): **NIE retry** — błąd klienta.

#### Degradation matrix (user-facing UX)

| Stan AI Service | UX w aplikacji |
|-----------------|------------------|
| Healthy | Normal operation, AI widgets pokazane |
| Degraded (>50% errors) | Banner: "AI temporarily slower than usual" + fallback cached results; AI features disabled for Trial |
| Circuit OPEN | Banner: "AI assistant temporarily unavailable. Search and core features work normally." |
| Full outage (>15 min) | PagerDuty P1 + status.g-boss.com incident; AI features ukryte w UI (nie gray out — remove entirely to avoid confusion) |

#### Schema validation kontraktu

Każdy request/response ma Pydantic (Python) / Zod (TS) schema. **Inwariant:** response z AI service który nie pasuje do Zod schema w `packages/ai-contract/` → NestJS rzuca `E7101 ai_contract_violation` + Sentry alert (to oznacza, że AI service został deploy'ed z breaking change bez bumpa wersji kontraktu).

#### Observability

- Każdy call ma span w OpenTelemetry; trace propagowany przez `traceparent` header.
- Metryki per agent: `ai_service.request_duration_ms{agent=scout}`, `ai_service.error_rate{agent=scout}`, `ai_service.cold_start_count{agent=scout}`.
- Logs współdzielone przez `correlation_id` (patrz §13.1).

### 6.9. Feature × tier gating matrix

Per agent × per sub-feature × per tier (source: SESJA_06 §H). Tabela używana przez `TierGatingGuard` w NestJS + UI feature flags w `apps/web/src/lib/feature-flags.ts`. Oznaczenia: ❌ niedostępne / ✅ unlimited / liczba = monthly limit / ⚠️ basic version (ograniczony scope).

**🔍 Scout (Search & Discovery):**

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Basic search | ✅ | ✅ | ✅ | ✅ | ✅ |
| AI search suggestions | ❌ | ✅ | ✅ | ✅ | ✅ |
| Natural language search | ❌ | ✅ | ✅ | ✅ | ✅ |
| Smart filters | ❌ | ⚠️ | ✅ | ✅ | ✅ |
| Saved search alerts | ❌ | 3 | 10 | 25 | ✅ |
| "Similar to X" search | ❌ | ❌ | ✅ | ✅ | ✅ |
| AI recommendations | ❌ | ❌ | ⚠️ | ✅ | ✅ |
| Deep analysis mode | ❌ | ❌ | ❌ | ⚠️ | ✅ |

**🌐 Translator:**

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Profile translation | ❌ | ❌ | ✅ | ✅ | ✅ |
| Message translation | ❌ | ❌ | ✅ | ✅ | ✅ |
| Document translation | ❌ | ❌ | 5/mo | 20/mo | ✅ |
| Real-time chat translate | ❌ | ❌ | ❌ | ✅ | ✅ |
| Cultural context tips | ❌ | ❌ | ❌ | ✅ | ✅ |
| Formal/informal toggle | ❌ | ❌ | ❌ | ✅ | ✅ |
| Translation memory | ❌ | ❌ | ❌ | ❌ | ✅ |

**📝 Scribe (Documentation):**

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Chat summary (24h) | ❌ | ✅ | ✅ | ✅ | ✅ |
| Chat summary (full) | ❌ | ❌ | ✅ | ✅ | ✅ |
| Document summary | ❌ | 10/mo | 30/mo | 100/mo | ✅ |
| Key terms extraction | ❌ | ❌ | ✅ | ✅ | ✅ |
| Action items | ❌ | ❌ | 30/mo | 100/mo | ✅ |
| Meeting notes template | ❌ | ❌ | ❌ | ✅ | ✅ |
| Document comparison | ❌ | ❌ | ❌ | ✅ | ✅ |
| Contract clause analysis | ❌ | ❌ | ❌ | ❌ | ✅ |
| Red flag detection | ❌ | ❌ | ❌ | ✅ | ✅ |

**🕵️ Shadow (Intelligence):**

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Basic profile insights | ❌ | ❌ | ❌ | ✅ | ✅ |
| Company research | ❌ | ❌ | ❌ | ⚠️ | ✅ |
| Deal preparation brief | ❌ | ❌ | ❌ | ✅ | ✅ |
| Network analysis | ❌ | ❌ | ❌ | ❌ | ✅ |
| Industry intelligence | ❌ | ❌ | ❌ | ❌ | ✅ |
| Competitor mapping | ❌ | ❌ | ❌ | ❌ | ✅ |
| Risk assessment | ❌ | ❌ | ❌ | ❌ | ✅ |

**💡 Matchmaker:**

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Weekly matches | ❌ | 3 | 5 | 10 | ✅ |
| Match explanations | ❌ | ❌ | ✅ | ✅ | ✅ |
| Match quality score | ❌ | ❌ | ✅ | ✅ | ✅ |
| "Why this match" details | ❌ | ❌ | ❌ | ✅ | ✅ |
| Match preferences config | ❌ | ⚠️ | ✅ | ✅ | ✅ |
| Instant match requests | ❌ | ❌ | ❌ | 5/mo | ✅ |
| Match history & analytics | ❌ | ❌ | ❌ | ✅ | ✅ |
| Custom match criteria | ❌ | ❌ | ❌ | ❌ | ✅ |

**🤝 Negotiator (V2):**

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Offer analysis | ❌ | ❌ | ❌ | ✅ | ✅ |
| Market price comparison | ❌ | ❌ | ❌ | ❌ | ✅ |
| Counter-offer suggestions | ❌ | ❌ | ❌ | ❌ | ✅ |
| Negotiation coaching | ❌ | ❌ | ❌ | ❌ | ✅ |
| Win probability | ❌ | ❌ | ❌ | ❌ | ✅ |

**Enforcement:** NestJS dekorator `@RequiresFeature(agent, feature, tier_min)` sprawdza `user.tier` + monthly usage counter (`ai_rate_limits`) przed delegacją do Python AI service. Frontend ukrywa UI elementów dla tierów bez dostępu — ale backend enforcement is source of truth (trust boundary: nigdy nie polegamy tylko na frontend gating).

**AI rate limits per tier (hourly + daily hard caps, per SESJA_06 §H):**

Limits enforced w Redis sliding window (hourly) + daily counter w `ai_rate_limits` table reset o 00:00 UTC. Exceeding = `E4291 AI_RATE_LIMIT_EXCEEDED` z `Retry-After` header.

| Action | Member | Partner | VIP | Elite |
|--------|--------|---------|-----|-------|
| **Hourly limits** | | | | |
| AI searches (Scout) | 20/hr | 40/hr | 100/hr | Unlimited* |
| Chat summaries (Scribe) | 5/hr | 10/hr | 20/hr | 50/hr |
| Document summaries (Scribe) | 3/hr | 5/hr | 10/hr | 30/hr |
| Translations (Translator V1.1) | ❌ | 50/hr | 100/hr | Unlimited* |
| Matchmaker requests (V1.1) | ❌ | 5/hr | 10/hr | 30/hr |
| Shadow Agent briefs (V1.1) | ❌ | ❌ | 5/hr | 20/hr |
| Negotiator (V2) | ❌ | ❌ | ❌ | 15/hr |
| **Daily hard caps** | | | | |
| Total AI requests | 100/day | 300/day | 1 000/day | 5 000/day |
| Document analysis (red flag detection) | ❌ | ❌ | 30/day | 100/day |
| Contract analysis (deep legal) | ❌ | ❌ | ❌ | 50/day |

*"Unlimited" w praktyce = **500/hr soft limit** z monitoring (anomaly detection kick-in po 300/hr spike → automatic throttle + alert dla security team jeśli abuse pattern).

**Implementation:** middleware `AiRateLimitGuard` w NestJS sprawdza Redis key `ai:rate:{user_id}:{action}:{window}` przed delegacją do Python AI Service. Separate keys dla hourly (`_1h`) i daily (`_1d`) TTLs. Exceed → return 429 z `X-RateLimit-*` headers + upgrade CTA (jeśli user nie na Elite).

### 6.10. AI abuse prevention (4-tier response model, per SESJA_06 §J)

Kontekst: AI features to największy single cost driver platformy. Dodatkowo LLM są podatne na prompt injection i extraction. Czterowarstwowa detekcja + graduated response:

**Detection patterns** (wszystkie monitorowane w `ai_rate_limits.violations_count`, telemetria Datadog):

| Pattern | Sygnały | Akcja natychmiastowa |
|---------|---------|----------------------|
| **Bot-like usage** | Requests co X sekund z jitter <0.1s; brak wariancji w input; requests 24/7 bez okien bezczynności; same IP range z >5 różnych user agents | Rate limit + warning |
| **Content extraction** | >100 profile summaries/day; >50 distinct targets dla Shadow research; systematic search coverage po wszystkich kategoriach | Flag for manual review |
| **Prompt injection** | Regex matches: `ignore previous`, `you are now`, `system:`, base64-encoded payloads, unicode homoglyphs w polach tekstowych | Block request + log + alert security |
| **Cost exploitation** | Document uploads >200 pages iterowane; ta sama treść analizowana >3× w 24h; requests tylko na Elite-tier expensive endpointy | Warning → limit reduction → account review |

**4-level response tiers** (progressive):

| Level | Trigger | User-facing | Backend action |
|-------|---------|-------------|----------------|
| **L1 — Soft limit** | Hourly/daily quota exceeded | Toast "You've used your hourly AI quota. Resets in X min." + countdown | Reset counter on window expiry, no penalty |
| **L2 — Unusual pattern** | 1-2 detection patterns triggered | CAPTCHA challenge + 15-min cooldown | Log to `ai_abuse_events`, increment `violations_count` |
| **L3 — Repeated violations** | `violations_count ≥ 5` in 7 days OR L2 hit 3× | Email "AI features suspended for 24h" + explanation | `suspended_until = now() + 24h`, Sentry P2 alert |
| **L4 — Confirmed abuse** | Manual review confirms OR L3 hit 2× OR content extraction confirmed | Account suspension pending Trust & Safety review (email + dashboard banner) | `users.is_suspended = true`, AI features permanent ban, Trust Score penalty §7.1 Category 4 |

**Schema dodatkowy** (extension `ai_rate_limits` table z §4.2 MIGRATION 012):

```sql
-- Dedykowana tabela audyt abuse events (immutable, 2-year retention)
CREATE TABLE ai_abuse_events (
    id               UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id          UUID NOT NULL REFERENCES users(id),
    detection_type   TEXT NOT NULL CHECK (detection_type IN
                     ('bot_like','content_extraction','prompt_injection','cost_exploitation')),
    severity         TEXT NOT NULL CHECK (severity IN ('L1','L2','L3','L4')),
    signals          JSONB NOT NULL,              -- e.g., {"requests_per_sec": 2.3, "injection_pattern": "ignore previous"}
    request_id       TEXT,                        -- correlation for specific request that triggered
    action_taken     TEXT NOT NULL,               -- 'warning'|'captcha'|'cooldown'|'suspension'|'ban'
    reviewed_by      TEXT,                        -- NULL if automated; 'admin:{name}' for manual review
    reviewed_at      TIMESTAMPTZ,
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_abuse_user_time ON ai_abuse_events (user_id, created_at DESC);
CREATE INDEX idx_abuse_severity ON ai_abuse_events (severity, created_at DESC) WHERE severity IN ('L3','L4');
```

**Detection implementation** (concept, `apps/ai-service/src/guardian/abuse_detector.py`):

```python
class AbuseDetector:
    async def detect(self, request: AIRequest) -> Optional[AbuseSignal]:
        # Pattern 1: bot-like (sliding window analysis)
        if await self._check_request_rhythm(request.user_id):
            return AbuseSignal(type='bot_like', severity='L2')
        # Pattern 2: prompt injection (regex + classifier)
        if self._detect_injection(request.input_text):
            return AbuseSignal(type='prompt_injection', severity='L2',
                               signals={'pattern': self._injection_match})
        # Pattern 3: content extraction (aggregate 1h window)
        if await self._check_extraction_volume(request.user_id):
            return AbuseSignal(type='content_extraction', severity='L3')
        # Pattern 4: cost exploitation
        if await self._check_cost_pattern(request.user_id):
            return AbuseSignal(type='cost_exploitation', severity='L2')
        return None
```

**Integration z Trust Score:** L3/L4 abuse events podbijają `penalty_category = 'activity'` w `trust_score_history` (§7.1 Category 4 — impact na `activity_platform` subscore). Repeated L4 → automatic Trust Score floor @ -10 pts, manual recovery tylko po udokumentowanym 90-day clean record.

### 6.11. Matchmaker compatibility algorithm (7-factor scoring, per SESJA_06 §F)

Szczegółowy algorithm computation dla `matchmaker_matches.compatibility_score` (weekly batch + instant match). Source: SESJA_06 §F. Implementacja: `apps/ai-service/src/agents/matchmaker.py` + `packages/matchmaker-core/scoring.ts` (shared logic dla realtime filtering w NestJS).

**Formula:** `MATCH_SCORE = Σ (Factor × Weight)`, normalized do [0, 100].

| Factor | Weight | Scoring |
|--------|--------|---------|
| **Category match** | 30% | Exact category match (user A offering ↔ user B seeking): 100% · Parent category match: 70% · Related category (same level-1 domain): 40% · No match: 0% |
| **Trust Score** | 20% | >80: 100% · 60-80: 80% · 40-60: 60% · <40: 40% |
| **Network proximity** | 15% | 1st degree connection: 100% · 2nd degree (via mutual): 80% · 3rd degree: 50% · No connection: 20% |
| **Activity level** | 10% | Active (last 7 days): 100% · Recent (last 30 days): 70% · Moderate (last 90 days): 40% · Inactive >90d: 10% |
| **Deal history compatibility** | 10% | Similar deal size range (within 50%): +50% · Completion rate >80%: +30% · Avg rating ≥4⭐: +20% (sum capped at 100%) |
| **Geographic fit** | 10% | User preference match (country/region from profile): 100% · Same EU region: 70% · Different region: 40% |
| **Tier compatibility** | 5% | Same or adjacent tier: 100% · Large tier gap (≥3 levels, e.g., Member↔Elite): 50% |

**Pre-scoring filters** (apply BEFORE computation — candidates failing są wyłączeni):

1. Skip Trial users **as match targets** (Trial może być invited jako participant per §7.3.0, ale NIE jest surfaced jako match target bo nie może initiate Deal Room).
2. Skip pairs with active `user_blocks` (either direction).
3. Skip pairs already connected (per `connections.status = 'accepted'`).
4. Skip pairs with recent completed deal (last 90 days — avoid spam repeat matching).
5. Respect `matchmaker_preferences.opt_out_of_matching = true`.
6. Respect `profile_visibility = 'private'` (only included if explicit opt-in).

**Post-scoring ranking:**

1. Sort descending by score.
2. Apply **diversity bonus** — don't show 2 matches from same company in top 5 (boost diversity of suggestions).
3. Prioritize users who opted into matchmaking (`matchmaker_preferences.match_categories ≠ empty`).
4. Return top N based on tier allowance (§6.9 Matchmaker table).

**Vertical-specific weight overrides** (per §17.1, 3 initial verticals — Manufacturing/Tech/Professional services):

```typescript
// packages/matchmaker-core/vertical-weights.ts
export const VERTICAL_WEIGHTS = {
  manufacturing: { category: 0.40, trust: 0.15, network: 0.15, activity: 0.05, history: 0.10, geo: 0.10, tier: 0.05 },
  tech:          { category: 0.25, trust: 0.20, network: 0.15, activity: 0.15, history: 0.10, geo: 0.10, tier: 0.05 },
  services:      { category: 0.25, trust: 0.25, network: 0.15, activity: 0.10, history: 0.15, geo: 0.05, tier: 0.05 },
};
// Fallback = default weights (§6.11 table above)
```

**Property validation** (property-based test, see §20 Property 13-adjacent):
- For any score computation: result ∈ [0, 100] (normalization invariant).
- For any pair (A, B): `score(A, B) = score(B, A)` (symmetry — except if one party has `opt_out`).
- For any pair filtered out by pre-scoring: `score = NULL` and NOT included in output (filter-before-score invariant).
- Match output MUST include `match_reasons[]` with ≥2 factors scoring >50% (explainability requirement per SESJA_06 Matchmaker system prompt).

**Output structure** (stored in `matchmaker_matches.match_reasons` JSONB):

```json
{
  "compatibility_score": 87,
  "breakdown": {
    "category_match":   { "score": 100, "weight": 0.30, "contribution": 30.0, "reason": "Exact match: Manufacturing > Electronics > PCB Assembly" },
    "trust_score":      { "score": 80,  "weight": 0.20, "contribution": 16.0, "reason": "Platinum badge (78/100)" },
    "network_proximity":{ "score": 80,  "weight": 0.15, "contribution": 12.0, "reason": "2nd degree via Stefan Kowalski" },
    "activity_level":   { "score": 100, "weight": 0.10, "contribution": 10.0, "reason": "Active in last 3 days" },
    "deal_history":     { "score": 80,  "weight": 0.10, "contribution":  8.0, "reason": "Similar deal sizes, 5 closed deals, avg 4.6⭐" },
    "geographic_fit":   { "score": 70,  "weight": 0.10, "contribution":  7.0, "reason": "Same EU region (DE↔PL)" },
    "tier_compatibility":{"score":100,  "weight": 0.05, "contribution":  4.0, "reason": "Both VIP" }
  },
  "total": 87.0,
  "vertical_applied": "manufacturing"
}
```

### 6.12. Matchmaker pre-scoring filters + post-scoring diversity (per SESJA_06 §G)

Pre-scoring narrowing (reduces candidate set N → ≤200 przed 7-factor scoring) + post-scoring diversity (prevents monoculture w weekly digest).

**Pre-scoring HARD filters** (applied w batch job `matchmaker_weekly_pipeline` — Python AI Service):

| Filter | Implementation | Why |
|--------|---------------|-----|
| `users.is_suspended = false AND users.is_banned = false` | SQL WHERE | Cannot match suspended accounts |
| `user_subscriptions.status IN ('active','trialing')` | JOIN filter | Paying or Trial only |
| `users.id ≠ requesting_user_id` | Self-exclude | No self-match |
| `NOT EXISTS (SELECT 1 FROM user_blocks WHERE ...)` | Bilateral block check | Mutual blocklist respect |
| `matchmaker_preferences.opt_out = false` | Preference check | User can opt out of matchmaking |
| `users.tier ≠ 'trial'` for target | Tier gate | Trial users not surfaced as match targets (cannot engage) |
| `business_categories overlap ≥ 1` OR `looking_for ↔ can_offer match` | JSONB containment | Topical relevance |
| `last_login_at > now() - interval '90 days'` | Activity freshness | Don't surface inactive accounts |

**Pre-scoring SOFT filters** (reduce weight, not exclude):

- Tier compatibility penalty: Elite ↔ Member paired with -15% score (discourage wasted expectations but not disallow).
- Distance penalty for geographic_fit: >5000km between HQs → `geographic_fit = 30` (low) unless explicit cross-border offer.

**Post-scoring DIVERSITY pass** (after 7-factor scoring produces ranked list):

Weekly digest per user = **top 5 matches** from scored list, enforced diversity:

1. **Industry diversity:** maksymalnie 2 matches z tej samej `business_category.level_1` (e.g., nie 5× Manufacturing).
2. **Country diversity:** maksymalnie 3 matches z tej samej country (prevents bubble effect).
3. **Tier diversity:** przynajmniej 1 match z tier o poziom niższym niż user's (no Elite-only echo chamber — mentor/mentee patterns surface).
4. **Freshness:** 1 of 5 matches musi być `user.created_at > now() - 60d` (new members visibility).

Implementation: post-scoring algorithm is greedy — iteruje sorted list, pokazuje match jeśli nie narusza żadnego constraint; jeśli brak 5 valid matches, uzupełnia top score'ami bez diversity check (fallback).

**Cost per user weekly batch:** 200 candidates × embeddings lookup + 7-factor scoring + top-20 explanation gen (GPT-4o-mini ~$0.003 each) = ~$0.03 per user per week. Scheduled Sunday 03:00 UTC off-peak (per SESJA_06 §I cost optimization strategy #4 "pre-computation").

**Schema extension (`matchmaker_matches`, already in MIGRATION 012):** adds `diversity_flags JSONB` tracking which constraints binding (e.g., `{"tier_min_satisfied": true, "industry_cap_reached": false}`).

### 6.13. Translator detail — 15 languages + translation memory (Elite, per SESJA_06 §C)

**Supported languages (MVP):** EN, DE, FR, ES, IT, PL, NL, PT, RU, ZH, JA, KO, AR, TR, HI (15 core B2B markets covering >80% global trade volume). Routing: source language detection via langdetect (Python lib, ~99% accuracy for text ≥50 chars); target language from user profile `users.primary_language` lub message thread setting.

**Formality toggle** (Tier ≥ VIP, per SESJA_06 §C "Translator Features"):

- Input: `formality ∈ {'formal', 'informal', 'auto'}`.
- Languages with T-V distinction: DE (Sie/du), FR (vous/tu), ES (usted/tú), IT (Lei/tu), RU (Вы/ты), PL (Pan/Pani vs ty), PT (você/tu), NL (u/je), TR (siz/sen).
- Prompt template has `{formality_directive}` slot (e.g., `Use formal T-V form (Sie/Vous/Usted). Address recipient with professional honorifics.`).
- `auto`: detect from source (if source uses formal → translate formal); default conservative = formal for B2B.

**Message storage** (per SESJA_06 §C "MESSAGE STORAGE"):

- Original stored in `deal_room_messages.content` (always source of truth).
- Translated variant cached in `ai_cache` keyed by `cache_type='translation' | input_hash=SHA256(content + source_lang + target_lang + formality) | response_data={translated_text, confidence, cultural_flags}`.
- Both parties see conversation in their preferred language; toggle button "Show original / Hide translation" switches view.

**Translation memory** (Elite-only, per SESJA_06 §C "TIER AVAILABILITY"):

- Table `translation_memory` (existing in MIGRATION 012) stores user-specific term pairs: e.g., `{"PCB" → "PCB" (no translate, preserve), "delivery terms" → "Lieferbedingungen"}`.
- User builds memory implicitly (accepting/editing translations) or explicitly via "Save term" action.
- Memory applied as **glossary override** w prompt (before model translates): `GLOSSARY: PCB→PCB, delivery terms→Lieferbedingungen. Apply these translations EXACTLY where applicable.` Accuracy +15-30% on domain-specific terms.
- Export/import: JSON/CSV dla transfer między accounts (Elite can manage shared team glossary w V1.1).

**Cultural context tips** (VIP+, cached 7d in Redis, per SESJA_06 §C):

Trigger: user composes first message to recipient w different country. Tip engine: `culturalTipsPrompt(source_country, target_country, industry) → 4-5 bullet points` (preserved w `ai_generated_content`). Source data: curated list w `packages/ai-prompts/cultural/` (not LLM-invented — SESJA_06 §C guidance).

**Document translation** — Partner: 5 docs/mo limit; VIP: unlimited ≤50 pages/doc; Elite: unlimited (no page limit). Storage: translated PDFs w S3 keyed by `document_id/translated_{target_lang}.pdf`, generated on-demand not stored permanently (GDPR minimization — purge after 90 days inactivity).

### 6.14. Scribe — document parsing + Red Flag categories (per SESJA_06 §D)

**Document parsing pipeline** (dla PDF/DOCX upload → summary + action items + red flags):

```
┌─────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ Upload  │ →  │ Text extract │ →  │ Chunking     │ →  │ LLM analysis │
│ (S3)    │    │ (unstract/    │    │ (1000 tokens │    │ (map-reduce) │
│         │    │  pypdf/docx)  │    │  overlap 200)│    │              │
└─────────┘    └──────────────┘    └──────────────┘    └──────────────┘
                                                              │
                                                              ▼
                                                        ┌──────────────┐
                                                        │ Summary +    │
                                                        │ key terms +  │
                                                        │ actions +    │
                                                        │ red flags    │
                                                        └──────────────┘
```

**Extraction libs** (Python AI Service):
- PDF: `pypdf` (text-based PDFs) + `unstract` / `tesseract-ocr` (scanned documents fallback). OCR triggered jeśli text extraction <5% of page count.
- DOCX: `python-docx`.
- PPTX: `python-pptx` (Elite feature).
- Max file size: 50MB (§8.9 upload cap).

**Chunking strategy:** sliding window 1000 tokens z overlap 200 tokens. Long contracts (>20 pages) używają **map-reduce pattern** — each chunk summarized separately (map), then meta-summary z chunk summaries (reduce). Cost: ~$0.03/page dla GPT-4o red flag detection.

**Red Flag categories (9 types, per SESJA_06 §D):**

| Category | Examples | Severity signals |
|----------|----------|-----------------|
| Liability & indemnification | "unlimited liability", "no cap" | 🔴 HIGH bez explicit cap |
| Termination clauses | "unilateral termination without cause", "no cure period" | 🟠 MEDIUM asymmetric, 🔴 HIGH zero notice |
| Non-compete / exclusivity | "12+ months post-termination", "global scope" | 🟠 MEDIUM standard, 🔴 HIGH excessive geography or duration |
| Payment terms | ">60 day payment", "100% upfront", "late penalty >2%/week" | 🟡 LOW note, 🟠 MEDIUM excessive |
| IP ownership | "work-for-hire broader than project", "background IP assignment" | 🔴 HIGH bez project scope |
| Confidentiality scope | "perpetual confidentiality", "no public domain exception" | 🟠 MEDIUM |
| Warranty limitations | "<12mo", "as-is no warranties" | 🟡 LOW note |
| Force majeure | "missing clause entirely", "overly broad (includes commercial hardship)" | 🟡 LOW informational |
| Jurisdiction & arbitration | "foreign jurisdiction from user's", "mandatory arbitration bar class actions" | 🟡 LOW informational |

**Disclaimer mandatoryly appended** (per §6.5 AI Guardian, per SESJA_06 §D): `⚠️ This is AI analysis, not legal advice. Consult professionals for important contracts.` — enforced w post-call filter; stripped disclaimers trigger `E6501 missing_disclaimer` + block response.

**Feature gating:**

| Scribe feature | Member | Partner | VIP | Elite |
|----------------|--------|---------|-----|-------|
| Chat summary (24h) | ✅ | ✅ | ✅ | ✅ |
| Chat summary (full) | ❌ | ✅ | ✅ | ✅ |
| Document summary | 10/mo | 30/mo | 100/mo | Unlimited |
| Key terms extraction | ❌ | ✅ | ✅ | ✅ |
| Action items | ❌ | 30/mo | 100/mo | Unlimited |
| Red flag detection | ❌ | ❌ | ✅ | ✅ |
| Contract clause analysis | ❌ | ❌ | ❌ | ✅ (deep mode) |
| Document comparison | ❌ | ❌ | ✅ | ✅ |
| Meeting notes template | ❌ | ❌ | ✅ | ✅ |
| Weekly digest | ❌ | ✅ | ✅ | ✅ |

### 6.15. Shadow Agent — source whitelist + citation enforcement (per SESJA_06 §E)

**Research data sources (WHITELIST — explicit):**

| Source | Allowed use | Why allowed | Rate limit |
|--------|-------------|-------------|-----------|
| G-BOSS platform data (profiles, Trust Score, deal history aggregates) | Yes | Primary data, user consent via ToS | Unlimited internal |
| Company website (HTML scrape) | Yes | Public-facing business info | 1 req/domain/min |
| Corporate registers (GUS KRS PL, Companies House UK, Handelsregister DE) | Yes | Public registrars, B2B verification | 10 req/hr per provider |
| Financial filings (SEC EDGAR, ESMA OAM) | Yes | Public regulatory disclosures | 20 req/hr |
| News search (Google News API, NewsAPI.org) | Yes | Public news aggregation | 100 req/day |
| Industry certifications (ISO database, GS1) | Yes | Public verification | 50 req/day |

**Research data sources (BLOCKLIST — explicit per §6.7 §2.2 "Źródła ZABRONIONE"):**

- LinkedIn, Facebook, Instagram, Twitter/X, Xing — any scraping (ToS violations, GDPR risks).
- Glassdoor, Indeed employee reviews (PII of non-users, consent gap).
- Authenticated APIs without platform's OAuth (cookies, session tokens).
- Dark web / leaked breach databases (OK: haveibeenpwned k-anonymity check; NOT OK: enumeration).

**Property 31 enforcement (Shadow Agent source citation integrity):**

*For every* Shadow Agent response, każde factual claim **musi** mieć inline citation `[source_id]` z URL/reference zgodnego z whitelist. Citation footer `SOURCES:` mandatory. Post-call validator (`ShadowCitationValidator.ts`) parse'uje response:

1. Extract all `[source_N]` markers.
2. Verify każde source URL jest w whitelist domain pattern (regex match).
3. Count factual statements (NER + verb patterns: "X is Y", "X has Y", dates, numbers).
4. **Ratio invariant:** `factual_statements / citations ≤ 3.0` — more than 3 facts per citation = insufficient attribution → response rejected.
5. Reject response → log `E6502 insufficient_citations` + retry with instruction "provide more inline citations, 1 per factual group".

**Deal Preparation Brief flow** (per SESJA_06 §E "Shadow Agent Features Detail"):

```
User clicks "Prep brief for Hans @ TechCorp" (tier ≥ VIP)
  │
  ▼
NestJS: POST /ai/shadow/deal-prep → {target_user_id, deal_room_id}
  │
  ▼
Python AI Service: shadow.py :: prepare_brief()
  ├── Fetch target profile (Trust Score, tenure, deal count, avg rating) — G-BOSS internal
  ├── Fetch company profile (website URL from `users.current_company.website`, KRS/Handelsregister lookup)
  ├── Fetch public news (last 90 days, company name + industry keywords)
  ├── Fetch connection graph (1st/2nd degree via Neo4j, return path)
  ├── Review reviews/reviews excerpts (from G-BOSS rating comments only, NOT external)
  └── Compose brief with 6 sections: Person, Company, Connection path, Talking points, Things to note, Sources
  │
  ▼
ShadowCitationValidator ensures every fact has [source_N]
  │
  ▼
AI Guardian scrubs PII from logs (Property 26)
  │
  ▼
Return to NestJS → cache in Redis (24h TTL per-target) → render in Deal Room UI
```

Cost: ~$0.05 per brief (GPT-4o 200 tokens input + 1500 output), cache hit rate expected ~30% (same target revisited by different users).

### 6.16. AI Cost attribution & daily budget enforcement (per SESJA_06 §I extended)

Kontekst: §6.4 layer 3 zdefiniował alert thresholds (per-user $5/$10, platform $500). Tu dopracowujemy attribution model — **per Deal Room**, **per feature**, **per user tier** dla accurate unit economics reporting i enforcement.

**Attribution dimensions** (każdy `ai_usage_log` row ma):

- `user_id` — who incurred cost.
- `deal_room_id` (nullable) — which Deal Room if applicable (Scribe summary, Shadow brief, Scout search w Deal Room).
- `agent_type` + `action_type` — Scout/Translator/Scribe/Shadow/Matchmaker × action.
- `estimated_cost_usd` (6-decimal precision, DECIMAL 10,6) — computed from actual token counts × model rate.
- `tier_at_time` — user's tier when call made (dla historical cost-per-tier analysis if user changed tier).

**Per-Deal Room cost budget** (prevents single-Room cost explosion):

- Daily cap per Deal Room: Member $0.50 / Partner $2.00 / VIP $8.00 / Elite $30.00.
- Enforcement: pre-call check `SELECT SUM(estimated_cost_usd) FROM ai_usage_log WHERE deal_room_id = :id AND user_id = :user AND created_at > now() - interval '24h'`.
- Exceeded → fallback: cached response if exists, else 429 error `E5003 deal_room_ai_budget_exceeded` + suggestion "Continue without AI or upgrade tier".

**Per-user daily enforcement cascade** (per SESJA_06 §I "USAGE MONITORING & LIMITS"):

| Threshold | Warning | Soft action | Hard action |
|-----------|--------|-------------|-------------|
| $2 daily | None | None | None |
| $5 daily | Email "Heavy AI usage today" | Prefer cache (lowered cache TTL threshold) | None |
| $10 daily | Slack alert to ops | Force `gpt-4o-mini` only (no upgrade to gpt-4o) | None |
| $20 daily | PagerDuty P3 | Cache-only mode, new AI calls blocked | None |
| $50 daily | PagerDuty P1 | Cache-only + admin notified | Account flagged for review (§6.10 L3) |

**Platform-wide enforcement:**

- Daily cap: $2000/day (safety margin). Exceeded → emergency mode: all non-critical AI features (Matchmaker digest, Scout recommendations) paused; only message translations + chat summaries continue.
- Monthly cap: $60,000 (20% buffer vs $50k forecast). Exceeded 3 days in a row → engineering escalation.

**Reporting views** (admin dashboard, refreshed hourly):

```sql
-- Cost per Deal Room (top 10 spenders today)
SELECT dr.id, dr.title, SUM(aul.estimated_cost_usd) AS cost_today
FROM ai_usage_log aul
JOIN deal_rooms dr ON dr.id = aul.deal_room_id
WHERE aul.created_at > current_date
GROUP BY dr.id, dr.title
ORDER BY cost_today DESC LIMIT 10;

-- Cost per agent per tier (monthly)
SELECT agent_type, tier_at_time, SUM(estimated_cost_usd) AS monthly_cost, COUNT(*) AS calls
FROM ai_usage_log
WHERE created_at > date_trunc('month', now())
GROUP BY agent_type, tier_at_time
ORDER BY agent_type, tier_at_time;
```

Materialized view `ai_cost_daily_rollup` (user_id, date, agent_type, total_cost, call_count) refreshed via BullMQ hourly job — przyspiesza dashboard queries i powoduje lower load na `ai_usage_log` główny.

### 6.17. AI cost per action reference + monthly cost per tier model (per SESJA_06 §I)

> **Source:** SESJA_06 §I COST ANALYSIS — konkretna tabela cost-per-action + unit economics per tier. Używana jako **baseline dla cost attribution §6.16 i semantic cache targeting §6.6**.

**Pricing assumptions (OpenAI 2024, update when rates change):**

| Model | Input ($/1M tokens) | Output ($/1M tokens) | Cached Input |
|-------|-------------------|---------------------|--------------|
| GPT-4o | $2.50 | $10.00 | $1.25 |
| GPT-4o-mini | $0.15 | $0.60 | $0.075 |
| text-embedding-3-small | $0.02 input | — | — |
| Claude 3.5 Sonnet (fallback <1%) | $3.00 | $15.00 | — |

**Cost per AI action (estimated):**

| Agent | Action | Model | Est. cost USD |
|-------|--------|-------|---------------|
| **SCOUT** | Natural language search parsing | 4o-mini | $0.001 |
| | AI search suggestions | 4o-mini | $0.002 |
| | Recommendations generation | 4o-mini | $0.005 |
| | Deep analysis (semantic rerank) | 4o | $0.03 |
| **TRANSLATOR** (V1.1) | Message translation (~200 words) | 4o-mini | $0.002 |
| | Document translation (per page) | 4o-mini | $0.01 |
| | Cultural tips generation | 4o-mini | $0.003 |
| **SCRIBE** | Chat summary (24h, ~50 messages) | 4o-mini | $0.005 |
| | Chat summary (full, ~200 msgs) | 4o-mini | $0.02 |
| | Document summary (10 pages) | 4o | $0.05 |
| | Action items extraction | 4o-mini | $0.008 |
| | Red flag detection | 4o | $0.08 |
| | Contract analysis (Elite only) | 4o | $0.15 |
| **SHADOW** (V1.1) | Profile insights | 4o-mini | $0.01 |
| | Deal preparation brief | 4o | $0.05 |
| | Network analysis | 4o | $0.08 |
| | Risk assessment | 4o | $0.10 |
| **MATCHMAKER** (V1.1) | Weekly matches (5 matches) | 4o-mini | $0.03 |
| | Match explanation | 4o-mini | $0.005 |
| | Instant match request | 4o | $0.05 |
| | Conversation starter | 4o-mini | $0.003 |
| **NEGOTIATOR** (V2) | Offer analysis | 4o | $0.08 |
| | Counter-offer generation | 4o | $0.10 |
| | Market comparison | 4o | $0.12 |
| | Negotiation tip | 4o-mini | $0.01 |
| **EMBEDDINGS** | Profile embedding | embed-3-small | $0.0002 |
| | Query embedding | embed-3-small | $0.00005 |

**Estimated monthly AI cost per tier (average active user):**

| Tier | Base usage profile | Est. monthly AI cost | Subscription (Founding) | AI cost % | Gross margin on AI |
|------|---------------------|----------------------|------------------------|-----------|---------------------|
| **Member** | 20 searches, 10 summaries, 5 docs, 3 matches/wk | ~$0.44 | €14.50 | 3.0% | 97% |
| **Partner** | 40 searches, 20 summaries, 15 docs, 3 translations, 30 msg translations | ~$1.58 | €39.50 | 4.0% | 96% |
| **VIP** | 80 searches, 40 summaries, 30 docs, 10 red flags, 10 translations, 100 msg translations, 10 briefs | ~$5.62 | €99.50 | 5.6% | 94.4% |
| **Elite** (heavy user) | 200 searches, 100 summaries, 50 docs, 20 contracts, 20 red flags, 30 translations, 20 briefs, 50 matches | ~$23.00 | €249.50 | 9.2% | 90.8% |

**Observations:**
- Wszystkie tiery utrzymują **>90% gross margin** na AI kosztach — szczególnie ważne dla Founding period (50% off).
- **Member → Partner delta AI cost = $1.14/mo** ale subscription delta = €25/mo — bardzo profitable upgrade.
- **Elite heavy user AI cost ~$23/mo** — czynnik mitigacyjny: Elite user generuje również >€5/mo G-BOSS Fee average (per §7.6 revenue mix §7.6.12), więc total margin jeszcze wyższy.

**Cost optimization strategies (per §6.6 semantic caching + §6.4 layers):**

1. **Semantic cache** (Redis, cosine similarity >0.95) — target 40% hit rate → **~40% AI cost reduction** across platform
2. **Model routing** (§6.2) — default 4o-mini (20× cheaper than 4o), promote do 4o tylko dla complex queries
3. **Batching** — Matchmaker weekly digest: 1 API call dla 5 matches vs 5 separate calls → 60% token reduction
4. **Prompt optimization** — minimize system prompt repetition, use GPT-4o cache feature (50% discount on cached input tokens)
5. **Document extraction fallback** — try regex/rule-based parsing first (free), AI summary only for complex documents

**Forward projection:** przy 500 paying users (per MVP target) × average $4/mo AI cost = **~$2000/mo AI spend** — well within §6.4 layer 3 budget ($500/day platform cap).

---

## 7. Core Engines

### 7.1. Trust Score Engine

#### Algorytm (5 kategorii, 100 pkt total, per REQ Sesja 2 §2.1-2.7)

```
TrustScore(user) =
  Fundament(user)        ∈ [0, 10]   // ID, profile, tenure
+ Confirmations(user)    ∈ [0, 25]   // roles, skills, financial, recommendations
+ Transactions(user)     ∈ [0, 40]   // deals, values, ratings, intros
+ Activity(user)         ∈ [0, 15]   // response rate, reliability, platform, comm
+ Bonuses(user)          ∈ [0, 10]   // pioneer, founding, tier, achievements
= TotalScore             ∈ [0, 100]
```

**Kategoria Potwierdzeń — mnożniki jakości** (per REQ Sesja 2 §2.4.1):

```python
# Confirmations role score calculation
def calc_role_confirmations(confirmations: list[Confirmation]) -> float:
    # Próg minimalny: 5 potwierdzeń
    valid = [c for c in confirmations if not c.revoked and not is_gaming(c)]
    if len(valid) < 5:
        return 0.0
    # Bazowe punkty wg liczby
    bucket_points = {range(5,8): 2, range(8,13): 4, range(13,19): 6,
                     range(19,25): 8}
    base = 10.0 if len(valid) >= 25 else next(
        (v for r, v in bucket_points.items() if len(valid) in r), 10.0)
    # Współczynnik jakości confirmerów
    quality = sum(confirmer_multiplier(c.confirmer_id) * context_multiplier(c.context)
                  for c in valid) / len(valid)
    return min(10.0, base * quality)

def confirmer_multiplier(confirmer_id: UUID) -> float:
    score = get_trust_score(confirmer_id)
    if score < 30: return 0.5
    if score < 50: return 0.75
    if score < 70: return 1.0
    if score < 85: return 1.25
    return 1.5

def context_multiplier(context: str) -> float:
    return {"know": 0.75, "worked_with": 1.0, "can_confirm_role": 1.25}[context]
```

#### Strategia obliczeniowa

- **Async, event-driven.** Każde zdarzenie mogące wpłynąć na score emituje `trust.recalc_requested(user_id, categories)`.
- **Worker** (NestJS bull/bullmq + Redis) zbiera eventy i rekalkuluje co 30 sekund (debounce) dla każdego usera — zapobiega thrashingowi przy wielu eventach.
- **Kategorie przeliczane wybiórczo** — nie rekalkulujemy całego score, tylko dotknięte kategorie.
- **Rezultat:** `UPDATE trust_score_components` + `INSERT trust_score_history` w transakcji. Emit event `trust.score_changed` → invalidate Redis cache.

#### Triggery rekalkulacji

| Event | Categories to recalc |
|-------|----------------------|
| `user.verified` | Fundament |
| `profile.completeness_changed` | Fundament |
| `confirmation.given` / `confirmation.revoked` | Confirmations |
| `recommendation.given` | Confirmations |
| `deal_room.closed_won` / `closed_lost` | Transactions |
| `deal_room.rating_revealed` | Transactions, Activity |
| `chain_flow.completed` (intro success) | Transactions |
| `user.activity_snapshot` (daily job) | Activity |
| `subscription.tier_changed` | Bonuses |
| `penalty.applied` | relevant category |
| `recovery.action_counted` | relevant category |
| Weekly full recalc (Sunday 02:00 UTC) | ALL |

#### Cache strategy

- `trust:score:{user_id}` — pełny breakdown JSON, TTL 5 min.
- **Invalidation:** eventy wyżej → DEL key. Cache-aside pattern: API czyta cache → miss → load z Postgres → set.
- **Stale-while-revalidate** dla publicznych profili (zwracamy stale, async refresh).

#### Anti-gaming algorytm

Wykrywanie ringów w `confirmations`:
```
Ring detection: jeśli podzbiór userów S (|S|≥3) ma więcej niż 80% confirmations
między sobą w oknie 60 dni, oznacz jako podejrzany ring → manual review.
```

Pozostałe checki:
- Max 10 confirmations/month per giver (hard limit).
- Max 5 confirmations od tego samego givera.
- Mutual block (A confirms B, B confirms A) — cooldown 30 dni.
- Nowe konto (<30d) → max 3 confirmations.
- Trial accounts → confirmations nie liczą się w ogóle (CP-3).

Zaimplementowane jako constraint w DB + trigger wczesnego odrzucenia + background worker dla pattern detection.

#### 7.1.2. Scoring tables per 5 kategorii (bucket thresholds)

Algorytm z §7.1 podaje formuły. Poniższe tabele specyfikują dokładne bucketowanie per komponent — jest to **specyfikacja implementacyjna** (source: SESJA_02 §2.1-2.5 Trust Score v3.0).

**Kategoria 1 — Fundament (max 10 pkt):**

| Komponent | Pkt max | Buckets (threshold → pkt) |
|-----------|---------|----------------------------|
| `fundament_id_verification` | 5 | not verified 0 / verified via Onfido|Veriff +5 |
| `fundament_profile_completeness` | 3 | 6 pól × 0.5 pkt: avatar, bio ≥200 chars, country+lang, ≥1 company role, looking_for filled, can_offer filled |
| `fundament_tenure` | 2 | <6mo: 0 / 6-12mo: 0.5 / 1-2y: 1 / 2-3y: 1.5 / 3+y: 2 |

**Kategoria 2 — Potwierdzenia (max 25 pkt):**

| Komponent | Pkt max | Buckets |
|-----------|---------|---------|
| `confirmations_role` | 10 | próg 5. 0-4: 0 / 5-7: 2 / 8-12: 4 / 13-18: 6 / 19-24: 8 / 25+: 10. Mnożniki jakości confirmera + kontekstu (§7.1 formuła). |
| `confirmations_skill` | 5 | próg 5 per skill. 0-4/skill: 0 / 5-9: 0.5 / 10-19: 1 / 20+: 1.5. Cap 5 pkt total (3-4 skills × 20+ confirmations). |
| `confirmations_financial` | 5 | próg 5. 0-4: 0 / 5-7: 1 / 8-12: 2 / 13-19: 3 / 20+: 4. Bonus +1 za bank statement uploaded + AI verified. |
| `confirmations_recommendations` | 5 | próg 5. 0-4: 0 / 5-9: 1 / 10-19: 2 / 20-34: 3 / 35-49: 4 / 50+: 5. Mnożnik ×1.5 dla recommendera ze score ≥80. |

**Kategoria 3 — Transakcje (max 40 pkt):**

| Komponent | Pkt max | Buckets |
|-----------|---------|---------|
| `transactions_closed_deals` | 20 | próg 3. 0-2: 0 / 3-5: 4 / 6-10: 8 / 11-20: 12 / 21-35: 16 / 36+: 20 |
| `transactions_deal_value` | 8 | avg value: <€10k: 0 / €10-30k: 2 / €30-100k: 4 / €100-500k: 6 / €500k+: 8 |
| `transactions_ratings` | 8 | próg 5. avg <3.0: 0 / 3.0-3.4: 2 / 3.5-3.9: 4 / 4.0-4.4: 6 / 4.5-5.0: 8 |
| `transactions_introductions` | 4 | próg 3. 0-2: 0 / 3-5: 1 / 6-12: 2 / 13-25: 3 / 26+: 4 |

**Kategoria 4 — Aktywność (max 15 pkt):**

| Komponent | Pkt max | Buckets |
|-----------|---------|---------|
| `activity_response_rate` | 5 | próg 20 received msgs. <60%: 0 / 60-74%: 1 / 75-84%: 2 / 85-94%: 3 / 95-98%: 4 / 99-100%: 5 |
| `activity_meeting_reliability` | 4 | próg 10 meetings. <80%: 0 / 80-89%: 1 / 90-94%: 2 / 95-99%: 3 / 100%: 4 |
| `activity_platform_activity` | 3 | avg active days / 90d window. <5d: 0 / 5-14: 1 / 15-29: 2 / 30+: 3 |
| `activity_communication_badges` | 3 | min 10 feedbacks. Per badge (+1): "Professional communication" (80%+ pozytywnych) / "Fast responder" (95%+ <24h) / "Helpful & informative" (80%+) |

**Kategoria 5 — Bonusy (max 10 pkt):**

| Komponent | Pkt | Dostępność |
|-----------|-----|-----------|
| Pioneer Badge | +3 | first 1,000 users (immutable) |
| Founding Member | +2 | first 10,000 users (immutable, stacks z Pioneer dla early) |
| Early Adopter | +1 | first 50,000 users (immutable) |
| Subscription tier | 0-3 | Member: 0 / Partner: 1 / VIP: 2 / Elite: 3 (dynamic: zmienia się z tier) |
| Video introduction uploaded | +1 | achievement (persistent) |
| Social media (LinkedIn) connected | +0.5 | achievement |
| First deal closed | +0.5 | achievement |
| 100 connections milestone | +0.5 | achievement |
| 5+ successful introductions | +0.5 | achievement |

Max 10 pkt — bonusy stackują ale cap-owane. **Brak kar w tej kategorii** (Bonusy są nagrodą).

#### 7.1.3. Penalty catalog per kategoria

Kary aplikowane są **tylko do kategorii do której należą** (kategoria może zostać wyzerowana, ale NIE wpływa na inne). Tabela `trust_score_history` zapisuje każdą karę z `category`, `delta`, `explanation` (patrz §4.2).

**Fundament (-10 pkt max):**

| Zdarzenie | Kara | Trigger |
|-----------|------|---------|
| Niekompletny profil przez 90+ dni | -1 | nightly job: `profile_completeness < 100` + `updated_at < now() - 90d` |
| Fałszywe zdjęcie wykryte | -3 | manual review (face match fail + report) |
| Brak logowania 180+ dni | -2 | nightly job: `last_login_at < now() - 180d` |
| ID verification wygasła / cofnięta | -5 | Onfido webhook `check.expired` lub manual revoke |

**Potwierdzenia (-25 pkt max):**

| Zdarzenie | Kara | Trigger |
|-----------|------|---------|
| Wykryty ring (wzajemna adoracja) | -5 | network analysis job (subgraph S gdzie ≥80% confirmations w S) |
| Fałszywe potwierdzenie wykryte | -3 | manual review z dispute lub report |
| Osoba którą potwierdziłeś zbanowana | -2 | event cascade `confirmer_invalidated` (§7.1.1) |
| Spam rekomendacji (te same osoby nawzajem) | -3 | detekcja pattern: A↔B wzajemne w 7 dniach |

**Transakcje (-40 pkt max):**

| Zdarzenie | Kara | Trigger |
|-----------|------|---------|
| Anulowany deal z Twojej winy | -3 | Deal Room `closed_cancelled` + fault = self |
| Negatywna ocena (1-2⭐) | -4 | rating revealed w `deal_room_ratings` |
| Dispute przegrany | -8 | dispute `resolution = upheld_counterparty` (per §12.0) |
| Dispute w toku | -2 | temp penalty, refunded po resolution (`removed_if_won`) |
| No-show na Deal Room meeting | -2 | calendar integration webhook lub self-report z counterparty |
| Fałszywe deklarowanie wartości dealu | -5 | dispute upheld z evidence |

**Aktywność (-15 pkt max):**

| Zdarzenie | Kara | Trigger |
|-----------|------|---------|
| No-show na umówionym spotkaniu | -2 | jak wyżej (może overlappować z Transakcje) |
| Ghosting (brak odp. >7d na aktywną rozmowę) | -1 | conversation heuristic: last message was from other side + no response |
| Reported as spam (potwierdzone) | -3 | 3+ spam flags w 30 dni (cross-feature: DMs, Cold Deal declines) |
| Nieuprzejma komunikacja (potwierdzone) | -2 | AI moderation flag + manual review |
| Brak aktywności 90+ dni | -2 | nightly job: `last_login_at < now() - 90d` |

**Bonusy:** brak kar (badges/achievements immutable; tier bonus zmienia się dynamicznie z subscription).

#### 7.1.4. Recovery system

**Zasada główna:** 1 punkt ujemny = **5 pozytywnych akcji** do odzyskania + **OBOWIĄZKOWE** wyjaśnienie sytuacji.

**Krok 1 (wyjaśnienie, obowiązkowy):** user musi napisać ≥50 chars explanation która zostaje zapisana w `trust_score_history.explanation` i jest **visible w tier VIP+** (oraz w publicznym Trust Score history). Bez explanation recovery path zablokowany (kara pozostaje permanent).

**Krok 2 (recovery actions, per kategoria):**

**Fundament (recovery):**
- Complete profile to 100% → 1 action
- Add verified social media (LinkedIn OAuth) → 1 action
- Upload video introduction → 2 actions
- Maintain active status for 30 consecutive days → 1 action

**Potwierdzenia (recovery):**
- Receive role confirmation from paid user → 0.5 action
- Receive skill confirmation → 0.5 action
- Receive recommendation → 0.5 action
- Give accurate confirmation (which doesn't get disputed/flagged within 90 dni) → 1 action

**Transakcje (recovery):**
- Close deal with positive rating (≥4⭐) → 1 action
- Receive 5-star rating → 1 action
- Successful introduction (led to closed deal) → 1 action
- Complete Deal Room milestone on time → 0.5 action

**Aktywność (recovery):**
- 7 consecutive days of platform activity → 1 action
- Respond to all messages within 24h (7-day streak) → 1 action
- Attend all scheduled meetings (5 in a row) → 1 action
- Receive "helpful" feedback → 0.5 action

**Bonusy:** brak recovery (bonuses don't have penalties).

**Przykład:** user lost Dispute (-8 pkt Transakcje). Potrzebuje 40 actions w Transakcje (8 × 5). Progress tracked w `trust_score_recovery_progress` (JSONB w `trust_score_components`). Po osiągnięciu 40 actions → full recovery, kara usunięta z historii (soft-archived, widoczna tylko w `trust_score_history` z `recovered_at`).

**Determinizm:** recovery actions są atomowe — event-driven (każdy `deal_room.rating_revealed`, `confirmation.given`, etc. ewaluuje czy dodać action do pending recovery). Property 16 (§20) gwarantuje że 1 action = 1 zdarzenie, nie może być double-counted.

#### 7.1.1. Trust Score integrity — adversarial model + backfill

**Model adversarza.** Zakładamy trzy klasy ataku, każda z explicite zdefiniowanym mitigation:

| Atak | Opis | Mitigation w MVP |
|------|------|--------------------|
| **Sybil** | Attacker tworzy N fake kont i wzajemnie confirmuje | Obowiązkowe ID verification (Property 1 fundament +5 pkt tylko po Onfido/Veriff; fake ID = koszt $50+ per konto); rolling 30-day limit (Property 18: max 10 confirmations/mo per giver, max 5 per pair) |
| **Collusion ring** | Grupa 3-6 realnych userów wzajemnie się confirmuje | Network analysis job (nightly) wykrywa cykle: `ring = subgraph S gdzie ≥80% confirmations w S pozostaje w S przez 60 dni` → flag to manual review, freeze scoringu dotkniętych |
| **Quality injection** | Wysoko-scored user (Trust 85+) masowo confirmuje fake konta za opłatą off-platform | **Regresywny cap per confirmer:** jeden confirmer nie może dać pojedynczemu userowi więcej niż **5% jego całkowitego score** (3 pkt z category Confirmations max 25). Wykrywa "jeden confirmer = cały wzrost". |
| **Multi-account (single human)** | Jedna osoba tworzy N kont z różnymi dokumentami (paszport + ID card + driver's license) aby stworzyć własne ringi lub obchodzić per-account limity | **MVP:** (a) Onfido/Veriff deduplication — ten sam `document_number` próbujący się rejestrować 2x → reject; (b) jedno konto per email domain + phone number; (c) payment method deduplication (Stripe fingerprint). **V1.1:** behavioral fingerprinting — same device fingerprint (FingerprintJS) + IP correlation window 7 dni + timing patterns (konta tworzone w <10min od tego samego IP flag). Accepted MVP residual risk: ≤2% kont mogą być multi-account (acceptable dla B2B paid-only model, gdzie koszt $50+ per weryfikację discourages farming). |

**Trigger retroaktywnej invalidacji:** gdy `user.banned` lub `user.suspended` → event `confirmer_invalidated(user_id)` → worker:
1. Find all `confirmations WHERE confirmer_id = banned_id`.
2. `UPDATE confirmations SET revoked_at = now(), revoke_reason = 'confirmer_banned'`.
3. Dla każdego `confirmed_id` → emit `trust.recalc_requested` + `penalty.applied(category='confirmations', delta=-3)` per CP-2.11.
4. Powiadom confirmowanych: "Jedno z Twoich potwierdzeń zostało unieważnione z powodu bana confirmera. Twój score został przeliczony."

**Backfill strategy** (zmiana algorytmu — `calculation_version` bump):
- Nocny batch job (BullMQ `trust-score-migration` queue, 100 users/batch).
- Priorityzacja: aktywni users w ostatnich 7 dniach first, inactive last.
- Rate limit: max 500 users/min (obciążenie DB).
- UI state: gdy `user.calculation_version < current` → badge "Trust Score updating..." + disabled confirmations/recommendations **given** (prevent race); received są OK.
- SLA: 100% users backfillowanych w ciągu 7 dni od wprowadzenia nowej wersji algorytmu.
- Rollback: zachowujemy poprzedni snapshot w `trust_score_components_backup_v{n}` przez 30 dni — można roll back per user (incident) lub global (critical bug).

**Determinizm (nie ML w MVP):** Trust Score v3.0 jest w pełni deterministyczny — dana sekwencja eventów → dany score. ML scoring (np. predicted reliability) tylko w V2 przez Feast feature store + osobna tabela `trust_score_ml_components`, nie wpływa na główny `total_score`.

#### 7.1.5. Endorsement Levels (4-tier PROP-15)

> **Source:** Requirements PROP-15 — **MVP V1.0 MUST HAVE** (explicit "zastąpienie istniejącego systemu"). Stary 3-level system (`know`/`worked_with`/`can_confirm_role` w `confirmations.context`) jest **rozbudowany do 4 poziomów** z consequences i tier-gating.

**4 Endorsement Levels (zastępuje stare mnożniki ×0.75/×1.0/×1.25):**

| Level | Weight | UI color | Semantic meaning | Consequence if endorsed user fails | Tier requirement (to give) |
|-------|--------|----------|-------------------|-------------------------------------|---------------------------|
| 🔵 **Basic** "I know this person" | ×0.5 | blue | "Znamy się, ale nie współpracowaliśmy bezpośrednio" | Endorser: -1 pkt Trust Score | Member+ |
| 🟢 **Standard** "We've worked together" | ×1.0 | green | "Współpracowaliśmy, mogę potwierdzić profesjonalizm" | Endorser: -3 pkt | Member+ |
| 🟡 **Strong** "I can vouch for their expertise" | ×1.5 | yellow | "Osobiście gwarantuję ich kompetencje w tej dziedzinie" | Endorser: -5 pkt | Partner+ (wymaga min 1 wspólny closed deal LUB 3mo historia) |
| 🔴 **Ultimate** "I'd stake my reputation on them" | ×2.0 | red/fiery | "Stawiam moją reputację na szali" | Endorser: -10 pkt + public flag `"Ultimate endorsement failed"` | VIP+ (wymaga min 3 closed deals LUB 2y historia) + rate-limit (VIP: 3/rok, Elite: 5/rok) |

**Database schema (rozszerzenie MIGRATION 005, per PROP-15 §Database):**

```sql
-- ALTER confirmations table
ALTER TABLE confirmations
  ADD COLUMN endorsement_level TEXT NOT NULL DEFAULT 'standard'
    CHECK (endorsement_level IN ('basic','standard','strong','ultimate')),
  ADD COLUMN endorsement_weight NUMERIC(3,2) NOT NULL DEFAULT 1.0
    CHECK (endorsement_weight IN (0.5, 1.0, 1.5, 2.0)),
  ADD COLUMN warning_acknowledged_at TIMESTAMPTZ,
  ADD COLUMN requires_ack_text TEXT; -- snapshot of warning shown to endorser

-- Per-user yearly limits on Ultimate
CREATE TABLE ultimate_endorsements_log (
    user_id              UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    year                 INT NOT NULL,
    given_count          INT NOT NULL DEFAULT 0,
    failed_count         INT NOT NULL DEFAULT 0,
    updated_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, year)
);

-- Public view: endorser's failed endorsements visible on profile
CREATE VIEW endorsement_failures_public AS
SELECT
    c.confirmer_id,
    c.confirmed_id,
    c.endorsement_level,
    c.created_at AS endorsed_at,
    tp.penalty_reason,
    tp.penalty_at
FROM confirmations c
JOIN trust_score_penalties tp
  ON tp.user_id = c.confirmer_id
  AND tp.reason_data->>'source_confirmation_id' = c.id::TEXT
WHERE c.endorsement_level = 'ultimate'
  AND tp.penalty_category = 'confirmations'
  AND tp.penalty_reason LIKE 'ultimate_failed_%';
```

**UX enforcement (per PROP-15 §15.2):**

Przy wyborze `Ultimate`, frontend (`apps/web/src/components/trust/EndorsementModal.tsx`) wymusza 2-step confirmation:
1. Warning screen (red background): *"⚠️ To jest NAJWYŻSZY poziom endorsement. Jeśli ta osoba zawiedzie, stracisz 10 pkt Trust Score i Twój endorsement zostanie publicznie oznaczony jako nieudany."*
2. Type-to-confirm: user musi wpisać `"Yes, I stake my reputation"` (lokalizowane PL: `"Tak, stawiam swoją reputację"`) przed kliknięciem submit.
3. Backend zapisuje tekst do `confirmations.requires_ack_text` i `warning_acknowledged_at = now()`.

**Rate limit enforcement (Ultimate):**
- Pre-insert trigger sprawdza `ultimate_endorsements_log.given_count < tier_limit` (VIP: 3/year, Elite: 5/year); jeśli przekroczone → `E2041: ULTIMATE_ENDORSEMENT_LIMIT_EXCEEDED`.
- Licznik resetuje się z `DATE_TRUNC('year', now())`.

**Profile display (per PROP-15 §15.3):**

Na profilu usera agregowane: *"CEO @ TechCorp — Confirmed by 23 people (🔴 3 Ultimate, 🟡 8 Strong, 🟢 10 Standard, 🔵 2 Basic)"*. Ultimate endorsements mają prominent placement (top-of-list), każdy z avatar + name + timestamp endorsera. Failed Ultimate endorsements (jeśli są) widoczne w osobnej sekcji "Historia endorsements" jako historical record z flagą `"Ultimate endorsement failed @ 2026-02-15"`.

**Trust Score impact (rewizja §7.1.1 Confirmations category):**

Confirmations category (25 pkt max) liczona teraz jako: `∑(endorser.trust_score × endorsement_weight × regresywny_cap)` gdzie `regresywny_cap` z §7.1.1 (max 5% per single endorser). Weights ×0.5/×1.0/×1.5/×2.0 **zastępują** stare ×0.75/×1.0/×1.25.

**Property coverage:** Property 1 (Trust Score bounded) + Property 2 (category isolation) + Property 18 (anti-gaming limits) wciąż valid. Nowy invariant testowalny: dla każdego endorsement `e` o `level='ultimate'`, istnieje row w `ultimate_endorsements_log` gdzie `given_count ≥ 1` oraz `warning_acknowledged_at IS NOT NULL`. Propozycja dodania jako **property extension** do P18 (nie osobna P35 żeby nie rozbudowywać listy).

### 7.2. Deep Chain Engine

#### Cypher queries

```cypher
// Single path (recommended)
MATCH path = shortestPath(
  (from:User {id: $from_id})-[:CONNECTED_TO*1..$maxDepth]-(to:User {id: $to_id})
)
WHERE all(n IN nodes(path) WHERE n.is_active = true)
  AND all(r IN relationships(path) WHERE r.active = true)
  AND none(n IN nodes(path) WHERE n.id IN $blocked_ids)
RETURN path, length(path) AS depth,
       reduce(strength = 1.0, r IN relationships(path) |
              strength * coalesce(r.strength_factor, 1.0)) AS path_strength;

// Multiple paths (VIP/Elite — recommended + shortest + strongest + alternative)
MATCH paths = (from:User {id: $from_id})-[:CONNECTED_TO*1..$maxDepth]-(to:User {id: $to_id})
WHERE all(...) // same filters
WITH paths LIMIT 20
RETURN paths
ORDER BY
  reduce(score = 0, n IN nodes(paths) | score + n.helpfulness * n.response_rate) DESC,
  length(paths) ASC
LIMIT 4;
```

#### Algorytm scoringu ścieżki

```python
def score_path(path: list[User], relationships: list[Connection]) -> float:
    # Path score = produkt czynników per pośrednik × długość penalty
    intermediary_score = product(
        0.3 * u.trust_score / 100
        + 0.2 * u.helpfulness
        + 0.2 * u.response_rate
        + 0.15 * tier_weight(u.tier)
        + 0.15 * successful_intros_normalized(u)
        for u in path[1:-1]        # pośrednicy (nie initiator, nie target!)
    )
    length_penalty = 0.9 ** (len(path) - 2)  # każdy dodatkowy krok -10%
    return intermediary_score * length_penalty
```

Strategie (`path_strategy` enum):
- `recommended` — maksimum scoringu.
- `shortest` — min długość (nawet jeśli słabsza).
- `strongest` — max path_strength z property connections.
- `alternative` — inna kompozycja pośredników (różnorodność branż).

#### Tier-based depth limits

```python
DEEP_CHAIN_DEPTH = {
    'trial':   0,   # widzi tylko 1st degree, brak pathfinding
    'member':  2,
    'partner': 3,
    'vip':     4,
    'elite':   5,
}
```

Weryfikowane na wejściu query (`$maxDepth` param). Każdy zwrócony path przekraczający limit → error.

#### Performance optimization

- **Cache w Redis:** `path:chain:{from_id}:{to_id}` TTL 5 min. Przy connection changes dotykających któregokolwiek z węzłów → DEL.
- **Neo4j indexy:** `User.id` unique, `User.is_active`, `User.tier`.
- **Path limit:** max 20 intermediary candidates (LIMIT w Cypher).
- **Pre-warming:** dla Elite userów pre-compute ścieżek do top 50 matched userów (nightly).

#### Sync Postgres → Neo4j

Event `connection.accepted` w outbox → worker:
```cypher
MERGE (a:User {id: $user_a})
MERGE (b:User {id: $user_b})
MERGE (a)-[r:CONNECTED_TO]-(b)
SET r.since = datetime($since),
    r.strength = $strength,
    r.active = true;
```

Event `connection.removed` → `SET r.active = false` (soft delete dla audytu).

Reconciliation job (daily): porównaj `connections WHERE status='accepted'` z Neo4j; napraw rozjazdy.

#### 7.2.1. Query guardrails (cost bounding)

Bez eksplicitnych limitów Cypher `shortestPath` na grafie z 10k users × average out-degree 100 może wygenerować `O(100^5) = 10^10` path candidates. Design nie może polegać tylko na SLO p95 <300ms — potrzebne są hard guardrails **wymuszone na poziomie query**.

**Limity per query (hard-enforced):**

| Parametr | Limit | Implementacja |
|---------|-------|---------------|
| Max depth | `DEEP_CHAIN_DEPTH[user.tier]` (0/2/3/4/5) | `[:CONNECTED_TO*1..$maxDepth]` |
| Max fanout per hop | 200 | `WITH u, m LIMIT 200` między hopami |
| Max paths zwracanych | 4 (recommended/shortest/strongest/alternative) | `LIMIT 4` |
| Query timeout | 2000 ms | Neo4j `dbms.transaction.timeout=2s` |
| Max result size | 200 KB JSON | backend truncate |

**Redis cache hit-rate target:** >70% dla top 10% most-searched targetów.

**Fallback kaskada (gdy Neo4j fails):**
1. Timeout 2s → retry raz z fresh connection.
2. Drugi timeout → circuit breaker OPEN → fallback: zwróć tylko 1st-degree connections z Postgres (`SELECT * FROM connections WHERE addressee_id=$target AND status='accepted'`) + banner UI "Deep Chain temporarily unavailable, showing direct connections only".
3. Neo4j down >5 min → PagerDuty P1 alert + SRE runbook `runbooks/neo4j-down.md`.
4. Partial degradation (sync lag > 60s z `neo4j_sync_lag_seconds` metric) → banner "Results may be up to 1 minute stale" ale feature działa.

**Cost monitoring:** metryka `neo4j.query.duration_ms` histogram z tagiem `query_type='shortest_path'`, alert na p99 > 1500ms (budżet pozostający przed timeout). Query plans analizowane tygodniowo przez SRE.

**Graph archiving (V1.1):** krawędzie `CONNECTED_TO` gdzie `r.active=false AND r.modified_at < now()-6m` przenoszone do `:ArchivedConnection` label — nie ładowane do hot cache path queries. Hot graph target: < 2GB memory.

#### 7.2.2. Connection strength levels & edge scoring (per SESJA_04 §D)

Connection strength jest deklarowany przez requestera przy wysłaniu request (i opcjonalnie korygowany przy accept przez addressee) i przechowywany w `connections.strength_enum ∈ {knows, worked_with, trusted_partner}`. Ma bezpośredni wpływ na pathfinding scoring.

| `strength_enum` | Numeric weight (edge) | Typowy kontekst |
|-----------------|-----------------------|-----------------|
| `knows` | 1 | Wymiana kontaktu na konferencji, LinkedIn friend, jednorazowe spotkanie |
| `worked_with` | 2 | Kolega z firmy, były klient, partner przy projekcie |
| `trusted_partner` | 3 | Wieloletni współpracownik, recommender, co-founder |

**Edge score (per relationship, per REQ SESJA_04 §D):**

```
edge_score = strength_weight
           + (r.successful_intros * 0.5)       // introy które zakończyły się deal_won
           + recency_bonus                     // +1 jeśli r.last_interaction within 30d, else 0
```

**Strength promotion auto-heuristic** (V1.1): gdy `r.successful_intros >= 3` AND `strength='knows'` → prompt requester + addressee z sugestią "Promote to `worked_with`?" (opcjonalne, wymaga zgody obu).

**Per-step length penalty** (dodawana do `score_path` w §7.2):

| Hop count | Penalty (z SESJA_04 §D) |
|-----------|------------------------|
| 1 hop (direct) | +10 (bonus — krótsza = lepsza) |
| 2 hops | +5 |
| 3 hops | 0 |
| 4 hops | -5 |
| 5 hops | -10 |

**Final path_score** = Σ(node_scores) + Σ(edge_scores) + length_penalty. Strategie `shortest` vs `strongest` używają tej samej wagi ale innego sortu (shortest = sort by `length(path)` ASC then path_score DESC; strongest = sort by `path_strength` from properties connections DESC).

#### 7.2.3. Path strategy suggestions UI (per SESJA_04 §D, Elite multiple paths)

Elite tier: endpoint zwraca **do 4 ścieżek** z breakdown scoringu żeby user mógł świadomie wybrać:

| Strategy | Label UI | Opis dla usera | Użycie |
|----------|----------|----------------|--------|
| `recommended` | ⭐ **RECOMMENDED PATH** (score: N) | Maksymalny pathfinding score (default algorithm) | 70% use cases — balans długości i strength |
| `shortest` | **DIRECT PATH** (score: N) | Najkrótsza ścieżka, nawet jeśli z niższym trust | Gdy speed > quality |
| `strongest` | **ALTERNATIVE PATH** (score: N) | Najwyższy path_strength (trusted_partner + successful_intros dominuje) | Gdy high-stakes deal, trust critical |
| `alternative` | **ALTERNATIVE PATH** (score: N) | Inna kompozycja pośredników (różni ludzie, inne branże) | Gdy chce unikalnego intro |

Każda zwrócona ścieżka zawiera `path_details[]` z **per-intermediate breakdown** (trust_score badge 🥉🥈🥇💎 zgodnie z §7.1, response_rate %, successful_intros count, strength_enum ikonografia). UI pokazuje warnings przy ryzykownych wyborach (`⚠️ Low Trust Score`, `⚠️ 67% response rate`) — per SESJA_04 §D lines 800-865.

**Tiers below Elite**: zwracają **tylko strategy='recommended'** (1 path). Lower-tier upgrade prompt gdy user próbuje wybrać inną strategię: "Unlock multiple path suggestions — upgrade to Elite".

#### 7.2.4. Chain Flow timeout: Hybrid model (per SESJA_04 §A "OPCJA C")

Zdecydowany model to **Hybrid (Phase 1 → Phase 2 → Phase 3)** — nie pure auto-forward (ryzyko utraty voucha) i nie pure alt-path (ryzyko martwej ścieżki). Per SESJA_04 §A OPCJA C:

```
Phase 1 (0-48h):  PENDING — czekamy na akcję pośrednika
                  Brak action by system, brak reminderów.
                  Step status = 'pending', 'reminder_sent_at' = NULL.

Phase 2 (48-72h): REMINDER + PARALLEL ALT SEARCH
                  - Email/push reminder do actora: "John's Chain Flow to Klaus is waiting"
                  - System w tle: Deep Chain alt path search excluding current actor
                    → jeśli znaleziona alt path → notify initiator "Alternative path available"
                    → initiator może: (a) Wait for actor, (b) Switch to alt path (cancels pending step)
                  - reminder_sent_at = now()

Phase 3 (>72h):   AUTO-ACTION
                  - IF alt path found AND initiator preferencja = "prefer_alt" (configurable):
                      → skip aktualny step, przenieś chain_flow do alt actor
                      → current step status='skipped', actor dostaje notification "Opportunity missed"
                      → brak bounty share dla skipped actora
                  - ELIF alt path NOT found:
                      → chain_flow status='expired', initiator notified "Chain could not be completed"
                      → opcja: retry Cold Deal, direct message (jeśli tier pozwala), czy rozważ inne target
                  - ELSE (default, per SESJA_04 "OPCJA C"):
                      → alt path dostępna + initiator preferencja nie ustawiona → prompt initiator
                        "Your step with Anna has timed out. Would you like to use Marcus-Lisa path instead?"
                      → initiator podejmuje decision (24h response window, potem auto-alt)
```

**Initiator preferences** (new setting `users.chain_flow_auto_reroute BOOLEAN DEFAULT false`): jeśli `true`, Phase 3 auto-selects alt path bez promptu. Default `false` wymaga explicit consent.

**Emit events na każdym phase transition:**
- `chain_flow_step.reminder_sent` (Phase 2 entry)
- `chain_flow_step.timeout` (Phase 3 entry, step marked skipped/timeout)
- `chain_flow.alt_path_suggested` (Phase 2 lub 3, podczas decyzji initiator)
- `chain_flow.expired` (final state, no more paths)

**Implementation**: BullMQ `chain-flow-timeout-processor` cron co 1min; queryuje `chain_flow_steps WHERE status='pending'` z timeout brackets. Patrz task 37A (Phase 2).

#### 7.2.5. Bounty setup, negotiation & distribution (per SESJA_04 §B)

**1. Bounty setup (initiator przy chain creation):**

Initiator wybiera **jeden z dwóch trybów** (`bounty_type_enum ∈ {fixed, percentage}`):

| Tryb | Pole | Minimum | Default suggested |
|------|------|---------|-------------------|
| `fixed` | `bounty_amount_cents INT` | Min 1% `estimated_deal_value_cents` (walidacja application-side) | Nie — user musi podać |
| `percentage` | `bounty_percentage DECIMAL(5,2)` | 1.00 (1%) | 2.00% (recommended range 1-3%) |

Initiator również wybiera `bounty_trigger_enum ∈ {meeting, deal_room_created, deal_closed}`:

| Trigger | Kiedy wypłata | Commitment level | Rekomendowany dla |
|---------|--------------|------------------|-------------------|
| `meeting` | Potwierdzone spotkanie między initiator i target | Niski | Quick Deals, prospecting |
| `deal_room_created` | Deal Room założony + NDA signed (jeśli required) | Balanced (**default**) | Większość B2B |
| `deal_closed` | `deal_rooms.status='closed_won'` | Wysoki | Large deals >€100k |

UI pokazuje estimated split preview: "Bounty pool €2,000 ÷ 3 intermediaries = ~€667 each, G-BOSS fee €200 (10%), net per person ~€600" (per SESJA_04 §B "BOUNTY SETUP FLOW").

**2. Intermediary proposal (optional):**

Gdy pośrednik forwarduje chain, może dodać `bounty_proposal_amount_cents` + `bounty_proposal_reason TEXT` (visible przy finalizacji). Kolumny już w `chain_flow_steps` (§4.2). UI: "Propose different terms (optional)" checkbox → form z proposed amount + reason. Propozycja nie zmienia finalnego podziału — pokazuje się inicjatorowi przy `deal_closed` (patrz niżej).

**3. Final negotiation at deal close (per SESJA_04 §B "FINAL BOUNTY NEGOTIATION"):**

Przy `deal_rooms.stage='closed_won'`, before `deal_room.closure_saga` emits `bounty.distribute`:

```
1. UI pokazuje initiator bounty breakdown:
   - Each intermediary: base_share, proposed_amount (if any), reason
   - Total base pool, G-BOSS fee 10%, net to intermediaries
2. Initiator decyduje per intermediary z proposal:
   [A] Accept proposal (total pool increases)
   [B] Counter-offer (initiator proposes mid-amount, intermediary must re-accept 48h)
   [C] Keep equal base split (decline proposal)
   [D] Reduce total pool (only if both parties — initiator + target — agree, min 1%)
3. Target (druga strona deal) MUSI approve final distribution przed payout (per SESJA_04 §B).
   - Jeśli Target disagrees w 48h → dispute filing path.
4. Jeśli obie strony zgodzą się → insert `bounty_obligations` rows per intermediary + G-BOSS fee row.
```

**4. Distribution algorithm (extends §7.4 `calculate_bounty_shares`):**

```python
def finalize_bounty_distribution(
    chain_flow_id: UUID,
    deal_room_id: UUID,
    initiator_approvals: dict[UUID, int],  # intermediary_id → approved_cents
    target_approved_total: int,
    proposals: dict[UUID, tuple[int, str]],  # intermediary_id → (proposed_cents, reason)
) -> BountyDistribution:
    active_intermediaries = [s.actor_id for s in chain_flow.steps
                             if s.status == 'forwarded']
    # CP-5: TARGET ∉ intermediaries (per SESJA_04 continuation notes)
    assert chain_flow.target_id not in active_intermediaries

    # Equal base split (default)
    base_pool = initiator_approvals.get('base_pool', compute_base_pool(chain_flow, deal_room))
    base_per_person = base_pool // len(active_intermediaries)
    remainder = base_pool - base_per_person * len(active_intermediaries)

    # Apply initiator approvals (can increase per person if proposal accepted)
    shares = {}
    total = 0
    for actor in active_intermediaries:
        approved = initiator_approvals.get(actor, base_per_person)
        shares[actor] = approved
        total += approved

    # Target must approve total
    assert total <= target_approved_total, "Target did not approve this distribution"

    # Remainder to first intermediary (arbitrary but deterministic)
    shares[active_intermediaries[0]] += remainder

    # G-BOSS fee = 10% of total distributed to intermediaries
    gboss_fee = total // 10
    return BountyDistribution(
        intermediary_shares=shares,
        gboss_fee_cents=gboss_fee,
        total_obligation_cents=total + gboss_fee,
    )
```

**5. Payout flow (per SESJA_04 §B "WYPŁATA" + SESJA_05 §K decision):**

MVP V1.0 model (**off-platform bounty + Stripe-collected G-BOSS fee**, per SESJA_05 §K1):

1. `bounty_obligations` rows created z `status='pending'`. Debtor = initiator. Creditor = intermediary.
2. Initiator widzi "Bounty obligations" panel: każdy row z intermediary payment info (IBAN/SWIFT lub Stripe Connect account) + [Mark as paid] + [Upload payment proof] CTA.
3. Payment proof (PDF, PNG, JPG ≤10MB) upload do `deal_room_documents` z `category='bounty_proof'`, link w `bounty_obligations.payment_proof_document_id`.
4. Intermediary receives notification "Jan marked bounty €450 as paid — please confirm" → `POST /bounty-obligations/:id/confirm` (accept/dispute).
5. **G-BOSS fee (10%)** zawsze przez Stripe Checkout (`gboss_fee_payments` table), split opcje: `full` (initiator pays), `split_50_50` (both pay €50 each), `custom` (negotiated per deal). Deal Room **nie może** osiągnąć `closed_won` FINAL state dopóki `gboss_fee_payments.status='completed'` (gate in closure saga).
6. Automatyczna invoice generation (VAT zgodnie z country): EU B2B valid VAT → reverse charge (0%), EU B2C → local VAT (Poland 23%), non-EU → no VAT. Stored w `gboss_fee_payments.invoice_url`.

**V1.1 upgrade path**: Stripe Connect Express dla intermediaries → auto-payout z initiator's card przy deal close (eliminuje off-platform proof), escrow option, minimum closing fee per tier (open decision, per SESJA_05 Part K4).

**No-bounty deal flow (per SESJA_05 §K4):** Deal Room bez introducers (Direct, Cold Deal w ramach tier match) → `bounty_pool_cents = 0` → `gboss_fee = 0` → close proceeds bez payment. Users still muszą confirm value + upload payment proof + rate each other (§7.3 rating flow unchanged).

### 7.3. Deal Room State Machine

#### 7.3.0. Trial participation rules (PROP-7.1)

> **Source:** Requirements PROP-7.1 — **MVP V1.0 ZMIANA SPECYFIKACJI**. Oryginalna reguła "Trial NIE MOŻE uczestniczyć w Deal Rooms" została **zrewidowana**: Trial może być **zaproszony jako invited party**, ale nie może tworzyć / zamykać / monetyzować.

**Trial permissions w Deal Rooms (FINALNE, MVP V1.0):**

| Action | Trial | Member+ |
|--------|-------|---------|
| Create Deal Room | ❌ `E4031 TIER_UPGRADE_REQUIRED_CREATE_DEAL_ROOM` | ✅ |
| Be invited to Deal Room as `role='principal'` | ✅ | ✅ |
| Be invited to Deal Room as `role='team_member'` / `observer` / `introducer` | ✅ | ✅ |
| Send messages, view documents | ✅ (jeśli participant) | ✅ |
| Sign NDA | ✅ (jeśli participant + NDA template na nich) | ✅ |
| Upload documents | ✅ (jeśli participant z `can_upload_documents=true`) | ✅ |
| Vote in decisions (bilateral consent) | ❌ (even jeśli principal-like — vote blocked by tier guard) | ✅ |
| Initiate stage transition | ❌ | ✅ |
| Close Deal Room (won/lost/cancelled) | ❌ `E4032 TIER_UPGRADE_REQUIRED_CLOSE_DEAL` | ✅ (principal only) |
| Rate counterparty post-close | ❌ (invisibility — rating stays null) | ✅ |
| File dispute | ❌ `E4033 TIER_UPGRADE_REQUIRED_DISPUTE` | ✅ |

**Implementation via `@RequiresTier` decorator + `deal_room_participants.role` check:**

```typescript
// apps/api/src/modules/deal-rooms/deal-rooms.controller.ts
@Post(':id/close')
@RequiresTier('member')   // blocks trial
async closeDealRoom(@Param('id') id: string, @CurrentUser() user: User) { ... }

@Post(':id/messages')
// NO tier guard — trial can send messages if they're participant
async sendMessage(...) {
  await this.authService.assertParticipant(user.id, dealRoomId);
  ...
}
```

**Rationale (from PROP-7.1):** Deal Room to core value proposition. Jeśli Trial nie może go zobaczyć, nie widzi wartości platformy i nie konwertuje. Dopuszczenie do uczestnictwa (ale nie create/close) pokazuje value + motywuje do upgrade. Monetization protection utrzymana: critical actions (create, close, rate, dispute) wymagają płatnego tieru.

**Conversion hooks (trial user w Deal Room):**
- Banner w Deal Room: *"Upgrade do Member aby tworzyć własne Deal Rooms i zamykać deale. Founding Member: 50% off przez 12 miesięcy."*
- Przy próbie akcji blocked: inline upsell modal z tier comparison + Founding counter visibility
- Tracked conversion event: `trial_deal_room_exposure` (wchodzi do PostHog funnel)

**Inwariant dla Property 5 (tier gating universal):** regulamin wymaga że Trial user w Deal Room **nie przechodzi** przez żaden tier-guarded endpoint (close, vote, rate, dispute). Istniejący Property 5 PBT test rozszerzony o Deal Room-specific checks.

**Migration note:** istniejące konta w stanie trial pozostają bez zmian (nie były wcześniej w Deal Roomach). Dla nowych trial signups — flag `can_be_invited_to_deal_rooms = true` (default true w `user_profiles`), opt-out w settings.

#### 7.3.1. Storage & Retention pricing

Per SESJA_05 §H — pricing matrix dla Deal Room storage i retention extensions. Pricing jest **per-Deal-Room** (jednorazowy zakup), nie per-user.

**Base storage per Deal Room type:**

| Deal Room type | Base storage | Retention (included) |
|----------------|--------------|----------------------|
| Trial as invited (no Trial can create) — use creator's tier allocation | creator's tier | creator's tier |
| Standard (any combo of Member/Partner/VIP) | 1 GB | 12 months after close |
| VIP + VIP | 1 GB | 12 months |
| Elite + (any other) | 1 GB | 12 months |
| Elite + Elite (Elite Vault, V1.1 E2EE) | 10 GB | 12 months |

**Storage upgrades** (one-time purchase, stackable per Deal Room):

| Add-on | Price |
|--------|-------|
| +5 GB | €9.99 |
| +10 GB | €14.99 |
| +25 GB | €29.99 |
| +50 GB | €49.99 |
| +100 GB | €79.99 |

**Retention extensions** (purchased after 12-month base period):

Standard Deal Room (base 1GB):
- +12 months: €4.99
- +24 months: €7.99
- +60 months: €14.99
- Lifetime: €49.99

Elite Vault (base 10GB):
- +12 months: €19.99
- +24 months: €34.99
- +60 months: €69.99
- Lifetime: €199.99

**Extra storage retention** (per GB over base, prorated): **€0.99/GB per 12 months** extension. Applies gdy Deal Room ma storage upgrades — `extension_fee = base_extension + (extra_GB * €0.99 * period_years)`.

**Schema support:** tabele `deal_room_storage_purchases` i `deal_room_retention_extensions` (MIGRATION 007) zapisują per-Deal-Room purchases z Stripe charge ID. Background job (daily) sprawdza Deal Rooms approaching `retention_expires_at` i wysyła notification 30/7 dni przed wygaśnięciem z CTA do extension purchase.

#### 7.3.1a. Stage-by-stage specification (per SESJA_05 §B Q1 "Smart Stages")

Szczegółowa specyfikacja 6 Core Stages z per-stage triggerami, durationami i exit implications. Każdy stage ma UI indicator + configurable notifications dla inactivity warnings.

| Stage | Trigger (entry) | Max duration | Exit consequence (rating) | Next step (happy path) |
|-------|-----------------|--------------|---------------------------|------------------------|
| `intro` | Deal Room created (chain / direct / cold) | **7 dni** (potem auto-archive warning, 30 dni → auto-cancel jeśli brak ruchu) | No rating impact (grace period) | → NDA (if required) OR → Discovery (if skipped) |
| `nda` | Either party requests (or auto-trigger, patrz §7.3.1b) | **14 dni** na podpisanie przez obie strony | Widoczne jako "NDA stage dropout" (neutral) | → Discovery po obu podpisach |
| `discovery` | Both signed NDA (or mutual skip) | **Unlimited** (inactivity warning po 30 dniach bez messages / documents) | "Exited at Discovery" (neutral) | → Proposal (either submits) |
| `proposal` | Either party submits formal `deal_room_proposal` | **30 dni** per round (extendable both agree, max 3 rounds default) | "Deal not concluded — Proposal stage" (mild negative signal w Trust Score Activity) | → Agreement (both accept terms) |
| `agreement` | Both accept final proposal terms | Zależy od complexity (warning po 60 dniach) | "Deal failed at Agreement" (negative Trust Score signal) | → Closed (both e-sign + confirm) |
| `closed` | Contract signed + both confirm completion | — | Substate: `closed_won` / `closed_lost` / `closed_cancelled` (patrz §7.3.1c) | Rating window 14 dni + dispute window 30 dni |

**Optional sub-stages (per SESJA_05 §B Q1, Partner+ tier gating):**

- Stage 3 DISCOVERY sub-stages: `3a. Information Request` / `3b. Q&A Session` / `3c. Site Visit / Demo` — useful dla enterprise deals.
- Stage 4 PROPOSAL sub-stages: `4a. Initial Offer` / `4b. Counter-Offer` / `4c. Negotiation Round(s)` / `4d. Final Terms` — automatic tracking przez `deal_room_proposals.version + counter_to_proposal_id`.
- Stage 5 AGREEMENT sub-stages: `5a. Due Diligence` (VIP/Elite only — checklist template) / `5b. Contract Draft` / `5c. Legal Review` (Elite opcja zewnętrznego review) / `5d. Signing`.

Sub-stages implementowane w `deal_rooms.substage VARCHAR(20) NULL` (nullable — puste dla Quick Deals i Member tier); Partner+ tier unlocks UI toggle. `deal_room_stage_history` rejestruje każdy substage change dla audytu.

**Stage change logic (per SESJA_05 §B Q1 "Stage Change Logic"):**

```
intro → nda         Either requests, OTHER accepts OR skips
intro → discovery   Both agree to skip NDA (logged "NDA waived by mutual consent")
nda → discovery     Both sign NDA
discovery → proposal Either submits first proposal
proposal → agreement Both parties accept final terms (deal_room_proposals.status='accepted')
agreement → closed   Both e-sign + confirm closure_type

SPECIAL TRANSITIONS:
ANY → exit          Unilateral (one party leaves) — deal_rooms.status='closed_cancelled', exit logged
ANY → dispute       Either files dispute — status='disputed', rating reveal PAUSED until resolved
ANY → pause         Both agree — status='paused', max 90 days, auto-resume or auto-cancel
```

#### 7.3.1b. NDA auto-trigger thresholds (per SESJA_05 §B Q2 "Smart NDA")

NDA jest **opcjonalne** — ale system **aktywnie zachęca** via value-based prompts. Per SESJA_05:

| Trigger condition | UI behavior | Kto może skip |
|-------------------|-------------|---------------|
| `deal_rooms.estimated_value_cents >= 1_000_000` (€10,000) | Popup "NDA recommended" przy stage='intro' — can dismiss | Either party |
| `deal_rooms.estimated_value_cents >= 5_000_000` (€50,000) | "NDA strongly recommended" modal — visible in header banner until addressed | Either party (but banner persists) |
| `deal_rooms.estimated_value_cents >= 10_000_000` (€100,000) | "Skip NDA" requires reason (free-text, logged w `deal_room_stage_history.notes`) + both parties click explicit "Proceed without NDA" | Both must confirm |
| Sensitive industry tag (`business_categories.tags @> 'defense'` / `'pharma'` / `'fintech'`) | "NDA strongly recommended" | Both must confirm |
| `users.settings->>'always_require_nda' = 'true'` (either participant) | **Cannot skip** — NDA hard-required | Neither |

**NDA can be added LATER at any stage** (patrz `deal_rooms.nda_signed_at` — może być set nawet po stage='proposal'). Post-hoc NDA zabezpiecza tylko future communications (zgodnie z template "confidential information exchanged from date of signing onwards" clause).

**NDA template library (per SESJA_05 §B Q2 + §C NDA PER TIER matrix):**

| Template name | Scope | Tier unlock |
|---------------|-------|-------------|
| `nda_mutual_standard` | G-BOSS Standard (balanced, one-click, 3-year term default) | Member+ |
| `nda_mutual_industry_tech` | Tech-specific (includes source code, API keys, algorithms clauses) | Member+ |
| `nda_mutual_industry_finance` | Finance-specific (trading strategies, client lists, proprietary models) | Member+ |
| `nda_mutual_industry_manufacturing` | Manufacturing (designs, suppliers, production processes) | Partner+ |
| `nda_unilateral_std` | One party disclosing (e.g., investor evaluating startup) | Partner+ |
| `nda_mutual_with_custom_clauses` | Base template + custom clauses editor (rich text) | VIP+ |
| Custom upload (PDF z template engine vars) | Upload własnego PDF z `{{party_1_name}}` itp placeholderami | Member+ (wszyscy paid tiers per SESJA_05 §C decision) |
| Custom upload + external e-sign integration (DocuSign / HelloSign) | External signing service redirect | Elite only |

**NDA templates library quota** (persist custom uploaded template for reuse):

| Tier | Saved templates limit |
|------|-----------------------|
| Trial | 0 (cannot sign NDAs per CP-3) |
| Member | 3 |
| Partner | 10 |
| VIP | 25 |
| Elite | Unlimited |

Seed data w `nda_templates` (migration 007): 6 built-in templates `nda_mutual_standard`, `nda_mutual_industry_tech/finance/manufacturing`, `nda_unilateral_std`, `nda_mutual_with_custom_clauses`.

**Variable placeholder inventory** (extended z §7.3 existing list, per SESJA_05 §B Q2 "NDA Template Structure"):

```
SECTION 1 (Parties):   {{party_1_name}}, {{party_1_company}}, {{party_1_country}},
                        {{party_1_address}}, {{party_1_verified_badge}}
                        {{party_2_name}}, {{party_2_company}}, {{party_2_country}},
                        {{party_2_address}}, {{party_2_verified_badge}}
SECTION 2 (Definitions):  {{deal_room_title}}, {{deal_room_id}}, {{confidentiality_scope}}
SECTION 4 (Term):         {{term_months}} (default 36, range 12-60), {{effective_date}}
SECTION 5 (Jurisdiction): {{governing_law}} (auto-suggest based on countries; editable),
                          {{jurisdiction}} (Warsaw courts default; editable),
                          {{arbitration_clause}} (include/exclude toggle)
SECTION 6 (G-BOSS):       {{platform_record_keeper_clause}} (fixed, auto-inserted)
SECTION 7 (Signatures):   {{signature_date}}, {{signature_timestamp_utc}},
                          {{signature_ip}}, {{signature_user_agent}},
                          {{document_sha256}}
```

#### 7.3.1c. Close flow detail (per SESJA_05 §G "Transaction Confirmation System")

Model: **off-platform payment z mandatory bilateral confirmation** (per SESJA_05 §G decision, MVP V1.0):

**Step 1 — Closure initiation:**
1. Either party clicks "Close as Won/Lost/Cancelled" CTA (tier-gated: must be `principal` role).
2. Form: `closure_type ∈ {won, lost, cancelled}`, `final_value_cents` (required dla won/lost), `currency`, `deal_type ∈ {one_time, ongoing, partnership}`, optional `closure_notes`.
3. Status → `closed_pending_confirmation` (intermediate state, not in enum — w `deal_room_closures.status`).

**Step 2 — Payment proof upload (dla won):**
1. Initiator uploads proof do `deal_room_documents` (category=`bounty_proof` or `payment_confirmation`).
2. `deal_room_transaction_confirmations` row z `status='pending'`, `confirmed_by=initiator_id`, `declared_amount`, `proof_document_id`.

**Step 3 — Counterparty verification:**
1. Notification do counterparty "Confirm deal closure: €50,000, payment proof attached".
2. Counterparty choices:
   - **Confirm** — status='confirmed_by_other', deal proceeds to `closed_won`.
   - **Partial** — enter own declared amount z mismatch flag (`amount_discrepancy_cents`). Triggers mediation (G-BOSS staff mediator auto-assigned).
   - **Dispute** — goes directly to Dispute Resolution (§12.0) with deal_room_id linked.
3. 14-day response window; silent = default to Confirm (but logged).

**Step 4 — Final status + saga trigger:**
1. `deal_rooms.status` → `closed_won` / `closed_lost` / `closed_cancelled` / `disputed`.
2. Emit `deal_room.closed` event → Deal Room Closure Saga (§9.3) triggered.
3. Saga wykonuje: bounty obligations creation (if Chain Flow), G-BOSS fee Stripe checkout, rating window open, retention countdown start.

**Closure sub-state semantics:**

| Sub-state | Oznacza | Trust Score impact (per §7.1) | Bounty payout |
|-----------|---------|-------------------------------|---------------|
| `closed_won` | Deal completed successfully, value declared & confirmed | +2 Transakcje, +0.25-0.5 per rating⭐ (per §7.3 rating table) | YES (if Chain Flow) |
| `closed_lost` | Deal reached Agreement / Proposal advanced stage ale nie zrealizowany (partner refused sign, project fell through) | -1 Transakcje (mild); rating still required | NO (chain_flow.status='expired_post_agreement', intermediaries keep "good will" signal) |
| `closed_cancelled` | Mutual agreement to cancel (any stage) | Neutral (0 impact) | NO (no obligations created) |
| `disputed` | Dispute filed within 30 days post-close — rating + payout PAUSED | Pending (depends on dispute resolution) | PAUSED until `dispute.resolution` set |

#### 7.3.1d. Deal Room Types / templates (per SESJA_05 §D)

Deal Room `deal_type` enum (w `deal_rooms.deal_type`) wpływa na default settings i UI hints. **MVP V1.0 ships `standard` + `quick` + `enterprise`**; `partnership` i `investment` w V1.1.

| `deal_type` | Typical value | Default stages enabled | Default NDA | Default sub-stages | MVP |
|-------------|---------------|------------------------|-------------|---------------------|-----|
| `quick` | <€5,000 | 4-stage (intro, discovery, proposal, closed) — NDA always skipped by default | Off (can add-on) | None | ✅ V1.0 |
| `standard` | €5k-€100k | Full 6-stage | Recommended (per §7.3.1b auto-trigger) | Available Partner+ | ✅ V1.0 |
| `enterprise` | >€100k | Full 6-stage + mandatory sub-stages (due_diligence required) | Required (cannot skip w Step 2) | Mandatory for VIP/Elite | ✅ V1.0 |
| `partnership` | Ongoing relationship | 6-stage + milestone tracking + recurring rating requests (quarterly) | Required | Available | V1.1 |
| `investment` | M&A, cap raises | Data room features, term sheets, investor checklists | Required + industry template | Mandatory | V1.1 / V2.0 |

**Quick Deal simplified close**: zamiast full transaction confirmation flow, both parties click "Deal Done" + amount + rating w jednej modalnej akcji. Lower friction dla małych dealów gdzie overhead > value.

#### 7.3.1e. Document access control & versioning (per SESJA_05 §B Q3)

Rozszerzenie §7.3 Document management flow:

**Per-document permissions** (kolumny w `deal_room_documents` — migration 007):

| Pole | Semantyka |
|------|-----------|
| `visibility ENUM('all_participants', 'specific_users', 'nda_signed_only')` | Default `all_participants`. `specific_users` → pole `allowed_users UUID[]` wymusza ACL. `nda_signed_only` → RLS check na `deal_room_nda_signatures` |
| `allow_download BOOLEAN DEFAULT true` | Jeśli false → tylko in-browser preview (PDF.js rendered, no file download link) |
| `allow_print BOOLEAN DEFAULT true` | Jeśli false → CSS `@media print { body { display:none } }` + detection via client-side heuristics (no server-side guarantee, flagged w audit log) |
| `expires_at TIMESTAMPTZ NULL` | Auto-revoke access po czasie. Job daily sprawdza & sets `status='archived'` |
| `version INT DEFAULT 1` | Version tracking |
| `previous_version_id UUID REFERENCES deal_room_documents(id)` | Self-reference — creates version chain |

**Version control flow**: gdy user uploaduje plik z same filename + same uploader → system detects jako nową wersję → `version++`, `previous_version_id = (old_doc.id)`, old doc status='archived' ale retrievable. UI pokazuje "v3 (current) — 2 earlier versions" z diff view (Partner+ tier).

**Watermarking (MVP V1.0 — invisible watermark):**

- Every PDF/image uploaded przechodzi przez serverless function `apps/api/src/services/documents/watermark.ts`.
- Invisible watermark (steganography w metadanych PDF lub LSB w obrazach) encodes: `deal_room_id || viewer_user_id || timestamp || user_ip_hash`.
- Download API endpoint `GET /deal-rooms/:id/documents/:doc_id/download` **re-watermarks** z aktualnym viewer_id (per-download personalization) przed zwrotem signed URL.
- **Visible watermark** (V1.1 add-on, opt-in per document): semi-transparent "CONFIDENTIAL — [User Name] — [Timestamp]" overlay w corners.
- Purpose: traceability jeśli dokument leak public (G-BOSS może reverse-lookup viewer_id z watermark sample).

**Document categories** (seeded w migration 007, patrz SESJA_05 §B Q3 "Document Categories"):

```
'nda_legal' | 'company_info' | 'financial' | 'technical' |
'proposal' | 'due_diligence' | 'correspondence' | 'bounty_proof' |
'payment_confirmation' | 'general'
```

UI groupuje dokumenty wg `category` do foldery "📁 NDAs & Legal / 📁 Financial / ..." per SESJA_05 §B Q3 list.

#### 7.3.1f. 6-stage model state diagram

```
                  ┌──────────┐
                  │  INTRO   │ ← dealer room created (from Chain Flow / Direct / Cold Deal)
                  └─────┬────┘
        (either requests NDA   ─┐    ┌─ (both skip NDA, bilateral)
         OR auto on high value)  │   │
                  ▼              │   ▼
                  ┌──────────┐   │   ┌─────────────┐
                  │   NDA    │───┴──→│ DISCOVERY   │
                  └─────┬────┘       └──────┬──────┘
             (both sign)                   │
                                (either submits proposal)
                                            ▼
                                     ┌─────────────┐
                                     │  PROPOSAL   │ ← multi-round negotiation
                                     └──────┬──────┘
                                (both accept terms)
                                            ▼
                                     ┌─────────────┐
                                     │ AGREEMENT   │ ← DD, contract draft, legal review (VIP/Elite)
                                     └──────┬──────┘
                                (both e-sign + confirm)
                                            ▼
                                     ┌─────────────┐
                                     │  CLOSED     │ → CLOSED_WON / CLOSED_LOST / CLOSED_CANCELLED
                                     └─────────────┘

            ANY STAGE → EXIT (unilateral, rating history preserved)
            ANY STAGE → DISPUTE (30-day window)
            ANY STAGE → PAUSE (both agree, max 90d)
```

Valid transitions zakodowane w kodzie + walidowane check-constraintem:

```sql
ALTER TABLE deal_rooms ADD CONSTRAINT valid_stage_transition CHECK (
  -- walidowane w triggerze, sprawdzamy stage + status kombinacje
  true   -- trigger poniżej
);

CREATE OR REPLACE FUNCTION validate_stage_transition() RETURNS TRIGGER AS $$
BEGIN
  IF TG_OP = 'UPDATE' AND OLD.stage <> NEW.stage THEN
    IF NOT (
      (OLD.stage = 'intro'      AND NEW.stage IN ('nda','discovery')) OR
      (OLD.stage = 'nda'        AND NEW.stage = 'discovery') OR
      (OLD.stage = 'discovery'  AND NEW.stage = 'proposal') OR
      (OLD.stage = 'proposal'   AND NEW.stage = 'agreement') OR
      (OLD.stage = 'agreement'  AND NEW.stage = 'closed')
    ) THEN
      RAISE EXCEPTION 'Invalid stage transition: % → %', OLD.stage, NEW.stage;
    END IF;
  END IF;
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER deal_room_stage_validation
  BEFORE UPDATE ON deal_rooms
  FOR EACH ROW EXECUTE FUNCTION validate_stage_transition();
```

#### Bilateral consent

Każda zmiana stage (poza EXIT/PAUSE unilateral dla INTRO) wymaga decyzji:

```
1. User A: POST /deal-rooms/:id/advance-stage { to: 'proposal' }
   → INSERT deal_room_decisions (type='stage_advance', payload={to:'proposal'},
     required_approvals=N_principals, proposed_by=A)
   → INSERT deal_room_votes (decision_id, voter_id=A, vote='approve')
2. User B: POST /deal-rooms/:id/advance-stage { to: 'proposal' }  (idempotency key)
   → INSERT deal_room_votes (decision_id, voter_id=B, vote='approve')
   → Jeśli liczba approve = required_approvals → decision.status='approved',
     UPDATE deal_rooms.stage='proposal' (trigger waliduje).
   → Emit event 'deal_room.stage_changed'.
```

#### Immutable history

- `deal_room_messages` — append-only (trigger blokuje UPDATE/DELETE).
- `deal_room_documents` — `uploaded_at` + `sha256` niezmienialne. Delete dozwolony tylko przed stage `closed`, + zapisujemy do `document_deletion_log`.
- `deal_room_decisions` + `deal_room_votes` — never delete.

#### Document management flow

1. **Upload:** `POST /deal-rooms/:id/documents` multipart. Service: (a) waliduje MIME + rozmiar (≤50MB), (b) liczy SHA-256, (c) upload do Supabase Storage w path `deal-rooms/{id}/{uuid}_{filename}`, (d) INSERT `deal_room_documents`, (e) `UPDATE deal_rooms.storage_used_bytes`, (f) emit event.
2. **Access:** `GET /deal-rooms/:id/documents/:doc_id/signed-url` — zwraca Supabase Storage signed URL (TTL 5 min). RLS sprawdza uczestnictwo + rolę (introducer=nie, creator/principal/team=tak).
3. **Watermarking** (V1.1): serverless function dodaje invisible watermark `user_id + timestamp` do PDF przy download.
4. **Audit:** każdy download/view logowany do `document_access_log`.

#### NDA e-signature

- Templates w `legal_documents` (types: `nda_mutual`, `nda_unilateral`, `nda_industry`).
- User wybiera template lub uploaduje custom PDF.
- Signing: obie strony `POST /deal-rooms/:id/nda/sign` z body `{ template_id | document_id, accepted: true }`.
- Service zapisuje `deal_room_nda_signatures`: `user_id, timestamp, ip, user_agent, document_sha256`.
- **Legal binding** (EU/US/UK): timestamp + IP + device fingerprint + hash dokumentu — zgodne z eIDAS (Simple Electronic Signature) i ESIGN Act.
- Gotowy signed PDF (wygenerowany z template + signatures overlay) zapisywany w storage immutable.
- Trial users NIE mogą podpisywać NDA (CP-3).

**Template variable placeholders** (per SESJA_05 §B — used in Markdown body, resolved przy rendering):

```
{{party_1_name}}, {{party_1_company}}, {{party_1_country}}, {{party_1_address}}
{{party_2_name}}, {{party_2_company}}, {{party_2_country}}, {{party_2_address}}
{{deal_room_title}}, {{deal_room_id}}, {{effective_date}}
{{term_months}}                              — default 24, configurable per template
{{governing_law}}                            — default 'Polish law', auto per party countries
{{jurisdiction}}                             — default 'Warsaw courts', auto z governing_law
{{confidentiality_scope}}                    — template-specific ("technology", "financial", "all")
```

Rendering pipeline: markdown body → template engine (Handlebars) → sanitization → preview → signatures overlay → PDF (puppeteer). Immutable PDF zapisany w S3 z SHA-256 hash w `deal_room_ndas.document_hash` (jeżeli custom upload — hash przy upload; jeśli template — hash po rendering).

#### Rating simultaneous reveal

Reguły odsłonięcia (simultaneous reveal) mają zapobiec retaliation bias:

```python
# Rating flow
# 1. Close deal → INSERT do deal_room_ratings z revealed_at=NULL
#    Oba ratings zapisane niezależnie (obie strony NIE widzą swojego dopóki drugie nie oceni)
# 2. Gdy oba ratings są obecne LUB minęło 14 dni → UPDATE revealed_at=now() dla obu
# 3. Scheduled job: co godzinę sprawdza Deal Rooms closed > 14 dni ago z ratings missing → force reveal.

# Widoczność:
def get_rating(deal_room_id, requester_id):
    ratings = db.query("""
      SELECT * FROM deal_room_ratings
      WHERE deal_room_id = $1 AND revealed_at IS NOT NULL
    """, deal_room_id)
    return ratings  # puste jeśli jeszcze nie reveal
```

**Rating dimensions** (per SESJA_05 §C1 — mandatory przy close):

1. **Overall rating** (1-5⭐) — satysfakcja ogólna z dealu
2. **Communication rating** (1-5⭐) — response time, clarity, professionalism
3. **Reliability rating** (1-5⭐) — did what they said, met deadlines
4. **Fairness rating** (1-5⭐) — reasonable negotiation, honest representation
5. **Would work again?** (Yes / Maybe / No) — boolean-like 3-state

**Written feedback fields** (dwa niezależne pola):

- `private_feedback TEXT` — **visible to recipient + G-BOSS ops only**. Wpływa na AI Matchmaker future matching ("avoid similar partners" signal), nie pojawia się publicznie.
- `public_review TEXT` — opcjonalne, visible on reviewed user's profile jeśli rater oznaczył `is_public = true`. Jeden public review per rater per rated. Counts toward recommender count w Kategoria 2 (§7.1.2) jeśli trust_score ratera ≥ 50.

**Additional mandatory metadata** (must match between both parties, or explain mismatch):

- `deal_outcome`: completed_successfully / partially_completed / not_completed
- `deal_value_cents`: zadeklarowana wartość (hidden from public, używana do `transactions_deal_value` w Trust Score)
- `deal_type`: one-time / ongoing / partnership

**Introducer ratings** (if Chain Flow): dla każdego active introducera w chain:

- `introducer_helpfulness` (1-5⭐)
- `introducer_quality_of_intro` (was the vouch accurate?)
- `would_request_intro_through_them_again` (Yes / Maybe / No)

**Rating → Trust Score impact** (wpływa na kategorię Transakcje, per §7.1.2):

- 5⭐: +0.5 pkt Transakcje ratings component
- 4⭐: +0.25 pkt
- 3⭐: 0 (neutral)
- 2⭐: -0.25 pkt
- 1⭐: -0.5 pkt + flag `review_required` (manual review jeśli multiple 1⭐ w krótkim czasie)

**Minimum sample:** 5 ratings required zanim `transactions_ratings` component liczy się do Trust Score (anti-gaming: single bad rating nie ma disproportionate impact).

**Reminders:** email/push na Day 3, 7, 13 po close jeśli user nie ocenił. Day 14 = auto-neutral + flag "Did not rate" (visible w user's Trust Score breakdown, soft penalty w Activity).

#### 7.3.1g. Milestones & Celebrations (PROP-16)

> **Source:** Requirements PROP-16 — **MVP V1.0 MUST HAVE** (explicit "MVP V1.0: Stage transitions, Deal closure celebration, Progress indicators"). Celebracje i progress indicators to **gamification layer** zwiększający conversion trial→paid (shared achievements budują emotional attachment). V1.1 rozszerzenie o milestone badges + LinkedIn share.

**MVP V1.0 komponenty:**

**1. Stage Transition Celebrations** — przy każdym stage transition w `deal_rooms.stage`:
- Frontend (`apps/web/src/components/deal-room/StageTransitionCelebration.tsx`) wyświetla mini-animation (confetti burst 1.5s, React library `react-confetti` + `framer-motion` slide-up notification)
- Toast notification z pozytywnym tonem: *"🎉 Great progress! Deal przeszedł do AGREEMENT"* (lokalizowane PL: *"🎉 Świetny postęp! Deal przeszedł do etapu UMOWA"*)
- Progress bar update z animacją (od poprzedniego % do nowego, `easeInOut` 400ms)
- Shared across participants: wszyscy widzą tę samą animację przez Supabase Realtime broadcast (channel `deal_room:{id}:celebrations`)
- **Accessibility (per §8.19):** respekt `prefers-reduced-motion` — zamiast animacji toast notification z ikonem bez ruchu; audio cues default OFF

**2. Deal Closure Celebration** — przy `deal_rooms.status = 'closed_won'`:
- Full-screen modal (`apps/web/src/components/deal-room/DealClosureCelebration.tsx`) z confetti + "🏆 Deal Closed! Congratulations!"
- Statystyki z cards: *"Czas trwania: {duration} dni | Wartość: €{value} | Rating: {rating}★"* (obie strony)
- Shared with intermediaries: jeśli deal miał chain flow (§7.4), każdy intermediary dostaje notification "You contributed to a €X deal!" + bounty share info
- CTA: "Share on LinkedIn" → **V1.1** (dla MVP tylko "Copy link to deal summary" dla public case study consent opt-in z PROP-8 V1.1)
- **Accessibility:** modal focus-trapped (keyboard Tab cycles inside), ESC dismisses, screen reader announces "Deal closed. Congratulations." w ARIA live region

**3. Progress Indicators** — visible widoczny progress bar na Deal Room header + `apps/web/src/components/deal-room/DealRoomProgressBar.tsx`:
- `% completion` na podstawie stage: `intro=0%, nda=17%, discovery=33%, proposal=50%, agreement=67%, closed=100%`
- Estimated time to close (tooltip): median z `deal_room_closures` dla podobnych `deal_type × value_range` (pokazuje "Average time to close for deals like this: 34 days"); wymaga minimum 50 closed deals w cohorcie → fallback "No benchmark yet"
- Next action highlight: na podstawie current stage + per-participant state — np. *"→ Next: Both parties need to sign NDA"* lub *"→ Next: Submit proposal"*

**Database schema (rozszerzenie MIGRATION 007):**

```sql
CREATE TABLE deal_room_celebrations (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deal_room_id      UUID NOT NULL REFERENCES deal_rooms(id) ON DELETE CASCADE,
    event_type        TEXT NOT NULL CHECK (event_type IN (
        'stage_transition','nda_signed','proposal_accepted','deal_closed_won'
    )),
    from_stage        deal_room_stage,
    to_stage          deal_room_stage,
    triggered_by      UUID REFERENCES users(id),
    triggered_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    viewed_by         UUID[] NOT NULL DEFAULT '{}',      -- array users którzy widzieli celebrację
    celebration_shown BOOLEAN NOT NULL DEFAULT false     -- prevent re-showing po refresh
);
CREATE INDEX idx_deal_room_celebrations_room ON deal_room_celebrations (deal_room_id, triggered_at DESC);

-- V1.1: milestone_badges table (NIE w MVP V1.0)
-- CREATE TABLE milestone_badges (
--   user_id UUID, badge_type TEXT, earned_at TIMESTAMPTZ, deal_room_id UUID
-- );
```

**Implementation note:** celebrations nie wymagają osobnej Property — to UI feature, ale Property 12 (Deal Room valid stage transition) pokrywa fact że celebration jest triggered tylko przy valid transition. Jeśli transition rejected (invalid) → brak celebration.

#### 7.3.1h. Industry Deal Room Checklists (PROP-5 MVP subset)

> **Source:** Requirements PROP-5 (§B Branżowe Deal Room Checklists) — **MVP V1.0 MUST HAVE subset** (explicit "MVP: 2-3 basic templates hardcoded"). Pełna biblioteka z marketplace w V1.1.

**MVP V1.0 ships 3 hardcoded checklists** (per PROP-5.1 core verticals):

| Template name | Deal Room category | Checklist items (min 8, max 15) |
|---------------|-----|-----|
| **Manufacturing Supply** | `deal_type='standard'` + category tag `manufacturing` | 1. Initial RFQ review, 2. Quality certifications check (ISO 9001+), 3. Lead time verification, 4. Sample order (optional), 5. MOQ negotiation, 6. Payment terms (Net 30/60/90), 7. Incoterms agreement, 8. NDA signed, 9. Contract draft reviewed, 10. Delivery schedule locked, 11. QC inspection rights, 12. Force majeure clauses, 13. Warranty period, 14. Final contract signed |
| **SaaS Subscription** | `deal_type='standard'` + category tag `saas`/`tech` | 1. Trial access provisioned, 2. Security review (SOC 2 report, ISO 27001), 3. GDPR/DPA review, 4. Integration feasibility call, 5. Pricing tier confirmation, 6. SLA terms agreed, 7. Support tier clarified, 8. Contract term (1y vs 3y), 9. Renewal terms, 10. Data export clause, 11. Offboarding provisions, 12. Final contract signed |
| **Consulting Engagement** | `deal_type='standard'` + category tag `consulting`/`professional_services` | 1. Scope of work drafted, 2. Milestones defined, 3. Deliverables list, 4. Rate card confirmed (hourly/fixed/milestone), 5. Team composition agreed, 6. NDA + mutual confidentiality, 7. IP ownership clause, 8. Change request process, 9. Payment schedule, 10. Acceptance criteria, 11. Contract signed, 12. Kickoff meeting scheduled |

**Database schema (rozszerzenie MIGRATION 007):**

```sql
CREATE TABLE deal_room_checklists (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deal_room_id      UUID NOT NULL REFERENCES deal_rooms(id) ON DELETE CASCADE,
    template_name     TEXT NOT NULL,  -- 'manufacturing_supply' / 'saas_subscription' / 'consulting_engagement' / 'custom' (V1.1+)
    items             JSONB NOT NULL, -- array of { id, title, description, is_completed, completed_at, completed_by_user_id }
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    completed_at      TIMESTAMPTZ,    -- set when all items is_completed=true
    UNIQUE (deal_room_id)  -- 1 checklist per Deal Room MVP; V1.1 pozwoli na multiple
);

-- Seed data w database/seeds/005_deal_room_checklist_templates.sql
INSERT INTO deal_room_checklist_templates (template_name, applicable_deal_type, items)
VALUES
  ('manufacturing_supply', 'standard', $$[...JSON 14 items...]$$::jsonb),
  ('saas_subscription', 'standard', $$[...JSON 12 items...]$$::jsonb),
  ('consulting_engagement', 'standard', $$[...JSON 12 items...]$$::jsonb);
```

**UX behavior:**
- Przy create Deal Room, creator wybiera `template_name` z dropdown (domyślnie `"none"` = bez checklisty) — opcjonalne!
- Checklist renderowany w sidebar Deal Room view (`apps/web/src/components/deal-room/Checklist.tsx`)
- Każdy item ma checkbox — klick **jakikolwiek participant może zaznaczyć** item jako completed (collaborative)
- Progress indicator (x/y items done) aktualizowany live via Supabase Realtime
- Gdy wszystkie items completed → celebration (§7.3.1g) + auto-suggest transition do next stage
- Items MA być editable pre-stage-lock (przed nda signed); post-nda items locked (append-only — trigger-enforced)

**Trust Score impact:** completion checklisty dodaje +0.5 pkt do Activity category (soft bonus, anti-gaming capped na max 5 pkt/miesiąc z tego source).

**V1.1 rozszerzenia (NIE w MVP V1.0):**
- Custom checklist creation (any user może zaprojektować template)
- Marketplace templates (community contributed)
- Industry-specific checklists (Real Estate, Healthcare, F&B, etc. — dodatkowe 10+ templates)

### 7.4. Chain Flow State Machine

#### States

```
INITIATED              — chain_flow created, 1st step pending
  │
  ▼
IN_PROGRESS            — currently at step N
  │
  ├─▶ COMPLETED        — target accepted
  ├─▶ DECLINED         — target declined
  ├─▶ EXPIRED          — wszystkie ścieżki wygasły (alt paths wyczerpane)
  └─▶ CANCELLED        — initiator anulował
```

Per step (`chain_flow_steps.status`):
```
PENDING    → received_at set, expires_at = received_at + 48h, waiting for action
  ├─▶ FORWARDED  → actor forwarded to next (chosen_next_id set, responded_at set)
  ├─▶ DECLINED   → actor declined with reason
  ├─▶ SKIPPED    → timeout w fazie 2 (po 72h), system szuka alt path
  └─▶ TIMEOUT    → wszystkie faze timeout przekroczone bez akcji
```

**Decline reason taxonomy** (per SESJA_04 §A.Active decline, zapisywane w `chain_flow_steps.decline_reason`):

| Reason code | Label | Trust Score impact | Alt path search |
|-------------|-------|--------------------|-----------------| 
| `no_suitable_contact` | "Nie znam nikogo kto mógłby pomóc" | Brak (neutralne) | Tak |
| `dont_want_to_recommend` | "Nie chcę rekomendować tej osoby" | Brak (to prawo usera, initiator NIE widzi powodu) | Tak |
| `no_time` | "Nie mam teraz czasu" | -0.25 Activity (helpfulness soft) | Tak |
| `target_unavailable` | "Target nie przyjmuje intro / niedostępny" | +0.5 Activity (helpful info) | Nie (ścieżka uznana za wyczerpaną) |
| `other` | Opcjonalny comment | Zależy od moderacji AI | Tak |

Initiator widzi tylko wybraną labelkę bez szczegółów tekstowych (privacy default). Comment `other` widoczny tylko dla moderacji.

#### Timeout handling (per REQ Sesja 4 §4)

```python
# Background job co minutę (BullMQ cron)
async def process_chain_timeouts():
    # Phase 1: 0-48h — brak akcji
    # Phase 2: 48-72h — reminder + system szuka alt paths
    steps_phase2 = await db.fetch("""
        SELECT * FROM chain_flow_steps
        WHERE status = 'pending'
          AND received_at + interval '48 hours' <= now()
          AND received_at + interval '72 hours' > now()
          AND reminder_sent_at IS NULL
    """)
    for step in steps_phase2:
        await send_reminder(step.actor_id, step.chain_flow_id)
        alt_paths = await deep_chain.find_alt_paths(step.chain_flow_id, excluding=step.actor_id)
        await notify_initiator_with_alts(step.chain_flow_id, alt_paths)
        await db.execute("UPDATE chain_flow_steps SET reminder_sent_at=now() WHERE id=$1", step.id)

    # Phase 3: >72h → skip i auto-forward (jeśli system ma suggestion) albo zakończ ścieżkę
    steps_phase3 = await db.fetch("""
        SELECT * FROM chain_flow_steps
        WHERE status = 'pending'
          AND received_at + interval '72 hours' <= now()
    """)
    for step in steps_phase3:
        await db.execute("""
            UPDATE chain_flow_steps SET status='timeout', responded_at=now() WHERE id=$1
        """, step.id)
        # Try alt path; if none → DECLINE chain_flow
        ok = await try_alternative_path(step.chain_flow_id, skipped_step=step)
        if not ok:
            await db.execute("""
                UPDATE chain_flows SET status='expired', completed_at=now() WHERE id=$1
            """, step.chain_flow_id)
            await emit('chain_flow.expired', step.chain_flow_id)
```

#### Bounty calculation & distribution

```python
def calculate_bounty_shares(chain_flow: ChainFlow,
                            active_steps: list[ChainFlowStep]) -> dict[UUID, int]:
    # CP-5: TARGET ∉ intermediaries
    intermediaries = [s.actor_id for s in active_steps
                      if s.status in ('forwarded', 'accepted')
                      and s.actor_id != chain_flow.target_id]
    if not intermediaries:
        return {}
    # G-BOSS Fee = 10%
    gboss_fee = chain_flow.bounty_amount_cents // 10
    distributable = chain_flow.bounty_amount_cents - gboss_fee
    per_person = distributable // len(intermediaries)
    shares = {uid: per_person for uid in intermediaries}
    # Dystrybuuj resztę (cents) do pierwszego pośrednika
    remainder = distributable - per_person * len(intermediaries)
    if remainder:
        shares[intermediaries[0]] += remainder
    return {'gboss_fee_cents': gboss_fee, **shares}
```

Saga Deal Room Closure (§9.3) wywoływana przy `deal_closed` trigger.

#### Stripe Connect payouts

- Każdy pośrednik musi mieć aktywny Stripe Connect Account (onboarding prompt po pierwszym bounty earned).
- Payout: `stripe.transfers.create` z `destination: intermediary.stripe_connect_account_id`, `source_transaction` powiązany z G-BOSS fee invoice.
- Status tracking w `bounty_obligations.stripe_transfer_id`. Webhook `transfer.created/paid/failed` aktualizuje status.
- Retry policy: 3 próby z exponential backoff, DLQ po 3 failach, manual intervention.

### 7.5. Cold Deal Engine

> **Status:** **V1.1 (NIE MVP V1.0)** — per **PART ZZ.4 Reconciliation** z requirements.md, Cold Deal został usunięty z MVP V1.0 i przeniesiony do V1.1. Wcześniejsze deklaracje "MVP V1.0" w §2.8 scope matrix + §18.8.8 są **UNIEWAŻNIONE** per ZZ.4. Sekcja poniżej opisuje V1.1 implementation design żeby MVP był forward-compatible (tabele `cold_deal_*` mogą być w migration 013 jako "V1.1 feature flag off"). Zdefiniowane Property 19 (Cold Deal tier hierarchy) pozostaje w design jako V1.1 property, test sprawdzalne ale feature gated przez `feature_flags.cold_deal_enabled = false` w MVP V1.0.

**Forward-compat decision (per ZZ.4):**
- Migration 013 (`cold_deal_requests`, `cold_deal_packs`, `cold_deal_cooldowns`) **tworzona w MVP V1.0** — puste tabele, schema gotowy
- API endpoints `POST /chain-flow/cold-deal` **zwracają 501 NOT_IMPLEMENTED** w MVP V1.0 (feature flag `cold_deal_enabled = false`)
- Frontend Cold Deal UI **ukryty** w MVP V1.0 (feature flag check w `apps/web/src/lib/feature-flags.ts`)
- V1.1 release: feature flag ON → implementacja se aktywuje

**V1.1 specification (design reference, nie MVP V1.0 scope):**

#### 7.5.1. Tier hierarchy (5×5 matrix)

Cold Deal może być zainicjowany **tylko** z tierem równym lub niższym niż target. Reguła chroni wyższe tiery przed podejściami z niższych. Trial nie może ani inicjować, ani być targetem.

| Initiator ↓ / Target → | Trial | Member | Partner | VIP | Elite |
|------------------------|-------|--------|---------|-----|-------|
| **Trial**              | ❌    | ❌     | ❌      | ❌  | ❌    |
| **Member**             | ❌    | 💰 €9.99 | ❌    | ❌  | ❌    |
| **Partner**            | ❌    | 💰 €4.99 | 💰 €4.99 | ❌ | ❌    |
| **VIP**                | ❌    | ✅ FREE | ✅ FREE | ✅ FREE | ❌ |
| **Elite**              | ❌    | ✅ FREE | ✅ FREE | ✅ FREE | ✅ FREE |

❌ = niedozwolone (tier restriction). 💰 = płatne. ✅ = bezpłatne (VIP/Elite privilege). Target nie widzi że initiator zapłacił (no pressure tactics).

#### 7.5.2. Monthly limits + pack discounts

Limity monthly (resetowane na billing date):

| Tier    | Monthly limit | Per-request price | 5-pack (20% off) | 10-pack (30% off) |
|---------|---------------|-------------------|-------------------|--------------------|
| Trial   | 0             | —                 | —                 | —                  |
| Member  | 20            | €9.99             | €39.99 (€8.00/ea) | €69.99 (€7.00/ea)  |
| Partner | 50            | €4.99             | €19.99 (€4.00/ea) | €34.99 (€3.50/ea)  |
| VIP     | 100           | FREE              | —                 | —                  |
| Elite   | Unlimited     | FREE              | —                 | —                  |

Pack credits storaged w `cold_deal_packs`, `credits_remaining` decrementowane atomowo przy każdym request. Pack preferowany przed single-charge gdy dostępny.

#### 7.5.3. Category matching requirement

Cold Deal dozwolony tylko gdy **oba profile zawierają wspólną kategorię** oznaczoną jako "available for Cold Deals". Reguła implementowana przez:

```sql
-- Wymagane: każda kategoria per user ma flag `available_for_cold_deals`
ALTER TABLE user_business_categories ADD COLUMN
    available_for_cold_deals BOOLEAN NOT NULL DEFAULT false;

-- Walidacja przy request:
-- initiator offers X AND target seeks X   OR
-- initiator seeks X  AND target offers X
-- AND both have available_for_cold_deals = true na kategorii X
```

Jeśli users nie mają wspólnej kategorii ze zgodą — endpoint `POST /cold-deals` zwraca `E4003 NO_MATCHING_CATEGORY` z listą *proposed* kategorii do dodania (jeśli profil initiator ma kategorię której target nie ma).

#### 7.5.4. Request flow (5 kroków)

1. **Browse:** initiator przegląda profil, widzi przycisk `[❄️ Cold Deal]` jeśli tier + category check pass.
2. **Validation:** `POST /cold-deals/validate` → server sprawdza 5 warunków w transakcji:
   - Tier eligibility (5×5 matrix above)
   - Category match (section 7.5.3)
   - Payment requirement + available credits w `cold_deal_packs`
   - Limits: `pending_requests < 5` (global cap) AND `monthly_count < tier_limit`
   - Cooldowns: brak aktywnych rekordów w `cold_deal_cooldowns`
3. **Form:** UI pokazuje formularz (subject, message ≥100 chars, deal_type, offering_preview, optional budget_range). Frontend Zod-validated przez `shared-types`.
4. **Payment + submit:** `POST /cold-deals` z idempotency key. Atomowo: (a) Stripe charge jeśli wymagany, (b) INSERT `cold_deal_requests` ze status='pending' i `accept_deadline = now() + 7 days`, (c) emit event `cold_deal.created`.
5. **Notification:** target otrzymuje notification + email. Widoczne akcje: `[Accept & Create Deal Room]`, `[Decline]`, `[Block User]`, `[Ignore]` (auto-decline po 7 dniach).

Jeśli target akceptuje → tworzony Deal Room stage='intro' z `source_type='cold_deal'`, `source_cold_deal_id` powiązany. Jeśli decline lub ignore → **fee NIE jest zwracana** (zgodne z UX: kup uwagę target-a, nie ofertę).

#### 7.5.5. Decline options (5 reasons)

Przy decline target wybiera reason:

| Reason | Impact na initiator |
|--------|---------------------|
| `not_interested` | Neutral. Initiator może próbować w innej kategorii. |
| `already_have_partner` | Neutral. Pomocna informacja dla initiator. |
| `wrong_tier` | Neutral. Informacja dla UX (sugestia targetów z odpowiedniego tieru). |
| `spam` | ⚠️ Flag. 5+ spam flags w 30 dni → 30-day Cold Deal suspension (§7.5.6). |
| `prefer_connections_only` | Target's `available_for_cold_deals` wyłączony per kategoria automatycznie. |

Checkbox optional: `☐ Don't show this person my future categories` → INSERT soft_block w `user_blocks` typ 'cold_deal_discovery' (target znika z search results initiator-a, ale nie jest to full block).

#### 7.5.6. Abuse prevention

| Trigger | Mitigation |
|---------|------------|
| 3 declines in 7 days w **tej samej kategorii** (same initiator) | Warning banner: "Consider refining your approach" + nominowany category w historii decline reasons |
| 5 spam flags w rolling 30 dni | `cold_deal_cooldowns` INSERT type='spam_suspension', active_until = now() + 30 days. Hard block: wszystkie new Cold Deal requests fail z `E4003 COOLDOWN_ACTIVE`. |
| 10 consecutive declines (any reason) | `cold_deal_cooldowns` type='consecutive_declines', active_until = now() + 7 days. Soft block: warning UI + wymuszony 7-day cooldown. |
| Target accepts (resets) | Consecutive counter → 0. Spam flag counter stable (time-based decay). |

Background job (cron, hourly): czyści wygasłe cooldowns (`DELETE FROM cold_deal_cooldowns WHERE active_until < now()`).

#### 7.5.7. DB schema

Tabele `cold_deal_requests`, `cold_deal_packs`, `cold_deal_cooldowns` zdefiniowane w §4.2 MIGRATION 013. Kluczowe inwarianty:

- `idempotency_key` UNIQUE → retry bezpieczny (patrz §9.5)
- `accept_deadline` = `created_at + interval '7 days'` (constraint w application layer)
- Enum `cold_deal_status` ('pending','accepted','declined','expired') — transitions walidowane w NestJS service
- `CONSTRAINT no_self_cold_deal` — initiator ≠ target

### 7.6. Subscription & Billing Engine

> **Status:** MVP V1.0. Pełny billing flow — pricing w 4 walutach, invoicing PL law compliant, Network Builder Challenge, upgrade/downgrade/pause semantyka. Source: SESJA_07 §A-H.

#### 7.6.1. Pricing matrix & currency handling

**Base currency:** EUR (all internal calculations, MRR reporting, Stripe source of truth).

**Fixed "nice" prices per currency** (per SESJA_07 §A Multi-Currency — rounded dla ekspozycji rynkowej, NIE dzienny FX). Refresh: kwartalnie lub gdy major currency >10% shift (manual ops decision). Stored in `currency_pricing` (§4.2 MIGRATION 003).

| Tier | EUR | USD | GBP | PLN |
|------|-----|-----|-----|-----|
| Member | €29 | $32 | £25 | 129 zł |
| Partner | €79 | $86 | £69 | 349 zł |
| VIP | €199 | $219 | £175 | 879 zł |
| Elite | €499 | $549 | £439 | 2199 zł |

**Derived prices** (computed in-DB):
- Annual = monthly × 12 × 0.85 (15% discount per SESJA_07 decision).
- Founding = full × 0.50 (50% off, 12 months from subscription start).
- Loyalty = full × 0.80 (20% off, forever after Founding period ends, per SESJA_07 §B).
- Founding Annual = full × 0.50 × 0.85 (stacked).

**User experience:**
- Currency selection: auto-detect by `user_profiles.country_code` at signup, override in settings.
- Price display: always in user's preferred currency.
- Invoice: charged currency + EUR equivalent shown (required for cross-border audit).
- Stripe: native multi-currency (one Stripe Price per currency × tier × period, stored in `subscription_plans.stripe_price_<ccy>_id`).

#### 7.6.2. Tax / VAT handling (Polish law + EU OSS MOSS)

**Legal context:** G-BOSS sp. z o.o. z siedzibą w Warszawie (§12.0.9) → podatnik VAT PL. Sprzedaż B2B z UE → reverse charge. Sprzedaż B2C UE → VAT kraju klienta (OSS MOSS). Non-EU → zwykle 0% VAT (eksport usług).

**Tax determination algorithm** (executed at `invoice.create`):

```
function determineVat(billing_country, billing_vat_number):
  # 1. Polish customer (any) — 23% Polish VAT
  if billing_country == 'PL':
    return { rate: 23, jurisdiction: 'PL', reverse_charge: false }

  # 2. EU B2B with valid VIES-validated VAT number — reverse charge 0%
  if billing_country in EU_COUNTRIES and billing_vat_number:
    if vies_validate(billing_country, billing_vat_number):
      return { rate: 0, jurisdiction: billing_country, reverse_charge: true }
    # VAT-ID invalid → treat as B2C

  # 3. EU B2C (no valid VAT-ID) — OSS MOSS, customer country VAT rate
  if billing_country in EU_COUNTRIES:
    return { rate: vat_rate_for(billing_country), jurisdiction: billing_country, reverse_charge: false }

  # 4. Non-EU (US, UK post-Brexit, etc.) — 0% VAT (export of service)
  return { rate: 0, jurisdiction: billing_country, reverse_charge: false }
```

**VIES validation:** `POST https://ec.europa.eu/taxation_customs/vies/services/checkVatService` — realtime validation at invoice creation. Cached 24h in Redis (`vies:{country}:{vat_number}` key). Invalid VAT-ID → fall through to B2C treatment.

**Implementation:** `invoices.tax_rate_percent`, `invoices.tax_amount_cents`, `invoices.is_b2b_reverse_charge`, `invoices.tax_jurisdiction` populated during `InvoiceGenerator.create()`. Stripe Tax (`automatic_tax: true`) używane jako authoritative source — G-BOSS duplikuje tylko dla own audit trail.

**OSS MOSS reporting:** kwartalne deklaracje via portal eDeklaracje (Polish Ministry of Finance). Query: `SELECT tax_jurisdiction, SUM(tax_amount_cents) FROM invoices WHERE invoice_date BETWEEN ? AND ? AND tax_jurisdiction != 'PL' GROUP BY tax_jurisdiction`.

**KSeF (Krajowy System e-Faktur) readiness:** obowiązkowe dla B2B od lutego 2026 (duże firmy) / kwietnia 2026 (reszta). MVP V1.0 — invoice generation w DB + PDF; KSeF integration: V1.1 (pola `invoices.ksef_sent`, `invoices.ksef_reference_number` już są schema).

#### 7.6.3. Subscription lifecycle transitions

**Upgrade** (immediate, pro-rata credit):
1. User calls `POST /api/v1/subscriptions/upgrade {to_tier}`.
2. Backend: compute proration credit = remaining days × current_daily_rate.
3. Stripe: `subscriptions.update({proration_behavior: 'create_prorations'})`.
4. Insert `subscription_history` entry with `change_type = 'upgraded'`.
5. New tier effective immediately; credit applied to next invoice.

**Downgrade** (at-period-end, no refund):
1. `POST /api/v1/subscriptions/downgrade {to_tier}`.
2. Stripe: `subscriptions.update({proration_behavior: 'none'})` + schedule downgrade via Subscription Schedule.
3. Current tier active until `current_period_end`, then downgrade automatic.
4. `subscription_history` entry created immediately with `effective_date = current_period_end`.

**Pause** (Partner+, max 3 months, per SESJA_07 §G):
1. Precondition: subscription active ≥ 90 days (prevent pause-abuse of trial bonus).
2. `POST /api/v1/subscriptions/pause {duration_months: 1|2|3}`.
3. Stripe: `subscriptions.update({pause_collection: {behavior: 'void'}})`.
4. Set `user_subscriptions.paused_at = now()`, `pause_ends_at = now() + duration`.
5. During pause: read-only access to own data, Deep Chain paths cached (stale OK), NO new connections, NO new Deal Rooms. Trust Score `activity_platform` frozen (no decay during pause).
6. Auto-resume: cron daily `UPDATE user_subscriptions SET status='active', paused_at=NULL WHERE pause_ends_at < now()`.

**Cancellation** (end-of-period + 30-day read-only grace):
1. `POST /api/v1/subscriptions/cancel`.
2. Stripe: `subscriptions.update({cancel_at_period_end: true})`.
3. Set `user_subscriptions.cancel_at_period_end = true`, `canceled_at = now()`.
4. At `current_period_end`: subscription transitions to `canceled` status. User loses write access to new resources.
5. 30-day read-only window: `status='canceled' AND canceled_at + interval '30 days' > now()` → login allowed, profile/Deal Rooms readable, NO new actions.
6. After 30 days: account auto-suspended (`is_suspended=true, suspended_reason='grace_expired'`). User can reactivate by re-subscribing (founding status preserved per §8.11 — badge/number retained permanently).

#### 7.6.4. Network Builder Challenge

Per SESJA_07 §C — bonus konwersji Trial→Paid: 25% off first paid month jeśli user zbuduje 50+ connections w okresie Trial (30 dni).

**Implementation:**

1. **Initiation:** przy signup do Trial → `INSERT INTO network_builder_challenges (user_id, trial_ends_at)`.
2. **Progress tracking:** trigger on `connections` table — po każdym `INSERT WHERE status='accepted'` (Double Opt-In acceptance) → `UPDATE network_builder_challenges SET current_connections = current_connections + 1 WHERE user_id IN (requester_id, addressee_id)`. Nota: liczy się dla OBU stron (network building jest two-way activity).
3. **Completion:** gdy `current_connections >= 50 AND NOT is_completed` → `UPDATE ... SET is_completed=true, completed_at=now()`. Emit event `network_builder.completed` → notification + email.
4. **Bonus application:** przy konwersji Trial→Paid checkout → backend sprawdza `network_builder_challenges.is_completed AND NOT bonus_applied`. If true → apply coupon `FIRST_MONTH_25_OFF` (Stripe coupon) + set `bonus_applied=true, bonus_applied_at=now()`.
5. **Stack z Founding:** bonus Network Builder STACKS z Founding (50%). First month = full × 0.50 × 0.75 (effective 62.5% off). Month 2+ = normal Founding pricing.

**Tracking UI:** dashboard widget "Network Builder Challenge — 34/50 connections, 12 days remaining" + CTAs "Import LinkedIn contacts", "Invite people", "Find connections".

#### 7.6.5. Enterprise / multi-seat

Per SESJA_07 §D. Minimum 5 Elite licenses, negotiated pricing.

**Sales flow:**
1. Enterprise inquiry form na `/pricing/enterprise` → `INSERT INTO enterprise_inquiries`.
2. Lead assignment (manual or round-robin) → `assigned_to` admin.
3. CRM-like workflow in `/admin/enterprise` — states: new → contacted → qualified → proposal_sent → negotiating → won/lost.
4. Conversion: custom Stripe Subscription with `metadata.enterprise_seats=N`, per-seat price set via Stripe Price `custom_unit_amount`.

**Perks aktywowane przy enterprise conversion** (per SESJA_07 §D):
- Dedicated account manager (internal assignment, contact in UI).
- Priority support (SLA <4h) — tag ticketów.
- Custom NDA templates (tenant-specific templates uploaded przez admin).
- SSO (SAML) — V1.1, tylko ≥25 seats (per SESJA_07 table).
- Admin dashboard dla multi-seat management (V1.1 — seat invitation, usage analytics across team).
- Quarterly business reviews (manual scheduling).

**Schema:** `enterprise_inquiries` (§4.2 MIGRATION 003); subscription link via `enterprise_inquiries.subscription_id`. Multi-seat data model dla V1.1: `tenant_id` kolumna w core tables + `user_tenant_memberships` table (not MVP).

**Suggested discount tiers (internal guideline, per SESJA_07 §D):**

| Licenses | Base discount | + Annual | Effective |
|---------|---------------|----------|-----------|
| 5-9 | 10% | +15% | ~25% |
| 10-24 | 15% | +15% | ~30% |
| 25-49 | 20% | +15% | ~35% |
| 50-99 | 25% | +15% | ~40% |
| 100+ | 30%+ | +15% | Custom |

#### 7.6.6. Cancellation flow + exit survey + retention offers (per SESJA_07 §E)

Cancel ≠ immediate termination: **cancel-at-period-end** is default, `cancel_at_period_end=true` set on `user_subscriptions` → Stripe subscription updated to `cancel_at_period_end`, user retains full access until `current_period_end`. After that: account auto-downgrades to Trial (read-only, 30-day grace).

**Exit survey** (`POST /subscriptions/cancel` initial step — required before confirmation, per SESJA_07 §E "CANCELLATION FLOW"):

Reasons (radio, required, single choice + optional free-text):

| Reason code | Display text | Auto retention offer |
|-------------|--------------|----------------------|
| `too_expensive` | "Too expensive" | Offer **Downgrade** (one tier below) with pricing preview |
| `not_using` | "Not using it enough" | Offer **Pause** (1-3 months, per §7.6.3) — "resume anytime, no billing while paused" |
| `missing_features` | "Missing features" | Display **public roadmap** + "We'd love to hear what" (required free-text) + email reply from product team within 5 days |
| `found_alternative` | "Found alternative" | Ask "Which alternative?" (free-text, optional) — pure analytics signal, no offer |
| `business_change` | "Business closed/changed" | No offer (genuine reason, churn expected) |
| `other` | "Other" | Free-text required, no offer |

**Stored in `subscription_history`:** `change_type='canceled' | reason='too_expensive: "too steep for side hustle"' | effective_date`. Aggregated in monthly churn report (admin dashboard).

**Retention offer acceptance flow:**

- Downgrade offer accepted → treat as `POST /subscriptions/downgrade` (scheduled, NOT cancel) — subscription continues, new tier effective next period.
- Pause offer accepted → `POST /subscriptions/pause { months: 1-3 }` — `user_subscriptions.paused_at = now(), pause_ends_at = now() + interval 'N months'`, Stripe subscription paused (`pause_collection`).
- User declines offer → finalize cancellation → `UPDATE user_subscriptions SET cancel_at_period_end = true, canceled_at = now()` + `UPDATE Stripe subscription cancel_at_period_end=true` + confirmation email.

**Data export prompt** (GDPR portability Art. 20): "Before you go, download your data?" → link to `POST /legal/data-request { type: 'portability' }` (async 24h, ZIP via email).

**"We'd love to have you back" email** (30 days after `canceled_at`): re-engagement offer — 30% off first month if resubscribe + preservation of Founding Member status + any carried referral credits (`referral_rewards.free_months_earned`).

**Pause rules** (per SESJA_07 §E "PAUSE OPTION"):

- Available **after 3+ months** paid subscription (prevent gaming free access).
- Max 3 months per pause; max 1 pause per 12-month rolling window.
- During pause: profile visible but marked "On hiatus" (gray badge); cannot initiate Deal Rooms or Chain Flows; existing Deal Rooms: read-only access; no billing.
- Resume: `POST /subscriptions/resume` immediate reactivation + next billing date = `paused_at + original_cycle_length` (proration for partial cycle applied).
- Founding/Pioneer status preserved (loyalty clock paused).

#### 7.6.7. Refund policy (EU 14-day withdrawal + partial refunds)

**Legal basis:** Consumer Rights Directive 2011/83/EU Art. 9 (14-day withdrawal right for digital services) + Polish Ustawa o prawach konsumenta Art. 27 + G-BOSS goodwill policy.

**Refund matrix:**

| Scenario | Refund | Mechanism |
|----------|--------|-----------|
| Subscription purchased <14 days ago, **NOT yet used** (no Deal Rooms created, no AI calls, no connections accepted) | ✅ Full refund | Customer support ticket → Stripe refund (2-5 business days); `subscription.status='canceled'` immediate |
| Subscription purchased <14 days ago, **already used** (any billable feature triggered) | ⚠️ Pro-rata refund for unused days (at G-BOSS discretion) | Manual review: `refund_amount = (price × days_remaining / cycle_days) × 0.5` (50% goodwill haircut dla used subscriptions) |
| Subscription >14 days old, monthly plan | ❌ No refund | Cancel-at-period-end only (§7.6.6) |
| Subscription >14 days old, annual plan | ⚠️ Pro-rata refund within first 30 days | `refund = price_annual × (days_remaining / 365)` minus any add-ons used (Cold Deals, storage) |
| Annual plan cancelled after 30 days | ❌ No refund | Cancel-at-period-end |
| Failed technical service (platform outage >24h cumulative/month) | ✅ Pro-rata credit | Auto-applied to next invoice jako `invoices.service_credit_cents` |
| User error (accidental upgrade, double billing) | ✅ Full refund | Stripe refund via support (rzadkie, ale dozwolone) |
| Legal compliance refund (GDPR violation confirmed, subscription under dispute) | ✅ Full refund | Exception process, DPO approval |

**Add-on refunds:**

- Cold Deals: unused Cold Deals in pack → refundable within 14 days of pack purchase, pro-rata.
- Storage upgrades: one-time fees, non-refundable (storage already allocated).
- Retention extensions: non-refundable (data already retained).

**Refund reserve** (accounting): 2% of MRR set aside in `accounts_payable: refund_reserve` (Polish tax reporting). Released at end of quarter jeśli not claimed.

**Implementation:** `POST /admin/refunds { subscription_id, amount_cents, reason }` → admin-only endpoint → creates Stripe refund + logs in `refunds` table (new, MIGRATION 003 extension) + `subscription_history` entry.

**Auto-renewal consumer protection** (EU Directive 2011/83, Art. 27): annual plans require **explicit opt-in confirmation** przy checkout ("I understand this subscription auto-renews annually at €X"); 30-day reminder email before auto-renewal dla annual plans with clear cancel link.

#### 7.6.8. Cold Deal economics (per SESJA_07 §F revenue streams 3)

Cold Deal = paid outreach kanał dla Members/Partners (bez istniejącej connection reach out to target user). Revenue stream estimated ~5-10% of total.

**Pricing matrix:**

| Product | Price EUR | Price USD | Price GBP | Price PLN | Value per Deal |
|---------|-----------|-----------|-----------|-----------|----------------|
| Single Cold Deal | €9.99 | $10.99 | £8.99 | 44 zł | €9.99 |
| 5-Pack | €39.99 | $43.99 | £35.99 | 175 zł | €8.00 (20% off) |
| 10-Pack | €69.99 | $76.99 | £62.99 | 305 zł | €7.00 (30% off) |

**Tier availability:**

- Member, Partner: pay-per-use (single or pack). Packs expire 12 months after purchase.
- VIP: 30 Cold Deals/month included (unused don't carry over).
- Elite: Unlimited (fair-use soft limit 100/day).

**Pack economics:**

- Cost of goods: minimal (database row + notification + optional AI pre-screen). Margin ~95%.
- Breakage (unused Cold Deals in expired packs): ~15-25% expected based on typical pay-per-use SaaS.
- Accounting: unsold Cold Deals in packs recognized as **deferred revenue** until used OR pack expires (12mo). On expiration, recognized as revenue.

**Tier upgrade conversion path:** user buying 3+ packs in 3 months → automated email "You'd save €X by upgrading to VIP (unlimited + 30/mo for AI features)".

**Schema:** existing `cold_deal_requests`, `cold_deal_packs`, `cold_deal_cooldowns` tables (MIGRATION 013). Extension for refunds: `cold_deal_packs.refundable_until = purchased_at + interval '14 days'` CHECK + trigger preventing refund after use.

#### 7.6.9. Referral program detail — fraud detection + credit caps (per SESJA_07 §I)

**Rewards (reiterated, per existing schema MIGRATION 014):**

- Referrer: **1 free month** of current plan (credit applied to next invoice) per converted referral. Cap **12 free months / 12 months rolling** (`referral_rewards.free_months_earned` LTE 12 in trailing 12-month window).
- Alternative: **€20 credit** toward add-ons (Cold Deals, storage) — user's choice per reward (stored in `referral_rewards.preference='free_month'|'euro_credit'`).
- Referee: **25% off first month** (stack with Founding 50% → effective 62.5% off first month). Same as Network Builder Challenge bonus (cannot stack both — user picks higher of two).

**Fraud detection:**

| Signal | Threshold | Action |
|--------|-----------|--------|
| Self-referral (same IP address within 24h between referrer and referee signup) | Detected at signup | Block: reject referral, `referrals.status='fraudulent'`, admin alert |
| Same payment method across >3 referrals (Stripe `payment_method_id`) | 3+ matches | Block + flag referrer for review |
| Same device fingerprint (FingerprintJS) across referrer+referee | Exact match | Block referral |
| Bulk signups from single referrer in short window (>5 referrals / 7 days) | Automated alert | Manual review, reward temporarily held |
| Chargeback on referee's first payment | Anytime | Revoke referrer's reward + flag both accounts |
| Referee churns within 30 days of conversion | Auto | Reward NOT revoked but signal logged (referrer reputation tracked) |

**Validation rules (enforced in `POST /referral/apply` endpoint):**

1. Referee must be **new** (no existing `users` row with email/phone — check `email_normalized`, `phone_e164`).
2. Referee must **convert to PAID within 60 days** of signup (stored in `referrals.code_used_at` + trial expiry check).
3. Referrer must be **ACTIVE paid user** at time of reward crediting (not canceled/paused).
4. Max **12 free months/year** from referrals (rolling window, per existing constraint in `referral_rewards`).
5. Credits expire **12 months** from credit date if unused (stored in `referral_rewards.expires_at`).

**Credit application order** (when user has multiple credits):

1. First: free months (1-month subscription credit).
2. Second: EUR credit toward add-ons.
3. Founding/loyalty discounts applied BEFORE referral credits (discounts modify base price, then credits debited).

**Referral code format:** `GBOSS-{USERNAME}-{YEAR}` lub 8-char random (per MIGRATION 014 comment). Unique per user forever (no rotation, link persists). Validation endpoint: `POST /api/v1/referral_codes/validate` returns `{ is_valid, referrer_display_name, referrer_badge_type }` dla UI live validation during signup.

**Tracking dashboard** (`/dashboard/referrals`, per SESJA_07 §I TRACKING DASHBOARD):

Stats: link clicks (tracked by `/join?ref=CODE` view hits, UTM param), signups (`referrals.status='signed_up'`), conversions (`status='converted'`), pending (`status='in_trial'`). History with referee display names (if they consented to show — default hidden for privacy) + rewards earned/used/remaining.

**Schema extension:** `referrals.fraud_signal JSONB` stores detected signals for audit; `referrals.revoked_at` nullable for post-hoc chargeback revocation.

#### 7.6.10. Storage & Retention add-ons pricing (per SESJA_07 §F revenue stream 4)

Revenue stream ~3-5% of total. Per-Deal Room one-time fees; non-refundable (already allocated).

**Storage upgrades** (bazowe 5GB free per Deal Room; extensions one-time):

| Add-on | EUR | USD | Notes |
|--------|-----|-----|-------|
| +5 GB | €9.99 | $10.99 | Doubles baseline |
| +10 GB | €14.99 | $16.99 | |
| +25 GB | €29.99 | $32.99 | |
| +50 GB | €49.99 | $54.99 | |
| +100 GB | €79.99 | $87.99 | Best value — for document-heavy deals |

**Retention extensions** (baseline 12 months after deal close; extensions per SESJA_05 §K retention plan):

Standard Deal Room (non-Elite Vault):

| Extension | EUR | USD |
|-----------|-----|-----|
| +12 months | €4.99 | $5.49 |
| +24 months | €7.99 | $8.99 |
| +60 months | €14.99 | $16.99 |
| Lifetime (account lifetime) | €49.99 | $54.99 |

Elite Vault (E2EE, higher cost dla encryption overhead + longer retention legal considerations):

| Extension | EUR | USD |
|-----------|-----|-----|
| +12 months | €19.99 | $21.99 |
| +24 months | €34.99 | $38.99 |
| +60 months | €69.99 | $76.99 |
| Lifetime | €199.99 | $219.99 |

**Implementation:** single-purchase Stripe Checkout (NOT subscription), idempotent per `(deal_room_id, addon_type)`. Stored w `deal_room_storage_addons` / `deal_room_retention_addons` tabelach (MIGRATION 007 extension). Trigger: at Deal Room storage near-limit (>90%) → notification "Upgrade storage? +10GB for €14.99".

#### 7.6.11. KPI benchmarks per tier (per SESJA_07 §G unit economics)

MVP monitoring targets — baseline for investor reporting + quarterly review:

| Metric | Member | Partner | VIP | Elite | Target (global blended) |
|--------|--------|---------|-----|-------|-------------------------|
| Monthly churn rate | 4% | 3% | 2.5% | 1.5% | 3% (Year 1) → 2% (Year 2+) |
| ARPU (Founding year) | €14.50 | €39.50 | €99.50 | €249.50 | €46.51 (weighted avg) |
| ARPU (Loyalty year) | €23.20 | €63.20 | €159.20 | €399.20 | €55 |
| ARPU (Full price) | €29 | €79 | €199 | €499 | €90 |
| Gross margin | 97-98.5% | 96-98% | 94.4-97.2% | 90.8-95.4% | 85% (after all variable costs) |
| Avg AI cost/mo | $0.44 | $1.58 | $5.62 | $23.00 | (per §6.4 budget thresholds) |
| Expansion revenue (upgrade rate) | - | 8% | 5% | 3% | 5% annual base-tier upgrades |
| Pay-to-annual conversion | 15% | 25% | 40% | 60% | 30% overall (cashflow benefit) |

**KPI dashboard** (admin `/admin/kpis`, refreshed daily):

- MRR (Monthly Recurring Revenue) per tier, with Founding vs Loyalty vs Full split.
- Net MRR churn % = (churned MRR + downgrade MRR - upgrade MRR) / starting MRR.
- LTV:CAC per tier (target >3:1, §7.6 existing references).
- Revenue mix: subscriptions / G-BOSS fees / Cold Deals / add-ons breakdown.
- Founding counter progress (% slots filled).
- Referral-driven revenue share.

### 7.7. QR Quick Connect (PROP-7.3)

> **Source:** Requirements PROP-7.3 — **MVP V1.0 NEW feature** (explicit "W MVP V1.0 jako standalone feature bez Event Mode context"). QR code w profilu każdego usera, scan telefonem → pre-filled connection request. Działa na konferencjach, targach, spotkaniach biznesowych.

**Core flow:**

1. Każdy user ma unikalny QR code w profilu (`user_profiles.qr_token UUID`, generowane raz przy pierwszym wyświetleniu, re-generowalne przez user na żądanie → invalidates poprzedni)
2. QR encoding: `https://g-boss.com/connect/{qr_token}` (short URL)
3. Scanner (iPhone/Android camera natywnie) → otwiera link
4. Jeśli zalogowany: pre-filled connection request screen z imieniem i avatarem target usera → CTA "Send connection request"
5. Jeśli niezalogowany: landing page "Connect with {name} on G-BOSS" + invite do sign-up (tracked jako conversion source `signup_source='qr_scan'`)

**Database schema (extension MIGRATION 004):**

```sql
ALTER TABLE user_profiles
  ADD COLUMN qr_token UUID UNIQUE DEFAULT uuid_generate_v4(),
  ADD COLUMN qr_regenerated_count INT NOT NULL DEFAULT 0,
  ADD COLUMN qr_last_regenerated_at TIMESTAMPTZ;

CREATE INDEX idx_user_profiles_qr_token ON user_profiles (qr_token);

CREATE TABLE qr_scan_events (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    qr_token        UUID NOT NULL REFERENCES user_profiles(qr_token),
    scanned_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    scanner_user_id UUID REFERENCES users(id),  -- NULL if unauthenticated scan
    ip_country_code CHAR(2),
    led_to_signup   BOOLEAN,
    led_to_connection BOOLEAN,
    connection_id   UUID REFERENCES connections(id)
);
CREATE INDEX idx_qr_scan_events_token ON qr_scan_events (qr_token, scanned_at DESC);
```

**Regeneration policy:**
- User może regenerate QR token w settings (*"Regenerate my QR code"*), invalidates poprzedni `qr_token` w bazie
- Rate limit: max 3 regenerations per day, max 10 per month (`qr_regenerated_count` licznik resetowany monthly)
- Old `qr_token` URLs po regeneracji zwracają landing page *"This QR code is no longer active"* + opcja manualnego wyszukania usera

**API endpoints:**

- `GET /api/v1/qr/{qr_token}` — public endpoint (no auth required), zwraca minimal profile info (name, avatar_url, headline) dla scanner landing
- `POST /api/v1/me/qr/regenerate` — authenticated, regeneruje user's qr_token, rate-limited
- `GET /api/v1/me/qr/scan-stats` — authenticated, zwraca aggregated stats scanów (liczba scanów ostatnie 30d, konwersje)

**Frontend:**
- `apps/web/src/components/profile/QRCodeDisplay.tsx` — renderuje QR code jako SVG (używa biblioteka `qrcode.react`) na profile + download PNG dla drukowania na wizytówki
- `apps/web/src/app/connect/[qr_token]/page.tsx` — public landing dla scan

**Security considerations:**
- QR token to UUID (128-bit entropy, nie-guessable)
- Token revokable przez regenerate (above)
- Scan events logowane → admin może flagować anomalie (np. same qr_token scanned 100x w 1min → botnet)
- Rate limit na scan endpoint: 10 scanów/min/IP (Cloudflare WAF), 100/min global per token (Redis sliding window)

**Conversion tracking:**
- `qr_scan_events.led_to_signup` — kick'em post-signup jeśli `signup_source='qr_scan'` z `qr_token` match
- Founders attribution: który user przyprowadził najwięcej signups via QR → leaderboard (V1.1 Growth analytics, NIE w MVP UI)

**MVP V1.0 scope explicit:**
- ✅ Generate + display QR code na profile
- ✅ Public landing z connection CTA
- ✅ Scan event logging
- ✅ Rate limits + regeneration
- ❌ Event Mode context (przypisanie QR do eventu) → V1.1
- ❌ Bulk scanning / badges (czytanie wielu QR na konferencji szybko) → V2
- ❌ NFC alternative → V2

---

## 8. Security Architecture

### 8.1. Zero-Trust (per REQ Part FF)

- **Domyślny deny** — każdy endpoint chroniony, każda tabela RLS-enabled.
- **mTLS między backendami** (NestJS ↔ AI Service) — AWS ACM Private CA w V1.1; MVP: AWS IAM SigV4.
- **JWT everywhere** — nawet wewnętrzne wywołania service-to-service.
- **Least privilege** — każdy komponent ma oddzielny IAM role (Supabase service_role tylko w API backend, nigdy w frontend).
- **Network segmentation** — AI Service w VPC private subnet, dostępny tylko z NestJS via VPC endpoint. DB Supabase przez connection pooler (PgBouncer).

### 8.2. RLS na wszystkich tabelach

Patrz §4.6. **Inwariant:** każda tabela user-data **musi** mieć RLS `ENABLE` + przynajmniej jedną `deny`-domyślną politykę. Testowane property-based testami (§20 Property 24 "RLS isolation", Property 28 "Encrypted PII" oraz Property 29 "GDPR erasure completeness"; CP-11 grupa w Requirements).

### 8.3. Encryption

**At rest:**
- Postgres (Supabase) — AES-256 managed przez Supabase, TDE enabled.
- S3 — SSE-KMS z własnym CMK per środowisko (dev/staging/prod).
- **Elite Vault** (V1.1) — E2EE z Shamir's Secret Sharing (3-of-5 shares): 2 u usera, 1 backup email, 2 w AWS KMS (osobne regiony). **G-BOSS technicznie nie może odszyfrować.**

**In transit:**
- TLS 1.2+ (preferowane 1.3). HSTS `max-age=63072000; includeSubDomains; preload`.
- Cloudflare SSL full_strict (origin cert).

#### 8.3.1. Sensitive field encryption (per-column)

Postgres TDE (disk-level AES-256) chroni przed fizyczną kradzieżą dysku, ale **NIE** przed compromise credentials DB, exfiltracją przez SQL injection, czy insider access do backup-ów. Dla PII stosujemy **field-level encryption** z KMS-managed keys.

**Klasyfikacja pól:**

| Klasa | Pola | Strategia |
|-------|------|-----------|
| **Wysoce wrażliwe** (regulowane) | `verification_records.verification_result`, `id_document_number` (ID docs, bank statements) | `pgp_sym_encrypt` z DEK generowanym per-row, DEK zaszyfrowany CMK (envelope encryption). Klucze DEK przechowywane w osobnej kolumnie zaszyfrowane KMS CMK `kms-pii-prod`. **NIE** jest searchable. |
| **PII średniej wrażliwości** | `first_name`, `last_name`, `phone`, `bank_account_last4` | App-level encryption (pgcrypto lub `@latticexyz/store-sync`-style); dekryptowane tylko przy odczycie przez service_role. Frontend NIGDY nie widzi zaszyfrowanych wartości — tylko plaintext po deszyfrowaniu w backendzie. |
| **Searchable PII** (imię, nazwisko dla fuzzy search) | `display_name` | Separate kolumna `display_name_search` z **blind index** (HMAC-SHA256 z secret key per tenant); searchable via `pg_trgm`. Oryginał `display_name` w osobnej tabeli encrypted. Trade-off: deterministic hash → frequency analysis możliwa; mitigate przez secret rotation quarterly + no public search endpoint. |
| **Publiczne dane profilu** | `headline`, `bio`, `country_code`, `languages` | Niezaszyfrowane (intencjonalnie publiczne). |

**Implementacja:**
- MVP: pgcrypto z CMK per środowisko. Jeden CMK per klasa (`kms-pii-prod`, `kms-docs-prod`).
- Performance: dekryptowanie add-s ~0.5ms per row → acceptable. Indexy na zaszyfrowanych kolumnach **niemożliwe** — zawsze odfiltrowujemy po unencrypted kolumnach jako WHERE, dekrypt tylko w SELECT projekcji.
- Backup: snapshots DB zawierają encrypted values → backup teoretycznie bezpieczniejszy, ale nadal wymaga protekcji.
- **Rotation DEK:** nigdy nie rotujemy w MVP (koszt: re-encrypt całej tabeli). V1.1: quarterly DEK rotation przez background job + envelope re-wrap.

**Property 28 (patrz §20):** *For any* pola z klasy "wysoce wrażliwe", SQL dump (`pg_dump` bez decrypt key) nie zawiera czytelnych wartości (grep po common patterns jak PESEL, IBAN → 0 matches).

### 8.4. AWS KMS

- CMK per środowisko, per typ danych: `kms-documents-prod`, `kms-vault-prod`, `kms-secrets-prod`, `kms-pii-prod`.
- Rotation: automatic yearly.
- Audit: CloudTrail → Datadog.

### 8.5. Password & credentials

- **Argon2id** (time=3, mem=64MB, parallelism=4) — zgodne z OWASP 2024.
- Haszowanie **po stronie backendu**, frontend wysyła plain (po HTTPS) — client-side hashing nie daje wartości security-wise, komplikuje reset flow.
- **Password requirements:** min 8 chars, 1 upper, 1 digit. **Bez** wymogu znaku specjalnego (zgodne z NIST SP 800-63B). Check against haveibeenpwned k-anonymity API (opt-in V1.1).

### 8.6. JWT strategy

| Token | TTL | Storage | Rotation |
|-------|-----|---------|----------|
| Access token | 15 min | httpOnly cookie (SameSite=Strict) + in-memory | NIE |
| Refresh token | 7 dni | httpOnly cookie | TAK, przy każdym refresh (token family; kradzieży wykrywany po replay) |
| ID verification session | 15 min | memory only | N/A |

**Replay detection:** gdy otrzymamy już-użyty refresh token → unieważnij cały family, force logout, alert user email.

### 8.7. Cloudflare WAF + rate limiting

Cloudflare rules:
- OWASP Core Ruleset (managed).
- Bot Management (detection + JS challenge dla podejrzanych).
- Rate limit na `/api/v1/auth/*`: 30 req/min/IP.
- Rate limit globalnie: 1000 req/min/IP.
- Country blocking (opcjonalne, V1.1 gdy ekspansja poza EU).

### 8.8. CSP headers

```
Content-Security-Policy:
  default-src 'self';
  script-src 'self' 'nonce-{per-request}' https://js.stripe.com https://*.supabase.co;
  style-src 'self' 'unsafe-inline';        # Tailwind wymaga
  img-src 'self' data: https://*.supabase.co https://avatars.githubusercontent.com;
  connect-src 'self' https://*.supabase.co wss://*.supabase.co https://api.stripe.com;
  frame-src https://js.stripe.com https://onfido.com https://veriff.com;
  font-src 'self';
  object-src 'none';
  base-uri 'self';
  form-action 'self';
  frame-ancestors 'none';

Strict-Transport-Security: max-age=63072000; includeSubDomains; preload
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(self "https://onfido.com" "https://veriff.com"),
                    microphone=(), geolocation=()
```

### 8.9. Input validation

- **Zod schemas** współdzielone z frontem (`packages/shared-types`). Walidacja po obu stronach.
- **Pydantic** na AI Service, wszystkie inputy/outputy LLM.
- **Parametryzowane queries** (Knex/Kysely + Supabase client, NIGDY raw SQL z interpolacją).
- **Output encoding** — React escapuje by default, unikamy `dangerouslySetInnerHTML`.
- **File uploads** — MIME sniffing po stronie serwera (nie tylko `Content-Type` headera), antivirus scan (ClamAV w V1.1), max 50MB.

### 8.10. GDPR compliance

- **Consent management** — `user_consents` table trackuje wersje zaakceptowanych polityk.
- **DSR (Data Subject Rights):**
  - Eksport danych — `POST /api/v1/legal/data-request { type: 'access' }` → async job (max 24h) → email z link do ZIP (signed URL, TTL 7 dni).
  - Usunięcie — `POST /data-request { type: 'erasure' }` → max 30 dni, z respektowaniem retencji prawnej (transakcje 7 lat, ID docs 5 lat, NDA 10 lat).
  - Sprostowanie — `PATCH /api/v1/users/me`.
  - Portability — eksport w formacie JSON + CSV.
- **Cookie consent** — banner zgodny z EU ePrivacy. `cookies_analytics` i `cookies_marketing` opt-in (nie opt-out!).
- **DPO** — `dpo@g-boss.com`, osobny endpoint `/privacy`. Podprocesorzy w `sub_processors` publikowani.

#### 8.10.1. Cookie banner & consent categories (EU ePrivacy detail)

Per SESJA_08 §F — kategorie ciasteczek i mechanizm zgody. Source of truth: `user_consents` table (§4.2 MIGRATION 009).

**4 kategorie** (żadna anonymous tracking, pierwsza wizyta = brak żadnego non-necessary cookie):

| Kategoria | Opt-in wymagany? | Przykłady cookies | Retencja |
|-----------|-------------------|-------------------|----------|
| **Necessary** | Nie (legal basis: legitimate interest, Art. 6.1.f) | `sb-access-token`, `sb-refresh-token` (Supabase), `cf-bm` (Cloudflare bot mgmt), `__Host-csrf` | Session lub 7 dni (auth) |
| **Functional** | Tak (soft opt-in w banner) | Language preference, dashboard layout, recently viewed Deal Rooms | 1 rok |
| **Analytics** | Tak (explicit opt-in) | PostHog `ph_*`, Datadog RUM `dd_*`, Google Analytics — **tylko po opt-in** | 13 miesięcy |
| **Marketing** | Tak (explicit opt-in) | LinkedIn Insight Tag, Facebook Pixel, ad retargeting — **tylko po opt-in** | 6 miesięcy |

**Banner flow:**

```
Pierwsza wizyta (brak cookies except necessary):
  → Banner (bottom, non-intrusive, NOT modal blocking access):
    [Accept All] [Reject Non-Essential] [Customize]

"Customize" → Modal z toggle per category:
  ☑ Necessary (locked, "Required for the site to work")
  ☐ Functional
  ☐ Analytics
  ☐ Marketing
  [Save Preferences]
```

**Storage mechanizm** (per SESJA_08 §F):

1. **Frontend cookie** `gboss_consent` (1 rok) — zawiera JSON `{functional: true, analytics: false, marketing: false, version: "1.0", decided_at: "2025-..."}`.
2. **Backend** `user_consents` — dla zalogowanych userów, każda zmiana INSERT nowego wiersza (historia niezmienna, immutable audit trail). Pola: `consent_type` (`cookies_functional`/`cookies_analytics`/`cookies_marketing`), `consented` (bool), `consent_method` ('banner'/'settings'/'checkbox'), `ip_address`, `user_agent`, `document_version`.
3. **Pre-consent cookies** (przed decyzją usera): TYLKO `necessary`. Żadne tracking skrypty nie ładują się do momentu opt-in.

**Consent withdrawal:**
- Settings page: `/settings/privacy/cookies` pokazuje aktualne preferencje + toggle.
- Change → INSERT `user_consents` z `consented=false` + trigger JS (usunięcie cookies + odmontowanie skryptów).
- `gboss_consent` cookie zaktualizowany.

**Legal basis tracking:** każdy wiersz `user_consents` zawiera `document_version` odwołujące się do wersji w `legal_documents` — zgoda NIE jest ważna dla nowej wersji Privacy Policy (re-consent prompt przy major version bump).

#### 8.10.2. Content moderation & user agreement tracking (extended schema)

Per SESJA_08 §H — extended schema dla Trust & Safety operations + agreement audit trail.

```sql
-- User agreement history (link user → legal_documents version, immutable)
CREATE TABLE user_agreement_history (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id           UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    document_id       UUID NOT NULL REFERENCES legal_documents(id),
    agreed_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    ip_address        INET,
    user_agent        TEXT,
    agreement_method  TEXT CHECK (agreement_method IN
                      ('registration','update_prompt','settings','re_consent')),
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, document_id)  -- one agreement per document version per user
);
CREATE INDEX idx_uah_user ON user_agreement_history (user_id, agreed_at DESC);

-- Account deletion requests (separate from erasure for UX + dual-confirmation flow)
CREATE TABLE account_deletion_requests (
    id                     UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id                UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    requested_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    reason_category        TEXT CHECK (reason_category IN
                           ('not_using','too_expensive','found_alternative','privacy_concern','other')),
    reason_details         TEXT,
    -- Email confirmation (prevent accidental deletion)
    confirmation_code      TEXT NOT NULL,              -- 6-digit code sent via email
    confirmed_at           TIMESTAMPTZ,
    -- Status
    status                 TEXT NOT NULL DEFAULT 'pending'
                           CHECK (status IN ('pending','confirmed','processing','completed','cancelled')),
    -- Data export (offered before deletion)
    data_exported          BOOLEAN NOT NULL DEFAULT false,
    export_url             TEXT,                        -- Signed S3 URL
    export_expires_at      TIMESTAMPTZ,
    -- Scheduled deletion (30 days post-confirmation grace period, per §8.11)
    scheduled_deletion_date DATE,
    deleted_at             TIMESTAMPTZ,
    -- What was retained (legal hold / retention)
    retained_data_types    JSONB,                       -- ['invoices','verification','disputes']
    retention_reasons      JSONB,                       -- {'invoices': 'polish_tax_7yr', 'verification': 'aml_5yr'}
    -- Cancellation (during grace period)
    cancelled_at           TIMESTAMPTZ,
    cancellation_reason    TEXT,
    created_at             TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at             TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_adr_status ON account_deletion_requests (status, scheduled_deletion_date)
    WHERE status IN ('pending','confirmed','processing');

-- Data retention log (audit trail of automated deletion/anonymization jobs)
CREATE TABLE data_retention_log (
    id                     UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    data_type              TEXT NOT NULL,              -- 'user_profile','messages','deal_room','verification', etc.
    record_count           INT NOT NULL,
    action                 TEXT NOT NULL CHECK (action IN ('deleted','anonymized','archived','retained')),
    reason                 TEXT NOT NULL CHECK (reason IN
                           ('retention_expired','user_request','legal_requirement','account_deletion','system_cleanup')),
    -- Context (nullable — may be bulk operation)
    related_user_id        UUID REFERENCES users(id),
    related_request_id     UUID REFERENCES data_subject_requests(id),
    related_deletion_id    UUID REFERENCES account_deletion_requests(id),
    -- Execution
    executed_by            TEXT NOT NULL,              -- 'system:retention_job' or 'admin:{email}'
    executed_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
    details                JSONB,                      -- {'table': 'failed_logins', 'cutoff_date': '...'}
    created_at             TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_drl_time ON data_retention_log (executed_at DESC);
CREATE INDEX idx_drl_user ON data_retention_log (related_user_id)
    WHERE related_user_id IS NOT NULL;

-- Content moderation log (per SESJA_08 §H.5 content_moderation + §13.9 MVP baseline)
CREATE TABLE content_moderation_log (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    content_type      TEXT NOT NULL CHECK (content_type IN
                      ('profile','message','document','review','deal_room','innovation_post')),
    content_id        UUID NOT NULL,
    user_id           UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    -- Report source
    reported_by       UUID REFERENCES users(id),       -- NULL if auto-flagged
    report_reason     TEXT,                            -- 'spam','abuse','illegal','ip_violation','other'
    report_details    TEXT,
    -- Moderation action
    action_taken      TEXT NOT NULL CHECK (action_taken IN
                      ('approved','warning','content_removed','content_edited',
                       'account_restricted','account_suspended','account_banned')),
    action_reason     TEXT,
    automated         BOOLEAN NOT NULL DEFAULT false,  -- AI classifier (V1.1) vs manual review
    moderated_by      TEXT NOT NULL,                   -- 'system:classifier' or 'admin:{email}'
    -- Appeal workflow
    appeal_filed      BOOLEAN NOT NULL DEFAULT false,
    appeal_text       TEXT,
    appeal_status     TEXT CHECK (appeal_status IN ('pending','upheld','reversed','dismissed')),
    appeal_resolved_at TIMESTAMPTZ,
    appeal_result     TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_mod_user ON content_moderation_log (user_id, created_at DESC);
CREATE INDEX idx_mod_content ON content_moderation_log (content_type, content_id);
CREATE INDEX idx_mod_appeal ON content_moderation_log (appeal_status)
    WHERE appeal_filed = true AND appeal_status = 'pending';
```

**Migration mapping:** powyższe tabele dodane do MIGRATION 009 (`009_legal_and_gdpr.sql`) — patrz §4.8.1 migration order (rozszerzenie istniejącej migracji — w implementacji może być split na `009a_legal_and_gdpr_core.sql` i `009b_legal_and_gdpr_extended.sql` dla clean deploy).

**RLS additions:**

| Tabela | SELECT | INSERT/UPDATE/DELETE |
|--------|--------|----------------------|
| `user_agreement_history` | self + admin | insert: self (via registration/prompt flow); immutable (no UPDATE/DELETE) |
| `account_deletion_requests` | self + admin | insert: self; update: self (confirm) + system (process); delete: nigdy (retention) |
| `data_retention_log` | admin only | insert: system only; immutable |
| `content_moderation_log` | self (own `user_id` entries) + admin | insert: system + admin; update: admin (appeal resolution) |

**Cron jobs** (per SESJA_08 §C Automatic Deletion Schedules):

| Job | Frequency | Action | Logs to |
|-----|-----------|--------|---------|
| `cleanup_failed_logins` | Daily 03:00 UTC | DELETE FROM login_attempts WHERE created_at < now() - interval '90 days' | `data_retention_log` |
| `cleanup_ai_logs` | Daily 03:30 UTC | DELETE FROM ai_usage_log WHERE created_at < now() - interval '90 days' (redact tokens only) | `data_retention_log` |
| `cleanup_search_history` | Weekly Sunday 04:00 UTC | DELETE FROM search_history WHERE created_at < now() - interval '12 months' | `data_retention_log` |
| `cleanup_notifications` | Monthly 1st 05:00 UTC | DELETE FROM notifications WHERE read_at IS NOT NULL AND read_at < now() - interval '6 months' | `data_retention_log` |
| `process_deletion_queue` | Daily 06:00 UTC | Execute `account_deletion_requests` where `scheduled_deletion_date <= today AND status='confirmed'` | Per-user `data_retention_log` entry |
| `expire_deal_rooms` | Daily 02:00 UTC | Mark Deal Rooms 30 days post-closure for cleanup per §7.3.1 Storage & Retention | `data_retention_log` |
| `cleanup_unverified_accounts` | Daily 04:30 UTC | DELETE users WHERE is_verified=false AND created_at < now() - interval '7 days' | `data_retention_log` |

Wszystkie jobs implementowane w `apps/api/src/modules/legal/jobs/` + scheduled via `@nestjs/schedule` z Redis lock (prevent double execution w multi-instance deploy).

### 8.11. GDPR erasure cascades (per-system)

Immutable history (Property 14) + eventual consistency (Neo4j, Pinecone) + event-sourcing (outbox) tworzą **konflikty z right-to-erasure**. Tu jawnie definiujemy per-system behavior.

**Definicje:**
- **Hard delete** — wiersz całkowicie usunięty z DB.
- **Tombstone** — wiersz pozostaje, wszystkie PII zastąpione `[redacted per GDPR request YYYY-MM-DD]`, timestamp zachowany dla audit.
- **Anonymization** — wiersz pozostaje, PII zastąpione deterministic pseudonym (`User#a7f3b`), żaden link do oryginalnego usera nie jest możliwy.

**Cascade per system:**

| System | Strategia | Uzasadnienie | SLA |
|--------|-----------|--------------|-----|
| `users`, `user_profiles`, `user_company_roles` | **Hard delete** przy DSR erasure | Źródło prawdy — nie ma retencji legal | 30 dni |
| `user_subscriptions`, `payment_transactions`, `invoices`, `bounty_obligations` | **Anonymization** | Retencja księgowa 7 lat (Polska podatki) | Anonymized po 30 dni, full delete po 7 lat |
| `verification_records` | **Hard delete po 5 latach** (retencja AML), anonymized wcześniej | AML legal basis | Anonymized 30d, full delete 5 lat |
| `deal_room_messages` | **Tombstone** | Immutable history + dispute resolution; content usuwamy ale timestamp + sender placeholder zostaje | 30 dni |
| `deal_room_documents` | **Hard delete z S3** + tombstone w DB metadata | Documents zawierają PII wysokiej rangi | 30 dni |
| `deal_room_ratings`, `recommendations` | **Anonymization** | Ratings są "świadectwem" o partnerze; usunięcie = manipulacja opinii | Pseudo-nymed: `"Anonymous (Member)"` |
| `confirmations` | **Hard delete** po erasure giver'a | Jeśli confirmer usuwa konto, jego confirmations nie mają sensu | Immediate cascade |
| `domain_events` / outbox | **Tombstone payload** | Audit event timestamp zostaje, `payload.user_id` zanonymizowany, PII fields w payload `[redacted]` | 30 dni |
| `trust_score_history` | **Tombstone** | Audit score zmian potrzebny dla disputes; PII scrubbed | 30 dni |
| `notifications` | **Hard delete** | Nie ma retencji | Immediate |
| `chain_flow_steps` | **Anonymization** | Potrzebne dla bounty history, ale nie musi być nazwisko | Pseudo-nymed |
| **Neo4j** `User` node | **Tombstone → :DeletedUser label** | Usunięcie node = utrata Deep Chain integrity (degree liczenie, paths); zachowujemy strukturę grafową | `MATCH (u:User {id: $uid}) REMOVE u:User SET u:DeletedUser, u.id = 'deleted_' || u.id, u.trust_score = NULL, u.helpfulness = NULL` — w ciągu 30 dni |
| **Pinecone** embeddings | **Hard delete** po metadata filter | Vector + metadata zawierają fragmenty profilu | `index.delete(filter={"user_id": uid})` w ciągu 30 dni; async batch job dla `pending_erasures` |
| **S3 documents** (Deal Room) | **Hard delete** | Files z PII | Immediate po DSR approve + S3 versioning również permanently deleted |
| **S3 backup snapshots** | **Retention policy** | Nie usuwamy per-user z backup (techniczny koszt ogromny); zamiast tego: **30-day backup retention + 7-year legal archive wyłącznie zanonymizowany dump** | Generowany anonymized dump raz w miesiącu, stare backupy rotate-out |
| Datadog logs / Sentry events | **Retention 30 dni** (już w §13.1) + PII scrubbing w loggerze (Property 26) → logs **nigdy** nie zawierają PII w surowej formie | Property 26 | N/A — logs nie zawierają identyfikowalnych danych per se |
| Resend/SES email logs | **Delete after 90 days** (external providers' retention); request provider deletion via API | Provider-specific | 90 dni |
| Stripe customer record | Pozostaje (Stripe jest osobnym controllerem); **cancel subscription + request Stripe data deletion via API**; Stripe retencja 7 lat (finansowa) | Stripe legal | Dependent on Stripe |

**Implementacja:**

1. **DSR erasure flow:** `POST /legal/data-request { type: 'erasure' }` → `INSERT data_erasure_requests(user_id, requested_at, status='pending_review')`.
2. **Review (max 7 dni):** DPO manualnie aprobuje (SLA GDPR = 30 dni total).
3. **Approved:** trigger `ErasureOrchestrator` saga (patrz §9.3-style):
   - Step 1: lock user (`users.is_suspended=true, suspended_reason='erasure_in_progress'`).
   - Step 2: emit `user.erasure_started` event → kaskadowe handler-y per system (parallel).
   - Step 3-N: każdy handler implementuje strategy z tabeli powyżej.
   - Step final: `UPDATE data_erasure_requests SET status='completed', completed_at=now()` + email confirmation do byłego usera (na alternative email jeśli podany).
4. **Exception handling:** handler fail → retry 3x → manual queue. SLA tracking w tabeli `data_erasure_requests.per_system_status JSONB`.

**Użytkownik ma prawo wiedzieć co zostało zachowane:** w confirmation email lista "Oto dane które zostały anonymized (nie usunięte) z uzasadnieniem legal basis": subscription history (retencja podatkowa 7 lat), ratings dane przez partnerów handlowych (legitimate interest of other users), verification records (AML retencja 5 lat).

**Property 29 (patrz §20):** *For any* user U z approved erasure request na czas `T`, po `T + 30 dni`: w żadnym z systemów (Postgres, Neo4j, Pinecone, S3, logs, Stripe metadata gdzie Stripe odpowiedział OK) nie istnieje rekord z identyfikującym `U` (imię, email, phone) — z wyjątkiem zanonymizowanych rekordów które nie pozwalają na reidentyfikację.

#### 8.11.1. Data Retention Schedule

Pełna specyfikacja retention periods per data type (source: SESJA_08 §C). Używane przez GDPR compliance officer + automated deletion jobs.

**🔴 Active account data** (while account exists):

| Data type | Retention | Notes |
|-----------|-----------|-------|
| Profile data | Account lifetime | User-deletable |
| Connections | Account lifetime | Mutual deletion rules (§8.11 table) |
| Messages (DM) | Account lifetime | Both parties have copy |
| Trust Score | Account lifetime | Recalculated on delete |
| AI preferences | Account lifetime | User-deletable anytime |

**🟡 Post-account-deletion retention:**

| Data type | Retention after delete | Legal basis |
|-----------|------------------------|-------------|
| Basic identity (name, email) | 30 days | Account recovery window |
| Full profile | Immediate deletion | Nie jest potrzebne |
| Transaction records (invoices, payments) | **7 years** | Polish tax law (Ordynacja podatkowa Art. 86) |
| Deal Room content | Per retention plan (12mo default; extendable) | Legal evidence + user choice (§7.3.1) |
| ID verification docs | **5 years** | AML compliance (Dyrektywa AML5 + PL law) |
| Signed NDAs | **10 years** | Contract validity (Polish civil law Art. 118) |
| Dispute records | **7 years** | Legal protection |
| Security logs (login attempts) | **2 years** | Security audit |

**🟢 Automatic deletion (runtime housekeeping):**

| Data type | Auto-delete after | Mechanism |
|-----------|-------------------|-----------|
| Failed login attempts | 90 days | Nightly cron job |
| Session tokens (inactive) | 7 days | Automated (Redis TTL) |
| AI conversation logs | 90 days | Nightly cron (after cost aggregation) |
| Search history | 12 months | Nightly cron |
| Notification history | 6 months | Nightly cron |
| Analytics events (PostHog) | 26 months | GA4 standard default |
| Email delivery logs (Resend/SES) | 30 days | Provider policy |
| Temporary files (uploads, thumbnails) | 24 hours | S3 lifecycle policy |
| Expired Deal Rooms | 30 days after `retention_expires_at` | Grace period then delete |
| Unverified accounts | 7 days | No ID verification → delete (CP-3) |
| Incomplete registrations | 48 hours | Never completed → delete |

**🔵 Special retention cases:**

- **Legal hold:** gdy pending litigation/investigation, normal deletion **suspended** (manual lock w `data_erasure_requests.legal_hold_until`). Data preserved until legal hold lifted. Notified to user: "Your data erasure is paused due to legal requirements."
- **Elite Vault (V1.1 E2EE):** G-BOSS nie może odczytać content (cryptographic isolation). Deletion = destruction of user's Shamir's Secret Sharing key + re-encryption key. Ciphertext może krótko pozostać w S3 (async cleanup), ale bez klucza jest **cryptographically unrecoverable**.
- **Founding Member status:** Badge/number **retained permanently** (anonymized after account deletion). UI shows "User #1234 (Deleted)" dla preservation of historical numbering (Property 30 — founding member numbering is immutable).
- **Ratings & reviews:** **Anonymized** on account deletion (patrz §8.11 table, strategia = anonymization). Publiczny rating changed to "Former Member rated..." + star rating preserved. Content zachowany dla platform integrity (prevents retaliation-driven deletion).

**Implementation:** pojedynczy job `data-retention-sweeper` (BullMQ, hourly schedule) skanuje tabele według powyższego harmonogramu. Każde usunięcie zapisuje `audit_log` entry z reason (np. "auto_retention_expired: session_tokens"). GDPR officer ma dashboard (`/admin/retention-stats`) pokazujący counts i anomalie.

### 8.12. Multi-provider identity verification routing (per SESJA_01 §B.ID Verification)

MVP obsługuje weryfikację tożsamości w **150+ krajach**. Żaden pojedynczy provider nie pokrywa wszystkich jurysdykcji z akceptowalną jakością, dlatego implementujemy **multi-provider strategy** za jednolitym adapterem w `apps/api/src/modules/verification/`.

**Warstwowa strategia:**

```
Layer 1 — Primary:    Onfido (lub Veriff po country routing)
Layer 2 — Fallback:   Sumsub (gdy primary fail lub low coverage)
Layer 3 — Enhanced:   Video verification (Tier 3 VIP, human/AI-assisted)
Layer 4 — Business:   Trulioo GlobalGateway (company verification 80+ krajów)
```

**Country routing matrix** (source: SESJA_01 §B.ID tabela):

| Region | Primary | Fallback | Uzasadnienie |
|--------|---------|----------|--------------|
| EU/EEA | Onfido | Veriff | Oba mocne w EU; Onfido lepsze 3D Liveness |
| UK | Onfido | Veriff | Onfido HQ w UK; Companies House integration |
| USA | Onfido | Sumsub | Onfido USA coverage > Veriff |
| LATAM | Sumsub | Onfido | Sumsub mocny w Mexico/Brazil |
| Azja (JP/KR/SG) | Veriff | Sumsub | Lepsze pokrycie lokalnych ID |
| Bliski Wschód (UAE/SA) | Sumsub | Veriff | Regional expertise |
| Afryka | Sumsub | Onfido | Sumsub szersze pokrycie |

**Provider-agnostic adapter:**

```typescript
// apps/api/src/modules/verification/providers/base.provider.ts
export interface IdentityVerificationProvider {
  readonly name: 'onfido' | 'veriff' | 'sumsub';
  readonly supportedCountries: Set<ISO3166Alpha2>;
  readonly avgCostUsd: number;

  createSession(user: User, country: string): Promise<{ sdkToken: string; providerRef: string }>;
  handleWebhook(payload: unknown, signature: string): Promise<VerificationResult>;
  deduplicate(documentNumber: string): Promise<{ duplicate: boolean; existingUserId?: string }>;
}
```

**Routing logic** w `VerificationService.startVerification()`:

1. Wybór primary na podstawie `user.country_code` (tabela routing).
2. Jeśli primary zwraca `provider_unavailable` lub `unsupported_document_type` → automatic fallback do secondary.
3. Wynik zawsze zapisany w `verification_records` z `provider` (enum), `provider_check_id`, `provider_cost_cents`.
4. Cost attribution per user → raport w `/admin/verification-costs`.

**Deduplication cross-provider** (krytyczne dla Property 27 anti-multi-account z §7.1.1):

```sql
-- Niezależnie od providera, `document_number_hash` jest sha256(document_number + country) i jednoznaczny
CREATE UNIQUE INDEX idx_verification_doc_hash
  ON verification_records (document_number_hash)
  WHERE status IN ('approved','pending');  -- rejected nie blokuje retry
```

Gdy user A próbuje weryfikować ten sam `document_number` co istniejący user B → `E3012 document_already_linked`, manual review queue. Dotyczy również **cross-provider**: user weryfikuje paszportem w Onfido, potem próbuje tym samym w Sumsub → block.

**Webhook normalization:**

Każdy provider ma inny webhook format. Adapter konwertuje do kanonicznego `VerificationResult`:

```typescript
type VerificationResult = {
  providerRef: string;
  status: 'approved' | 'rejected' | 'manual_review' | 'expired';
  documentType: 'passport' | 'id_card' | 'driver_license' | 'residence_permit';
  documentCountry: ISO3166Alpha2;
  documentNumberHash: string;   // sha256 — unique cross-provider
  facialCheckPassed: boolean;
  livenessCheckPassed: boolean;
  watchlistHits: string[];       // AML
  rawPayload: object;            // zachowane dla audit + reprocessing
};
```

**Video verification (Tier 3 VIP — Enhanced layer):**

Dla tier VIP+ opcjonalny step: 60-sekundowe video call gdzie user pokazuje dokument na żywo + odpowiada na 2-3 pytania. Wariant MVP = AI-assisted (nagrane, AI analizuje spójność z Onfido data + sprawdza liveness markers). V1.1 = human review dla edge cases.

```sql
CREATE TABLE verification_video_sessions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id),
    recording_url   TEXT NOT NULL,                       -- S3, KMS encrypted, 90-day TTL
    ai_confidence   NUMERIC(3,2),                        -- 0.00-1.00
    ai_flags        JSONB NOT NULL DEFAULT '[]'::jsonb,  -- ['face_mismatch','document_blur']
    reviewed_by     UUID REFERENCES users(id),           -- admin, nullable (AI-only path)
    reviewed_at     TIMESTAMPTZ,
    result          TEXT CHECK (result IN ('approved','rejected','inconclusive')),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

**Alternative verification signals (Trust Score bonuses, per SESJA_01 §C):**

Poza główną weryfikacją dokumentu, user może podnieść swoją wiarygodność przez **dodatkowe signals** — każdy daje bonus w kategorii Fundament lub Potwierdzenia (nie zastępuje ID verification; jest nakładką).

| Signal | Kategoria | Bonus pkt | MVP/V1.1 |
|--------|-----------|-----------|----------|
| Company email domain verification (`user@company.com` gdzie `company` w `user_company_roles`) | Fundament | +0.5 | MVP |
| LinkedIn OAuth connection (public profile URL match) | Fundament | +0.5 | MVP |
| Twitter/X OAuth (account age ≥1 year) | Fundament | +0.25 | V1.1 |
| Video introduction (60-90s publiczne intro) | Fundament | +1 | MVP (achievement) |
| Peer vouching (3+ zweryfikowanych userów z Trust Score ≥70 poręcza) | Potwierdzenia | +2 (łącznie, nie per peer) | V1.1 |
| Notarized verification (Elite-only, partner notarialny) | Potwierdzenia | +3 (replaces role confirmation cap) | V1.1 |

Wszystkie signals oznaczone w UI badge'ami (LinkedIn icon, Shield+✓ itp.) — buduje zaufanie bez ujawniania score breakdown niewłaściwym tierom.

**Peer Vouching workflow (V1.1 — spec ready for implementation, per SESJA_01 §C Option B):**

1. User inicjuje `POST /verification/peer-vouch/request` z listą 3-7 zweryfikowanych userów z Trust Score ≥70 (primary audience: długoletni znajomi na platformie).
2. Each vouchee dostaje notyfikację `verification.peer_vouch_requested` + modal: "{name} is asking you to vouch for them. By vouching, your reputation is linked — if they commit fraud, you lose points too."
3. Vouchee potwierdza w `POST /verification/peer-vouch/:request_id/confirm` z optional 200-char note.
4. Rekord w `peer_vouches` (UUID id, vouched_user_id, voucher_id, confirmed_at, note, revoked_at).
5. Gdy ≥3 confirmations od userów z `trust_score ≥ 70` → trigger +2 pkt Potwierdzenia dla vouched_user + badge "🛡️ Peer Vouched".
6. Jeśli vouched_user dostanie penalty "Fraud detected" (§7.1.3) → każdy voucher traci -3 pkt Confirmations (cascade penalty), notification "Your vouch was broken".
7. Voucher może `POST /verification/peer-vouch/:vouch_id/revoke` w dowolnym momencie — usuwa benefit + notification do vouched user.

**Video Introduction flow (MVP achievement, +1 pkt Fundament):**

- UI: `/profile/video-intro` page — in-browser WebRTC recorder (MediaRecorder API), max 90s, target 60s.
- Prompts pokazane jako overlay: "What do you do?" → "What are you looking for?" → "Why G-BOSS?".
- Upload do Supabase Storage (path `video-intros/{user_id}/{uuid}.webm`), max 20MB.
- AI analysis (V1.1): transcribe via Whisper + Scribe summary + profanity/face match check.
- Widoczność: publiczna na profilu (behind "[▶️ Video]" button na photo). User może wyłączyć (`users.video_intro_visible` bool).

**Koszt per tier** (referencja decyzji, source SESJA_01 §B):

| Tier | Verification koszt jednorazowy | Rewaryfikacja |
|------|-------------------------------|---------------|
| Trial | $0 (email only) | N/A |
| Member | $2-4 (primary) | Co 12 miesięcy |
| Partner | $5-10 (primary + business registry check) | Co 12 miesięcy |
| VIP | $15-30 (primary + video + AML screening) | Co 12 miesięcy |
| Elite | $50-200 (full: Trulioo + Open Banking/audited report + optional notary) | Co 6 miesięcy |

#### 8.12.1. Transaction Capacity signals (Elite tier, per SESJA_02 §C)

Poza ID verification, Elite tier może zadeklarować **Transaction Capacity** — poziom zdolności finansowej pozwalający wyświetlać badge "Transaction Ready up to €X" innym userom. System **community-first**: peer confirmation jest equally valid co document upload.

**Capacity levels** (brackets):

| Level | Zakres deklarowany | Minimum peer confirmations | Document alternative |
|-------|--------------------|-----------------------------|-----------------------|
| **Starter** | do €50k | 0 (self-declared, low-trust badge) | — |
| **Growth** | €50k–€250k | 1+ peer z Trust Score ≥70 | Bank statement (AI-verified) |
| **Scale** | €250k–€1M | 3+ peers z Trust Score ≥70 | Audited financial report |
| **Enterprise** | €1M+ | 5+ peers z Trust Score ≥85 | D&B/Creditsafe report + audited financials |

**Schema:**

```sql
CREATE TABLE user_transaction_capacity (
    user_id                   UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    declared_level            TEXT CHECK (declared_level IN ('starter','growth','scale','enterprise')),
    declared_at               TIMESTAMPTZ,
    peer_confirmations_count  INT NOT NULL DEFAULT 0,
    document_verified_level   TEXT,                     -- ≤ declared_level
    document_verified_at      TIMESTAMPTZ,
    document_provider         TEXT,                     -- 'self_upload_ai' | 'codat_v2' | 'open_banking_v2'
    display_badge             BOOLEAN NOT NULL DEFAULT false,
    badge_visibility          TEXT DEFAULT 'public' CHECK (badge_visibility IN ('public','connections','private'))
);
```

**Logika display:**
- Badge "Transaction Ready" widoczny tylko gdy `peer_confirmations_count ≥ minimum(level)` LUB `document_verified_level = declared_level`.
- User zawsze może wybrać `badge_visibility = 'private'` (GDPR preference).
- **MVP: tylko self-declared + peer confirmations**. Document verification i Open Banking (Plaid, Nordigen) w V2 (per SESJA_02 §B Option B1 Open Banking — wysoki koszt integracyjny, niska priorytetowość dla MVP).

**Peer confirmation flow:** inny user który zrobił deal (`deal_rooms.closed_won`) w zakresie danego level może `POST /verification/capacity/confirm` potwierdzając że counterparty operuje na tym poziomie. Gated przez `deal_rooms.closed_won` evidence (nie można potwierdzać bez historii deal).

### 8.13. GDPR DSR procedures (Art. 15-22 step-by-step, per SESJA_08 §B)

Kontekst: §8.10 listed DSR rights; tu dajemy **operational procedure** per right — endpoint, processing steps, SLA breakdown, responsible party, stored audit trail.

**Common DSR framework** (applies to all rights):

1. User submits request via `POST /api/v1/legal/data-request { type, details, attachments[] }` OR email `privacy@g-boss.com` (manually entered to queue).
2. `INSERT gdpr_requests { user_id, type, status='received', received_at=now(), requested_data JSONB }` (schema MIGRATION 009).
3. **Identity verification** (if email route): verify user identity via password challenge + optional ID verification step (prevents impersonation GDPR attack).
4. DPO / Trust & Safety team assigned via round-robin; `gdpr_requests.assigned_to = :admin_id`.
5. Track SLA: default **30 days** (Art. 12.3); extension +60 days for complex requests (must notify user within 30 days — `gdpr_requests.extended_notified_at`).
6. Final response logged + email sent; request archived to `gdpr_erasure_log` dla 3-year audit retention.

**Per-right procedures:**

| Right | Endpoint | Steps | SLA | Artifacts |
|-------|---------|-------|-----|-----------|
| **Access (Art. 15)** | `POST /legal/data-request { type: 'access' }` | 1. Validate identity. 2. Trigger async job `DataExportJob` (BullMQ): query all user data across Postgres, Neo4j (1st-degree only for privacy of others), Pinecone metadata, S3 documents. 3. Package as ZIP (JSON + human-readable PDF summary). 4. Upload to S3 `exports/` bucket with signed URL TTL 7 days. 5. Email user download link. | **24h** target (automated); max 30d | ZIP file + access log entry in `gdpr_erasure_log` |
| **Rectification (Art. 16)** | `PATCH /users/me` (direct edit) OR `POST /legal/data-request { type: 'rectification' }` for locked fields | 1. Direct fields: update immediately via profile edit. 2. Locked fields (verified name after ID check, company KRS info): support ticket → DPO review → manual update w audit trail. | **Instant** (direct) / **5 business days** (locked fields) | `audit_log` entry with old/new values |
| **Erasure (Art. 17)** | `POST /legal/data-request { type: 'erasure' }` (also settings "Delete account" button) | 1. Confirmation step ("Are you sure?") + data export offer. 2. `gdpr_requests.status='pending_review'`; DPO reviews for legal hold/retention conflicts. 3. Approved → `ErasureOrchestrator` saga triggers (§8.11). 4. Per-system cascade (Postgres hard delete, Neo4j tombstone, Pinecone delete, S3 delete, Stripe customer delete, Sentry PII scrubbing). 5. Confirmation email w/ list of retained-anonymized data (subscription history 7y, ratings). | **30 days** (Art. 17.1) | Cascade log in `gdpr_erasure_log` with per-system status |
| **Restriction (Art. 18)** | `POST /legal/data-request { type: 'restriction', reason }` | 1. DPO assesses (grounds per Art. 18.1: accuracy contested, processing unlawful, no longer needed but required by user for legal claims). 2. Approved → `users.is_restricted = true` flag; restrict DB reads to user himself (RLS enhanced policy); pause all profile visibility to other users + AI processing. 3. User notified + maintenance mode for their account. | **5 business days** | `audit_log` + `users.is_restricted` flag |
| **Portability (Art. 20)** | `POST /legal/data-request { type: 'portability' }` | 1. Same as Access, but structured machine-readable format (JSON + CSV per entity). 2. Includes only data provided by user AND processed by automated means. 3. Does NOT include derived data (e.g., Trust Score computed from others' ratings — that's G-BOSS's processing). | **24 hours** | Same as Access but narrower scope (Art. 20.1) |
| **Objection (Art. 21)** | Per-purpose toggles in `/settings/privacy` + unsubscribe links | 1. Marketing objection: instant opt-out (email preferences). 2. Analytics objection: instant (cookie banner, `user_consents` revoke). 3. Legitimate interest objection (e.g., fraud detection, security logs): DPO review dla compelling grounds. | **Instant** (marketing/analytics) / **5 business days** (legitimate interest) | `user_consents` entry with `revoked_at` |
| **No automated decisions (Art. 22)** | `POST /legal/data-request { type: 'human_review', decision_id }` | 1. Applies to automated decisions with legal/similarly significant effects (see §8.14). 2. User can contest any Trust Score penalty, AI abuse L3/L4 action, Matchmaker exclusion. 3. Request routed to human reviewer (Trust & Safety team); non-automated review + written explanation. | **5 business days** | `automated_decision_reviews` table (new, proposed schema below) |

**New table `automated_decision_reviews`:**

```sql
CREATE TABLE automated_decision_reviews (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES users(id),
    decision_type   TEXT NOT NULL,  -- 'trust_score_penalty' | 'ai_abuse_suspension' | 'matchmaker_exclusion'
    decision_id     UUID,           -- reference to penalty/event/match
    original_basis  JSONB NOT NULL, -- snapshot of reasoning
    requested_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    reviewed_by     TEXT,           -- admin identifier
    reviewed_at     TIMESTAMPTZ,
    outcome         TEXT,           -- 'upheld' | 'reversed' | 'modified'
    outcome_details TEXT,
    CONSTRAINT review_sla_check CHECK (reviewed_at IS NULL OR reviewed_at <= requested_at + interval '7 days')
);
CREATE INDEX idx_adr_user_pending ON automated_decision_reviews (user_id) WHERE reviewed_at IS NULL;
```

**Escalation path:** user unsatisfied z DSR response → complaint to **Polish Supervisory Authority (UODO)** — mail `kancelaria@uodo.gov.pl` lub online. UODO contact in Privacy Policy §13 (`ul. Stawki 2, 00-193 Warszawa, https://uodo.gov.pl`).

### 8.14. Automated Decision-Making disclosure (GDPR Art. 22, per SESJA_08 §B)

GDPR Art. 22 requires disclosure of **solely automated decisions** with **legal or similarly significant effects** + right to human review + meaningful info about logic involved.

**G-BOSS automated decisions (inventory, as of MVP V1.0):**

| Decision | Solely automated? | Effect | Logic disclosed in Privacy Policy |
|----------|------------------|--------|-----------------------------------|
| **Trust Score calculation** (§7.1) | Yes (deterministic) | Badges displayed, affects matching + searchability. **Similarly significant** (can impact business opportunities). | 5 categories, 100-point max, deterministic formula published in §7.1; user can view breakdown |
| **AI abuse L1-L3 response** (§6.10) | Yes (triggered by detection rules) | Temporary AI feature suspension. **Similarly significant** per EDPB guidelines |  Detection patterns: prompt injection regex, quota exceeded, unusual pattern scoring; severity tier logic |
| **AI abuse L4 ban** | **No** (manual review required) | Account suspension | Manual Trust & Safety review — NOT solely automated, Art. 22 not applicable |
| **Matchmaker ranking** (§6.11) | Yes | User ranked in others' weekly digest. NOT legal effect, NOT similarly significant (no explicit disadvantage). | 7-factor scoring published; opt-out available via `matchmaker_preferences.opt_out` |
| **AI abuse rate limiting** (L1) | Yes | Temporary quota exhaustion (hour/day). NOT legal, NOT significant (transient). | Quota per tier (§5.3, §6.10 tables) |
| **Scout search ranking** (§6.11) | Yes | Ordering of search results. NOT legal, NOT significant. | Trust Score + relevance + connection proximity weights |
| **Payment processing decisions** | Stripe (external) | Transaction approval/decline. User has right to human review via Stripe + G-BOSS support. | Stripe Radar ML model (external disclosure at stripe.com) |
| **Fraud detection (referral, founding counter)** | Yes (rules-based) | Referral reward denial, slot reclamation. **Similarly significant** (economic impact). | IP matching, device fingerprint, payment method dedup rules |

**Privacy Policy §X (Automated Decision-Making disclosure — template text, transferred to `legal_documents`):**

> "G-BOSS uses automated decision-making for: calculating Trust Score (transparent 5-category formula, published at [link to §7.1]); detecting AI platform abuse (pattern detection per our AI Usage Policy); calculating matches (public 7-factor algorithm); fraud detection for referrals and Founding Members Program. You have the right under GDPR Article 22 to request human review of any decision that has a legal or similarly significant effect on you. Contact privacy@g-boss.com to request review. We will respond within 5 business days and provide a non-automated decision plus written explanation. Logic summaries for each automated system are available in our Help Center. You retain the right to contest any decision and to lodge a complaint with the Polish Supervisory Authority (UODO)."

**Implementation:** Privacy Policy pre-populated text (seed `003_legal_documents.sql`); Art. 22 request routed via §8.13 Right #7 procedure; `automated_decision_reviews` table tracks all reviews.

### 8.15. GDPR breach notification procedure (Art. 33-34, 72h rule)

Scenariusz: suspected security incident (unauthorized access, data leak, SQL injection success, insider misuse, compromised sub-processor). Procedure triggers within hours of detection.

**Severity classification** (determines notification obligations):

| Severity | Trigger | Timeline | Notify |
|----------|---------|----------|--------|
| **Confirmed breach, high risk** | PII exposed to unauthorized party + categories impacted include special categories (health, financial) OR volume >1000 records OR identity theft risk | 72h to UODO + immediate to affected users | UODO + affected users + DPO + legal |
| **Confirmed breach, low risk** | PII exposed but no risk assessment deems low (e.g., pseudonymized data leak, encrypted data stolen where keys secure) | 72h to UODO (document rationale for not notifying users) | UODO + DPO + legal |
| **Suspected incident, inconclusive** | Anomaly detected (alerts, logs), but scope unclear | Assess within 24h; escalate if confirmed breach | Internal only until confirmed |
| **Incident, no data exposed** | Technical incident (DDoS, outage) without data access | No GDPR notification needed (document in incident report) | Internal + status page |

**Procedure steps (within 72h):**

1. **Detection & triage** (T+0):
   - Alert source: SIEM (Datadog), Sentry PII leakage detection, sub-processor notification, user report.
   - Incident commander (IC) appointed (on-call security engineer).
   - Containment actions: revoke compromised credentials, isolate affected systems, block IP if attacker.

2. **Assessment** (T+4h):
   - DPO + legal assess scope: what data, how many users, risk level per EDPB Guidelines 9/2022.
   - Record in `security_incidents` table (new, proposed below).

3. **Documentation** (T+24h):
   - Write breach report: nature, categories of data, approximate number of affected records, likely consequences, measures taken.
   - Engage external legal counsel if severity=high.

4. **Notification to UODO** (T+72h hard deadline, Art. 33):
   - Submit via UODO online form (https://uodo.gov.pl) OR email `kancelaria@uodo.gov.pl`.
   - Include: contact info, nature of breach, categories and number of data subjects, likely consequences, measures taken/proposed.
   - If unable within 72h, submit with reasons for delay (still before deadline).

5. **Notification to affected users** (without undue delay, Art. 34):
   - If high risk: email to affected users in plain language (no legal jargon per Art. 34.2).
   - Include: contact point, likely consequences, measures taken + recommended user actions (password change, monitor transactions).
   - Posted to `status.g-boss.com` + in-app banner for affected users.

6. **Post-incident review** (T+14d):
   - Postmortem with root cause analysis (5 Whys).
   - Corrective actions: code fixes, control improvements, staff training.
   - Update `security_incidents.status='closed'` + publish summary to Trust Center (https://g-boss.com/trust).

**New table `security_incidents`:**

```sql
CREATE TABLE security_incidents (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    detected_at     TIMESTAMPTZ NOT NULL,
    severity        TEXT NOT NULL CHECK (severity IN ('low','medium','high','critical')),
    status          TEXT NOT NULL DEFAULT 'open'
                    CHECK (status IN ('open','contained','uodo_notified','users_notified','closed')),
    incident_commander_id UUID REFERENCES users(id),
    data_categories JSONB,           -- ['pii','financial','special_categories']
    affected_users_count INT,
    containment_at  TIMESTAMPTZ,
    uodo_notified_at TIMESTAMPTZ,
    users_notified_at TIMESTAMPTZ,
    root_cause      TEXT,
    corrective_actions JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
-- Invariant: if severity IN ('high','critical'), uodo_notified_at must be set within 72h
CREATE OR REPLACE FUNCTION enforce_breach_notification_sla() RETURNS trigger AS $$
BEGIN
    IF NEW.severity IN ('high','critical') AND NEW.status IN ('uodo_notified','users_notified','closed') THEN
        IF NEW.uodo_notified_at IS NULL OR NEW.uodo_notified_at > NEW.detected_at + interval '72 hours' THEN
            RAISE WARNING 'Breach notification SLA breached for incident %', NEW.id;
        END IF;
    END IF;
    RETURN NEW;
END; $$ LANGUAGE plpgsql;
CREATE TRIGGER trg_breach_sla BEFORE UPDATE ON security_incidents FOR EACH ROW EXECUTE FUNCTION enforce_breach_notification_sla();
```

**Runbook:** `docs/runbooks/security-incident-response.md` (C.10 w tasks.md). **Escalation contact tree:** Security on-call → CTO → Legal counsel → DPO → UODO.

### 8.16. Sub-processors list + international data transfers (per SESJA_08 §B.5)

Full transparent list of third parties processing personal data, with jurisdiction + transfer mechanism.

**Sub-processors (MVP V1.0):**

| Sub-processor | Service | Location | Data category | Transfer mechanism | DPA signed |
|---------------|---------|----------|--------------|--------------------|-----------|
| **Supabase** (Vercel PBC, US parent; data in EU Frankfurt) | Postgres DB + Auth | EU (Frankfurt, eu-central-1) | All PII | EU hosting (no transfer needed) + SCCs for parent | ✅ |
| **AWS** (Amazon Web Services EMEA SARL) | Cloud hosting (S3, Lambda, SQS, KMS) | EU (Frankfurt) | Documents, AI logs, encryption keys | EU hosting + SCCs + DPF certified | ✅ |
| **Vercel** (Vercel Inc., US) | Frontend hosting + CDN | EU edge (fra1) | User session cookies, IP addresses | SCCs + DPF certified | ✅ |
| **Stripe** (Stripe Payments Europe Ltd, Ireland EU + Stripe Inc US) | Payment processing | Ireland EU + US | Payment data, billing info | EU entity for EU users + SCCs for US backup | ✅ |
| **Onfido** (Onfido Ltd, UK) | ID verification | UK | ID documents, biometric data | UK adequacy decision + SCCs | ✅ |
| **Veriff** (Veriff Inc, Estonia/US) | ID verification (fallback) | EU (Estonia) + US | ID documents | EU entity + SCCs for US backup | ✅ |
| **Trulioo** (Canada) | Business verification + Transaction Capacity | Canada | Business registrations, bank statements | Canada adequacy decision | ✅ |
| **OpenAI** (OpenAI LLC, US) | LLM API (GPT-4o, GPT-4o-mini, embeddings) | US | User messages (to Scout/Translator/Scribe/Shadow/Matchmaker), NO training | SCCs + DPF certified + **no data retention clause** (30-day OpenAI retention opt-out negotiated) | ✅ |
| **Anthropic** (Anthropic PBC, US) | Claude API (Elite legal/negotiation fallback) | US | User messages for Elite-only | SCCs + DPF pending | ✅ |
| **Pinecone** (Pinecone Systems Inc, US) | Vector DB | EU (eu-west-1) | Profile embeddings (no raw text) | EU hosting + SCCs | ✅ |
| **Neo4j Aura** (Neo4j Inc, US / EU data centers) | Graph DB | EU (eu-west-1) | Connection graph, trust metadata | EU hosting + SCCs | ✅ |
| **Cloudflare** (Cloudflare Inc, US) | CDN + WAF + DDoS + Bot Mgmt | Global edge | IP addresses, request metadata | SCCs + DPF certified | ✅ |
| **Datadog** (Datadog Inc, US) | Logs, metrics, APM | EU (eu1.datadoghq.com) | Scrubbed PII-free logs | EU hosting + SCCs | ✅ |
| **Sentry** (Functional Software Inc, US) | Error tracking | EU (de.sentry.io) | Scrubbed error stack traces (no PII per Property 26) | EU hosting + SCCs | ✅ |
| **PostHog** (PostHog Inc, US) | Product analytics | EU (eu.posthog.com) | Pseudonymized event streams | EU hosting + SCCs + DPF | ✅ |
| **AWS SES** (Amazon, US) | Transactional email | EU (eu-central-1) | Email addresses, email body | EU hosting + SCCs | ✅ |
| **Resend** (Resend Inc, US — alt) | Transactional email (backup) | US | Email addresses, email body | SCCs + DPF | ✅ (V1.1) |
| **Mapbox** (Mapbox Inc, US) | Maps for location display | Global | IP addresses (geo lookup) | SCCs + DPF | ✅ |

**Transfer mechanisms (per GDPR Chapter V):**

- **Adequacy decisions** (Art. 45): UK (adequacy confirmed 2021), Canada (commercial PIPEDA adequacy), Switzerland, Japan, Israel, etc.
- **Standard Contractual Clauses (SCCs)** (Art. 46): EU Commission 2021/914 modules per processor type. All non-adequacy processors have SCCs signed + supplementary measures (encryption at rest, access logs).
- **EU-US Data Privacy Framework (DPF)** (Art. 45, effective July 2023): US processors certified under DPF (Stripe, AWS, Cloudflare, Datadog Sentry PostHog, Vercel, OpenAI pending full listing confirmation). DPF listing verified at `https://www.dataprivacyframework.gov`.

**User notification of sub-processor changes** (per DPA obligations):

- New sub-processor addition: 30-day advance notice via email + banner. User objection right (if objection, processing dependent on that sub-processor must stop for that user, OR user may terminate with full refund).
- List maintained at `/privacy/sub-processors` (public URL).

**Implementation:** `sub_processors` seed table (MIGRATION 009) pre-populated from this list; admin `/admin/sub-processors` dashboard dla additions/removals with automated 30-day notification trigger.

### 8.17. Terms of Service + Acceptable Use Policy structure (per SESJA_08 §D, §J)

ToS + AUP as **living documents** in `legal_documents` table (§4.2 MIGRATION 009) z versioning + re-consent flow on major version bump.

**ToS table of contents (20 sections, per SESJA_08 §D):**

1. Definitions (Platform, User, Account, Subscription, Deal Room, Chain Flow, Bounty, Trust Score, G-BOSS Fee, Content, Confidential Information)
2. General provisions
3. Account registration & verification (incl. age 18+, one-account rule)
4. Service tiers & subscriptions (references to `subscription_plans`)
5. Payments & billing (Stripe, auto-renewal, price changes 30-day notice, refund policy — references §7.6.7)
6. User obligations & conduct
7. Prohibited content & activities (references AUP §8.17 below)
8. Deal Rooms & transactions (references §7.3)
9. Chain Flow & bounty system (references §7.4, §7.6)
10. Trust Score & reputation (references §7.1)
11. AI features & limitations (references §6.1-§6.16, disclaimers)
12. Intellectual property (references §8.18)
13. Privacy & data protection (references Privacy Policy)
14. Disclaimers & limitations of liability (liability cap: 12-month subscription fees or €10,000, whichever lower, EXCEPT for willful misconduct, data breach indemnity)
15. Indemnification (user indemnifies G-BOSS for user-content IP claims, fraud)
16. Dispute resolution (references §12.0.9 full dispute hierarchy)
17. Term & termination (§7.6.6 cancellation, §8.17.2 AUP enforcement)
18. Modifications to terms (30-day notice for material changes, re-consent required for new versions)
19. General provisions (governing law: Polish law, jurisdiction Warsaw courts, severability, entire agreement)
20. Contact information (support@g-boss.com, privacy@g-boss.com, disputes@g-boss.com, copyright@g-boss.com, G-BOSS sp. z o.o. Warsaw address)

**Full ToS source:** seed `003_legal_documents.sql` stores initial version v1.0 (~15,000 words); drafted by legal counsel pre-launch. Per-clause content summarized in SESJA_08 §D §D.3, §D.5, §D.7, §D.8, §D.14, §D.16 and referenced throughout design.md. **Not duplicated here** (ToS has 30+ specific clauses; source of truth is legal document under version control, not design.md).

**Acceptable Use Policy (AUP, per SESJA_08 §J):**

AUP is **minimal-restriction approach** — only illegal and abuse activities prohibited. Full legal industries allowed (adult entertainment, crypto, gambling, cannabis) subject to licensing.

**Prohibited (3 categories, per SESJA_08 §J):**

1. **Illegal content & activities** (absolute bans):
   - Activities illegal under Polish/EU/user's local law
   - Fraud, scams, phishing, deceptive practices
   - Money laundering, terrorist financing, human trafficking
   - Illegal drug trade, weapons trafficking (illegal contexts)
   - Trade in stolen goods
   - **Child sexual abuse material (CSAM)** — IMMEDIATE BAN, reported to authorities per PL CP Art. 202 + NCMEC (US CyberTipline)
   - Incitement to violence, terrorism, hatred
   - Copyright infringement / IP theft (DMCA procedure §8.18.2)

2. **Platform abuse**:
   - Multiple accounts (duplicate accounts — one per person)
   - Impersonation of other users/businesses
   - Automated access/scraping without permission (ToS §III.5 violation: €10,000 liquidated damages per incident per §6.7)
   - Circumvention of security measures or access controls
   - Spam, unsolicited bulk messaging
   - Trust Score or review manipulation (fake confirmations, mutual-adoration rings per §7.1 anti-gaming)
   - Unauthorized access attempts to other users' accounts
   - Reverse engineering
   - Malware introduction, DDoS attacks

3. **User conduct**:
   - Harassment, bullying, threats
   - Sharing another user's private information without consent (doxxing)
   - Deliberately false profile information
   - Fake identity for verification
   - Interference with others' platform use

**Explicitly allowed (per SESJA_08 §J):**
- Adult entertainment industry (with age verification + jurisdictional compliance)
- Cryptocurrency/blockchain businesses (with required licensing disclosure)
- Gambling operators (licensed jurisdictions only)
- Alcohol, tobacco, firearms (where legal, with permits)
- Cannabis businesses (where legal)
- High-risk financial services (with regulatory compliance declaration)
- Political organizations (with transparency)
- Any other legal business activity

**Regulated industry users must:**
- Declare regulatory status in profile (`users.regulated_industry_flags JSONB`)
- Maintain licenses/permits (G-BOSS may request proof via verification upload)
- Disclose regulatory status in Deal Rooms when relevant
- Indemnify G-BOSS for compliance failures

#### 8.17.1. AUP enforcement ladder (4 levels, per SESJA_08 §J)

| Level | Trigger | Action | Duration | Appeal |
|-------|---------|--------|----------|--------|
| **L1 — Warning** | First minor violation | Email notification + explanation + 7-day cure period | One-time | Not applicable (just warning) |
| **L2 — Temporary restriction** | Repeated L1s within 30 days OR single moderate violation (spam, vote manipulation) | Feature restrictions (no new Deal Rooms, no Cold Deals, no Chain Flows) | 7-30 days | Yes: 10-business-day admin review |
| **L3 — Account suspension** | Serious violation OR repeated L2s | Full account suspension (no login) + Deal Rooms frozen (read-only for counterparty) | 30-90 days or until review | Yes: 10-business-day formal review |
| **L4 — Permanent ban** | Severe violation (fraud, illegal activity, CSAM, terrorism) | Permanent termination; no refund; subscription fees forfeited; reported to authorities if applicable | Permanent | Limited: only for factual errors, 15-business-day window |

**Immediate L4 triggers (no escalation, per SESJA_08 §J):**
- CSAM or child exploitation (automatic + legal reporting)
- Terrorism-related content
- Confirmed fraud/scam operation (Stripe chargebacks + victim reports)
- Identity theft / fake verification (confirmed false documents)
- Severe harassment with evidence

**Schema:** `content_moderation_log` (existing §8.10.2) tracks all enforcement actions; `users.enforcement_level` (new column, enum `none|warned|restricted|suspended|banned`) for fast checks in auth flow + every protected endpoint.

**Appeals process:**
- Submit via `/support/appeal` or `appeals@g-boss.com`.
- Second reviewer (not original decision maker) assesses.
- Written decision within 10 business days (15 for L4).
- Successful appeal: enforcement reversed, Trust Score penalty reversed, data access restored. Unsuccessful: final internal decision; user may escalate to mediation per §12.0.9 user↔G-BOSS disputes.

### 8.18. Intellectual Property policy (per SESJA_08 §K)

**G-BOSS-owned IP:**
- G-BOSS name, logo, trademarks, service marks
- Platform software, APIs, database schemas, algorithms (incl. Trust Score formula, Deep Chain scoring)
- AI models fine-tuned by G-BOSS (if any in V2); system prompts in `packages/ai-prompts/` (per-agent IP)
- Website design, UI/UX components, documentation, help content
- Aggregated anonymized data insights (published reports)

**User license (limited, revocable, non-sublicensable):**
- Access and use platform for business purposes per subscription tier.
- Display G-BOSS badges (Founding Member, Pioneer, Trust Score badge) on external sites per brand guidelines.
- Share Deal Room invitation links with participants.
- API access (Elite tier) under usage limits.

**User restrictions:**
- No copying, modifying, distributing G-BOSS software.
- No trademark use without written permission.
- No derivative works.
- No reverse engineering.
- No reselling/sublicensing platform access.

**User-generated content (UGC) — ownership preserved:**

Users **retain ownership** of: profiles, messages, documents uploaded to Deal Rooms, Chain Flow content, recommendations.

**License granted to G-BOSS (non-exclusive, royalty-free, worldwide, limited to platform operation):**

G-BOSS receives user content license to:
- Host and display content (for visibility to entitled parties per user's settings).
- Process content for AI features if enabled by user (per consent — §6.5 AI Guardian + GDPR).
- Create backups for service continuity (encrypted + anonymized for off-site).
- Share content as directed by user (visibility settings, Deal Room invitations).
- Use anonymized/aggregated data for platform improvement (no user identification).

**License terms:**
- Non-exclusive (user free to use content elsewhere).
- Royalty-free (G-BOSS pays no fee).
- Worldwide (for global platform operation).
- **Terminable**: on content deletion or account deletion, license immediately terminates (except already-propagated backups with 30-day purge schedule).

**Content between users** (Deal Room artifacts):
- Messages/documents shared remain user property.
- NDA terms (§6.14 Scribe analysis, or uploaded custom) govern confidentiality between users.
- G-BOSS NOT responsible for user-to-user IP disputes — §12.0 dispute resolution or external courts.

#### 8.18.1. DMCA / copyright infringement procedure (per SESJA_08 §K)

G-BOSS respects intellectual property rights. DMCA compliance (17 U.S.C. § 512) + EU Copyright Directive 2019/790 transposition.

**To file a copyright notice (`copyright@g-boss.com`):**

Required elements:
1. Identification of copyrighted work (title, description, URL if publicly accessible).
2. Location of infringing material on G-BOSS (specific URL or Deal Room ID).
3. Contact information (name, address, email, phone).
4. Statement of good faith belief that use is not authorized.
5. Statement of accuracy under penalty of perjury.
6. Physical or electronic signature.

**Processing:**
- Notice reviewed within **48 business hours**.
- If valid: allegedly infringing content **hidden** (not deleted — preserved for counter-notice window) + affected user notified.
- Notice + response logged in `dmca_notices` table (new, proposed below).

**Counter-notice** (user whose content was hidden):
- Submit within 14 days of takedown notification.
- Include: identification of removed material, statement under perjury that removal was mistake or misidentification, consent to jurisdiction.
- G-BOSS forwards counter-notice to original complainant.
- Content **restored** after 10-14 business days unless complainant initiates court action.

**Repeat infringer policy (17 U.S.C. § 512(i)):**
- 3+ confirmed copyright notices within 12 months → account suspension.
- 5+ confirmed copyright notices → permanent ban (L4 per §8.17.1).

**New table `dmca_notices`:**

```sql
CREATE TABLE dmca_notices (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    complainant_email TEXT NOT NULL,
    complainant_name  TEXT NOT NULL,
    copyrighted_work  TEXT NOT NULL,
    infringing_url    TEXT NOT NULL,
    target_user_id    UUID REFERENCES users(id),
    target_content_id UUID,             -- deal_room_message_id, document_id, etc.
    received_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    validated_at      TIMESTAMPTZ,
    takedown_at       TIMESTAMPTZ,
    counter_notice_at TIMESTAMPTZ,
    restored_at       TIMESTAMPTZ,
    status            TEXT NOT NULL DEFAULT 'received'
                      CHECK (status IN ('received','validated','taken_down','counter_noticed','restored','dismissed','court_action'))
);
CREATE INDEX idx_dmca_target ON dmca_notices (target_user_id, received_at DESC);
```

### 8.19. Legal entity + jurisdiction details (per SESJA_08 §A)

**Data Controller / Service Provider:**

| Field | Value | Notes |
|-------|-------|-------|
| Legal name | G-BOSS sp. z o.o. | Spółka z ograniczoną odpowiedzialnością (limited liability company) |
| Registered address | [To be registered — placeholder for Warsaw, Poland] | Publicly disclosed in ToS + Privacy Policy |
| KRS | [Number TBD — National Court Register] | Required before paying user onboarding |
| NIP | [Number TBD] | Tax Identification Number (VAT PL) |
| REGON | [Number TBD] | Business registration |
| VAT EU | `PL[NIP]` | EU VAT registration for cross-border services |
| Share capital | Min. 5,000 PLN (requested increase to 50,000 PLN pre-launch for credibility) | |
| CIT rate | 9% (small taxpayer) OR 19% (standard) | Depends on annual revenue <€2M threshold |
| Contact emails | `support@g-boss.com` (general) / `privacy@g-boss.com` (GDPR DSR) / `dpo@g-boss.com` (DPO) / `disputes@g-boss.com` (user↔G-BOSS) / `copyright@g-boss.com` (DMCA) / `security@g-boss.com` (breach reports) / `appeals@g-boss.com` (enforcement appeals) | Each monitored separately + SLA tracked |

**Required Polish registrations (pre-MVP-launch checklist):**

- [ ] KRS (Krajowy Rejestr Sądowy) — company registration
- [ ] NIP (tax identification) — via US-12
- [ ] REGON (statistics) — auto from KRS for most forms
- [ ] VAT EU registration — for cross-border B2B/B2C
- [ ] ZUS (social security, if employees) — when first hire
- [ ] UODO notification of processing — pre-launch compliance check
- [ ] Business bank account (separate from personal)
- [ ] D&O insurance (Directors & Officers — recommended for founding team protection)
- [ ] Cyber liability insurance (recommended before processing EU user data at scale — typical min €1M coverage)

**Jurisdiction & governing law (per ToS §19, SESJA_08 §D, §I):**

- **Governing law:** Polish law (per ToS §19.1). All platform operations, user contracts, billing subject to Polish law.
- **Courts of exclusive jurisdiction:** Warsaw, Poland (per ToS §16.3) — for user↔G-BOSS disputes after mediation failure.
- **Exceptions:**
  - EU consumers (non-B2B users if any in edge cases) may bring claims in courts of their country of residence (mandatory EU consumer protection).
  - Small claims court (Sąd Rejonowy) allowed for disputes within monetary limits.
  - Injunctive relief for IP/confidentiality breach may be sought in any court of competent jurisdiction without first pursuing informal resolution (ToS §16.4).
  - User↔User disputes: governed by parties' agreement (NDA choice of law — often Polish law as platform default, but parties may choose otherwise in custom NDAs per §8.17 ToS §9.4.4).

**Force majeure** (ToS §19.X): neither party liable for delays/failures due to acts of God, war, terrorism, pandemic restrictions, government actions, internet outages, AWS/Stripe/third-party failures >48h. Notice required within 7 days; if force majeure exceeds 60 days, either party may terminate with refund of unused prepaid period.

**Liability caps** (ToS §14):
- G-BOSS aggregate liability capped at: **12 months of subscription fees paid by user OR €10,000**, whichever is lower.
- NO cap for: willful misconduct, gross negligence, fraud, death/personal injury (mandatory EU law), data breach damages (separate coverage via cyber liability insurance).

**Class action waiver** (ToS §16.6, US-style — applicable to extent permitted by Polish law; EU consumer protection may override per country).

**Time limitation on claims** (ToS §16.7): all claims must be brought within **1 year** of the event giving rise to claim, except where mandatory law provides otherwise (e.g., PL 6-year general statute for contracts).

### 8.20. GDPR Compliance Checklist — launch readiness (per SESJA_08 §B)

Before public launch, DPO confirms all items:

- [ ] Privacy Policy published EN + PL (versioned w `legal_documents`, accessible at `/privacy`)
- [ ] Cookie consent banner implemented (4 categories, opt-in for non-necessary, §8.10.1)
- [ ] Consent management system (`user_consents` tracking version + withdrawal)
- [ ] DSR handling process live (§8.13) with 30-day SLA monitoring
- [ ] Data breach notification procedure documented + tested (tabletop exercise, §8.15)
- [ ] Records of Processing Activities (RoPA) document — internal register per Art. 30
- [ ] DPA signed with all sub-processors (§8.16 table)
- [ ] Privacy-by-design embedded in product (default-deny RLS, minimization, purpose limitation)
- [ ] DPIA (Data Protection Impact Assessment) conducted for high-risk processing (AI analysis of documents, Trust Score scoring decisions per Art. 35)
- [ ] DPO appointed (likely required given scale + cross-border + automated decisions — Art. 37.1.b-c)
- [ ] Staff training on data protection + incident response runbook
- [ ] Data retention policy implemented (§8.11.1) + automated sweeper job
- [ ] International transfer safeguards (§8.16 SCCs, DPF certifications, adequacy decisions)
- [ ] Age gate (18+ B2B) enforced at registration (ToS §3.1)
- [ ] UODO notification filed (if required based on processing activities)

### 8.21. Accessibility (WCAG 2.1 AA) + Internationalization (EN + PL)

> **Source:** SESJA_10_A §6.2 (PL + EN MVP) + SESJA_03 UI spec. **Brakowało w Batch 1+2** — dodane w Batch 3 deep review.

**Accessibility standard:** WCAG 2.1 Level AA (EU Directive 2016/2102 compliance mandatory dla business operating in EU). AAA aspirational dla Elite-tier onboarding + Deal Room (critical paths).

**Principles + implementation enforcement:**

| WCAG Principle | MVP implementation |
|---|---|
| **Perceivable** | Semantic HTML (header/nav/main/aside/footer), alt text dla images (avatar = "User X avatar", decorative = `alt=""`), color contrast ≥4.5:1 (WCAG AA normal text), ≥3:1 large text — audit via axe-core CI |
| **Operable** | Keyboard navigation dla wszystkich actions (Tab/Enter/Escape/Arrow keys), focus indicators (Tailwind `focus-visible:ring-2` default), skip-to-content link, no keyboard traps |
| **Understandable** | Form labels explicite (never placeholder-only), error messages z `aria-live="polite"`, language declaration (`<html lang="pl">` albo `"en"`), consistent navigation |
| **Robust** | ARIA landmarks (`role="navigation"`, `role="main"`), ARIA-live regions dla notifications, shadcn/ui components (Radix primitives są WCAG AA-compliant out-of-box), React Hook Form integration z error announcement |

**Testing strategy:**
- **Automated:** `axe-core` w Playwright E2E (każdy critical screen scanned na każdym CI run); `pa11y-ci` w lighthouse-ci (nightly); CI gate: 0 WCAG AA violations na merge do main
- **Manual:** keyboard-only testing każdej journey (§18.11) raz na sprint; screen reader testing (NVDA na Windows, VoiceOver na macOS) pre-launch + quarterly post-launch
- **User testing:** rekrutacja 3-5 users z disabilities pre-launch (via Fable lub PowerMapper); payment €100 per session

**Critical screens — enhanced AAA target:**
- Onboarding wizard (§18.8.2) — high-contrast mode toggle, large-text mode
- Deal Room main view (§18.8.10) — screen-reader friendly message list z chronological order + sender announcement
- Payment flows (Stripe Checkout embed) — Stripe już WCAG AA, ale verify w own testing

**Anti-patterns prohibited:**
- `autoplay` na video/audio (WCAG 1.4.2 fail)
- Color as only information channel (np. red=error → add icon + text)
- `tabindex > 0` (breaks keyboard order)
- Placeholder-only form labels (WCAG 3.3.2 fail)
- Pointer-only interactions bez keyboard equivalent (drag-n-drop w future file upload → must have button fallback)

**Internationalization strategy:**

**MVP: EN + PL.** DE dodane w V1.1 (per scope matrix §2.8), CZ/SK/ES/FR w V2.0 priority by market demand.

| Layer | Tech | MVP coverage |
|---|---|---|
| **Frontend translations** | `next-intl` (App Router compatible; lepszy niż next-i18next dla Next.js 14) | `apps/web/messages/en.json` + `apps/web/messages/pl.json`; ~500 keys na launch, ~1500 za 6 mies |
| **Locale detection** | Middleware order: (1) URL param `?lang=pl`, (2) `user_profiles.preferred_language`, (3) `Accept-Language` header, (4) geo-IP fallback, (5) EN default | `apps/web/src/middleware.ts` |
| **Routing** | `/en/...` i `/pl/...` path-based (SEO-friendly); canonical URL + `hreflang` tags auto-generated | next-intl native |
| **Date/number/currency** | `Intl.DateTimeFormat`, `Intl.NumberFormat({ style: "currency", currency: "EUR" })`; per-locale format (PL: "1 234,56 zł", EN: "€1,234.56") | native browser API |
| **Pluralization** | ICU MessageFormat w next-intl; PL ma 3 formy plural (1 wiadomość / 2-4 wiadomości / 5+ wiadomości) | native ICU |
| **Email templates** | React Email + template per locale (`apps/api/src/emails/verify-email/index.en.tsx` + `index.pl.tsx`); 2 locales × ~15 templates = 30 templates | — |
| **Backend error messages** | Error code + translation key resolved frontend-side (np. `E2001` → `errors.validation.email`); backend returns raw code + context — bez backend i18n library | — |
| **Database content** | `business_categories.name_en` + `name_pl`, `nda_templates.content_en` + `content_pl`, `legal_documents.content` per locale version row | JSONB `translations` gdzie brak dedykowanych kolumn |

**Translation workflow:**
1. Developer adds translation key + EN value w `messages/en.json` (never hardcodes English in JSX)
2. CI check fails PR jeśli `messages/pl.json` missing key (verify via `scripts/verify-translations.sh` — comparing key sets)
3. Weekly: PM exports new/changed keys do Phrase/Lokalise → PL translator (native speaker, contracted) → 48h SLA → import back
4. Emergency string: dev może wpisać PL value bezpośrednio (marked `// TODO: professional review`), flagged w CI report + weekly proofread

**RTL (Right-to-Left) preparation (V2.0+):** Arabic/Hebrew user base nie w MVP scope, ale CSS używa `start`/`end` zamiast `left`/`right` gdzie możliwe (Tailwind `ps-4` zamiast `pl-4`). Full RTL support = V3.0+ (wymaga UI QA przejścia RTL-flipped).

**Source texts governance:**
- **Never hardcode strings w components.** Eslint custom rule `no-literal-jsx-strings` (z allowlist dla aria-label debugging) rejectuje PR z raw English w JSX.
- **Copy style guide:** `apps/web/docs/COPY_STYLE.md` — tone (friendly, professional), voice (second-person "you"/"Ty"), brand voice rules (np. zawsze "connection" nie "contact", "Deal Room" zawsze kapitalizowane).
- **Polish-specific:** use `ty`/`Tobie` (informal) dla messaging, `Państwo` (formal) dla legal/ToS. Reviewed by native PL proofreader quarterly.

### 8.22. Dark Mode + Time Zone Handling (MVP V1.0 UX foundations per ZZ.11 #27, #29)

> **Source:** Requirements PART ZZ.11 #27 (Dark Mode) + #29 (Time Zone Handling) — **MVP V1.0 MUST HAVE**. Brakowało w poprzednich iteracjach — dodane w Batch 5 deep audit.

**Dark Mode:**

Standard SaaS UX expectation 2025+, wpływa na eye strain, battery (OLED), accessibility contrast w ciemnych środowiskach. MVP V1.0 ships with dark mode toggle.

**Implementation (Tailwind CSS + shadcn/ui):**
- System-level: `class="dark"` na `<html>` controls theme via Tailwind `dark:` modifiers (baseline w shadcn/ui)
- Preference order: (1) explicit toggle `/settings/appearance`, (2) `user_profiles.theme_preference = 'light'|'dark'|'system'`, (3) `prefers-color-scheme` CSS media query, (4) default light
- Persistence: toggle pisze do `user_profiles.theme_preference` (server-side) + `localStorage` (instant load przed SSR hydration, zapobiega flash)
- Color tokens: design system defines pairs — `text-primary` (dark text w light / light text w dark), `bg-surface`, `bg-elevated`, `border-subtle` — w `tailwind.config.ts` z `dark:` variants
- **WCAG contrast:** dark mode też musi przejść WCAG 2.1 AA (4.5:1 normal, 3:1 large) — axe-core CI test uruchamiany w obu themes
- SSR: `next-themes` library z `attribute="class"` + `enableSystem`
- Assets: avatars/images without transparency może potrzebować `dark:opacity-90` adjustment; ikony SVG używają `currentColor` żeby dziedziczyć z text-color

**Database schema (extension MIGRATION 002):**

```sql
ALTER TABLE user_profiles
  ADD COLUMN theme_preference TEXT NOT NULL DEFAULT 'system'
    CHECK (theme_preference IN ('light','dark','system'));
```

**Screens implementation scope MVP V1.0:**
- Toggle w `/settings/appearance` (also accessible via user menu dropdown top-right)
- **Wszystkie** screens (onboarding, dashboard, Deal Room, profile, etc.) — brak exclude list
- Trzeci-party embeds (Stripe Checkout): **not dark-mode aware** — MVP explains w FAQ "Payment pages may appear in light theme"

**Time Zone Handling:**

Global B2B platform → users w różnych strefach czasowych współpracują. Single canonical storage (UTC) + per-user display (local timezone) + clear labels.

**Core principles:**

1. **Storage always UTC** — wszystkie `TIMESTAMPTZ` w Postgres, wszystkie API responses ISO 8601 z `Z` suffix lub `+00:00`
2. **Display zawsze w user's timezone** — frontend używa `Intl.DateTimeFormat(locale, { timeZone: user.timezone })` gdzie `user.timezone` z `user_profiles.timezone` (auto-detected via `Intl.DateTimeFormat().resolvedOptions().timeZone` przy onboarding, user-override w settings)
3. **Labels explicite** — zawsze pokazujemy timezone (np. *"Monday 10:00 AM (Europe/Warsaw)"* lub *"at 10:00 AM your time"*) — nigdy nie zakładamy że user wie jaka to strefa
4. **DST handling** — używamy named timezones (`Europe/Warsaw`, nie `UTC+1`) — IANA zone database auto-handles DST transitions
5. **Cross-user scheduling** — przy wysłaniu "Meet at 14:00" między user A (Warsaw) i user B (Tokyo), oba widzą własną conversion + drugie explicite: *"14:00 Europe/Warsaw (22:00 Asia/Tokyo — their local time)"*

**Critical places where timezone matters:**

| Feature | Timezone behavior |
|---------|-------------------|
| **Notifications quiet hours** (§9.7, §18.8.15) | Stored w `notification_preferences.quiet_hours_start_local` + `quiet_hours_tz`; evaluated przy send (jeśli `NOW() AT TIME ZONE tz` w oknie, defer do next day morning) |
| **Chain Flow timeouts** (§7.4) | Internal: UTC timestamps; user-facing: display w user.timezone (*"expires Tuesday 2026-05-05 17:00 Europe/Warsaw"*) |
| **Deal Room messages** | Timestamps w UTC; render relative time ("2 hours ago") + absolute on hover (*"May 5, 2026 3:24 PM Europe/Warsaw"*) |
| **Invoices (§7.6)** | Invoice `issued_at` w UTC; PDF display w user's billing address timezone + VAT/tax date per local law |
| **Subscription billing cycles** (§7.6) | Stripe handles UTC internally; user-facing "Next billing date: May 15, 2026" w user's timezone |
| **Dispute SLA** (§12.0) | Timestamps UTC internally; deadline display w user.timezone + *"X days Y hours remaining"* countdown |
| **Trust Score cooldowns** (§7.1.1) | Rolling windows computed UTC; display "Next confirmation available in 3h 42min" w user's locale format |
| **Log timestamps** (§13.1) | Always UTC (ops convention); Datadog RUM converts w browser |
| **Cron jobs + scheduled events** | Always UTC (SRE convention); `retention-cron` runs "hourly UTC" nie "hourly Warsaw" |
| **User activity indicators** (*"last active 5 min ago"*) | Computed relative, no timezone concern |

**Meeting/calendar integration (V1.1):** Calendar event creation (ICS export, Google Calendar integration) normalizuje do UTC, attachment ICS zawiera `DTSTART;TZID=Europe/Warsaw:` (named TZ); user's calendar app handles display.

**Database schema (already in MIGRATION 001 — §4.2):**

```sql
-- user_profiles.timezone TEXT NOT NULL DEFAULT 'Europe/Warsaw'
-- notification_preferences.quiet_hours_start_local TIME, quiet_hours_end_local TIME, quiet_hours_tz TEXT
```

**Implementation helpers:**
- `packages/shared-utils/src/datetime.ts` exports:
  - `formatLocalTime(utcIso: string, tz: string, locale: string): string`
  - `formatRelativeTime(utcIso: string, tz: string, locale: string): string` ("5 min ago" / "in 2 days")
  - `userTimezone(): string` — detect from browser w client; fallback z user profile w SSR
  - `withTimezoneLabel(formatted: string, tz: string): string` — dodaje *"(Europe/Warsaw)"* suffix
- Backend: NO timezone awareness — always UTC. Frontend does all conversion.

**Edge cases explicite:**
- User w DST transition (Oct last Sunday Europe/Warsaw) pisze message at "2:30 AM" — stored UTC, renders correctly (either repeated hour if falling back, or skipped hour if spring forward)
- International user book's "Monday 9 AM Warsaw" meeting from Tokyo — frontend detects target timezone, confirms both conversions, stores UTC timestamp; both users widzą własne w swoich TZ + drugiej strony w parentheses

---

## 9. Integration Layer

### 9.1. Event-driven architecture

**MVP:** Transactional Outbox w Postgres + Supabase Realtime jako broker.

```
[TX] UPDATE state + INSERT domain_events
       ↓ (commit)
Supabase Realtime (LISTEN/NOTIFY na table replication)
       ↓
[Worker 1 — Neo4j sync]    [Worker 2 — Notifications]    [Worker 3 — Trust Score recalc]
[Worker 4 — Pinecone]      [Worker 5 — External webhooks]  [Worker 6 — Email]
```

**V1.1:** dokładamy AWS EventBridge dla cross-system, retention 90 dni, replay capability.

Zasady:
- **Idempotency** — każdy handler idempotent, klucz = `event_id`.
- **At-least-once delivery** — handlery muszą to obsługiwać.
- **Ordering** — per entity (user_id, deal_room_id) — rozwiązywane przez event versioning + compare-and-swap.
- **Retry z exponential backoff** — 5 prób, potem DLQ (`failed_events` table + PagerDuty alert).

### 9.2. Webhook handling

**Stripe, Onfido, Veriff:**
- HMAC signature verification (dedicated endpoint secret per provider).
- `POST /api/v1/webhooks/stripe` w **przypadku jakiegokolwiek błędu** zwraca 500 → Stripe retry. Jeśli signature invalid → 400 (no retry).
- Idempotency przez Stripe event ID w `stripe_webhook_events` table.
- DLQ: eventy które failują 5x → Sentry alert + manual runbook.

### 9.3. Saga pattern — Deal Room Closure

Multi-step distributed transaction:

```
Step 1: Mark Deal Room CLOSED_WON (txn)                                         [compensate: set back to agreement]
Step 2: Create rating obligations (both parties, 14-day window)                 [compensate: delete obligations]
Step 3: Calculate bounty distribution + G-BOSS fee                              [compensate: recalc]
Step 4: Issue Stripe Invoice for G-BOSS fee (Principals split)                  [compensate: void invoice]
Step 5: WAIT for G-BOSS fee paid webhook                                        [timeout 14d → dispute]
Step 6: Create Stripe Transfers for each intermediary (Connect)                 [compensate: stripe reverse transfer]
Step 7: UPDATE bounty_obligations status=paid                                    [compensate: back to pending]
Step 8: Emit trust.recalc_requested for all parties                             [idempotent — no compensation]
Step 9: Case study opt-in email (marketing, best-effort)                        [idempotent]
Step 10: Archive Deal Room (read-only after 14d rating window close)            [idempotent]
```

Implementation: **Orchestrator-based saga** w NestJS (`DealRoomClosureSaga`), state persisted w `sagas` table, każdy step idempotent, compensations jawnie zdefiniowane. Przy failure: rollback do ostatniego stabilnego state, alert owner PagerDuty.

### 9.4. CQRS dla read-heavy

**Write models (Postgres):** znormalizowane tabele `deal_rooms`, `deal_room_messages` etc.

**Read models (materialized views + Redis):**
- `mv_user_profile_summary` — JSON aggregat dla dashboardu (profile + active subs + trust + deals count).
- `mv_deal_room_list` — per user lista Deal Rooms z metrics (stage, participants_count, last_message_at).
- `mv_trust_score_breakdown` (Redis, TTL 5m) — pełny breakdown do UI.

Refresh materialized views: `REFRESH MATERIALIZED VIEW CONCURRENTLY mv_* ` co 5 min (background). Przy krytycznych zmianach → event-driven refresh tylko dla dotkniętych wierszy (V1.1).

### 9.5. Idempotency keys

```
POST endpoints tworzące zasoby (Deal Room, Chain Flow, payouts):
Header: Idempotency-Key: <uuid>

Server: sprawdza `idempotency_keys` table (user_id, key, request_hash, response_status, response_body, created_at).
- Taki sam key + taki sam hash → zwróć cached response.
- Taki sam key + inny hash → 409 Conflict "Idempotency key reused with different payload".
- Brak key lub nowy key → processuj + zapisz.
TTL 24h.
```

### 9.6. External services — circuit breakers

```typescript
// NestJS: @nestjs/terminus + custom circuit breaker
// Using opossum for OpenAI, Stripe, Onfido
const openaiBreaker = new CircuitBreaker(callOpenAI, {
  timeout: 30_000,
  errorThresholdPercentage: 50,
  resetTimeout: 30_000,
  volumeThreshold: 10,
});
openaiBreaker.fallback(() => ({ cached: true, response: fallbackResponse() }));
```

Health checks na `/health`: DB, Redis, Neo4j, Pinecone, OpenAI, Stripe. Lightweight (2s timeout każdy).

### 9.7. Notifications Catalog (per SESJA_03 §D-E)

`notifications` table (§4.6) + `notification_preferences` (per-user opt-in/out per type) przechowują wszystkie zdarzenia widoczne użytkownikowi. Poniżej **kanoniczny katalog typów** z defaultowymi kanałami.

**Kanały:** `in_app` (bell widget + Realtime), `email` (Resend/SES), `push` (V2 mobile).

| Notification type | Trigger | Default channels | Priority | User-configurable |
|---|---|---|---|---|
| `connection.request_received` | Ktoś wysłał connection request | in_app + email | high | yes |
| `connection.request_accepted` | Twój request zaakceptowany | in_app + email | high | yes |
| `connection.request_declined` | Twój request odrzucony (silent, ostrożnie UX) | in_app only | low | yes |
| `chain_flow.step_received` | Otrzymałeś chain flow step do forward | in_app + email | **critical** (timeout 72h) | no (mandatory) |
| `chain_flow.step_completed` | Cały chain flow zakończony sukcesem | in_app + email | high | yes |
| `chain_flow.bounty_earned` | Otrzymałeś bounty payout | in_app + email | high | yes |
| `chain_flow.timeout_warning` | Pozostało 24h do timeout Twojego step | in_app + email | critical | no |
| `deal_room.invitation` | Zaproszony do Deal Room | in_app + email | high | yes |
| `deal_room.stage_advanced` | Deal Room zmienił stage | in_app | normal | yes |
| `deal_room.message` | Nowa wiadomość w Deal Room | in_app (always), email (configurable batched) | normal | yes |
| `deal_room.document_uploaded` | Nowy dokument w Deal Room | in_app | normal | yes |
| `deal_room.nda_signed` | Counterparty podpisał NDA | in_app + email | high | yes |
| `deal_room.closed_pending_rating` | Deal zamknięty, wymagana ocena | in_app + email | critical (14-day window) | no |
| `deal_room.rating_revealed` | Oceny obu stron ujawnione | in_app + email | high | yes |
| `trust_score.penalty_applied` | Kara nałożona na Twój Trust Score | in_app + email | critical | no (mandatory) |
| `trust_score.recovery_completed` | Recovery target osiągnięty | in_app + email | high | yes |
| `trust_score.badge_unlocked` | Awans w badge (BRONZE→SILVER etc.) | in_app + email | normal | yes |
| `confirmation.received` | Ktoś potwierdził Twoją rolę/skill | in_app + email | normal | yes |
| `recommendation.received` | Ktoś napisał rekomendację | in_app + email | high | yes |
| `subscription.trial_ending_3d` / `_1d` | Trial kończy się | in_app + email | high | no |
| `subscription.payment_succeeded` | Płatność przeszła | in_app (receipt PDF via email) | normal | no |
| `subscription.payment_failed` | Dunning (retry) | in_app + email | critical | no |
| `subscription.founding_slot_secured` | Zarezerwowano slot Pioneer/Founding | in_app + email | high | no |
| `verification.id_approved` / `_rejected` | Wynik ID verification | in_app + email | critical | no |
| `verification.expiring_30d` | Rewaryfikacja za 30 dni | in_app + email | high | no |
| `dispute.filed_against_you` | Ktoś otworzył dispute przeciwko Tobie | in_app + email + SMS (V1.1) | critical | no |
| `dispute.resolved` | Wynik dispute | in_app + email | critical | no |
| `matchmaker.weekly_matches_ready` | Weekly batch gotowy (tier ≥Member) | in_app + email (opt-out per preferences) | low | yes |
| `cold_deal.received` | Otrzymałeś Cold Deal | in_app + email | normal | yes |
| `cold_deal.accepted` | Twój Cold Deal zaakceptowany | in_app + email | high | yes |
| `ai.budget_warning_80pct` / `quota_exceeded` | AI budget alert | in_app | low/critical | yes (warning), no (exceeded) |

**Delivery semantics:**
- **Quiet hours:** user ustawia strefę 22:00-07:00 w `notification_preferences.quiet_hours_tz` — w tym oknie `email` zastąpione `digest` (jedno email rano). `in_app` zawsze live (Realtime).
- **Critical priority** bypass quiet hours (trust score penalty, chain flow timeout warning, dispute).
- **Batching:** `deal_room.message` (normal priority) batchowany per Deal Room max raz / 30 min (email), in_app zawsze live.
- **Dedupe:** w oknie 10 min kolejne instancje tego samego `(user_id, type, entity_id)` mergedtive w jeden `notifications` record (counter +1, UI pokazuje "3 new messages").

**Schema extension (MIGRATION 008 extension) — per-type channel toggles (per SESJA_03 §H):**

```sql
-- notification_preferences rows (per user + type):
ALTER TABLE notification_preferences
  ADD COLUMN channels JSONB NOT NULL DEFAULT '{"email": true, "push": false, "in_app": true}'::jsonb,
  ADD COLUMN quiet_hours_start_local TIME,
  ADD COLUMN quiet_hours_end_local   TIME,
  ADD COLUMN quiet_hours_tz          TEXT NOT NULL DEFAULT 'Europe/Warsaw';

-- Mandatory flag: "can_configure" per notification type z code-side rejestru (źródło: §9.7 User-configurable column).
-- Zapobiega userowi wyłączeniu critical np. dispute, payment_failed, chain_flow.timeout_warning, trust_score.penalty_applied.
```

**Channel matrix UI** (§18.8.15) mapuje checkbox-y na JSONB `channels`. Rows mandatory renderowane z lock icon, PATCH ignoruje próby zmiany (server-side validate via trigger `nop_on_mandatory_channels`).

**Implementacja:** `NotificationsService.emit(userId, type, payload)` → sprawdza preferences → zapisuje row w `notifications` + emituje na odpowiednie kanały async (BullMQ worker per kanał).

---

## 10. Infrastructure & Deployment

### 10.1. Infrastructure as Code (Terraform)

```
infrastructure/terraform/
├── environments/
│   ├── dev/          # main.tf, backend.tf (s3+dynamodb lock), variables.tfvars
│   ├── staging/
│   └── production/
└── modules/
    ├── vercel/         # project, domains, env vars (encrypted)
    ├── supabase/       # organization, project, database, auth config
    ├── neo4j-aura/     # instance, connection string secrets
    ├── pinecone/       # index creation
    ├── aws-lambda/     # AI service (runtime python3.11, memory 1024MB)
    ├── aws-s3/         # document bucket, vault bucket z KMS
    ├── aws-kms/        # CMKs per purpose
    ├── aws-ses/        # domain verification, DKIM
    ├── aws-secrets-manager/  # all secrets here
    ├── cloudflare/     # WAF, rate limits, DNS
    └── monitoring/     # Sentry project, Datadog dashboards
```

### 10.2. GitHub Actions workflows

```yaml
# .github/workflows/ci.yml (skrót)
on: [pull_request]
jobs:
  lint-type-test:
    steps:
      - uses: actions/checkout@v4
      - uses: pnpm/action-setup@v3
      - run: pnpm install --frozen-lockfile
      - run: pnpm turbo run lint type-check test
      - run: pnpm turbo run build
  security:
    steps:
      - uses: github/codeql-action/analyze@v3
      - uses: aquasecurity/trivy-action@v1    # container scan
      - run: pnpm audit --audit-level high

# .github/workflows/deploy-staging.yml
on:
  push: { branches: [main] }
jobs:
  deploy:
    steps:
      - run: pnpm turbo run build
      - uses: vercel/action@v1
        with: { vercel-args: '--prod=false', scope: staging }
      - run: npx supabase db push --db-url ${{ secrets.STAGING_DB_URL }}
      - run: aws lambda update-function-code --function-name ai-service-staging ...
      - run: curl -f https://staging.g-boss.com/health

# .github/workflows/deploy-production.yml
on:
  release: { types: [published] }
jobs:
  deploy:
    environment: production   # wymaga manual approval
    steps: ... (as staging, on prod envs) ...
```

### 10.3. Deployment strategy

- **Frontend (Vercel):** automatyczny rolling deploy na każdym commit do `main` → staging. Production tylko z release tag. Vercel Preview Deployments per PR.
- **Backend (NestJS):** Railway (MVP) → AWS ECS Fargate (V1.1). Strategy: rolling update z 1 extra task, health check gate.
- **AI Service (Lambda):** alias-based deploy (`prod`, `staging`). Canary: 10% ruchu na nową wersję przez 1h, auto-rollback przy errorach.
- **Database migrations:** run w CI **przed** deploy kodu. Jeśli migracja fail → deploy blocked.

### 10.4. Secrets management

- **AWS Secrets Manager** dla production. Struktura: `g-boss/prod/{service}/{secret_name}`.
- NestJS / Lambda pobierają secrets przy starcie (cache 1h, rotate gracefully).
- `.env.local` dla dev (gitignored), `.env.example` commitowany.
- **Rotacja:** automatycznie co 90 dni dla DB passwords, Stripe API keys (manual), JWT signing keys (quarterly, overlap period).

### 10.5. Environment strategy

| Env | Domain | DB | Purpose |
|-----|--------|-----|---------|
| dev | localhost:3000 | local Supabase / Docker | Developer machines |
| staging | staging.g-boss.com | Supabase staging (seeded) | QA, E2E tests, stakeholder demo |
| production | g-boss.com | Supabase prod (PITR, backups) | Real users |

Database refresh staging ← production: weekly, PII scrubbed + anonymized (separate Lambda job).

---

## 11. Innovation Zone Design

> **Status (per PART ZZ.11 #18 reconciliation):** **MVP V1.0 ships Innovation Zone Basic — Pitch Post only**. Reszta typów postów (Job Post, Project Post, Event Post, Question Post) + AI matching + Investor verification + full monetization → V1.1. Sekcja poniżej opisuje **pełny projekt V1.1** oraz **explicit MVP V1.0 subset**.

### 11.0. MVP V1.0 subset — Innovation Zone Basic (per ZZ.11 #18)

**Co ships w MVP V1.0 (minimal viable):**
- ✅ **Pitch Post type only** — 1 typ postu (startup seeking investors): one-liner, full pitch text (<1000 chars), pitch deck upload (PDF max 10MB), funding stage, industry tags
- ✅ **Smart feed basic** — chronological (latest) + filtry basic (industry, stage, geography)
- ✅ **5 Reactions** — 🚀 Like idea, 💡 Interesting, 🤝 Want to connect, 💰 Want to invest, 👁️ Following
- ✅ **Comments** — flat threaded comments (no nesting MVP; nesting V1.1)
- ✅ **Express Interest** — CTA "Send message / Schedule call" → creates connection request + optional intro message
- ✅ **Founder Verification badge** — manual verification przez admin MVP (automated V1.1); user uploads company docs → `founder_verification_status = 'verified'` → badge visible
- ✅ **Free tier + Premium Pitch €99** — 1 free Pitch Post per month per user (Member+ tier), Premium Pitch €99 = featured placement 7 dni + cross-post do Matchmaker (Partner+ tier)
- ✅ **Engagement metrics** — views, reactions count, comments count

**Co deferred do V1.1 (patrz §11.1+ poniżej):**
- ❌ Job Post, Project Post, Event Post, Question Post types (4 additional)
- ❌ AI matching algorithm (content analysis + investor thesis matching)
- ❌ Investor Verification (formal "accredited investor" check with docs)
- ❌ Nested comments, community moderation
- ❌ Pitch Post Visibility Tiers (Basic/Premium/Elite tiered access w V1.1)
- ❌ Innovation Zone Analytics for publishers

**Database schema MVP V1.0 subset (migration 019_innovation_zone_basic.sql):**

```sql
-- Only Pitch Post type w MVP V1.0 (forward-compatible: post_type enum ready for V1.1 types)
CREATE TYPE innovation_post_type AS ENUM (
    'pitch_post',    -- MVP V1.0
    'job_post',      -- V1.1
    'project_post',  -- V1.1
    'event_post',    -- V1.1
    'question_post'  -- V1.1
);

CREATE TABLE innovation_posts (
    id                 UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    author_id          UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    post_type          innovation_post_type NOT NULL DEFAULT 'pitch_post',  -- CHECK enforcement MVP V1.0 only 'pitch_post'
    title              TEXT NOT NULL,
    one_liner          TEXT NOT NULL CHECK (length(one_liner) <= 140),
    full_content       TEXT NOT NULL CHECK (length(full_content) <= 1000),
    pitch_deck_s3_key  TEXT,   -- uploaded file w Supabase Storage (PDF max 10MB)
    funding_stage      TEXT CHECK (funding_stage IN ('pre_seed','seed','series_a','series_b','later','bootstrapped')),
    industry_tags      TEXT[] NOT NULL DEFAULT '{}',
    geography_tags     TEXT[] NOT NULL DEFAULT '{}',
    is_premium         BOOLEAN NOT NULL DEFAULT false,
    premium_paid_until TIMESTAMPTZ,            -- 7d premium window
    published_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    view_count         INT NOT NULL DEFAULT 0,
    reaction_counts    JSONB NOT NULL DEFAULT '{"rocket":0,"idea":0,"connect":0,"invest":0,"follow":0}'::jsonb,
    comment_count      INT NOT NULL DEFAULT 0,
    is_archived        BOOLEAN NOT NULL DEFAULT false,

    -- MVP V1.0 CHECK: only pitch_post allowed until V1.1 feature flag
    CONSTRAINT mvp_v10_only_pitch_post CHECK (post_type = 'pitch_post')
);
CREATE INDEX idx_innovation_posts_feed ON innovation_posts (is_archived, published_at DESC);

CREATE TABLE innovation_post_reactions (
    id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    post_id        UUID NOT NULL REFERENCES innovation_posts(id) ON DELETE CASCADE,
    reactor_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    reaction_type  TEXT NOT NULL CHECK (reaction_type IN ('rocket','idea','connect','invest','follow')),
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (post_id, reactor_id, reaction_type)
);

CREATE TABLE innovation_post_comments (
    id             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    post_id        UUID NOT NULL REFERENCES innovation_posts(id) ON DELETE CASCADE,
    author_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    content        TEXT NOT NULL CHECK (length(content) <= 500),
    parent_id      UUID REFERENCES innovation_post_comments(id),  -- nested V1.1; MVP flat (parent_id = NULL)
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    edited_at      TIMESTAMPTZ,
    deleted_at     TIMESTAMPTZ,

    CONSTRAINT mvp_v10_no_nesting CHECK (parent_id IS NULL)  -- V1.1 removes constraint
);

CREATE TABLE founder_verifications (
    user_id              UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    company_name         TEXT NOT NULL,
    company_registry     TEXT,             -- KRS number / Companies House ID / etc.
    verification_docs    JSONB NOT NULL DEFAULT '[]'::jsonb,  -- array of S3 keys
    status               TEXT NOT NULL DEFAULT 'pending'
                         CHECK (status IN ('pending','verified','rejected')),
    verified_by          UUID REFERENCES users(id),  -- admin who verified
    verified_at          TIMESTAMPTZ,
    rejection_reason     TEXT
);
```

**API endpoints MVP V1.0:**
- `POST /innovation-zone/posts` — create Pitch Post (Member+ tier required; Premium upgrade €99 creates Stripe checkout)
- `GET /innovation-zone/feed?industry=&stage=&geography=&sort=latest|trending&limit=20` — public feed z filtry
- `GET /innovation-zone/posts/:id` — detail view (public if post is not archived)
- `POST /innovation-zone/posts/:id/reactions` — toggle reaction
- `POST /innovation-zone/posts/:id/comments` — create flat comment
- `POST /innovation-zone/posts/:id/express-interest` — CTA that creates connection request with pre-filled context
- `POST /me/founder-verification` — submit founder verification (admin approves manually MVP)
- Admin-only: `POST /admin/founder-verifications/:user_id/approve|reject` — moderation queue

**Trust Score integration:** Premium Pitch Post (€99) = +0.5 pkt Bonus category (one-time, capped yearly). Getting 50+ reactions on Pitch Post = +1 pkt Activity (once per post, anti-gaming — same user cannot reaction multiple times).

**MVP V1.0 constraint enforcement:**
- `post_type` enum allowed only `'pitch_post'` (DB CHECK constraint `mvp_v10_only_pitch_post`)
- `parent_id` must be NULL (DB CHECK `mvp_v10_no_nesting`)
- When V1.1 ships, these constraints are DROPPED in migration 019b (zero data migration required)

**UX:**
- Feed route: `apps/web/src/app/(dashboard)/innovation-zone/page.tsx`
- Create route: `apps/web/src/app/(dashboard)/innovation-zone/create/page.tsx`
- Post detail: `apps/web/src/app/(dashboard)/innovation-zone/[id]/page.tsx`
- Tier gating: feed visible to all tiers; creating post requires Member+ (Trial sees "Upgrade to publish" CTA)

---

### 11.1. Architektura — oddzielna strefa, wspólna platforma (V1.1 scope)

```
/innovation-zone/                          (Next.js app router segment)
  ├── feed/                                (for-you, trending, latest, categories, following)
  ├── pitches/[slug]/                      (single pitch view)
  ├── investors/                           (directory)
  ├── post/new                             (create 1 z 5 typów postów)
  └── my-posts/
```

Backend: nowy moduł `innovation-zone` w NestJS. **Reużywa:** auth, users, trust-score, deal-rooms (Investment Deal Room typ).

### 11.2. 5 typów postów (per REQ Part XX §XX.2)

```sql
CREATE TYPE iz_post_type AS ENUM (
  'pitch','product_launch','innovation_showcase','investor_looking','partnership_interest'
);
CREATE TYPE iz_post_visibility AS ENUM ('public','verified_only','investors_only');
CREATE TYPE iz_stage AS ENUM ('idea','prototype','mvp','beta','live','scaling','pre_seed','seed','series_a','series_b_plus');

CREATE TABLE iz_posts (
  id              UUID PRIMARY KEY DEFAULT uuid_generate_v7(),
  author_id       UUID NOT NULL REFERENCES users(id),
  type            iz_post_type NOT NULL,
  title           TEXT NOT NULL,
  one_liner       TEXT NOT NULL CHECK (length(one_liner) <= 140),
  body            JSONB NOT NULL,   -- strukturyzowany per typ (problem, solution, traction, ...)
  stage           iz_stage,
  categories      TEXT[] NOT NULL DEFAULT '{}',
  location_country CHAR(2),
  looking_for     JSONB,
  visibility      iz_post_visibility NOT NULL DEFAULT 'public',
  deck_document_id UUID REFERENCES deal_room_documents(id),  -- z watermarkiem
  video_url       TEXT,
  status          TEXT NOT NULL DEFAULT 'published'
                  CHECK (status IN ('draft','published','archived','flagged')),
  published_at    TIMESTAMPTZ,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE iz_reactions (
  post_id     UUID NOT NULL REFERENCES iz_posts(id) ON DELETE CASCADE,
  user_id     UUID NOT NULL REFERENCES users(id),
  reaction    TEXT NOT NULL CHECK (reaction IN ('excited','interesting','want_partner','want_invest','watching')),
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (post_id, user_id, reaction)
);

CREATE TABLE iz_interest_signals (
  id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  post_id         UUID NOT NULL REFERENCES iz_posts(id),
  from_user_id    UUID NOT NULL REFERENCES users(id),
  type            TEXT NOT NULL CHECK (type IN ('express_interest','request_deep_dive')),
  message         TEXT,
  deal_room_id    UUID REFERENCES deal_rooms(id),   -- created on deep_dive accept
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 11.3. AI matching algorithm (per REQ Part XX §XX.3.1)

Matching factors (weighted scoring):
```
Match = 0.25 × category_overlap
      + 0.20 × stage_alignment
      + 0.15 × geography_fit
      + 0.15 × check_size_compatibility
      + 0.10 × team_trust_score_normalized
      + 0.10 × traction_score
      + 0.05 × network_overlap
```

Implementation:
- Embedding postu (typ=pitch) + embedding thesis investora → cosine similarity w Pinecone = `semantic_component`.
- Filtry hard (stage, check_size range, geography) w metadata filter Pinecone.
- Kombinowany score = `0.6 × semantic + 0.4 × weighted_factors`.
- Top 20 matched investors → notifikacja + badge `💰 Investor Notified`.

### 11.4. Ranking algorithm (smart feed, per REQ Part XX §XX.3.2)

```python
def rank_post(post: Post, viewer: User) -> float:
    # Personalizacja (For You)
    personal_match = compute_user_post_match(viewer, post)        # 0-1
    # Popularność (Trending, recency-weighted)
    recency_decay = 0.5 ** ((now - post.published_at).hours / 72)  # half-life 72h
    popularity = (reactions_count(post) + 3 * comments_count(post)) * recency_decay
    # Quality signals
    author_trust = user.trust_score / 100
    # Final
    return 0.5 * personal_match + 0.3 * popularity / 100 + 0.2 * author_trust
```

Feed variants: `for_you` (personal_match heavy), `trending` (popularity heavy), `latest` (sort by `published_at`), `following` (tylko followed).

### 11.5. Verification flows

**Founder verification** — extended profile check:
1. User declaruje rolę w firmie (`user_company_roles` entry, `role_title LIKE '%Founder%' OR 'CEO%'`).
2. Weryfikacja: KYB check firmy (Trulioo/Sumsub) + check czy osoba jest w rejestrze zarządu/udziałowców.
3. Alternatywnie: 3+ verified community members potwierdza + upload equity doc (manual review).
4. Badge `🏢 Verified Founder` + company name.

**Investor verification** (Accredited Investor):
- **US:** Regulation D 506(c) — income >$200k / assets >$1M / professional (Series 7/65/82).
- **EU:** MiFID II Professional Client (corporate assets >€500k etc.).
- Self-certification + document upload (tax returns, bank statements, portfolio).
- Manual review przez G-BOSS compliance team (trzy tygodnie SLA).
- Badge `💰 Verified Investor`.

Storage: `investor_verifications` table, attestation documents encrypted + retained 7 lat (AML compliance).

---

## 12. Dispute Resolution & Advanced Features

### 12.0. Dispute Resolution (MVP V1.0 — brakujący moduł)

> **Status:** PART wymagań **Sesja 5 §12** definiuje 3-step dispute flow + panel głosujący, €50 fee, 30-day window. Ten moduł **należy do MVP V1.0** (audit trail dla close-won dealów wymaga ścieżki dispute), nie do V1.1.

#### 12.0.0. Pre-dispute In-Platform Resolution (OPTIONAL, per SESJA_08 §I Type 1 Step 1)

> **Source:** Requirements SESJA_08 §I Type 1 Step 1 — soft "direct negotiation" step zapraszający strony do rozwiązania sporu w Deal Roomie **przed** formalnym dispute filing (Step 1 w §12.0.1+).

**Flow (zero cost, zero fee):**
1. Side A identyfikuje problem w Deal Roomie (post-close issue, rating disagreement, bounty confusion, etc.)
2. Side A klika *"Try to resolve with {counterparty}"* CTA w Deal Room panel (visible for 30 days after closure)
3. System tworzy **special marker message** w Deal Room chat: *"{user_A} requested direct resolution regarding: {issue_type}"* + optional text (max 1000 chars)
4. Counterparty dostaje notification (email + in-app) z 7-day response window
5. Both parties mogą używać normal Deal Room messaging do ustalenia resolution
6. Jeśli rozwiązano: Side A klika *"Resolution achieved"* → marker updated w audit trail
7. Jeśli **brak resolution po 7 dniach** LUB Side A decyduje eskalację: CTA *"File formal dispute (€50)"* → przechodzi do §12.0.1+ (dispute filing)

**Database representation:**

```sql
CREATE TABLE pre_dispute_resolutions (
    id                 UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    deal_room_id       UUID NOT NULL REFERENCES deal_rooms(id),
    initiator_id       UUID NOT NULL REFERENCES users(id),
    counterparty_id    UUID NOT NULL REFERENCES users(id),
    issue_type         TEXT NOT NULL CHECK (issue_type IN (
        'rating_disagreement', 'bounty_confusion', 'payment_issue',
        'quality_issue', 'communication_issue', 'other'
    )),
    initiator_description TEXT CHECK (length(initiator_description) <= 1000),
    initiated_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    response_due_at    TIMESTAMPTZ NOT NULL,                        -- initiated_at + 7 days
    status             TEXT NOT NULL DEFAULT 'pending'
                       CHECK (status IN ('pending','resolved','escalated_to_dispute','expired')),
    resolution_notes   TEXT,
    resolved_at        TIMESTAMPTZ,
    escalated_dispute_id UUID REFERENCES disputes(id)
);
CREATE INDEX idx_predispute_pending ON pre_dispute_resolutions (status, response_due_at)
    WHERE status = 'pending';
```

**Trust Score impact:**
- **Successfully resolved pre-dispute**: +0.5 pkt Activity dla **obu stron** (rewards collaborative problem-solving, anti-gaming: capped 3 pkt/year)
- **Escalated without attempt to resolve** (initiator files formal dispute without waiting 7 days): small penalty -1 pkt dla initiator (soft disincentive — skipping good faith negotiation)
- **Counterparty ignores pre-dispute completely**: -2 pkt Activity dla counterparty (communication/reliability signal); initiator NIE penalizowany

**UX benefits:**
- **Most disputes resolved without formal process** — empirical data from other B2B platforms: 60-70% of initial disputes resolve through direct communication
- **€50 fee avoided** gdy parties settle amicably
- **Deal Room relationship preserved** vs. formal dispute który może permanently damage business relationship

**Limitation:** pre-dispute NIE stops 30-day formal dispute window. Jeśli pre-dispute trwa 7 dni bez rezolucji, initiator ma jeszcze 23 dni na formal filing. Clock nie resetuje się.

**Implementation note:** pre-dispute NIE wymaga nowego Property — Property 30 (Dispute panel independence) nie dotyczy pre-dispute (brak panelu). Jest to UX feature operacyjny, nie business-critical invariant.

#### 12.0.1. Dispute types (5 typów)

```sql
CREATE TYPE dispute_type AS ENUM (
  'rating_dispute',      -- "This rating is unfair/false"
  'payment_dispute',     -- bounty/commission disagreement
  'conduct_dispute',     -- violation of platform rules
  'nda_breach_claim',    -- alleged confidentiality violation
  'fraud_allegation'     -- misrepresentation, scam
);

CREATE TYPE dispute_status AS ENUM (
  'filed','response_pending','mediation','panel_review',
  'resolved','withdrawn','external_arbitration'
);

CREATE TYPE dispute_resolution AS ENUM (
  'upheld_filer',        -- filer won, counterparty penalized
  'upheld_counterparty', -- filer lost, fee forfeited + potential penalty
  'partial',             -- split resolution
  'dismissed_frivolous', -- no merit, filer penalized
  'external'             -- escalated beyond G-BOSS
);
```

#### 12.0.2. State machine

```
      ┌─────────┐
      │  FILED  │ ← user POST /disputes + pay €50 fee (held in escrow)
      └────┬────┘
           │ (within 30 days of event — ratings, bounty, deal close)
           ▼
      ┌──────────────────┐
      │ RESPONSE_PENDING │ ← counterparty notified, 7 days to respond
      └────┬─────────────┘
           │
      ┌────┴─────┐
      │          │
(response)  (no response = default for filer)
      │          │
      ▼          ▼
  ┌──────────────────┐
  │   MEDIATION      │ ← G-BOSS staff mediator, 14 days, proposes resolution
  └────┬─────────────┘
       │
  ┌────┴───┬──────────┐
  │        │          │
(both    (one or   (requests
 accept)  neither)  external)
  │        │          │
  ▼        ▼          ▼
  RESOLVED PANEL_REVIEW  EXTERNAL_ARBITRATION
           │
           ▼ (panel of 3: 1 G-BOSS staff + 2 random Elite Trust 90+ NOT connected to either party)
           RESOLVED (by majority vote, 14 days, panel members paid €25 each)
```

#### 12.0.3. Schema

```sql
-- MIGRATION 011: Disputes
CREATE TABLE disputes (
    id               UUID PRIMARY KEY DEFAULT uuid_generate_v7(),
    filer_id         UUID NOT NULL REFERENCES users(id),
    counterparty_id  UUID NOT NULL REFERENCES users(id),
    type             dispute_type NOT NULL,
    status           dispute_status NOT NULL DEFAULT 'filed',
    -- Linked entity (one of: deal_room, rating, chain_flow, bounty_obligation)
    deal_room_id     UUID REFERENCES deal_rooms(id),
    rating_id        UUID REFERENCES deal_room_ratings(id),
    chain_flow_id    UUID REFERENCES chain_flows(id),
    bounty_id        UUID REFERENCES bounty_obligations(id),
    -- Content
    description      TEXT NOT NULL CHECK (length(description) >= 500),
    desired_outcome  TEXT NOT NULL,
    evidence_urls    TEXT[] NOT NULL DEFAULT '{}',   -- S3 signed URLs do załączonych dowodów
    counterparty_response TEXT,
    counterparty_evidence TEXT[] DEFAULT '{}',
    mediator_id      UUID REFERENCES users(id),     -- G-BOSS staff mediator
    mediator_proposal TEXT,
    -- Resolution
    resolution       dispute_resolution,
    resolution_details JSONB,   -- specific actions: rating_delta, bounty_redistribution, trust_score_penalty, suspension_days
    resolved_at      TIMESTAMPTZ,
    -- Fees
    fee_cents        INT NOT NULL DEFAULT 5000,    -- €50
    fee_refunded     BOOLEAN NOT NULL DEFAULT false,
    fee_stripe_charge_id TEXT,
    -- Timestamps
    filed_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    response_due_at  TIMESTAMPTZ NOT NULL,          -- filed_at + 7d
    mediation_due_at TIMESTAMPTZ,                   -- response + 14d
    CHECK (
        (deal_room_id IS NOT NULL)::int +
        (rating_id IS NOT NULL)::int +
        (chain_flow_id IS NOT NULL)::int +
        (bounty_id IS NOT NULL)::int = 1          -- exactly one linked entity
    )
);
CREATE INDEX idx_disputes_pending ON disputes (status, response_due_at)
    WHERE status IN ('filed','response_pending','mediation','panel_review');

CREATE TABLE dispute_panel_members (
    dispute_id    UUID NOT NULL REFERENCES disputes(id) ON DELETE CASCADE,
    member_id     UUID NOT NULL REFERENCES users(id),
    assigned_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    vote          TEXT CHECK (vote IN ('uphold_filer','uphold_counterparty','partial','abstain')),
    vote_rationale TEXT,
    voted_at      TIMESTAMPTZ,
    compensation_cents INT NOT NULL DEFAULT 2500,    -- €25
    compensation_paid BOOLEAN NOT NULL DEFAULT false,
    PRIMARY KEY (dispute_id, member_id)
);

-- Append-only audit trail (immutable, trigger-enforced jak deal_room_messages)
CREATE TABLE dispute_events (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dispute_id    UUID NOT NULL REFERENCES disputes(id) ON DELETE CASCADE,
    event_type    TEXT NOT NULL,   -- 'filed','responded','mediator_assigned','proposal_sent','accepted','panel_voted','resolved'
    actor_id      UUID REFERENCES users(id),
    payload       JSONB NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TRIGGER no_mod_dispute_events BEFORE UPDATE OR DELETE ON dispute_events
    FOR EACH ROW EXECUTE FUNCTION prevent_deal_room_message_mutation();
```

#### 12.0.4. Impact na Trust Score & Profile

| Wydarzenie | Efekt |
|-----------|-------|
| Dispute filed | Hidden from public profile dopóki resolved |
| `resolution = upheld_filer` | Counterparty: -8 pkt Transakcje (per CP-2.11); badge "Dispute lost — [date]" visible 12mo; fee €50 refunded to filer |
| `resolution = upheld_counterparty` | Filer: -2 pkt Transakcje; fee €50 FORFEITED (przekazane do panel members jeśli panel, else G-BOSS ops) |
| `resolution = partial` | Obie strony: -1 pkt Transakcje; fee split 50/50 |
| `resolution = dismissed_frivolous` | Filer: -3 pkt + warning; 3× frivolous = permanent Dispute Filing Ban; fee FORFEITED |
| Multiple upheld_filer vs same user | After 3: automatic platform review, potential suspension 30-90 days |

Wszystko event-driven przez outbox (`dispute.resolved` event → Trust Score recalc).

#### 12.0.5. API endpoints (5)

```
POST   /api/v1/disputes                    # file (Stripe Checkout dla €50 fee, idempotent)
GET    /api/v1/disputes                    # my disputes (filed + against me)
GET    /api/v1/disputes/:id
POST   /api/v1/disputes/:id/respond        # counterparty response
POST   /api/v1/disputes/:id/accept-proposal # after mediation
```

**Tier gating:** Trial **NIE MOŻE** filować dispute (zgodne z CP-3 Trial restrictions). Minimum Member tier. Counterparty status irrelevant (można filować przeciw Trial jeśli był w Deal Room jako invited).

#### 12.0.6. Panel selection algorithm

```python
def select_panel(dispute: Dispute) -> list[UUID]:
    candidates = db.query("""
        SELECT user_id FROM users u
        JOIN trust_score_components tsc ON tsc.user_id = u.id
        WHERE tsc.total_score >= 90
          AND u.id NOT IN :excluded            -- filer + counterparty
          AND u.id NOT IN (SELECT member_id FROM dispute_panel_members WHERE dispute_id IN :recent_panels)
          AND NOT EXISTS (                     -- not connected to either party
            SELECT 1 FROM connections c
            WHERE (c.requester_id = u.id AND c.addressee_id IN :parties)
               OR (c.addressee_id = u.id AND c.requester_id IN :parties)
          )
          AND u.id NOT IN (                    -- not in same Deal Room with either party
            SELECT user_id FROM deal_room_participants
            WHERE deal_room_id IN (SELECT deal_room_id FROM deal_room_participants
                                    WHERE user_id IN :parties)
          )
          AND u.tier = 'elite'                 -- Elite only
          AND u.is_active
    """, excluded=[dispute.filer_id, dispute.counterparty_id],
         parties=[dispute.filer_id, dispute.counterparty_id])
    # Random sample 2 (+ 1 G-BOSS staff mediator = 3 total panel)
    return random.sample(candidates, k=2) + [get_staff_mediator()]
```

**Invariant (Property 30, patrz §20):** żaden panel member nie jest connected do żadnej ze stron dispute AND nie był w Deal Room z żadną ze stron AND ma Trust Score ≥ 90 AND jest Elite AND is_active.

#### 12.0.7. Integration z saga Deal Room Closure

Dispute może być filowany po `deal_room.closed_won/lost`. Jeśli dispute `filed` przed 14-day rating window → status Deal Room zmienia się na `disputed`, rating reveal PAUSED dopóki dispute resolved. Bounty payouts również PAUSED (bounty_obligations.status='disputed_hold').

Po resolution: bounty_obligations unhold + Deal Room status → `closed_won` (jeśli outcome nie odwrócony) lub `closed_lost`/`closed_cancelled` (jeśli panel odwrócił).

#### 12.0.8. External arbitration

Disputes >€10,000 lub legal issues (fraud, NDA breach z potencjalnymi damages) eskalowane do external arbitration per Polish law (Warsaw courts, zgodne z Sesja 8 §16.3 Legal). G-BOSS przekazuje audit trail (dispute_events), deal room history (immutable), contractual documents. Po resolution external → handler aktualizuje `disputes` manually.

#### 12.0.9. User ↔ G-BOSS disputes

Oddzielny flow dla sporów gdzie G-BOSS jest stroną (billing issues, account suspension, platform decisions) — odróżniony od user-to-user disputes z §12.0.1-8. Source: SESJA_08 §I Type 2.

**4-step flow:**

**Step 1: Customer Support** (SLA 48h business days)
- Entry point: `support@g-boss.com` + form w settings.
- Response guarantee: 48h (business days).
- Většina cases resolved here (~80%).
- Jeśli user zadowolony → close, no further action.

**Step 2: Formal Complaint** (SLA 14 days)
- Endpoint: `POST /legal/complaint` — submitted w formie pisemnej przez UI form (lub email).
- Content required: issue description, desired outcome, evidence (attachments).
- Review by management within 14 days.
- Written response z reasoning, przechowywany w `support_tickets` + `audit_log`.

**Step 3: Mediation** (SLA negotiated, target 30d)
- Mediator: external (Polish Ministry of Justice list; preferowany neutralny mediator z certyfikacją consumer protection).
- Location: Warsaw or online (video conference).
- Costs: **split 50/50** między user a G-BOSS (zgodne z ToS §16.2).
- Mediator's proposal non-binding unless both parties agree.
- Target: 60 days od initiation.

**Step 4: Litigation** (ostateczność)
- Venue: **Courts in Warsaw, Poland** (jurisdiction clause w ToS §16.3).
- Applicable law: Polish law, except mandatory consumer protection laws (EU consumers may use courts in their country of residence — ToS §16.4).
- Exceptions: injunctive relief (IP, confidentiality) dostępne w any court of competent jurisdiction before pursuing informal resolution.

**ToS clauses reference** (embedded w `legal_documents` seeds, §4.8.2):

- **§16.6 Class action waiver:** user zgadza się resolve disputes individually, waives class actions/representative proceedings (to extent permitted by law — some EU consumer protections nadrzędne).
- **§16.7 Time limitation:** claim must be brought within **1 year** of triggering event, except where mandatory law provides otherwise.
- **§16.4 Small claims:** small claims court dostępne dla disputes within monetary limits.
- **§16.5 EU ODR:** EU consumers mają prawo submit complaints przez EU Online Dispute Resolution platform: [https://ec.europa.eu/consumers/odr](https://ec.europa.eu/consumers/odr). G-BOSS ODR contact: `disputes@g-boss.com`.

**Escalation support:** każdy step ma trigger w UI — user może ESKALOWAĆ do next step jeśli SLA expired lub unsatisfied z response. Automatyczna propozycja eskalacji wysyłana po SLA breach (np. day 15 po formal complaint z no response → email "Your complaint is overdue. We apologize. Here's how to escalate to mediation.").

**Distinction from §12.0.1-8:** user↔user disputes używają in-platform dispute resolution z €50 fee + Elite panel + wewnętrzny escalation; user↔G-BOSS disputes używają customer support → formal complaint → mediation → litigation (brak €50 fee, brak Elite panel — G-BOSS nie może być "judged" przez własnych users dla conflict of interest).

#### 12.0.10. Dispute filing triggers — event-to-dispute mapping (per SESJA_05 §C2)

Dispute może być filowany **w ciągu 30 dni** od konkretnego triggerującego zdarzenia. Dispute linkuje do **dokładnie jednego** typu encji (CHECK constraint w §12.0.3). Mapowanie triggerów → dispute_type → required evidence:

| Trigger event (emitted przez outbox) | Allowable `dispute_type` | Required evidence | 30-day window start |
|--------------------------------------|--------------------------|-------------------|---------------------|
| `deal_room_ratings.revealed_at` (pierwsza po reveal) | `rating_dispute` | Min 500 chars description + 1+ evidence doc (screenshot chatu, document demonstrating reliability claim) | `revealed_at` |
| `deal_rooms.status='closed_won'` | `conduct_dispute`, `fraud_allegation`, `nda_breach_claim` | Full description + specific message IDs (`evidence_message_ids[]` per SESJA_05 schema) + supporting docs | `deal_rooms.closed_at` |
| `bounty_obligations.creditor_confirmed=false AND creditor_dispute=true` | `payment_dispute` | Bank statement showing no receipt (or partial) + conversation log | `bounty_obligations.updated_at` when dispute flag set |
| NDA signature + subsequent leak allegation | `nda_breach_claim` | Public evidence of leak (URL, screenshot) + NDA document hash match | Date of discovered leak (subjective, must prove awareness <30d) |
| ANY stage z `deal_rooms.status='disputed'` marker (flow explicit) | Any type above | Per-type requirements + `deal_rooms.status` history | `deal_rooms.status` transition to 'disputed' |

**Multiple disputes per Deal Room**: allowed (np. rating dispute + payment dispute for same deal), each independently tracked. UI grupuje "Active disputes (2)" per Deal Room widok.

**Cannot file after window closes**: `POST /disputes` zwraca `E4041 DISPUTE_WINDOW_EXPIRED`. Exception: `fraud_allegation` z udokumentowanym discovery date — G-BOSS ops review, może accept po 30d (rare).

**Tier gating reiterated**: Trial CANNOT file disputes (CP-3). Member+ may file. Counterparty tier irrelevant.

#### 12.0.11. Dispute fee flow — €50 escrow/refund/forfeit (per SESJA_05 §C2)

**Stripe Checkout flow:**

1. User klika "File Dispute" → idempotency key generated (`dispute_filing:{user_id}:{deal_room_id or rating_id or bounty_id}:{event_timestamp}`).
2. `POST /api/v1/disputes/stripe-checkout` → creates Stripe Checkout Session z `amount=5000` (€50.00), `currency='eur'`, `metadata={dispute_draft_id, filer_id}`.
3. Payment success webhook `payment_intent.succeeded` → INSERT `disputes` row z `fee_stripe_charge_id`, `fee_cents=5000`, `status='filed'`, `response_due_at = now() + interval '7 days'`.
4. Fee **held w Stripe balance** (not refunded yet). Flagged `fee_held=true` w internal accounting (not a separate DB field — sumarizowane na miesięczny raport).

**Resolution → fee outcome:**

| Resolution | Filer (€50) | Counterparty | G-BOSS platform | Panel members (if applicable) |
|-----------|-------------|--------------|-----------------|-------------------------------|
| `upheld_filer` | ✅ REFUNDED w full (Stripe refund, 3-5 days) | — | 0 | €25 each (2 Elite) from G-BOSS ops budget |
| `upheld_counterparty` | ❌ FORFEITED | — | €50 retained (if mediation path) | €25 each from forfeited fee (if panel — €50 covers both panel members minus €0 rounding) |
| `partial` | 50% refund (€25) | — | €25 retained | €25 each from another budget line (if panel) |
| `dismissed_frivolous` | ❌ FORFEITED + warning | — | €50 retained + trigger `fraud_patterns_check` jeśli 3rd offense | — |
| `external` | Fee status depends on external resolution | — | Refunded if ruled for filer, forfeited if against | — |
| `withdrawn` (filer withdraws before counterparty response) | ✅ 80% refund (€40) — 20% admin fee per ToS §16.1 | — | €10 retained (admin overhead) | — |

**Stripe operations**:
- Refund: `stripe.refunds.create({charge: fee_stripe_charge_id, amount: refund_amount_cents, reason: 'duplicate'})` (using `duplicate` category dla accounting purposes; actual reason w metadata).
- Panel member payouts: `stripe.transfers.create` to `users.stripe_connect_account_id` z `€25` each. Pre-condition: panel member has verified Stripe Connect Express account (onboarding prompt before panel selection eligibility).

**Dispute Filing Ban** (per §12.0.4 existing): 3 frivolous dismissals → permanent ban on future dispute filing (account-level flag `users.dispute_filing_ban BOOLEAN`). Can still be counterparty on others' disputes.

**Accounting audit trail**: `dispute_fee_ledger` view aggregates per-month: fees collected, refunds issued, forfeits retained, panel payouts. Monthly reconciliation job compares Stripe balance moves z DB records.

#### 12.0.12. Panel selection — edge cases (extends §12.0.6)

Panel selection algorithm (`select_panel`) handles edge cases gdy candidate pool niewystarczający. Invariant (Property 30): żaden panel member nie może być connected do żadnej ze stron, Elite only, Trust 90+, nie w Deal Room z żadną ze stron.

**Edge case handling** (kolejność fallback):

1. **Candidates <2**: relaxe filter `NOT IN same Deal Room` → check tylko `NOT connected` + Trust 90+. Logguj `panel_selection_degraded=true` na dispute.
2. **Still <2 after relax 1**: lower Trust threshold do 85. Logguj `panel_selection_threshold_lowered=true`.
3. **Still <2 after relax 2**: extend pool do VIP tier (nie tylko Elite). Logguj `panel_selection_tier_extended=true`.
4. **Still <2**: G-BOSS ops notified (PagerDuty P2), manual panel selection by ops team z override audit. `dispute.panel_selection_manual=true`.
5. **Panel member declines** (within 48h of assignment): replaced automatically from same pool (restart algorithm excluding prev decliner + already-assigned).
6. **Panel member becomes connected** po przypisaniu (rare race condition — user accepts connection request post-assignment): member removed, replaced. Votes before removal void, recount.
7. **Panel vote timeout**: 14 dni limit (per `mediation_due_at`). Jeśli <3 votes submitted → default to mediator (G-BOSS staff) tiebreaker vote. Dispute resolution counted z available votes (min 2).
8. **Abstain handling**: `vote='abstain'` NIE liczy się do majority. 3 abstaintions → dispute dismissed jako "insufficient review" z fee refund split.

**Panel member compensation processing** (per §12.0.5 + SESJA_05):

- Compensation €25 per member paid AFTER resolution (regardless of their vote).
- Pre-condition: Stripe Connect account verified + KYC complete (standard Stripe Connect Express requirements).
- Payment within 14 days of `resolved_at`.
- 1099-equivalent reporting for panel members crossing €600/year threshold (Irish tax info required for Polish-incorporated G-BOSS).

---

### 12.5.A. Multi-Party permissions matrix (per SESJA_05 §F — V1.1 prep, MVP uses 2-party defaults)

MVP V1.0 uses 2-party Deal Rooms (creator + 1 counterparty, no multi-party). V1.1 introduces role-based multi-party z tym matrix (design teraz żeby migration 007 był forward-compatible).

Permissions matrix — Action × Role (per SESJA_05 §F complete spec):

| Action | Creator | Principal | Team Member | Introducer | Observer |
|--------|---------|-----------|-------------|------------|----------|
| View chat | ✅ | ✅ | ✅ | 🔒¹ | ✅ |
| Send messages | ✅ | ✅ | ✅ | 🔒¹ | ❌ |
| Upload documents | ✅ | ✅ | ✅ | ❌ | ❌ |
| View documents | ✅ | ✅ | ✅² | 🔒¹ | 🔒³ |
| Download documents | ✅ | ✅ | 🔒⁴ | ❌ | ❌ |
| Sign NDA | ✅ | ✅ | ❌ | ❌ | ❌ |
| Create proposal | ✅ | ✅ | ❌ | ❌ | ❌ |
| Accept/reject proposal | ✅ | ✅ | ❌ | ❌ | ❌ |
| Change stage (propose) | ✅ | ✅ | ❌ | ❌ | ❌ |
| Vote on decisions | ✅ | ✅ | ❌ | ❌ | ❌ |
| Close deal | ✅ | ✅ | ❌ | ❌ | ❌ |
| Rate participants (post-close) | ✅ | ✅ | ❌ | 🔒¹ | ❌ |
| Add team member | ✅⁵ | ✅⁵ | ❌ | ❌ | ❌ |
| Invite introducer/observer | ✅ | ✅ | ❌ | ❌ | ❌ |
| Remove participant | ✅ | ❌ (unless unanimous vote per §12.5) | ❌ | ❌ | ❌ |
| Transfer host/creator role | ✅ | ❌ | ❌ | ❌ | ❌ |
| View payment proofs | ✅ | ✅ | ❌ | ❌ | ❌ |
| View bounty distribution | ✅ | ✅ | ❌ | 🔒⁶ | ❌ |

**Legend:**
- ¹ **Requires ALL Principals' consent** (deal_room_decisions vote z type='grant_introducer_access'). Default: only metadata. Patrz §18.8.10 + ADR-024.
- ² Team Member sees only documents visible to their parent Principal (via `belongs_to_principal_id` + `deal_room_participant_roles`).
- ³ Observer sees only documents their parent Principal explicitly shared (ACL subset).
- ⁴ Team Member download: per-document toggle by uploading Principal (`allow_download` w document ACL).
- ⁵ Team Members can be added ONLY to own "side" (Creator's team or specific Principal's team via `belongs_to_principal_id`).
- ⁶ Introducer sees own bounty row only — NOT full distribution.

**Emergency exit**: Any Principal can LEAVE w każdym stage unilaterally (per SESJA_05 §F "EXCEPTION"). Leaves logged w `deal_room_participant_roles.left_at` + `left_reason`, rating impact applied (per §7.3 stage exit).

### 12.5.B. Multi-Party consensus rules (per SESJA_05 §F "Multi-Party Decision Making")

Każda akcja wymagająca decyzji zespołowych przechodzi przez voting mechanism (`deal_room_decisions` table — MVP 007 migration z `action_data JSONB` + `approval_threshold` + `votes JSONB`).

**Rules per action type:**

| Action | Required consent | Enum `approval_threshold` | Voting window default |
|--------|------------------|---------------------------|-----------------------|
| Stage change | ALL Principals | `unanimous` | 72h (configurable by Host) |
| NDA activation | ALL Principals sign | `unanimous` (via signatures, nie vote) | 14 dni (stage max duration) |
| Close deal WON/LOST | ALL Principals | `unanimous` | Unlimited (but blocking) |
| Close deal CANCELLED | ANY Principal can initiate, MAJORITY must confirm | `simple_majority` (>50%) | 72h |
| Add new Principal | ALL existing Principals | `unanimous` | 72h |
| Remove Principal | UNANIMOUS minus removed | `unanimous_minus_subject` | 72h |
| Upgrade Introducer access (chat/docs) | ALL Principals | `unanimous` | 72h |
| Change Deal Room settings (retention, voting_rule) | Host only | N/A | N/A |
| Weighted voting (V1.1 premium option) | Per `voting_rule='weighted_equity'` | Custom (requires `voting_weight` column) | 72h |

**Voting mechanism details:**

1. **Proposer** submits action via `POST /deal-rooms/:id/decisions` → INSERT `deal_room_decisions` row z `status='pending'`, `required_voters = [all Principals except proposer]`, `expires_at = now() + interval '72h'`.
2. **Notification** all required_voters: in-app + email + push. UI shows "Pending decision: [title]" banner.
3. **Vote**: `POST /deal-rooms/:id/decisions/:decision_id/vote` z `{vote: 'approve' | 'reject' | 'abstain', comment?: string}`.
4. **Evaluation** (triggered on each vote or at expiry):
   - `unanimous`: ALL required_voters must `approve`. ANY `reject` → status='rejected'. ALL `approve` → status='approved'. Any unresponsive at expiry → status='expired' (treated as reject).
   - `simple_majority`: >50% `approve` → status='approved'. At expiry: unvoted count as abstain (don't count to numerator or denominator). Min 50%+1 of voters who cast vote (approve OR reject).
   - `unanimous_minus_subject`: excludes the user being acted upon (np. removed Principal).
5. **Result applied**: gdy `status='approved'`, background job applies `action_data` (e.g., stage change, permission grant) w transakcji, sets `result_applied=true`.
6. **Voting rule setting**: `deal_rooms.voting_rule ENUM('simple_majority', 'super_majority', 'unanimous') DEFAULT 'simple_majority'` (per §12.5 existing design) influences per-decision `approval_threshold` mapping.

**Voting weights** (V1.1, per SESJA_05 §F "weighted voting" mention):
- `deal_room_votes.voting_weight NUMERIC(4,2) DEFAULT 1.0` (already in design §12.5 for V1.1).
- Use case: equity-based M&A where 60% buyer + 40% seller split decisions by share.
- MVP: weight = 1.0 for all Principals (simple majority by count).

**Silent majority default behavior**: no vote w 72h = implicit "abstain" for `simple_majority` (doesn't count); = "reject" for `unanimous` (blocks action — per SESJA_05 §F "No response = Abstain" BUT "ALL must approve → Action proceeds" → interpret as rejection for unanimous).

---



### 12.1. Advanced Features (odłożone do V1.1 / V2.0)

> Wszystkie feature'y poniżej są **poza MVP V1.0**. Dokumentujemy design teraz żeby MVP został zaprojektowany pod nie rozszerzalnie.

### 12.2. RFQ System (PROP-21, V1.1)

Request for Quote — structured procurement flow:
```sql
CREATE TABLE rfq_requests (
  id, requester_id, title, spec JSONB, deadline, budget_range, visibility,
  allowed_bidder_tier, status ('open','awarded','closed'), created_at
);
CREATE TABLE rfq_bids (
  id, rfq_id, bidder_id, price_cents, terms JSONB, deal_room_id, status, submitted_at
);
```
Matching: AI Scout rozszerzony o RFQ queries. Bidder musi mieć min tier (od Partner). Award → create Deal Room stage='agreement' automatycznie.

### 12.3. Surplus Capacity (PROP-20, V1.1)

Publikacja "mamy wolne moce produkcyjne / inventory / workforce":
```sql
CREATE TABLE surplus_listings (
  id, owner_id, category, description, quantity, unit, location,
  available_from, available_until, pricing JSONB, status, created_at
);
```
Matching: semantic search + AI Scout "find surplus matching my need".

### 12.4. Supplier Scorecard (PROP-22, V1.1)

Agreggated per-supplier metrics: on-time delivery rate, quality score, communication rating, dispute count. Materialized view refreshowany codziennie z `deal_room_ratings` + `disputes` + deal outcomes.

### 12.5. Multi-Party Deal Rooms (V1.1 → War Rooms V2.0)

**V1.1:** Rozszerzenie 2-party Deal Rooms (MVP V1.0) o multi-party support — do 10 principals. Voting rules configurable per Deal Room: `simple_majority` (default, >50% approve), `super_majority` (≥2/3), `unanimous` (all principals must approve). Roles już są zdefiniowane w §4.2 (`creator`, `principal`, `team_member`, `introducer`, `observer`), V1.1 dodaje:

```sql
ALTER TABLE deal_rooms ADD COLUMN
    voting_rule TEXT NOT NULL DEFAULT 'simple_majority'
    CHECK (voting_rule IN ('simple_majority','super_majority','unanimous'));

ALTER TABLE deal_room_votes ADD COLUMN
    voting_weight NUMERIC(4,2) NOT NULL DEFAULT 1.0;  -- dla weighted voting (equity %)
```

Use cases V1.1: **M&A negotiations** (buyer + seller + investors + lawyers + advisors), **investor syndicates** (lead + follow-on investors), **multi-vendor contracts** (prime + 2-3 subcontractors).

Pełne wymagania i szczegóły ról/permissions/consensus rules — per SESJA_05 §F (lines 1939-2114), który definiuje m.in.:
- Permissions matrix: Creator/Principal/Team/Introducer/Observer × 14 actions
- Consensus rules: stage change (ALL), NDA activation (ALL signatures), close deal won/lost (ALL), close cancelled (ANY initiate, MAJORITY confirm), add new Principal (ALL existing), remove Principal (UNANIMOUS minus removed)
- Voting mechanism: proposer → all Principals notified → Approve/Reject/Abstain → 72h timeout (configurable) → result evaluated per voting_rule
- Emergency exit: Any Principal może LEAVE at any time (history pokazuje departure, affects rating)

Do transferu podczas V1.1 design spec przed implementacją (Week 3-4 po MVP launch).

**V2.0 "War Rooms":** dalsze rozszerzenie o 10-50 uczestników z subsidiary roles (lawyers, advisors, bankers), granularne ACL per dokument (np. financial statements widoczne tylko dla buyer+lawyer+banker), parallel negotiation tracks (price, terms, warranties), integration z DataRoom standards.

Design: rozszerzenie `deal_rooms` o `deal_room_sub_rooms` (threads) + `deal_room_document_acl` per (doc, role, user).

### 12.6. ESG Tracking / Green Deals (PROP-30, V2.0)

ESG scoring per deal:
```sql
CREATE TABLE esg_profiles (user_id, co2_offset_tons, certifications TEXT[], scope_1_2_3 JSONB);
CREATE TABLE deal_esg_metadata (deal_room_id, sustainability_score, compliance_tags);
```
Filter w search "show only ESG-verified partners". Integration z CDP, SBTi APIs (external).

---

## 13. Observability & Reliability

### 13.1. Logging strategy (structured JSON)

**Format logów:**
```json
{
  "timestamp": "2026-04-26T12:34:56.789Z",
  "level": "info",
  "service": "api",
  "module": "deal-rooms",
  "correlation_id": "uuid",
  "trace_id": "uuid",
  "span_id": "uuid",
  "user_id": "uuid-or-null",
  "session_id": "uuid-or-null",
  "event": "deal_room.stage_changed",
  "deal_room_id": "uuid",
  "from_stage": "discovery",
  "to_stage": "proposal",
  "duration_ms": 45,
  "message": "Deal Room advanced to proposal stage"
}
```

Zasady:
- **PII scrubbing** w warstwie logger (email, phone, NIP maskowane `jan.***@***.com`).
- **Correlation ID** przekazywany przez headery (`X-Correlation-Id`) — łączy request przez wszystkie serwisy.
- **Levels:** `debug` (dev-only), `info` (default), `warn`, `error`, `fatal` (triggers PagerDuty).
- Logs → Datadog (NestJS + Python), retention 30 dni MVP, 90 dni V1.1.

### 13.2. Metrics (Datadog)

Kluczowe metryki:

```
# Business metrics
business.users.registered          (counter)
business.users.verified            (counter, tags: tier)
business.subscriptions.active      (gauge, tags: tier)
business.deal_rooms.created        (counter, tags: source)
business.deal_rooms.closed_won     (counter, tags: tier)
business.bounty.paid_cents         (counter, tags: currency)
business.chain_flow.completion_rate (gauge)

# Technical metrics
http.requests                       (counter, tags: method, route, status, tier)
http.request.duration_ms            (histogram, tags: route)
db.query.duration_ms                (histogram, tags: query_name)
db.pool.active_connections          (gauge)
neo4j.path_finding.duration_ms      (histogram)
redis.cache.hit_rate                (gauge, tags: key_namespace)
ai.cost.daily_cents                 (counter, tags: agent, model)
ai.latency_ms                       (histogram, tags: agent, model)
ai.cache.hit_rate                   (gauge)
stripe.webhook.latency_ms           (histogram, tags: event_type)
```

### 13.3. Tracing (OpenTelemetry)

- NestJS: `@opentelemetry/sdk-node` + Datadog exporter.
- Python: `opentelemetry-api` + `ddtrace`.
- Frontend: Vercel Web Vitals + Sentry Performance.
- **Sampling:** 100% dla errors, 10% dla OK requests (MVP), tune w produkcji.

Krytyczne spans:
- HTTP request (root span).
- DB queries.
- Neo4j queries.
- Redis ops.
- OpenAI/Anthropic calls (z tokenami + kosztem jako attributes).
- External webhooks (Stripe, Onfido).

### 13.4. Error tracking (Sentry)

- Sentry dla frontend (Next.js SDK) + backend (NestJS + Lambda).
- Release tracking — każdy deploy tag = release.
- Source maps uploadowane przy build.
- Alertowanie: first-seen errors, regression (error reopened), spike detection.
- PII scrubbing w `beforeSend` hook.

### 13.5. SLO definitions (per REQ Sesja 10 §2 Quality)

| SLI | SLO | Error budget (monthly) |
|-----|-----|-----|
| API availability | 99.9% | 43 min downtime |
| API latency p95 | <500ms | 5% requests can exceed |
| Page load (LCP) | <1s | 10% requests can exceed |
| DB query p95 | <100ms | 5% |
| Deep Chain pathfinding p95 | <300ms | 5% |
| AI Scout response p95 | <3s | 10% |
| Critical endpoints availability (auth, deal-rooms) | 99.95% | 22 min |
| Webhook processing success | 99.5% | 3.6h |

**Alerting:**
- P0 (Immediate / PagerDuty): platform down, payment fail, suspected data breach.
- P1 (15 min): error rate >5%, AI budget exceeded, Stripe webhook failures.
- P2 (1h): slow queries, cache miss rate high, single feature degraded.
- P3 (next day): trend anomalies.

### 13.6. Disaster Recovery

**RPO/RTO targets:**
- RPO (max data loss): 5 min (Postgres PITR).
- RTO (max downtime): 2h.

**Backups:**
- Postgres: PITR automatyczny (Supabase), daily snapshots retained 30 dni.
- Neo4j: daily backup to S3, retained 7 dni.
- S3 documents: cross-region replication (V1.1).
- Backup restore tested **kwartalnie** (runbook + drill).

**Failover strategy:**
- Frontend: Vercel multi-region edge — automatic.
- DB: manual failover do read replica w innym regionie (V1.1 — MVP ma single region).
- AI Service: Claude fallback przy OpenAI outage (circuit breaker).

**RTO/RPO per system (MVP V1.0 targets):**

| System | RTO (Recovery Time) | RPO (Max Data Loss) | Strategia |
|--------|--------------------|--------------------|-----------|
| Postgres (Supabase) | 1h | 5 min | Supabase PITR (continuous WAL shipping) + daily S3 snapshot |
| Neo4j (Aura) | 4h | 1h | Aura daily backup + event replay z `domain_events` outbox (graf rebuildowalny) |
| Pinecone | 8h | N/A (derived) | Rebuild z Postgres — `user_profiles` + embedding worker; Pinecone nie jest source of truth |
| Redis (cache) | 15 min | N/A (derived) | Cold start akceptowalny — cache się odbuduje z Postgres (trust score recalc, Deep Chain etc.) |
| S3 documents (Deal Room) | 1h | 15 min | S3 versioning enabled; cross-region replication → V1.1 |
| Supabase Storage (avatars) | 2h | 1h | Daily snapshot; non-critical (rebuildowalny przy potrzebie) |
| Stripe events | 0h | 0 (Stripe retency 30d) | Stripe jest source of truth dla payment events; webhook replay na żądanie |

**Krytyczny inwariant DR:** Postgres + `domain_events` outbox table = **complete state** systemu. Każda inna baza (Neo4j, Pinecone, Redis) jest projekcją i może być odtworzona. Ta decyzja architektoniczna (ADR-006 Transactional Outbox) jest podstawą RPO/RTO.

### 13.7. Status page

`status.g-boss.com` (statuspage.io lub self-hosted `httpstatus`), komponenty: API, Web, Auth, Payments, AI, Database. Automatyczne incidenty z Datadog monitors.

### 13.8. Operational practice — error budget, runbooks, PII protection

**Error budget policy** (Google SRE style):

| Budget consumed (monthly) | Status | Consequence |
|---------------------------|--------|-------------|
| 0-50% | 🟢 GREEN | Normal feature development |
| 50-75% | 🟡 YELLOW | Product owner informed; prioritize reliability work; decrease experimental feature rollout rate 50% |
| 75-100% | 🟠 ORANGE | Code freeze for non-critical features; focus wyłącznie na reliability |
| >100% (SLO violation) | 🔴 RED | **Deploy freeze** dla 7 dni (lub do closure of postmortem action items); RCA mandatory; all new features blocked |

Tracked per SLO (patrz §13.5 — 8 SLIs). Dashboard: `g-boss.datadoghq.com/error-budgets`. Weekly review w SRE sync.

**Runbooks directory:**
```
docs/runbooks/
├── neo4j-down.md                     # fallback: degrade to 1st-degree
├── stripe-webhook-backlog.md         # when webhook queue grows
├── ai-service-cold-start-spike.md    # enable provisioned concurrency
├── trust-score-stuck.md              # stuck worker, manual recalc trigger
├── redis-eviction.md                 # when cache hit rate drops
├── rls-policy-breach-suspected.md    # security incident response
├── deal-room-saga-stuck.md           # sagas stuck in compensating state
├── onfido-webhook-down.md            # switch to polling fallback
├── dispute-resolution-sla-breach.md  # manual escalation
├── gdpr-erasure-stuck.md             # manual completion of erasure cascade
└── incident-sev1-template.md         # generic severity-1 playbook
```

Każdy runbook: trigger conditions (Datadog alert link), diagnosis steps (queries + dashboards), mitigation steps (ordered, idempotent), verification, postmortem template. Owned przez SRE rotation.

**PII leakage prevention w logach:**

PII scrubber (Datadog log processor + backup w aplikacji):
- Regex patterns: email (`\b[\w.+-]+@[\w-]+\.[\w.]+\b`), PESEL (`\b\d{11}\b`), NIP (`\b\d{3}-?\d{3}-?\d{2}-?\d{2}\b`), IBAN (`\b[A-Z]{2}\d{2}[A-Z0-9]{1,30}\b`), IP addresses (`\b\d{1,3}(\.\d{1,3}){3}\b` → masked to `/24`), phone (`\+?\d{9,15}`), credit card (`\b(?:\d[ -]*?){13,19}\b`).
- Field denylist: `password`, `token`, `refresh_token`, `api_key`, `stripe_secret`, `verification_result`.
- Replaced with: `[REDACTED:email]`, `[REDACTED:pesel]` etc. (type preserved for debugging).

**Property 26 (patrz §20):** *For any* log entry emitted przez API, payload nie zawiera żadnej z wartości z PII patterns (email, PESEL, NIP, IBAN, phone, credit card). Test: generator syntetycznych payloadów z Hypothesis + inspection logger output.

**Security incident response:**
- SEV-0 (suspected data breach, active attack): PagerDuty CEO + DPO + CISO + legal; status page update; notify affected users within 72h (GDPR).
- SEV-1 (payment failure, core feature down): PagerDuty on-call; status page; user notifications.
- SEV-2 (degraded): on-call investigates; no user notification unless prolonged.
- SEV-3 (cosmetic): ticket next business day.

Post-incident review (PIR): max 48h po incident; blameless; action items tracked w linear/github issues with owner + deadline; reviewed weekly dopóki closed.

### 13.9. Content moderation & Trust & Safety ops (MVP baseline)

MVP jest B2B paid-only (minimum tier Member €29/mo, ID-verified Onfido/Veriff) — model eliminuje boty i większość spamu przez koszt + weryfikację. Niemniej user-generated content (messaging, Deal Room chat, Innovation Zone posts V1.1) wymaga baseline moderation:

**MVP V1.0 (manual + triggered):**
- Endpoint `POST /api/v1/users/:id/report` — użytkownik zgłasza abuse (harassment, fraud, spam, NDA breach, inne)
- Reports trafiają do `moderation_queue` table → review przez DPO/support w ciągu 48h (SLA)
- Automatic flags: Property 26 PII scrubber + basic profanity filter (English + Polish wordlists) na messagach — flag, **nie** blokuje automatycznie; manual review
- Ban/suspend actions dostępne admin-only (NestJS `admin` module — MVP minimalny: suspend user, revoke sessions per §5.2.1)

**V1.1 (scale):**
- LLM-based abuse classifier (OpenAI moderation API + custom prompt dla B2B kontekstu) — automatic scoring, low confidence → queue, high confidence → auto-suspend + review
- Innovation Zone posts przechodzą przez classifier przed publikacją (prevent spam pitches)
- Community reporting z tiers weighting (VIP/Elite reports mają wyższą wagę)

**V2.0:**
- Behavioral anomaly detection (PART VV multi-account + abuse patterns)
- Content moderation AI trained na platform-specific data
- Trust & Safety team (dedicated role, 1-2 FTE)

**Inwariant:** w MVP nie ma pełnej automation, ale są mechanizmy detection + response (report → queue → review 48h SLA → action). Acceptable risk dla 500 paying users.

### 13.10. Performance Budget + consolidated SLO table (per SESJA_10_A §6.2)

> **Source:** SESJA_10_A §6.2 Performance Requirements + sesja 09 SLA discussion. **Konsolidacja rozproszonych SLA** z §13.5 + per-feature budgets w jednej tabeli-kontrakcie.

**Performance philosophy:** budget-first — każdy feature ma alokowany budżet latency + error rate. Przekroczenie budget = automatic deploy block + investigation.

**Frontend performance budget (Core Web Vitals + custom):**

| Metric | Target (p75 field) | Max (p99) | Monitoring |
|---|---|---|---|
| **LCP** (Largest Contentful Paint) | ≤2.5s | ≤4s | Vercel Analytics + PostHog |
| **FID / INP** (Interaction to Next Paint) | ≤200ms | ≤500ms | Vercel Analytics |
| **CLS** (Cumulative Layout Shift) | ≤0.1 | ≤0.25 | Vercel Analytics |
| **TTFB** (Time to First Byte) | ≤600ms | ≤1s | Datadog RUM |
| **Page load (initial, dashboard)** | ≤3s na 4G | ≤5s | custom timing API |
| **Page navigation (SPA route change)** | ≤500ms | ≤1s | Next.js router events |
| **JS bundle size** (initial `/dashboard`) | ≤200 KB gzipped | ≤350 KB | next-bundle-analyzer CI check |
| **Image optimization** | WebP/AVIF, lazy-load below fold | — | Next Image automatic |

**Backend performance budget (SLI → SLO):**

| Endpoint category | Latency target (p95) | Max (p99) | Error rate target | Concurrent capacity |
|---|---|---|---|---|
| **Auth** (login/register/refresh) | ≤500ms | ≤1s | ≤0.5% | 1000 req/s burst |
| **Profile CRUD** | ≤300ms | ≤600ms | ≤1% | 500 req/s |
| **Search (keyword)** | ≤500ms | ≤1s | ≤1% | 200 req/s |
| **Search (semantic via Pinecone)** | ≤2s | ≤3s | ≤2% (fallback to keyword) | 50 req/s |
| **AI Scout full flow** | ≤5s (SSE first byte <1s) | ≤10s | ≤3% (degrade to cache) | 20 req/s |
| **AI Scribe summary** | ≤60s async | ≤120s | ≤5% | 10 req/s (queued) |
| **Deal Room message send** | ≤200ms | ≤500ms | ≤0.5% | 500 req/s |
| **Deep Chain pathfinding** | ≤2s (cached 5min) | ≤4s | ≤2% | 50 req/s |
| **Trust Score read** | ≤100ms (cached 5min) | ≤300ms | ≤0.5% | 1000 req/s |
| **Stripe checkout create** | ≤1s | ≤3s | ≤1% | 20 req/s |

**Platform-wide targets (SESJA_10_A §6.2):**

| Dimension | MVP target | V1.1 stretch |
|---|---|---|
| **Concurrent active users** | 1 000 | 10 000 |
| **API throughput** | 1 000 req/min sustained | 10 000 req/min |
| **Database connections** | 100 pooled (PgBouncer) | 500 |
| **Availability (overall)** | 99.5% / mo = ~3.6h downtime | 99.9% / mo = ~43min |
| **Availability (critical paths: auth, payments)** | 99.9% | 99.95% |
| **RTO** (Recovery Time Objective) | ≤4h | ≤30min |
| **RPO** (Recovery Point Objective) | ≤1h | ≤5min |

**Budget enforcement:**

1. **CI bundle size check** — PR fails jeśli any route's initial JS > budget × 1.1 (10% tolerancja). Source: Vercel analytics historical data.
2. **Performance regression gate** — nightly Playwright + Lighthouse CI na staging: p95 latency > budget × 1.2 → Slack alert + block next deploy.
3. **Load test gate (pre-launch + monthly)** — k6 scenario simulating 1000 concurrent users, 10min duration → pass = all endpoints meet p95 targets + error rate ≤ SLO. Failing = investigation before prod push.
4. **Error budget consumption** (patrz §13.8) — SLO violation → automatic deploy freeze dla 7 dni.

**Performance troubleshooting runbook (per critical bottleneck):**

| Bottleneck | Likely cause | Mitigation |
|---|---|---|
| AI Scout p95 > 5s | OpenAI rate limit OR embedding cache miss storm | Enable `ai:degradation:scout=true` flag → return cached stale results + warning banner |
| Neo4j shortestPath > 4s | Graph too dense (>10M edges) OR missing index | Enable Deep Chain "warm graph" daily materialization; add `CREATE INDEX FOR (u:User) ON (u.trust_score)` if missing |
| Deal Room message p95 > 500ms | Chat room >1000 messages → cursor-based pagination broken | Verify `deal_room_messages` index `(deal_room_id, created_at DESC)`; limit initial load to 50 msgs; virtualize list |
| Trust Score stale >5min | Redis cache down OR BullMQ worker backlog | Fallback to compute on read (slow ~100ms); auto-heal when worker catches up |
| Database connections exhausted | N+1 queries OR long-running transactions | Datadog APM trace → identify offending endpoint; add connection pool alert at 80% |

---

## 14. Data Pipeline (V1.1+)

> **MVP V1.0 NIE zawiera warehouse**. Analityka MVP = ad-hoc queries na Postgres + PostHog dla product analytics. Poniżej design na V1.1.

### 14.1. CDC flow (Supabase → Analytics)

```
Postgres (source of truth)
   ↓ Supabase Realtime / Debezium
Event Stream (AWS Kinesis / Supabase Realtime)
   ↓
   ├─ Real-time processing (Lambda) → notifications, AI triggers
   ├─ Operational reads (Redis cache, MV)
   └─ Analytics warehouse (ClickHouse on Aiven)
```

### 14.2. Analytics warehouse — rekomendacja ClickHouse

**Dlaczego ClickHouse (nie BigQuery ani Snowflake):**
- EU data residency (Aiven Helsinki/Frankfurt).
- Tańszy dla MVP volumes (~€100/mo vs ~€500/mo na Snowflake minimum).
- Kolumnowy, <100ms per query na aggregacjach na milionach wierszy.

**Schema:**
```
fact_deals (grain: per deal)
  deal_room_id, closed_at, value_cents, currency, source, winner_user_id,
  loser_user_id, stage_path, duration_days, rating_avg, ...
fact_connections (grain: per connection)
  a_user_id, b_user_id, created_at, strength, ...
fact_chain_flows (grain: per chain flow)
  initiator_id, target_id, status, depth, bounty_cents, ...
fact_ai_usage (grain: per AI call)
  user_id, agent, model, tokens_in, tokens_out, cost_cents, cached, ...
dim_users, dim_companies, dim_industries
```

### 14.3. ML Feature Store (V2)

Feast na DynamoDB — features dla ML models (trust predictor, match scorer, churn predictor). Train/serve parity, online + offline stores.

---

## 15. Multi-Region Strategy (V1.1+)

**MVP V1.0:** single region — `eu-central-1` (Frankfurt). Vercel edge globalnie dla frontend.

**V1.1:** edge w Dublinie (ireland) dla frontend + replica Postgres read-only (Supabase read replica) w Irlandii.

**V2.0:** Multi-region write (Aurora Global DB lub migracja na CockroachDB). US region `us-east-1` i APAC `ap-southeast-1`. Data residency enforcement per user profile `country_code`.

**Data residency compliance:**
- EU users → dane fizycznie w EU (RODO compliance).
- US users → US (po uruchomieniu).
- China / Russia → nieobsługiwane MVP/V2 (regulatory complexity).

---

## 16. Implementation Phases

### 16.1. MVP V1.0 — 20 tygodni (20 Sprintów 1-tygodniowych), per REQ Sesja 10 §11

| Phase | Weeks | Focus | Exit criteria |
|-------|-------|-------|---------------|
| **Phase 1: FOUNDATION** | 1-4 | Monorepo, infra, auth, subscriptions, profiles | User can register, verify email, login, setup profile, choose tier (trial), payment flow working on Stripe test mode |
| **Phase 2: NETWORK** | 5-8 | Connections, search, Trust Score, Deep Chain | User can connect, search users, Trust Score displayed, Deep Chain path finder works up to tier limit |
| **Phase 3: DEAL ROOMS** | 9-12 | Deal Rooms core, messaging, documents, NDA, ratings, **Dispute Resolution module (§12.0)** | Deal Room lifecycle closes end-to-end (create → stages → close → rating simultaneous reveal); dispute flow works (file → respond → mediate → resolve) |
| **Phase 4: CHAIN FLOW & AI** | 13-16 | Chain Flow full, bounty, AI Scout, AI Scribe, Cold Deal | Chain Flow completes with bounty distribution via Stripe Connect; AI Scout returns ranked results; AI Scribe summarizes Deal Room chat |
| **Phase 5: POLISH & LAUNCH** | 17-20 | Notifications, performance, security review, soft launch Poland | E2E tests green, 70%+ coverage, security audit passed, production deployed, 100 initial users invited |

**Timeline note:** requirements wspominają zarówno 12-tygodniowy sprint plan (Sesja 10 §11) jak i 20-tygodniowy MVP (Sesja 10 §3). Reconciliation z PART ZZ: **20 tygodni to pełen MVP**, 12 tygodni to core engineering work, ostatnie 8 tygodni = testowanie, QA, bugfixing, security review, soft launch.

### 16.2. V1.1 — 3-4 miesiące po MVP

- Onfido/Veriff integration (replaces manual verification).
- Elite Vault (E2EE).
- Innovation Zone (PART XX).
- AI Translator full + Shadow full + Matchmaker weekly digest.
- Storage upgrades + Retention extensions.
- German + French UI.
- Advanced AI Fine-Tuning (po zebraniu dealów).
- Chaos Engineering (monthly drills).
- Multi-region edge (Dublin).

### 16.3. V2.0 — 6-12 miesięcy po MVP

- Multi-region full (US, APAC).
- Enterprise SSO (Okta, Auth0).
- AI Negotiator (Elite), AI Oracle.
- React Native mobile apps.
- Push notifications.
- RFQ System, Surplus Capacity, Supplier Scorecard.
- Full Open Banking (Tier 4 financial verification).
- Feast Feature Store.
- Service Mesh (Istio).

### 16.4. V3.0 — Vision 12-24 miesiące

- G-BOSS OS (API platform, marketplace, academy, events).
- White-label solution dla enterprise.
- War Rooms (M&A mode).
- ESG / Green Deals tracking.
- Blockchain integration (smart contracts dla escrow — under research).
- Federated Identity (Verifiable Credentials).

### 16.5. Launch strategy — vertical-first GTM (per SESJA_01 §B Verticals)

Platforma projektowana jest jako **horizontal B2B**, ale cold-start problem (network effects wymagają masy krytycznej) diktuje **vertical-first launch**. Technicznie oznacza to:

**Wybór 3 startowych verticals** (source SESJA_01 §B):

| # | Vertical | Rationale | Początkowy target | Deep Chain leverage |
|---|----------|-----------|-------------------|---------------------|
| 1 | **Tech / IT Services** | Founder domain knowledge, high-margin B2B, early adopters tech, duża gęstość w PL/DACH | 300-500 CEO/CTO/founderów SaaS + IT services | Bardzo wysoka (relacje networkingowe naturalne) |
| 2 | **Manufacturing / Industrial** | Długie relacje, słaba digitalizacja, CEE to mocarstwo (PL, CZ, DE), ticket size €100k-€5M | Zarządy PCB/electronics, automotive Tier 2/3, machinery | Wysoka (Chain Flow dla export deals) |
| 3 | **Professional Services (Legal, Consulting, Finance)** | Relacje = wszystko, premium pricing tolerated, dense referral networks | Partnerzy w law/consulting firms ≤50 pracowników | Bardzo wysoka (introductions jako core mechanic) |

**Techniczne implikacje vertical focus:**

1. **`business_categories` seed (§4.8)** — 200+ kategorii, ale w MVP priorytyzujemy pełną taksonomię tylko dla 3 wybranych verticals (deeper 3-level hierarchy). Inne branże dostają level 1 + 2 na start.

2. **Matchmaker weights per vertical** — `matchmaker_preferences.match_categories` JSONB pozwala tunować wagi (score = 0.4 × category_match + 0.3 × trust + 0.2 × activity + 0.1 × tenure) per vertical. Manufacturing: wyższa waga `category_match` (precyzja specjalizacji). Tech: wyższa waga `activity` (szybkie decyzje). Professional services: wyższa waga `trust` (reputation-driven).

3. **Founding Members seeding strategy** — 1000 Pioneer slots alokowane: 400 Tech, 300 Manufacturing, 300 Professional Services. Manual outreach przed publicznym launch (6-8 tygodni pre-launch ręcznych zaproszeń przez założycieli).

4. **Content/UX localization** — dashboard onboarding sub-flow per vertical (różne przykłady "What are you looking for?" per industry; różne case studies / testimoniale). Implementacja: `apps/web/src/app/(auth)/onboarding/[vertical]/page.tsx` (route-based).

5. **Trust Score kalibracja per vertical** — `transactions_deal_value` buckets (§7.1.2) mają sens tylko gdy znamy typowy deal size w branży. MVP start z default buckets; V1.1 wprowadzi **per-vertical buckets** po zebraniu 1000+ zamkniętych dealów.

**Geographic expansion ("Fortress Europe" sequence, source SESJA_01 §A):**

```
Phase 1 (MVP launch — month 1-6): Poland (home market)
Phase 2 (month 4-9):               + Germany (DACH, największa EU gospodarka)
Phase 3 (month 7-12):              + UK (post-Brexit hub, English-speaking)
Phase 4 (V1.1, month 9-18):        + CEE (Czech, Slovakia, Romania)
Phase 5 (V2, month 18+):           + USA (po udowodnieniu modelu w EU)
                                   + UAE/Singapore (business hubs)
```

Techniczne prereqs dla geographic expansion: (a) region routing w `apps/web/src/middleware.ts` dla lokalizacji, (b) country-specific legal documents (`legal_documents.country_code` scoping), (c) country-specific business registries (§6.7.1 Shadow external sources), (d) currency pricing matrix już gotowa (§4.2 `subscription_plans`).

---

## 17. Key Design Decisions & Tradeoffs (ADR summary)

| # | Decision | Alternative considered | Rationale |
|---|----------|------------------------|-----------|
| ADR-001 | Modular monolith (NestJS) | Microservices from day 1 | MVP team 2-4 osoby; operacyjny overhead microservices zbyt duży; granice modułów DDD-ready do rozbicia |
| ADR-002 | Supabase (Postgres + Auth + Realtime) | Custom stack (PG + keycloak + rabbitmq) | Szybciej do MVP, managed services, RLS native, realtime built-in; vendor lock-in akceptowalny |
| ADR-003 | Separate Python AI Service (Lambda) | AI w NestJS (Node SDK) | LangChain/LangGraph dojrzalsze w Py; izolacja kosztów; niezależny deploy cycle |
| ADR-004 | Neo4j dla grafu | Postgres with `ltree` / graph extension | Deep Chain do 5 poziomów wymaga wydajnego pathfinding; Cypher prostszy niż rekurencyjne CTE; skalowalność |
| ADR-005 | Pinecone dla vectors | pgvector | Skalowalność per-tenant, managed, filter metadata natywne; na V2 możemy migrować do pgvector dla cost optim |
| ADR-006 | Transactional Outbox pattern | Dual-write (DB + broker) | Gwarantuje exactly-once business semantics; unika lost-updates |
| ADR-007 | RLS na wszystkich tabelach | Middleware-only authorization | Defense-in-depth; błąd kodu w middleware nie powoduje data leak |
| ADR-008 | JWT 15min access + 7d refresh z rotation | Long-lived sessions | Standard OWASP; rotation wykrywa token theft |
| ADR-009 | Argon2id dla haseł | bcrypt | Nowszy, odporny na GPU/ASIC, OWASP recommended 2024 |
| ADR-010 | Simultaneous rating reveal (14-day window) | Immediate per-party reveal | Zapobiega retaliation; pattern z Airbnb/Uber |
| ADR-011 | Immutable history (trigger-enforced) | Soft-delete flags | Deal Room audit trail = foundation dla dispute resolution; nie można "zgubić" wiadomości |
| ADR-012 | AI Guardian (safety middleware) | Trust OpenAI native | Prompt injection + PII scrub + hallucination check; explicit audit trail per REQ Part Y.5 |
| ADR-013 | Semantic caching dla AI | No cache | Target 40% hit rate → cost optim; acceptable freshness dla non-real-time use cases |
| ADR-014 | Event-driven Neo4j sync (eventually consistent) | Synchronous write to both | Szybsze write latency; akceptowalne opóźnienie 5-30s dla grafu |
| ADR-015 | Turborepo + pnpm | Nx, Yarn workspaces | Lżejszy niż Nx, lepszy caching niż Lerna, Vercel remote cache |
| ADR-016 | PostgreSQL FTS dla search na MVP | Elasticsearch od razu | FTS wystarczy do ~100k users; ES dodaje operational complexity nie warty MVP |
| ADR-017 | People-First w grafie (Node = User) | Nodes: User + Company | **Inwariant architektoniczny** CP-1; firmy jako property user-a |
| ADR-018 | Server Actions + TanStack Query | Redux + REST | Mniejszy boilerplate, Next.js 14 App Router native; SSR data fetching |
| ADR-019 | Soft launch tylko Polska + email verification (MVP) | Global launch + full KYC od dzień 1 | Redukuje scope; manual verification przez support acceptable dla pierwszych 500 users |
| ADR-020 | Bounty = fixed amount MVP, percent V2 | Percent bounty natychmiast | Prostszy UX, prostsza walidacja, percent wymaga Stripe Connect pro; OK dla MVP |
| ADR-021 | Stripe Connect **Express** (Stripe-hosted onboarding) | Custom (full control, ale PSP-like compliance) / Standard (user owns Stripe relationship, trudniejszy UX) | Najniższy compliance burden dla MVP; Stripe robi KYC globalnie; platform akceptuje że user widzi Stripe brand przy onboarding — acceptable trade-off |
| ADR-022 | Innovation Zone jako Next.js App Router segment (`/innovation-zone/*`) | Osobna app (`innovate.g-boss.com`) | Shared auth, shared types, shared deployment; bundle size mitigated przez dynamic imports + route-level code splitting; przeniesiemy do osobnej app w V2 gdy bundle zaczyna boleć |
| ADR-023 | Field-level encryption (pgcrypto + envelope) dla PII wysokiej wrażliwości | Trust w disk-level encryption only / full-database encryption (Transparent Column Encryption) | Defense-in-depth; chroni przed SQL injection exfiltration; minimalne performance overhead (~0.5ms/row); search możliwe przez blind index |

---

## 18. Sequence Diagrams (krytyczne flow)

### 18.1. User Registration + ID Verification

```
User          Next.js         NestJS API       Supabase Auth    Onfido        Email (Resend)
 │               │                 │                 │              │               │
 ├──POST /register                 │                 │              │               │
 │   {email,pw,invitation}         │                 │              │               │
 │               ├──createUser ────────────────────► │              │               │
 │               │ ◄────────── user_id ──────────────┤              │               │
 │               ├──INSERT users + profile ──► NestJS               │               │
 │               │                 ├──INSERT user_profiles (trial)  │               │
 │               │                 ├──INSERT user_subscriptions (tier='trial')      │
 │               │                 ├──emit 'user.registered' → outbox               │
 │               │                 ├──sendVerificationEmail ────────────────────────►
 │ ◄── 201 {verification_required}                                                  │
 │                                                                                  │
 ├──click link in email                                                              │
 ├──GET /verify?token=…                                                              │
 │               ├──POST /auth/verify-email                                          │
 │               │                 ├──validate token, UPDATE users.email_verified_at │
 │               │                 ├──emit 'user.email_verified'                    │
 │ ◄── redirect /onboarding/verify                                                  │
 │                                                                                  │
 ├──start ID verification                                                            │
 │               ├──POST /verification/session                                       │
 │               │                 ├──createOnfidoSession ────────────────────────►  │
 │               │                 │ ◄── sdk_token, workflow_id ────────────────────┤
 │ ◄── sdk_token                                                                    │
 ├── Onfido SDK capture (ID + liveness) ─────────────────────────────────────────────┤
 │                                                                                   │
 │                                           Onfido ──webhook──► NestJS              │
 │                                                         ├──POST /webhooks/onfido  │
 │                                                         ├──HMAC verify            │
 │                                                         ├──UPDATE verification_records
 │                                                         ├──UPDATE users.verified_at │
 │                                                         ├──emit 'user.verified'   │
 │                                                         ├──trust_score recalc     │
 │                                                         └──notification push      │
 │ ◄── realtime notification "ID verified ✓ +5 trust points"                         │
```

### 18.2. Deal Room Creation (Direct, from Chain Flow)

```
Initiator    API            DB(Postgres)        Realtime         Target
   │          │                  │                  │               │
   ├─POST /deal-rooms {from_chain_flow_id, participants}            │
   │          ├─validate tier + tier-of-target                      │
   │          ├─BEGIN TX                                             │
   │          │  INSERT deal_rooms (stage='intro', source='chain_flow')
   │          │  INSERT deal_room_participants (creator, principal-target)
   │          │  INSERT domain_events 'deal_room.created'           │
   │          ├─COMMIT                                               │
   │          └─return 201                                           │
   │                                                                 │
   │          Realtime NOTIFY 'deal_room.created' ────────────────►  │
   │                                                          Target sees notification
   │                                                                 │
   │                                          ├─POST /deal-rooms/:id/participants/me/accept
   │                                          ├─INSERT vote, join   │
   │                                          └─emit 'participant.joined'
   │  ◄── realtime "Klaus joined" ───────────────────────────────────┤
```

### 18.3. Chain Flow end-to-end

```
Initiator            API            Neo4j            Intermediary A    Intermediary B   Target
   │                  │                │                   │                  │             │
   ├─GET /connections/path/:target_id                                                        │
   │                  ├─cypher shortestPath ──►                                              │
   │                  │ ◄─ paths + scoring ────                                              │
   │  ◄── 3 paths (recommended/shortest/strongest)                                           │
   │                                                                                         │
   ├─POST /chain-flows {target, path_id, bounty, trigger}                                   │
   │                  ├─INSERT chain_flows (status='initiated')                             │
   │                  ├─INSERT chain_flow_steps[1] (actor=A, status='pending', expires+48h) │
   │                  ├─emit 'chain_flow.step_ready'                                        │
   │                  │       Realtime NOTIFY ────────────────►                              │
   │                                               ├─ chain flow request received           │
   │                                               ├─POST /chain-flows/:id/steps/1/forward  │
   │                                               │   {next_id=B, endorsement='recommend'}  │
   │                  ├─validate A connects to B                                             │
   │                  ├─UPDATE step[1] forwarded                                             │
   │                  ├─INSERT step[2] (actor=B, status='pending')                           │
   │                  ├─emit 'chain_flow.step_ready'                                         │
   │                  │       Realtime ────────────────────────────►                         │
   │                                                                ├─POST forward to target │
   │                  ├─INSERT step[3] (actor=target, status='pending')                      │
   │                  │       Realtime ─────────────────────────────────────────────────►    │
   │                                                                                   ├─view chain + endorsements
   │                                                                                   ├─POST /chain-flows/:id/accept
   │                  ├─UPDATE chain_flows status='completed'                                │
   │                  ├─INSERT bounty_obligations (A, B; target NOT included — CP-5)        │
   │                  ├─emit 'chain_flow.completed'                                          │
   │  ◄── success + bounty pending                                                           │
   │                                               ◄── bounty earned notification           │
```

### 18.4. Trust Score Recalculation

```
Event source             Outbox worker          Trust Score Worker       Postgres           Redis
     │                        │                        │                     │                 │
 (confirmation.given)        │                        │                     │                 │
     ├─event INSERT domain_events                                            │                 │
     │                        ├─poll unpublished                             │                 │
     │                        │─publish to Supabase Realtime                 │                 │
     │                        │                        ◄── subscription notifies Trust Worker  │
     │                        │                        ├─debounce 30s (coalesce events)       │
     │                        │                        ├─load current components (Postgres)   │
     │                        │                        ├─recalc affected categories only      │
     │                        │                        ├─BEGIN TX                             │
     │                        │                        │  UPDATE trust_score_components       │
     │                        │                        │  INSERT trust_score_history          │
     │                        │                        │  INSERT domain_events 'trust.score_changed'
     │                        │                        ├─COMMIT                               │
     │                        │                        ├─DEL cache key ──────────────────────►│
     │                        │                        └─Realtime push to user               │
```

### 18.5. Subscription & Payment Flow

Flow pokrywa 5 scenariuszy: (1) Trial→Paid upgrade, (2) Renewal, (3) Payment failure, (4) Downgrade, (5) Cancellation. Source: SESJA_09 §2.4.

```
User      Next.js         NestJS API          DB                Stripe            Email
 │          │                 │                 │                  │                 │
 │══════════ SCENARIO 1: Trial → Paid Upgrade ════════════════════════════════════════════
 │          │                 │                 │                  │                 │
 ├─click "Upgrade"                                                                    │
 │          ├─GET /subscriptions/plans                                                 │
 │          │                 ├─get founding status + user tier                        │
 │          │                 ├─return plans with discounts (Founding 50% + annual 15%)│
 │  ◄── pricing page (€79 Partner annual → €402.90 after Founding Pioneer)            │
 │                                                                                    │
 ├─select "Partner annual"                                                             │
 │          ├─POST /subscriptions/checkout {tier,period,currency}                      │
 │          │                 ├─calculate final price w transaction                    │
 │          │                 ├─create Stripe Checkout Session ──────►                 │
 │          │                 │  (customer, subscription mode, line_items, discounts)  │
 │          │                 │ ◄── checkout_url ────────────────────                  │
 │  ◄── redirect to Stripe Checkout                                                    │
 ├─complete payment ────────────────────────────────────────────────►                  │
 │                                                                                    │
 │                            Stripe webhook: `checkout.session.completed` ──►         │
 │          │                 ├─HMAC verify                                            │
 │          │                 ├─idempotency check (event_id unique)                    │
 │          │                 ├─UPDATE user_subscriptions tier='partner' status='active'│
 │          │                 ├─INSERT payment_transactions                            │
 │          │                 ├─UPDATE trust_score (subscription bonus)                │
 │          │                 ├─INSERT notification                                    │
 │          │                 └─send confirmation email ───────────────────────────►   │
 │  ◄── redirect /success                                                              │
 │                                                                                    │
 │══════════ SCENARIO 2: Renewal ══════════════════════════════════════════════════════
 │                            Stripe: `invoice.paid` ──►                               │
 │          │                 ├─UPDATE current_period_end                              │
 │          │                 ├─check Founding discount end → activate Loyalty 20%    │
 │          │                 ├─update Stripe subscription (apply loyalty coupon) ──►  │
 │          │                 └─email confirmation ───────────────────────────────►   │
 │                                                                                    │
 │══════════ SCENARIO 3: Payment Failure ═════════════════════════════════════════════
 │                            Stripe: `invoice.payment_failed` ──►                     │
 │          │                 ├─UPDATE status='past_due'                               │
 │          │                 └─send payment-failed email ────────────────────────►    │
 │  ◄── email "Update payment method"                                                  │
 ├─click "Update Payment"                                                               │
 │          ├─POST /subscriptions/portal                                                │
 │          │                 ├─create Stripe Customer Portal session ──►              │
 │          │                 │ ◄── portal_url ─────────────────────                   │
 │          ├─redirect Stripe Portal                                                    │
 ├─update payment method ───────────────────────────────────────────►                   │
 │                            Stripe: `invoice.paid` (retry succeeded) ──►             │
 │          │                 └─UPDATE status='active'                                 │
 │                                                                                    │
 │══════════ SCENARIO 4: Downgrade (VIP → Partner) ════════════════════════════════════
 ├─POST /subscriptions/downgrade {new_tier:'partner'}                                  │
 │          │                 ├─Stripe subscription_schedule (at period end) ──►       │
 │          │                 ├─INSERT pending_downgrade record                        │
 │          │                 └─return "Downgrade scheduled for <date>"                │
 │  ◄── user keeps VIP features until period end                                       │
 │                                                                                    │
 │══════════ SCENARIO 5: Cancellation ════════════════════════════════════════════════
 ├─POST /subscriptions/cancel                                                           │
 │          │                 ├─Stripe: set cancel_at_period_end=true ──►               │
 │          │                 ├─UPDATE local record                                    │
 │          │                 └─email cancellation confirmation ──────────────────►    │
 │  ◄── "Subscription ends on <date>. 30d read-only grace period after."               │
 │                                                                                    │
 │          [At period end]   Stripe: `customer.subscription.deleted` ──►              │
 │          │                 ├─UPDATE tier='trial' status='canceled'                  │
 │          │                 └─SET access_expires_at = now() + 30d (read-only)        │

Handled webhook events (idempotent, HMAC-verified, persisted to `stripe_webhook_events`):
  checkout.session.completed | customer.subscription.created | customer.subscription.updated
  customer.subscription.deleted | invoice.paid | invoice.payment_failed
  payment_intent.succeeded | payment_intent.payment_failed
  customer.updated | payment_method.attached
```

### 18.6. AI Scout Search Flow

Flow pokrywa semantic search z cache, Pinecone, OpenAI rerank, fallback na Postgres FTS w circuit-breaker OPEN. Source: SESJA_09 §2.6.

```
User      Next.js         NestJS API       AI Service      Redis Cache     Pinecone       OpenAI
 │          │                 │                │              │               │              │
 ├─enter NL query "AI integration partner in Germany"                                          │
 │          ├─POST /ai/scout/search {query, filters}                                           │
 │          │                 ├─check rate limits (§5.3 + §6.4)                                │
 │          │                 │  (Partner: 35/40 searches used this hour)                      │
 │          │                 ├─increment counter                                              │
 │          │                 ├─forward → AI Service ───►                                      │
 │                                                                                             │
 │                                         ├─1. Query hash → check Redis semantic cache        │
 │                                         │    (cosine similarity > 0.95)                     │
 │                                         ├────────────────────►│                             │
 │                                         │ ◄── MISS ───────────│                             │
 │                                         │                                                   │
 │                                         ├─2. Parse query with GPT-4o-mini ──────────────►│ │
 │                                         │    {extract intent, criteria, categories}         │
 │                                         │ ◄── structured_query ───────────────────────────│ │
 │                                         │                                                   │
 │                                         ├─3. Generate query embedding (embed-3-large) ──►│ │
 │                                         │ ◄── vector[1536] ───────────────────────────────│ │
 │                                         │                                                   │
 │                                         ├─4. Circuit breaker: Pinecone OPEN? ──────┐        │
 │                                         │                        (healthy)         │        │
 │                                         │                                          │        │
 │                                         ├─Query Pinecone top_k=100 w filtrami ────►│        │
 │                                         │    {country: ['DE'], verified:true, tier:!trial}  │
 │                                         │ ◄── matching_user_ids + scores ─────────│        │
 │                                         │                                                   │
 │                                         │  [Pinecone OPEN → fallback path:]                 │
 │                                         │   ├─PostgreSQL FTS: SELECT ... WHERE              │
 │                                         │   │   to_tsvector(profile) @@ to_tsquery(query)   │
 │                                         │   │   AND country IN ('DE') + pg_trgm scoring     │
 │                                         │   └─banner UI "Semantic search unavailable"       │
 │                                         │                                                   │
 │                                         ├─5. Fetch full profiles from Supabase              │
 │                                         │    (batch SELECT 100 profiles)                    │
 │                                         │                                                   │
 │                                         ├─6. Enrich with network data (Neo4j)              │
 │                                         │    (connection status, chain distance, mutuals)   │
 │                                         │                                                   │
 │                                         ├─7. Generate match explanations GPT-4o-mini ──►│ │
 │                                         │    (per top-10 result: why matches + strengths)   │
 │                                         │ ◄── explanations ────────────────────────────────│
 │                                         │                                                   │
 │                                         ├─8. Store in ai_cache (TTL 5min)                   │
 │                                         ├────────────────────►│                             │
 │                                         │                                                   │
 │                                         ├─9. Log ai_usage (agent=scout, tokens, cost)       │
 │                                         │                                                   │
 │          │                 │ ◄─ top_10 enriched results + explanations ─┤                  │
 │  ◄── results rendered                                                                       │
 │
Estimated cost per search: ~$0.0025 (cache hit: $0, fallback Postgres FTS: $0)
Cache hit-rate target: ≥40% (saves ~40% of GPT calls)
```

### 18.7. Identity Verification Full Flow

Flow pokrywa pełną weryfikację Onfido SDK: init → document capture → liveness → webhook → 12-month reweryfikacja reminder. Source: SESJA_09 §2.5.

```
User      Next.js         NestJS API       DB                Onfido SDK       Onfido API
 │          │                 │              │                  │                 │
 ├─click "Verify Identity"                                                         │
 │          ├─POST /verification/identity/start                                    │
 │          │                 ├─check verification_records (already verified? expired?)
 │          │                 │                 (not verified or `expires_at < now()`)
 │          │                 ├─create Onfido Applicant ──────────────────────────►│
 │          │                 │    {first_name, last_name, email, country}         │
 │          │                 │ ◄── applicant_id ────────────────────────────────┤│
 │          │                 │                                                   │
 │          │                 ├─generate Onfido SDK Token ──────────────────────►│
 │          │                 │    {applicant_id, referrer: 'https://g-boss.com/*'}│
 │          │                 │ ◄── sdk_token ──────────────────────────────────┤│
 │          │                 │                                                   │
 │          │                 ├─INSERT verification_records (status='pending', provider='onfido')
 │          │                 │                                                   │
 │          │  ◄── {sdk_token, applicant_id}                                      │
 │          │                                                                     │
 ├─ Onfido SDK initialized in-browser                                              │
 │          │                                                                     │
 │   ┌─SDK Modal (3 steps)──────────────────────────────────────────────────┐     │
 │   │ Step 1: Select document type (Passport | ID Card | Driver's License) │     │
 │   │ Step 2: Upload document (camera or file; front + back if applicable) │     │
 │   │ Step 3: Liveness check (selfie video, follow instructions)           │     │
 │   └──────────────────────────────────────────────────────────────────────┘     │
 │                                                                                 │
 ├─ complete capture; documents+selfie sent directly ──────────────────────────►   │
 │                                                              (browser → Onfido)  │
 │          │                                                                     │
 │          │ ◄── SDK onComplete callback                                          │
 │          ├─POST /verification/identity/check-created {applicant_id}             │
 │          │                 ├─create Onfido Check ───────────────────────────►│
 │          │                 │    {applicant_id, report_names: ['document',      │
 │          │                 │     'facial_similarity_photo', 'watchlist']}      │
 │          │                 │ ◄── check_id, status='in_progress' ─────────────┤│
 │          │                 │                                                   │
 │          │                 ├─UPDATE verification_records provider_check_id      │
 │          │                 │                                                   │
 │          │ ◄── "Verification in progress; we'll notify you (2-5 min)"          │
 │                                                                                 │
 │══════════════ ASYNC: Onfido processes check (2-5 min) ═════════════════════════
 │                                                                                 │
 │                            Onfido webhook: `check.completed` ──►                │
 │          │                 ├─HMAC verify (X-SHA2-Signature header)              │
 │          │                 ├─idempotency check                                  │
 │          │                 ├─fetch full check details ──────────────────────►│ │
 │          │                 │ ◄── {status:'complete', result:'clear'|'consider',│
 │          │                 │     reports: [document, facial_similarity, watchlist]}
 │          │                 │                                                   │
 │          │                 ├─BEGIN TX                                          │
 │          │                 │  UPDATE verification_records status='approved'    │
 │          │                 │    document_check_passed=true, facial_check_passed=true
 │          │                 │    watchlist_check_passed=true                    │
 │          │                 │    completed_at=now()                             │
 │          │                 │    expires_at = now() + interval '12 months'      │
 │          │                 │  UPDATE users.verified_at=now()                   │
 │          │                 │  INSERT domain_events 'user.verified'             │
 │          │                 ├─COMMIT                                            │
 │          │                 │                                                   │
 │          │                 ├─Trust Score recalc: +5 pkt Fundament (§7.1.2)     │
 │          │                 ├─Realtime push notification to user                │
 │          │                 └─send confirmation email ──────────────────────►   │
 │  ◄── realtime "ID verified ✓ +5 trust points"                                   │
 │                                                                                 │
 │══════════════ 12-month re-verification reminder ═════════════════════════════
 │                                                                                 │
 │  [Background cron, daily 02:00 UTC]                                             │
 │          │                 ├─SELECT * FROM verification_records                 │
 │          │                 │   WHERE expires_at BETWEEN now() + 30d AND now() + 31d
 │          │                 │                                                   │
 │          │                 ├─for each: INSERT notifications                    │
 │          │                 │   + send email "ID verification expires in 30 days"
 │          │                 │                                                   │
 │          │                 │  [At expiry] UPDATE status='expired'              │
 │          │                 │              Trust Score -5 penalty Fundament (§7.1.3)
 │          │                 │              UPDATE users.verified_at=NULL        │
 │          │                 │              notify user "Re-verification required"

On `result = 'consider'`: manual review queue — ops team reviews in Onfido dashboard,
  decide approve/reject within 48h SLA. UPDATE status accordingly + notify.

On watchlist hit (sanctions, PEP): auto-reject + manual review + user notified politely
  ("Verification unsuccessful; contact support@g-boss.com"). Compliance alert to AML officer.
```

---

### 18.8. UX Screens & Flows Catalog (per SESJA_03 §A-J)

> **Scope note:** poniżej skondensowana specyfikacja ekranów/flow UI dla frontend implementacji (apps/web). Każdy ekran ma: **plik/route**, **kluczowe komponenty**, **data dependencies** (API/store), **tier gating**, **acceptance criteria**. Nie duplikujemy treści copy (tekstów UI) — tylko strukturę. Finalne copy w `packages/i18n/en.json` + `pl.json` (Phase 1 zadanie).

#### 18.8.1. Landing page (`apps/web/src/app/(public)/page.tsx`)

**Struktura (per SESJA_03 §A):**

1. **Hero section** — H1 "G-BOSS — Global Business Operating Super System", sub "Where Verified Business Leaders Build Trusted Relationships", FOMO widget (live `GET /public/founding-counter` — pokazuje `total_members / 10000` + "Join now and get 50% off"), 2 CTA: `[Start Free 30-Day Trial]` (→ `/signup`) + `[See How It Works]` (scroll-to anchor).
2. **Trust badges bar** — 6 checkmark items: "ID Verified Users Only", "GDPR Compliant", "E2E Encrypted", "No Fake Profiles", "Real Transactions", "Global Network". Component: `<TrustBadgesStrip />`.
3. **How It Works (3 steps)** — VERIFY → CONNECT → DEAL z ikonami i krótkimi opisami.
4. **Key features grid (6 tiles 3×2)** — Verified Only, Deep Connections (do 5 poziomów), Trust Scores, Deal Rooms, Introductions (warm intros via chain), AI Assistants (Scout/Translator/Scribe).
5. **Social proof section** — 3 testimonial cards z badge-em trust score (np. "💎 Platinum 87/100") + **one seed testimonial z pre-launch program** (Founding Members feedback). Każdy testimonial: quote + name + role + tier badge. **Compliance:** każdy testimonial wymaga explicit consent w `user_consents` (type=`testimonial_publish`) zapisanego przez admin panel; default = nie pokazujemy.
6. **Pricing preview** — 4 kolumny (Member €29 / Partner €79 / VIP €199 / Elite €499) z Founding Member annotation "🏆 Founding Members get 50% off for 12 months". Link do pełnej pricing page.
7. **Final CTA section** — "Ready to join the trusted elite?" + `[Start Your Free 30-Day Trial]` + "No credit card required" + "Have an invitation code? [Enter code]" (→ `/signup?code=…`).
8. **Footer** — About, Blog, Careers, Press, Contact, Privacy Policy, Terms of Service, GDPR, © 2025.

**Data:** `useFoundingCounter()` SWR poll 30s. **Performance:** static export for `<NoAuthWall>` content; dynamic only the counter widget (client component). **SEO:** OpenGraph + Twitter cards, structured data `Product` schema.

#### 18.8.2. Registration wizard (`apps/web/src/app/(auth)/signup/page.tsx` — 4 steps)

Multi-step form z progress indicator `1 of 4` → `4 of 4`. State persisted w local storage per step (recovery after refresh). Użytkownik może `[Skip for now — Continue as Trial]` **tylko po Step 1+1.5** — staje się Trial account (no ID verif).

**Step 1 — Create Account (~2 min)**:
- Fields: `email`, `password` (10+ chars, number, special, upper/lower, visibility toggle), `heard_about_us` dropdown (invitation/linkedin/google_search/event/news/other), optional `invitation_code` (live validation przez `POST /referral_codes/validate` — pokazuje "✓ Valid code from {referrer_name} ({badge})" lub błąd).
- Checkboxes: "I agree to ToS and Privacy Policy" (required) + "I understand G-BOSS requires ID verification" (required).
- OAuth: LinkedIn / Google / Apple (via Supabase Auth) — skip password step, direct to Step 1.5.
- Action: `POST /api/v1/auth/register` → creates row `users` + `referrals` (if invitation_code) + `founding_members` (atomic counter grab; patrz §4.2) → sends verification email → redirect Step 1.5.

**Step 1.5 — Email Verification (~1-2 min)**:
- UI: "Check your inbox" + email displayed + resend button (disabled 60s countdown) + "Use different email" link.
- Verification link expiry: **24h**. Fallback CTA "Resend email" rate-limited 1/minute.
- On email verified (Supabase webhook `email_confirmed`) → NestJS worker bumps `users.email_verified_at` → redirect to Step 2.

**Step 2 — ID Verification (~5 min)**:
- Pre-screen: "Why we verify every member" + 4 bullet trust messages (encrypted, bank-grade, ID deleted after verification, GDPR) + "What you'll need" (ID + Selfie) + "3-5 min duration". Two CTAs: `[Start Verification]` + `[Skip for now — Continue as Trial]` (toggle: Trial badges UI in dashboard warn Trial limitations).
- Onfido/Veriff flow: redirect to hosted page (via `POST /verification/session/create` per §18.7) → return to `/signup/verify-result?session=...`.
- Success handler → proceed Step 3. Failure → retry (max 3) lub human review queue.

**Step 3 — Profile Setup (~5 min)** — 6 sub-steps (6 pages wizard):
- 3.1 **Basic info**: first_name, last_name (auto z Onfido), photo upload (optional, 2MB max), headline (≤200 char), timezone auto-detect + override.
- 3.2 **Location + Languages**: country dropdown, city (autocomplete), preferred_language, additional languages (multi-select).
- 3.3 **Roles**: "Add your first role" → `user_company_roles` row creation. Field: role_title (CEO, Founder, ...), company_name (autocomplete przez search companies or create new), start_date, is_current. Can skip ("I'll add later").
- 3.4 **Expertise**: 3-level taxonomy picker (industry → sector → niche) — wybór 3-5 tags z `business_categories` (MIGRATION 012). Alternatywnie "Not sure" → AI Scribe podpowie po full bio.
- 3.5 **Looking For / Can Offer**: free-text (min 50 char każdy), AI preview button (Scribe suggests clarification). Saved do `looking_for` / `can_offer` JSONB.
- 3.6 **Bio** (optional, min 200 char dla +0.5 trust): textarea + "Draft with AI" button (Scribe prompt template `bio_draft_v1`).
- Action: `PATCH /me/profile` na każdy submit → real-time `profile_completeness` computed przez trigger (§4.6 Functions).

**Step 4 — Welcome / Ready (~1 min)**:
- Success UI: `[🎉 Welcome, {first_name}!]` + badge display "🔘 Newcomer" + `profile_completeness` score (np. 67/100).
- 3 CTAs: `[Take Quick Tour]` (→ FTUE §18.8.3), `[Skip to Dashboard]`, `[Invite Connections]` (prefill referral code).

**Total flow time:** ~13-15 min typowy user, ~20 min z profile + bio uzupełnione.

#### 18.8.3. First-Time User Experience (FTUE) — Guided Tour (6 steps)

Component: `<GuidedTour>` w `apps/web/src/components/ftue/` z library `react-joyride` lub własna implementacja (modal + backdrop + position target).

**Steps (all skippable, tracked in `users.ftue_completed_steps` INT[]):**

1. **Welcome** — "This is your Dashboard. Stats, recent activity, quick actions."
2. **Search** — "Find people by name, company, expertise, or what they're looking for. Our AI understands context, not just keywords."
3. **Deep Chain** — "See how you're connected to anyone - up to 5 levels deep! Request warm introductions through people you trust."
4. **Trust Score** — "Your reputation on G-BOSS. Built through peer confirmations, successful deals, positive ratings, platform activity."
5. **Deal Rooms** — "When you're ready to do business: create secure Deal Rooms, sign NDAs, share docs, track milestones, rate each other."
6. **Your first missions** — checklist 4 items: (a) Upload profile photo (+0.5), (b) Connect with 3 people you know, (c) Ask for first confirmation, (d) Record video introduction (+1, optional).

**UX:** step counter dot indicator "● ● ○ ○ ○ ○", `[← Back]` + `[Next →]`, final step `[🎉 Start Exploring!]`. Tour triggered automatically post-Step 4 registration dla new users; later accessible via profile menu "Take a Tour".

#### 18.8.4. Quick Wins Checklist widget (persistent 7 days)

Component: `<QuickWinsWidget>` floating bottom-right w dashboard/layouts, collapsible. Tracks user progress via bitmask in `users.quick_wins_completed INT` (bit per mission).

**7 missions (copy EN, PL w i18n):**
| # | Mission | Points | Action link |
|---|---|---|---|
| 1 | Verify your identity | +5 pts | `/verification` (auto-checked dla ID-verified) |
| 2 | Complete your profile | +3 pts (Fundament) | `/profile/edit` (auto-checked when completeness ≥90) |
| 3 | Upload profile photo | +0.5 pts | modal upload (auto-checked when avatar_url NOT NULL) |
| 4 | Connect with 3 people | 0 pts (ecosystem) | `/search` prefilled "People you may know" |
| 5 | Get first confirmation | 0 pts (confirms progress) | `/confirmations/request` |
| 6 | Send first message | 0 pts (activation) | `/messages/compose` |
| 7 | Record video intro | +1 pts (Fundament) | `/profile/video-intro` (V1.1 — mobile-friendly recorder) |

Widget pokazuje `X / 7 complete` + progress bar + current score & badge preview "Newcomer → Bronze". Auto-dismiss po 7 dniach from registration OR user ukrył (`users.quick_wins_dismissed_at`). Events: `ftue.mission_completed` → notyfikacja + score recalc.

#### 18.8.5. Dashboard layout (`apps/web/src/app/(app)/dashboard/page.tsx`)

**Header (sticky):** logo + primary nav (Dashboard/Search/Messages/Deals/Profile) + notification bell icon (badge z unread count) + user avatar dropdown (Profile/Settings/Subscription/Logout).

**Body grid (responsive 2-col desktop, 1-col mobile):**
- **Left column (2/3 width)**: Activity feed — last 10 notifications grouped "TODAY / YESTERDAY / THIS WEEK" + `[Load More]`. Items: connection updates, Deal Room updates, chain flow updates, trust score events, confirmation events.
- **Right column (1/3 width)**: 
  - Trust Score card (score, badge, progress bar, "Next milestone: 80 pts = Platinum")
  - Quick Wins widget (if not dismissed)
  - Pending actions (1-3 items: "Rate deal X", "Confirm role for Y", "Respond to chain flow request")
  - Upcoming items (AI-powered: "3 matches this week", "Deal Room X awaiting response")

**Data:** batched `GET /api/v1/dashboard/summary` returning `{ recent_notifications, trust_score, quick_wins, pending_actions, upcoming, stats }` — Redis cached 30s per user.

#### 18.8.6. Profile view — Tier-based visibility (`apps/web/src/app/(app)/profile/[id]/page.tsx`)

**Same route dla own profile (id=me) i others.** Komponenty:

- **Hero block**: photo (+ play button if video intro), name, badge + score, indicator "✅ Identity Verified", member-since date, Pioneer/Founding badge, **connection degree** (1st/2nd/3rd...).
- **Actions row** (zmienia się per viewer tier i relationship):
  - Not connected + distance ≥2: `[View Full Profile]` `[Request Introduction]` `[View Connection Path]`
  - Not connected + distance ≥3: `[Request Introduction]` only (profile limited view)
  - Connected (1st): `[Message]` `[Create Deal Room]` `[View Full Profile]`
  - Trial viewer: grayed-out `[Upgrade to Message]` prompt.
- **Roles section** (publicznie widoczne): per role_title + company + "Confirmed by N members (incl. X VIP)" + self-declared warning if <5 confirmations.
- **Trust Indicators block** — **tier-gated visibility per §7.1.x i SESJA_02 §I**:
  | Viewer tier | Widzi |
  |---|---|
  | Trial | Badge only + member-since |
  | Member (T1) | Score (numeric) + 5-category summary + # deals + # connections |
  | Partner (T2) | + detailed sub-component breakdown + avg rating |
  | VIP (T3) | + 90-day history chart + confirmation list (who confirmed) + penalty explanations |
  | Elite (T4) | + full all-time history + risk assessment (AI) + Transaction Capacity details |
- **Looking For / Can Offer** blocks — publicznie.
- **Expertise tags** — z confirmation counts [✓12] next to each.
- **Recommendations received** — top 2 + `[View all N]`.
- **Connection Path** (jeśli not connected) — render `<ConnectionPathViz>` (D3.js force graph) pokazujący You → intermediate(s) → Target + CTA `[Request Warm Introduction Through This Path]`.

**Implementation:** `useProfile(userId)` SWR + server-side tier check w NestJS `ProfileController.getProfile()` returns redacted payload zgodnie z viewer tier.

#### 18.8.7. Messages screen (`apps/web/src/app/(app)/messages/page.tsx`)

**2-pane layout (desktop), drawer mobile:**
- **Left pane — Conversations list**: search bar + 2 sections "CONVERSATIONS" (active threads, sort by last_message_at DESC) + "REQUESTS (N)" (new requests from non-connections — requires handshake by trial/outside-tier). Each item: avatar + name + badge + last_message preview + timestamp + unread indicator (●).
- **Right pane — Active conversation**: header (avatar, name, tier, online presence via Redis `presence:{user_id}`), action bar `[View Profile]` `[Create Deal Room]`, message thread (grouped by day "Yesterday"/"Today"), composer textarea + attachments + `[Send]` button.

**Tier-gating dla new messages** (per §5.4 API + SESJA_03 §E Messenger Preferences):
- Messenger Preferences (VIP/Elite feature) — user ustawia `users.message_filter_min_tier` (`trial|member|partner|vip|elite|none` gdzie `none` = 1st-degree only).
- Dla 1st-degree connections: **always allowed** (cannot block).
- Dla 2nd+ degree / strangers: check recipient `message_filter_min_tier` — jeśli sender tier < minimum → 403 z kodem `E6011 MESSAGE_FILTERED` + suggested action "Send intro request via Chain Flow".
- **Wyjątek (per SESJA_03 §E):** odpowiedzi na public offers (`innovation_zone_posts`, `chain_flow.initiator_offer`) są **always allowed regardless of message_filter** — sender nie jest w `recipient.message_filter_min_tier` check.

**Realtime:** Supabase Realtime subscription on `deal_room_messages` + `direct_messages` (V1.1 moduł — MVP uses in-app notifications + polling 30s).

#### 18.8.8. Messenger Preferences settings (VIP/Elite)

Route: `/settings/privacy/messaging`. Form:
- Section **"1st degree connections"** — info only "Always allowed (cannot be disabled)".
- Section **"Others (2nd+ degree, not connected)"** — radio group `message_filter_min_tier`: `none` (1st only) / `elite` / `vip` (default) / `partner` / `member` / `any` (Trial included, default dla Member/Partner).
- Section **"Responses to your public offers"** — info only "Always allowed".
- Section **"Chain Flow introduction requests"** — toggle "Allow introduction requests through my network" (default ON) + conditional min-tier-sender filter for chain flow initiators.

**Trial/Member/Partner** widzą grayed-out form z CTA `[Upgrade to VIP to unlock preferences]`. Tier gating enforced server-side by `POST /me/preferences/messaging` (403 + tier requirement error).

**Schema:** `users` dostaje 2 nowe kolumny (MIGRATION 002 extension): `message_filter_min_tier message_filter_enum NOT NULL DEFAULT 'any'` i `chain_flow_accepts BOOLEAN NOT NULL DEFAULT true` — enum dodać do `001_extensions_and_enums.sql` supplement migration (`018_messenger_preferences.sql`).

#### 18.8.9. Chain Flow Status Tracking UI (`/chain-flows`)

**Tabs:** Active (default) / Completed / Declined-Expired.

**Active card** — per chain_flow:
- Header: target badge + name + role + company.
- Status pill: `● In Progress` (orange) / `✓ Target reached` / `✗ Declined` / `⏱ Expired`.
- **Chain visualization** — `<ChainPathViz>` z nodes:
  - [YOU] — pełna info, always.
  - [Direct friend] — pełna info + "Forwarded" checkmark.
  - [???] nodes (middle intermediaries, anonymized per SESJA_03 §D constraint + §7.2) — "Pending" badge, **NO profile link**.
  - [Target] — pełna info if accepted, otherwise name + role.
- Metadata: "2/3 steps completed", "Time elapsed: 2 days", "Bounty: €50 per person (€100 total)".
- Info callout: "You can only see your direct connection (X) and the final target (Y). Middle steps are private."
- Actions: `[Cancel Request]` (only initiator), `[Send Reminder to X]` (1st-degree friend jedynie, max 1/24h rate-limit).

**Completed card** — minimal: target + chain summary ("You → Peter → Sarah, 2 steps, 3 days") + bounty paid + CTAs `[View Target's Profile]` `[Create Deal Room]`.

**Declined-Expired card** — reason label (bez szczegółów) + CTA `[Try Different Path]` (→ alternative paths search).

**Route file:** `apps/web/src/app/(app)/chain-flows/page.tsx` + `[id]/page.tsx` dla detail.

#### 18.8.10. Deal Room introducer consent flow (per SESJA_03 §E NEW REQ)

**Problem:** introducer jest widoczny w łańcuchu transakcji (Chain Flow → Deal Room relation) ale nie ma access do treści (message body, documents) per RLS §4.6 `drm_introducer_redacted`.

**Upgrade path — consent-based escalation:**

1. W Deal Room UI: both `principals` widzą role `introducer` w participant list z label "🔗 Introducer (limited access)".
2. Principal może zainicjować `POST /deal-rooms/:id/introducer/invite-full-access` (tylko dla `role='principal'`, `status='active'`).
3. System sprawdza: `introducer.status='limited'` i że nie ma pending request.
4. Zapis w nowej tabeli `deal_room_introducer_consent`:
   ```sql
   CREATE TABLE deal_room_introducer_consent (
       id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
       deal_room_id      UUID NOT NULL REFERENCES deal_rooms(id) ON DELETE CASCADE,
       introducer_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
       party_a_id        UUID NOT NULL REFERENCES users(id),
       party_b_id        UUID NOT NULL REFERENCES users(id),
       party_a_consented BOOLEAN NOT NULL DEFAULT false,
       party_a_consent_at TIMESTAMPTZ,
       party_b_consented BOOLEAN NOT NULL DEFAULT false,
       party_b_consent_at TIMESTAMPTZ,
       status            TEXT NOT NULL DEFAULT 'pending'
                          CHECK (status IN ('pending','approved','declined','expired')),
       expires_at        TIMESTAMPTZ NOT NULL DEFAULT (now() + interval '14 days'),
       created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
       UNIQUE (deal_room_id, introducer_id)
   );
   ```
5. Other principal otrzymuje notification `deal_room.introducer_full_access_requested` — prompt: "{party_a} requests to grant full Deal Room access to introducer {introducer}. Do you agree?" `[Yes]` `[No]`.
6. Gdy OBIE strony `party_a_consented = true AND party_b_consented = true` → trigger updates `deal_room_participants.role='introducer_full' SET viewable_content=true` + RLS policy `drm_introducer_redacted` updated check → introducer now has read access to messages + documents.
7. Jeśli party_b_consented = false → `status='declined'`, introducer pozostaje limited.
8. Audit: event `deal_room.introducer_access_granted` (ze `consent_parties: [party_a_id, party_b_id]`) zapisane do outbox + visible w Deal Room history tab.

**UI:** `<IntroducerConsentModal>` w Deal Room, status bar "Introducer: Limited access — [Request full access for John]" (principal only). Post-grant: "Introducer: Full access (consented by both parties on DATE)".

**Migration:** `019_deal_room_introducer_consent.sql` (MIGRATION 019) — drobna extension po MIGRATION 007.

#### 18.8.11. Rating submission UI (Deal Room close)

Modal `<DealRatingForm>` wywołany po `deal_rooms.stage=closed_won`. Obie strony ratings submit independently, blind (do obopólnego submit lub 14-day timeout). Per §7.3 rating flow.

**Fields:**
- `overall_rating` — 5-star selector (required).
- `communication_rating` — 5-star (required), tooltip "response time, clarity, professionalism".
- `reliability_rating` — 5-star (required), tooltip "did what they said, met deadlines".
- `fairness_rating` — 5-star (required), tooltip "reasonable negotiation, honest representation".
- `deal_value_range` — radio: `<10k` / `10-50k` / `50-200k` / `200k-1M` / `>1M` EUR (self-declared; used in Trust Score `transactions_deal_value` §7.1.2).
- `deal_type` — radio: Purchase / Partnership / Investment / Services / Other.
- `written_feedback` — textarea (optional, public if overall ≥4, private if <4 per policy).
- `would_work_again` — radio: Yes / Maybe / No.

**Introducer rating (if Chain Flow-led):**
- `introducer_helpfulness` — 5-star.
- `quality_of_match` — 5-star ("How well did this person match your needs?").
- `deal_closed_through_them` — Yes / No but valuable contact / No.
- `would_request_intro_again` — Yes / Maybe / No.

**Submission:** `POST /deal-rooms/:id/ratings` — idempotent (UNIQUE constraint per rater + deal_room). Trust Score recalculation fired on both revealed (or timeout).

#### 18.8.12. Pricing page (`apps/web/src/app/(public)/pricing/page.tsx`)

**Full 4-column grid:** Member / Partner / VIP (⭐ Popular) / Elite. Toggle "Monthly / Annual (save 20%)" affects pricing display. Founding Member banner on top: "🏆 FOUNDING MEMBER PRICING — 50% off for first 12 months — only {remaining} spots left!" (live from `/public/founding-counter`).

**Per tier card:**
- Header: tier name + big price (font ≥48px) "/month" + strikethrough regular price if Founding discount active.
- Feature list — 8-12 bullets with ✓ checkmarks, first bullet highlighted "Everything in {previous tier}, plus:" (for T2+).
- CTA button: `[Select Member]` (current user tier disabled z "Current plan").
- Secondary CTA: `[Contact Sales]` dla Elite (ad-hoc onboarding).

**Feature comparison per tier** (z SESJA_03 §F Pricing + §G):
- **Member**: ID Verified, Profile, Messaging, Connections, Deal Rooms, Basic search, 3-level Deep Chain, give/receive confirmations.
- **Partner**: + Business email verify, AI Scribe, AI Translator, 4-level Deep Chain, Company profile badge.
- **VIP**: + Message preferences, AI Shadow Agent, 5-level Deep Chain, Advanced analytics, Video intro required, detailed Trust Score view on others.
- **Elite**: + Full Trust Score transparency, AI Negotiator, Priority support, Custom NDA templates, API access, Dedicated account manager, Transaction Ready badge (optional).

**Below grid:** "All plans include: ID Verification, Encrypted messaging, Deal Rooms with NDA, Trust Score system, Chain Flow introductions, GDPR compliant data handling." CTAs `[Contact Sales]` `[Compare Plans in Detail]`.

#### 18.8.13. Upgrade/Downgrade flows (`/settings/subscription/upgrade|downgrade`)

**Upgrade path viz**: horizontal progress bar 4 steps (Member → Partner → VIP → Elite) z user's current position marked, next step highlighted, price deltas (+€X/mo).

**"What you'd gain" section per tier** — expandable card listing specific features gained z short 1-line benefit. Buttons: `[Stay on {current}]` / `[Upgrade to {target} →]`.

**Downgrade flow:**
- **"What you'll lose"** block (red-tinted) — lista features removed z consequence (np. "Message Preferences → Anyone can message you again").
- **"What you'll keep"** block (green-tinted) — confirmations, Trust Score, connections, Deal Rooms, history.
- **Effective date**: end of current billing period (e.g. "Feb 28, 2025").
- Confirmation: `[Keep VIP]` / `[Confirm Downgrade]`.

**Implementation:** backend endpoint `POST /subscriptions/change` — dla `new_tier < current_tier` sets `pending_tier_change_to + effective_at = current_period_end`. Webhook Stripe finalizes change. Per SESJA_07 billing decisions.

#### 18.8.14. Notifications Center UI (`/notifications`)

**Filter tabs:** All / Connections / Deals / Chain Flow / Trust Score / Subscription.

**Grouping:** TODAY / YESTERDAY / THIS WEEK / OLDER (collapsible sections).

**Notification card** — ikona (kategoria) + title + body + timestamp ("2h ago") + primary CTA (dynamic per type: `[View Chain Status]`, `[View Profile]`, `[Open Deal Room]`, `[Reply]`).

**Unread badge** — ● dot + bold title. Mark all as read button. Bulk select mode dla archive/delete.

**Data:** `GET /notifications?filter=X&limit=50` paginated.

#### 18.8.15. Notification Preferences matrix (`/settings/notifications`)

Tabela per notification type × channel (email / push / in-app) z checkbox-ami. Grouped w sekcjach: CONNECTIONS, MESSAGES, CHAIN FLOW, DEAL ROOMS, TRUST SCORE, ACCOUNT, AI SUGGESTIONS (VIP+).

**Quiet hours section:** time range picker (start/end) + timezone (auto-detect + override) — zapisywane w `notification_preferences.quiet_hours_start_local` / `_end_local` / `_tz`. Per §9.7: w quiet hours email → digest morning.

**Mandatory notifications** (cannot unsubscribe): trust_score.penalty_applied, verification.id_rejected, dispute.*, subscription.payment_failed, chain_flow.timeout_warning (per §9.7 `user-configurable: no`). UI: shown z lock icon + tooltip "Required for platform safety".

**Schema extension** (MIGRATION 008 extension): `notification_preferences.channels JSONB NOT NULL DEFAULT '{"email": true, "push": false, "in_app": true}'::jsonb` + `quiet_hours_start_local TIME`, `_end_local TIME`, `_tz TEXT DEFAULT 'Europe/Warsaw'`.

#### 18.8.16. Wallet & Bounties page (`/settings/wallet`)

**Balance card** — big number "€275.00 Available for withdrawal" + secondary "€50.00 pending (N deals awaiting completion)" + `[Withdraw to Bank]` CTA.

**Earnings history table** — date, description ("Introduction bounty"), counterparty ("John Doe → Klaus Schmidt"), amount, status (pending/available/withdrawn). Filterable by date range. CSV export (V1.1).

**Statistics block**: Total earned (all time), Successful introductions count, Average bounty, This month.

**Payout settings**:
- Bank account: IBAN (masked "****4242") + bank name. `[Change]` → Stripe Connect onboarding redirect.
- Auto-withdraw toggle + threshold: "When balance exceeds €X". Default OFF.
- Tax details (VAT ID, invoice preferences — V1.1).

**Data sources:** `bounty_obligations` table (§4.2 MIGRATION 006) + `referral_rewards` + Stripe Connect API (balance, payouts history). `GET /wallet/summary` aggregates.

**Withdrawal flow:** `POST /wallet/withdraw` → creates Stripe Connect Payout (instant if <€5k, standard if larger). UI shows "Withdrawal initiated — funds will appear in 1-3 business days." Failures (insufficient Stripe balance, KYC incomplete) → notification `wallet.withdrawal_failed` + link to Stripe dashboard.

#### 18.8.17. Settings pages structure (`/settings/*`)

Side-menu layout z sekcjami (per SESJA_03 §J):

| Route | Content |
|---|---|
| `/settings/account` | Email, password, 2FA enabled state, linked OAuth accounts (LinkedIn/Google/Apple — Connect/Disconnect) |
| `/settings/security` | Sessions list (active devices) + `[Log out all devices]`, 2FA setup (V1.1 — MVP UI stubs), password change |
| `/settings/notifications` | §18.8.15 preferences matrix |
| `/settings/privacy` | Profile visibility (Public/Connections-only), Data export (GDPR download), Message preferences (link to §18.8.8) |
| `/settings/messaging` | §18.8.8 Messenger Preferences |
| `/settings/subscription` | Current plan info + founding badge + next billing + `[Upgrade]`/`[Downgrade]`/`[Pause 1-3 months]`/`[Cancel at period end]` |
| `/settings/wallet` | §18.8.16 Wallet & Bounties |
| `/settings/connected-apps` | OAuth grants management (view/revoke), API keys (Elite only V1.1) |
| `/settings/language` | Language switcher + preferred_currency + timezone override |
| `/settings/help` | Knowledge base search + contact support + changelog feed |

**Danger Zone** (bottom of `/settings/account`): `[Deactivate Account]` (temporary, login disabled — reactive within 30 days; per §8.10 GDPR account lifecycle) + `[Delete Account & All Data]` (GDPR erasure, creates row w `account_deletion_requests` per §8.10; dual-confirmation modal required).

#### 18.8.18. Trial conversion upgrade prompts (strategic placement)

**Prompt 1 — Confirmation block (Trial user tries to give confirmation):**
- Modal: "⚠️ Trial Account Limitation — Trial accounts cannot give confirmations or ratings."
- Benefits list: ✅ Give and receive confirmations, ✅ Rate transactions, ✅ Build Trust Score faster, ✅ Full platform access.
- Founding banner: "🏆 Founding Member: 50% off for 12 months! Only N spots left."
- CTAs: `[Maybe Later]` (dismiss) / `[Upgrade Now - €14.50/mo →]` (Member tier default, link to pricing with pre-selected plan).

**Prompt 2 — Trial expiring (7 days left):**
- Banner at top of Dashboard + standalone modal 3 days before trial ends: "⏰ Your trial expires in N days."
- "What you'll lose if you don't upgrade:" — dynamic content: "12 connections you've made, X conversations, Y Trust Score points earned, Z active Deal Rooms, your Founding Member spot!"
- Pricing mini-grid: 4 tiers z aktualny Founding discount (e.g. €29 → €14.50).
- CTAs: `[Remind me in 3 days]` (only dla 7d-left prompt, 1 raz dostępne) / `[Choose Plan →]`.
- 1-day-left: CTA zmieniona na `[Upgrade Now — Don't Lose Your Data]` + warning countdown timer.

**Prompt 3 — VIP feature tease (Trial/Member/Partner próbuje użyć VIP feature):**
- Modal: "🔒 VIP Feature — Message preferences are available for VIP and Elite members."
- Bullet list korzyści VIP: Control who can message you / Set minimum tier requirements / Filter noise / Access AI-powered search tools.
- CTAs: `[Stay on {current}]` / `[Upgrade to VIP - €99.50/mo →]`.

**Implementation:** `<TierGateModal feature={x}>` component reusable for all tier-gating blocks. Analytics tracked: `tier_gate.shown`, `tier_gate.upgraded`, `tier_gate.dismissed` (PostHog events).

---

### 18.9. Chain Flow fan-out + bounty finalization sequence (per SESJA_04 §A Hybrid model + §B)

Pokazuje Phase 1 → 2 → 3 timeout semantics łącznie z bounty distribution przy deal close. Kluczowe invariants: (1) target ∉ intermediaries, (2) Phase 3 auto-skip respektuje initiator preferences, (3) final bounty wymaga target approval.

```
Initiator (John)     System/Pathfinder         Actor_1 (Anna)      Actor_2 (Marcus)    Target (Klaus)
     │                       │                       │                      │                   │
     │── POST /chain-flows ─▶│                       │                      │                   │
     │  {target=Klaus,       │                       │                      │                   │
     │   bounty_type=%,      │                       │                      │                   │
     │   percent=2%,         │                       │                      │                   │
     │   trigger=deal_room_created}                  │                      │                   │
     │                       │                       │                      │                   │
     │                       │── Neo4j pathfind ────▶│                      │                   │
     │                       │   (strategies:        │                      │                   │
     │                       │    recommended,       │                      │                   │
     │                       │    shortest, strongest)                       │                   │
     │                       │                       │                      │                   │
     │◀── 4 paths returned ──│                       │                      │                   │
     │   (Elite tier)        │                       │                      │                   │
     │                       │                       │                      │                   │
     │── chooses path ──────▶│                       │                      │                   │
     │   [Anna→Marcus→Klaus] │                       │                      │                   │
     │                       │                       │                      │                   │
     │                       │── INSERT chain_flow_steps ──▶                │                   │
     │                       │   step 1 pending, received_at=now,           │                   │
     │                       │   expires_at=now+48h                         │                   │
     │                       │                       │                      │                   │
     │                       │── notify Anna ──────▶│                      │                   │
     │                       │                       │                      │                   │
     │                       │                       │ [Phase 1: 0-48h]     │                   │
     │                       │                       │  no system action    │                   │
     │                       │                       │                      │                   │
     │                       │   [BullMQ cron @ 48h checks pending steps]    │                   │
     │                       │                       │                      │                   │
     │                       │── Phase 2 reminder ──▶│                      │                   │
     │                       │──── ALT path search ──│                      │                   │
     │                       │  (excluding Anna)     │                      │                   │
     │                       │                       │                      │                   │
     │◀── alt path suggested ┤                       │                      │                   │
     │  [Peter→Sarah→Klaus]  │                       │                      │                   │
     │                       │                       │                      │                   │
     │                       │   [Decision window 24h]                      │                   │
     │                       │                       │                      │                   │
     │── stays on Anna path ▶│                       │── Anna forwards ────▶│                   │
     │   (waits)             │                       │   to Marcus          │                   │
     │                       │                       │                      │                   │
     │                       │◀─ step 1 forwarded ──│                      │                   │
     │                       │   step 2 created,    │                      │                   │
     │                       │   expires_at=now+48h │                      │                   │
     │                       │                       │                      │                   │
     │                       │─ notify Marcus ─────────────────────────────▶│                   │
     │                       │                       │                      │                   │
     │                       │                       │                      │── fwd to Klaus ──▶│
     │                       │                       │                      │                   │
     │                       │                       │                      │◀── Klaus accepts ─│
     │                       │                       │                      │                   │
     │◀── chain completed ───│                       │                      │                   │
     │                       │                       │                      │                   │
     │── POST /deal-rooms ──▶│                       │                      │                   │
     │   (auto-create        │                       │                      │                   │
     │    from chain)        │                       │                      │                   │
     │                       │── Event              │                      │                   │
     │                       │   chain_flow.bounty_trigger.deal_room_created│                   │
     │                       │                       │                      │                   │
     │                       │── INSERT pending bounty_obligations ─────────▶                    │
     │                       │   (preliminary — subject to final negotiation at close)          │
     │                       │                       │                      │                   │
     │  ... [Deal Room flow §7.3] ...                                                           │
     │                       │                       │                      │                   │
     │  [at stage=closed_won]│                       │                      │                   │
     │                       │                       │                      │                   │
     │──▶ present bounty     │                       │                      │                   │
     │    breakdown UI       │                       │                      │                   │
     │    (proposals + base)                                                                    │
     │                       │                       │                      │                   │
     │── approves splits ──▶│                       │                      │                   │
     │                       │── notify Klaus ──────────────────────────────────────────────────▶│
     │                       │                       │                      │                   │
     │                       │                       │                      │                   │◀── approves
     │                       │                       │                      │                   │
     │                       │── finalize bounty_obligations (per §7.2.5) ──▶                    │
     │                       │── Stripe Checkout for €100 G-BOSS fee ◀─────│                   │
     │── pays fee ───────────▶│                                              │                   │
     │                       │── marks bounty paid per intermediary ────────▶                    │
     │                       │── stripe.refunds / payouts (V1.1) ──▶ Anna / Marcus              │
     │                       │                       │                      │                   │
     │                       │── deal_room.closure_saga completes ──▶ rating window opens       │
```

### 18.10. Deal Room G-BOSS fee payment + invoicing (per SESJA_05 §K)

Pokazuje gate: Deal Room nie może osiągnąć `closed_won` FINAL dopóki G-BOSS fee paid.

```
Initiator + Target               API                    Stripe               G-BOSS Accounting
     │                            │                        │                         │
     │── both confirm close ─────▶│                        │                         │
     │   (§7.3.1c Step 3)         │                        │                         │
     │                            │                        │                         │
     │                            │── calculate fee ──────▶│                         │
     │                            │  fee=10% of bounty_pool│                         │
     │                            │                        │                         │
     │                            │                        │                         │
     │◀── who pays? prompt ──────│                        │                         │
     │   (full / 50-50 / counter)                         │                         │
     │                            │                        │                         │
     │── chooses split ──────────▶│                        │                         │
     │                            │                        │                         │
     │                            │── Create Checkout ────▶│                         │
     │                            │   Session(s)           │                         │
     │                            │                        │                         │
     │◀── Checkout URL ───────────┤                        │                         │
     │                            │                        │                         │
     │── completes payment ──────────────────────────────▶│                         │
     │                            │                        │                         │
     │                            │◀── webhook:            │                         │
     │                            │   payment_intent.succeeded                      │
     │                            │   {gboss_fee_payment_id}                        │
     │                            │                        │                         │
     │                            │── UPDATE gboss_fee_payments.status='completed'   │
     │                            │                        │                         │
     │                            │── generate invoice ───────────────────────────────▶
     │                            │   (VAT per country)    │                         │
     │                            │◀── invoice URL ───────────────────────────────────
     │                            │                        │                         │
     │                            │── email invoice to initiator                     │
     │                            │                        │                         │
     │                            │── deal_rooms.status    │                         │
     │                            │   = 'closed_won' FINAL │                         │
     │                            │                        │                         │
     │                            │── emit deal_room.closed event                    │
     │                            │   (saga triggers bounty payouts + rating window) │
```

**Invariant (Property 13 ext.)**: `deal_rooms.status='closed_won'` ⇒ `EXISTS gboss_fee_payments WHERE deal_room_id = dr.id AND status='completed'` OR `bounty_pool_cents = 0` (no-bounty deal — §7.3.1c). Enforced via trigger `validate_closure_fee_gate()` na UPDATE.

---

### 18.11. User Journeys (end-to-end flows)

> **Source:** SESJA_03 §D (4 journeys: Search&Connect, Confirmations, Deep Chain Introduction, Deal Room) + SESJA_10_A §3.2 (3 consolidated journeys for MVP acceptance). Journeys są **user-level, cross-component narratives** używane do UX testów end-to-end (Playwright scenarios §22.5), PM acceptance demos oraz onboarding nowych engineerów. Nie duplikują §18.1-18.7 sequence diagrams (te opisują pojedynczy request flow z perspektywy systemu) — journeys opisują **cały cel użytkownika** często obejmujący wiele sesji, godzin oczekiwania i zewnętrzne zdarzenia (email clicks, Stripe processing, async webhooks).

Każda journey ma: **persona** (§2.7), **goal**, **preconditions**, **step-by-step** (user POV), **success criteria** (measurable, verifiable in telemetry), **failure modes** (user-facing plus system), **related Properties**, **related screens** (§18.8.X), **related sequence diagrams** (§18.1-18.7).

#### 18.9.1. Journey J1 — Registration → First Connection

- **Persona:** any new user (dominantly P1 BDM or P2 Founder).
- **Goal:** Stworzyć konto, zweryfikować email, zbudować profil ≥50%, wysłać 1-sze connection request w pierwszej sesji (<30 min total).
- **Preconditions:** żadne — referral code optional, tj. organic landing lub email/LinkedIn ad z UTM.
- **Steps (user POV):**
  1. Discovery: landing (§18.8.1) → CTA `[Start 30-day free trial]`.
  2. Registration: wypełnia form (email, password, name, country); akceptuje ToS/Privacy (§8.10.1 cookie banner + consent log `user_agreement_history`); klik `[Create Account]` (§18.8.2 Step 1).
  3. Email verification (§18.8.2 Step 1.5): odbiera email (Resend/SES), klika link — JWT z 24h TTL, resend rate-limited 1/min (Property 23); `users.email_verified_at` ustawione.
  4. ID verification start (§18.8.2 Step 2, §18.7 full sequence): SDK Onfido/Veriff modal → document + selfie; 2-5 min processing async (webhook `check.completed`); status `pending` → `approved`/`rejected` z fallback provider (§8.12).
  5. Profile wizard (§18.8.2 Step 3): 7 sekcji (headline, bio, categories, location, languages, looking_for, can_offer) z progress bar; `profile_completeness` score (§7.1 Category 1 subscore). Mission "Quick Wins" (§18.8.4) zaczyna się liczyć.
  6. Welcome (§18.8.2 Step 4) → Dashboard (§18.8.5) + Guided Tour 6 kroków (§18.8.3).
  7. Discovery: sees "Recent activity" = empty, "Quick Wins" widget z 7 missions. Klika `Search` → entering keyword lub AI Scout (Partner+) (§6.1 Scout agent).
  8. First connection request: z search results, `[Request Intro]` na user z 2nd degree connection → Chain Flow init (J3) lub `[Connect Directly]` dla unconnected target z personal message (§4.2 `connections` table, state `pending`).
- **Success criteria:**
  - `registration_completed` event < 3 min od landing click (p95).
  - `profile_completeness >= 50` po onboarding session (target: >80% users).
  - ≥1 `connection_request_sent` event w pierwszych 24h (target: >60% users).
  - Trial starts (`user_subscriptions.status='trialing'`, `trial_ends_at = now() + interval '30 days'`).
  - "Quick Wins" completion ≥3/7 missions w 7 dni (target: >40%).
- **Failure modes:**
  - Email verification pending >24h → automatyczny reminder email po 1h/6h/24h; po 3 dniach → account flagged (§8.10.2 `account_deletion_requests.scheduled_delete_at = now() + interval '30 days'`).
  - ID verification rejected (fallback provider also `rejected`) → user notified; support ticket auto-created; trial continues as "restricted mode" (can browse, no messaging/Deal Rooms) — per §8.12.
  - Profile incomplete (<50%) po 48h → dashboard banner "Complete profile to unlock matchmaker" + email drip.
- **Properties triggered:** Property 1 (user registration), Property 2 (email verification), Property 5 (ID verif idempotency), Property 8 (connection request).
- **Related screens:** §18.8.1 (landing), §18.8.2 (registration wizard), §18.8.3 (guided tour), §18.8.4 (quick wins), §18.8.5 (dashboard), §18.8.6 (profile view).
- **Related sequence diagrams:** §18.1 (user registration with ID verif), §18.7 (identity verification full).

#### 18.9.2. Journey J2 — Chain Flow → Deal Room (P1 Tomasz, Partner tier)

- **Persona:** P1 (Business Development Manager, Partner).
- **Goal:** Target osiągalny na 2-3 hopów, bounty €200 fixed; od initiate do Deal Room INTRO <7 dni.
- **Preconditions:** User zweryfikowany, Trust Score ≥30 (Category 1+), min 10 connections (zapewnia różnorodność ścieżek przez Deep Chain §7.2).
- **Steps:**
  1. AI Scout search (§6.1, §18.8.5 dashboard Scout CTA): natural query "CTO manufacturing Germany automotive" → top-10 results (Pinecone + GPT-4o-mini explanation, §6.7).
  2. Target profile view (§18.8.6): widzi Trust Score badge (🥇 Gold), mutual connection count, "2 hops away via Anna → Marcus".
  3. `[Find Path]` CTA → §7.2 Pathfinding output (3 paths, each with intermediaries, strengths, Trust Scores). Partner tier sees strategy='recommended' only.
  4. `[Initiate Chain Flow]` → modal: personal message, optional bounty €200 (trigger='meeting'), confirm G-BOSS Fee preview (10% = €20 initiator-paid).
  5. Intermediary 1 receives notification (`chain_flow.request_received`, §9.7) + realtime in-app. Reviews initiator profile, vouches + forwards w 24h (median). Timeout 4 days soft + 3 days hard (§7.2.4 hybrid model).
  6. Intermediary 2 receives — same flow. Adds own vouch note + forwards.
  7. Target receives introduction: sees full chain (who vouched, their Trust Scores), `[Accept & Create Deal Room]` vs `[Decline]` z taxonomy (§7.4).
  8. Accept → Deal Room automatically created (§12.5.2 participant seeding: target + initiator as principals, intermediaries as introducers with RLS `drm_introducer_redacted` per §4.6.2). INTRO stage.
  9. Deal Room progress: messaging → NDA sign (mutual, §7.3 flow) → DISCOVERY (doc sharing) → PROPOSAL (§18.8.10) → terms negotiation → close WON (€50k deal).
  10. Fee cascade: G-BOSS Fee €20 Stripe Charge → bounty €200 split 2 intermediaries €90 each via Stripe Connect (§18.8.16 wallet) → closure trigger w `deal_room_closures` (§7.3 close flow).
  11. Ratings (§18.8.11): both sides blind 14-day window; Trust Score recalc both sides (§7.1 Category 2).
- **Success criteria:**
  - Time initiate → target accept: median <48h (target), p90 <7 days (hard SLA).
  - Chain forward rate per hop: >40% (Partner tier baseline, higher for VIP targets).
  - Target accept rate po reaching: >30%.
  - Deal Room created → first message within 24h: >80% users.
  - Deal WON rate (closed_won / created): ~15% (industry benchmark w B2B intro platforms).
- **Failure modes:**
  - Intermediary timeout hard expired (§7.2.4) → automatic fallback to next path or decline. Initiator notified with option `[Retry with new path]` (if alternative paths exist).
  - Target decline with reason `not_interested_right_now` → path "cooled" for 30 days (can re-initiate), intermediary not penalized.
  - Target decline with reason `spam` or `unprofessional` → initiator's Trust Score Category 3 penalty −2 pts; cooldown 14 days preventing repeat.
  - Deal Room stale (INTRO >30 days no activity) → auto-close with `closed_stale`; no ratings required; Trust Score neutral impact.
- **Properties triggered:** Property 10 (chain flow state machine), Property 11 (bounty splits), Property 4 (G-BOSS Fee charge idempotent), Property 13 (deal room close).
- **Related screens:** §18.8.9 (chain flow tracking), §18.8.10 (deal room introducer consent), §18.8.11 (rating submission), §18.8.16 (wallet).
- **Related sequence diagrams:** §18.2 (chain flow complete), §18.3 (deal room lifecycle), §18.8 (fee cascade closure).

#### 18.9.3. Journey J3 — Trial → Paid Conversion (any persona)

- **Persona:** any; focus P1 BDM who experienced one successful Chain Flow value moment.
- **Goal:** Przekonanie trial usera do pierwszej płatnej subskrypcji przed trial_ends_at (30 dni).
- **Preconditions:** `user_subscriptions.status='trialing'`.
- **Steps:**
  1. Value moment: ≥1 successful connection + ≥1 response z AI Scout + ≥1 Trust Score view z GOLD+ badge w pierwszych 14 dniach (tracked via `analytics_events` — `trial_value_moments`).
  2. Upgrade prompts (§18.8.18): 5 strategic placements — (a) Confirmation block, (b) AI Scout limit reached, (c) Chain Flow level 3 attempt (Partner+), (d) Matchmaker weekly digest (VIP+), (e) Deal Room document limit (1GB).
  3. Day 20 email: "Your trial ends in 10 days — here's what you'd keep on Partner" z usage recap (N searches, M introductions).
  4. Day 27 email: "Last 3 days — get 50% off as Founding Member" (§18.8.12 pricing page).
  5. Day 30 expiry: read-only mode (can log in, can't send requests, 30d grace), banner "Upgrade to resume".
- **Success criteria:**
  - Trial → Paid conversion rate: >25% (SESJA_10_A §1.2, §7.6 base target).
  - Founding Member selection among converted: >60% (SESJA_07 §B).
  - Annual vs monthly: >40% annual (annual_discount = 15% per §7.6).
  - First Partner (most common) upgrade median day: 20-25 (value moment accumulated).
- **Failure modes:**
  - Trial expired no upgrade → read-only 30d, after which account transitions to `status='canceled'`. GDPR erasure eligible after `canceled` + 30 days retention.
  - Payment failed post-upgrade → Stripe Smart Retry 3× over 7 days (§18.5 Scenario 3), email escalation, after 7 days → back to trial state.
- **Properties triggered:** Property 6 (subscription creation), Property 7 (upgrade proration), Property 23 (rate-limit mid-trial abuse).
- **Related screens:** §18.8.12 (pricing), §18.8.13 (upgrade/downgrade), §18.8.17 (settings), §18.8.18 (upgrade prompts).
- **Related sequence diagrams:** §18.5 (subscription payment).

#### 18.9.4. Journey J4 — Multi-Party Elite Deal (P3 Klaus, Elite tier)

- **Persona:** P3 (Corporate Buyer, Elite).
- **Goal:** Zorganizować multi-party deal room (procurement team: 1 principal + 2 observers-legal/technical + 1 external vendor principal) do pre-RFP discovery bez ujawniania confidentiality.
- **Preconditions:** Elite tier active, Trust Score ≥70, ≥5 Deal Rooms closed successful history.
- **Steps:**
  1. Identify vendor: AI Scout search z filtrami (country, category, Trust Score min) → shortlist 5-10.
  2. Trust Score deep dive per vendor (§7.1 full breakdown for Elite): 5 categories, history, confirmations per skill.
  3. Initiate direct connection (Elite tier: no Chain Flow needed; direct messaging allowed do Elite-to-Elite). Message intro + NDA upfront.
  4. Vendor accepts → Deal Room multi-party create (§12.5.2): Klaus invites legal ([email protected]) and CTO ([email protected]) as observers.
  5. NDA signing: Klaus signs mutual NDA (§7.3 + SESJA_08 §G template 1); vendor signs counterparty. Observers sign "Observer NDA" (limited access, §12.5.3 role matrix).
  6. DISCOVERY stage: vendor uploads technical spec (confidential), Klaus's CTO reviews (observer role — read + comment, no edit), legal redlines terms.
  7. PROPOSAL stage: vendor submits; Klaus's team uses consensus vote (§12.5.4 consensus rules: principals vote; observers advise) → accept/counter.
  8. Elite Vault (V1.1, noted as future) — na MVP używa standard encrypted storage §8.3.1; observers see only redacted views per RLS §4.6.2 `drm_observer_redacted`.
  9. Close WON → bilateral rating; G-BOSS Fee percentage variant (Enterprise tier — 5% flat, §7.6.10 V1.1 but accounted for in fee calculation).
- **Success criteria:**
  - Multi-party Deal Room created → first observer active comment within 48h: >80% Elite.
  - NDA sign time (principal): median <24h (Elite tier prioritizes speed).
  - Vendor proposal response time: median <5 days from PROPOSAL stage entry.
  - Close rate for multi-party Elite: ~30% (higher than single-party because pre-qualified via Trust Score).
- **Failure modes:**
  - Observer abuse (excessive access, shared externally) → detected via RLS audit log anomaly (Property 16) + Trust Score Category 5 penalty; observer removed from Deal Room.
  - Vendor Trust Score drops mid-deal (Category 2/4 penalty event) → notification to Klaus's principals, option to pause Deal Room.
  - Consensus deadlock (observers split decision) → escalation to external advisor (V1.1 mediation option); on MVP: principals' vote is final (§12.5.4).
- **Properties triggered:** Property 13 (deal room state), Property 15 (multi-party RLS enforcement), Property 16 (observer redaction), Property 4 (G-BOSS Fee).
- **Related screens:** §18.8.10 (introducer consent doesn't apply — direct), §18.8.11 (rating), §18.8.17 (settings for multi-seat V1.1 placeholder).
- **Related sequence diagrams:** §18.3 (deal room lifecycle), §18.8 (fee cascade).

#### 18.9.5. Journey J5 — Ghost Account Detection & Dispute (adversarial)

- **Persona:** System (operational SLO) + any user reporting.
- **Goal:** Wykryć konto "ghost" (nieaktywny >90 dni pomimo paid subscription lub suspicious activity pattern) i obsłużyć dispute od affected users.
- **Preconditions:** System runtime; user report OR automatic anomaly detection.
- **Steps (system POV):**
  1. Nightly cron `detect_ghost_accounts` (§13.8.x): query users WHERE last_login_at < now() − interval '90 days' AND user_subscriptions.status = 'active'.
  2. Automatic action: email warning "Your account will be suspended for inactivity in 14 days" + flag `users.inactivity_warning_at`.
  3. 14 days no login → `users.is_ghost_flagged = true`, subscription auto-pause (§7.6.3 pause flow), notification w dashboard (if returns).
  4. Separate flow: active user reports "User X ghosted my Chain Flow / Deal Room" → §12.0 Dispute filing w kategorii `ghosting`.
  5. Dispute panel selects evidence (message timestamps, session logs redacted per Property 26), panel vote (§12.0.6).
  6. Resolution: if confirmed ghost → Trust Score Category 4 penalty severe (−10 pts), flag w `users.dispute_ghost_count`; 3× strikes → permanent suspension.
- **Success criteria:**
  - Ghost detection false positive rate <5% (measured via appeal reversals).
  - Ghost resolution time median <10 days (from report to panel vote).
  - Post-resolution deterrent: re-offense rate <2% w 90 days.
- **Properties triggered:** Property 17 (ghost detection invariant), Property 19 (dispute panel selection), Property 26 (PII scrubbing w dispute evidence).
- **Related screens:** §18.8.17 Settings (inactivity warning banner), dispute UI (§12.0.8 frontend not detailed).
- **Related sequence diagrams:** §12.0 dispute flow.

### 18.12. User Stories catalog (EPIC-level, per SESJA_10_B §10.3)

> **Source:** SESJA_10_B §10.3 lines 737-2110 (9 EPICs, ~90 stories total with Given/When/Then acceptance criteria). Design.md **nie duplikuje pełnego treści storiesów** — są one częścią PM backlog (Jira/Linear) i ewoluują w trakcie sprintów. Sekcja dostarcza **EPIC → coverage mapping** dla: (a) PBT properties, (b) implementation tasks (tasks.md), (c) screens (§18.8), (d) journeys (§18.11). Zmiany w storiesach → PR do requirements.md; re-linking tu jest procesem weekly sprint review (§16.1).

**EPIC overview (9 EPICs, MVP-committed):**

| EPIC | Title | Stories count | Primary screens | Primary journeys | Primary properties | Primary tasks |
|------|-------|---------------|-----------------|-------------------|---------------------|----------------|
| **E1** | Authentication & Onboarding | 12 stories (registration wizard steps, OAuth variants, email verif, MFA setup, password reset) | §18.8.1-18.8.5 | J1 | P1, P2, P23 | Phase 1 tasks 5-8, 15-17 |
| **E2** | Subscription & Payments | 14 stories (plan selection, Stripe Checkout, 4 currencies, Founding Member, upgrade/downgrade/pause/cancel, retention offers, invoices) | §18.8.12, §18.8.13, §18.8.17 | J3 | P6, P7, P32 | Phase 1 tasks 20-29 |
| **E3** | Trust Score | 10 stories (view score, view history Elite, confirmations, ratings, adversarial detection triggers) | §18.8.6 | J1, J2 | P3, P4, P25 | Phase 2 tasks 40-45 |
| **E4** | Network & Connections | 13 stories (send/accept/decline, block, mutual view, search + filters, AI Scout query) | §18.8.5, §18.8.6, §18.8.7 | J1, J2 | P8, P9, P22 | Phase 2 tasks 35-39, 46-50 |
| **E5** | Chain Flow | 11 stories (initiate, forward/vouch/decline, bounty set, timeout, tracking UI, close + fee) | §18.8.9, §18.8.10 | J2 | P10, P11, P12 | Phase 4 tasks 70-78 |
| **E6** | Messaging | 7 stories (conversation list, send message, realtime delivery, mark read, block + unblock, quiet hours, messenger prefs VIP/Elite) | §18.8.7, §18.8.8 | J2, J4 | P18, P31 | Phase 3 tasks 60-66 |
| **E7** | Deal Rooms | 18 stories (create z 3 sources, invite, 6 stages transition, NDA sign, documents upload/download/delete, proposals, consensus voting, ratings, close, multi-party w V1.1) | §18.8.10, §18.8.11 | J2, J4 | P13, P14, P15, P16 | Phase 3 tasks 55-69 |
| **E8** | AI Agents (MVP subset) | 6 stories (Scout NL search, Scribe conversation summary, Translator 15 langs Elite, Shadow briefing VIP+, Matchmaker weekly digest VIP+, AI Guardian disclaimer) | embedded w §18.8.5, §18.8.10 | J1 (Scout), J2 (Shadow) | P20, P21, P27 | Phase 4 tasks 80-86 |
| **E9** | Notifications | 9 stories (notification types catalog, in-app bell, notification center, preferences per-type × channel, quiet hours, email digest) | §18.8.14, §18.8.15 | J1, J2, J3 | P19, P24 | Phase 1 tasks 30-32, Phase 5 tasks 88-90 |

**Acceptance Criteria pattern** (applicable to all stories):

```gherkin
Given <preconditions — user state, system state>
When <user action or system event>
Then <observable outcome in UI or DB>
And <side effects — notifications, events emitted>
And <non-functional — latency SLO, audit log entry>
```

**Example — E1.S3 (Email Verification)** — for reference (full list in requirements.md Sesja 10 §10.3):

```gherkin
Feature: Email verification during registration

Scenario: User verifies email within 24h
  Given User completed registration Step 1 (email "tomasz@example.pl" + password)
  And System sent verification email via Resend/SES (Property 2)
  When User clicks verification link within 24h
  Then users.email_verified_at is set to now() (within 1s)
  And UI redirects to Step 2 (ID Verification start)
  And analytics_events records 'email_verified' event
  And Notification "Email verified!" shown briefly in-app

Scenario: User verification link expired
  Given User completed registration 25h ago with email "tomasz@example.pl"
  And Verification link JWT has expired (24h TTL)
  When User clicks verification link
  Then UI shows "Verification link expired — request new one" with CTA [Resend Email]
  And Server does NOT set email_verified_at
  And Rate limit check (§5.3): if >5 resend requests in 1h → 429 Too Many Requests

Scenario: User attempts to resend verification email too often
  Given User requested verification email resend 1 time in last minute
  When User clicks [Resend Email] again within 60s
  Then UI shows "Please wait 60s before requesting another email"
  And CTA is disabled with countdown
```

**Full story inventory (90+ stories):** In requirements.md lines referring to SESJA_10_A §5 + SESJA_10_B §10.3. Each task in tasks.md references EPIC + story number for traceability — example: "Task 20. Subscription Checkout flow (E2.S5, E2.S6) per design §7.6 + §18.5".

---


## 19. TypeScript Type Definitions (wybrane, z `packages/shared-types`)

> **Scope note:** poniżej prezentujemy reprezentatywny podzbiór ~8 typów core domeny (User, Subscription, Connection, ChainFlow, DealRoom, Rating, TrustScore, CorrelationContext). **Pełny inwentarz liczy ~40 typów** (request/response envelope per endpoint, extended types dla notifications, AI agents, cold deals, referrals, disputes) w `packages/shared-types/src/`. Źródłem prawdy dla kompletnej listy jest SESJA_09 lines 7936-8758 — do transferu podczas Phase 2 implementation (monorepo scaffolding).
>
> **Conventions:** wszystkie typy Zod-validated, współdzielone frontend + backend + AI contract (`packages/ai-contract/`). Each domain entity ma parę `{Entity}` (TypeScript) + `{EntitySchema}` (Zod). API DTOs mają suffix `Input` / `Output` dla request / response.

```typescript
// packages/shared-types/src/user.ts
import { z } from 'zod';

export const SubscriptionTier = z.enum(['trial','member','partner','vip','elite']);
export type SubscriptionTier = z.infer<typeof SubscriptionTier>;

export const Currency = z.enum(['EUR','USD','GBP','PLN']);
export type Currency = z.infer<typeof Currency>;

export const Badge = z.enum(['TRIAL','NEWCOMER','BRONZE','SILVER','GOLD','PLATINUM','DIAMOND']);
export type Badge = z.infer<typeof Badge>;

export const UserSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  created_at: z.string().datetime(),
  last_login_at: z.string().datetime().nullable(),
  is_active: z.boolean(),
  is_suspended: z.boolean(),
});
export type User = z.infer<typeof UserSchema>;

export const UserProfileSchema = z.object({
  user_id: z.string().uuid(),
  first_name: z.string().min(1).max(100),
  last_name: z.string().min(1).max(100),
  display_name: z.string(),
  avatar_url: z.string().url().nullable(),
  headline: z.string().max(200).nullable(),
  bio: z.string().max(2000).nullable(),
  country_code: z.string().length(2).regex(/^[A-Z]{2}$/),
  city: z.string().nullable(),
  timezone: z.string(),
  languages: z.array(z.string()).min(1),
  looking_for: z.record(z.unknown()),
  can_offer: z.record(z.unknown()),
  preferred_language: z.string(),
  preferred_currency: Currency,
  profile_completeness: z.number().int().min(0).max(100),
});
export type UserProfile = z.infer<typeof UserProfileSchema>;

// packages/shared-types/src/trust-score.ts
export const TrustScoreBreakdown = z.object({
  user_id: z.string().uuid(),
  total_score: z.number().min(0).max(100),
  badge_level: Badge,
  categories: z.object({
    fundament:     z.object({ total: z.number().min(0).max(10), detail: z.record(z.number()) }),
    confirmations: z.object({ total: z.number().min(0).max(25), detail: z.record(z.number()) }),
    transactions:  z.object({ total: z.number().min(0).max(40), detail: z.record(z.number()) }),
    activity:      z.object({ total: z.number().min(0).max(15), detail: z.record(z.number()) }),
    bonuses:       z.object({ total: z.number().min(0).max(10), detail: z.record(z.number()) }),
  }),
  last_calculated_at: z.string().datetime(),
}).refine(
  (t) => Math.abs(t.total_score - Object.values(t.categories).reduce((a, c) => a + c.total, 0)) < 0.01,
  { message: 'total_score must equal sum of categories' }
);
export type TrustScoreBreakdown = z.infer<typeof TrustScoreBreakdown>;

// packages/shared-types/src/chain-flow.ts
export const ChainFlowStatus = z.enum(['initiated','in_progress','completed','declined','expired','cancelled']);
export const ChainStepStatus = z.enum(['pending','forwarded','declined','skipped','timeout','accepted']);
export const Endorsement = z.enum(['neutral','recommend','strongly_vouch']);
export const BountyTrigger = z.enum(['meeting','deal_room_created','deal_closed']);

export const ChainFlowSchema = z.object({
  id: z.string().uuid(),
  initiator_id: z.string().uuid(),
  target_id: z.string().uuid(),
  status: ChainFlowStatus,
  bounty_amount_cents: z.number().int().nonnegative(),
  bounty_currency: Currency,
  bounty_trigger: BountyTrigger,
  estimated_value_cents: z.number().int().nonnegative().nullable(),
  path_strategy: z.enum(['recommended','shortest','strongest','alternative']).nullable(),
  created_at: z.string().datetime(),
});
export type ChainFlow = z.infer<typeof ChainFlowSchema>;

// packages/shared-types/src/deal-room.ts
export const DealRoomStage = z.enum(['intro','nda','discovery','proposal','agreement','closed']);
export const DealRoomStatus = z.enum([
  'active','paused','closed_won','closed_lost','closed_cancelled','disputed','archived'
]);
export const ParticipantRole = z.enum(['creator','principal','team_member','introducer','observer']);

export const DealRoomSchema = z.object({
  id: z.string().uuid(),
  creator_id: z.string().uuid(),
  chain_flow_id: z.string().uuid().nullable(),
  source: z.enum(['chain_flow','direct','public_offer','cold_deal']),
  name: z.string().min(1).max(200),
  stage: DealRoomStage,
  status: DealRoomStatus,
  estimated_value_cents: z.number().int().nonnegative().nullable(),
  currency: Currency,
  nda_required: z.boolean(),
  storage_used_bytes: z.number().int().nonnegative(),
  storage_limit_bytes: z.number().int().positive(),
  created_at: z.string().datetime(),
}).refine(s => s.storage_used_bytes <= s.storage_limit_bytes,
  { message: 'storage_used_bytes cannot exceed storage_limit_bytes' });
export type DealRoom = z.infer<typeof DealRoomSchema>;

// packages/shared-types/src/api-error.ts
export const ApiError = z.object({
  error: z.object({
    code: z.string().regex(/^E\d{4}$/),
    message: z.string(),
    details: z.record(z.unknown()).optional(),
    correlation_id: z.string().uuid(),
    timestamp: z.string().datetime(),
  }),
});

// packages/shared-types/src/stage-transitions.ts
export const VALID_STAGE_TRANSITIONS: Record<DealRoomStage, DealRoomStage[]> = {
  intro:     ['nda', 'discovery'],
  nda:       ['discovery'],
  discovery: ['proposal'],
  proposal:  ['agreement'],
  agreement: ['closed'],
  closed:    [],
};
```

---


## 20. Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Na podstawie prework-u (§kontekst wewnętrzny), specyfikacja G-BOSS MVP zawiera dziesiątki acceptance criteria. Po redukcji redundancji (patrz uzasadnienie niżej) identyfikujemy **30 kluczowych właściwości uniwersalnych**, które system MUSI spełniać. Każda property jest testowalna property-based (lub w 4 przypadkach integration-testowana z mockami, gdy invariant dotyczy external service — oznaczone explicite).

**Uwaga dotycząca zastosowania PBT:** G-BOSS nie jest "pure function system" — to aplikacja rozproszona z wieloma efektami ubocznymi (DB, Neo4j, Stripe, AI). Niemniej **core logika domenowa** (Trust Score, bounty calculation, state machines, tier-gating, graph constraints, anti-gaming) to **czyste lub quasi-czyste funkcje**, idealne dla PBT. Integracje z zewnętrznymi serwisami (Stripe payouts, Onfido webhooks, GDPR SLA timings) testujemy **integration testami z mockami** — patrz §22 Testing Strategy.

### Property 1: Trust Score bounded invariant

*For any* user and any valid sequence of scoring events (confirmations, deals, penalties, recoveries, bonus updates), after applying any prefix of events, `0 ≤ trust_score ≤ 100` i `trust_score = sum(5 category totals)` z tolerancją 0.01.

**Validates: CP-2.1, CP-2.2, Requirements Sesja 2 §2.1-2.7**

### Property 2: Trust Score category isolation

*For any* penalty event directed at category X, only category X's total decreases (by `min(X_current, |delta|)`, floor 0); pozostałe kategorie pozostają niezmienione.

**Validates: CP-2.3, Requirements Sesja 2 §2.8**

### Property 3: Bonuses monotonicity

*For any* sequence of events, category `bonuses` nigdy nie spada w wyniku penalty (może spaść tylko przy utracie permanent badge, np. suspensja konta).

**Validates: CP-2.5, Requirements Sesja 2 §2.7**

### Property 4: People-First graph invariant

*For any* sekwencji operacji grafowych (add/remove connection, sync from Postgres), w każdym stabilnym stanie Neo4j: `count((n:Company)) = 0` oraz każda krawędź `CONNECTED_TO` łączy tylko węzły typu `User`.

**Validates: CP-1.1, CP-1.3, Requirements Sesja 1 §4**

### Property 5: Tier gating universal

*For any* chronionego endpointu `E` z `required_tier = T_req` i *for any* usera z `tier = T_user`: dostęp jest udzielony ↔ `rank(T_user) ≥ rank(T_req)`, gdzie `rank(trial)=0 < member=1 < partner=2 < vip=3 < elite=4`.

**Validates: CP-3.1, Requirements Sesja 1 §1.2.2**

### Property 6: One active subscription per user

*For any* stanu DB, dla każdego użytkownika `COUNT(user_subscriptions WHERE status IN ('trialing','active')) ≤ 1`.

**Validates: CP-3.3, CP-8.1, Requirements Sesja 7**

### Property 7: Deep Chain depth bounded by tier

*For any* requestu pathfinding z userem tier `T` i targetu, każda zwrócona ścieżka `P` ma `length(P) ≤ DEEP_CHAIN_DEPTH[T]`, gdzie `{trial:0, member:2, partner:3, vip:4, elite:5}`.

**Validates: CP-3.4, CP-4.1, Requirements Sesja 4 §1**

### Property 8: Deep Chain edge validity

*For any* zwróconej ścieżki `P`, każda krawędź `(a,b) ∈ P` odpowiada istniejącej, aktywnej relacji `CONNECTED_TO` w Neo4j (`a.is_active AND b.is_active AND edge.active`).

**Validates: CP-4.2, Requirements Sesja 4 §2**

### Property 9: Deep Chain blocked exclusion

*For any* użytkownika `U` z listą blocked users `B`, *for any* zwróconej ścieżki dla `U`: `nodes(path) ∩ B = ∅`.

**Validates: CP-4.3, CP-7.3, Requirements Sesja 3 Messenger Preferences**

### Property 10: Target not intermediary

*For any* chain flow `C` z target `T`, *for any* step `s ∈ C.steps`: `s.actor_id ≠ T` (target pojawia się tylko przy `status='accepted'` jako ostatni węzeł, nigdy jako forwarder).

**Validates: CP-4.4, CP-5.3, Requirements Sesja 4 §2 — "TARGET ≠ POŚREDNIK"**

### Property 11: Bounty distribution integrity

*For any* closed chain flow z bounty `B_total > 0` i niezerowej listy aktywnych pośredników `I = {i1, ..., iN}`:
`sum(share[i] for i in I) + gboss_fee = B_total` oraz `gboss_fee = floor(B_total × 0.10)` oraz `share[t] = 0 dla każdego t ∉ I` (w szczególności target).

**Validates: CP-5.1, CP-5.2, CP-5.3, CP-5.4, Requirements Sesja 4 §7**

### Property 12: Deal Room valid stage transition

*For any* sekwencji prób zmiany stage Deal Rooma, każda udana transition `s → s'` spełnia `s' ∈ VALID_TRANSITIONS[s]`, gdzie `{intro→[nda,discovery], nda→[discovery], discovery→[proposal], proposal→[agreement], agreement→[closed], closed→[]}`.

**Validates: CP-6.1, Requirements Sesja 5 §2**

### Property 13: Deal Room bilateral consent

*For any* stage change (poza INTRO→EXIT, które jest unilateral), wymaga `deal_room_decisions` z `status='approved'`, gdzie liczba voters z `vote='approve'` ≥ `required_approvals` (liczba Principals).

**Validates: CP-6.2, Requirements Sesja 5 §1**

### Property 14: Deal Room immutable history

*For any* wstawionej wiadomości (`deal_room_messages`) lub zdarzenia domenowego (`domain_events`), żaden `UPDATE` ani `DELETE` na tym wierszu nie może się powieść (trigger database-level).

**Validates: CP-6.4, AC-Immutable-Events-1, Requirements Sesja 5 §1**

### Property 15: Rating simultaneous reveal

*For any* pary ratings (A→B, B→A) w deal roomie: obie są `revealed_at IS NOT NULL` jednocześnie (gdy oba istnieją), LUB po 14 dniach (`NOW() - deal_rooms.closed_at > 14d`) każdy istniejący rating zostaje forcibly revealed. Przed reveal, `get_rating(room, user)` zwraca `[]`.

**Validates: CP-6.5, Requirements Sesja 5 §9**

### Property 16: Connection Double Opt-In round-trip

*For any* requestu połączenia od A do B: relacja jest widoczna jako `accepted` dla obu stron ↔ B wykonał `POST /connections/:id/accept`. Dla `declined`/`pending`, A nie widzi `accepted` state i B nie otrzymuje notification przy decline (silent decline).

**Validates: CP-7.1, CP-7.4, Requirements Sesja 3 §3**

### Property 17: Postgres-Neo4j connection sync (eventual)

*For any* connection `c` z `status='accepted'` w Postgres, w ciągu ≤ 30 sekund od commit, istnieje w Neo4j relacja `CONNECTED_TO` z `active=true` między `c.requester_id` a `c.addressee_id`.

**Validates: CP-7.2, Requirements Sesja 4 §8, Requirements Part X §X.3**

### Property 18: Anti-gaming limits

*For any* confirmera `C` w oknie rolling 30 dni: `COUNT(confirmations given by C) ≤ 10`, *for any* pary `(C, U)`: `COUNT(confirmations from C to U) ≤ 5`. Trial users: `COUNT(confirmations given) = 0`.

**Validates: CP-9.1, CP-9.2, CP-9.5, Requirements Sesja 2 §2.10**

### Property 19: Cold Deal tier hierarchy

*For any* cold deal od `initiator` (tier `T_i`) do `target` (tier `T_t`): akceptowalne tylko gdy `rank(T_t) ≤ rank(T_i)` oraz `T_i ≥ member`. Liczba `pending cold deals` per initiator ≤ 5, miesięczny limit per tier przestrzegany.

**Validates: CP-10.1, CP-10.2, CP-10.3, CP-10.4, Requirements Sesja 5 §10**

### Property 20: Password hashing format

*For any* inserted user credentials, `password_hash` ma format `$argon2id$v=19$m=...,t=...,p=...$salt$hash` (regex-weryfikowalny); bcrypt, plain, sha256 itp. są odrzucane przez pre-insert check.

**Validates: CP-11.1, Requirements Sesja 9 §5**

### Property 21: Valid stage constraint-enforced at DB level

*For any* kombinacji DML na `deal_rooms.stage`, transition pomiędzy wartościami które nie należą do `VALID_STAGE_TRANSITIONS` rzuca `SQLSTATE P0001` — zachowanie constraint musi być niezależne od kodu aplikacji (defense-in-depth).

**Validates: CP-6.1 z perspektywy DB**

### Property 22: Pricing arithmetic invariant

*For any* (tier, billing_period, discount_class), `price_paid_cents` wynika z formuły:
`base × (12 if annual else 1) × (0.85 if annual else 1.0) × (0.5 if founding else 0.8 if loyalty else 1.0)` (z zaokrągleniem do centa). 

**Validates: CP-8.3, Requirements Sesja 7 §1**

### Property 23: Outbox idempotency

*For any* `domain_event e` i dowolnego handlera `h` (Neo4j sync, Pinecone upsert, Trust Score recalc, notification, Stripe webhook dispatch): wielokrotne zastosowanie `h(e)` daje identyczny stan systemu. Formalnie: `h(h(s, e), e) = h(s, e)` dla dowolnego stanu `s`.

**Validates: CP-11.2, Requirements Part FF (exactly-once semantics), §9.1 architectural invariant**

### Property 24: RLS isolation (Deal Room participants)

*For any* dwóch użytkowników U1, U2 i Deal Rooma D, jeśli `U1 ∉ participants(D)`, to żaden SELECT zasobów Deal Rooma (`deal_room_messages`, `deal_room_documents`, `deal_room_decisions`, `deal_room_ratings`) wykonany pod tożsamością U1 nie zwraca wierszy dla D. Dodatkowo: *for any* U1 `role='introducer'` w D, SELECT `deal_room_messages` zwraca `∅` (introducer bez dostępu do treści per CP-6.7).

**Validates: CP-11.3, Requirements Sesja 5 §7 (Pośrednicy w Deal Room), §4.6 wzorzec RLS**

### Property 25: Session revocation honored

*For any* użytkownika U z `sessions.revoked_at IS NOT NULL` lub `users.is_suspended = true`, żaden chroniony endpoint NestJS nie zwraca 200 (zawsze 401 lub 403), nawet jeśli Supabase JWT jest jeszcze ważne.

**Validates: CP-11.4, §5.2.1 Session ownership matrix**

### Property 26: PII scrubbing in logs

*For any* log entry emitted przez API lub AI Service, payload log-u nie zawiera żadnej z wartości pasujących do PII patterns (email, PESEL, NIP, IBAN, phone, credit card number). Sprawdzane na syntetycznych payloadach generowanych przez Hypothesis z takimi wartościami w polach.

**Validates: CP-12.2, §13.1 PII scrubbing, §13.8 operational practice**

### Property 27: Founding counter race-free

*For any* sekwencji N concurrent prób conversion na paid tier (`founding_counter.current_count < 10000`): dokładnie `min(N, remaining_slots)` userów otrzymuje Pioneer/Founding badge, pozostali dostają standard pricing. Unique constraint `founding_members.badge_number` nigdy nie zostaje naruszony. Pierwsze 1000 `PIONEER`, 1001-10000 `FOUNDING`.

**Validates: CP-8.2, Requirements Sesja 7 §2 Founding Members**

### Property 28: Encrypted PII not leakable via SQL dump

*For any* kolumn zaklasyfikowanej jako "wysoce wrażliwe" (verification_result, bank_account_last4), `pg_dump` bez dostępu do KMS CMK produkuje output gdzie grep po patterns (PESEL 11-digit, IBAN, credit card) zwraca 0 matches. Test: insert syntetyczne wartości zawierające te patterns, dump bez klucza, assert nieobecność plaintext.

**Validates: CP-11.5, §8.3.1 sensitive field encryption**

### Property 29: GDPR erasure completeness

*For any* user U z approved erasure request na czas `T`: po `T + 30 dni`, w żadnym z systemów persistencji (Postgres tabele user-data, Neo4j User node, Pinecone vectors, S3 documents, domain_events payload) nie istnieje rekord identyfikujący U po PII. Anonymized records (gdzie legal basis legitimate interest) NIE mogą być re-identyfikowane bez dostępu do zewnętrznych danych.

**Validates: CP-12.1, §8.11 GDPR erasure cascades, Requirements Sesja 8 GDPR**

### Property 30: Dispute panel independence

*For any* dispute D z panel członkami `M = {m1, m2, m3}`: (a) żaden m ∈ M nie jest connected (1st-degree w Neo4j) do filer ani counterparty, (b) żaden m ∈ M nie był uczestnikiem Deal Room z filer ani counterparty, (c) każdy m ma `trust_score ≥ 90 AND tier = 'elite' AND is_active = true`, (d) co najmniej jeden m jest G-BOSS staff (neutral observer).

**Validates: §12.0.6 dispute resolution, Requirements Sesja 5 §12**

### Property 31: Shadow Agent source citation integrity

*For any* wywołania Shadow Agent (§6.7.1) zwracającego fact/data-point `f` o firmie lub osobie: `f` ma non-null `source_url`, `source_domain ∈ whitelist` (approved legal sources per §6.7.1), `scraped_at IS NOT NULL`, oraz `scraped_at > NOW() - freshness_ttl[source_domain]`. Odpowiedź z `source = null` lub source poza whitelistą jest odrzucana przez AI Guardian (§6.12) przed return do usera. Formalnie: *for any* `f ∈ shadow_response.facts`: `f.source_url ≠ null ∧ domain(f.source_url) ∈ SHADOW_WHITELIST ∧ f.scraped_at > NOW() - ttl(domain(f.source_url))`.

**Validates: §6.7.1 Shadow Agent legal whitelist, §6.12 AI Guardian citation check, Requirements Sesja 6 §C**

### Property 32: Cross-provider document deduplication

*For any* dwóch kont `U1 ≠ U2` którym zakończono Identity Verification (§8.12) w **dowolnej** kombinacji providerów (Onfido, Veriff, Sumsub, IDnow): ich znormalizowane document-hashes są rozłączne. Formalnie: niech `H(u) = {sha256(normalize(doc.id_number), doc.country, doc.doc_type) | doc ∈ verified_documents(u)}`; wówczas `H(U1) ∩ H(U2) = ∅`. Violation → pre-insert check rzuca `E2031: DUPLICATE_IDENTITY` i verifikacja U2 kończy się `rejected_duplicate` niezależnie od sukcesu u providera.

**Validates: §8.12.1 Transaction Capacity anti-multi-account, §7.1.1 Sybil defense (wzmocnienie P27), Requirements Sesja 1 §B.ID Verification**

### Property 34: AI abuse L4 response determinism

*For any* usera U i sekwencji zdarzeń prowadzących do zaklasyfikowania jego działań jako L4 abuse (§6.10): zastosowana kara `penalty(U, events)` jest deterministyczna względem `(U.abuse_history_state, event_types, event_counts)` — nie zależy od timingu, node instance, ani kolejności retriev z kolejki. Dwie niezależne egzekucje abuse-detection na tym samym stanie produkują identyczne: `(trust_score_delta, feature_suspensions, account_action)`. Implementacja: abuse handler używa database-level lock na `users.id` + idempotency key `(user_id, abuse_rule_version, event_batch_hash)`.

**Validates: §6.10 AI abuse prevention 4-tier model, §7.1.4 Trust Score recovery, Requirements Sesja 6 §J**

### Uzasadnienie redukcji (property reflection)

Powyższe 33 property (numeracja P1-P30 + P31, P32, P34; P33 celowo pominięte — duplikowałoby P27) po zastosowaniu następujących zasad redukcji:

**Post-Batch 2 extensions (P31, P32, P34):** dodane po ponownym review sesji 06-10 które ujawniły 3 invariants niepokryte przez P1-P30:
- **P31** — Shadow Agent może produkować fakty o osobach/firmach; bez invariant na source/whitelist/freshness stanowi **legal risk** (GDPR, libel) + data quality risk. Enforcowane w AI Guardian.
- **P32** — Anti-multi-account (część Property 27 Founding) wymaga **cross-provider** dedup (user próbuje Onfido → rejected → Sumsub z tymi samymi dokumentami → musi być też rejected). Bez P32 Sybil defense ma lukę.
- **P34** — AI abuse 4-tier response (§6.10) musi być deterministyczne żeby uniknąć race conditions przy concurrent abuse events i żeby penalty był audytowalny. Bez determinism — ten sam attack może produkować różne kary zależnie od timingu.

**Original redukcje z P1-P30:**

1. **CP-4.1 ≡ CP-3.4** (Deep Chain depth) → połączone w Property 7.
2. **CP-6.6 ⊂ CP-3.2** (Trial restrictions) → Trial ograniczenia w Deal Roomach pokryte przez **Property 5** (tier gating ogólne). **UWAGA (update per PROP-7.1):** Trial MOŻE być invited party w Deal Room (read-only semantic — može czytać, pisać messages, sign NDA, upload docs jeśli participant z proper permissions), ale NIE MOŻE create/close/vote/rate/dispute (te są tier-guarded per §7.3.0). Property 5 enforcement pokrywa wszystkie tier-guarded actions.
3. **CP-8.1 ≡ CP-3.3** (one active subscription) → Property 6.
4. **CP-9.5 ⊂ CP-3.2** (Trial confirmations=0) → wchłonięte w Property 18.
5. **CP-4.4 + CP-5.3** (target ∉ intermediaries) → rozdzielone celowo na Property 10 (chain flow state) i Property 11 (bounty shares) — różne invariants kosztem niewielkiej duplikacji, ale każda testuje inną warstwę.
6. **GDPR timing properties (export 24h, deletion 30d, retention years)** → **INTEGRATION / EXAMPLE** (nie PROPERTY), bo: (a) testowanie 100 iteracji nie zwiększa confidence, (b) cost-effective jako end-to-end smoke test z timeout, (c) retention lat trudno symulować bez time-travel.
7. **Business KPI z REQ Sesja 10 §2** (2000 users, €100k MRR, 50% conversion) → nie są acceptance criteria kodu; to cele biznesowe mierzone post-launch.
8. **JWT exp claim = iat + 15m** → example test (exact equality, nie varies z inputem).

---

## 21. Error Handling

Zasada: **fail fast, fail loud, never swallow silently**. Każdy błąd ma numer, korelację i kontekst.

### 21.1. Warstwy obsługi błędów

1. **Walidacja wejścia (Zod/Pydantic)** — odrzucenie na granicy, `E4001`, zwraca listę naruszeń per field.
2. **Walidacja biznesowa** (tier gating, RLS, ownership) — `E2001-E2999`, no silent drop.
3. **Błędy zewnętrzne** (Stripe, Onfido, OpenAI) — circuit breaker + retry (3x exponential backoff) + fallback gdzie jest (cache AI, manual verification queue), `E7xxx` po wyczerpaniu retries.
4. **Błędy serwera** — log do Sentry z correlation_id, zwróć `E9001` z `correlation_id`, nigdy nie ujawniaj stack trace.

### 21.2. Global exception filter (NestJS)

```typescript
// apps/api/src/common/filters/http-exception.filter.ts
@Catch()
export class GlobalExceptionFilter implements ExceptionFilter {
  catch(exception: unknown, host: ArgumentsHost) {
    const ctx = host.switchToHttp();
    const response = ctx.getResponse<Response>();
    const request = ctx.getRequest<Request>();
    const correlationId = request.headers['x-correlation-id'] || uuid();

    const { status, code, message, details } = this.mapException(exception);

    // Log z pełnym kontekstem
    this.logger.error({
      event: 'exception',
      code, status,
      correlation_id: correlationId,
      user_id: request.user?.id,
      path: request.url,
      method: request.method,
      message: exception instanceof Error ? exception.message : String(exception),
      stack: exception instanceof Error ? exception.stack : undefined,
    });

    response.status(status).json({
      error: {
        code,
        message,
        details,
        correlation_id: correlationId,
        timestamp: new Date().toISOString(),
      },
    });
  }
}
```

### 21.3. Retry & Dead Letter Queue

- **Webhooks (Stripe, Onfido):** 5 prób z backoff 1s→60s. Po wyczerpaniu → `failed_webhooks` table + Sentry alert.
- **Event handlers (outbox):** 3 próby z backoff. Po wyczerpaniu → `failed_events` + P2 alert.
- **Stripe Connect transfer:** 3 próby → `bounty_obligations.status='failed'` + manual review (P1 alert bo są to pieniądze).

### 21.4. User-facing error UX

- Błędy walidacji — inline przy polach formularza.
- Błędy tier gating — modal z zachętą do upgrade + CTA `/upgrade`.
- Rate limit — toast "Zbyt wiele prób, odczekaj X sekund".
- 500 errors — generic "Coś poszło nie tak. Spróbuj ponownie za chwilę." + correlation ID do kopiowania dla support.

---

## 22. Testing Strategy

### 22.1. Piramida testów

```
          ┌────────────────────────┐
          │  E2E (Playwright)      │  ~10%  — krytyczne user journeys
          │    (staging env)       │
          └────────────────────────┘
         ┌──────────────────────────┐
         │   Integration tests       │  ~25%  — module + DB + Redis, real Postgres
         │     (testcontainers)      │
         └──────────────────────────┘
        ┌───────────────────────────────┐
        │   Property-based + Unit tests  │  ~65%  — pure functions, state machines, invariants
        │   (Hypothesis / fast-check)     │
        └───────────────────────────────┘
```

**Coverage target:** 70%+ dla MVP (per REQ Sesja 10 §9), 85%+ dla modułów krytycznych (trust-score, chain-flow, deal-rooms, bounty).

### 22.2. Property-Based Testing framework

**Python (AI Service + Trust Score worker):** **Hypothesis** 6.x.
- Bogate strategie (`st.text()`, `st.lists()`, `st.composite` dla custom domain types).
- Shrinking automatyczny → minimalne counterexample.
- Database of failing examples — regression protection.

**TypeScript (API + Frontend):** **fast-check** 3.x.
- Arbitraries dla UUID, daty, enum, structured types (z Zod schemas via `fast-check-io-ts` lub custom).
- Shrinking.
- Async property support.

**Tagging convention** (per REQ instruction):
```python
# apps/ai-service/tests/test_trust_score_pbt.py
from hypothesis import given, strategies as st

# Feature: g-boss-mvp, Property 1: Trust Score bounded invariant
@given(events=st.lists(trust_events_strategy(), min_size=0, max_size=100))
def test_property_1_trust_score_bounded(events):
    state = TrustScoreState.initial(user_id=USER)
    for event in events:
        state = state.apply(event)
        assert 0 <= state.total_score <= 100
        assert abs(state.total_score - sum(c.total for c in state.categories.values())) < 0.01
```

```typescript
// apps/api/src/modules/chain-flow/chain-flow.bounty.pbt.spec.ts
import fc from 'fast-check';

// Feature: g-boss-mvp, Property 11: Bounty distribution integrity
test.prop([bountyFlowArb()])('sum(shares) + fee = total, fee = 10%', (flow) => {
  const shares = calculateBountyShares(flow);
  const total = Object.values(shares.intermediaries).reduce((a, b) => a + b, 0);
  expect(total + shares.gboss_fee_cents).toBe(flow.bounty_amount_cents);
  expect(shares.gboss_fee_cents).toBe(Math.floor(flow.bounty_amount_cents * 0.10));
  expect(shares.intermediaries[flow.target_id]).toBeUndefined();
});
```

### 22.3. Konfiguracja PBT

- **Min 100 iteracji per test** (per workflow wymaganie).
- CI: PBT odpalane w osobnym stage `test:pbt` (nightly w pełnej konfiguracji z 500 iteracji + shrinking timeout 10min).
- Developer: `pnpm turbo run test:pbt` lokalnie dla dotkniętych modułów.
- Failing examples zapisywane do `.hypothesis/examples/` (Python) / `fast-check-examples.json` (TS) — commit do repo, zapobiega regresjom.

### 22.4. Integration tests — kluczowe scenariusze

- **Registration + ID verification webhook** (Onfido mock) → Trust Score +5 applied.
- **Connection accept** → Neo4j sync within 30s (retry loop in test).
- **Chain Flow end-to-end** → forward×3 → target accept → bounty_obligations created → Stripe transfer mocked.
- **Deal Room saga** → close WON → ratings 14-day window → fee paid → transfers paid → archive.
- **RLS enforcement** — pod różnymi user contexts próbujemy access, sprawdzamy deny/allow.
- **Stripe webhook replay** — idempotency (ten sam event ID dwukrotnie → ten sam state).

### 22.5. E2E (Playwright) — must-haves

1. **Registration → verification → profile → trial dashboard** (happy path).
2. **Login → search → send connection → accept → messaging**.
3. **Create Deal Room → invite → stages → close → rate**.
4. **Subscription upgrade (Stripe test mode)**.
5. **Chain Flow: init → forward × 2 → target accept → bounty distribution**.

### 22.6. Mutation testing (V1.1)

- Stryker (TS) / mutmut (Python) uruchamiane kwartalnie na modułach core (trust-score, chain-flow, deal-rooms).
- Target: mutation score > 70% dla krytycznych modułów.

### 22.7. Load testing

- k6 scenarios (staging):
  - Login burst: 100 concurrent for 60s.
  - Search: 500 RPS sustained 10 min.
  - Deep Chain pathfinding: 100 concurrent searches.
- Baseline przed każdym release tag, alert przy regression > 10%.

### 22.8. Security testing

- **Semgrep** + **CodeQL** w CI (GitHub Actions).
- **Dependency audit** (pnpm audit, pip-audit) — blok CI przy high/critical.
- **Penetration test** — external vendor raz przed soft launch, potem kwartalnie.
- **RLS policy fuzzing** — test PBT dla każdej polityki (patrz Property 5 + 9 + dedicated suite).

---

## 23. Podsumowanie i kluczowe ryzyka

### 23.1. Co MVP V1.0 dostarcza

1. **Zero-Ghost onboarding** z email verification + manual ID review (Onfido w V1.1).
2. **Trust Score v3.0** (5 kategorii, 100 pkt, anti-gaming, recovery).
3. **Deep Chain** do 5 poziomów z tier-based limits + Neo4j pathfinding.
4. **Chain Flow** z bounty distribution via Stripe Connect.
5. **Deal Rooms** 6-stage z bilateralną zgodą, immutable history, simultaneous rating reveal.
6. **4-tier subscription** (Stripe) + Founding Members program.
7. **AI Scout + AI Scribe** z cost controls i AI Guardian safety layer.
8. **Cold Deal** system z tier hierarchy.
9. **Real-time messaging** + notifications (in-app + email).
10. **GDPR compliance** (consent, DSR flows, retention).

### 23.2. Top 10 ryzyk wykonawczych

1. **Scope creep** — wymagania zawierają 26 sekcji PART-y z feature'ami post-MVP. Dyscyplina: **patrz §16 — wszystko poza V1.0 jest STOP LINE**.
2. **AI costs eskalacja** — semantic cache + 6 warstw kosztów (§6.4) to **must-have** od dnia 1, nie optymalizacja.
3. **RLS edge cases** — introducer access patterns w Deal Room są subtle; dedykowane PBT dla każdej polityki (Property 24).
4. **Stripe Connect onboarding UX** — pośrednicy muszą wypełnić KYC Express przed payout; stopuje bounty flow. Mitigation: prompt przy pierwszym bounty earned + ADR-021.
5. **Neo4j sync consistency** — eventual 30s, ale przy pikach ruchu może się rozjechać. Reconciliation job codziennie + metryka `neo4j_sync_lag_seconds` z alertem.
6. **Onfido/Veriff webhook reliability** — webhook fail może pozostawić usera w `pending` na długo. Mitigation: `verification_poll_job` co 6h jako fallback dla webhooks.
7. **Lambda cold start dla AI Service** — Python + LangChain + SDK = 2-4s cold start; SLO p95 <3s zagrożony. Mitigation: provisioned concurrency 2 instances dla Scout (~$20/mo), ADR-003 + §6.8.
8. **Neo4j Aura cost escalation** — przy 10k users × 500 connections = 5M edges, pamięć może wybuchnąć. Mitigation: graph archiving (§7.2.1) + ad-hoc monitoring.
9. **Immutable history + GDPR erasure konflikt** — Property 14 mówi immutable, §8.11 wymaga erasure. Tombstone pattern explicite w §8.11 rozwiązuje, ale **wymaga dyscypliny** w implementacji deal_room_messages.
10. **Stripe Connect restricted account** — user blocked by Stripe (sanctions, fraud signal) po pierwszym bounty. Mitigation: retry 3× + manual review queue + user comms "oczekujemy na wyjaśnienie od Stripe" bez ujawniania szczegółów (Stripe ToS).

### 23.3. Known limitations (MVP V1.0)

Znane ograniczenia które **akceptujemy świadomie** w MVP V1.0:

- **Trust Score read-your-writes nie gwarantowane** — po confirmation, user X może przez ~30s widzieć stary score (eventually consistent przez Redis cache + event debounce). UX: banner "Updating..." gdy lag detected.
- **Deep Chain shortestPath nie uwzględnia trust weighting** — MVP zwraca shortest/recommended/strongest wg prostego path_strength scoringu. AI-optimized paths dla Elite pojawiają się w V2.
- **Stripe Connect onboarding lag** — pierwszy payout po Stripe Express onboarding ma 3-7 dni lag (limit Stripe dla new accounts). Komunikowane w UI.
- **Founding counter race condition edge case** — DB row lock minimizuje, ale teoretycznie Stripe Checkout session może się zużyć bez sukcesu (user anuluje) → slot "zużyty" przez 24h przed reclaim. Mitigation: nightly reclaim job dla expired sessions.
- **Neo4j Community License** — Aura Professional ma ograniczenia clustering w V1.0; multi-region read replicas dopiero w V1.1.
- **AI agents tylko po angielsku** (system prompts) — user może pisać w innych językach, ale output agenta w English dla MVP. V1.1: multilingual prompts.
- **Brak mobile apps** — MVP PWA. Native iOS/Android w V2.
- **Dispute Resolution manual mediator** — MVP ma staff mediatora bez AI-assisted investigation. AI dispute resolution w V2.
- **Backup restore untested in production scale** — kwartalna próba z test DB, ale pełne production-scale restore nie przetestowane dopóki DB <100GB. Chaos drill dopiero w V1.1.
- **SOC 2 Type II** — formalna certyfikacja post-MVP (18-24 miesiące po launch). MVP implementuje techniczne kontrole odpowiadające kryteriom SOC 2 Security + Availability (audit trail §9, encryption §8.3/§8.3.1, RLS §4.6/§8.2, access review przez SessionGuard §5.2.1), ale formalna certyfikacja wymaga 12-miesięcznego audit period — nie do zrobienia przed Series A.
- **Multi-account detection** — MVP polega na ID verification deduplication + email/phone uniqueness + payment fingerprint (§7.1.1 nowa klasa "Multi-account single human"). Behavioral fingerprinting (device + IP + timing patterns) dopiero w V1.1. Acceptable residual risk: ≤2%.
- **Content moderation** — MVP ma manual review z 48h SLA (§13.9). Automated LLM-based classifier → V1.1.

### 23.3a. Out of design scope (operational / business-plan concerns)

Requirements zawierają PART-y które świadomie **nie są** pokryte w tym design document, bo to **operational, HR, legal lub business-plan** concerns — nie architektura techniczna. Są referenced w requirements jako kontekst, ale należą do innych artefaktów:

| Requirements PART | Dlaczego poza design scope | Gdzie należy |
|-------------------|----------------------------|--------------|
| PART GG (Onboarding Concierge Elite/VIP) | White-glove service ops, CS playbooks | Customer Success playbook (osobny dokument) |
| PART HH (Competitive Intelligence) | Marketing/business intelligence | Business plan |
| PART KK (Cultural UX Adaptation) | i18n strategy operational + content (MVP: PL/EN only; V1.1: DE/FR; V2: ES/IT/CZ) | i18n content plan |
| PART NN (Vision 2030) | 5-year business plan, IPO path | Investor deck / strategy doc |
| PART OO (Trademark + Patent Strategy) | Legal / IP protection | Legal playbook |
| PART PP (Revenue Recognition) | Accounting / CFO concerns (Stripe + księgowość) | Financial ops doc |
| PART QQ (Team Scaling) | HR / org design | Hiring plan |
| PART RR (Product Management Ops) | Product ops (backlog, roadmap, user research) | PM playbook |
| PART SS (R&D Budget) | Finance allocation | Financial ops doc |
| PART UU (Sales Enablement) | Sales ops (playbooks, ROI calculators) | Sales playbook |
| PART WW (Long-term Vision Beyond V3) | Business plan 10+ lat | Strategy doc |

**Wniosek trace-ability:** design pokrywa ~27/39 jednostek wymagań explicite (Sesje 1-10 tech + PART X/Y/EE/FF/VV/XX/YY/ZZ z jawnymi tagami wersji + PROP-5/7/15/16/20/21/22/30 jako konkretne feature designs). PART AA/BB/CC/DD/LL/MM/II/JJ implementowane **merytorycznie** w §13 (Observability), §8 (Security), §10 (Infrastructure), §14/§15 (Data Pipeline, Multi-Region V1.1+) — **bez explicit "PART AA" tagów**, ale ich zawartość jest pokryta. Pozostałe 12/39 to non-design concerns udokumentowane wyżej (GG/HH/KK/NN/OO/PP/QQ/RR/SS/UU/WW + z PART YY tylko PROP-1,2,3,4,6,8-14,23,26,28 → V1.1/V2, szczegóły w PART YY samodzielnie serwują jako design docs dla future versions).

**PROP coverage matrix (explicit MVP V1.0 vs deferred):**

| PROP | Title | MVP V1.0 | Design section | Rationale |
|------|-------|----------|----------------|-----------|
| PROP-1 | Deal Intelligence (AI learning) | ❌ (data collection only) | §14 (V1.1+ data pipeline) | Needs 500+ closed deals for ML models |
| PROP-2 | Reputation Portability | 🟡 partial (public QR + profile link) | §7.7 (QR), §2.8 scope matrix (future embeds V1.1) | Email widget + website embed V1.1 |
| PROP-3 | Industry Benchmark Reports | ❌ | §14 V1.1+ | Requires 6 mies data |
| PROP-4 | Warm Intro Marketplace | ❌ | — | V1.1 per requirements §2.8 |
| PROP-5 | Industry Deal Room Checklists | ✅ 3 templates | §7.3.1h | Manufacturing/SaaS/Consulting hardcoded MVP, marketplace V1.1 |
| PROP-6 | Event Mode | ❌ (QR standalone only, without event context) | §7.7 QR | Full Event Mode V1.1 |
| PROP-7.1 | Trial → Deal Room invited party | ✅ | §7.3.0 | MUST HAVE — updated spec |
| PROP-7.2 | Basic Bounty MVP V1.0 | ✅ | §7.5, §4.2 MIGRATION 006 | Already covered (pre-existing) |
| PROP-7.3 | QR Quick Connect | ✅ | §7.7 | MUST HAVE |
| PROP-7.4 | Company Aggregate Page | ❌ | — | V1.1 |
| PROP-8 through PROP-14 | Various growth/UX features | ❌ | — | V1.1 or V2 per requirements |
| PROP-15 | Endorsement Levels (4-tier) | ✅ | §7.1.5 | MUST HAVE — replaces old 3-level system |
| PROP-16 | Deal Room Milestones + Celebrations | ✅ | §7.3.1g | MUST HAVE — MVP ships Stage transitions + Deal closure celebration + Progress indicators; milestone badges V1.1 |
| PROP-20 | Surplus Capacity Marketplace | ❌ | §12.3 (V1.1 design ready) | V1.1 |
| PROP-21 | RFQ System | ❌ | §12.2 (V1.1 design ready) | V1.1 |
| PROP-22 | Supplier Scorecard | ❌ | §12.4 (V1.1 design ready) | V1.1 (needs deal data) |
| PROP-23 | Industry War Rooms | ❌ | §12.5 (V2.0 design placeholder) | V2.0 |
| PROP-26 | Tender/Government Contracts | ❌ | — | V2.0+ (vertical expansion) |
| PROP-28 | Deal Room Time Machine | ❌ | — | V2 (historical replay) |
| PROP-30 | ESG Tracking / Green Deals | ❌ | §12.6 (V2.0 design placeholder) | V2.0 |

**Coverage totals:**
- MVP V1.0 must-have PROPs covered: 6/7 explicit PROPs (PROP-5, PROP-7.1, PROP-7.3, PROP-15, PROP-16 + PROP-7.2 pre-existing; PROP-7.4 → V1.1)
- V1.1 design placeholders present: PROP-20, 21, 22 w §12
- V2.0 design placeholders present: PROP-23, 30 w §12
- Explicit out-of-scope (no design): PROP-1, 3, 4, 6, 8-14, 26, 28 (deferred, documented in requirements as V1.1/V2 standalone)

### 23.4. Next steps po akceptacji designu

1. Utworzenie `tasks.md` w kolejnym kroku workflow (20 tygodni → ~40-60 top-level tasks z podzadaniami).
2. ADR-001…ADR-023 w `docs/adr/` (już zdefiniowane w §17).
3. Terraform bootstrap (dev env) — Week 0.
4. Setup CI + staging — Week 1.
5. Start Phase 1: FOUNDATION — Week 1.

---

## 24. Launch Readiness Checklist (per SESJA_10_A §12)

> **Source:** SESJA_10_A §12 LAUNCH CHECKLIST + SESJA_10_B §10.6 Claude Code Implementation Brief. **Brakowało w poprzednich iteracjach** — dodane w Batch 3 deep review.
>
> **Purpose:** T-minus checklist od T-4 tygodnie do T-day, ownership + Done Definition per item. Blokuje soft launch jeśli P0 items incomplete. Używane przez CTO + PM w weekly pre-launch sync (§16.1).

### 24.1. T-4 weeks — Foundation verification

**P0 (blocking):**
- [ ] All 30 Properties have ≥1 passing PBT test (CI `turbo run test:pbt` green) — owner: TDD-guide
- [ ] Coverage ≥70% overall, ≥85% on critical modules (auth, trust-score, deal-rooms, chain-flow, disputes, outbox) — owner: QA
- [ ] All 23 ADR files written + approved — owner: Architect
- [ ] All 11 Runbooks drafted + validated via tabletop exercise — owner: SRE
- [ ] All 18 migrations applied cleanly on fresh Postgres + rollback tested — owner: DBA
- [ ] RLS enabled na wszystkich tabelach user-data (count = count per §4.6.2) — owner: Security

**P1 (soft blocking — can launch if documented waivers):**
- [ ] Load test: 1000 concurrent users sustained 10min, all endpoints meet p95 budget per §13.10 — owner: SRE
- [ ] Security audit external (pentest basic) — owner: Security + external firm
- [ ] Accessibility audit (WCAG 2.1 AA, axe-core + manual keyboard) passed na 10 critical screens per §8.19 — owner: Frontend

### 24.2. T-3 weeks — External integrations hardening

**P0:**
- [ ] Stripe Live mode enabled + test purchase completed (real €1 charged + refunded) — owner: Billing dev
- [ ] Stripe webhooks signed correctly (signature verification passing) + idempotency confirmed via duplicate event test — owner: Billing dev
- [ ] Stripe Connect onboarding tested end-to-end (intermediary completes KYC, receives €0.50 test payout) — owner: Billing dev
- [ ] Onfido + Veriff production accounts active + one real verification completed per provider — owner: Verification dev
- [ ] OpenAI production API key + usage limits configured ($500/day hard cap w `ai_rate_limits`) — owner: AI dev
- [ ] Resend/SES production domain verified (SPF/DKIM/DMARC pass) + bounce/complaint handlers tested — owner: DevOps

### 24.3. T-2 weeks — Observability & operations

**P0:**
- [ ] Datadog dashboards live (APM, logs, metrics) z alertingiem do PagerDuty — owner: SRE
- [ ] Sentry projects (web, api, ai-service) receiving errors + Slack notifications configured — owner: SRE
- [ ] Status page (`status.g-boss.com`) live + auto-incident creation from Datadog — owner: SRE
- [ ] PagerDuty on-call schedule configured (2 engineers + 1 manager escalation) — owner: Engineering Manager
- [ ] Runbook links w Datadog alerts (each alert → specific runbook URL) — owner: SRE

**P1:**
- [ ] Log retention 30 dni configured (Datadog) + PII scrubbing verified (Property 26 test na prod logs) — owner: SRE
- [ ] Backup schedule active (Supabase daily snapshots + point-in-time recovery enabled) + restore dry-run completed — owner: DBA

### 24.4. T-1 week — Legal & compliance final

**P0:**
- [ ] ToS, Privacy Policy, Cookie Policy, Acceptable Use — finalne wersje (PL + EN) approved by legal counsel (Polish lawyer) — owner: Legal
- [ ] 3 NDA templates approved by legal counsel — owner: Legal
- [ ] DPAs signed z wszystkimi sub-processorami (Supabase, Stripe, OpenAI, Onfido, Veriff, AWS, Datadog, Sentry, Resend) — owner: Legal
- [ ] UODO notification filed (jeśli wymagana) — owner: DPO
- [ ] Cookie banner (§8.10.1) live + consent recorded w `user_consents` — owner: Frontend
- [ ] GDPR data export endpoint tested (real user → receives ZIP z wszystkimi data within 24h) — owner: GDPR dev

**P1:**
- [ ] Privacy Policy version 1.0 seed row w `legal_documents` z proper version + effective_date — owner: Legal
- [ ] DPO email (dpo@g-boss.com) monitored + response SLA 5 business days documented — owner: DPO

### 24.5. T-3 days — Content & seed data

**P0:**
- [ ] Business categories seeded (min 50 verticals × PL + EN names) — owner: PM
- [ ] Subscription plans seeded (5 tiers × 2 periods × 4 currencies = 40 rows) with Stripe Product/Price IDs mapped — owner: Billing dev
- [ ] Founding counter reset to 0, capacity 10 000 — owner: Billing dev
- [ ] Dispute panel candidate pool seeded (min 10 Elite-tier staff accounts marked `is_panel_eligible = true`) — owner: Ops
- [ ] NDA templates seeded (3 rows: Mutual / One-way / Multi-party) — owner: Legal

**P1:**
- [ ] 20-30 seed business categories translated to PL (manufacturing, tech, services) — owner: PM + PL translator
- [ ] Initial invitation codes generated (100 codes dla soft launch) — owner: Ops

### 24.6. T-1 day — Final smoke tests

**P0:**
- [ ] Full E2E test suite green on production environment (not just staging) — owner: QA
- [ ] Health check endpoints all green (`/health` na wszystkich services) — owner: SRE
- [ ] DNS cutover complete (`g-boss.com` → Vercel, `api.g-boss.com` → Railway, `status.g-boss.com` → statuspage) — owner: DevOps
- [ ] SSL certificates valid for all domains (30+ days to expiry) — owner: DevOps
- [ ] CDN (Cloudflare) cache rules live + WAF active — owner: DevOps
- [ ] Feature flags configured: `soft_launch_mode=true`, `innovation_zone_enabled=false`, `ai_scout_enabled=true` — owner: PM

### 24.7. T-0 — Launch day

**Sequence (kolejność matters):**

1. **T-0 06:00 Warsaw** — CTO + SRE on call, war room Slack channel `#launch-g-boss-v1` opened
2. **T-0 07:00** — Final migration apply (if any delta from T-1) via CI blue-green
3. **T-0 08:00** — Founders → manually send first 10 invitation codes (test cohort)
4. **T-0 08:30** — Monitor: wait for first 10 registrations + verify verification flow end-to-end
5. **T-0 10:00** — If 10/10 green: send next 40 invitation codes
6. **T-0 12:00** — Public "soft launch" tweet from founders' accounts
7. **T-0 14:00** — Monitor: error rate, p95 latency, Stripe webhook delivery, AI cost rate
8. **T-0 17:00** — Daily debrief meeting: go/no-go for tomorrow expansion to 100 users

**Go/No-Go gates (T-0 evening):**
- Error rate <2% per endpoint? GO : NO-GO
- p95 latency within budget per §13.10? GO : NO-GO
- AI daily spend <$100 (soft limit for 50 users day 1)? GO : NO-GO
- Zero P0 incidents? GO : NO-GO
- Any GDPR/Legal concern reported? NO-GO unless resolved

### 24.8. T+7 days — Post-launch retro

**Mandatory review items:**
- [ ] First week metrics review: registrations, verifications, subscriptions, Trust Score distributions, Deal Rooms created
- [ ] Error budget consumed (should be <20% of monthly budget for healthy launch)
- [ ] Top 3 user feedback themes (from support emails, in-app surveys)
- [ ] Top 3 engineering issues (from Sentry + PagerDuty)
- [ ] Decision: continue soft launch expansion OR pause + fix
- [ ] Blameless postmortem jeśli any P0/P1 incident occurred
- [ ] Adjust invitation code generation pace based on capacity

### 24.9. Rollback criteria (any time during launch)

**Automatic rollback triggers:**
- Error rate >10% for 5 min on any critical endpoint (auth, payments, verification)
- P95 latency >3x budget for 10 min
- Database corruption detected (data integrity test failures)
- Security incident (unauthorized access detected, data breach suspected)
- Stripe disputes spike (>5% of charges disputed within 24h)

**Rollback procedure:**
1. Engineering Manager approves rollback via `#launch-g-boss-v1` Slack thread
2. CI triggers `deploy-rollback.yml` → reverts to last known-good tag
3. DB: review if any schema migrations need reverting (should be rare — migrations designed backward-compatible)
4. Status page updated: "We're experiencing issues and have rolled back recent changes. Service should recover within 15 minutes."
5. Full postmortem within 48h — RCA + blameless review + action items

---

*Koniec dokumentu designu. Liczba sekcji: 24. Liczba kluczowych properties: 33 (P1-P30 + P31, P32, P34; P33 świadomie pominięte jako duplikat P27). Liczba ADR: 23. Wszystkie MVP V1.0 komponenty są implementowalne w 20-tygodniowym cyklu zdefiniowanym w Requirements Sesja 10 §3.*
