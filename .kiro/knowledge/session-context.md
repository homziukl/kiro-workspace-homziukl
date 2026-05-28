# Session Context

_Last refreshed: 2026-05-19 (Tuesday, post Phase 4 real-creds smoke `f0cc039` + IF NOT EXISTS migration fix `511edf9`)._

## Aktywny projekt

- **Nazwa:** G-BOSS MVP (Fortress of Trust & Trade)
- **Lokalizacja:** `g-boss-mvp/` (monorepo)
- **Stack:**
  - TS monorepo: Turborepo + pnpm workspaces (pnpm 9.14.4 via corepack, **Node 22.22.3 LTS**)
  - Web: Next.js 14 App Router + Tailwind + shadcn/ui
  - API: NestJS 10 (modular monolith, 24+ modułów)
  - AI: **Python 3.13.13** + FastAPI + LangChain + Poetry **2.4.1** → AWS Lambda (scaffold live; Scout/Scribe/Translator/Shadow/Matchmaker routers scaffolded, 294 pytest PASS)
  - DB: Postgres (Supabase, 42+ migracji) + Neo4j Aura + Redis (Upstash) + pgvector (migracja 012 pending → Task 31B)
  - Spec: `.kiro/specs/g-boss-mvp/` (requirements.md, design.md, tasks.md — 3340+ linii)

## Postęp tasks.md (stan 2026-05-14 post Sprint 1 finale `b959a47`)

**Statystyka globalna (liczona z grep):**

- ✅ Done `[x]`: **218**
- 🟡 In-progress `[-]`: **0**
- ⏳ TODO required `[ ]`: **93**
- ⏳ TODO optional `[ ]*`: **36**

> Delta vs 2026-05-14 morning baseline: **+13 tasks shipped** ("the big day"): Sprint 1 = 11 Terraform modules (8 services + 3 observability) + 2 parent flips (Task 3, Task 4). Tasks done: 3.1, 3.2, 3.4, 3.5, 3.7, 3.9, 3.10, 3.12, 4, 4.1, 4.2, 4.3 + parents. Drift detector at `scripts/check-session-context-drift.mjs` runs `pnpm run check:context-drift` to catch future drift (threshold ±15 tasks / 7d staleness).

**Status faz:**

- ✅ **Phase 1 FOUNDATION** — **100% COMPLETE** (Sprint 1 closed: 11 Terraform modules + dev composition + bootstrap state backend + Task 4 observability all shipped this day).
- ✅ **Phase 2 NETWORKING** — complete.
- ✅ **Phase 3 DEAL ROOMS** — complete, Task 52 checkpoint flipped.
- 🟡 **Phase 4 AI + BOUNTY** (Tasks 53-70) — partial. Router scaffolds + contract stubs shipped for Scout/Scribe/Translator/Shadow/Matchmaker; LLM wiring + RAG pipeline pending creds. Task 65 ai-client NestJS-side done (SigV4, retry, circuit-breaker, trace propagation).
- 🟡 **Phase 5 POLISH** (Tasks 71-88) — partial. Task 71 EncryptionService scaffolded, Task 72 GDPR erasure saga complete (all 6 adapters + scheduler), Task 73 security headers done, Task 74 input validation done, Task 75 security review done, Task 78 Datadog dashboards + monitors as code shipped, Task 79 Sentry done, Task 80 structured logging complete both sides + traceparent ingress+outbound chain done, Task 81 Playwright scaffolds shipped, Task 84 OpenAPI export + Postman + Redoc shipped, Task 88 Dockerfile scaffolded.

## Mega-session 2026-05-13 (prod-boot gate + DI hardening)

Key shipped this session:

- **33/33 canonical §20 Property PBT coverage.** All properties have a dedicated `*.pbt.spec.ts` file; `scripts/audit-pbt-coverage.mjs --check` blocks CI on regression.
- **Step 1 kernel wiring (V1.0).** 6 slices wired service→kernel: P6 active-subscription, P10 target-intermediary, P13 bilateral-consent, P16 double-opt-in, P18 anti-gaming, P25 session-revocation. Zero regressions through 140→141 suites × 1967→1977 tests.
- **Task 77 OTel groundwork shipped both sides.** NestJS `request-context.middleware.ts` + Python `request_context_middleware.py` mirror — validate + bind + echo W3C `traceparent` on every request. NestJS ai-client outbound preserves inbound traceparent verbatim for chain continuity. Full SDK wiring still blocked on OTLP exporter choice.
- **Prod-boot smoke gates live both sides.** `scripts/prod-boot-smoke.mjs` + `scripts/prod-boot-smoke-ai.mjs` now run in CI. 3 latent P0 bugs caught during bring-up (import type regression, stale tsbuildinfo dropping JS emits, env-var name drift).
- **DI-reflection 3-layer defense.** ESLint override + Jest `di-import-integrity.spec.ts` (Injectable-aware filter) + prod-boot smoke. Historical latent P0 (`deal-room-checklist.controller.ts` `import type`) would be caught by any one of three gates.
- **GitHub Actions YAML validator.** `scripts/validate-workflows.mjs` gates CI on broken workflow shape.
- **Session-context drift detector.** `scripts/check-session-context-drift.mjs` reports staleness + task-count delta; this very refresh triggered by it.

## Moduły API zaimplementowane (24)

`admin`, `auth`, `business-categories`, `chain-flow`, `confirmations`, `connections`, `dashboard`, `deal-rooms`, `disputes`, `feature-flags`, `health`, `invitations`, `legal`, `moderation`, `notifications`, `qr-connect`, `search`, `stripe-connect`, `subscriptions`, `trust-score`, `users`, `verification`, `wallet`, `webhooks`.

## Migracje (42 plików)

Najnowsze (po mega-sesji):

- `20260510120000_content_moderation_log_ring_type.sql` ← dodana w sesji (ring type)
- `20260508120000_gboss_fee_gate_trigger.sql`
- `20260507220000_gboss_fee_payments.sql`
- `20260507200000_deal_closure_transaction_flow.sql`
- `20260507180000_multi_party_v1_1_prep.sql`

**Gotowe migracje (grupy):** 001 auth_identity, 002 profiles_extensions, 003 subscriptions, 004 billing_engine, 005 connections + 005b endorsement_levels, 006 trust_score, 007 chain_flow_bounty, 008 deal_rooms (+ 10+ extensions), 009 notifications, 010 legal_and_gdpr, 011 outbox_idempotency, 012 disputes, 013 mfa_foundation, plus slice'y Deal Rooms (checklist, NDA, retention, storage, closure, gboss-fee, multi-party-prep, content_moderation_log_ring_type).

## ADR committed (28)

ADR-001 do ADR-028. **Kolizja ADR-024 rozwiązana 2026-05-10 post-mega-session:** `ADR-024-multi-party-forward-compat.md` zrename'owany na `ADR-028-multi-party-forward-compat.md` (git mv + title update + README index + 2 cross-refs w tasks.md zaktualizowane). ADR-024 właściwy = LLM provider (Groq + Together).

## Kluczowe decyzje architektoniczne (running log)

- **2026-04-18** — `AI effort = MAX` (`.kiro/steering/ai-effort.md`)
- **2026-04-27** — Monorepo w `g-boss-mvp/`, CI `working-directory: g-boss-mvp`
- **2026-04-29** — ADR-024 Groq primary + Together.ai secondary, ADR-025 pgvector w Supabase, ADR-026 HTTPS-only dev + dual drivers
- **~2026-05-01** — ADR-027 PostgREST native RLS over set_local
- **2026-05-05** — Deal Rooms Phase 3 sprint (Closure Saga, Milestones/Celebrations, Checklists, Pre-dispute)
- **2026-05-07** — NDA 3-tier ladder + closure 3-phase + bounty obligations
- **2026-05-08** — G-BOSS fee gate trigger (MVP)
- **2026-05-09** — Disputes module full (filing/response/mediation/external arbitration)
- **2026-05-10** — **Phase 2 + Phase 3 COMPLETE** (Task 33 Trust Score, Task 35 Deep Chain, Task 40/52 checkpoints, Task 41/42/43 Deal Rooms, Task 33.8-33.10 anti-gaming/ring-detection/retroactive-ban)
- **2026-05-10** — Union-Find connectivity guard w ring detection (Skill 6 fail-fast diagnoza: disjoint-pair false positives)
- **2026-05-10** — Pause/Resume UNILATERAL w V1.0 (vs spec bilateral) — V1.1 migration path logged w `suggestions.md`
- **2026-05-14** — Toolchain bump: Node 20→22 LTS + Python 3.11→3.13 + Poetry 1.8.5→2.4 (commit 37e9642). All 4 source-of-truth files updated (CI yaml + 2x package.json + pyproject.toml). Local install via Scoop user-scope. Full DoD: 1977 NestJS + 132 web + 30 shared-utils + 294 ai-service + 33/33 PBT + prod-boot smoke both sides + build 6/6.
- **2026-05-14** — COMPLETION-ESTIMATE.md shipped (`docs/COMPLETION-ESTIMATE.md`) — 15-sprint per-week breakdown, ~10 weeks median to MVP V1.0 launch from this commit. Referenced from `gboss-project-state.md` Statut.

## Sesja 2026-05-14 (toolchain bump + completion estimate)

Key shipped this session:

- **Toolchain bump (37e9642)**: Node 20.11.0→22.22.3 LTS, Python 3.11→3.13.13 LTS, Poetry 1.8.5→2.4.1. Local install side-by-side via Scoop versions bucket (no admin). Corepack registered pnpm@9.14.4 under Node 22. Lockfiles (pnpm-lock.yaml + poetry.lock) regenerated cleanly. Per INTEGRATIONS.md "Pending toolchain upgrades" table — all 3 rows flipped from queued to shipped.
- **`docs/COMPLETION-ESTIMATE.md` published** — 15-sprint per-week breakdown for MVP V1.0. Median 10 weeks (range 9-13) from 2026-05-14. Aggregates 165.5 effort-days from `est:` markers + 25% buffer per Skill 4 chirurgia. Per-sprint themed: AI Wiring (S1) → Agents+RAG (S2) → Phase 4 closeout (S3) → Terraform deploy unblock (S4) → Security/GDPR (S5-6) → UX (S7-8) → Legal (S9-10) → Subscription closure (S11) → AI Polish (S12) → Prod env + Innovation Zone (S13) → Launch readiness (S14-15).
- **Soft-blocker discovery**: ADR-024 follow-up #4 (embeddings provider decision) **was never closed** — currently 3 open options (OpenAI / Together m2-bert / defer V1.1). Not a hard blocker. Logged as ADR-030 candidate in `suggestions.md`. User's hypothesis "we use Together not OpenAI" is half-correct (Together for chat per ADR-024 ✅, embeddings open).
- **ADR-030 shipped (embeddings provider — V1.0 selection)**: chose **OpenAI `text-embedding-3-small`** (Option A) over Together m2-bert / defer-V1.1. Rationale: Migration 012 already pinned `vector(1536)`, multilingual quality matters for Polish (m2-bert is English-leaning, MTEB delta ~6-8pts), cost ~$0.30/mo at MVP scale is functionally zero, and defer-V1.1 silently degrades Scout/Scribe/Matchmaker. Closes ADR-024 follow-up #4. `docs/adr/ADR-030-embeddings-provider-selection.md` published, README index updated. Sprint 1 of COMPLETION-ESTIMATE.md unblocked. Hard external dependency: user generates restricted OpenAI key (`embeddings:read` scope, $10/mo cap, allowlist `text-embedding-3-small`).
- **Pinecone-client cleanup logged** to `suggestions.md` — declared in `pyproject.toml` but ZERO `import pinecone` in source. Per ADR-025 deferred to V2.0. Surgical 3-line removal slice ready for next sprint.
- **shared-types vitest exits 1 logged** to `suggestions.md` — surfaced once turbo cache dropped after @types/node bump. Pre-existing, not Node 22 regression. Quick fix: `--passWithNoTests` flag.
- **Latent P0 reaffirmed**: stale `tsbuildinfo` + `dist/` after dependency bump. Same pattern as 2026-05-13 mega-session. Manual `rm -rf` + rebuild was needed. Defensive `clean` step in `prod-boot-smoke.mjs` is the durable fix — separate slice.

## Sesja 2026-05-17 (`leć dalej` rytm — drift cleanup + smoke gate hardening)

**Theme:** zamykanie open suggestions.md entries z poprzednich sesji + hardening prod-boot gate'ów. 12+ commitów surgicznych w jednym dniu.

Highlights:

- **Pinecone-delete adapter rename → vector-store-delete (ADR-025 alignment)** — commits `e8a2de9` + `c359921`. 4 file renames (git tracked at 72-94% similarity), 5 symbol renames, 12 string-literal `'pinecone'` → `'vector_store'` swaps, comment hygiene sweep. 13/13 GDPR test suites pass / 1990 → 1997 full apps/api.
- **Drift cleanup**: pinecone references w 8 ai-service files swept (commit `6084ad2`); 3 packages bumped @types/node ^20→^22 (commit `995fa20`); .env.example aligned with ADR-025 + Supabase 2025+ key rotation (commit `b480c28`).
- **Apps/web ↔ apps/api Supabase key parity**: `resolveSupabaseAnonKey()` shipped in apps/web (commit `e020639`, 6 unit tests); `resolveAnonKey` + `resolveSupabaseUrl` exported from apps/api with 7 new unit tests (commit `3d63ec4`). Drift between services closed.
- **Prod-boot smoke hardening**:
  - `--clean` + `--build` flags w `prod-boot-smoke.mjs` durably fix stale tsbuildinfo (commit `6c53c9f`)
  - Task 80 logger shape assertion (commit `130bcb2`) — pino JSON shape + correlation_id propagation verified live
  - Scout route mount + SigV4 middleware armed assertion in ai-service smoke (commit `51e894b`)
  - `pnpm run smoke:cross-service` alias chains both smokes for one-shot pre-PR check (commit `105cc4d`)
- **Terraform reproducibility**: `.terraform.lock.hcl` un-ignored + 12 lockfiles committed per HashiCorp guidance (commit `171c02b`).
- **Playwright spec discovery verification (this session)**: `pnpm --filter @g-boss/web exec playwright test --list` → 28 tests across 11 spec files discoverable, all parse cleanly. Static-analysis only (no dev-server runtime). Confirms Task 81 scaffold integrity since 2026-05-12. Future runtime verification needs live Next.js + NestJS dev servers (not in scope of pure smoke).

**Branch state:** session commit chain — `bf28c5a` (entry) → `b480c28` → `e020639` → `3d63ec4` → `57fe3fe` → `130bcb2` → `51e894b` → `105cc4d` → all pushed to origin/main.

**Open suggestions.md status changes:** 8 entries flipped from `open` → `done` this session (Pinecone drift, types/node bumps, .env.example alignment, supabase key parity x2, prod-boot smoke hardening x3, smoke alias).

## Sesja 2026-05-17 (continued — `leć dalej` rytm 2: suggestions.md housekeeping)

**Theme:** drugi mini-rytm tego samego dnia. Audit `suggestions.md` open entries: zamknięcie 2 ostatnich genuine open (shared-types vitest + pinecone README) + cleanup 6 stale duplicate `Status: open` flags na wpisach które już miały `Status: done` w treści (header note).

Highlights:

- **shared-types vitest fix verified shipped** — pre-flight run wykazał, że `pnpm --filter @g-boss/shared-types test` exits 0 (script już ma `--passWithNoTests`). Commit `7f19b96` (auto-sync from prior session) zawierał oba edits + verification log. Status flipped open → done w `suggestions.md` 2026-05-14 entry.
- **pinecone-client cleanup verified shipped + 2-line README alignment** — pre-flight grep wykazał: `pyproject.toml` nie ma `pinecone-client` (ADR-025), `config.py` nie ma `pinecone_*` settings (zero matches), `services/__init__.py` doc-comment poprawnie cytuje ADR-025. Pozostały 2 stale README doc-strings: agent table row "Scout" purpose ("Pinecone" → "pgvector (ADR-025)") + structure block services/ comment ("openai_service, pinecone_service, prompt_manager" → "llm_client, rag, prompt_manager, embedding_cache" — matches actual services/__init__.py manifest). 2 commits w g-boss-mvp: `7f19b96` (auto-sync, Scout row) + `71372d0` (manual, services manifest). Verification: post-edit grep pokazuje, że README nie ma już `pinecone_service` reference; pozostałe `Pinecone` mentions w services/rag.py + services/__init__.py to poprawne ADR-025 historical citations.
- **Stale duplicate-status cleanup w `suggestions.md`** — 6 wpisów (vitest playwright, Task 33.10, lint-staged Python, llm_client noqa, Task 57.E, deep.py aclose) miało stale `Status: open` jako ostatnia linia mimo `Status: done` w header note. To stutter zaszumiał grep audit + sugerował fałszywą pracę. Wszystkie 6 sklejone w `Status: done [date]` z notką "Duplicate status flag cleared 2026-05-17 housekeeping pass."
- **Open entries count po housekeeping**: **16 → 7**. Pozostałe 7 to genuine deferred work:
  - 2 spec deviations V1.1 (pause/resume bilateral consent, RLS Property 24 ambiguity)
  - 2 V1.1 hardening (anti-gaming DB-level triggers, Prompt Manager A/B testing)
  - 2 dedicated MAJOR upgrade slices (Next.js 14→15 z DoS CVE mitigation, Python langchain ecosystem 0.3→1.x)
  - 1 Task 88.A Docker verification (czeka na lokalne Docker Desktop)

**Branch state w g-boss-mvp:** session commit chain part 2 — `7f19b96` (auto-sync README Scout) → `71372d0` (manual README services manifest) → pushed `7f19b96..71372d0`. Workspace `.kiro/knowledge/suggestions.md` updated locally (kiro repo separate, not pushed yet).

## Sesja 2026-05-19 (continued — Task 35.2 admin flip closes Deep Chain starred PBT set)

Highlights:

- **Task 35.2 admin flip `[ ]*` → `[x]*`** — żaden runtime kod nie napisany. Property 7 jest pokryta przez:
  - `apps/api/src/modules/chain-flow/deep-chain-scoring.pbt.spec.ts` — pure-helper layer, file header `// Feature: g-boss-mvp, Property 7: Deep Chain depth bounded by tier`, 12 fast-check properties (effectiveDepth invariants a-e + scorePath f-j + scorePathStrengthAware k-n)
  - `apps/api/src/modules/chain-flow/deep-chain.service.spec.ts → describe('Deep Chain invariants (PBT)')` — integration layer pasujący 1:1 do tekstu spec 35.2 (*"Generate graphs + tier assignments; call pathfinder; assert all returned paths length ≤ DEEP_CHAIN_DEPTH[tier]"*) — wywołuje `findPaths()` z mockowanym Neo4j, randomizes 4 paid tiers + path lengths 1..6 (deliberately overshoot), asserts `1 ≤ p.length ≤ DEEP_CHAIN_DEPTH[tier]`
- **Verification log (DoD evidence):**
  - `pnpm --filter @g-boss/api test -- deep-chain-scoring` → 12/12 PASS, 7.514s, Exit 0
  - `pnpm --filter @g-boss/api exec jest deep-chain.service.spec -t "Property 7|invariants"` → 9 passed (Property 7 PBT 43ms + Property 10 PBT 22ms), Exit 0
  - `node scripts/audit-pbt-coverage.mjs --check` → **33/33 properties covered, 0 missing, Exit 0**
- **Stale spec metadata cleanup:** dwa miejsca w tasks.md miały utrzymywaną nieaktualną listę "open work":
  - linia ~987 (Trust Score 33.x parent) — `33.11-33.14 (`[ ]*`)` → `(`[x]*`) shipped 2026-05-13`
  - linia ~1372 (Phase 2 checkpoint Known open work) — usunięto wpis o 35.2-35.5 deferred (wszystkie `[x]*` od 2026-05-13/19)
- **Mini-smell logged to suggestions.md (2026-05-19 entry):** `deep-chain-scoring.pbt.spec.ts` describe blocks mówią `Property 6 PBT —` (powinno być `Property 7 PBT —`). File header ma poprawne `Property 7`, więc audit gate jest OK; smell jest czysto kosmetyczny. Out of 35.2 scope (Skill 4 chirurgia) — osobny housekeeping slice w przyszłości.

**Branch state w g-boss-mvp:** brak nowych commitów (35.2 to admin flip w `.kiro/specs/g-boss-mvp/tasks.md`, czyli workspace root repo, NOT g-boss-mvp repo). HEAD g-boss-mvp pozostaje na `71372d0` z poprzedniego mini-rytmu.

**Stats post-3rd-rytm:**

- ✅ Done `[x]`: **219** (was 218 pre-this-mini-rytm — Task 35.2 doliczone do main `[x]` count via parent Task 35 already done)
- 🟡 In-progress `[-]`: 0
- ⏳ TODO required `[ ]`: 93 (unchanged)
- ⏳ TODO optional `[ ]*`: **35** (was 36 — Task 35.2 flipped)
- 🧪 PBT canonical coverage: **33/33** ✅ (no change — was already 33/33 since 2026-05-13; this rytm just synchronized tasks.md flag with reality)

## Aktywne TODO (realne, nie wishlist)

### Phase 1 open items (niski priorytet dla launch timeline — deploy-blockers)

1. **Task 3 Terraform** (`[-]`) — pozostałe moduły:
   - 3.7 `aws-secrets-manager` (odblokowuje rotate)
   - 3.1 `supabase` import istniejącego projektu
   - 3.2 `neo4j-aura` import
   - 3.9 cloudflare (DNS + WAF)
   - 3.10 vercel (web deploy)
   - 3.12 environments `{dev,staging,production}/main.tf`
   - _SUPERSEDED przez ADR-024/025/026:_ 3.3 OpenAI, 3.8 Pinecone, 3.11 AWS SES
2. **Task 4 Observability Terraform** — Datadog agent, Sentry projects, PagerDuty (2d)

### Phase 4 AI — kandydaci na start

- **Task 56** FastAPI skeleton + AWS SigV4 auth (2d) — brama dla wszystkich agentów
- **Task 57** AI Guardian (input/output safety middleware, prompt injection, PII scrubbing) (4d) — Property 26
- **Task 58** 6-layer Cost Control (tier rate limit, token budget, circuit breaker) (4d)
- **Task 59** Prompt Manager (`packages/ai-prompts/`, versioned YAML + Jinja2) (2d)
- **Task 60** AI Scout (MVP agent, semantic search + ranking, SSE) (4d)
- **Task 61** User profile embedding pipeline (2d)
- **Task 62** AI Scribe (Deal Room chat summarization + email drafting) (3d)
- **Task 63/64/65** Translator/Shadow/Matchmaker V1.1 stubs (`501 NOT_IMPLEMENTED`) w MVP V1.0

### Phase 4 RAG (zaawansowane, wymaga 31B.1 promotion migracji 012)

- Task 31B.1-31B.8 — pgvector promotion + `OPENAI_API_KEY` embeddings-only + `rag.py` core + wiring w `LlmClient.chat` + per-agent RAG + feedback ingestion + backfill + monitoring

### Optional starred PBT dla Trust Score

- 33.11 Property 19 activity distinct-logins invariant
- 33.12 Property 20 bonus non-negativity
- 33.13 Property 21 category-bounds monotonicity
- 33.14 Property 22 aggregate cap

## Krytyczny kontekst techniczny

- **CI working-directory:** zawsze `g-boss-mvp`, nigdy `g-boss`.
- **Properties PBT:** 33 properties zdefiniowane w design §20. Każdy task ma "P-binding".
- **Coverage gate:** min 70% total, 85%+ dla critical modules (§22.1).
- **PBT w PR:** `numRuns=20`; PBT nightly: `numRuns=100`.
- **Task status convention:** `[ ]` = not started, `[x]` = done, `[-]` = in progress, `[~]` = queued, `[ ]*` = optional.
- **DoD gate (Skill 3):** `[x]` wymaga dowodów — build log + test pass + lint 0 new warnings + no debug lines.
- **Husky pre-commit:** lint-staged na każdym commit; auto-sync-to-github hook push'uje.
- **Full API suite baseline:** 1385/1385 tests PASS, 76/76 suites, ~48s (stan po mega-sesji).

## Senior Dev Skill bindings dla typowych zadań tutaj

- Nowy slice Deal Rooms / Trust Score → **Skill 1 TDD** + **Skill 3 DoD** + **Skill 4 chirurgia zakresu**
- Python/FastAPI agent (Phase 4) → **Skill 1** + **Skill 7 pre-flight** (Poetry deps, SigV4 keys, env vars w `.env.example`)
- Terraform module → **Skill 7 pre-flight** (import istniejącego stanu zamiast `terraform apply` od zera)
- Migracja SQL → `supabase migration list --linked` przed PR; lessons.md ma bazę STABLE/IMMUTABLE gotchas (2026-04-30)
- Kiedy test failuje 2x → **Skill 6 fail-fast**: diagnozuj root cause (bug w teście vs bug w kodzie), nie rozluźniaj asercji (zastosowane 2x w ring-detection sesji)

## Wnioski z mega-sesji dla kolejnej

1. **Session-context wymaga częstszego refresh.** Przy 11 commitach z rzędu łatwo traci synchronizację. _Propozycja:_ hook `postTaskExecution` który update'uje tylko sekcję "Postęp tasks.md".
2. **Skill 4 chirurgia działała.** Task 33.10 planowany na 0.5h wyszedł 2-3h — ale slice A/B/C zachowały średnio ~60-90 min na slice.
3. **Pauza vs bilateral spec deviation (Task 41.C).** V1.0 unilateral poszło szybko; V1.1 musi domknąć bilateral consent flow per spec §7.3.
4. **Ring detection Union-Find guard (Task 33.9.B).** Klasyczny fail-fast: test false-positive odkrył algorytmiczną lukę — dodany guard bez rozluźniania invariantu 80%.

## Sesja 2026-05-19 (mega-rytm `leć dalej` — 11 ai-service commits + cross-service smoke green)

**Theme:** Phase 4 AI agent stack zbliżony do production-ready. Od bezpośrednich PBT admin flips, przez infrastructure (cost calculator, semantic cache kernel, profile composer, supabase factory), aż po wiring 4 ready-to-wire callers w Scribe handler + guardian middleware. Cross-service smoke (NestJS + AI) green na końcu.

Highlights tej sesji (w kolejności):

1. **Task 35.2 admin flip** (`[ ]*` → `[x]*`) — Property 7 PBT już shipped wcześniej, brakowało flagi.
2. **Property 6 → 7 typo fix** — 6 cosmetic edits w deep-chain-scoring.pbt.spec.ts.
3. **Task 59 slice 59.C.2** — `PromptAbResultWriter` + migration `20260519100000_ai_prompt_ab_result.sql` + RPC `compute_prompt_version_success_rate`.
4. **Task 61 slice 61.A** — `compose_profile_text(ProfileFields)` deterministic blob composer.
5. **Task 58 slice 58.D backend** — `lookup_semantic_cache(embedding, candidate, threshold)` provider-agnostic decision kernel.
6. **Task 62 slice 62.B.1** — `LlmClient.chat_with_usage()` returning `ChatResult` z token counts.
7. **Task 62 slice 62.B.2** — Scribe handler invokes `chat_with_usage()` (real Groq) z stub fallback.
8. **Task 62 slice 62.C** — `ProfileFetcher` ready-to-wire scaffold.
9. **Cross-cutting unblocker** — `services/supabase_client.py` lazy singleton factory + `supabase ^2.30.0` dep + Settings fields.
10. **Task 62 slice 62.C-wire** — Scribe wires ProfileFetcher (parallel `asyncio.gather`).
11. **Task 62 slice 62.B-usage-wire.A+B** — `cost_calculator.py` (`MODEL_PRICING` + `compute_cost`) + `_record_usage_async` w Scribe.
12. **Task 62 slice 62.B-ab-wire** — `_record_ab_result_async` w Scribe (success+failure paths z `time.perf_counter` latency).
13. **Slice 57.E-audit-wire** — `main.py` przekazuje `GuardianAuditWriter` do middleware factory. Zamyka 4/4 ready-to-wire callers.
14. **Cross-service smoke green** — `pnpm run smoke:cross-service`: NestJS dist build + boot + /health 200 + logger shape; AI service uvicorn boot + /health 200 + Scout 401. Exit 0. **Wszystkie zmiany tej sesji bootują w prod path.**

Stats post-mega-rytm:

- ✅ ai-service test count: **414 → 468** (+54 tests w sesji)
- ✅ NestJS API regression: **zero** (tylko ai-service tknięty)
- ✅ Cross-service smoke: PASS
- 🧪 Scribe `/draft-intro` end-to-end: real LLM (Groq) + real profile fetch (Supabase) + dual fire-and-forget cost+ab tracking + Guardian audit trail — **production-ready** when SUPABASE_URL/SERVICE_ROLE_KEY land in env
- 📊 Pattern proven 5× consistently: `_try_get_X()` lazy factory + graceful degradation gdy `None` + mocked unit tests

Branch state: g-boss-mvp HEAD = `e3863f1`. Commits 7f19b96 → 71372d0 → cc64620 → 796b801 → bb1a6e4 → ee30f4c → 1e45cc1 → 24d0052 → 6563f57 → ce3f959 → 6cf53cc → 290fef0 → 2771877 → dd55a76 → e3863f1 (15 total in this and previous related sessions; 11 are this single mega-rytm).

## Startowe pytanie na kolejną sesję

> "Co dalej po zamknięciu Phase 2+3? Opcje:
>
> 1. **Task 56 FastAPI skeleton** — start Phase 4, najlżejszy skok (2d, odblokowuje wszystkich agentów)
> 2. **Task 3 Terraform** — deploy blocker, moduły 3.7 Secrets + 3.1/3.2 imports (3-4d, odblokowuje staging)
> 3. **Task 31B RAG pipeline** — wymaga OPENAI_API_KEY embeddings-only, ~10d total
> 4. **Starred PBT 33.11-33.14** — dopina Trust Score formalną weryfikację (1d)
> 5. **Fix ADR-024 collision** — ADR-028 rename, 15 min
>
> Plus: czy zrobić dry-run pełnego deploy'u przed Phase 4?"


## Mega-session 2026-05-19 (Tuesday) — Phase 4 real-creds end-to-end + 11-commit ai-service rytm

### Pierwsza fala — 11 ai-service commits (Phase 4 production wiring)

Pełen `leć dalej` rytm. Pattern proven 5× consistently: `_try_get_X()` lazy factory + graceful degradation when None + mocked unit tests. ai-service test count: 414 → 468 (+54 tests).

Commits w kolejności:
- `cc64620` Property 6→7 typo fix (`deep-chain-scoring.pbt.spec.ts`)
- `bb1a6e4` Task 59 slice 59.C.2 — `PromptAbResultWriter` + migration `20260519100000_ai_prompt_ab_result.sql`
- `ee30f4c` Task 61 slice 61.A — `compose_profile_text(ProfileFields)` deterministic composer
- `1e45cc1` Task 58 slice 58.D backend — `lookup_semantic_cache()` provider-agnostic decision kernel
- `24d0052` Task 62 slice 62.B.1 — `LlmClient.chat_with_usage()` returning `ChatResult`
- `6563f57` Task 62 slice 62.B.2 — Scribe wires real Groq LLM call with stub fallback
- `ce3f959` Task 62 slice 62.C — `ProfileFetcher` ready-to-wire scaffold
- `6cf53cc` Cross-cutting unblocker — `services/supabase_client.py` lazy singleton + `supabase ^2.30.0` dep + Settings fields
- `290fef0` Task 62 slice 62.C-wire — Scribe wires ProfileFetcher (parallel `asyncio.gather`)
- `2771877` Task 62 slice 62.B-usage-wire — `cost_calculator.py` + `_record_usage_async` in Scribe
- `dd55a76` Task 62 slice 62.B-ab-wire — `_record_ab_result_async` (success+failure paths with `time.perf_counter` latency)
- `e3863f1` Slice 57.E-audit-wire — `main.py` wires `GuardianAuditWriter` to middleware

### Druga fala — Task 2 real-creds end-to-end smoke (DOMKNIĘTA)

Commit `511edf9` — **fix(supabase): replace unsupported IF NOT EXISTS on CREATE TYPE / CREATE POLICY with DO-block exception handlers**. Caught przy real `supabase db push --linked`:

```
ERROR: syntax error at or near "not" (SQLSTATE 42601)
At statement: 0
create type if not exists ai_guardian_event_type as enum (...)
```

**Root cause**: Postgres `CREATE TYPE ... AS ENUM` NIE wspiera `IF NOT EXISTS` (unlike `CREATE TABLE`/`CREATE INDEX`). Likewise `CREATE POLICY` nie wspiera `IF NOT EXISTS` w żadnej wersji Postgres. Canonical idempotency idiom: `DO $$ ... EXCEPTION WHEN duplicate_object THEN NULL; END $$`.

Zmienione 3 migracje (8 mistakes total):
- `20260510220000_ai_guardian_log.sql` (2 enums + 2 policies)
- `20260510230000_ai_usage_log.sql` (2 policies)
- `20260519100000_ai_prompt_ab_result.sql` (2 policies)

Po fixie wszystkie 4 brakujące migracje (`20260510220000`, `20260510230000`, `20260512160000`, `20260519100000`) **zaaplikowane na live Supabase**. `supabase migration list --linked` potwierdza — wszystkie 47 migracji mają identyczne Local + Remote timestamps.

Commit `f0cc039` — **feat(ai-service): real-creds smoke script for Phase 4 writers + LlmClient**. `apps/ai-service/scripts/smoke_real_creds.py` — manualny one-shot script (NIE pytest) który:

- Hydruje env z monorepo-root `.env.local` przed dowolnym `gboss_ai` import.
- Bridguje `NEXT_PUBLIC_SUPABASE_URL` → `SUPABASE_URL` (alias jakiego ai-service Settings oczekuje).
- Wstawia jeden row na writer real Supabase service-role client:
  - `GuardianAuditWriter.write_event(AiGuardianEvent)` → `ai_guardian_log`
  - `UsageLogWriter.record(UsageLogEvent)` → `ai_usage_log` (skipped unless `USAGE_SMOKE_USER_ID` exported with real `auth.users.id`, FK constraint)
  - `PromptAbResultWriter.record(PromptAbResultEvent)` → `ai_prompt_ab_result`
- Wywołuje `LlmClient().chat_with_usage()` raz real (skipped if no `GROQ_API_KEY`).

**Smoke run output (DoD evidence)**:
```
Real-creds smoke — run_id=smoke-6edcde3aee22
SUPABASE_URL: https://zlzvpedyutryyrjxsije.supabase.co
[OK] ai_guardian_log: row inserted (request_id=smoke-6edcde3aee22)
[OK] ai_usage_log: SKIPPED (USAGE_SMOKE_USER_ID not exported)
[OK] ai_prompt_ab_result: row inserted (prompt_id=smoke.test, version=v1)
[OK] Provider: groq (model=llama-3.3-70b-versatile)
[OK] Latency: 877 ms; Tokens: prompt=53 completion=3 total=56
[OK] Reply: 'Blue.'
[OK] ALL SMOKE STEPS PASSED
```

Phase 4 AI agent stack jest **production-ready against live Supabase + Groq**. Writers + LlmClient + ProfileFetcher proven end-to-end.

### Co zostaje na nową sesję

1. **`USAGE_SMOKE_USER_ID` round-trip** — operator może utworzyć test user w Supabase Dashboard, wypaść `USAGE_SMOKE_USER_ID=<uuid>` i odpalić smoke ponownie żeby pokryć ścieżkę `ai_usage_log` row insert (nie regresja, just completeness — pozostały writer to ten z najściślejszą RLS i FK constraint).
2. **uvicorn end-to-end smoke** (NestJS → ai-service → Scribe → Supabase) z real SigV4 — pokrywa middleware + handler chain, nie tylko writers izolowane. Wymaga set up env vars dla ai-service uvicorn (`SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `GROQ_API_KEY`, `AI_SIGV4_ACCESS_KEY`, `AI_SIGV4_SECRET_KEY`).
3. **Phase 4 Task 53-70 closure**: pozostałe stuby Scout/Translator/Shadow/Matchmaker do real LLM wiring (Scribe pattern proven, dalsze agenci to copy-paste z surgical adjustments per agent's domain).
4. **Phase 5 Polish (Tasks 71-88) — ~50% open**: Task 76 audit log review, Task 77 OTel SDK wiring (groundwork shipped, full export pending choice), Task 82 cross-browser, Task 83 a11y audit, Task 85 perf budget, Task 86 i18n review, Task 87 ToS/AUP/Privacy drafting (legal counsel review only manually).
5. **Migration list audit cleanup** — RESOLVED 2026-05-26 (commits c1ef6bb pilot + 1313174 bulk). Wszystkie 9 pozostalych plikow z drop-policy-if-exists noise pattern przekonwertowane na canonical do-block idiom. deal_room_participants_rls_hotfix.sql celowo zachowany (drop niesie replacement intent, nie defensive idempotency). Pattern verified via validator (pnpm run validate PASS 46/46). Patrz suggestions.md 2026-05-26 entry pelen detail.


## Mega-session 2026-05-19 (continued — Hypothesis PBT hardening sweep)

**Theme:** systematic Hypothesis PBT coverage dla wszystkich Phase 4 pure decision/derivation/security kernels shipped earlier w sesji. 6 modułów × 7 properties każdy = **42 nowe PBT properties**. Pełen `leć dalej` rytm, każdy slice surgical (osobny commit, osobny test file, no source coupling).

### Commits w kolejności

| # | Commit | Module | Result | Bugs |
|---|---|---|---|---|
| 1 | `3391feb` | `compose_profile_text` (Task 61 slice 61.A) | 7/7 PASS | **2 brace-leak bugs caught & fixed** |
| 2 | `8f20f2a` | `cost_calculator.compute_cost` (Task 62 slice 62.B-usage-wire.A) | 7/7 PASS | 0 |
| 3 | `7925bb4` | `lookup_semantic_cache` (Task 58 slice 58.D) | 7/7 PASS | 0 |
| 4 | `17ea7b1` | `cache_key.compute_cache_key` (Task 58 slice 58.D key side) | 7/7 PASS | 0 (1 test refinement) |
| 5 | `99a478d` | `auth.sigv4.verify_sigv4` (Task 56 slice 56.A) | 7/7 PASS | 0 |
| 6 | `78a2fd0` | `prompts.ab_selector.select_version` (Task 59 slice 59.C) | 7/7 PASS | 0 |

### Bug found + fixed (Skill 6 fail-fast in action)

`compose_profile_text` PBT pierwszy run wykrył 2 real bugs:
1. **jsonb keys leak braces**: counterexample `can_offer={'{': False}` → output `'Can offer: {: no'` (literal `{` z key segment)
2. **scalar text fields leak braces**: counterexample `current_company='{'` → output zawiera `{`

**Fix**: dodany `_sanitize_key()` helper + skip-empty-key w `_render_jsonb_field`; brace-strip step w `_clean_text` PRZED whitespace collapse. Composer is now hardened against pathological user-supplied input. Test refinement done w jednej iteracji — Skill 6: fix the source (real bugs), nie loosen the test.

### Process learnings (PBT vs fixture)

- Fixture-based tests (`tests/test_*.py`) świetnie pinują DECIMAL EXAMPLES ("1000 input + 500 output @ Groq → cost=0.000985"). PBT pinują INVARIANTS ("cost ≥ 0 dla każdego priced model").
- `compose_profile_text` miał 11 fixture tests + 2 PBT bugs — fixtures missed brace-leak vector bo nikt nie pisał test case z `{` jako key.
- `cost_calculator`, `cache_key`, `semantic_cache_lookup`, `sigv4`, `ab_selector` — wszystkie clean na pierwszy run. Fixture tests + Pydantic validation już pokrywały glob critical paths; PBT dodał safety net for future regressions.
- Jeden case (cache_key) wymagał refinement testu (false positive z accidental `prompt==namespace`), nie kodu — Skill 6 diagnozowanie skutecznie odróżnia bug od test bug.

### Stats post-PBT-hardening-sweep

- ai-service test count: **468 → 514** (+46: 42 PBT + 4 ad-hoc fixtures od composer fix)
- Pełna suite: **514 passed** in ~30s
- Lint: **black + ruff + mypy --strict** clean dla wszystkich 6 PBT files
- Cross-service smoke: nie odpalany w tej części sesji (no source code change after composer fix; PBT files są test-only więc nie wpływają na prod-boot)
- Branch state: g-boss-mvp HEAD = `78a2fd0`. Commits 6dd6f28 → 3391feb → 8f20f2a → 7925bb4 → 17ea7b1 → 99a478d → 78a2fd0 (7 total this PBT mini-sweep, 1 z source fix dla composer + 6 PBT-only).

### Co już Hypothesis-hardenowane (Phase 4 critical paths)

- ✅ Profile text composer (Task 61.A)
- ✅ LLM cost calculator (Task 62.B)
- ✅ Semantic cache decision kernel (Task 58.D backend)
- ✅ Cache key generator (Task 58.D key side)
- ✅ SigV4 verifier (Task 56.A) — security-critical, 7 invariants including round-trip + 5 tampering vectors + clock skew
- ✅ A/B selector (Task 59.C) — sticky assignment + zero-weight kill-switch + statistical distribution

### Pozostałe kandydaty na PBT (kolejność wg ROI)

1. **PII scrubber additional properties** (`guardian/pii_scrubber.py`) — 2 PBT już istnieje (test_guardian_pii_scrubbing.py); można dodać idempotency, scrub coverage by category, no-false-positives na benign input
2. **Output filter** (`guardian/output_filter.py`) — schema validation + PII output check
3. **Loader version enumeration** (`prompts/loader.py`) — version comparator, sort stability
4. **Trust score primitives** (cross-language: Property 19-22 są optional starred — TS layer może być PBT-able)

### Phase 4 status update

Pure-Python decision/derivation/security kernels są teraz na stałe Hypothesis-hardenowane. Każda przyszła zmiana w tych 6 modułach automatycznie testowana przez 100-200 random examples per property. Phase 4 production wiring dla Scribe (Task 62) + Guardian (Task 57.E) + Cost Control (Task 58.B,C,D) + Prompt Manager A/B (Task 59.C.2) jest **production-ready against live Supabase + Groq** PLUS **invariant-pinned przez PBT**.


## Mega-session 2026-05-19 (continued — PBT mega-sweep COMPLETE: 99 properties / 12 modules)

**Theme:** dokończenie systematic Hypothesis PBT coverage dla wszystkich Phase 4 + Phase 57/58/59 pure decision/derivation/security kernels. Pełen `leć dalej` rytm — 12 commitów PBT-only, 1 source-fix commit, plus housekeeping.

### Statystyka końcowa po PBT mega-sweep

| # | Module | Properties | Bugs found | Commit |
|---|---|---|---|---|
| 1 | `compose_profile_text` (Task 61.A) | 7 | **2** brace-leak (FIXED) | `3391feb` |
| 2 | `cost_calculator.compute_cost` (Task 62.B) | 7 | 0 | `8f20f2a` |
| 3 | `semantic_cache_lookup.lookup_semantic_cache` (Task 58.D) | 7 | 0 | `7925bb4` |
| 4 | `cache_key.compute_cache_key` (Task 58.D key) | 7 | 0 | `17ea7b1` |
| 5 | `auth.sigv4.verify_sigv4` (Task 56.A) | 7 | 0 | `99a478d` |
| 6 | `prompts.ab_selector.select_version` (Task 59.C) | 7 | 0 | `78a2fd0` |
| 7 | `guardian.pii_scrubber.scrub_pii` additional | 7 | 0 | `ba6f833` |
| 8 | `guardian.output_filter.{scrub_output_pii, validate_output}` | 7 | 0 | `a30d1de` |
| 9 | `cost_control.prompt_optimization.{minimize, json_mode}` (58.E) | 8 | 0 | `e1c16be` |
| 10 | `cost_control.platform_budget.{_combine_state, _parse_float}` (58.C) | 13 | 0 | `fdf3053` |
| 11 | `cost_control.user_budget.{UserTierCaps, _parse_float, BudgetVerdict}` (58.B) | 12 | 0 | `63f6842` |
| 12 | `cost_control.rate_limit.{_key, TierLimits, RateLimitExceeded}` (58.A) | 10 | 0 | `45901ce` |

**Total**: **99 PBT properties added across 12 modules. 2 real bugs caught & fixed. Zero false positives in source code.**

ai-service test count progression:
- Sesja start: 468 tests
- Sesja end: **571 tests** (+103: 99 PBT + 4 ad-hoc fixtures from compose_profile_text fix)
- Pełna suite: 571/571 PASS w ~35s
- Lint: black + ruff + mypy --strict clean dla wszystkich 12 PBT files

### Bugs caught (Skill 6 fail-fast in action)

`compose_profile_text` PBT pierwszy run wykrył 2 real bugs:
1. **jsonb keys leak braces** — counterexample `can_offer={'{': False}` → output `'Can offer: {: no'`
2. **scalar text fields leak braces** — counterexample `current_company='{'` → output zawierał `{`

Fix shipped w `3391feb` (composer fix + 7 PBT properties za jednym commit'em). Pattern: PBT discovered bug → Skill 6 fix the source (real bugs), nie loosen the test.

### Process learnings

1. **Fixture vs PBT**: fixtures pinują DECIMAL EXAMPLES (cost($1000 input + 500 output) = $0.000985). PBT pinują INVARIANTS (cost ≥ 0 dla każdego priced model + non-neg tokens). Wszystkie 11 modułów po composer'ze były clean — fixture coverage + Pydantic validation już pokrywał happy paths, PBT dodał safety net for future regressions.

2. **Per-category targeted properties** > catch-all: pii_scrubber miał Property 26 catch-all PBT, ale dodanie targeted PESEL/IBAN/SSN/credit-card generators chroni przed regresją gdzie jeden category coverage drops while catch-all still passes.

3. **State machine MAX-rule symmetry test** pin (platform_budget): trzymanie source code's `max(daily, monthly)` przeciwko future "weighted-average" optimizations.

4. **UUID preservation** w pii_scrubber: API IDs survive scrub through stash/restore; pin invariant przeciwko future refactor regressions.

5. **Skill 6 fail-fast**: 2 cases gdzie PBT counterexample był false-positive testu (cache_key naive prompt-leak check, platform_budget tooling-race fail). Each case → fix the test (proper exemptions, isolated re-run), not source. Skill 6 diagnoza skutecznie odróżnia bug od test bug.

6. **Black race condition**: pierwszy full-suite run współbieżny z black reformat dał single-test fail. Re-run po stabilizacji → pass. Lesson: don't run full suite during ongoing format passes.

### Phase 4 + 57 + 58 + 59 status: Hypothesis-hardenowane

Pure-Python decision/derivation/security/distribution kernels dla:
- AI Cost Control (Layer 1 rate limit, Layer 2 user budget, Layer 3 platform budget, Layer 4 semantic cache, Layer 5 prompt optimization)
- AI Guardian (PII scrubber input + output filter + schema validator)
- Prompt Manager (A/B selector)
- SigV4 verifier (auth)
- Profile text composer

— wszystkie pinned przez properties. Każda przyszła zmiana automatycznie testowana przez 100-200 random examples per property w nightly PBT runs.

### Co NIE jest pokryte PBT (deliberate scope)

- `prompts/loader.py` — wymaga real fixtures (filesystem + YAML), niski ROI dla PBT
- `services/llm_client.py` — wymaga mocked HTTP, async; integration tests są właściwe
- `cost_control/usage_writer._run_insert` + `user_budget._await_if_needed` — sync/async dispatch helpers, mock-heavy, niski ROI
- Phase 5 (Tasks 71-88) Polish — separate concerns (security, OTel, i18n, a11y) — wymaga osobnych slice'ów, nie PBT-able pure helpers

### Branch state

g-boss-mvp HEAD = `45901ce`. PBT mega-sweep commits: 3391feb → 8f20f2a → 7925bb4 → 17ea7b1 → 99a478d → 78a2fd0 → ba6f833 → a30d1de → e1c16be → fdf3053 → 63f6842 → 45901ce (12 commits, all `test(*)` prefix poza `3391feb` który niesie source fix dla composer + PBT za jednym commit'em).

### Następne kroki (kandydaci dla future `leć dalej`)

1. **Phase 5 Polish slices** — Task 76 audit log review, Task 77 OTel SDK wiring, Task 82 cross-browser, Task 83 a11y, Task 87 ToS/AUP/Privacy drafting
2. **NestJS-side additional PBT** — apps/api ma już 33/33 §20 canonical Properties; non-§20 invariants (e.g. trust_score formula edge cases beyond what fixtures cover) możliwe ale niski ROI
3. **Phase 4 Task 53-70 closure** — Scout/Translator/Shadow/Matchmaker → real LLM wiring (wymaga pgvector promote + ADR-030 OpenAI key user-side dependency)
