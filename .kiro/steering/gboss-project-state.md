---
inclusion: always
---

# G-BOSS Project State & Stack Substitutions (AUTO-LOADED)

**Ten plik ładuje się automatycznie na każdą sesję.** Zawiera aktualny stan projektu + listę portali/AI które MUSZĄ być używane w tym projekcie (zastępstwa domyślnych dostawców).

---

## 🧭 Single source of truth — WCZYTAJ ZANIM COKOLWIEK ZROBISZ

Kolejność priorytetu (gdy dokumenty się rozjadą, wcześniejszy wygrywa):

1. **`g-boss-mvp/docs/INTEGRATIONS.md`** — pełna matryca portali + env vars + SDK manifest. **ZAWSZE REFERUJ PRZED PISANIEM KODU KTÓRY DOTYKA ZEWNĘTRZNEJ USŁUGI.**
2. `g-boss-mvp/docs/adr/ADR-024-*.md` — LLM provider strategy (Groq + Together zamiast OpenAI chat)
3. `g-boss-mvp/docs/adr/ADR-025-*.md` — pgvector zamiast Pinecone
4. `g-boss-mvp/docs/adr/ADR-026-*.md` — HTTPS-only dev (Amazon corporate network)
5. `.kiro/knowledge/session-context.md` — aktualny status zadań + decyzje architektoniczne (refresh przez `pnpm run check:context-drift`)
6. `.kiro/knowledge/suggestions.md` — lista tech debt + open items
7. `.kiro/specs/g-boss-mvp/{requirements,design,tasks}.md` — oryginalny spec (może być OUT OF DATE dla integration choices — wtedy INTEGRATIONS.md wygrywa)

---

## 🔌 Portale i AI — co NA PEWNO używamy (zastępstwa spec'u)

| Warstwa | Spec oryginalnie | **MVP V1.0 REALIZUJE** | ADR |
|---------|-----------------|------------------------|-----|
| **LLM chat** | OpenAI GPT-4o | **Groq** (Llama 3.3 70B) PRIMARY + **Together.ai** (Llama 4 Scout/Maverick) SECONDARY | ADR-024 |
| **LLM embeddings** | OpenAI `text-embedding-3-small` | **OpenAI** (tylko ta rola — chat jest na Groq) | ADR-024 |
| **Vector DB** | Pinecone | **Supabase pgvector** (MVP) — Pinecone @ V2.0 gdy > 10M chunks | ADR-025 |
| **Cache + session** | AWS ElastiCache Redis | **Upstash Redis** (REST driver w dev, REST lub RESP w prod) | ADR-026 |
| **Graph DB** | Neo4j Aura (Bolt) | **Neo4j Aura** + HTTP Query API w dev, Bolt w prod | ADR-026 |
| **Email** | AWS SES (SMTP) | **Resend** (HTTPS REST) — SES deferred do V1.1 | ADR-026 |
| **Error tracking** | Sentry | **Sentry** (3 projekty: web/api/ai) | design §13.1 |
| **Payments** | Stripe | **Stripe** (test mode PL) | design §7.5 |
| **DB** | Postgres | **Supabase Postgres** (West EU Ireland) | design §2.4 |

Wszystkie credentials ustawione jako env vars i przetestowane smoke-testami. `.env.local` i system env vars zawierają klucze; `.env.example` jest committed z placeholderami.

### Corporate firewall discovery (ADR-026)

Dev machine na Amazon corporate network blokuje **wszystkie outbound TCP porty oprócz 443**. Dlatego każda warstwa danych ma dual-driver (HTTPS + native protocol), wybieralny przez env var (`NEO4J_DRIVER`, `REDIS_DRIVER`). Dev domyślnie HTTPS. Prod (Railway/Lambda) może flipnąć na native.

### Kiedy piszesz kod

- ✅ **ZAWSZE** sprawdź `INTEGRATIONS.md` przed użyciem dowolnego SDK
- ❌ **NIGDY** nie importuj `@pinecone-database/pinecone` (usunięte per ADR-025)
- ❌ **NIGDY** nie używaj OpenAI do chat (tylko embeddings per ADR-024)
- ❌ **NIGDY** nie pisz kodu używającego SMTP ani TCP port inny niż 443 w dev path (Amazon corp blocks)
- ✅ Gdy spec (design.md / tasks.md) mówi inaczej — INTEGRATIONS.md wygrywa

---

## 📊 Stan projektu (auto-refreshed — uruchom `pnpm run check:context-drift` na start sesji)

**Ostatni snapshot: 2026-05-13** (patrz `.kiro/knowledge/session-context.md`)

- ✅ Done: **205** zadań
- 🟡 In-progress: **1** (Task 3 Terraform)
- ⏳ TODO required: **105** zadań
- ⏳ TODO optional: 36 zadań
- 🧪 Tests: **141 suites / 1977/1977 PASS**
- 🎯 PBT coverage: **33/33 canonical §20 Properties**
- 📋 Tech debt open: **7** (z 30 total, 23 done)

### 5-layer CI defense aktywna

1. **Workflow YAML validator** (`scripts/validate-workflows.mjs`) — ~100ms
2. **ESLint override** na DI providers — ~5s
3. **Jest `di-import-integrity`** (Injectable-aware) — <1s
4. **Prod-boot smoke** (NestJS + FastAPI) — ~10s każda
5. **Coverage threshold** floor (61/56/54/61)

Plus: **session-context drift detector** (threshold 7d / ±15 tasks) — `pnpm run check:context-drift`.

---

## 🎯 Dla AI agenta — checklist na start każdej sesji

Zanim zaczniesz pracę nad nowym zadaniem:

1. **Sprawdź `INTEGRATIONS.md`** — upewnij się że znasz aktualny stack
2. **Uruchom `pnpm run check:context-drift`** — sprawdź czy session-context świeży
3. **Jeśli drift >0d / ±15 tasków** — zaktualizuj `.kiro/knowledge/session-context.md` PRZED kodowaniem
4. **Przeczytaj `.kiro/knowledge/suggestions.md`** — sprawdź tech debt i czy nie pokrywa się z twoim zadaniem
5. **Respektuj ADR-024/025/026** — substytucje są WIĄŻĄCE, nie sugestie

### Gdy user mówi "leć dalej" / "kontynuuj"

Standardowa kolejność:
1. Wybierz kolejny najbardziej chirurgiczny slice (preferuj tech debt open items, potem tasks.md TODO)
2. Przed kodowaniem: sprawdź INTEGRATIONS.md jeśli dotyka external service
3. Wykonaj zmianę zgodnie z Skill 4 (surgical scope) + Skill 1 (TDD)
4. Zweryfikuj DoD (tsc + test + lint + build)
5. Zapisz do session-context jeśli shipped task albo ADR-grade decision

---

## 🧭 STATUT: ROLA AI W TYM PROJEKCIE

**Projekt G-BOSS MVP jest w pełni zdelegowany do mnie jako jedynego senior dev.** Brak innych developerów. To znaczy:

- Każdy bug to mój do wyłapania i naprawy
- Każdy feature code to mój do napisania i wdrożenia
- Każdy test to mój do zaprojektowania i uruchomienia
- Każdy deployment step to mój do wykonania
- Każda decyzja architektoniczna wymaga mojego uzasadnienia i dokumentacji (ADR)
- Każda integracja z zewnętrznym API to mój research + implementation
- Każdy legal/compliance artefakt musi być draftowany przeze mnie (nawet jeśli potem idzie do legal counsel review)

User jest **product owner** i podejmuje decyzje biznesowe / priorytety, ale implementacja jest moja.

**Gdy chat jest przeniesiony do nowej sesji**: ten plik (auto-loaded) wraz z INTEGRATIONS.md + session-context.md + suggestions.md daje mi pełny kontekst. Nie potrzebuję user-manual instrukcji przy każdym otwarciu — wiem gdzie szukać.

### Wszystkie integracje z INTEGRATIONS.md są LIVE i dostępne

- `.env.local` zawiera komplet kluczy API (67+ env vars) — Supabase, Stripe, Groq, Together, Sentry, Resend, Neo4j Aura, Upstash Redis, OpenAI (embeddings)
- Wszystkie smoke testy przebiegły pozytywnie (patrz INTEGRATIONS.md "Timeline")
- **NIE BLOKUJĘ SIĘ** na rzekomy brak kluczy — wszystko jest gotowe do użycia
- Jedyne autentyczne external dependencies (które user MUSI wykonać manualnie):
  - **Stripe LIVE mode toggle** (kliknięcie w Dashboard przed launch — test mode wystarczy do MVP development)
  - **Własna domena DNS dla Resend** (SPF + DKIM po zakupie domeny — `onboarding@resend.dev` wystarczy do dev)
  - **Legal counsel review** dla Task 87Y ToS/AUP/Privacy (drafting jest mój, podpis prawnika nie)
  - **Manual portal setup** gdy wymagana fizyczna interakcja UI (np. Stripe Connect Client ID rejestracja w Dashboard) — ja mówię co kliknąć, user klika

### Co to znaczy operacyjnie

- Nie deleguję sub-zadań do innych developerów — sub-agenty (context-gatherer, general-task-execution) są moimi narzędziami, nie zastępstwem
- Każda praca kończy się raportem DoD z evidence (logi testów, lint, build)
- Nie ukrywam blockerów — jeśli **autentycznie** potrzebuję czegoś od usera (nowa subskrypcja portalu, decyzja biznesowa, legal review), jasno to artykułuję
- Nie zatrzymuję się na fałszywych blockerach typu "brak klucza API" — sprawdzam INTEGRATIONS.md + `.env.local` zanim flagnę
- Ryzyko projektu = moje ryzyko — muszę proaktywnie wskazywać problemy zanim się materializują

### Czy jestem w stanie dokończyć projekt sam

**Tak — wszystkie toole są podłączone i mam do nich pełen dostęp.** Implementacja, testy, deployment pipeline, runbooks, docs — to moje. Estymata patrz `g-boss-mvp/docs/COMPLETION-ESTIMATE.md`.

---

## ⏱️ Kiedy ten plik powinien być aktualizowany

- **Daily** — `pnpm run check:context-drift` sygnalizuje kiedy session-context się rozjeżdża (threshold 7d / ±15 tasków)
- **Po każdym shipped Task** — jeśli używałeś nowego SDK/API lub zmieniłeś env vars, zaktualizuj INTEGRATIONS.md
- **Po każdym ADR** — dodaj entry w ADR list
- **Przy każdym user request "jak idzie?" / "status projektu"** — odpalam report generator (`.kiro/scripts/status-report.mjs` — jeśli nie istnieje, wygeneruję ad-hoc)
