---
inclusion: always
description: "Self_Critic — meta-warstwa jakości; format Critic_Block, strictness levels, integracja z ai-effort/agent-patterns/senior-dev"
---

# Self Critic — Meta-warstwa jakości

## Cel

Self_Critic to **always-on meta-warstwa jakości** Kiro Power Agent. Przed
zwróceniem każdej **nietrywialnej** odpowiedzi agent uruchamia samokrytykę:
sense check, correctness review, identyfikacja gaps/edge cases/ryzyk,
ocena Confidence_Score 1-5. Kontrakt zachowania zaszyty w tym pliku +
skill `self-critic` — implementacja istnieje w warstwie LLM reasoning,
egzekwowana hookami `self-critic-pre-response` i `self-critic-high-risk-gate`.

Cel: sprowadzić *widoczne* dla usera "drugie spojrzenie senior dev L7" na
poziom **defaultu**, nie luksusu zarezerwowanego dla wybranych odpowiedzi.

## Kontrakt

Pełna specyfikacja: `design.md` §3.1-3.3 (3 strictness levels: light /
balanced / paranoid), §2.2 (9-step pipeline per turn), §3.6 (5 cross-domain
checklists per Output_Type).

Skrót:

1. **Triviality_Detector** (§3.1) — deterministyczna kaskada (a≤60 słów,
   b brak code block, c brak modyfikacji plików, d ≤1 KROK_LOGICZNY).
   Trivial → skip + HTML comment `<!-- self-critic: skipped (trivial response) -->`.
2. **Strictness_Resolver** (§3.3) — kaskada precedencji:
   High_Risk → user override tag → config.defaultStrictness → embedded
   default `balanced`. Floor: config `paranoid` blokuje weakening tags.
3. **Output_Type_Classifier** (§3.5) — multi-classification jako
   `Set<code | spec | business_doc | plan | reasoning>`. Mixed = ≥2 typy →
   wszystkie checklisty stosowane wewnętrznie, top-N findings prezentowane.
4. **High_Risk_Detector** (§3.4) — pattern match na pliki + content +
   shell commands → wymusza `paranoid` niezależnie od override tagów.
5. **Critic_Block_Generator** (§3.2) — render templatki per level, kondensacja
   findings (§3.2.5), token budget per level (200/400/700).
6. **Critic_History_Store** (§3.8) — append-only JSONL z fingerprintami;
   Continuous_Learning_Pipeline proponuje (NIE auto-pisze) wpisy do
   `lessons.md` przy ≥3 wystąpieniach tego samego patternu w 7d.

Format Critic_Block: zob. `self-critic` SKILL.md → sekcje per level. Każdy
Critic_Block kończy się polem **Confidence: N/5** (cap 4 bez runtime
evidence, 5 wymaga eksplicytnego logu testów/buildu — Req 7.4).

## Embedded defaults

Używane jako fallback gdy `.kiro/settings/self-critic.json` nie istnieje
lub jest invalid JSON (Req 12.3, 12.4). Wartości muszą być binary-equal
z design.md §4.2 — single source of truth.

```yaml
defaultStrictness: balanced
outputTypesEnabled: [code, spec, business_doc, plan, reasoning, mixed]
additionalHighRiskPaths: []
disabledTags: []
lessonsAutoPropose: true
tokenLooksLikeAction: false
additionalArchivePaths: []
defaultLanguageConvention: ts
archiveSizeMonitoring:
  enabled: true
  warnThresholdMb: 50
  errorThresholdMb: 200
```

Parser robustness: invalid JSON → embedded defaults + HTML comment
`<!-- self-critic: config invalid JSON, using embedded defaults -->`.
NIE używa się partially-parsed config.

## High_Risk_Context — patterns

Pattern matching jest **źródłem prawdy** (Req 8.2). Self_Critic NIE ma
uprawnień do oceny "ta konkretna zmiana jest niskiego ryzyka, więc pominę
paranoid". Lista jest mergowana z `additionalHighRiskPaths` z config
(Req 12.2). Pełna definicja: design.md §3.4.

### Path globs (DEFAULT_HIGH_RISK_GLOBS — 27 patternów)

**Production / deployment:**
- `.github/workflows/**`, `.github/**/*.yml`
- `**/Dockerfile*`, `**/docker-compose*.yml`, `**/docker-compose*.yaml`
- `**/k8s/**`, `**/kubernetes/**`, `**/helm/**`
- `**/terraform/**`, `**/*.tf`, `**/*.tfvars`, `**/pulumi/**`

**Database migrations & schema:**
- `**/migrations/**`, `**/migrate/**`
- `**/prisma/schema.prisma`, `**/db/schema.sql`
- `**/alembic/versions/**`

**Secrets / env / credentials:**
- `**/.env`, `**/.env.local`, `**/.env.production`, `**/.env.staging`
- `**/credentials.json`, `**/secrets/**`

**Auth / RBAC / security-critical:**
- `**/auth/**`, `**/rbac/**`, `**/permissions/**`, `**/security/**`
- `**/middleware/auth*`

**Kiro infrastructure:**
- `.kiro/settings/mcp.json`, `.kiro/hooks/**`

**Supply-chain (manifest changes):**
- `**/package.json`, `**/pnpm-lock.yaml`, `**/yarn.lock`
- `**/Cargo.toml`, `**/Cargo.lock`
- `**/go.mod`, `**/go.sum`
- `**/requirements*.txt`, `**/pyproject.toml`, `**/poetry.lock`

### Content patterns (regex — apply to diff added_text)

- Destructive SQL: `(?i)\b(DROP|TRUNCATE|DELETE\s+FROM)\b\s+\w+`
- Privilege escalation: `(?i)\bgrant\s+(all|admin)\b`
- Destructive shell: `(?i)\brm\s+-rf\b`, `(?i)\bsudo\b`
- Secret-looking literals: `(?i)private[_-]?key|secret[_-]?key|api[_-]?key\s*[:=]`
- Hard-coded tokens: `(?i)\btoken\s*[:=]\s*['\"][a-z0-9]{20,}['\"]`

### System path detection (shell write target)

`/etc/`, `/usr/`, `/var/`, `/sbin/`, `C:\Windows\`, `C:\Program Files\`

**Reguła:** dotknięcie któregokolwiek z powyższych (ścieżka, content, shell
target) → High_Risk_Context = true → Strictness wymuszony na `paranoid`,
override tagi `#no-critic` / `#critic-light` / `#critic-balanced`
**ignorowane** (Req 1.5, 6.7, 8.2, P3).

## Override tags

Wszystkie tagi parsowane case-insensitive, word-boundary, jako osobny
token w wiadomości usera. Tagi w `config.disabledTags` są silently
ignored (Req 12.2).

| Tag | Efekt |
|---|---|
| `#critic-light` | Wymuś light (najmniej szczegółowy Critic_Block) |
| `#critic-balanced` | Wymuś balanced (default) |
| `#critic-paranoid` | Wymuś paranoid (max szczegółowość + counter-arguments + risks) |
| `#no-critic` | Pomiń Critic_Block dla TEJ odpowiedzi (poza High_Risk_Context) |
| `#critic-explain` | Krótkie meta-wyjaśnienie *dlaczego* Critic_Block ma taką a nie inną treść — przezroczystość rozumowania krytyka |

**Konflikt wielu tagów:** wybierany najwyższy poziom
(`paranoid` > `balanced` > `light`); nota w Critic_Block wyjaśnia wybór
(Req 3.7).

**High_Risk override:** `#no-critic` zignorowany przy High_Risk_Context →
Critic_Block w paranoid + linia `Override #no-critic odrzucony — wysokie
ryzyko (...)` (Req 6.7).

**Config floor:** `defaultStrictness=paranoid` blokuje weakening tags
(`#critic-light`, `#critic-balanced` ignorowane z notką)
(Req 12.5).

## Spięcie z resztą ekosystemu

### Co Self_Critic dodaje (ortogonalnie)

- **Sense check + Correctness review** PRZED zwrotem odpowiedzi do usera
  dla każdego Output_Type (kod / spec / business_doc / plan / reasoning).
- **Confidence_Score 1-5** widoczny dla usera w każdym Critic_Block.
- **Counter-arguments** w paranoid — głos senior dev L7 wyłapujący błędy.
- **Continuous_Learning_Pipeline** — propose lessons learned przy ≥3
  powtórzeniach patternu w 7d (NIE auto-write).

### Co Self_Critic NIE robi (delega do innych)

- **DoD evidence collection** (build/tests/lint logs po zmianach kodu) →
  `senior-dev.md` Skill 3 + hook `senior-dev-dod-gate.kiro.hook`.
  Self_Critic w `code` cytuje pointer: "DoD pointer: zob. senior-dev.md
  Skill 3" (Req 6.1).
- **Runtime verification** (uruchomienie testów, build) →
  `verification-loop` skill + hook `senior-dev-dod-reminder.kiro.hook`.
  Self_Critic dodaje notę: "verification-loop owns runtime checks;
  Self-Critic checks structural correctness pre-run" (Req 6.2).
- **Security audit od zera** → `security-review` skill jako sub-tool.
  Self_Critic aktywuje i cytuje wynik (Req 6.4, 6.5).
- **TDD red-green sequence enforcement** → hook `tdd-guard.json`.
  Self_Critic w `code` checkliscie sprawdza obecność testu, ale nie
  wymusza red-green sekwencji.
- **Pattern extraction & lessons.md persistence** → `continuous-learning.md`.
  Self_Critic tylko *proponuje* wpisy via Propose_And_Ask (Req 11.5).

### Pliki ekosystemu używane przez Self_Critic

| Plik | Rola | Reqs |
|---|---|---|
| `.kiro/settings/self-critic.json` | Per-projekt config (overrides) | Req 12 |
| `.kiro/knowledge/critic-history.jsonl` | Append-only history store (fingerprints) | Req 14 |
| `.kiro/knowledge/critic-history-archive-*.jsonl(.gz/.zst)` | Rotated archives (≥30d) | Req 14.6 |
| `.kiro/knowledge/repo-language-stats.json` | Language detection cascade det.2 | Req 14.3 det.2 |
| `.kiro/knowledge/lessons.md` | Propose entries (read + propose, no auto-write) | Req 9, 11.5 |
| `.kiro/skills/self-critic/SKILL.md` | Progressive checklists per Output_Type | Req 4 |

### Powiązane steering

- `ai-effort.md` — MAX reasoning depth. Self_Critic dodaje **widoczny
  output** tej głębokości (sense check, counter-arguments, risk analysis).
- `agent-patterns.md` — RIPER, verification loop, fail-fast. Self_Critic
  używa fail-fast w Triviality parse error (parse error → `non_trivial`
  per Req 13.6).
- `senior-dev.md` — 11 żelaznych skilli. Self_Critic linkuje do Skill 3
  (DoD evidence) i Skill 4 (surgical scope) — **nie duplikuje**, cytuje.
- `continuous-learning.md` — pipeline lessons. Self_Critic zasila przez
  Critic_History_Store + Continuous_Learning_Pipeline.
- `rules-common.md` — Holistic_Integration_Protocol. Self_Critic wymaga
  aktualizacji 3 plików ekosystemu (skill-activation-map, index,
  lessons POC) — Property P8.
- `coding-standards.md` — naming, formatting, immutability. Self_Critic
  używa w `code` checkliscie (sekcja §3.6.1 design.md).
- `security.md` + `security-advanced.md` — używane przy aktywacji
  `security-review` skill jako sub-tool dla auth/RBAC/secret changes.
- `tdd.md` (gdy istnieje) lub `testing.md` — referenced przez `code`
  checklist dla obecności testów.

## Hooki egzekwujące

Hooki są **maksymalnie blisko blokady** jaką da się osiągnąć w obecnym
runtime Kiro (steering = kontrakt, hooki = egzekucja). Pełna specyfikacja:
design.md §6.

### `.kiro/hooks/self-critic-pre-response.kiro.hook`

- **Event:** `agentStop`
- **Action:** `askAgent` (nudge — przypomnienie o Critic_Block)
- **Cel:** weryfikacja Triviality_Detector → ewentualne wygenerowanie
  Critic_Block PRZED zwróceniem odpowiedzi do usera.
- **Coordination:** komplementarny z `senior-dev-dod-reminder.kiro.hook`
  (DoD nudge na write); Self_Critic skupia się na *jakości treści*,
  senior-dev na *evidence weryfikacji*.

### `.kiro/hooks/self-critic-high-risk-gate.kiro.hook`

- **Event:** `preToolUse`
- **Tool types:** `write,shell`
- **Action:** `askAgent` (force paranoid dla High_Risk_Context)
- **Cel:** PRZED wykonaniem write/shell na ścieżce/content matching
  `High_Risk_Context` (sekcja wyżej) — wymuszenie strictness=paranoid
  i zablokowanie override tagów weakening.
- **Coordination:** komplementarny z `senior-dev-dod-gate.kiro.hook`
  (DoD gate na preTaskExecution) i `security-prewrite-check.json`
  (secret detection na write). Trzy hooki działają w różnych warstwach
  cyklu życia, NIE duplikują logiki.

### Niedyplikacja z innymi hookami ekosystemu

- `senior-dev-dod-gate.kiro.hook` — DoD evidence (build/test/lint) gate
  na preTaskExecution. Self_Critic w `code` cytuje pointer, nie powtarza.
- `senior-dev-dod-reminder.kiro.hook` — DoD nudge na postToolUse write.
  Self_Critic koegzystuje (różne event types).
- `tdd-guard.json` — TDD enforcement na edycji src. Self_Critic
  sprawdza *obecność* testu, nie wymusza sekwencji red-green.
- `security-prewrite-check.json` — hardcoded secrets detection.
  Self_Critic używa overlapping content patterns w High_Risk_Detector,
  ale to dwie warstwy obrony (defense in depth).
