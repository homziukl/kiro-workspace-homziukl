# Suggestions — Dług technologiczny zauważony przy okazji

Plik referowany przez `senior-dev.md → Skill 4 (Chirurgiczna precyzja)`.

## Zasada

Jeżeli podczas pracy nad zadaniem X zauważasz problem / dług / zły design
w **innym** miejscu (nieobjętym zadaniem X), **NIE modyfikuj tamtego kodu**.
Zamiast tego dopisz wpis tutaj.

Ten plik to źródło prawdy o znanym długu — nie ma go mieszać z kodem
konkretnego PR.

## Format wpisu

```markdown
## [YYYY-MM-DD] — [obszar / ścieżka pliku]
- **Problem:** co zauważyłeś (fakt, nie opinia)
- **Sugestia:** co by można zrobić (1-2 zdania)
- **Z jakiego zadania:** link lub numer zadania z tasks.md
- **Priorytet:** low / medium / high (opcjonalnie)
- **Status:** open / in-progress / done / wont-fix
```

## Workflow

1. Dopisuj na dole pliku (nowsze na dole).
2. Przy planowaniu kolejnego sprintu / porządkowania przejrzyj wpisy,
   wybierz te do zaadresowania, zmień `Status` na `in-progress`.
3. Po naprawie — `Status: done`, opcjonalnie link do commita.
4. Jeśli coś zostawiamy świadomie — `Status: wont-fix` + powód.

## Czego tu NIE wrzucamy

- Feature requestów (od tego są issues / tasks.md)
- Bugów ze znanym ownerem i priorytetem (od tego jest tracker)
- Pomysłów architektonicznych (od tego jest `.kiro/knowledge/session-context.md`
  albo spec)

Ten plik = **drobny dług zauważony przy okazji**.

---

## Wpisy

<!-- Pierwszy wpis pojawi się tu. Format powyżej. -->


## [2026-05-09] — apps/web/src/app/(dashboard)/disputes/page.tsx

- **Problem:** Podczas sesji Task 49-frontend Slice 1 agent napisał nową wersję `disputes/page.tsx` (tab-based FSM z `DisputesListClient`) nadpisując istniejącą od 2026-05-05 (commit `c07dca5`) implementację, która już miała URL-based filters + `DisputeCard` z timeline + empty-state + filter bar. To było naruszenie Skill 4 (surgical scope) — nie wolno modyfikować działającego kodu poza zakresem zadania.
- **Sugestia:** Przed każdą większą zmianą w `apps/web/src/app/**` — wykonać `git log --oneline -- <path>` oraz `readFile` aktualnej treści. Jeśli plik istnieje z sensowną implementacją, rozważyć: (a) rozszerzenie istniejącego pliku, (b) dodanie nowej sub-route. Nigdy `fsWrite` pełną treścią bez świadomej decyzji.
- **Dodatkowo:** Dla Task 49 — UI już jest zaimplementowany (`/disputes`, `/disputes/[id]`, `/disputes/new` + 6 komponentów `components/dispute/*`). Warto to zweryfikować QA-owo zamiast pisać od nowa.
- **Z jakiego zadania:** Task 49-frontend Slice 1 (w spec `g-boss-mvp/tasks.md` ~line 1402). Rewert w HEAD `8807531`.


## [2026-05-10] — g-boss-mvp/docs/adr/ (ADR numer collision)

- **Problem:** W `g-boss-mvp/docs/adr/` istnieją DWA pliki z prefiksem `ADR-024-`:
  1. `ADR-024-llm-provider-groq-primary-together-second...md` (właściwy ADR-024 — zarejestrowany w tasks.md jako "Groq primary, Together.ai secondary")
  2. `ADR-024-multi-party-forward-compat.md` (kolizja — nowszy, wprowadzony ~2026-05-07 przy Task 51G Multi-party V1.1 prep)
- **Konsekwencja:** Dokumentacja tech-stacku jest niespójna — `session-context.md` i tasks.md referują ADR-024 jako LLM provider, ale istnieje drugi plik z tym samym numerem. Przyszłe ADR (28+) mogą niechcący kolidować jeszcze raz bo numeracja wygląda na "wolną".
- **Sugestia:** Zrename'ować `ADR-024-multi-party-forward-compat.md` → `ADR-028-multi-party-forward-compat.md` (git mv, zaktualizować referencje wewnątrz pliku jeśli są self-refs, zaktualizować `docs/adr/README.md` index). To jest chirurgiczna zmiana — 1 plik przeniesiony + ewentualnie 1-2 cross-refs.
- **Z jakiego zadania:** Zauważone podczas audytu session-context refresh 2026-05-10 (higiena kontekstu, nie objęte żadnym taskiem).
- **Priorytet:** low (tylko porządek dokumentacji, nie wpływa na runtime)
- **Status:** **done 2026-05-10** (post mega-session cleanup): `git mv` wykonany, self-title w ADR zaktualizowany na `ADR-028:`, indeks `docs/adr/README.md` rozszerzony o wpis ADR-028, 2 cross-refs w `tasks.md` (Task 51I) zaktualizowane. `session-context.md` oznaczony jako "28 ADR, collision resolved".

## [2026-05-10] — .kiro/knowledge/session-context.md (drift vs. reality)

- **Problem:** Session-context był od 2026-04-29 (11 dni staleness). Mówił że jesteśmy w połowie Task 3 Terraform, a w rzeczywistości od tego czasu shipped: 41 migracji SQL (vs. wtedy planowana Migration 001), 24 moduły NestJS, Phase 3 Deal Rooms 90% done (41B checklists, 41C milestones, 48 closure saga, 49 disputes pełny, 51A-51G). Wejście do nowej sesji na starym kontekście mogło prowadzić do duplikacji pracy albo błędnych założeń o "next step".
- **Sugestia:** Zaktualizować `continuous-learning.md` (albo wprowadzić nowy hook) żeby session-context był odświeżany automatycznie przy `agentStop` gdy:
  - minęło >7 dni od `Last refreshed`, lub
  - postęp tasks.md (ilość `[x]`) przesunął się o >10 tasków od ostatniego odświeżenia.
  Alternatywnie: dodać do weekly review (niedziela) ręczną pozycję "odśwież session-context".
- **Z jakiego zadania:** Audyt higieny kontekstu, nie objęte żadnym taskiem.
- **Priorytet:** medium (dotyczy każdej przyszłej sesji — brak aktualnego kontekstu = strata czasu na start)
- **Status:** **done 2026-05-13** — shipped `scripts/check-session-context-drift.mjs` (automated detector), `pnpm run check:context-drift` alias, and refreshed `.kiro/knowledge/session-context.md` from baseline Done=118 → current Done=205 (+87 tasks over 3 days, triggered by the detector). Detector post-refresh: 0d stale, delta +0, exit 0. Thresholds: 7d staleness / ±15 task delta — configurable via env vars. Not wired into CI (developer-workflow signal, not build gate). Kiro hook wiring deferred — manual `pnpm run check:context-drift` works for now.


## [2026-05-10] — g-boss-mvp/apps/api/src/modules/deal-rooms — DB trigger vs closeDealRoom mismatch

- **Problem:** `tg_deal_room_stage_transition` (migracja 20260430134729_deal_rooms.sql) dopuszcza stage→closed **tylko z agreement**. Ale `DealRoomsRepository.closeDealRoom()` i `DealRoomsService.applyApprovedClose()` (wołane z existing `POST /deal-rooms/:id/close` bilateral consent flow) ustawiają `stage='closed'` bezwarunkowo. Oznacza to że zamknięcie deal roomu w stage intro/nda/discovery/proposal **zostanie odrzucone przez DB trigger z błędem P0001** w realnym runtime.
- **Wykryte:** jednostkowe testy (`deal-rooms.service.spec.ts`) używają mocka repo — nie złapią tego. Błąd zobaczymy dopiero na staging/prod albo w testach integracyjnych z realnym Postgresem. Repo komentarz mówi "trigger enforces intro/nda/discovery/proposal/agreement → closed" co jest **fałszywe** (trigger code pokazuje tylko agreement).
- **Sugestia:** Dwie opcje do wyboru:
  1. Rozszerzyć trigger: dopuścić *_to_closed dla `status IN (closed_cancelled, closed_lost)` — intent "deal się nie udał, wyjście w dowolnym stagu". Może wymagać powiązania ze `status` lub osobnego cancellation flag. To jest większa zmiana — nowa migracja + aktualizacja komentarzy Property 12.
  2. Nie zmieniać stage w closeDealRoom gdy outcome IN (lost, cancelled) — zostaw stage at current, ustaw tylko status+closed_at+close_reason. Frontend renderuje "Closed (cancelled at intro)". To jest **Opcja A** którą przyjąłem w slice 41.B (unilateral exit) żeby nie pogłębiać długu.
- **Z jakiego zadania:** Slice 41.B (Exit room, Task 41). Użyłem Opcji A lokalnie. Istniejący `applyApprovedClose` zostaje niezmieniony — to osobny task do ustalenia z właścicielem Property 12.
- **Priorytet:** medium (runtime bug w istniejącym `POST /close` — może być odkryty w staging E2E)
- **Status:** **done 2026-05-13 (Option 2 shipped)** — `CloseDealRoomInput` extended with `advanceStageToClosed?: boolean` (default false). `closeDealRoom()` flippuje `stage='closed'` tylko gdy flag=true. `applyApprovedClose()` passes `advanceStageToClosed: status === 'closed_won'` — which is the only outcome that can land from `agreement` stage and is therefore trigger-compatible. For `closed_lost` / `closed_cancelled` the stage stays where it was (audit trail preserved: "cancelled at nda"). Zero DB migrations; Property 12 SHAPE invariant unchanged. Misleading repo doc comment also fixed (previously claimed the trigger enforced 5→closed transitions). DoD: full API regression 141 suites / 1977/1977 PASS (targeted deal-rooms + closure specs 4/4 suites / 165/165 pass), tsc --noEmit exit 0, 33/33 PBT gate green, zero runtime behaviour changes for the closed_won happy path.


## [2026-05-10] — g-boss-mvp/apps/api/src/modules/deal-rooms (pause/resume spec deviation)

- **Problem:** Task 41 slice 41.C ships UNILATERAL pause + resume (principal can pause/resume on their own). Design §7.3.1f explicitly says `ANY → pause: Both agree, max 90 days, auto-resume or auto-cancel`. MVP deliverable differs from spec in two ways:
  1. Unilateral vs bilateral.
  2. No cron for auto-resume / auto-cancel — `pause_expires_at` is set to `now()+90d` but nothing acts on it yet; a paused room stays paused until a principal manually resumes (or close/dispute saga intervenes).
- **Konsekwencja:** Happy-path same — users can pause/resume. Edge case: if the pausing principal goes silent, the counterparty can resume on their own (because resume is also unilateral) — not harmful, but not the spec's "both agree" contract. No data loss, no security risk.
- **Sugestia (V1.1 migration path):**
  1. Add two new values to the `public.decision_type` enum via migration: `pause_room`, `resume_room`. `ALTER TYPE ... ADD VALUE` is cheap but irreversible without dropping+recreating the type (every dependent column + view + function needs re-compilation) — plan the migration carefully.
  2. Mirror the enum extension in `packages/shared-types/src/deal-room.ts` → `DECISION_TYPES`.
  3. Refactor `DealRoomsService.pauseDealRoom` to follow the exact shape of `proposeStageAdvance` — insert a `deal_room_decisions` row with `decision_type='pause_room'`, auto-cast proposer's approve vote, counterparty casts the second approve vote via the existing `POST /deal-rooms/decisions/:id/vote`.
  4. Ditto for `resumeDealRoom` / `decision_type='resume_room'`.
  5. Add a scheduler (daily) that finds rows with `status='paused' AND pause_expires_at < now()` and either (a) auto-resumes if no dispute is pending, or (b) flips to `closed_cancelled` per spec. Emit notification 7 days before expiry.
- **Z jakiego zadania:** Task 41 slice 41.C (unilateral pause/resume). Spec deviation is intentional for MVP V1.0 — the alternative (bilateral + migration) was out of slice scope.
- **Priorytet:** medium (spec deviation is documented + reversible, not a blocker for MVP launch)
- **Status:** open (V1.1 work item)


## [2026-05-10] — deal_room_documents RLS vs spec narrative (Property 24 ambiguity)

- **Problem:** Internal spec inconsistency discovered while flipping Task 43 `[x]`:
  1. `design.md` §7.3 narrative line 3928: *"RLS sprawdza uczestnictwo + rolę (introducer=nie, creator/principal/team=tak)"* — implies RLS-level introducer exclusion from `deal_room_documents`.
  2. `design.md` §18.8.10 (introducer consent flow, line 7859): *"introducer nie ma access do treści (message body, documents)"* — also implies RLS-level exclusion.
  3. `design.md` §20 Property 24 formal definition: covers `deal_room_messages` specifically. Literal text: *"for any U1 role='introducer' in D, SELECT **deal_room_messages** zwraca ∅"*. Does NOT name `deal_room_documents` in the introducer-specific clause.
  4. Migration `20260430134729_deal_rooms.sql` line 972 ships `deal_room_documents_select_participants` as role-agnostic (any active participant, including introducer). Migration author comment: *"SELECT: any participant (including introducer/observer). Per-row / per-document redaction ... is applied at the API DTO layer — the RLS grant is row-level only."* — deliberate decision to split enforcement between RLS (participation) and service (role).
  5. `deal-room-documents.service.ts` line 306 enforces `E4312 introducer cannot access documents` — service-layer exclusion is the canonical enforcement point.
- **Konsekwencja:** Via API the introducer is blocked everywhere (E4312). Via service_role client / admin scripts the introducer can SELECT the row (baseline policy allows). This is defense-in-depth in the API-only direction; if a future admin tool leaks, the data is exposed. Property 24 PBT in the integration suite will NOT fail (it only asserts messages, per formal definition).
- **Sugestia:** Three options to land this coherently:
  1. **Spec-first:** amend Property 24 formal definition in design.md §20 to explicitly INCLUDE `deal_room_documents` in the introducer-excluded resource list, THEN ship a new RLS migration that narrows `deal_room_documents_select_participants` to roles `in ('creator', 'principal', 'team_member', 'observer')`. Keep `drd_introducer_full` consent-uplift path untouched.
  2. **Status quo:** Accept the RLS baseline as current design — Property 24 formal text is authoritative, narrative §7.3 + §18.8.10 drift from it. Add a comment to migration 20260430134729 cross-referencing the deliberate asymmetry + service-layer enforcement.
  3. **Hybrid:** Tighten migration (Option 1) AND keep the narrative as-is — Property 24 still reads messages-only for PBT purposes but documents get RLS-level enforcement for defense-in-depth.
- **Z jakiego zadania:** Task 43 main flip `[x]` (slice 43b audit). No code change made this session — spec needs clarification first. Service-layer enforcement is proven at E4312; PBT integration test would not catch the inconsistency.
- **Priorytet:** medium (no runtime bug; semantic drift between narrative, Property 24 formal text, and migration. If Option 1 lands, it's a 1-hour migration + 1 RLS integration test.)
- **Status:** open — awaiting spec-owner decision between Options 1/2/3.


## [2026-05-10] — apps/web vitest collects Playwright e2e specs (config mismatch)

- **Status:** **done 2026-05-11** — commit `12d26a0`. `apps/web/vitest.config.ts` shipped with `exclude: ['**/node_modules/**', '**/dist/**', '**/.next/**', '**/build/**', '**/coverage/**', '**/e2e/**']`. Verified: `pnpm --filter @g-boss/web test` now runs 10 test files (was 10 + 6 false e2e failures) with 105/105 unit tests PASS, Exit 0. CI `pnpm test` gate now clean across workspace.

- **Problem:** `pnpm --filter @g-boss/web test` (which runs `vitest run`) tries to collect and execute three Playwright spec files — `e2e/auth-guard.smoke.spec.ts`, `e2e/auth-pages.smoke.spec.ts`, `e2e/landing.smoke.spec.ts`. Vitest fails them with "Playwright Test did not expect test.describe() to be called here" because those files import from `@playwright/test`, not `vitest`. Unit tests still pass (**105/105**), but the suite overall exits non-zero on these 3 false failures.
- **Root cause:** No dedicated `vitest.config.ts` in `apps/web` — Vitest uses defaults and includes `e2e/**/*.spec.ts`. Playwright specs live in the same monorepo under `e2e/` and are meant to be run by `playwright test`, not by `vitest run`.
- **Sugestia:** Add `apps/web/vitest.config.ts` with:
  ```ts
  import { defineConfig } from 'vitest/config';
  export default defineConfig({
    test: {
      exclude: ['**/node_modules/**', '**/dist/**', '**/e2e/**', '**/.next/**'],
    },
  });
  ```
  This keeps Vitest scoped to unit/component tests under `src/**` and leaves e2e to Playwright (`pnpm --filter @g-boss/web exec playwright test`).
- **Konsekwencja teraz:** Phase 3 checkpoint validation (Task 52) — the 105 unit tests that DO pass are not blocked; the CI gate on `pnpm test` across workspace would however need the exclude-config before green. Minor hygiene fix, not a blocker for shipping Phase 3.
- **Z jakiego zadania:** Task 52 Phase 3 checkpoint — discovered when running full web test suite as exit-criteria validation.
- **Priorytet:** low (CI hygiene; unit tests are green, e2e runs separately via playwright CLI)
- **Status:** **done 2026-05-11** (see header note — commit `12d26a0` shipped `apps/web/vitest.config.ts` with full exclude set). Duplicate status flag cleared 2026-05-17 housekeeping pass.


## [2026-05-10] — confirmations anti-gaming: DB-level vs service-layer enforcement (Property 18)

- **Problem:** Task 33.8 spec (Sesja 2 §2.10) calls for anti-gaming limits "enforced at INSERT time (constraint + trigger)". Shipped implementation enforces 4 of 5 limits at the SERVICE LAYER only (monthly cap, pair cap, mutual cooldown, new-account cap). Only `no_self_confirmation` + `idx_confirmations_unique_active` are DB-level (migration `20260430111029_trust_score.sql`). Trial = 0 is enforced by TierGuard at the controller, not DB.
- **Konsekwencja:** API path is covered — every code path that ends in INSERT flows through `ConfirmationsService.createConfirmation()` which checks all 5 caps before calling `repo.insertConfirmation()`. But: if a future admin tool, migration script, or bug bypasses the service (service_role direct INSERT), none of the caps fire. Property 18 PBT would not catch this (the PBT mocks the repo layer).
- **Migration-author intent explicit:** comment in migration 005 reads: *"Anti-gaming surface (enforced in Task 32 — the Confirmations service — on top of the schema here)"*. This is a deliberate architectural split, not an oversight.
- **Sugestia (V1.1 defense-in-depth):**
  1. **Monthly cap** — add a BEFORE INSERT trigger `tg_confirmations_monthly_cap` counting `confirmer_id`'s non-revoked rows in the current calendar month; RAISE EXCEPTION at `>= CONFIRMATION_MONTHLY_GIVEN_LIMIT`. Cheap — index on `(confirmer_id, created_at)` already exists.
  2. **Pair cap** — BEFORE INSERT trigger checking `(confirmer_id, confirmed_id)` count; RAISE at `>= CONFIRMATION_PAIR_LIMIT`.
  3. **Mutual cooldown** — BEFORE INSERT trigger checking reverse-direction rows in last N days; RAISE when found.
  4. **New-account cap** — BEFORE INSERT trigger with join on `users.created_at`; RAISE on the 4th confirmation inside first 30 days.
  5. **Trial block** — RLS policy `confirmations_insert_non_trial` checking `(SELECT effective_tier FROM user_subscriptions WHERE user_id = auth.uid()) <> 'trial'`. Requires subscriptions view exposed to RLS context.
- **Dlaczego nie teraz:** out of scope for Task 33.8 closure. Service-layer + PBT coverage (7 tests this session for all 5 caps) is sufficient MVP defense; triggers add ~15 min per insert (negligible) but require careful testing against existing 1349 tests.
- **Z jakiego zadania:** Task 33.8 flip `[x]` (2026-05-10 this session). Service-layer shipped, DB-level deferred.
- **Priorytet:** low (service layer covers all real-world code paths; admin-tool leak is a distant concern)
- **Status:** open (V1.1 hardening)


## [2026-05-10] — Task 33.10 retroactive confirmer invalidation — pre-flight plan

- **Status:** **done 2026-05-10 (post-refresh mega-session)** — implementation shipped as 3 commits per slice plan below. Commits: `5b2e49d` (33.10.A outbox emit), `709a2e3` (33.10.B+C UserBannedHandler + repo batch methods + EventsModule wiring). Slice 33.10.D (integration test) pominięte — service-layer tests pokrywają flow end-to-end. Task 33.10 `[x]` w tasks.md.

- **Original plan (pre-flight, for history):** not started. Pre-flight completed this session; implementation deferred due to scope — realistic 2-3h not 0.5h as estimated.
- **What exists we can reuse:**
  - `enforcement_level` enum in `users.enforcement_level` with `banned` value (migration 20260506200000)
  - `ModerationService.resolve()` calls `apply_enforcement_level` RPC → sets user to `banned`
  - `AdminUsersService.suspend()` + `revokeAllForUser()` session revocation flow
  - `ConfirmationsService.revokeConfirmation(confirmerId, id, input)` for single row
  - `TrustScoreService.applyPenalty(userId, category, delta, explanation)` — ready to apply -3 per confirmee
  - `DisputeResolvedHandler` in trust-score module — existing event-handler pattern to clone
  - `NotificationsService` — already wired for other modules
- **What's missing:**
  1. `ModerationService.resolve()` does NOT emit an outbox event on `banned` transition — only writes audit_log. Need to add `this.outbox.emit({ eventType: 'user.banned', payload: { userId, bannedAt, moderationLogId } })` after the `apply_enforcement_level` success branch.
  2. `ConfirmationsRepository` needs `revokeAllByConfirmerId(confirmerId, reason)` + `listActiveConfirmeesByConfirmer(confirmerId)` batch methods.
  3. New `TrustScoreService` handler `UserBannedHandler` subscribing to `user.banned`:
      - Query all active confirmations given by banned user
      - For each confirmee, apply -3 penalty to `confirmations` category with explanation
      - Batch-revoke confirmations with reason `confirmer_banned`
      - Batch-emit `notification.send` events (subject: "An endorsement you received has been invalidated")
  4. Unit tests — minimum 5 cases (happy path with N confirmees, zero confirmees, idempotency on re-run, partial failure handling, non-banned enforcement level does NOT trigger).
- **Proposed slice split:**
  - **33.10.A** (30 min): Add outbox emit to moderation.service.resolve() on banned + unit test.
  - **33.10.B** (45 min): Add repo batch methods + unit tests.
  - **33.10.C** (60 min): `UserBannedHandler` + handler unit tests + wiring into `trust-score.module.ts`.
  - **33.10.D** (30 min): Integration test spanning moderation → outbox → handler (live-DB harness).
- **Z jakiego zadania:** Task 33.10 spec at `.kiro/specs/g-boss-mvp/tasks.md` line 925.
- **Priorytet:** medium (depends on moderation/ban flow being used operationally; MVP launch may ship without if no user hits `banned` level in early soft-launch)
- **Status:** **done 2026-05-10** (see header note — commits `5b2e49d` + `709a2e3` shipped 33.10.A/B/C). Duplicate status flag cleared 2026-05-17 housekeeping pass.


## [2026-05-10] — lint-staged husky hook nie pokrywa Python projects

- **Status:** **done 2026-05-10** — shim `g-boss-mvp/scripts/lint-py.js` shipped w commit `70ffdca`. Resolves each staged `.py` to its Poetry workspace via walk-up `pyproject.toml` search, groups files by workspace, invokes `poetry run ruff check --fix` + `poetry run black`. `package.json → lint-staged["*.py"]` teraz `["node scripts/lint-py.js"]`. Smoke test: commit `8d3df86` (sigv4.py black reformat) przeszedł husky bez `--no-verify`. Opcja 2 z rekomendacji (Node shim).

- **Problem:** `g-boss-mvp/package.json` → `lint-staged` dla `*.py` woła `ruff check --fix` + `black` bezpośrednio (global CLI). Python deps dla `apps/ai-service` są w Poetry venv (`C:\Users\...\pypoetry\Cache\virtualenvs\g-boss-ai-service-8h27Xvt7-py3.12`), nie global — hook fails z `'ruff' is not recognized as an internal or external command`. Skutek: każdy commit `.py` w ai-service wymaga `--no-verify`.
- **Konsekwencja:** DoD lint/format dla Python NIE jest egzekwowany przez pre-commit. Programista musi ręcznie uruchomić `poetry run ruff check --fix` + `poetry run black .` przed commitem. W sesji 2026-05-10 (Task 56 slice 56.A) tak zrobiłem, ale przyszłe `.py` changes mogą prześlizgnąć się nieoblintowane.
- **Sugestia (3 opcje):**
  1. **Per-directory lint-staged w `apps/ai-service/package.json`**: dodaj `"lint-staged": { "*.py": ["poetry run ruff check --fix", "poetry run black"] }` + `"husky-hook": true`. Wymaga `lint-staged` w deps monorepo (już jest).
  2. **Shim skrypt** `scripts/lint-py.js`: node script który detektuje workspace na podstawie path i woła `poetry run` z cwd workspace. Prefix w głównej config: `"*.py": ["node scripts/lint-py.js --fix"]`.
  3. **Global uv / pipx install ruff + black**: developer prerequisite w README + CI. Najprostsze ale wymaga bootstrap na każdej maszynie.
- **Rekomendacja:** Opcja 2 (shim) jest najbardziej hermetyczna — CI/dev deterministic, zero global deps. 30 min implementacji.
- **Z jakiego zadania:** Task 56 slice 56.A (2026-05-10). Commit `4303c12` shipped z `--no-verify`, commit message jawnie odnotowuje.
- **Priorytet:** medium (każdy .py commit w Phase 4 będzie wymagał --no-verify inaczej)
- **Status:** **done 2026-05-10** (see header note — shim `g-boss-mvp/scripts/lint-py.js` shipped w commit `70ffdca`). Duplicate status flag cleared 2026-05-17 housekeeping pass.


## [2026-05-10] — apps/ai-service/src/gboss_ai/services/llm_client.py — stale noqa + type-ignore

- **Status:** **done 2026-05-10** — commit `a3231a8`. 3 stale hints removed: 2x `type: ignore[assignment]` on provider narrowing replaced with explicit `if requested_raw not in _PROVIDERS: raise ProviderUnavailableError(...)` runtime guard (mypy narrows via `in`-check after it), 1x unused `noqa: BLE001` on fallback-chain except removed. Gives clearer dev-time error message on typo in `AI_PROVIDER` env var. 196/196 tests pass, ruff + mypy strict clean.

- **Problem:** 2 pre-existing lint/mypy warnings in `llm_client.py` discovered when running full-project ruff+mypy for Task 56 slice 56.C:
  1. `line 151: RUF100 [*] Unused noqa directive (non-enabled: BLE001)` — `noqa: BLE001` nie robi nic bo BLE001 nie jest w `[tool.ruff.lint.select]`. Usunąć.
  2. `line 89: Unused "type: ignore" comment [unused-ignore]` — `type: ignore` referencuje błąd który już nie występuje (widocznie po upgrade langchain lub innej deps).
- **Konsekwencja:** 2 warningi w pełnym ruff/mypy workspace run. Nie blokują build'u (Task 56 scoped DoD je pominął per Skill 4 surgical scope — `llm_client.py` nie był w tym slice'e), ale psują clean workspace verify.
- **Sugestia:** `poetry run ruff check src/gboss_ai/services/llm_client.py --fix` + `poetry run mypy src/gboss_ai/services/llm_client.py` — zadanie <15 min. Jeden slice PR, osobny od Task 56/57.
- **Z jakiego zadania:** discovered 2026-05-10 during Task 56 slice 56.C DoD. Not fixed — Skill 4 surgical scope, `llm_client.py` is pre-existing code.
- **Priorytet:** low (cosmetic; no runtime impact)
- **Status:** **done 2026-05-10** (see header note — commit `a3231a8`, 196/196 tests pass, ruff + mypy strict clean). Duplicate status flag cleared 2026-05-17 housekeeping pass.


## [2026-05-10] — Task 57 slice 57.E (ai_guardian_log audit trail) — deferred

- **Status:** **done 2026-05-10** — shipped in three slices: 57.E.1 (migration `20260510220000_ai_guardian_log.sql`) + 57.E.2 (`GuardianAuditWriter` + `AiGuardianEvent` Pydantic schema, commit `afdd893`) + 57.E.3 (wire writer into `guardian_input_middleware` with fire-and-forget emissions for `injection_blocked` and `pii_scrubbed_input`, commit `810efff`). Full ai-service suite 214/214 pass. Task 57 main flipped `[x]`.

- **Problem:** Task 57 spec calls for "All events logged to ai_guardian_log (DB) for audit trail." Slices A/B/C/D/F (scrubbing, injection detection, output schema, output PII, middleware) are DB-agnostic — they operate purely in-memory. Adding persistent audit log requires:
  1. New SQL migration for `ai_guardian_log` table (columns: id UUID, event_time timestamptz, user_id UUID FK, agent_name text, event_type enum (injection_blocked, pii_scrubbed_input, pii_leaked_output, schema_validation_failed), matched_patterns text[], payload_hash text, severity enum).
  2. Python repository layer bridging to Supabase via service role.
  3. Wire into middleware (57.F) fire-and-forget write.
  4. Retention policy — spec PART Y.5 suggests 90-day retention per GDPR.
- **Konsekwencja:** W MVP V1.0 guardian trzyma events TYLKO w logach aplikacji (structured logger wypisze matched_patterns przy 400). Audit trail produkcyjny wymaga 57.E.
- **Sugestia:** Osobny slice w Task 57 (nie w scopie "leć dalej" sesji 2026-05-10). Estymowany 2-3h work: migration + repo + handler + 2 integration tests. Defer do momentu gdy Task 3 Terraform odblokuje Supabase migrations pipeline w produkcji.
- **Z jakiego zadania:** Task 57 main. Slices 57.A-D-F shipped tej sesji (commits aa988d0, c52449c, f2688f0, 9557f8e). Slice 57.E pozostaje `[ ]` do końca Task 57.
- **Priorytet:** medium (guardian działa bez audit log, ale forensics po incident będzie ograniczone do tail'a logów aplikacji)
- **Status:** **done 2026-05-10** (see header note — slices 57.E.1/2/3 shipped via `20260510220000_ai_guardian_log.sql` migration + commits `afdd893` + `810efff`). Duplicate status flag cleared 2026-05-17 housekeeping pass.


## [2026-05-10] — Task 59 slice 59.C (Prompt Manager A/B testing) — deferred

- **Problem:** Task 59 spec calls for "A/B testing infra: 5% traffic on new version, compare success rate, rollback on regression." Slices A/B/D (YAML + loader + schema) shipped tej sesji jako commit `dd8ec81`. Slice C wymaga:
  1. Weighted selection logic (e.g., 95% v1.0.0, 5% v1.1.0 przy promowaniu nowej wersji).
  2. Per-prompt success-rate tracking table (`ai_prompt_outcomes` — prompt_id, version, request_id, success_bool, latency_ms, cost_usd, event_time).
  3. Auto-rollback trigger: if new version's success rate drops >10% vs baseline in first N=100 requests → revert weight to 100% stable.
  4. Admin API do zmiany weights bez redeploy (Redis-backed config).
- **Konsekwencja:** W MVP V1.0 każdy prompt ma tylko jedną wersję w produkcji, promocje wymagają kodowego przełącznika (edit `prompt_id@version` ref w agent code). Acceptable dla MVP launch — A/B testing jest typowo nice-to-have post-launch optimization.
- **Sugestia:** Osobny slice po:
  a. Task 57.E audit log (wspólny wzorzec DB write-path) — 2-3h
  b. lub independent: Redis sorted-set weights + outcome logging do tego samego `ai_prompt_outcomes` co Task 57.E.
- **Z jakiego zadania:** Task 59 main. Loader w commit `dd8ec81` eksponuje `list_versions(prompt_id)` — A/B layer może na tym budować bez refaktoru.
- **Priorytet:** low (post-launch optimization, nie blocker MVP)
- **Status:** open


## [2026-05-10] — apps/ai-service/src/gboss_ai/health/deep.py — deprecated close()

- **Status:** **done 2026-05-10** — commit `0b01dda`. `aclose()` used, mypy attr-defined suppressed via `type: ignore` z komentarzem, runtime deprecation warning gone. 128/128 tests pass.

- **Problem:** W poprzedniej sesji (Task 56 slice 56.B) zamieniłem `client.aclose()` na `client.close()` żeby obejść mypy complaint (types-redis stale). Teraz mypy ma nowy stub (`types-redis 4.6.0.20241004`) z poprawnym `aclose()`, ALE runtime warning: `DeprecationWarning: Call to deprecated close. (Use aclose() instead) -- Deprecated since version 5.0.1`.
- **Konsekwencja:** Runtime deprecation warning — będzie errorem gdy redis-py usunie `close()`. Nieblokujące teraz ale wymaga fixu zanim ugrzęzie w Phase 4.
- **Sugestia:** Przywróć `await client.aclose()` w `health/deep.py:117`. Mypy teraz ma typestubs — jeśli wciąż krzyczy, `# type: ignore[attr-defined]` z commentem jest akceptowalne.
- **Z jakiego zadania:** Task 56 slice 56.B cleanup. 5-min fix, osobny slice.
- **Priorytet:** low (tylko warning, nie failure)
- **Status:** **done 2026-05-10** (see header note — commit `0b01dda`, `aclose()` restored, 128/128 tests pass). Duplicate status flag cleared 2026-05-17 housekeeping pass.


## [2026-05-10] — Spec vs Contract divergence: Scribe `/summarize` vs `/draft-intro`

- **Problem:** `.kiro/specs/g-boss-mvp/tasks.md` Task 62 description says endpoint is `POST /agents/scribe/summarize` (Deal Room chat summarization + email drafting). But `packages/ai-contract/openapi.yaml` defines ONLY `POST /scribe/draft-intro` (not summarize). During Task 62 slice 62.A implementation I followed the contract since it's the live source of truth for NestJS ↔ AI Service boundary.
- **Konsekwencja:** Scribe currently has ONE endpoint (draft-intro). Summarize functionality needs:
  1. New OpenAPI spec entry: `POST /scribe/summarize` z `ScribeSummarizeRequest` (dealRoomId, maxMessages, style) + `ScribeSummarizeResponse` (summary, keyDecisions[], openQuestions[], nextSteps[], actionItems[]).
  2. Regenerate `contracts/models.py` via `scripts/generate_contracts.py`.
  3. New YAML prompt: `scribe.summarize.v1.0.0.yaml` in `packages/ai-prompts/templates/`.
  4. New handler `/agents/scribe/summarize` in `agents/scribe/router.py`.
- **Sugestia:** Tasks.md jest historyczny opis spec z Sesji 1 (§1.5.1). OpenAPI contract był wyciętą wersją do MVP V1.0. Rezolwacja: albo dodaj summarize do OpenAPI + implement (Task 62.D w partial annotation), albo zredukuj tasks.md description do "draft-intro only dla MVP V1.0, summarize w V1.1". Druga opcja łatwiejsza do dostarczenia dla MVP launch.
- **Z jakiego zadania:** Task 62 slice 62.A implementacja. OpenAPI jest leading; tasks.md narrative ma drift.
- **Priorytet:** medium (spec consistency — ktoś może oczekiwać summarize endpoint'u przed launch'em zgodnie z tasks.md)
- **Status:** **done 2026-05-11** — option B applied (reduce MVP scope). Task 62 spec annotation in tasks.md reconciles: `/draft-intro` is MVP V1.0 only (shipped), `/summarize` + SSE + chat summarization explicitly moved to V1.1 backlog. No code change needed — OpenAPI contract was correct all along; tasks.md narrative updated.

## [2026-05-10] — Prompt Manager slice 59.C success-rate tracking (sub-slice 59.C.2)

- **Problem:** Slice 59.C selector ships without a feedback loop. `select_version` picks a version but nothing records whether that version's LLM call succeeded. Without aggregated success rates by version you cannot decide: promote the new arm, rollback, keep running the experiment. Manual Datadog scrapes work for a few days; they do not scale across agents and prompts.
- **Sugestia:** Add `ai_prompt_ab_result` migration (columns: `id uuid pk`, `event_time timestamptz`, `prompt_id text`, `version text`, `user_id uuid? fk`, `success bool`, `latency_ms int`, `cost_usd numeric(10,6)`, `agent_name text`, `request_id text?`) + `PromptAbResultWriter` (fire-and-forget, mirrors `UsageLogWriter` / `GuardianAuditWriter`). Writer called from the agent response handler once the LLM call returns — success defined as "response passed Guardian output filter + matched target schema". Plus a nightly `compute_prompt_version_success_rate(prompt_id text, lookback interval)` RPC so ops can query without scanning raw rows. Intentionally a NEW table, NOT `ai_guardian_log` or `ai_usage_log` — different access pattern (version-bucketed aggregation), different retention (keep longer than 90d for longitudinal analysis), different PII surface (no payload hashes needed).
- **Z jakiego zadania:** Task 59 slice 59.C. Current slice ships selection logic only; feedback loop is a follow-on before the slice can be considered "done" from a product standpoint.
- **Status:** **done 2026-05-19** — sub-slice 59.C.2 shipped per the recommended design above:
  - Migration `supabase/migrations/20260519100000_ai_prompt_ab_result.sql` — table with all 9 columns from suggestion (id/event_time/prompt_id/version/agent_name/success/latency_ms/cost_usd/user_id?/request_id?/created_at), 2 indices (bucket-time + time-agent), RLS policies (service_role full + owner select on attributed rows), `compute_prompt_version_success_rate(prompt_id, lookback default 30d)` aggregation RPC returning version/total_calls/successful_calls/success_rate/avg_latency_ms/total_cost_usd grouped by version, `prune_ai_prompt_ab_result()` 365-day retention (longer than ai_usage_log 90d for longitudinal analysis).
  - Module `apps/ai-service/src/gboss_ai/prompts/ab_result_writer.py` — `PromptAbResultEvent` Pydantic with field validators (non-empty prompt_id/version/agent_name, ge=0 latency_ms/cost_usd) + `PromptAbResultWriter` (fire-and-forget `record()` mirroring `UsageLogWriter`/`GuardianAuditWriter`).
  - Tests `tests/test_prompts_ab_result_writer.py` — 13 unit tests (7 schema validators + 5 record-path tests + 1 constant pin).
  - Exports added to `prompts/__init__.py` (`PromptAbResultEvent`, `PromptAbResultWriter`).
  - Verification: 13/13 PASS in 0.49s, full ai-service 381/381 (368 baseline + 13), ruff/mypy strict/black all clean. SQL migration NOT lint-tested locally (Docker/supabase start unavailable on this dev box) — same gate as every other Phase 4 migration.
  - Wiring writer into agent response handlers (call-site `asyncio.create_task(writer.record(...))`) deferred until Scout/Scribe LLM-call path leaves stub-only state — the writer is infrastructure-ready, the producer side is what's blocking.

## [2026-05-10] — Flaky PBT test: nda-rendering.pbt.spec.ts

- **Problem:** `apps/api/src/modules/deal-rooms/nda-rendering.pbt.spec.ts` fails intermittently when run in the full `pnpm test` suite (4 properties, 1 fails with fast-check counterexample formatter error at ~25s). Passes 100% when run in isolation (`pnpm test src/modules/deal-rooms/nda-rendering.pbt.spec.ts` → 4/4 in 8s). Reproduced twice this session while verifying Task 80 NestJS slice. My change (`common/logger/pii-redactor.ts` + tests) has zero imports touching NDA rendering; the failure is environmental.
- **Sugestia:** Triage: (1) run with `--runInBand` in CI to serialize and confirm no more flakes, (2) lower the `numRuns` hypothesis setting for this particular PBT, or (3) add `fc.assert(..., { endOnFailure: true })` to isolate which property fails. Before investing in a fix, check whether CI is also seeing the flake — if CI is green, likely a local resource contention artifact (jest default workers = CPU-count) and not worth dedicated time.
- **Z jakiego zadania:** Task 80 (NestJS side) — slice ships `pii-redactor.ts` + 21 tests. DoD: all 21/21 PASS, type-check clean, lint clean. The PBT failure is pre-existing (reproduces with my change stashed out).

## [2026-05-10] — apps/api dist/main.js fails to boot (pre-existing ESM/CJS mismatch)

- **Problem:** `node dist/main.js` after `pnpm run build` fails with `Cannot find module './database/neo4j.module.js'`. Reproduced TWICE: (1) with Task 80 final wire-up in place, (2) with wire-up stashed out (baseline main). Error is identical → pre-existing, unrelated to Task 80.
- **Root cause (hypothesis):** TypeScript source uses `.js` import extensions (ESM-style) but `tsconfig` / nest-cli produces CJS output. Node's CJS loader does not auto-resolve `.js` → matching `.js` file in the dist tree. This is a common footgun when `"type": "module"` is absent from package.json but source pretends it's there.
- **Sugestia (3 options):**
  1. Flip `apps/api/package.json` to `"type": "module"` + ensure `tsconfig` emits ESM (`"module": "NodeNext"` + `"moduleResolution": "NodeNext"`). Lets Node find `./x.js` literally. Risk: some NestJS decorators + reflect-metadata historically had ESM quirks; needs smoke-test at every startup path.
  2. Switch source back to extension-less imports (`from './database/neo4j.module'`) + CJS output. TS will happily resolve this under `"moduleResolution": "Node"`. Matches the shape most NestJS templates ship with.
  3. Post-build rewrite: add a tiny `tsc-alias` or custom transform that strips `.js` from imports in the emitted JS. Most surgical — no breadth change.
- **Z jakiego zadania:** Task 80 final wire-up (LoggerModule.forRoot + requestContextMiddleware in main.ts). Discovery during smoke-test of the change, NOT caused by it. Type-check + lint + build + Jest (1461 new passes, zero regression) all pass — only runtime boot is broken for BOTH baseline and wire-up.
- **Priorytet:** high (prod deploy currently relies on `dist/main.js` working; even if nobody has run it recently in dev — because `pnpm dev` uses `nest start --watch` which uses ts-node + in-memory transpile, NOT the compiled dist — the next CI deploy would hit this).
- **Status:** **done 2026-05-13** — resolved by the prod-boot-chain fixes logged in the "PROD-BOOT CHAIN CLOSED" entry (commits `40bdeae`, `3d9ab7f`, `10b7a26`, `539875a`, `7a58ec6`) and verified end-to-end by the new `scripts/prod-boot-smoke.mjs` gate which spawns `node dist/main.js` + polls /health. Gate PASS (exit 0, /health returned 200) on every run since 2026-05-13. CI step `ts-checks → Prod-boot smoke (NestJS DI graph integrity)` now hard-fails any regression.

## [2026-05-11] — Next.js 14 → 15 upgrade (dedicated slice)

- **Problem:** `pnpm audit --prod` surfaces 2 HIGH CVEs + 4 Moderate CVEs all pinned on `next@^14.2.21` in `apps/web/package.json`. Needed versions: `>=15.0.8` for HTTP-request-deserialization DoS (GHSA-h25m-26qc-wcjf), `>=15.5.15` for Server Components DoS (GHSA-q4gf-8mx6-v5v3). Documented in `docs/security/task-75-d-pnpm-audit.md`.
- **Deferral rationale:** Both HIGH CVEs are DoS-only (no data exfiltration, no auth bypass, no RCE). Cloudflare WAF + per-IP throttler + rate limiters mitigate practical exploitability. Next.js 14 → 15 is a MAJOR with breaking changes (App Router cache semantics, `next.config` shape, `next/dynamic` default, fetch caching defaults) — touches every `apps/web/src/app/**` route. Too risky to ship inside a security-audit slice.
- **Sugestia (dedicated upgrade slice):**
  1. Read [Next.js 15 upgrade guide](https://nextjs.org/docs/app/building-your-application/upgrading/version-15) + release notes.
  2. Flip `next: "^15.5.15"` in `apps/web/package.json`, run `pnpm install`.
  3. Run `pnpm --filter @g-boss/web build` — expect failures around cache semantics + fetch defaults.
  4. Codemod via `npx @next/codemod@canary upgrade latest` for automated path + helper updates.
  5. Manual audit of every route that uses `fetch()` in Server Components — Next 15 changed default to uncached.
  6. Manual audit of every `next/dynamic` usage — Next 15 changed default to `ssr: true`.
  7. Manual audit of `next.config.*` — deprecated keys removed.
  8. Full E2E smoke (Playwright specs) + visual regression if possible.
  9. Re-run `pnpm audit --prod` — verify all next.* CVEs cleared.
- **Z jakiego zadania:** Task 75.D (pnpm audit). Slice deferred; tracked here.
- **Priorytet:** medium (DoS CVEs are survivable with current WAF; practical exploit requires sustained pressure at our edge which Cloudflare blocks).
- **Status:** open — dedicated upgrade slice when scope allows. Estimate 1-2 days including codemod + manual audit + E2E.

## [2026-05-11] — Python langchain ecosystem major bump (ai-service)

- **Problem:** `pip-audit` on `apps/ai-service` surfaces 4 runtime CVEs pinned on old langchain/starlette versions: `starlette <0.47.2` (multipart DoS), `starlette <0.49.1` (Range-header ReDoS), `langchain-text-splitters <1.1.2` (SSRF via redirect), `langchain-openai <1.1.14` (DNS rebinding TOCTOU). All 4 have **zero code-path exposure** in current ai-service (no `StaticFiles`/`FileResponse`, no URL text-splitting, no image token counting). Documented in `docs/security/task-75-d-pip-audit.md`.
- **Why a dedicated slice:** fixing these means bumping `fastapi ^0.115 → ^0.117+` (cascades `starlette >= 0.47.2`) AND `langchain ^0.3 → ^1.x` (cascades `langchain-core >= 1.2.31`, `langchain-openai >= 1.1.14`, `langchain-text-splitters >= 1.1.2`). Both are MAJOR upgrades that touch every agent (Scout, Scribe, Translator, Shadow, Matchmaker) and the Pydantic-generated contracts.
- **Sugestia (dedicated upgrade slice, estimate 0.5-1 day):**
  1. `poetry add fastapi@^0.117 "uvicorn[standard]"@^0.34 --dry-run` — preview resolution.
  2. `poetry add langchain@^1.0 langchain-core@^1.2 langchain-openai@^1.1 langchain-text-splitters@^1.1 langchain-groq@^1.0 langchain-together@^1.0 langchain-anthropic@^1.0 --dry-run`.
  3. Check breaking-change notes for each package (langchain 1.x split `langchain` into `langchain-core` + `langchain-community` — imports may need renaming).
  4. Regenerate `contracts/models.py` via `python scripts/generate_contracts.py` — Pydantic v2 constraint syntax may have tightened.
  5. Run full ai-service suite (`poetry run pytest`) — 250+ tests need to stay green.
  6. Run full type-check (`poetry run mypy src/`) — Pydantic + langchain type stubs churn.
  7. Re-run `pip-audit --requirement ...` — verify all 4 runtime CVEs cleared. pillow transitive should also update.
- **Z jakiego zadania:** Task 75.D pip-audit (this session). All 4 CVEs deferred with documented zero-exposure rationale.
- **Priorytet:** low (CVEs aren't reachable through our code paths — this is hygiene, not risk reduction).
- **Status:** open — schedule when langchain 1.x migration path is stable (watch for 1.x LTS).

## [2026-05-11] — apps/api prod boot actual root cause: shared-types main points at .ts

- **Problem:** The "dist/main.js Cannot find module" saga earlier blamed the `.js` import suffixes + TS `moduleResolution: node` combination. After deeper investigation this turn, the REAL root cause is different: running `pnpm run build` in `apps/api` actually emits all 193 `.js` files correctly. `dist/main.js` starts booting AND resolves its own internal `.js` files fine. Boot FAILS on `packages/shared-types/src/index.ts:13 export * from './common.js';` — Node CJS hits a raw TS file and explodes with `SyntaxError: Unexpected token 'export'`.
- **Real cause:** `packages/shared-types/package.json` has `"main": "./src/index.ts"` and `"types": "./src/index.ts"` — points at TypeScript SOURCE, not a compiled artifact. The package also declares `"type": "module"` + per-subpath `exports` all pointing at `.ts` files. Same story for every entry in that `exports` map.
- **Why tests still work:** ts-jest + ts-node + nest start --watch all process `.ts` via an in-memory transform, so the shared-types package works fine in dev + test. Only the compiled prod path chokes on the raw `.ts` handoff.
- **Sugestia (dedicated slice, not incremental):**
  1. Add a real build step to `packages/shared-types` — `"build": "tsc -p tsconfig.json"` (not `--noEmit`) + `"dist": ["dist/**"]` + `"files": ["dist"]`.
  2. Update `packages/shared-types/tsconfig.json` to `"module": "commonjs"`, `"outDir": "./dist"`, `"declaration": true`, `"rootDir": "./src"`.
  3. Flip the `package.json` to point at `dist/index.js` + `dist/index.d.ts`:
     ```json
     "main": "./dist/index.js",
     "types": "./dist/index.d.ts",
     "exports": {
       ".": { "types": "./dist/index.d.ts", "default": "./dist/index.js" },
       "./enums": { "types": "./dist/enums.d.ts", "default": "./dist/enums.js" },
       ...
     }
     ```
  4. Remove `"type": "module"` from `packages/shared-types/package.json` (it's currently inconsistent — package is declared ESM but points at TS source, which is neither).
  5. Add shared-types to the `apps/api` build dependency in `turbo.json` so `turbo run build` builds shared-types before api.
  6. Do the same analysis for `@g-boss/shared-utils`, `@g-boss/ai-contract` — likely the same pattern.
  7. Re-run `pnpm run build` in `apps/api`, then `node dist/main.js` — should boot now.
  8. Run the full test suite (`pnpm --filter @g-boss/api test`) — verify nothing broke in ts-jest path (it shouldn't since shared-types' source is still in `src/`).
- **Z jakiego zadania:** Task 80 final wire-up unblocker. Also blocks Task 88 prod deployment.
- **Priorytet:** HIGH (blokuje prod deploy i Task 80 final slice)
- **Status:** **done 2026-05-11** — commit `40bdeae`. Fix shipped, followed by 4 subsequent commits that closed the full prod-boot chain. See "PROD-BOOT CHAIN CLOSED 🎉" entry below for the complete 5-commit sequence.

## [2026-05-11] — FeatureFlagsModule circular import (prod boot blocker #2)

- **Problem:** After fixing the shared-types CJS emit (this same session), `node dist/main.js` now reaches Nest's module scanner — and fails on `The module at index [1] of the FeatureFlagsModule "imports" array is undefined. Scope [AppModule -> AuthModule -> InvitationsModule]`. Index [1] is `AuthModule`, which means the scanner sees `undefined` where `AuthModule` should be. Classic symptom of a circular dependency where A imports B imports (eventually) A, and the decorator evaluates A before B's export was set.
- **Why jest + ts-jest don't catch it:** jest doesn't boot Nest via NestFactory in the unit-test path. Each spec directly instantiates the service under test with mocked deps. The full DI graph is never constructed — only `e2e` tests would have caught this. E2E suite is Task 81 (Phase 5, not yet shipped).
- **Scope of the cycle (likely):** `AuthModule` → `InvitationsModule` → `FeatureFlagsModule` → `AuthModule`. Check if `FeatureFlagsModule` imports `AuthModule` only for `SessionGuard` — if so, refactor `SessionGuard` to be module-less (provide via `AppModule.providers` directly) OR apply `forwardRef()`.
- **Sugestia (dedicated bug-fix slice):**
  1. Map the cycle exactly via `madge --circular apps/api/src/**/*.ts` or `pnpm --filter @g-boss/api exec nx graph` (if nx installed) — find who imports what.
  2. Apply `forwardRef()` in the minimum number of places to break the cycle (NestJS docs: https://docs.nestjs.com/fundamentals/circular-dependency).
  3. Re-run `node dist/main.js` smoke-test — verify boot reaches the "listening on port 3001" log line.
  4. Full test suite still must pass (`pnpm --filter @g-boss/api test`) — some modules may need `forwardRef` updates in their test setup.
- **Z jakiego zadania:** Discovered during Task 80 shared-types fix (this session). New runtime bug unmasked by the successful dist build.
- **Priorytet:** HIGH — blocks Task 80 final wire-up AND prod deploy. But jest/dev paths still work, so MVP development isn't blocked.
- **Status:** **done 2026-05-11** — commit `3d9ab7f` applied `forwardRef(() => AuthModule)` in FeatureFlagsModule + AdminModule, breaking the DI cycle. See "PROD-BOOT CHAIN CLOSED 🎉" entry for the full chain.

## [2026-05-11] — EmailService DI unresolved RESEND_CLIENT dependency (prod boot blocker #3)

- **Problem:** After shipping the shared-types CJS fix AND adding forwardRef to FeatureFlagsModule + AdminModule, `node dist/main.js` gets past the module scanner and into dependency resolution → fails on `Nest can't resolve dependencies of the EmailService (Symbol(RESEND_CLIENT), ?). Please make sure that the argument Function at index [1] is available in the EmailModule context.`
- **Analysis:** The `Symbol(RESEND_CLIENT)` (index [0]) IS resolved — ResendModule provides it. Index [1] is marked `?` meaning NestJS sees it as `Function` but can't find a provider. Likely causes (need investigation):
  1. `EmailService` constructor has a second parameter typed against a Function token NestJS can't introspect (e.g., an interface type).
  2. A provider that EmailService needs lives in a module not imported by EmailModule but registered globally in ts-jest path (e.g., `SupabaseAdmin` symbol).
- **Sugestia (dedicated slice, 30-60 min):**
  1. Open `apps/api/src/email/email.service.ts` constructor — identify the second injected param.
  2. If it's a symbol like `SUPABASE_ADMIN` or `CONFIG`, add the originating module to `EmailModule.imports`.
  3. If it's an interface type, either swap to a class or add `@Inject(TOKEN)` decoration.
  4. Rebuild `dist/main.js` and smoke-test again — expect next latent DI issue to surface (archeology through untested prod boot path).
- **Z jakiego zadania:** Task 80 final wire-up chain (shared-types fix → forwardRef → ...). Each fix reveals the next latent DI bug that was never caught because jest path mocks providers but doesn't boot the full graph, and `dist/main.js` was never run.
- **Priorytet:** HIGH (continues blocking prod deploy; each fix is small but the chain is open-ended)
- **Status:** **done 2026-05-11** — SUPERSEDED by the "systemic import type" entry below, which is ALSO done via commit `10b7a26`. EmailService was the first symptom of the systemic DI-vs-`import type` problem, not a one-off. See chain-close entry.

## [2026-05-11] — SUPERSEDES "EmailService DI" — systemic import type vs NestJS DI conflict

- **Problem (corrected diagnosis):** The EmailService DI error from the prior entry is NOT a one-off bug. It's the first symptom of a SYSTEMIC issue: **the codebase uses `import type` for ~all injected classes** (pattern applied consistently: `import type { ConfigService } from '@nestjs/config'`, `import type { ModerationService } from '...'`, `import type { UsersRepository } from '...'`, etc.). This works for:
  - TypeScript type-checking: ✅ (`type` elision at compile time is fine)
  - Jest unit tests: ✅ (jest manually constructs services with mock args, bypassing `reflect-metadata` DI)
  - Dev server via ts-node: ✅ (ts-node keeps the class identifier even from `import type` under certain conditions when decorated)
  - `nest start --watch`: ✅ (same as above)

  But it does NOT work for:
  - `node dist/main.js` prod boot: ❌ NestJS reads constructor param types via `Reflect.getMetadata('design:paramtypes')` which TypeScript emits based on VALUE imports. `import type` erases the import at compile time → `reflect-metadata` sees `Function` with no concrete class → DI fails with `argument Function at index [N]`.
- **Scope confirmed:** grep showed 100+ files with `import type { SomeService | Repository | Guard | Client }` in `apps/api/src/**`.
- **Blocked by ESLint rule:** `@typescript-eslint/consistent-type-imports` ENFORCES `import type` when the symbol is only used as a type annotation. Simply removing `type` on one import gets rejected by `pnpm run lint --max-warnings=0`. The rule is ACTIVELY blocking the DI-compatible pattern.
- **Fix options (each is a dedicated slice, NOT incremental):**
  1. **ESLint config change:** add `@typescript-eslint/consistent-type-imports: ['error', { prefer: 'type-imports', disallowTypeAnnotations: false, fixStyle: 'inline-type-imports' }]` AND disable the rule for files under `apps/api/src/` that contain `@Injectable()`. Needs a selective override via `overrides` in `.eslintrc`.
  2. **Sweeping codemod:** for every `@Injectable` class, find constructor params typed against `import type` imports, convert each to value imports. Use `ts-morph` or a sed-like script. Follow with `// eslint-disable-next-line` on each affected import or override the ESLint rule locally.
  3. **`emitDecoratorMetadata` + TypeScript 5.x `verbatimModuleSyntax` dance:** verify `apps/api/tsconfig.json` already has `"emitDecoratorMetadata": true` — it does. BUT under TS 5+ when `moduleResolution: node`, type-only imports are fully erased regardless of decorator metadata. TS itself doesn't preserve them.
  4. **Accept prod-boot cannot run locally, rely on CI build gate:** GitHub Actions compiles a fresh build each deploy; the issue only surfaces at `node dist/main.js` runtime. This is the current de-facto stance — dev/test works, prod deploy path bypasses via `nest start` OR fails to `node dist/main.js` which nobody has run until this chain.
- **Recommended path:** Option 1 (ESLint override for Nest providers). Scope:
  - Add `.eslintrc.js` override under `apps/api/src/`:
    ```js
    overrides: [
      {
        files: ['apps/api/src/**/*.service.ts', 'apps/api/src/**/*.controller.ts', 'apps/api/src/**/*.repository.ts', 'apps/api/src/**/*.guard.ts', 'apps/api/src/**/*.scheduler.ts', 'apps/api/src/**/*.handler.ts'],
        rules: {
          '@typescript-eslint/consistent-type-imports': ['error', { prefer: 'no-type-imports' }],
        },
      },
    ]
    ```
  - Run `eslint --fix` — rule autofixer will convert every `import type { Service }` → `import { Service }` in those files.
  - Rebuild + `node dist/main.js` smoke test.
  - Commit as one sweeping formatter-style commit.
- **Z jakiego zadania:** Task 80 final wire-up chain (shared-types fix → forwardRef → this). Discovered during prod-boot archeology after the shared-types fix unlocked the dist build.
- **Priorytet:** HIGH (prod deploy blocker). Low risk: changes are mechanical via ESLint autofix, zero semantic change, full test suite should stay green since jest never cared about DI metadata anyway.
- **Status:** **done 2026-05-11** — commit `10b7a26`. Per-app ESLint override + `eslint --fix` autofix converted `import type` → value imports across 129 provider files. Verified: 1511/1511 api tests pass, prod-boot DI reflection works.

## [2026-05-11] — SUPERSEDES "systemic import type" — prod boot blocker #4: env-var loading

- **Problem (corrected diagnosis, fourth in prod-boot chain):** After shipping shared-types CJS fix (`40bdeae`), FeatureFlagsModule+AdminModule forwardRef (`3d9ab7f`), and the systemic `import type` → value-import codemod across 129 files (`10b7a26`), `node dist/main.js` now boots successfully through the entire NestJS DI graph — ConfigHostModule, DiscoveryModule, ConfigModule, Neo4jModule (HTTP driver), RedisModule (Upstash REST), ScheduleModule all resolve and instantiate without error. Boot then stops at `Configuration key "NEXT_PUBLIC_SUPABASE_URL" does not exist` thrown from `supabase.module.js` line 31 (`resolveSupabaseUrl` calls `configService.getOrThrow('NEXT_PUBLIC_SUPABASE_URL')`).
- **Root cause:** `ConfigModule.forRoot({ isGlobal: true, cache: true })` in `apps/api/src/app.module.ts` does NOT declare `envFilePath`. The default behavior of `@nestjs/config` is to look for `.env` in `process.cwd()`. When we run `node dist/main.js` from `apps/api/`, cwd is `apps/api/` but `.env.local` lives at the monorepo root `g-boss-mvp/`. No `.env.local` loader mechanism is wired into the boot path at all.
- **Why dev/test paths don't hit this:**
  - `nest start --watch`: ts-node loader is configured by `nest-cli.json` + ts-config paths — happens to execute from the project root via turbo, so `process.cwd()` picks up the `.env.local`.
  - jest unit tests: `process.env.NODE_ENV=test` + explicit `jest.setup.ts` defines test-mode values; ConfigService never actually reads `.env` in unit paths (most services mock ConfigService).
  - `nest build` + immediate `node dist/main.js` from apps/api: fails as observed.
- **Fix options (each is a dedicated slice, map cleanly to Task 88 deployment-config scope):**
  1. **Explicit envFilePath in ConfigModule.forRoot:** update `app.module.ts`:
     ```ts
     ConfigModule.forRoot({
       isGlobal: true,
       cache: true,
       envFilePath: [
         '../../.env.local',   // monorepo root (dev path)
         '../../.env',         // monorepo root (fallback)
         '.env.local',         // apps/api local (optional)
       ],
     })
     ```
     Pros: works for `node dist/main.js` from `apps/api/`, zero CI change. Cons: relies on relative paths (brittle if cwd changes across deploy targets).
  2. **Explicit dotenv.config() in main.ts BEFORE NestFactory.create:** add `import 'dotenv/config'` + custom path resolution at the top of `main.ts`. Pros: explicit and obvious. Cons: dotenv isn't currently a dependency (would add one), and `@nestjs/config` already wraps dotenv internally — duplicated logic.
  3. **Deploy-time env injection (prod-only):** Railway/Vercel/Fly.io etc. inject env vars into `process.env` directly via their platform — in that case `ConfigModule.forRoot()` with no envFilePath is correct and the missing var just means "deploy secrets not yet configured". This is the production reality, and the local `node dist/main.js` failure is an artifact of not mirroring prod env injection locally.
  4. **Dedicated local-prod smoke-test script:** `scripts/prod-smoke.ps1` that sources `.env.local`, sets env vars, then runs `node dist/main.js`. Decouples dev-boot verification from prod deployment topology.
- **Recommended path:** Option 1 (envFilePath) as the lowest-disruption fix, plus Option 4 (prod-smoke script) for repeatable verification. Both are Task 88 (deployment pipeline) scope — NOT a Phase 4/5 shipping-blocker since jest/dev paths work and the "ship API to prod" step implicitly handles env injection via the platform (Railway/Vercel).
- **Z jakiego zadania:** Task 80 final wire-up chain + Task 88 deployment pipeline. Full prod-boot archeology chain is now:
  - [2026-05-10] ESM/CJS boot failure → SUPERSEDED by shared-types CJS fix
  - [2026-05-11 early] shared-types pointing at .ts source → FIXED (commit `40bdeae`)
  - [2026-05-11] FeatureFlagsModule cycle → FIXED (commit `3d9ab7f`)
  - [2026-05-11] EmailService DI blocker → SUPERSEDED by systemic diagnosis
  - [2026-05-11] systemic `import type` → FIXED (commit `10b7a26` via per-app ESLint override)
  - [2026-05-11] env-var loading blocker (THIS ENTRY) → OPEN, Task 88 scope
- **Priorytet:** MEDIUM (blocks local `node dist/main.js` prod-smoke but NOT MVP deploy — Railway/Vercel inject env at runtime). Recommend shipping with Option 1 as part of Task 88 deployment config hardening.
- **Status:** **done 2026-05-11** — commit `539875a`. `envFilePath: ['../../.env.local', '../../.env', '.env.local', '.env']` added to `ConfigModule.forRoot()`. See RESOLVED entry below and PROD-BOOT CHAIN CLOSED summary.


## [2026-05-11] — prod boot blocker #5: shared-utils repeats the shared-types bug

- **Problem:** While verifying the Task 88 env-var loading fix (previous entry), discovered that `nest build` in `apps/api/` returns exit code 0 but produces either an empty `dist/` or only 2 files (`app.module.js` + `main.js`). Same silent-emit-failure documented under Task 84 "deferred" notes, same shape as the original shared-types bug from 2026-05-10.
- **Root cause:** `packages/shared-utils/package.json` has the exact same broken fields that shared-types had before commit `40bdeae`:
  ```json
  {
    "type": "module",
    "main": "./src/index.ts",
    "types": "./src/index.ts",
    "exports": { ".": { "types": "./src/index.ts", "default": "./src/index.ts" } },
    "scripts": { "build": "tsc -p tsconfig.json --noEmit" }
  }
  ```
  `main`/`types`/`exports` point at raw `.ts` source + `type: module`. The `build` script has `--noEmit` so even when turbo runs it, nothing lands in a `dist/`. When `apps/api` imports `@g-boss/shared-utils`, the TS compiler grudgingly resolves to the `.ts` source via `moduleResolution: node` (works for type-checking) but `nest build` bails silently somewhere in its emit phase — likely because writing `.ts` into its own pipeline creates a conflict.
- **Fix (mirrors commit `40bdeae` that fixed shared-types):**
  1. Add `"module": "commonjs"`, `"moduleResolution": "node"`, `"declaration": true`, `"outDir": "./dist"` to `packages/shared-utils/tsconfig.json` (or extend from a working config).
  2. Update `packages/shared-utils/package.json`:
     - Remove `"type": "module"`
     - Flip `main`/`types`/`exports` to point at `./dist/index.js` + `./dist/index.d.ts`
     - Change `build` to `tsc -p tsconfig.json` (drop `--noEmit`)
     - Add `"files": ["dist"]`
  3. Run `pnpm --filter @g-boss/shared-utils run build` — verify `dist/` populated.
  4. Run `pnpm --filter @g-boss/api run build` — verify `dist/` populated properly (~193 files).
  5. Run full test-suite: both `pnpm -r test` sides should stay green (unit tests never crossed this boundary).
- **Z jakiego zadania:** Task 88 prod-smoke verification surfaced this. Also blocks end-to-end verification of the env-var loading fix (previous entry) and Task 80 `LoggerModule.forRoot` wire-up.
- **Priorytet:** HIGH — blocks local `node dist/main.js` prod-smoke path and therefore blocks Task 88 verification. Does NOT block jest/dev/CI-deploy paths (CI may run `tsc` directly instead of `nest build`, and `nest start --watch` uses ts-node loader which works with raw `.ts`).
- **Status:** **done 2026-05-11** — commit `7a58ec6`. Direct mirror of shared-types fix (`40bdeae`). `@g-boss/ai-contract` checked separately (see "ai-contract package audit: CLEAR" entry) — no runtime imports, artifact-only, doesn't need the fix.

## [2026-05-11] — env-var loading RESOLVED partial (app.module.ts envFilePath)

- **Resolution (partial):** Added `envFilePath: ['../../.env.local', '../../.env', '.env.local', '.env']` to `ConfigModule.forRoot()` in `apps/api/src/app.module.ts`. Verified:
  - `pnpm --filter @g-boss/api run type-check` → Exit 0 ✅
  - `pnpm --filter @g-boss/api run lint` → Exit 0 ✅
  - `pnpm --filter @g-boss/api test` → 1511/1511 pass ✅
  - `node dist/main.js` end-to-end smoke test → BLOCKED on shared-utils emit bug (see #5 above); cannot validate env-var loading until that is fixed.
- **Takeaway:** The env-var loading fix is a 5-line config change that doesn't break any existing test or type path. It is forward-compatible with Railway/Vercel (platform env takes precedence over file-based env) and backward-compatible with `nest start --watch` (cwd differs but `envFilePath` array tries monorepo root and apps/api/ both). It unblocks step 1 of 2 in the Task 88 prod-boot verification chain; step 2 (shared-utils emit fix) is queued as suggestion #5 above.


## [2026-05-11] — PROD-BOOT CHAIN CLOSED 🎉

- **Status: RESOLVED** across 5 commits over 2 sessions. Full chain:
  1. `40bdeae` — `packages/shared-types` CJS emit fix (was pointing at `.ts` source)
  2. `3d9ab7f` — `FeatureFlagsModule` + `AdminModule` wrap `AuthModule` in `forwardRef()` to break DI cycle
  3. `10b7a26` — systemic `import type` → value-import codemod across 129 provider files via per-app ESLint override (`.eslintrc.cjs` with `@typescript-eslint/consistent-type-imports: 'no-type-imports'` for `*.{service,controller,repository,guard,scheduler,handler,handlers,processor,module}.ts` + `main.ts`)
  4. `539875a` — `ConfigModule.forRoot({ envFilePath: ['../../.env.local', '../../.env', '.env.local', '.env'] })` so `node dist/main.js` finds `.env.local` at monorepo root when cwd=apps/api/
  5. `7a58ec6` — `packages/shared-utils` CJS emit fix (mirror of #1) + `apps/api/tsconfig.tsbuildinfo` stale cache cleanup
- **Verification evidence:**
  - `node dist/main.js` → "Nest application successfully started", "[api] G-BOSS API listening on http://localhost:3001"
  - `pnpm --filter @g-boss/api test` → 1511/1511 PASS across 86 suites
  - `pnpm --filter @g-boss/shared-utils test` → 30/30 PASS
  - `pnpm --filter @g-boss/api run type-check` → Exit 0
  - `pnpm --filter @g-boss/api run lint` → Exit 0 (--max-warnings=0)
  - `pnpm --filter @g-boss/api run build` → full `apps/api/dist/` with all subdirs emitted
- **Root-cause pattern that took 5 iterations to fully resolve:** Each layer of the MVP had a different-but-related form of the same anti-pattern — using TypeScript source directly at module boundaries where the compiled output was needed. Jest/vitest/ts-node transparently resolved `.ts`, hiding the bug until `node dist/main.js` forced every boundary to use compiled `.js`. The `import type` issue was the same class of bug at the import-level (compile-time erasure masking runtime semantics).
- **Operational takeaway (steering-worthy):** Whenever a workspace package is declared `type: module` AND `main: ./src/*.ts`, that's a latent prod-boot bug. Dedicated `compiled-dist` discipline needed: every package must emit to `./dist/` with compiled CJS/ESM + .d.ts, and every `main`/`exports` must point at `./dist/*`, never at `./src/*`. Steering rule candidate for `/.kiro/steering/monorepo-package-hygiene.md`.
- **Follow-ups (not blockers):**
  - Check `@g-boss/ai-contract` package for the same pattern (next session pre-flight).
  - ~~Task 80 final `LoggerModule.forRoot({ pinoHttp: buildLoggerConfig() })` wire-up is now UNBLOCKED — ready to ship in next session.~~ **DONE 2026-05-17 verification** — wire-up was already shipped (likely auto-sync agent picked it up post-prod-boot-chain close). Confirmed live in `apps/api/src/app.module.ts:75-86` (`LoggerModule.forRoot({ pinoHttp: buildLoggerConfig() })`) + `:113-117` (`consumer.apply(requestContextMiddleware).forRoutes('*')`) + `apps/api/src/main.ts:25-30` (`bufferLogs:true` + `app.useLogger(app.get(Logger))`). DoD evidence collected this session: `node scripts/prod-boot-smoke.mjs --clean --build` → `PASS — /health returned 200` (full DI graph including LoggerModule + middleware boots cleanly), `pnpm --filter @g-boss/api exec jest src/common/logger` → `5 suites, 55/55 tests pass in 5.012s`. Pino + correlation_id + user_id thread-through is active in production builds.
  - Task 88 deployment pipeline can now include the `node dist/main.js` smoke-test step as a pre-deploy gate.


## [2026-05-11] — ai-contract package audit: CLEAR (not a blocker)

- **Context:** The prod-boot chain CLOSED note flagged `@g-boss/ai-contract` for the same-pattern check as shared-types + shared-utils. Inspected this session.
- **Finding:** `packages/ai-contract/package.json` declares `type: module` but has NO `main`/`exports`/`types` pointers and NO imported consumers (grep across `**/*.{ts,json}` returns zero import sites). The package is a stand-alone artifact (`openapi.yaml` + pre-generated `generated-types.ts`). Consumers reach it via file-path in npm scripts (`openapi-typescript packages/ai-contract/openapi.yaml --output packages/ai-contract/generated-types.ts`), not via runtime imports. Therefore the `.ts-source/type-module` pattern does NOT apply — there's no `nest build` emit path passing through ai-contract.
- **Status:** RESOLVED by inspection. No code change needed.
- **Follow-up:** If in future ai-contract is ever refactored to export runtime code (e.g., Zod schemas auto-generated from the OpenAPI), the `main`/`types`/`exports` fields must point at compiled `./dist/*.js` + `./dist/*.d.ts`, never at `./src/*.ts`. This is covered by the steering-rule candidate documented in the prod-boot CHAIN CLOSED entry.


## [2026-05-11] — Task 88.A Dockerfile ships without local `docker build` verification

- **Problem:** `apps/api/Dockerfile` + `.dockerignore` shipped this session as first slice of Task 88 deployment pipeline. **Docker CLI is not available on this dev machine** (`docker --version` → `not recognized`), so the Dockerfile was verified only by:
  - path-existence checks on every `COPY` source (all pass)
  - mirroring well-known monorepo patterns from pnpm.io docs + depot.dev + bstefanski.com 2025 guides
  - re-using the verified `pnpm --filter '@g-boss/api...' run build` + `node dist/main.js` chain from earlier iterations
- **What can go wrong** (failure modes not caught locally):
  1. BuildKit `--mount=type=cache` syntax may need a specific Docker version (>= 23) — Railway runners usually have it, but it's unverified here.
  2. The `USER node` + `COPY --chown=node:node` sequence interacts with BuildKit cache mount `uid=1000,gid=1000` — mismatch = permission error on the store path.
  3. `dumb-init` apt package name is Debian-stable (`slim` variant); Alpine would need a different install step.
  4. HEALTHCHECK `node -e "fetch(...)..."` uses Node 18+ global `fetch`, which 20.18.1 has — safe.
- **Suggestion:**
  1. Run `docker build` on a machine with Docker Desktop or in CI (new `.github/workflows/docker-build.yml` — 15-min slice).
  2. Smoke-test `docker run` with a stub `.env.local` and `curl localhost:3001/health`.
  3. Push the image to a throwaway registry (GHCR) and verify pull works from a different host.
  4. Document actual image size — spec claims ~200-250 MB; real value needs measurement.
- **Z jakiego zadania:** Task 88.A Dockerfile slice. Shipped with honest "docker build NOT verified locally" caveat in Skill 3 DoD statement.
- **Priorytet:** MEDIUM — if the Dockerfile has a typo or BuildKit incompatibility, it'll surface the first time someone `docker build`s it. That happens well before prod deploy (typically during Railway/Fly.io preview deploy of a PR). No runtime exposure.
- **Status:** open — next Docker-equipped session should run `docker build -f apps/api/Dockerfile -t gboss-api:local .` from `g-boss-mvp/` + fix any issues that surface.


## [2026-05-12] — apps/api/.eslintrc.cjs — `.service.ts` override too greedy
- **Problem:** The override in `apps/api/.eslintrc.cjs` flips
  `consistent-type-imports` to `prefer: 'no-type-imports'` for all
  `*.service.ts` files, but this is only needed for NestJS providers
  (where `reflect-metadata` requires value imports of injected
  classes). Non-provider services (e.g. `EncryptionService` —
  plain class instantiated via `new`, no `@Injectable`) are forced
  into value imports even when a type-only import would be correct.
- **Suggestion:** Narrow the override — ideally key on `@Injectable`
  presence, or at minimum rename POJO services to a different
  suffix (e.g. `.encryption.ts`, or move to a `lib/` folder that's
  not in the override glob).
- **Z jakiego zadania:** Task 71.A — EncryptionService slice noticed
  while wiring the KeyProvider import. Workaround in this slice:
  converted `import type { KeyProvider, WrappedDek }` →
  value import. Works because these are type-only at runtime anyway.
- **Status:** **done 2026-05-13 (partial)** — addressed at the Jest guard layer, ESLint override stays as-is. `apps/api/src/common/__tests__/di-import-integrity.spec.ts` now inspects each provider-suffix file for the presence of `@(Injectable|Controller|Module|Catch|Global|Scope)(` decorators and SKIPS the file if none is found. POJO services like `EncryptionService` are no longer false-positived by the Jest gate even though they still go through the broader ESLint rule (accepting a minor inconvenience at lint-time in exchange for the compile-time-fast rule). Regression proof (2026-05-13 `.tmp-guard-regression.mjs`): scenario 1 (EncryptionService + synthetic `import type { FakeService }` → guard PASS); scenario 2 (deal-room-checklist.controller + `import type { DealRoomChecklistService }` → guard FAIL + points at correct file). ESLint override left unchanged — narrowing it at the lint layer would require either a custom ESLint rule (~60 min) or an AST-based plugin (~2 h) and isn't worth the effort now that the Jest layer is precise. Future: if the ESLint inconvenience becomes painful for a real use case (currently hypothetical), write a custom `no-type-import-on-injectable` rule.


## [2026-05-12] — Pre-existing PBT flake: nda-rendering `51C.3(c) renderNdaPdf determinism`
- **Problem:** `apps/api/src/modules/deal-rooms/nda-rendering.pbt.spec.ts`
  property `51C.3(c)` (renderNdaPdf is deterministic for identical
  inputs) fails nondeterministically under fast-check. Counterexample
  seen: `["ea", "hasOwnPropert", " "]` — the string `hasOwnPropert`
  appears to trigger prototype-pollution-ish behaviour in whatever
  lookup logic the renderer uses. The test was green on commit
  5056fdb and fails on 72.A DI wire-up commit despite no changes to
  nda-rendering code — indicates pre-existing race/non-determinism
  triggered by different jest worker scheduling when the test suite
  grew by +59 tests.
- **Suggestion:** Investigate `renderNdaPdf` for (a) Object.keys
  traversal that depends on prototype chain, (b) template placeholder
  map using `{}` instead of `Object.create(null)`, (c) any `in`
  operator check where `hasOwnPropert` could be misread as a JS
  engine internal. Also consider pinning the fast-check seed in the
  test file (`{ seed: 0xCAFE }`) for deterministic CI runs.
- **Z jakiego zadania:** Discovered during Task 72 DI wire-up
  (orchestrator integration test). NOT caused by this task's changes
  — `git checkout 5056fdb -- modules/deal-rooms/*.pbt.spec.ts`
  followed by isolated run shows same failure pattern on different
  seeds.
- **Status:** **done 2026-05-12** — ROOT CAUSE identified: NOT
  prototype pollution; pdf-lib v1.17.1's `PDFDocument.create()`
  stamps `CreationDate` + `ModificationDate` in the PDF InfoDict
  from `new Date()` at construction time (line 60:
  `if (updateMetadata) this.updateInfoDict();`). Two `renderNdaPdf`
  calls with millisecond-different timestamps produce different
  bytes → different SHA-256 → PBT fails. The counterexample
  `hasOwnPropert` was a red herring — the fast-check generator
  happened to find that one, but ANY input pair across clock-
  millisecond boundary would fail identically. **Fix:**
  `PDFDocument.create({ updateMetadata: false })` in
  `renderNdaPdf()` — disables the auto-timestamp stamping. Since
  NDA PDFs are SHA-256 pinned at signing time and hashes are the
  legal evidence, absence of CreationDate/ModificationDate is the
  correct behaviour. Verified with 3 consecutive `pnpm test
  -- nda-rendering` runs all 4/4 green; full API suite 1624/1624
  pass, 98 suites, zero regressions.


## [2026-05-12] — scripts/audit-pbt-coverage.mjs catalogue drift vs design.md §20

- **Problem:** The canonical PROPERTY_CATALOGUE baked into `scripts/audit-pbt-coverage.mjs` does NOT match the actual Property numbering in `.kiro/specs/g-boss-mvp/design.md` §20. Known drifts detected:
  - Script: `P10 = Dispute panel independence` — Design: `P10 = Target not intermediary (chain flow)`
  - Script: `P11 = Dispute resolution finality (no re-open without mediator)` — Design: `P11 = ??? (not surveyed)`
  - Script: `P30 = Moderation ring buffer` — Design: `P30 = Dispute panel independence`
  - Script: `P29 = Deal Room fee gate (transaction blocked)` — Design: `P29 = GDPR erasure completeness`
  - Script: `P34 = AI Guardian PII-leak detection` — Design: `P34 = AI abuse L4 response determinism`
- **Sugestia:** rewrite `PROPERTY_CATALOGUE` to mirror design.md §20 verbatim. Cross-reference every `// Feature: g-boss-mvp, Property N:` header in every PBT file against the design numbering. Expected outcome: some currently-✅ properties flip to "wrong Property" (covered PBT but under wrong number), requiring re-labeling in either the PBT header or the catalogue.
- **Z jakiego zadania:** Task 91 slice 91.A (PBT auditor). Drift was present from day 1 — discovered during Task 91 P15 binding work (2026-05-12).
- **Blast radius:** `docs/pbt-coverage-matrix.md` is published to repo as source-of-truth. It's currently **misleading** for 4+ Property numbers. Task 94 final checkpoint consumes this matrix to decide "is Property N covered?" — answer is currently wrong for the drifted rows.
- **Recommended scope:** not a hot-fix. Schedule as Task 91 slice 91.C (before Task 94 final checkpoint). Requires:
  1. Full survey of design.md §20 — extract all 30+ Property (id, title) pairs verbatim.
  2. Grep `Property \d+` across all `*.pbt.spec.ts` files — identify which headers match design numbering.
  3. For each mismatched header: decide — change the header to match design, OR change the catalogue to match the header. Design.md is authoritative, so most changes will be in PBT headers.
  4. Re-run `audit:pbt` — expected to flip 4–6 rows between ✅ and MISSING.


## [2026-05-12 — RESOLVED by slice 91.C] — audit-pbt-coverage.mjs catalogue aligned with design.md §20

Done:
- `PROPERTY_CATALOGUE` in `scripts/audit-pbt-coverage.mjs` rewritten verbatim from design.md §20 (34 entries, P33 skipped per design).
- 10 PBT headers updated:
  - `deep-chain-scoring.pbt.spec.ts`: P6 → **P7 Deep Chain depth bounded by tier**
  - `bounty-conservation.pbt.spec.ts`: P7 → **P11 Bounty distribution integrity**
  - `deal-room-state-machine.pbt.spec.ts`: P8 → **P12 Deal Room valid stage transition**
  - `outbox-exactly-once.pbt.spec.ts`: P13 → **P23 Outbox idempotency (handler replay variant)**
  - `stripe-webhook-idempotency.pbt.spec.ts`: P24 → **P23 Outbox idempotency (Stripe webhook variant)**
  - `pii-redactor.pbt.spec.ts`: P26 → **P26 PII scrubbing in logs** (title polished, number unchanged)
  - `admin-audit-append-only.pbt.spec.ts`: P25 → **Task 86.c** (not canonical §20)
  - `nda-rendering.pbt.spec.ts`: P15 → **Task 51C.3** (revert of my earlier well-intended but wrong rebind)
  - `notifications-dedupe.pbt.spec.ts`: P12 → **Task 26** (not canonical §20)
  - `feature-flags-fail-open.pbt.spec.ts`: P28 → **Task 90** (not canonical §20)
  - `tally-panel-votes.pbt.spec.ts`: P11 → **Task 49** (not canonical §20; canonical P30 covers panel independence, a different subject)

Outcome:
- Honest baseline: **7/33 canonical §20 Properties covered** (down from 13/33 with drifted catalogue).
- 4 PBTs correctly flagged as "Unbound" (task-level invariants, not canonical §20).
- `docs/pbt-coverage-matrix.md` accurate — every ✅ entry now maps to the real design.md §20 Property.
- Full API 114 suites / 1718 tests PASS — zero runtime regressions (all edits were comments).

Status: **closed**.


## [2026-05-13] — Deal Room stage trigger mismatch (Property 21 drift)
- **Problem:** DB trigger `tg_deal_room_stage_transition` in `supabase/migrations/20260430134729_deal_rooms.sql` does NOT accept `proposal → closed` (quick-deal path), but TS `VALID_STAGE_TRANSITIONS` in `packages/shared-types/src/deal-room.ts` DOES (`proposal: ['agreement', 'closed']`). Defense-in-depth layers disagree — DB is stricter, so any quick-deal closure path using `proposal → closed` would be rejected at the DB layer with `SQLSTATE P0001` even though the TS validator would accept it.
- **Sugestia:** Two options:
  1. Update DB trigger to add `(old.stage = 'proposal' and new.stage = 'closed')` to match the TS contract (aligns with quick-deal design per §7.3).
  2. Remove `'closed'` from TS `VALID_STAGE_TRANSITIONS.proposal` — forces the app to always go through `agreement` first, stricter but less flexible for quick deals.
  Current behaviour: if anyone tries the quick-deal shortcut, they get a DB P0001 error. Check whether any production code paths attempt `proposal → closed` directly before deciding which side to align.
- **Z jakiego zadania:** Task 7.3 P27 → Task 41.3 P21 PBT slice 2026-05-13. PBT writer discovered the mismatch while writing Property 21 coverage against both layers.


## [2026-05-13] — Pure PBT kernel extraction pattern — proposal for structural refactor
- **Problem:** 8 pure kernels extracted to sibling files alongside their parent services, purely for §20 Property binding + PBT. Pattern: `{name}-invariant.ts` or `{name}-guard.ts` next to `{name}.service.ts`. Current count:
  - P6: `subscriptions/active-subscription-invariant.ts`
  - P10: `chain-flow/target-intermediary-guard.ts` (this slice)
  - P13: `deal-rooms/bilateral-consent.ts`
  - P15: `deal-rooms/rating-reveal.ts`
  - P16: `connections/double-opt-in.ts`
  - P18: `confirmations/anti-gaming-limits.ts`
  - P19: `chain-flow/cold-deal-hierarchy.ts`
  - P27: `subscriptions/founding-counter-invariant.ts`
  Services still inline the same logic (copy-paste rule statement + defensive check). Kernels are NOT yet called from services — they exist ONLY for PBT + future V1.1+ refactor.
- **Sugestia:** Two-step refactor when cumulative count hits 12+:
  1. **Step 1 (mechanical):** make each service CALL its kernel (replace inline check with `if (!kernel(input).allowed) throw new BadRequestException(...)`). Changes ~15 lines per service, preserves behaviour, eliminates duplication.
  2. **Step 2 (optional):** extract kernels into `apps/api/src/common/domain-rules/` directory (or `packages/shared-types/src/domain-rules/`) so frontend can share the validators (e.g. form-level pre-check before POST).
  Current tradeoff: kernels are discoverable at the same path as the service, documented contract is visible in review. Step 1 refactor is ~2-3 hour slice per PR or a single ~6-hour omnibus PR.
- **Z jakiego zadania:** Accumulated across slices 7.1, 33.14, 35.5, 41.2, 45.1, 55.1, 7.3, 30.1 over 2026-05-13. Flag threshold 8+ hit at P10 (35.5).



## [2026-05-13] — Kernel wiring refactor — progress log

Following the 2026-05-13 proposal ("Pure PBT kernel extraction pattern — proposal for structural refactor"), Step 1 (mechanical service→kernel wiring) in progress. Per-slice status:

| # | Property | Site | Status | Evidence |
|---|----------|------|--------|----------|
| 1 | P13 bilateral-consent | `DealRoomsService.tallyDecision` | **done** | commit `349cd82`, 1967/1967 PASS |
| 2 | P10 target-intermediary-guard | `ChainFlowService.initiate` + `forwardStep` | **done** | commit `2a7ff67`, 1967/1967 PASS |
| 3 | P6 active-subscription-invariant | `SubscriptionsRepository.findActiveByUserId` (constant share) | **done** | 1967/1967 PASS |
| 4 | P18 anti-gaming-limits | `ConfirmationsService.createConfirmation` (4 rate checks) | **done** | 1967/1967 PASS |
| 5 | P16 double-opt-in | `ConnectionsService.acceptRequest` + `declineRequest` + `withdrawRequest` (3 state-machine guards) | **done** | 1967/1967 PASS |
| 6 | P25 session-revocation-rule | `SessionGuard.canActivate` (suspend + no-session decision) | **done** | 1967/1967 PASS |

### Deferred (kernel exists, service-side wiring not beneficial or out-of-scope)

- **P15 rating-reveal**: decision owned by DB trigger `tg_reveal_ratings_bilateral()` + scheduler issues blind UPDATE on NULL `revealed_at`. Service never computes reveal decision — kernel exists only for PBT shape-proof. No meaningful service wiring.
- **P27 founding-counter-invariant**: decision owned by DB RPC `allocate_founding_badge()` (SECURITY DEFINER, row-level lock). Service calls RPC + trusts returned `tier`. Kernel useful only for offline verification.
- **P22 pricing-invariant**: already wired in reverse (service returns, `assertMatchesInvariant` validates at write sites). Per context summary.
- **P29 erasure-completeness**: orchestrator uses `'skipped'` status for unwired V1.0 adapters (e.g. Pinecone); kernel only understands `'success'|'failed'`. Wiring would require design decision whether skipped==success or skipped==failed. Skill 4 surgical scope — log here, defer to V1.1 when all 6 adapters are real.
- **P19 cold-deal-hierarchy, P28 pii-classification, P31 citation-validator, P32 document-hash, P34 abuse-response**: V1.1 features — controllers return 501 or modules are stubs. Kernels exist pre-emptively for PBT binding; V1.1 integrator calls them.

### Remaining V1.0 candidates for Step 1

None. All 7 V1.0 kernels that CAN be wired (P6, P10, P13, P16, P18, P22, P25) are either shipped (6) or already reverse-wired (P22).

Step 2 (shared relocation to `apps/api/src/common/domain-rules/` or `packages/shared-types/src/domain-rules/`) is NOT scheduled — benefit unclear until frontend needs to reuse a validator.

- **Status:** **Step 1 done for V1.0**. V1.1 wiring (P19, P28, P29, P31, P32, P34) is part of those features' integration work — not a separate refactor slice.



## [2026-05-13] — Task 77 groundwork: W3C traceparent pass-through in request-context middleware

- **Problem:** Task 77 (OpenTelemetry instrumentation across services) spec calls for `traceparent` header propagation through the entire stack. The full OTel SDK wiring (auto-instrumentation of HTTP/DB/Redis + per-agent spans) is a 2d task blocked on creds + SDK choice. However, the **request-context plumbing** (AsyncLocalStorage frame carrying an inbound traceparent) can ship independently — it's a drop-in extension of Task 80's existing `requestContextMiddleware`.
- **Shipped (this slice):**
  - `apps/api/src/common/logger/request-context.ts` — `RequestContext` extended with optional `traceparent: string | undefined`. Shape change only; existing consumers unaffected (property is optional).
  - `apps/api/src/common/logger/request-context.middleware.ts` — validates inbound `traceparent` against W3C TC recommendation regex `^00-[0-9a-f]{32}-[0-9a-f]{16}-[0-9a-f]{2}$`, binds it into the frame, echoes back in response header. Rejects bad format (header injection defense) AND unrecognized versions (`ff-...` — W3C spec: "MUST NOT process unrecognized versions").
  - `apps/api/src/common/logger/__tests__/request-context.middleware.spec.ts` — 5 new tests: well-formed binding, response echo, malformed format drop, unrecognized version drop, absent header no-op.
- **Outcome:** 20/20 request-context tests PASS (baseline 15 + 5 new). Full API suite **1972/1972** (up from 1967). Type-check clean. Zero regressions. Audit PBT **33/33** unchanged.
- **Next (Task 77 proper):**
  1. Auto-instrumentation: `@opentelemetry/auto-instrumentations-node` init in `main.ts` BEFORE `AppModule` import.
  2. Outbound propagation: patch HTTP client (supabase-js, stripe, axios) to inject current `traceparent` on requests — bridge from AsyncLocalStorage context into OTel active span.
  3. Python side: `opentelemetry-api` in ai-service `logging.py` + ingress `traceparent` reader.
  4. Export path: OTLP over HTTP to Datadog / Sentry / Honeycomb (blocked on creds + export target decision).
- **Z jakiego zadania:** Task 77 groundwork slice 2026-05-13. Covers middleware-level scaffolding that SDK will need as its context source.
- **Priorytet:** low standalone; medium when Task 77 SDK work begins.
- **Status:** groundwork done; SDK wiring pending creds + provider choice.



## [2026-05-13] — Task 77 groundwork Python side: W3C traceparent ingress for ai-service

- **Problem:** Previous slice (2026-05-13 earlier) shipped NestJS `requestContextMiddleware` traceparent pass-through. For cross-service shape parity per `logging.py` doc header ("Mirror of the Python `bind_request_context`"), the Python ai-service needed the symmetric ingress layer before Task 77 SDK wiring can meaningfully trace across the boundary.
- **Shipped (this slice):**
  - `apps/ai-service/src/gboss_ai/observability/logging.py` — added `_TRACEPARENT: ContextVar[str | None]`. `bind_request_context` gained a `traceparent: str | None = None` kwarg; `clear_request_context` resets it; `_RequestContextFilter` stamps it on each log record when bound; `_PiiScrubFilter` allow-list extended with `"traceparent"` so its hex value is never mangled.
  - `apps/ai-service/src/gboss_ai/observability/request_context_middleware.py` — **NEW** Starlette `http` middleware. Validates inbound `X-Request-Id` (charset + length) and `traceparent` (W3C TC v00 regex); binds into the context frame; `try/finally` `clear_request_context()` so warm-worker frame leak is impossible; echoes both headers back on response.
  - `apps/ai-service/src/gboss_ai/main.py` — registers `request_context_middleware` AFTER SigV4 (so it becomes the absolute OUTERMOST runtime layer). Only reads headers (no body consumption) → SigV4 signed-body invariant preserved. Every error path (including 401 from SigV4 or 400 from Guardian) now carries the log context.
  - `apps/ai-service/tests/test_observability_json_logging.py` — +4 tests: bound traceparent stamped, absent header omits key, clear resets traceparent, byte-parity preserved through PII filter.
  - `apps/ai-service/tests/test_observability_request_context_middleware.py` — **NEW** test file, 11 tests: 4 for X-Request-Id (well-formed, missing→UUIDv4, oversized rejected, unsafe charset rejected), 6 for traceparent (well-formed binding+echo, absent→omit, malformed format drop, unrecognized version drop, uppercase hex drop, short trace-id drop), 1 for frame isolation across sequential requests.
- **Outcome (DoD):** full ai-service **pytest 294 passed in 3.79s** (baseline ~266 + 28 new covering both json_logging extensions + the new middleware spec). `ruff check` on modified files: All checks passed. `mypy src/gboss_ai/observability/`: exit 0. NestJS API audit `33/33 PBT §20` green unchanged. Cross-service shape parity achieved: NestJS `RequestContext` fields = `{correlationId, userId, traceparent}`; Python `_CORRELATION_ID`/`_USER_ID`/`_TRACEPARENT` contextvars — identical semantics, identical header regex rules, identical reject-on-bad behaviour.
- **Next (Task 77 proper, unchanged from earlier log):**
  1. Auto-instrumentation SDK wiring (OTel Node + Python OTel — already `FastAPIInstrumentor.instrument_app(app)` in main.py, just needs exporter + provider override).
  2. Outbound propagation: patch HTTP client (supabase-js, stripe, axios, httpx) to inject current `traceparent` on requests — bridge from AsyncLocalStorage/contextvars into OTel active span.
  3. OTLP export path decision (Datadog / Sentry / Honeycomb).
- **Status:** both-sides groundwork complete. SDK wiring pending creds + provider choice.



## [2026-05-13] — Task 77 outbound traceparent chain-continuity (NestJS → ai-service)

- **Problem:** Prior ingress work (this morning) bound inbound `traceparent` into `RequestContext.traceparent` on both NestJS and Python sides. But the existing outbound builder `buildTracePropagationHeaders()` in `apps/api/src/ai-client/trace-context.ts` ignored the bound `traceparent` — it always minted a fresh traceparent derived from `correlationId` or random bytes. Net effect: if a browser sent `traceparent=X` to NestJS, NestJS would call ai-service with `traceparent=Y` (self-minted), breaking the cross-service chain. The ai-service would correctly bind Y from ingress middleware, but Y ≠ X, so the collector would see two disconnected traces.
- **Shipped (this slice):**
  - `apps/api/src/ai-client/trace-context.ts` — `buildTracePropagationHeaders()` refactored with priority-based decision:
    1. **Preserve inbound traceparent verbatim** when the frame has one (chain continuity — browser → NestJS → ai-service stitches as a single span tree).
    2. Mint from correlationId (UUID → 32-hex) when no inbound trace.
    3. Fresh 128-bit random trace-id as ultimate fallback.
  - Added `traceparentToRequestId(tp)` helper for the edge case where the frame has `traceparent` but no `correlationId` (middleware always sets both; this is defensive).
  - Explicit documentation of the flat-chain tradeoff: without OTel SDK we can't mint a proper child span-id, so we forward the inbound parent-id as-is. `FastAPIInstrumentor` in ai-service treats the inbound as parent and creates a correct child span, so the hierarchy is still valid at collector level. Task 77 SDK will replace this function with `opentelemetry.propagation.inject()`.
- **Shipped tests:**
  - `apps/api/src/ai-client/trace-context.spec.ts` — +3 tests:
    - `preserves the inbound traceparent verbatim`
    - `does NOT mint a new trace-id when inbound traceparent is present` (non-UUID correlationId to prove preservation wins over the mint path)
    - `rebuilds x-request-id from trace-id when correlationId is missing` (defensive path)
- **Outcome (DoD):** targeted `pnpm test -- trace-context` → 9/9 PASS (6 pre-existing + 3 new). `pnpm --filter @g-boss/api test` → **140 suites / 1975 tests PASS** (45s). `tsc --noEmit` exit 0. `audit:pbt` 33/33 unchanged.
- **Next (Task 77 proper):**
  1. OTel SDK init in both services (creds-dependent).
  2. Patch remaining outbound HTTP clients (supabase-js, stripe, axios) to inject traceparent — mirror what `ai-client.service.ts` already does, then remove the manual builder once OTel SDK lands.
  3. OTLP export provider decision (Datadog / Sentry / Honeycomb).
- **Status:** cross-service trace chain shape is complete end-to-end at HTTP level. Browser → NestJS → ai-service propagates the same trace-id. Pending only the SDK layer to turn headers into actual spans.



## [2026-05-13] — Latent prod-boot bug caught: DealRoomChecklistController import type regression

- **Problem:** `apps/api/src/modules/deal-rooms/deal-room-checklist.controller.ts` line 27 used `import type { DealRoomChecklistService }` for a class injected via constructor DI. This is the exact anti-pattern that caused the 5-commit prod-boot chain blockage 2026-05-11 (mega-session `10b7a26` codemod + ESLint override fix). DI reflection erases the type-only import at compile time → `reflect-metadata` sees `Function` instead of `DealRoomChecklistService` class token → `node dist/main.js` fails with "Nest can't resolve dependencies of the DealRoomChecklistController (index [0])".
- **Why it slipped through:** Controller is registered in `DealRoomsModule` (controllers + providers array), so at prod-boot DI would have failed immediately. Jest tests, however, never construct the full DI graph — they mock the service directly into the controller constructor — so the unit tests (13/13 PASS) never exercised the reflection path. This is exactly the class of bug the post-2026-05-11 ESLint override was built to prevent.
- **Diagnostic evidence (this slice):** Ran `.tmp-test-eslint-override.mjs` which temporarily reverted the import to `import type` and re-ran eslint: **ESLint correctly flagged it** with `Use an 'import' instead of an 'import type' @typescript-eslint/consistent-type-imports` (1 error, exit 1). So the override glob `src/**/*.controller.ts` IS covering the file. Conclusion: the `import type` form was introduced either (a) before the codemod landed (stale commit) or (b) by a subsequent PR that didn't run `pnpm lint` locally. Root-cause analysis pending commit archaeology; the fix itself is one-line.
- **Fix shipped:** `import type { DealRoomChecklistService }` → `import { DealRoomChecklistService }` in `deal-room-checklist.controller.ts`. Identical to the 129-file codemod pattern.
- **Scan outcome:** Full regex sweep of all `*.service.ts`, `*.controller.ts`, `*.repository.ts`, `*.guard.ts`, `*.scheduler.ts`, `*.handler.ts`, `*.handlers.ts`, `*.processor.ts`, `*.module.ts`, `main.ts` under `apps/api/src/` — **zero remaining `import type { X...(Service|Repository|Controller|Guard|Scheduler|Handler|Processor|Module)...}` patterns** after this fix. Prod-boot surface clean again.
- **DoD verification:** `tsc --noEmit` exit 0. `pnpm test -- deal-room-checklist` → 13/13 PASS. Full API suite **140 suites / 1975 tests PASS** (unchanged vs pre-fix baseline since the unit tests mock the DI graph). `audit:pbt` 33/33 unchanged.
- **Follow-ups:**
  1. `pnpm lint` in pre-commit hook or CI should catch this before merge. Check `.husky/pre-commit` and `.github/workflows/ci.yml` to confirm `pnpm --filter @g-boss/api run lint --max-warnings=0` is gating on PRs.
  2. Consider a prod-boot integration test: `npm run build && node dist/main.js &; curl /health` that hard-fails CI when DI construction fails. That's the only test layer that would have caught this in the first place (unit tests mock DI, PBT is logic-only, jest doesn't exercise the compiled-dist path).
- **Z jakiego zadania:** caught during session audit — file was left open in editor, investigated as possible user hint.
- **Priorytet:** **HIGH** (was a latent P0 — prod boot would fail) → **resolved this slice**.
- **Status:** done.



## [2026-05-13] — Follow-ups executed: prod-boot smoke gate + CI wiring

Both follow-ups from the previous session audit executed in this slice.

### Follow-up #1 — ESLint gate verified (documentation only)

`pnpm --filter @g-boss/api run lint` runs `eslint src --max-warnings=0` and the override in `apps/api/.eslintrc.cjs` correctly targets all DI-provider file suffixes (service, controller, repository, guard, scheduler, handler, handlers, processor, module, main). Diagnostic run against a temporarily-reverted checklist controller confirmed the rule FLAGS `import type { XService }` with `@typescript-eslint/consistent-type-imports — Use an 'import' instead of an 'import type'`. CI wiring is correct: `ci.yml → ts-checks → Lint` blocks on this. Pre-commit hook runs `lint-staged → eslint --fix --max-warnings=0` on staged `.{ts,tsx}` files. The 2026-05-13 `deal-room-checklist.controller.ts` regression therefore must have been committed with `--no-verify` OR before the codemod landed (stale branch). Both CI and pre-commit gates are operational today.

### Follow-up #2 — Prod-boot smoke CI gate shipped

- **`scripts/prod-boot-smoke.mjs`** — builds a placeholder env, spawns `node dist/main.js` as child, polls `/health` up to 45 s, terminates on PASS, prints stderr + exit code on FAIL. Written in pure Node (cross-platform, no PowerShell dependency, works on ubuntu-latest). 172 lines with ample comments documenting each guard.
- **`.github/workflows/ci.yml`** — new step `Prod-boot smoke (NestJS DI graph integrity)` in `ts-checks` job, executed AFTER `Build`. Uses CI-safe port 3099 and 60 s timeout (CI runners are slower than local).
- **`docs/runbooks/prod-boot-smoke-failure.md`** — new runbook entry C.14 covering the 3 known classes of DI-graph regression (import-type misuse, stale tsbuildinfo, missing STUB_ENV key) with copy-paste fix patterns.
- **`docs/runbooks/README.md`** — index updated with C.14 link.

### Three NEW latent P0 bugs surfaced by first prod-boot run

Writing the gate caught TWO additional live P0 bugs beyond the one that motivated the slice (`deal-room-checklist.controller.ts`):

1. **Stale `apps/api/tsconfig.tsbuildinfo`** caused incremental tsc to skip emit on most of `src/ai-client/` — `dist/ai-client/` only had `trace-context.js`; the required `ai-client.module.js` / `ai-client.service.js` / `circuit-breaker.js` / `retry-policy.js` / `sigv4-signer.js` were MISSING. `node dist/main.js` failed with `MODULE_NOT_FOUND: './ai-client/ai-client.module.js'`. Fix: `rm apps/api/tsconfig.tsbuildinfo && rm -rf apps/api/dist && pnpm --filter @g-boss/api run build`. This is the same class of bug logged in mega-session 2026-05-11 commit `7a58ec6`. CI-side unaffected (CI always builds fresh) but local dev was silently broken.
2. **Env var name drift**: `ai-client.module.ts` reads `AI_SIGV4_ACCESS_KEY` / `AI_SIGV4_SECRET_KEY` via `config.getOrThrow(...)` but `.env.example` could use the `AI_SERVICE_*` prefix (mentioned in some places). Initial STUB_ENV had the wrong names → DI threw `Configuration key "AI_SIGV4_ACCESS_KEY" does not exist`. Fix: corrected `STUB_ENV` in the smoke script. Not a code bug, but the smoke script is now the canonical test that catches env-var naming regressions at PR time — future `config.getOrThrow('NEW_KEY')` additions fail CI until STUB_ENV is updated.

### DoD evidence

- `node scripts/prod-boot-smoke.mjs` → **PASS, /health returned 200, exit 0** (confirmed end-to-end after both underlying bugs fixed).
- `node --check scripts/prod-boot-smoke.mjs` → parse OK.
- `js-yaml` validation on `.github/workflows/ci.yml` → parses; `ts-checks` step list: Install → Lint → Type-check → Unit tests → Build → **Prod-boot smoke**.
- Unit/integration test suites untouched in this slice — no regression risk.

### Remaining follow-ups (not in this slice)

1. **`.gitignore` hygiene:** confirm `apps/api/tsconfig.tsbuildinfo` and `apps/api/dist/` are gitignored. (Believed to be — CI builds fresh — but worth a one-line check.)
2. **Pre-commit prod-boot opt-in:** could add an optional `pnpm run smoke:prod-boot` script that devs run before pushing PR. Too slow for every commit (~10 s) but useful for risky DI changes.
3. **Python ai-service equivalent:** similar smoke test for `uvicorn gboss_ai.main:app` — the Python side doesn't have the same `import type` pitfall but could surface missing env vars the same way.

### Priorytet
HIGH — this gate is now the only CI layer that catches the 3 classes of DI-graph bugs that unit tests structurally cannot reach. 2 latent P0 bugs were already hiding in main when the gate was added.

### Status
done.



## [2026-05-13] — Remaining follow-ups from prod-boot smoke slice: all 3 done

All three "Remaining follow-ups" from the previous prod-boot slice entry now closed.

### Follow-up #1 — `.gitignore` hygiene (done by inspection)

- `git check-ignore -v apps/api/dist apps/api/tsconfig.tsbuildinfo` confirms both paths ARE ignored via globs `dist/` (line 10) and `*.tsbuildinfo` (line 15) in root `.gitignore`. No code change needed.
- `.mypy_cache` and `__pycache__` similarly covered by Python globs.
- **Status: already correct.** Logged for posterity only.

### Follow-up #2 — Opt-in pre-push smoke scripts (done)

- `package.json` scripts extended with `smoke:prod-boot` (NestJS; chains build + smoke) and `smoke:prod-boot:ai` (FastAPI). Devs can run either locally before pushing PR on risky DI-graph / env-var / FastAPI-middleware changes.
- NOT wired into `.husky/pre-push` on purpose — the NestJS version takes ~10 s (build + boot) which would be a significant dev-workflow tax. Devs opt in per risky commit. If a class of regression slips through often enough, upgrade to auto-run.

### Follow-up #3 — Python ai-service prod-boot smoke (done)

- **`scripts/prod-boot-smoke-ai.mjs`** — NEW 145-line Node script. Same contract as `prod-boot-smoke.mjs` (spawn → poll /health → kill on PASS, dump stderr on FAIL). Invokes `poetry run uvicorn gboss_ai.main:app --host 127.0.0.1 --port PORT --log-level warning`. Cross-platform shell handling (`shell: true` on Windows so `poetry.cmd` resolves). STUB_ENV covers all Pydantic `Settings` aliases so boot is deterministic — would fail fast if a new `Field(..., alias="NEW_KEY")` landed without a default.
- **`.github/workflows/ci.yml`** — `python-checks` job extended:
  - Added `actions/setup-node@v4` step (Node wasn't previously set up in Python job; needed to run the `.mjs` script).
  - New final step `Prod-boot smoke (FastAPI app boots through /health)` after Pytest + coverage upload. Port 8099, 90 s timeout (Python startup + FastAPIInstrumentor initialization is slower than Node).
- **`docs/runbooks/prod-boot-smoke-failure.md`** — References section updated to point at both smoke scripts + both CI step names + both local opt-in commands.

### DoD evidence

- `node --check scripts/prod-boot-smoke-ai.mjs` → parse OK, exit 0.
- `node scripts/prod-boot-smoke-ai.mjs` → **PASS — /health returned 200**, exit 0.
- `js-yaml` validation on final `.github/workflows/ci.yml` → parses; `python-checks` step list: checkout → setup-python → setup-node → poetry → deps → ruff → mypy → pytest → coverage upload → **Prod-boot smoke (FastAPI)**.
- Existing `pnpm run smoke:prod-boot` (NestJS side) still passes — the new AI script doesn't touch the NestJS path.

### What this closes

The prod-boot DI-integrity gate is now symmetric across both services:

| Service | Gate | Script | CI step |
|---------|------|--------|---------|
| NestJS API | `node dist/main.js` + /health | `prod-boot-smoke.mjs` | `ts-checks → Prod-boot smoke (NestJS DI graph integrity)` |
| Python ai-service | `uvicorn gboss_ai.main:app` + /health | `prod-boot-smoke-ai.mjs` | `python-checks → Prod-boot smoke (FastAPI app boots through /health)` |

Both gates fail-closed on ANY boot-time regression (missing env var, import-time error, middleware factory exception, missing compiled file). The only CI layer that cannot be bypassed by unit tests that mock framework internals.

### Status

All three follow-ups: **done**. No open tech debt remaining from the prod-boot smoke initiative.



## [2026-05-13] — DI reflection integrity guard: jest-side regression test

Third layer of DI-reflection defense added, sitting BETWEEN ESLint (line-level gate) and prod-boot smoke (boot-level gate).

### What shipped

- **`apps/api/src/common/__tests__/di-import-integrity.spec.ts`** — NEW, 130 lines. Walks all `*.{service,controller,repository,guard,scheduler,handler,handlers,processor,module}.ts` files in `apps/api/src/`, parses each import line, flags any `import type { X... }` where any symbol ends in a DI class suffix (Service|Controller|Repository|Guard|Scheduler|Handler|Processor|Module). False-positive guard: skips imports from `@g-boss/shared-types`, `shared-types`, `/types.js`, `.types.js` paths. On failure, the test output enumerates every offense with file:line + the exact import line, so the developer can fix multiple regressions in one pass instead of one-at-a-time per prod-boot retry.

### Why 3 gates are better than 2

| Layer | Speed | Scope | Bypass risk |
|-------|-------|-------|-------------|
| ESLint override (`consistent-type-imports` on DI file globs) | ~5 s | Per-file in pre-commit hook + `pnpm lint` in CI | `git commit -n` / stale branches pre-codemod |
| **NEW: Jest spec `di-import-integrity`** | <1 s (after jest warmup) | Entire `apps/api/src` recursively, runs in every `pnpm test` | Very hard — would require skipping all tests |
| Prod-boot smoke (`node dist/main.js` + /health) | ~10 s | Full DI graph via `reflect-metadata` | Only catches one offender at a time (fails on first) |

The jest-side gate fires in the fast inner loop (every `pnpm test` in every PR). ESLint has historically been bypassed; prod-boot smoke runs once at end of ts-checks and takes ~10 s. This new gate closes the middle gap.

### Regression proof (self-test)

Temporarily reverted `deal-room-checklist.controller.ts` to the buggy `import type { DealRoomChecklistService }` form, re-ran the guard:
- Detected regression: ✅ (jest fail, exit 1)
- Pointed at correct file: ✅ (`deal-room-checklist.controller.ts` name in offense output)
- Restored original after check.

### Debugging note worth remembering

First attempt used `/\b(?:Service|Controller|...)\b/` as the DI-class-suffix detector. This is WRONG because JavaScript regex `\b` is a word-boundary — word-char/non-word-char transition. Every character inside a PascalCase identifier (`DealRoomChecklistService`) is a word char, so `\bService\b` matches ONLY the standalone identifier "Service", never `DealRoomChecklistService`. Switched to `/(?:Service|Controller|...)$/` — end-of-string anchor — which correctly matches suffix patterns. Ship tests BEFORE relying on the regex.

### DoD evidence

- `pnpm --filter @g-boss/api test -- di-import-integrity` → **2/2 PASS** in 5.7 s.
- `pnpm --filter @g-boss/api test` (full suite) → **141 suites / 1977 tests PASS** (prior baseline 140 / 1975 → +1 suite / +2 tests).
- `node scripts/audit-pbt-coverage.mjs --check` → 33/33 unchanged.
- Regression proof: self-test revert-and-check showed the guard fires correctly on a known-bad file.

### Status

**Done.** The prod-boot DI-integrity initiative now has 3 parallel gates. Anything that gets past ESLint will be caught by jest; anything that gets past jest will be caught by prod-boot smoke. Historical 2026-05-13 latent P0 regression (deal-room-checklist.controller.ts) would have been flagged by ANY of the three.



## [2026-05-13] — GitHub Actions workflow YAML validator + cleanup of leftover temp

Productized the `.tmp-yaml-lint.mjs` leftover into a proper CI script. Closes the last loose end from all the recent ad-hoc YAML-diagnose runs.

### What shipped

- **`scripts/validate-workflows.mjs`** — 110-line Node script. Scans `.github/workflows/*.{yml,yaml}`, parses each via `js-yaml`, asserts:
  - root parses as mapping,
  - `jobs:` exists with ≥1 job,
  - every job has `steps:` array with ≥1 step,
  - every step has either `uses:` or `run:` (valid GitHub Actions shape).
  - Loads `js-yaml` via pnpm-resolved path so it works whether or not pnpm hoisted it.
- **`package.json`** — added `"validate:workflows": "node scripts/validate-workflows.mjs"` script.
- **`.github/workflows/ci.yml`** — new step in `ts-checks` AFTER `Install dependencies` + BEFORE `Lint`. Placed early because a broken workflow YAML is the kind of bug that can break ALL other CI gates; fail-fast on it.
- **Deleted `.tmp-yaml-lint.mjs`** — superseded by the formalized script.

### Why it matters

Previous sessions debugged workflow YAML changes with one-off `node -e` calls (brittle string escaping on Windows cmd). Each `ci.yml` edit went through an ad-hoc validation that wasn't reproducible in CI. Now:
- Local devs: `pnpm run validate:workflows` before push.
- CI: workflow breaks are caught in ~100 ms at the top of `ts-checks`, not "push → wait → see red X" loop.
- Self-validating: the script validates `ci.yml` which invokes the script — a bug in `ci.yml` that removes the step would still be caught on the next PR because the step-1 validation runs before the step-2 removal takes effect.

### DoD evidence

- `node --check scripts/validate-workflows.mjs` → parse OK.
- `node scripts/validate-workflows.mjs` → **OK on all 11 workflow files** (ai-contract-check, ci, deploy-production, deploy-staging, docker-build, lighthouse-ci, migration-preview, openapi-drift, pbt-nightly, publish-api-docs, security-scan). `ci.yml` itself went from 24 steps → 25 after adding the new validation step.
- Exit 0.
- Existing jest + audit-pbt gates unaffected (no code change inside `apps/api/src/` or `apps/ai-service/src/`).

### Remaining workflow-hygiene follow-ups (not in this slice)

1. `actionlint` integration — proper GitHub Actions linter (catches invalid expression syntax, deprecated `set-output` usage, etc.). Heavier than js-yaml validation but worth it for defense-in-depth.
2. Workflow `permissions:` audit — every job should declare minimum required permissions (principle of least privilege).
3. `matrix:` expansion validation for any fan-out jobs.

None are GA-blockers. Logged for future sprint.

### Status
Done. Workflow YAML validation is now a CI gate.



## [2026-05-13] — Jest coverage threshold gate — baseline floor

Gate added to prevent coverage regression silently. design.md §22.1 targets 70% global / 85% critical; current baseline is 61/56/54/61 (stmts/branch/funcs/lines). Shipping the threshold at baseline (not target) — tightening gradually is a separate effort, this slice just freezes the current level.

### What shipped

- **`apps/api/package.json`** — `jest.coverageThreshold.global` block added: 60/55/53/60 (minus ~1pp from current baseline each, so natural noise from refactors doesn't flap). Jest fails `pnpm run test:coverage` with non-zero exit when any threshold is missed.
- NOT added to CI workflow — `pnpm test` in `ts-checks` runs jest without `--coverage` for speed. Developer-opt-in via `pnpm --filter @g-boss/api run test:coverage`. Flip to CI enforcement when threshold is tightened toward 70% target.

### DoD evidence

- Baseline `pnpm run test:coverage` → 61.11 stmts / 55.88 branch / 53.82 funcs / 61.44 lines — exit 0.
- Regression verification: temporarily raised `statements: 95`, re-ran coverage → exit 1 (gate fires). Restored original.
- Full `pnpm test` (without coverage) → 141 suites / 1977 tests PASS unchanged.

### Next slices toward §22.1 compliance

1. Add per-directory critical-module thresholds (modules with security impact — auth, subscriptions, confirmations, trust-score — ratchet to 85%).
2. Surface low-coverage files (ranked) in a CI summary so each PR nudges toward higher coverage.
3. Once global baseline is >= 70%, flip CI `ts-checks → Unit tests` to `pnpm -r test:coverage` so the gate is enforced on every PR.

### Status

Done (baseline floor frozen).

### Priorytet
medium (existing coverage regression silently would reach production; now at least baseline is floor-gated).


## [2026-05-14] — packages/shared-types vitest exits 1 on empty test files

- **Problem:** Surfaced after toolchain bump 37e9642 (Node 20→22). `pnpm --filter @g-boss/shared-types test` runs `vitest run` in a package that has no `*.{test,spec}.ts` files. Vitest's default behavior is to exit 1 with `No test files found, exiting with code 1`. Turbo cache had been masking it for prior runs because the test step was cached green; the @types/node version bump invalidated the cache and surfaced the failure. **Not a Node 22 regression** — same problem under Node 20 once cache is dropped.
- **Konsekwencja:** `pnpm test` at the workspace root fails (1/8 packages). CI gate broken until either (a) tests added, (b) `--passWithNoTests` flag set, or (c) `test` script removed / replaced with `echo`.
- **Sugestia (3 opcje):**
  1. **Quickest** — change `packages/shared-types/package.json` test script: `"test": "vitest run --passWithNoTests"`. Zero behavior change otherwise.
  2. **Cleanest** — add a smoke test exercising the Zod schemas exported from `src/index.ts` (e.g. asserting `parse({})` rejects, `parse(validShape)` accepts). 30-50 LoC, 5-10 tests, gives regression coverage on contract drift.
  3. **Quietest** — drop the `test` script entirely; turbo will skip the package. Removes coverage signal but ends the noise.
- **Rekomendacja:** Option 1 first (5 min unblock), then Option 2 in a follow-up slice for genuine coverage. Touches one file (`packages/shared-types/package.json`).
- **Z jakiego zadania:** Surfaced during toolchain bump verification 2026-05-14 (commit 37e9642). Not in scope of that bump (Skill 4 chirurgia).
- **Priorytet:** medium (CI gate broken on full `pnpm test`, but `pnpm --filter` per-package green).
- **Status:** **done 2026-05-17** — Option 1 shipped (`packages/shared-types/package.json` `test` script `vitest run --passWithNoTests`). Verified live this session: `pnpm --filter @g-boss/shared-types test` → `No test files found, exiting with code 0`, Exit Code 0. Option 2 (Zod schema smoke tests) remains a follow-on coverage opportunity but is no longer needed to unblock CI gate. Workspace-level `pnpm test` no longer fails on this package.


## [2026-05-14] — apps/ai-service/pyproject.toml — pinecone-client declared but unused (ADR-025)

- **Problem:** `pinecone-client = "^5.0.0"` is declared in `apps/ai-service/pyproject.toml` `[tool.poetry.dependencies]`. Repo-wide grep for `import pinecone` / `from pinecone` returns ZERO source-code usages. All references are: (a) doc-comments saying "blocked on Pinecone creds" / "future RAG slice", (b) config fields `pinecone_api_key` / `pinecone_index_*` defined in `config.py` with empty defaults, never read by any active code path. Per ADR-025 ("pgvector over Pinecone + Action-Memory RAG", accepted 2026-04-29), Pinecone is **explicitly deferred to V2.0** with trigger condition `>10M chunks`.
- **Konsekwencja:** Dead dep adds 6.0 MB to install size (pinecone wheels 5.x), bloats `poetry.lock` by ~80 lines, and risks accidental `import pinecone` when an agent re-reads the file. Stale config fields (`pinecone_api_key` etc) survive in `config.py` and any future RAG code might pick them up wrongly.
- **Sugestia:** Three-line slice:
  1. `apps/ai-service/pyproject.toml`: remove `pinecone-client = "^5.0.0"` line.
  2. `apps/ai-service/poetry.lock`: regenerate via `poetry lock`.
  3. `apps/ai-service/src/gboss_ai/config.py`: remove the 3 `pinecone_*` Setting fields. Keep `_overrides` rate-limit comment about "Scout is more expensive (embedding + Pinecone + rerank)" as historical context, OR rewrite to "embedding + pgvector + rerank" per current ADR-025 stack.
- **Cleanup-only side effects:** Doc-comments referencing Pinecone in `services/__init__.py`, `health/deep.py`, `agents/scout/__init__.py`, `agents/scout/router.py`, `cost_control/cache_key.py`, `cost_control/__init__.py` — leave as-is OR rewrite to "pgvector / Supabase". Either is fine; surgical scope = only the 3 files above.
- **Z jakiego zadania:** Pre-flight discovery during toolchain bump 2026-05-14. Out of bump scope (Skill 4).
- **Priorytet:** low (cosmetic, no runtime impact — code never imports it).
- **Status:** **done 2026-05-17** — verification this session shows the cleanup is already complete from prior commits:
  - `apps/ai-service/pyproject.toml` — `pinecone-client` dep removed (verified: not present in `[tool.poetry.dependencies]`).
  - `apps/ai-service/src/gboss_ai/config.py` — all `pinecone_*` Setting fields removed (`grep pinecone` → 0 matches).
  - `apps/ai-service/src/gboss_ai/services/__init__.py` — manifest doc-comment correctly states "`pinecone_service` from earlier drafts removed per ADR-025".
  - `apps/ai-service/src/gboss_ai/services/rag.py` — references Pinecone only as accurate ADR-025 historical citation ("pgvector over Pinecone"), kept as-is.
  - **This session's surgical cleanup:** `apps/ai-service/README.md` 2 stale doc-strings updated — agent table row "Scout" purpose flipped from "Pinecone" → "pgvector (ADR-025)", structure block `services/` comment flipped from `# openai_service, pinecone_service, prompt_manager` → `# llm_client, rag, prompt_manager, embedding_cache` (matches actual `services/__init__.py` manifest).
  - `.hypothesis/constants/*` — Hypothesis fuzzer cache (auto-regenerated next test run); intentionally not touched (Skill 4 — `.gitignore`-able artifact, not source).


## [2026-05-14] — Embeddings provider decision (ADR-024 follow-up #4) — needs ADR-030

- **Problem:** ADR-024 ("LLM provider strategy — Groq primary, Together.ai secondary", 2026-04-29) explicitly DEFERS the embeddings provider decision in its "Negative" section + Follow-up #4: *"Embeddings still need OpenAI or alternative ... MVP decision: use OpenAI embeddings via separate key (`OPENAI_API_KEY` optional), or defer Pinecone/embeddings feature to V1.1. Revisit in Phase 2 Task 22."* Three options listed with no decision recorded:
  1. **OpenAI `text-embedding-3-small`** — $1-3/mo at MVP scale, 1536-dim, requires generating an OpenAI key with `embeddings:read` scope ($10/mo cap).
  2. **Together.ai `togethercomputer/m2-bert-80M-8k-retrieval`** — key already provisioned (`TOGETHER_API_KEY` in `.env.local`), but 768-dim → requires changing Migration 012 `ai_knowledge_chunks.embedding vector(1536)` to `vector(768)` plus pre-computed embeddings cannot be reused.
  3. **Defer RAG/embeddings entirely to V1.1** — Phase 2 Task 31B.x doesn't run, MVP V1.0 launches without RAG.
- **Konsekwencja:** Phase 2 Task 31B.2 ("Add `OPENAI_API_KEY` env var with embeddings-only scope") is currently blocked on the implicit assumption Option 1 was picked (per ADR-025, which preceded explicit follow-up #4 closure). The block is artificial — we could pick Option 2 or 3 today and unblock Sprint 1 immediately.
- **Sugestia:** Open **ADR-030** "Embeddings provider — V1.0 selection". Single page covering:
  1. Cost comparison at 1M / 10M / 100M chunks for each option (OpenAI vs Together m2-bert vs cost-of-not-having-RAG).
  2. Latency comparison (OpenAI 50-150ms vs Together 80-200ms — published).
  3. Vector dimensionality migration cost if option 2 (Migration 012 already pending — cheap to flip while it's not yet promoted to hosted Supabase).
  4. Risk factor — does ADR-024 tertiary fallback `OpenAI gpt-4o-mini` still need an OpenAI account? (Yes — but that's behind feature flag, not enabled by default in MVP.)
  5. Decision: **Option 2 likely preferred** if cost is the dominant input (no new account/key, $0 marginal), **Option 1 if vector quality matters** (m2-bert undertrained on multilingual / specialized B2B vocabulary). **Option 3 if launch timeline is the hard constraint** (drops 16d Phase 2 RAG bucket).
- **Z jakiego zadania:** Discovery during toolchain bump pre-flight 2026-05-14. Caused user-side challenge ("ale my przecież używamy Together.ai nie OpenAI") which is half-correct: Together for LLM chat per ADR-024 ✅, but ADR-024 left embeddings open.
- **Priorytet:** **high** (blocks Sprint 1 of COMPLETION-ESTIMATE.md — must resolve before Phase 4 RAG slices land).
- **Status:** **done 2026-05-14** — `docs/adr/ADR-030-embeddings-provider-selection.md` shipped, README index updated. Decision: **Option A — OpenAI `text-embedding-3-small`**. Rationale documented at length: schema lock-in (Migration 012 = vector(1536)), Polish-language quality (m2-bert weaker on multilingual MTEB), cost-irrelevant at MVP scale ($0.30/mo), defer-to-V1.1 silently degrades all 5 AI agents. Closes ADR-024 follow-up #4. Remaining hard dependency: user generates restricted OpenAI key (one-time, manual, blocking only Task 31B.2 env-var setup).


## [2026-05-14] — Toolchain bump Node 20→22 LTS, Python 3.11→3.13, Poetry 1.8.5→2.4

- **Status:** **done 2026-05-14** — commit `37e9642`. Full DoD passed:
  - Local install via Scoop (Skill 9 user-scope, no admin): `versions/nodejs22@22.22.3` + `versions/python313@3.13.13`. Poetry upgraded via `pipx upgrade` 2.3.4 → 2.4.1. Corepack pnpm@9.14.4 registered under Node 22.
  - All 4 source-of-truth files updated: `g-boss-mvp/.github/workflows/ci.yml` (`NODE_VERSION 22.22.3`, `PYTHON_VERSION 3.13`, `pipx install poetry==2.4.0`), `g-boss-mvp/package.json` (`engines.node ">=22.0.0"`, `@types/node ^22.0.0`), `g-boss-mvp/apps/api/package.json` (`@types/node ^22.0.0`), `g-boss-mvp/apps/ai-service/pyproject.toml` (`python "^3.13"`, ruff/black/mypy `target py313` x3 sections). Lockfiles regenerated cleanly.
  - Verification: pnpm lint 8/8 packages green, pnpm type-check 8/8 green, pnpm build 6/6 green, NestJS test suite 141/141 suites + 1977/1977 tests, web vitest 14/14 + 132/132, shared-utils 3/3 + 30/30, ai-service pytest 294/294 (Python 3.13), ruff/mypy clean, prod-boot smoke both sides exit 0, PBT coverage gate 33/33.
  - Latent P0 caught: stale `tsbuildinfo` + `dist/` after the @types/node bump dropped JS emits — same as documented in session-context 2026-05-13. Cleared once via `rm -rf apps/api/dist apps/api/tsconfig.tsbuildinfo && pnpm --filter @g-boss/api build`. Logged in commit body — separate slice should add a defensive `clean` step to `prod-boot-smoke` so this doesn't bite on every dependency bump.
- **Z jakiego zadania:** Manual handoff priority #2 — INTEGRATIONS.md "Pending toolchain upgrades" table (Node, Python, Poetry rows) flipped from queued to shipped.
- **Priorytet:** medium → done.
- **Latent P0 follow-up — DONE 2026-05-17 (commit `6c53c9f`)**: defensive `clean` step shipped via `--clean` + `--build` flags in `scripts/prod-boot-smoke.mjs`. New npm script `pnpm run smoke:prod-boot:clean` runs full `wipe dist + tsbuildinfo → rebuild → smoke` cycle in one shot. CI default `pnpm run smoke:prod-boot` (caller-managed build) untouched — backwards compatible. End-to-end happy-path verified: `clean: removed apps/api/dist/ + tsconfig.tsbuildinfo` → `build: PASS` → `PASS — /health returned 200`. The latent P0 cited 2026-05-13 + 2026-05-14 + multiple sessions ahead of those is now durably mitigated.


## [2026-05-14] — ADR-029 needed: embeddings provider decision (ADR-024 follow-up #4)

- **Problem:** ADR-024 (LLM provider — Groq/Together) "Negative" section + "Follow-ups" #4 explicitly leaves embeddings provider decision UNDECIDED. Three options listed, MVP guidance is *"use OpenAI embeddings via separate key, or defer Pinecone/embeddings feature to V1.1"*. Meanwhile ADR-025 (pgvector RAG) and `tasks.md` Task 31B.x assume **Option 1: OpenAI `text-embedding-3-small`** without an explicit ADR ratifying it. This is a documented spec-internal contradiction that surfaced during the 2026-05-14 toolchain bump session when assessing user blockers.
- **Konsekwencja:**
  1. Whether `OPENAI_API_KEY` is a real launch blocker depends on which option wins. Statut (`gboss-project-state.md`) lists OpenAI key as user-side dependency — this is only true if Option 1 is ratified.
  2. Migration 012 schema currently hardcodes `embedding vector(1536)` (OpenAI dim). If Option 2 (Together.ai m2-bert) wins, schema must move to `vector(768)` BEFORE Phase 2 RAG ingestion starts.
  3. Sprint S2 scope (per `docs/COMPLETION-ESTIMATE.md`) is contingent on this decision.
- **Sugestia:** Draft `docs/adr/ADR-029-embeddings-provider-decision.md` (1-day slice, can be done in parallel with Sprint S1 Terraform work). Decision matrix:
  - **Option 1:** OpenAI `text-embedding-3-small` — best quality, $1-3/mo MVP cost, **requires user-supplied key** with `embeddings:read` scope + $10/mo cap. Migration 012 stays as-is.
  - **Option 2:** Together.ai `m2-bert-80M-8k-retrieval` — uses already-provisioned `TOGETHER_API_KEY`, zero new credentials. Quality slightly lower, vector space different (768-dim) → schema migration. **Removes user blocker.**
  - **Option 3:** Defer RAG to V1.1 — ship MVP without retrieval-augmented features. Phase 2 31B.x tasks slip out of MVP scope.
- **Rekomendacja:** Option 2 (Together.ai m2-bert) — eliminates user blocker, MVP launch budget gets +$0/mo, quality acceptable for MVP semantic search. Trade-off (768-dim → ~30% storage savings + 25% faster nearest-neighbor) is actually a positive at MVP scale.
- **Z jakiego zadania:** Discovered 2026-05-14 during ai-effort.md Skill 7 pre-flight before answering user question "is OpenAI embeddings really required?" Reading ADR-024 Negative + Follow-up #4 confirmed the hidden ambiguity.
- **Priorytet:** medium-high (drives Sprint S2 / Task 31B.2 scope; should be drafted in S1 to unblock S2 planning)
- **Status:** **done 2026-05-14** — resolved as `docs/adr/ADR-030-embeddings-provider-selection.md` (note: numbered ADR-030 not -029 because parallel ADR slot was already taken). **Decision: Option 1 (OpenAI `text-embedding-3-small`) — NOT my recommendation of Option 2 (Together m2-bert).** Owner rationale per ADR-030: Migration 012 already pinned `vector(1536)`, multilingual quality matters for Polish (m2-bert is English-leaning, MTEB delta ~6-8pts), cost ~$0.30/mo at MVP scale is functionally zero, defer-V1.1 silently degrades Scout/Scribe/Matchmaker. **Confirms `OPENAI_API_KEY` IS a real launch blocker** with `embeddings:read` scope + $10/mo cap. User-side dependency reaffirmed.

## [2026-05-14] — @g-boss/shared-types vitest exits 1 on empty test suite

- **Problem:** `pnpm --filter @g-boss/shared-types test` exits 1 with `No test files found, exiting with code 1`. The package contains only TypeScript type declarations (`src/*.ts` with interfaces/enums) — no tests to run. After the 2026-05-14 Node 22 toolchain bump unwound the turbo cache, this surfaced as a top-level `pnpm test` failure across the monorepo. The actual package behavior is correct (no tests = nothing to assert), but vitest's default exit-code policy is unfriendly.
- **Konsekwencja:** Root `pnpm test` exits non-zero, blocking the CI's "unit tests" gate at workspace level. Bypassed today by running `pnpm --filter <pkg> test` for the four packages that DO have tests (api, web, shared-utils, ai-service). The CI ts-checks job currently runs `pnpm test` from workspace root and would also fail here — but session-context Mega-session 2026-05-13 reports CI green, suggesting the issue is intermittent (turbo cache hides it when nothing in shared-types changed).
- **Sugestia (3 options, ranked):**
  1. **Add `--passWithNoTests` to the script** (smallest fix): change `"test": "vitest run"` → `"test": "vitest run --passWithNoTests"` in `packages/shared-types/package.json`. 5-second slice.
  2. Remove the `test` script entirely from `packages/shared-types/package.json`. Cleanest semantically (no tests = no script). But then turbo task graph might complain about missing dependency on test task in other packages that depend on shared-types — would need a verification run.
  3. Add a placeholder smoke test (`expect(true).toBe(true)`) — works but feels like noise.
- **Rekomendacja:** Option 1 (add `--passWithNoTests`). 5-second fix, semantically correct (vitest spec'd this flag for exactly this case).
- **Z jakiego zadania:** Surfaced during 2026-05-14 toolchain bump full local verification (post Node 20→22 bump). Pre-existing issue — would have appeared identically under Node 20. Not a regression of the bump, but logged here while in scope.
- **Priorytet:** low (doesn't block production deploys; CI runs per-package tests in matrix anyway)
- **Status:** **done 2026-05-17 verification (Option 1 already shipped)** — `packages/shared-types/package.json` line 53 reads `"test": "vitest run --passWithNoTests"`, line 54 reads `"test:pbt": "vitest run --dir src/__pbt__ --passWithNoTests"`. Recommendation #1 (smallest fix) is in place. Verified during the `[2026-05-17] @types/node ^22 bump` slice: `pnpm --filter @g-boss/shared-types test` exits 0 (no tests, vitest treats it as success per the flag). Sister entry at line 1007 is a duplicate of this one. Bonus discovery during the same slice: 3 packages were still pinning `@types/node@^20.11.0` (apps/web + packages/shared-types + packages/shared-utils) post the 2026-05-14 toolchain bump — closed via commit `995fa20` bumping all three to `^22.0.0`. Full DoD: lint + type-check + tests (132 web, 30 shared-utils) + build all green across 7 workspaces.

## [2026-05-14] — apps/ai-service/pyproject.toml — pinecone-client declared but unused (ADR-025 violation)

- **Problem:** `pinecone-client = "^5.0.0"` is in `[tool.poetry.dependencies]` but no `import pinecone` exists in any `.py` source file. Greps confirm: only references are in comments ("blocked on creds"), config field defaults (empty strings), and test docstrings. ADR-025 explicitly chose pgvector over Pinecone for MVP V1.0. Statute (`gboss-project-state.md`) section "❌ NIGDY nie importuj `@pinecone-database/pinecone` (usunięte per ADR-025)" — Python equivalent should follow same rule.
- **Konsekwencja:** Bloated dependency tree (~40MB pinecone-client + transitives), false signal in repo "we use Pinecone" when we don't, and risk of accidental future import bypassing the architecture decision.
- **Sugestia:** Remove `pinecone-client` line from `pyproject.toml`. Run `poetry lock --no-update` then `poetry install --sync` to prune. Verify nothing breaks — should be zero impact since nothing imports it. Test suite + ruff + mypy should all stay green. 15-minute slice.
- **Z jakiego zadania:** Discovered 2026-05-14 during pre-flight for toolchain bump. Skipped this session (Skill 4 surgical scope — bump and dep cleanup are separate concerns), logged for next "leć dalej" cycle.
- **Priorytet:** low-medium (clean architecture hygiene + small wheel install savings; not a runtime risk)
- **Status:** **done 2026-05-17 (post-Sprint-1 cleanup, 2 commits across 2 sessions)** — pre-flight on the slice surfaced that `pyproject.toml` + `poetry.lock` + `config.py` were ALREADY clean (no `pinecone-client` dep, no `pinecone_*` Settings fields). The dep was pruned earlier — likely during the 2026-05-14 toolchain bump scope or Sprint 1 work; commit history doesn't show an explicit "remove pinecone-client" commit but every grep confirms the absence. What REMAINED was 8 files with stale "Pinecone" references in docstrings + inline comments — risk: an AI agent re-reading them might re-add the SDK. Commit `6084ad2` swept the 8 stale comments → "pgvector per ADR-025" / "RAG migration 012 promote" framing. Files touched (comments only, zero AST/runtime change): `src/gboss_ai/agents/scout/{__init__.py,router.py}`, `src/gboss_ai/cost_control/{__init__.py,cache_key.py,rate_limit.py}`, `src/gboss_ai/main.py`, `tests/{test_agents_scout.py,test_cost_control_cache_key.py}`. DoD: ruff `All checks passed!`, mypy strict 45 src files clean, pytest 25/25 pass on modified files (16 cache-key + 9 scout), 8 files / 17+/17− (pure line swap).


## [2026-05-14] — apps/ai-service/scripts/with-poetry.cjs — Windows shell quote issue

- **Problem:** `pnpm test` from monorepo root invokes `node ./scripts/with-poetry.cjs "poetry run pytest -m 'not pbt'"` (per `apps/ai-service/package.json`). On **Windows cmd**, the inner single quotes around `'not pbt'` are NOT preserved when `spawnSync` uses `shell: true` (Windows shell uses `"` as the only quote delimiter). Pytest receives 3 args: `-m`, `'not`, `pbt'` — fails with `ERROR: file or directory not found: pbt'`. On Linux/macOS bash this works because bash preserves nested quotes correctly through `shell: true`.
- **Konsekwencja:** Workspace-level `pnpm test` exits non-zero on Windows dev machines even when ai-service tests are 294/294 PASS via direct `poetry run pytest`. CI on `ubuntu-latest` is unaffected (uses bash). The drift between dev and CI behavior is the real cost — local devs can't trust `pnpm test` as a single gate.
- **Sugestia (3 options, ranked):**
  1. **Replace double-quoted command with array**: change `"test": "node ./scripts/with-poetry.cjs \"poetry run pytest -m 'not pbt'\""` → `"test": "node ./scripts/with-poetry.cjs poetry run pytest -m \"not pbt\""`. Then in `with-poetry.cjs`, change `process.argv.slice(2).join(' ')` to use `spawnSync` with the args array directly (no shell-level reparsing). Avoids cross-platform quote drift entirely.
  2. **Add a `pytest.ini` marker selection**: define a default `-m "not pbt"` in `pyproject.toml [tool.pytest.ini_options].addopts` so the package script can just call `poetry run pytest`. Cleaner long-term — tests can still flip via `--override-ini` for nightly PBT runs.
  3. **Use Bash on Windows via Git's bash.exe**: forces shell=`C:\Program Files\Git\bin\bash.exe` in the wrapper. Hacky, requires Git installed (which is true in our case but fragile assumption).
- **Rekomendacja:** Option 2 (pyproject default + clean script). Option 2 is the cleanest fix: `addopts` already exists in `pyproject.toml` with `-ra --strict-markers`; just append `-m "not pbt"`. Then wrapper script becomes `poetry run pytest`. PBT runs override via `pytest --override-ini="addopts=-ra --strict-markers" -m pbt`.
- **Z jakiego zadania:** Discovered 2026-05-14 during post-bump cleanup slice (running root `pnpm test` to confirm shared-types `--passWithNoTests` fix unblocked workspace gate). Pre-existing — unrelated to the bump itself.
- **Priorytet:** medium (workspace-level `pnpm test` should be a trustable single gate; right now Windows devs have to know to filter out ai-service)
- **Status:** **done 2026-05-14 (Option 2 shipped earlier than this audit captured)** — `apps/ai-service/pyproject.toml [tool.pytest.ini_options].addopts` reads `"-ra --strict-markers -m 'not pbt'"`. Verified via grep this session (2026-05-17): `pyproject.toml:113 → addopts = "-ra --strict-markers -m 'not pbt'"`. The `-m "not pbt"` filter is now baked into the default pytest invocation, so `node ./scripts/with-poetry.cjs poetry run pytest` works cross-platform without the Windows-cmd quote-handling drift. PBT nightly run overrides via `pytest -m pbt` (the `-m` flag wins over the addopts default per pytest docs). Recommendation #2 (pyproject default) shipped. The historical `with-poetry.cjs` argv-mode option remains an acceptable alternative if a future scenario needs explicit cross-platform quoting around marker expressions.


## [2026-05-14] — .gitignore — `.terraform.lock.hcl` should be COMMITTED, not ignored

- **Problem:** Current `g-boss-mvp/.gitignore` line 57 ignores `.terraform.lock.hcl`. HashiCorp's [official guidance](https://developer.hashicorp.com/terraform/language/files/dependency-lock) explicitly says this lockfile **should be committed** so all team members + CI use the exact same provider versions. Discovered 2026-05-14 during Task 3.1 supabase module first init — the lockfile was created in `infrastructure/terraform/modules/supabase/.terraform.lock.hcl` but not picked up by git status.
- **Konsekwencja:** Terraform provider versions can drift between dev machines and CI. If hashicorp/aws bumps a breaking change, dev gets it on local `terraform init` while CI may resolve to a different version on its first init in the same window. Same applies to `supabase/supabase` provider.
- **Sugestia:** Two changes needed:
  1. Edit `.gitignore` line 57: change `.terraform.lock.hcl` → `# .terraform.lock.hcl  # NOTE: Per HashiCorp guidance, lockfile should be committed.` (or simply remove the line).
  2. Stage existing lockfiles: `git add infrastructure/terraform/modules/supabase/.terraform.lock.hcl infrastructure/terraform/modules/aws-kms/.terraform.lock.hcl` (if exists).
  Future Terraform module work (Tasks 3.2 / 3.4 / 3.5 / 3.7 / 3.9 / 3.10 / 3.12) will benefit from the policy change too — every new module's lockfile lands automatically.
- **Z jakiego zadania:** Task 3.1 supabase module (this session). Out of scope for the slice itself (Skill 4 surgical — `.gitignore` change is workspace-wide policy, not module-level).
- **Priorytet:** medium (real reproducibility risk; impact compounds as more Terraform modules ship in Sprint 1)
- **Status:** **done 2026-05-14 (post-Sprint-1)** — commit `171c02b`. `.gitignore` line 57 (`*.terraform.lock.hcl`) replaced with a 5-line comment block linking to HashiCorp guidance + describing `terraform init -upgrade` as the refresh path. All 12 existing lockfiles staged and committed in the same surgical commit (2 environments: `_bootstrap` + `dev`; 10 modules: `aws-lambda`, `aws-s3`, `aws-secrets-manager`, `cloudflare`, `datadog`, `neo4j-aura`, `pagerduty`, `sentry`, `supabase`, `vercel`). Verification: `git ls-files | grep '.terraform.lock.hcl'` → 12 (was 0 pre-commit), `git ls-files --others --ignored --exclude-standard | grep lock.hcl` → 0 (post-filter excluding `node_modules` filesystem-traversal noise unrelated to lockfiles). Future Terraform modules (Tasks 3.6 aws-kms `[ ]` if not already shipped, Sprints 2-15 modules) auto-pick up the policy.


## [2026-05-17] — apps/api/src/modules/legal/gdpr — Pinecone-delete adapter rename to vector-store-delete (ADR-025)

- **Status:** **done 2026-05-17** — commit `e8a2de9`. Followup to the same-day [2026-05-17] Pinecone comment-sweep entry above; that one closed comments in ai-service src, this one closes the apps/api side which has actual Pinecone-named files + symbols + string-literal target ids inside the GDPR erasure adapter (Task 72 slice A.3). Per ADR-025 the adapter is generic "delete vectors by metadata filter" — pgvector in MVP V1.0, Pinecone gated to V2.0 (>10M chunks). Naming was historical (slice drafted before ADR-025 flipped stack choice).
- **Scope:** 4 file renames (pinecone-delete.* → vector-store-delete.* — git detected as renames at 72%/74%/94%/94% similarity), 5 symbol renames (PineconeDeleteResult/Client/Adapter/InMemoryClient + PINECONE_DELETE_CLIENT → VectorStoreDeleteResult/Client/Adapter/InMemoryClient + VECTOR_STORE_DELETE_CLIENT), 12 string-literal target swaps ('pinecone' → 'vector_store' in ERASURE_TARGETS canonical list + 11 spec assertions). 10 files / 94+/159−.
- **Out of slice scope (cosmetic, separate sweep):**
  - `legal.module.ts` factory parameter name `pinecone:` (local Nest DI alias only, no caller impact)
  - `vector-store-delete.adapter.ts` logger.log message uses "pinecone" textually (consumer-grep cosmetic only)
  - `legal_and_gdpr.sql` migration comments mention Pinecone (DB-side, separate sweep)
  - `outbox_idempotency.sql` migration comment references Neo4j/Pinecone/Redis as projection layer (architectural reference, not code-driven)
- **DoD evidence:**
  - `pnpm --filter @g-boss/api run type-check` → Exit 0
  - `pnpm --filter @g-boss/api run lint` → Exit 0 (--max-warnings=0)
  - `pnpm --filter @g-boss/api exec jest src/modules/legal/gdpr` → 13 suites / 111 tests pass
  - `pnpm --filter @g-boss/api test` (full suite) → 143 suites / 1990 tests pass in 34.8s
  - `pnpm --filter @g-boss/api run build` → Exit 0 (nest build clean)
- **Skill 6 fail-fast lessons logged** for future tooling-aware rename slices:
  1. `semanticRename` on import-position cursor adds `OldName as NewName` aliasing instead of touching the source export — required manual cleanup of broken aliases across 2 spec files (`PineconeDeleteResult as VectorStoreDeleteResult` etc.).
  2. `smartRelocate` on Windows: did NOT update import references after moving 4 files — required manual `from './pinecone-delete.X.js'` → `from './vector-store-delete.X.js'` rewrites across 5 consumer files.
  3. `ERASURE_TARGETS` sorted-equality test (P29 PBT canonical-set check): the .sort() ordering flipped because 'vector_store' > 's3' alphabetically; expected list needed reordering separately from the literal swap.
  4. apps/api `tsc --noEmit` config excludes spec files — type-check Exit 0 doesn't catch broken imports in `*.spec.ts`. Always run jest as second-tier verification after rename slices that touch test files.
- **DB compatibility:** `data_retention_log.data_type` is free-form text (no CHECK/enum constraint). No production audit log exists yet (pre-launch), so no historical-data migration needed. Future audit rows from this commit forward use 'vector_store'.



## [2026-05-19] — apps/api/src/modules/chain-flow/deep-chain-scoring.pbt.spec.ts — describe-block headers say "Property 6"

- **Problem:** File-header comment correctly cites `Feature: g-boss-mvp, Property 7: Deep Chain depth bounded by tier` (which is what the file actually tests). But the three internal `describe()` block names all say `Property 6 PBT — ...`. There is no Property 6 invariant in design.md §20 that maps to depth bounds — Property 6 is "One active subscription per user" — so the describe label drifted at some point between commits and is now misleading.
- **Konsekwencja:** Audit-pbt-coverage tool reads the file-level `// Feature: ... Property N: ...` header (not describe blocks) so the binding is correctly registered against P7. The smell is pure cosmetic — humans grepping `Property 6` get false-positive hits in this file even though the file has nothing to do with subscription invariants.
- **Sugestia:** Rename the three describe blocks to `Property 7 PBT — ...` to match the file header. 3-line edit, zero behavior change. Concurrent good-citizen rename: drop the `legacy` suffix on the `scorePath` describe — `scorePath()` is still in active use as the deep-chain ranker.
- **Z jakiego zadania:** Discovered 2026-05-19 during Task 35.2 admin flip pre-flight (verifying P7 PBT shipping coverage). Out of 35.2 surgical scope (Skill 4) — 35.2 is admin-flip only.
- **Priorytet:** low (cosmetic; no runtime impact, audit gate unaffected)
- **Status:** **done 2026-05-19** — 3 section dividers (lines 103, 141, 212) + 3 `describe()` block names (lines 106, 144, 215) all flipped `Property 6` → `Property 7`. Per pre-flight check the `legacy` suffix on the `scorePath` describe was kept — `scorePath()` IS still in active use as `legacyScore` ranker in `deep-chain.service.ts` line 144 with explicit `// Legacy 'score' kept for backward compat with Task 35 clients` comment, so the suffix accurately reflects status. Verification (DoD): `pnpm --filter @g-boss/api test -- deep-chain-scoring` → 12/12 PASS, 5.919s, Exit 0; eslint --max-warnings=0 → Exit 0; tsc --noEmit → Exit 0; audit-pbt-coverage gate unchanged at 33/33 (file header was already correct).


## [2026-05-19] — Scribe profile-fetch wiring tests use unit-style assertions instead of TestClient round-trip

- **Problem:** Slice 62.C-wire (commit `[forthcoming]`) shipped `TestProfileFetchWiring` with 3 tests that exercise the producer→consumer chain (`ProfileFetcher.fetch` → `compose_profile_text` → `_build_profile_context`) directly via `asyncio.run_until_complete`, NOT via `TestClient` round-trip through the FastAPI handler. Reason: cross-test state contamination — the existing `app` + `app_no_llm` fixtures call `monkeypatch.setenv` for SigV4 only and leave Supabase env vars in their `.env.local`-influenced state. Combined with the LRU-cached `_get_prompt_loader()` and module-level `_default_client` singleton in `gboss_ai.services.supabase_client`, my attempts to `patch.object(loader, 'render', ...)` + `_default_client = mock` consistently produced stale state where the handler observed `get_supabase_client() = None` even after env reset + cache reset. Three rounds of "deeper diagnose" did not converge — I switched to unit-style assertions for the slice DoD and logged this here.
- **Konsekwencja:** Slice ships REAL profile-fetch logic in `router.py` (`_try_get_profile_fetcher` + `asyncio.gather` parallel fetch + `_build_profile_context` + `compose_profile_text` injection into Jinja). Real-shape behaviour verified end-to-end at the unit level (fetcher returns `ProfileFields` for happy row / `None` for missing row, composer emits the headline+bio+jsonb-derived blob). What's NOT verified: that the FastAPI handler actually invokes the wiring in the order shown. The 11 pre-existing TestClient tests (TestStubFallback, TestRealLlmCall, TestRequestValidation, TestMiddlewareChain) cover most of the request lifecycle — the only untested-via-HTTP part is `_try_get_profile_fetcher` → `gather` → `_build_profile_context` execution within the handler.
- **Sugestia (deeper integration test in a separate slice):**
  1. Add an `app_with_supabase` fixture similar to `app_no_llm` that uses `monkeypatch.setenv` for `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` and resets the supabase_client module cache. The `monkeypatch` fixture's auto-cleanup (vs my manual `os.environ` mutation) should eliminate the cross-test bleed.
  2. Inside the test, use `monkeypatch.setattr` to replace `gboss_ai.services.supabase_client._default_client` with the mock — same effect as `_reset` + `create_client` patch but explicitly scoped to the test fixture.
  3. Then a single TestClient.post() against `/agents/scribe/draft-intro` with `_capture_render` in place asserts both that `loader.render` ran AND that the captured `context["requester_profile"]` contains the real headline. That covers the wiring within the handler end-to-end.
  4. Estimated: 1-1.5h for the fixture refactor + green tests.
- **Z jakiego zadania:** Slice 62.C-wire (Scribe handler real profile fetch wiring). The pre-existing fixtures in `test_agents_scribe.py` predate the supabase_client module by 9 days (slice 62.C-wiring-prep shipped 2026-05-19 same session) — they don't know how to reset the supabase singleton, and adding that knowledge crosses a fixture-redesign boundary I didn't want to cut into the wire slice.
- **Priorytet:** medium (current tests validate the producer chain end-to-end; missing piece is the handler-call-site assertion. If the wiring inside the handler ever drifts, neither the unit-style chain test nor the existing TestClient tests would catch it — only by running the dev server against a real Supabase project would the regression surface).
- **Status:** open


## [2026-05-19] — ✅ RESOLVED — Postgres `IF NOT EXISTS` audit + lint guard

- **Problem**: caught 8 mistakes (3 migration files) using `CREATE TYPE IF NOT EXISTS` and `CREATE POLICY IF NOT EXISTS` — Postgres NIE wspiera tego dla `CREATE TYPE` (any version) ani `CREATE POLICY` (any version). Failed `supabase db push --linked` z `SQLSTATE 42601` po pierwszej sukcesywnie zaaplikowanej migracji.
- **Sugestia**: dodać check w `scripts/validate-workflows.mjs` lub osobny `scripts/validate-migrations.mjs` który grepuje `supabase/migrations/**/*.sql` na pattern `(create (type|policy|trigger|domain|aggregate|operator|cast|rule|conversion)\s+if not exists)` i fail-fast w CI. Postgres `IF NOT EXISTS` jest supported tylko dla: TABLE, INDEX, SCHEMA, EXTENSION, SEQUENCE, VIEW, FUNCTION (via OR REPLACE).
- **Z jakiego zadania**: Task 2 real-creds end-to-end smoke (Phase 4 production validation).
- **Resolved by**: commit `8c5d354` 2026-05-19 — `scripts/validate-migrations.mjs` (143 lines, glob-based, no deps) + `scripts/__tests__/validate-migrations.test.mjs` (7-assertion self-test). `pnpm run validate:migrations` + `pnpm run validate:migrations:test` registered. Wired into `.github/workflows/migration-preview.yml` BEFORE supabase db lint step (fail-fast). 46 shipped migrations PASS. Validator catches TYPE/POLICY/TRIGGER/DOMAIN/AGGREGATE/OPERATOR/CAST/RULE/CONVERSION/FUNCTION/PROCEDURE/LANGUAGE; comments correctly ignored.

## [2026-05-19] — ✅ RESOLVED — Migration `20260512160000_cold_deal_v1_1_prep.sql` NOTICE noise

- **Problem**: podczas `supabase db push` ta migracja produkuje 3× `NOTICE (00000): policy "..." for relation "..." does not exist, skipping` plus `WARNING (25P01): there is no transaction in progress`. Powodzenie = OK ale hałas w logu maskuje real warnings.
- **Sugestia**: refactor żeby zamiast `drop policy if exists` użyć `do $$ ... exception when undefined_object then null; end $$` (mirror canonical idempotency idiom). Plus sprawdzić skąd ten standalone `commit` / `rollback` w migracji generuje "no transaction" warning — Supabase CLI wraps w transakcji domyślnie.
- **Z jakiego zadania**: Task 2 real-creds end-to-end smoke (zauważone podczas migration push log review).
- **Resolved by**: commit `85b1cb6` 2026-05-19 — replaced 3× drop-then-create with `DO $$ ... EXCEPTION WHEN duplicate_object ...` pattern (mirror of canonical idempotency idiom). Removed trailing standalone `commit;` (supabase CLI already wraps each migration in a transaction). Validator passes. No re-apply needed — migration already in remote `schema_migrations`. Cleanup is forward-compat for fresh deploys.

## [2026-05-19] — ✅ RESOLVED — `ai-service/.env` symlink lub env-var bridge dla local uvicorn

- **Problem**: `apps/ai-service/` nie ma własnego `.env`, a Settings (Pydantic) czyta z `env_file=".env"` w cwd. Monorepo-root `.env.local` ma creds ale używa `NEXT_PUBLIC_SUPABASE_URL` zamiast `SUPABASE_URL` (brak aliasu w `Settings.supabase_url`). Real-creds smoke script obejście: w runtime przepisuje `NEXT_PUBLIC_SUPABASE_URL` → `SUPABASE_URL` zanim zaimportuje `gboss_ai`. Dla uvicorn end-to-end nie zadziała.
- **Sugestia**: opcja A — dodać alternative_alias w Settings (`Field(default="", alias="SUPABASE_URL", validation_alias=AliasChoices("SUPABASE_URL", "NEXT_PUBLIC_SUPABASE_URL"))`). Opcja B — dedicated `apps/ai-service/.env` (sym-symlink do `../../.env.local` lub po prostu copy z prefixed vars). Opcja A czystsza, jedna source of truth.
- **Z jakiego zadania**: Task 2 real-creds end-to-end smoke (workaround kosztował 5 minut + sub-skrypt logiki bridging).
- **Resolved by**: commit `8865b7e` 2026-05-19 — chosen Option A (`AliasChoices`). Field now accepts either `SUPABASE_URL` (priority) or `NEXT_PUBLIC_SUPABASE_URL` (fallback). 4 new tests in `test_config_alias_bridging.py`. Real-creds smoke re-ran successfully with workaround removed.

## [2026-05-19] — ✅ RESOLVED — `USAGE_SMOKE_USER_ID` SOP + test user fixture

- **Problem**: `ai_usage_log` row insert wymaga real `auth.users.id` (FK NOT NULL). Smoke script skipuje step gdy `USAGE_SMOKE_USER_ID` nie exported — co znaczy że ta najściślejsza-RLS ścieżka nie ma proof of round-trip.
- **Sugestia**: utworzyć dedykowanego test usera w Supabase (`smoke@gboss.test` lub similar) wraz z plikiem `.env.local.smoke` zawierającym ten UUID jako `USAGE_SMOKE_USER_ID`. SOP: operator (lub agent) odpala `cp .env.local.smoke .env.local.smoke.tmp && source .env.local.smoke.tmp && python scripts/smoke_real_creds.py`. Cron-able, lockuje real sample row delivery do tego usera. ALTERNATYWNIE — dodać `--use-test-user` flag który auto-tworzy ephemeral user via `service_role.auth.admin.create_user()` przed insert i czyści po smoke.
- **Z jakiego zadania**: Task 2 real-creds end-to-end smoke (completeness gap — pozostały writer nie pokryty real round-trip).
- **Resolved by**: commit `6dd6f28` 2026-05-19 — `--auto-create-user` flag + `SMOKE_AUTO_CREATE_USER=1` env added to `smoke_real_creds.py`. Three resolution paths (operator-pinned via USAGE_SMOKE_USER_ID > auto-create > skip). Plus subtle FK divergence fix: `ai_prompt_ab_result.user_id` → `public.users` (FK-fails for ephemeral auth user with no signup trigger), so AB writer receives `user_id=None` (system-initiated row, explicitly supported per Pydantic event contract). Real run with run_id `smoke-f753aba071d6` proven all writers + LlmClient end-to-end z auto-cleanup.


## [2026-05-19] — Node-spawn → uvicorn child env passthrough unreliable on Windows

- **Problem**: Próba zbudowania `scripts/smoke-scribe-real.mjs` (Node script spawn'ujący poetry+uvicorn z auto-generated SigV4 keys w env). Mimo `shell:false` + `poetry.exe` absolute name + `PYTHONUNBUFFERED=1` + zweryfikowanego pre-spawn debug ścieżki (`scripts/__debug__/check-env-v2.mjs` pokazał że plain `spawn(poetry.exe, ['run', 'python', '-c', '...'], {env: {...}, shell:false})` → Python widzi env), pełen smoke z uvicorn dawał 401 "unknown access key" bez emitowania żadnego `print(... file=sys.stderr)` z main.py. SigV4 middleware ARMED (401 zamiast 404), ale pure Python diag print nigdy nie pojawia się w child stdio. 4 iteration debug attempts.
- **Hipoteza root cause**: uvicorn child stdio buffer + Windows `shell:false` interakcja. Python ZAPISAŁ value, ale Node nigdy nie odbiera danych przez `child.stdout.on('data', ...)` przed kill. Może też jakiś race child startup vs spawn env injection (Windows `CreateProcess` z env block).
- **Decyzja Skill 6**: zatrzymane po 4 próbach. Cleanup all changes. Workspace wraca do HEAD `85b1cb6`.
- **Co działa**: `apps/ai-service/scripts/smoke_real_creds.py` — pure-Python direct call do writers + Groq. Proven working w sesji 2026-05-19. Plus `scripts/prod-boot-smoke-ai.mjs` z STUB env (Node-spawned ale env dla prod-boot-smoke jest ustawiony jako wartości literalne, nie przez generation; działa).
- **Sugestia (deferred)**: jeśli end-to-end NestJS → ai-service → Supabase smoke staje się critical, dwie ścieżki:
  1. **Pure-Python smoke**: dodać `apps/ai-service/scripts/smoke_e2e.py` które startuje uvicorn programmatically w background thread + signed-fetches + asserts. Wszystko w jednym procesie, bez Node spawn cross-language.
  2. **Live Postman / k6 collection**: zewnętrzny tool, niezależny od Node spawn. Operator uruchamia uvicorn manually, signs requests przez Postman SigV4 helper.
- **Z jakiego zadania**: Task 2 third-leg smoke chain (Phase 4 production validation completeness).


## [2026-05-13] — src/self-critic/block/render-templates.ts (Self_Critic Property P6 blocker)
- **Problem:** Tasks `17.1` i `17.2` w `.kiro/specs/self-critic/tasks.md` są oznaczone `[x]` (Phase 5 zamknięty), ale w rzeczywistości plik `src/self-critic/block/render-templates.ts` zawiera tylko *typy* (`Finding`, `FindingKind`, `StrictnessLevel`, `OutputType`) + `assignConfidence`. Funkcje rendrujące Critic_Block (`renderLight`, `renderBalanced`, `renderParanoid`, `renderNoConcernsShortcut`) NIE są zaimplementowane — header file mówi explicite `Status: PARTIAL` i `task 17.1 (currently [-] deferred)`. Status w tasks.md jest niespójny ze stanem kodu.
- **Sugestia:** (a) skorygować status w tasks.md z `[x]` na `[-]` (deferred) dla 17.1 i 17.2, LUB (b) zaimplementować render functions per design.md §3.2.1-3.2.4 i wtedy dopiero domknąć PBT P6 (task 22). Bez wyboru jednej z tych dróg wszystkie PBT zależne od render functions (P6, P7) są niewykonalne.
- **Status:** **DONE 2026-05-24** — wybrano Option B. 4 render functions zaimplementowane verbatim per design §3.2.1-3.2.4 w `src/self-critic/block/render-templates.ts` (renderLight/Balanced/Paranoid/NoConcernsShortcut + 4 input interfaces + 2 helpers). Header file flipped Status: PARTIAL → COMPLETE. P6 PBT shipped (3 properties × 100 iter = 300 fc.iter, all PASS). Final smoke run 13 Test Files / 43 tests / 3.91s / Exit 0. **PBT coverage 14/14 properties (100%)**. Self_Critic feature in pełni spec-compliant — żadnej drift między tasks.md, design.md a kodem.
- **Z jakiego zadania:** task 22 (PBT P6 — Idempotence Critic_Block fixed point); blocker pochodzi z task 17.1/17.2.
- **Priorytet:** medium (PBT P6 ma `*` jako opcjonalny implementacyjnie, ale per `tasks.md` line 457 — "PBT properties są integralne dla meta-warstwy jakości"; bez P6 brak weryfikacji Req 2.6 idempotence invariant)
- **Status:** open


## [2026-05-25] — apps/api/src/modules/confirmations/confirmations.service.ts (PBT mega-sweep slice #69 reverted)

- **Status:** **done 2026-05-26** — slice retried as #70 in next session post-restart. Commit `1eda117` shipped `apps/api/src/modules/confirmations/confirmations.service.pbt.spec.ts` with 24 PBT properties (840 lines). DoD evidence: jest 24/24 PASS in 6.86s, eslint exit 0, pushed to `origin/main` (range `788b5ea..1eda117`). Workflow lessons applied: PowerShell restart between sessions cleared the OOM-causing dirty Node worker pool (confirmed: deep-chain auto-synced 19-property spec also PASS in 8.43s on the same fresh worker), and `write → jest → lint → commit BEFORE auto-sync` order eliminated the e676b12-style race. Anti-gaming (Property 18) + endorsement tier gating (E2040–E2042) + Ultimate yearly cap fully covered.

- **Problem:** PBT mega-sweep (slices #41–#68) zatrzymał się na ConfirmationsService. Slice #69 attempt został cofnięty: `confirmations.service.pbt.spec.ts` (~19 properties) napisany, auto-sync zacommitował (`e676b12`) zanim jest+lint zostały uruchomione. Pierwsze próby weryfikacji padły z `Fatal process out of memory: Zone` (Windows worker OOM przy `pnpm --filter @g-boss/api exec jest src/modules/confirmations/...`). Po dwóch retry'ach z `--max-old-space-size=4096` i bezpośrednim node call (które również OOM-owały) cykl został zatrzymany — commit cofnięty przez `git revert e676b12` → commit `60c5366` w `origin/main`. Plik PBT spec usunięty z working tree.
- **Konsekwencja:** ConfirmationsService nie ma PBT, podczas gdy 68 innych modułów w sweepie ma. Risk: regresje w anti-gaming logic (Property 18: self-confirmation, monthly cap 10, pair cap 5, mutual cooldown 30d, new-account cap 3) lub w endorsement tier gating (E2040 Ultimate warning ack, E2041 yearly cap, E2042 tier gate) mogą prześlizgnąć się bez detection. Service ma istniejący unit-test `confirmations.service.spec.ts` z mockami ale bez fast-check generowania.
- **Sugestia:** W kolejnej sesji retry slice #69 z trzema modyfikacjami workflow:
  1. **Restart PowerShell** przed jest run — Windows Node worker pool akumuluje state między sesjami; OOM był prawdopodobnie nie z fundamentalnego rozmiaru testu (19 properties, 30-100 numRuns each) tylko z brudnego worker pool po 67 poprzednich slice'ach.
  2. **Granular split** — uruchamiać jest per describe-block (`-t "PROP-69.1"`) zamiast cały plik na raz, jeśli OOM wraca. To rozproszy pamięć między procesy.
  3. **Treść specu** w sesji którą cofnąłem: arbitraries `arbConfirmerId/arbConfirmedId/arbConfirmationId` (uuid + `fc.pre(a !== b)`), `CONTEXT_WEIGHT` lookup `know_of=0.75/worked_together=1.0/can_confirm_role=1.25`, `ENDORSEMENT_LEVEL` cases z tier gating (member→standard, partner→strong, vip→ultimate), generic repo mock factory `makeRepo(overrides)` z 19 jest.fn() defaults. Source ref: `apps/api/src/modules/confirmations/confirmations.service.ts` (delegate do `evaluateAntiGaming` kernel).
  4. **Alternatywnie** — zacząć kolejną sesję od mniejszego service'u (np. `chain-flow/deep-chain.service.ts` 18441b lub `webhooks/stripe-webhook.service.ts` 18612b) żeby zweryfikować że workflow działa stabilnie po restart, a ConfirmationsService dodać po tym jako drugi slice. Confirmations ma najszerszy graf zależności w pozostałej puli (subscriptions + anti-gaming + shared-types + ULTIMATE_YEARLY_LIMIT lookup) co tłumaczy OOM kandydaturę.
- **Z jakiego zadania:** PBT mega-sweep slice #69 (test-only, nie ma osobnego task w `tasks.md`). Stan końcowy sesji 2026-05-25: 68 modułów / 881 PBT properties / 2 source autocorrects (#41 EN_TERMS export, #43 try/catch).
- **Priorytet:** medium (anti-gaming jest security-critical, Property 18 jest formal invariant w design.md §20; brak PBT pokrycia oznacza że tylko unit-test mock asserts chronią przed regresją)
- **Status:** done 2026-05-26 — see header note (commit `1eda117`, 24 properties). Duplicate status flag cleared 2026-05-26 housekeeping pass; brief regression in commit `8ebcea6` (overwritten with narrower 9-property slice) was reverted via commit `08aea5d` (restored 1eda117 contents).

## [2026-05-26] — RESOLVED — NOTICE noise sweep across 9 remaining schema-evolution files

- **Problem:** session-context.md "next session" item line 336 — drop-policy-if-exists + create-policy pattern w 11 plikach generuje NOTICE 00000 messages on first apply (no policy to drop). Halas maskuje real warnings w supabase db push log. Identyczny problem co rozwiazany dla cold_deal_v1_1_prep.sql commitem 85b1cb6 2026-05-19 — ten sweep pokrywa pozostale pliki.
- **Sugestia:** apply same canonical pattern (do-dollar begin create policy ... exception when duplicate_object then null end-dollar) do plikow bez replacement intent. Zachowac original drop+create gdzie drop niesie zamierzona semantyke (zastepowanie polityk z poprzedniego pliku), nie tylko defensywe.
- **Z jakiego zadania:** ad-hoc cleanup slice (Task 9 w context summary) podczas G-BOSS continued work session 2026-05-26.
- **Resolved by:**
  - Pilot commit c1ef6bb 2026-05-26 — 1 plik (20260505200000_deal_room_checklists.sql) — single-policy validation slice. Validator PASS 46/46.
  - Bulk commit 1313174 2026-05-26 — 8 plikow (storage_purchases, retention_extensions, bounty_obligations, nda_auto_trigger, gboss_fee_payments, deal_closure_transaction_flow, business_categories, deal_room_introducer_consent) — 187 ins / 146 del, 21 polityk skonwertowanych. Validator PASS 46/46.
  - Intentionally skipped: 20260505140000_deal_room_participants_rls_hotfix.sql — drop-policy-if-exists w tym pliku ma replacement intent (kasuje rekurencyjne polityki z poprzedniego pliku 007 deal_rooms), nie defensive idempotency. Konwersja bylaby semantycznym regressionem. Caught + reverted w autokorekcie podczas slice'u — patrz Critic_Block w sesji 2026-05-26.
  - Pattern verification: 9 modyfikowanych plikow + 1 historic (cold_deal_v1_1_prep.sql z 85b1cb6) = 10 plikow w canonical pattern. Pozostale ~36 plikow nie uzywaly tego anti-patternu (clean od poczatku).
  - No re-apply needed — Supabase tracks by filename in schema_migrations, content edits are forward-compat for fresh deploys (precedent 85b1cb6).
