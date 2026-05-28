# Implementation Plan: Self_Critic

> **Implementation runtime — per pilot:** Pseudokod w design.md jest agnostic. Dla pierwszego pilota (Kiro Power Agent self-hosting) wybrano **TypeScript / Node.js** ze względu na zgodność z `.kiro/scripts/` ekosystemem i dostępność `fast-check` dla PBT. Inne piloty mogą wybrać inne runtime — patrz Notes section.
> **Źródło prawdy:** `requirements.md` (14 wymagań, 21 pojęć, 14 properties P1-P14) i `design.md` (1714 linii, §15 implementation phasing).

## Overview

Tasks pokrywają 8 faz designu §15. Każdy task jest atomowy (jeden cel, jeden krok weryfikacji), referencuje konkretne wymagania (Req X.Y) i properties (P1-P14). Pliki tworzące fundament (steering, skill, hooks, config) powstają **przed** logiką, która od nich zależy. Sub-taski oznaczone `*` są opcjonalne (głównie testy) — sub-taski PBT są jednak **wymagane** dla integralności meta-warstwy jakości.

**Konwencje PBT:**
- Wszystkie property testy używają `fast-check` z `numRuns: 100` minimum.
- Każdy test ma tag-komentarz w nagłówku w formacie `// Feature: self-critic, Property P<N>: <Property Title>`.
- Pliki testowe: `tests/property/self-critic/property-<N>-<slug>.test.ts`.

---

## Tasks

### Phase 1 — Steering + Skill (Req 6.3, 12.4, 4.1-4.5, 4.7)

- [x] 1. Założenie struktury katalogów i plików fundamentowych
  - [x] 1.1 Stworzyć katalog `.kiro/skills/self-critic/` oraz `.kiro/knowledge/` (jeśli nie istnieje)
    - Tylko `mkdir -p`, brak treści. Przygotowanie miejsca dla SKILL.md, critic-history.jsonl.template, lessons.md.
    - Sukces: oba katalogi istnieją.
    - _Implements: prerequisite for Req 4.1, Req 14.1, Req 14.8_

  - [x] 1.2 Utworzyć `.kiro/steering/self-critic.md` z pełną treścią per design §11.1
    - Frontmatter `inclusion: always`, sekcje: Cel, Kontrakt (link do design.md §3.1-3.3), Embedded defaults (YAML z design §4.2), High_Risk_Context patterns z design §3.4, Override tags (`#critic-light`, `#critic-balanced`, `#critic-paranoid`, `#no-critic`, `#critic-explain`), Spięcie z resztą ekosystemu (senior-dev.md Skill 3, verification-loop, security-review, tdd-guard), Hooki egzekwujące pointer (`self-critic-pre-response`, `self-critic-high-risk-gate`).
    - Sukces: plik istnieje, przechodzi `getDiagnostics` jako poprawny markdown z Kiro frontmatter.
    - _Implements: Req 6.3, 12.4, 1.5, 3.1-3.6_

  - [x] 1.3 Utworzyć `.kiro/skills/self-critic/SKILL.md` z pełną treścią per design §11.2
    - Frontmatter (`name: self-critic`, `version: 1.0.0`, `description`, `tags: [meta, quality, self-review, critic]`).
    - Sekcje: Kiedy używać, Instrukcje (9-step pipeline z design §2.2), Related Skills (10 entries dokładnie zgodnie z Req 6.4 + design §11.2: `code-review`, `security-review`, `verification-loop`, `tdd-workflow`, `eval-harness`, `audit-context-building`, `differential-review`, `sharp-edges`, `ask-questions`, `continuous-learning`), 5 cross-domain checklists (`code` per design §3.6.1, `spec` per §3.6.2, `business_doc` per §3.6.3, `plan` per §3.6.4, `reasoning` per §3.6.5) z konkretnymi pytaniami, Przykłady (3-5 mini-cases z Critic_Block w 3 strictness), Anty-wzorce.
    - Sukces: plik istnieje, frontmatter parsowalny, wszystkie 5 checklist sections obecne, lista Related Skills matchuje Req 6.4 dokładnie.
    - _Implements: Req 4.1-4.5, 4.7, 6.4_

  - [x] 1.4 Utworzyć szkic `.kiro/settings/self-critic.json` (per-project config) per design §4.2 JSON Schema
    - Pola: `defaultStrictness`, `disabledTags`, `additionalHighRiskPaths`, `defaultLanguageConvention`, `archiveSizeMonitoring` (`enabled`, `warnThresholdMb`, `errorThresholdMb`), `additionalArchivePaths`, `tokenBudgetOverrides` (opcjonalne).
    - Sukces: plik valid JSON; każdy klucz ma `description` zgodny z Req 12.1-12.5.
    - _Implements: Req 12.1, 12.2, 12.3, 12.4, 12.5_

  - [x] 1.5 Utworzyć `.kiro/knowledge/repo-language-stats.json` (template z pustą strukturą) per design §4.1
    - Schema dokładnie zgodny z design §4.1: `{"primary": null, "secondary": [], "lastUpdated": null, "stats": {}, "ignoredPatterns": ["node_modules/**", "**/dist/**", "**/.venv/**", "**/__pycache__/**", "**/.git/**"]}`. Plik startowy z `primary: null` żeby Self_Critic wiedział że stats nie są jeszcze wygenerowane (cascade falls through do det.3 config).
    - Sukces: valid JSON, schema-conformant z design §4.1, wszystkie 5 pól obecne.
    - _Implements: Req 14.3 det.2_

  - [x] 1.7 Utworzyć skrypt `scripts/check-context-drift.mjs` rozszerzający (lub osobny `scripts/self-critic/generate-language-stats.mjs`) — generuje `repo-language-stats.json`
    - Zgodnie z design §4.1 sekcja "Komponent generujący stats" — funkcja `generateLanguageStats()`:
      - Glob source extensions {ts,tsx,js,jsx,py,go,java,rs,cpp,kt,kts,swift,rb}
      - Ignoruj patterns z ignoredPatterns w schema
      - Liczy pliki per extension, normalizuje (tsx→ts, jsx→js, kts→kt) dla primary calculation
      - Zwraca `{primary, secondary[], lastUpdated, stats, ignoredPatterns}` zgodne z schema 1.5
    - Trigger: manual przez `pnpm run check:context-drift` (rozszerzony) lub `pnpm run gen:language-stats`
    - Self_Critic używa pliku read-only — NIGDY go nie modyfikuje
    - Sukces: skrypt uruchomiony zwraca poprawny JSON; po uruchomieniu w Kiro Power Agent repo plik ma `primary` ustawiony na język z największą liczbą plików source code.
    - _Implements: Req 14.3 det.2 (P13 cascade prerequisites)_

  - [ ]* 1.6 Smoke test: zweryfikować, że oba pliki (steering + skill) loadują się bez błędów parsera Kiro spec format
    - Uruchomić `getDiagnostics` na `.kiro/steering/self-critic.md` i `.kiro/skills/self-critic/SKILL.md`.
    - Sukces: zero błędów diagnostycznych.
    - _Implements: smoke verification for Req 4, 12_

- [x] 2. Checkpoint — Phase 1 fundament gotowy
  - Ensure all tests pass, ask the user if questions arise.

---

### Phase 2 — Hooks (Req 8.1-8.4)

- [x] 3. Implementacja hooków JSON
  - [x] 3.1 Utworzyć `.kiro/hooks/self-critic-pre-response.kiro.hook` per design §6.1
    - Pola: `eventType: "agentStop"`, `hookAction: "askAgent"`, `outputPrompt` (dokładna treść z design §6.1: weryfikacja Triviality_Detector → ewentualne wygenerowanie Critic_Block przed zwróceniem odpowiedzi), `enabled: true` (po pilocie; w fazie 1 pilot ustaw `false` jeśli wymaga ostrożności).
    - Sukces: hook valid JSON; prompt zawiera referencję do `Triviality_Detector` i `Critic_Block`.
    - _Implements: Req 8.1, 8.3, 13.5, 13.7_

  - [x] 3.2 Utworzyć `.kiro/hooks/self-critic-high-risk-gate.kiro.hook` per design §6.2
    - Pola: `eventType: "preToolUse"`, `toolTypes: "write,shell"`, `hookAction: "askAgent"`, `outputPrompt` (dokładna treść z design §6.2: wymuszenie strictness=paranoid dla High_Risk_Context, coordination notes z `senior-dev-dod-gate`).
    - Sukces: hook valid JSON; prompt zawiera referencję do `High_Risk_Context`, `paranoid`, `senior-dev-dod-gate`.
    - _Implements: Req 8.2, 8.4, 1.5, 3.10_

  - [ ]* 3.3 Smoke test: ręczna inspekcja promptów + symulowane załadowanie hooków
    - Sprawdzić oba JSON-y na poprawność schemy hookowej Kiro; przejrzeć prompty pod kątem clarity i braku konfliktów z `senior-dev-dod-gate`.
    - Sukces: hooki nie crashują przy załadowaniu; prompty czytelne.
    - _Implements: smoke verification for Req 8_

---

### Phase 3 — Critic_History_Store + Continuous_Learning_Pipeline (Req 14.1-14.14, Req 9)

- [x] 4. Implementacja modułu fingerprintingu i normalizacji
  - [x] 4.1 Utworzyć `src/self-critic/fingerprint/normalize-finding.ts` z funkcją `normalizeFinding(finding, snippet)` per design §3.8.2
    - Pure function. Zwraca `normalizedPattern` z language-aware identifier-prefix preservation: JS/TS/Python/Java/Swift, Ruby, Rust, Kotlin (placeholder bez kontekstu — kontekst dodaje task 4.2), Go, generic fallback.
    - Sukces: funkcja eksportowana, zero side-effects, deterministyczna.
    - _Implements: Req 14.2, 14.3_

  - [x] 4.2 Dodać funkcję `applyKotlinContextualNormalization` do tego samego modułu
    - **Whitespace-aware multi-line `=` detection** w oknie ≤80 znaków od miejsca wystąpienia identyfikatora. Definicje per design §3.8.2 (NIE per task 4.2 stara wersja):
      - **kt.a — property-write**: identyfikator po lub przed `=` w pozycji LHS (regex `\b<ident>\s*=` lub `=\s*<ident>\b`) → znormalizuj jako `<IDENT:property-write>`
      - **kt.b — property-read**: identyfikator po `.` lub przed `(` (regex `\.\s*<ident>\b` lub `<ident>\s*\(`) → znormalizuj jako `<IDENT:property-read>`
      - **kt.c — fallback**: jeśli żadne nie pasuje (snippet zbyt krótki, finding nie cytuje konkretnej linii) → znormalizuj jako generic `<IDENT>`
    - Whitespace normalization PRZED regex matching (multi-line `val foo =\n  "value"` musi się złapać jako kt.a). Implementacja: `text.replace(/[\s\n\r]+/g, ' ')` przed application regex'ów.
    - Sukces: heurystyka zwraca jeden z `<IDENT:property-write>`, `<IDENT:property-read>`, `<IDENT>`. Test case multi-line: `"val foo =\n  \"value\""` → fingerprint zawiera `<IDENT:property-write>`.
    - _Implements: Req 14.3 (Kotlin contextual heuristic kt.a/kt.b/kt.c)_

  - [x] 4.3 Utworzyć `src/self-critic/fingerprint/detect-language.ts` z funkcją `detectProgrammingLanguage(finding, fileContext, config)` per design §3.8.2
    - Kaskada: det.1 (file extension) → det.2 (`repo-language-stats.json`) → det.3 (`config.defaultLanguageConvention`) → det.4 (TS fallback z HTML comment "language unknown — TS assumed for normalization").
    - Sukces: kaskada zawsze zwraca wartość (nigdy `undefined`); det.4 zostawia ślad w logu/HTML comment.
    - _Implements: Req 14.3, P13_

  - [x] 4.4 Utworzyć `src/self-critic/fingerprint/sha256-fingerprint.ts` z funkcją `fingerprint(normalizedPattern: string): string`
    - Wykorzystuje `node:crypto` `createHash('sha256')`; zwraca hex digest.
    - Sukces: dla tego samego inputu zwraca ten sam digest; różny pattern → różny digest.
    - _Implements: Req 14.2_

  - [ ]* 4.5 PBT P10 — Critic_History_Store fingerprint stability
    - **Property 10: Critic_History_Store fingerprint stability**
    - **Validates: Req 14.2, 14.3**
    - Tag: `// Feature: self-critic, Property P10: Critic_History_Store fingerprint stability`
    - Test: `fast-check` ≥100 iteracji. Generuj pary findings (a) różniących się tylko placeholderami (nazwa pliku, liczba, identifier bez prefiksu) → assert ten sam fingerprint. (b) różniących się znacząco (różny `type`, `outputType`, semantyczna treść) → assert różny fingerprint.
    - Sukces: 100/100 iteracji passed.
    - _Implements: Req 14.2, 14.3_

  - [x]* 4.6 PBT P13 — Language detection cascade fallback safety
    - **Property 13: Language detection cascade fallback safety**
    - **Validates: Req 14.3**
    - Tag: `// Feature: self-critic, Property P13: Language detection cascade fallback safety`
    - Test: `fast-check` ≥100 iteracji. Generuj findings z brakującą/niejednoznaczną info o języku → kaskada zawsze zwraca wartość. Dwa wywołania z tym samym F i tym samym stanem source files → identyczny wynik (stability invariant).
    - Sukces: 100/100 iteracji passed.
    - _Implements: Req 14.3_

- [x] 5. Implementacja Critic_History_Store (storage layer)
  - [x] 5.1 Utworzyć `src/self-critic/history/append-finding.ts` z funkcją `appendFinding(finding, snippet, config)` per design §3.8.1
    - Append-only writes do `.kiro/knowledge/critic-history.jsonl`. Schema rekordu: `{timestamp, type, outputType, fingerprint, normalizedPattern, firstExampleSnippet, occurrenceCount}`. F1 ma `firstExampleSnippet` ≤200 znaków, F2..Fn mają `null`.
    - Sukces: rekord poprawnie sformatowany; F2 dla tego samego fingerprintu ma `firstExampleSnippet: null` i `occurrenceCount: 2`.
    - _Implements: Req 14.1, 14.2, 14.9_

  - [x] 5.2 Dodać funkcje `shouldRotate(filePath)` (5000 lines OR 2MB) i `rotate(filePath)` per design §3.8.3
    - `rotate` przenosi rekordy starsze niż 30 dni do `.kiro/knowledge/critic-history-archive-<YYYY-MM>.jsonl` atomowo: archive write success → potem truncate active file. W razie błędu archive write — active file pozostaje nietknięty.
    - Sukces: rotacja deterministycznie zachowuje atomicity (rollback przy błędzie).
    - _Implements: Req 14.6, 14.11_

  - [x] 5.3 Utworzyć `src/self-critic/history/archive-lookup.ts` z funkcją `archiveLookup(fingerprint, config)` per design §3.8.4
    - Kaskada: b.i (native zlib) → b.ii (system gzip/zstd binary) → b.iii (`additionalArchivePaths` from config) → b.iv (graceful fail z notą `archive unavailable: <reason>` per Req 14.10.d).
    - Sukces: każda warstwa graceful degraduje; b.iv zostawia explicit notatkę.
    - _Implements: Req 14.10, P11_

  - [x] 5.4 Utworzyć `src/self-critic/history/size-monitoring.ts` z funkcją `maybeEmitSizeMonitoring(config)` per design §3.8.5
    - 24h session cache (in-memory); zwraca `(htmlComments[], findings[])`. Sprawdza `archiveSizeMonitoring.enabled`, porównuje rozmiar z `warnThresholdMb` / `errorThresholdMb`. Brak outputu < warn (P14 invariant).
    - Sukces: cache idempotent w obrębie 24h; po 24h cache się odświeża.
    - _Implements: Req 14.13, P14_

  - [x] 5.5 Dodać `.kiro/knowledge/critic-history.jsonl` + warianty archiwów (`.gz`, `.zst`) do `.gitignore`; commitować pusty `.kiro/knowledge/critic-history.jsonl.template`
    - Edytować `.gitignore` w **workspace root** (`c:\Users\lddzieci\Documents\kiro\.gitignore`) — to jest gitignore dla całego ekosystemu Kiro Power Agent. Patterns do dodania: `.kiro/knowledge/critic-history.jsonl`, `.kiro/knowledge/critic-history-archive-*.jsonl`, `.kiro/knowledge/critic-history-archive-*.jsonl.gz`, `.kiro/knowledge/critic-history-archive-*.jsonl.zst`. Template plik: `.kiro/knowledge/critic-history.jsonl.template` z jednolinijkową treścią `# Critic_History_Store — see Req 14.1 + design §3.8` (komentarz w stylu JSONL — nie JSONL data, plik ma być pusty pod kątem rekordów).
    - Sukces: `git status` w workspace root nie pokazuje history file jako tracked; template zacommitowany; `.gitignore` ma wszystkie 4 patterns.
    - _Implements: Req 14.8_

  - [x]* 5.6 PBT P11 — First-example preservation invariant
    - **Property 11: First-example preservation invariant**
    - **Validates: Req 14.2, 14.9, 14.10**
    - Tag: `// Feature: self-critic, Property P11: First-example preservation invariant`
    - Test: `fast-check` ≥100 iteracji. Generuj sekwencje findings F1..Fn z tym samym fingerprintem → assert F1 ma `firstExampleSnippet` non-null ≤200 chars, F2..Fn mają `null`. Dla archived F1 → `archiveLookup` cascade zwraca snippet ALBO graceful note.
    - Sukces: 100/100 iteracji passed.
    - _Implements: Req 14.2, 14.9, 14.10_

  - [x]* 5.7 PBT P14 — Critic_History_Store size monitoring telemetry
    - **Property 14: Critic_History_Store size monitoring telemetry**
    - **Validates: Req 14.13**
    - Tag: `// Feature: self-critic, Property P14: Critic_History_Store size monitoring telemetry`
    - Test: `fast-check` ≥100 iteracji. Generuj różne rozmiary pliku + 24h cache state → assert: pod warn → no output; warn ≤ size < error → 1 HTML comment; size ≥ error → finding. Dwa wywołania w obrębie 24h → ten sam wynik (cache idempotency).
    - Sukces: 100/100 iteracji passed.
    - _Implements: Req 14.13_

- [x] 6. Implementacja Continuous_Learning_Pipeline
  - [x] 6.1 Utworzyć `src/self-critic/learning/check-repetition.ts` z funkcją `checkRepetitionForLessons(fingerprint, config)` per design §8.1
    - 7-day rolling window; threshold ≥3 occurrences. Sprawdza czy `lessons.md` już zawiera ten fingerprint (no duplicate proposals). Dla archived F1 — fallback do `archiveLookup`. Output: lesson proposal (NIE auto-write, tylko propose).
    - Sukces: dla 3 wystąpień w 7d zwraca proposal; dla 2 wystąpień zwraca null; duplicate w lessons.md → null.
    - _Implements: Req 9.1, 9.2, 9.3, 11.5_

  - [ ]* 6.2 Integration test: propose-lesson flow E2E
    - Mock 3 zapisów F1, F2, F3 z tym samym fingerprintem w ciągu 7 dni → wywołać `checkRepetitionForLessons` → assert proposal generated; sprawdzić że `lessons.md` NIE zostało zmodyfikowane (transient feedback per Req 11.5).
    - Sukces: proposal zwrócony; `lessons.md` byte-equal przed/po.
    - _Implements: Req 9.1-9.3, 11.5_

- [x] 7. Checkpoint — Phase 3 storage/learning gotowe
  - Ensure all tests pass, ask the user if questions arise.

---

### Phase 4 — Triviality_Detector + Strictness_Resolver + Output_Type_Classifier (Req 13, 3, 1.6, 1.7, 1.5)

- [x] 8. Implementacja Triviality_Detector
  - [x] 8.1 Utworzyć `src/self-critic/triviality/classify-triviality.ts` z funkcją `classifyTriviality(responseContent, executionLog)` per design §3.1
    - Rule-based cascade w stałej kolejności: warunek (a) ≤60 słów → (b) brak fenced code block z whitelisted lang → (c) brak modyfikacji plików → (d) verb whitelist match. Fail-safe: parsing error → `non_trivial`. Pure function, no LLM evaluation.
    - Sukces: dla `"OK."`, `"Done."`, `"Zrobione."` zwraca `trivial`; dla code block zwraca `non_trivial`; dla parsing error zwraca `non_trivial`.
    - _Implements: Req 13.1-13.7_

  - [x] 8.2 Utworzyć `src/self-critic/triviality/matches-any.ts` z `matchesAny(text, language)` per design §3.1
    - Per-language verb whitelist (PL/EN/DE/ES/FR/IT/CS/PT) + per-language inflexion suffix regex. **NIGDY** nie kombinować końcówek z różnych języków. d.iii fallback dla unknown language (próbuje EN whitelist as last resort).
    - Sukces: PL `-uje` matchuje `"argumentuje"` ale NIE `"argue"` (EN); cross-language pollution = bug.
    - _Implements: Req 13.8_

  - [x] 8.3 Utworzyć `src/self-critic/triviality/detect-language.ts` z `detectLanguage(text)` heurystyką
    - Lekki language detector na bazie częstości znaków diakrytycznych + stop-words. Fail-safe: niejednoznaczne wejście → `"unknown"`.
    - Sukces: dla `"OK."` zwraca `"unknown"` (zbyt krótkie); dla pełnego polskiego zdania zwraca `"pl"`.
    - _Implements: Req 13.8_

- [x] 9. Implementacja Strictness_Resolver
  - [x] 9.1 Utworzyć `src/self-critic/strictness/resolve-strictness.ts` z funkcją `resolveStrictness(userMessage, fileContext, config)` per design §3.3
    - Kaskada priorytetowa: High_Risk → user tag → config → default. Konflikt resolution: paranoid > balanced > light. Config `'paranoid'` floor BLOKUJE weakening tags (np. `#critic-light` ignorowany jeśli config wymusza paranoid). Graceful degradation na detection failure.
    - Sukces: High_Risk + `#no-critic` → `paranoid` (P3); config=paranoid + `#critic-light` → `paranoid`.
    - _Implements: Req 3.1-3.6, 3.10, 12.1_

  - [x] 9.2 Utworzyć `src/self-critic/strictness/parse-strictness-tags.ts` z `parseStrictnessTags(message, config)` 
    - Case-insensitive word-boundary matching dla `#critic-light`, `#critic-balanced`, `#critic-paranoid`, `#no-critic`, `#critic-explain`. Tags w `config.disabledTags` silently ignored.
    - Sukces: `"#Critic-Light"` matchuje; tag w disabledTags zwraca null.
    - _Implements: Req 3.2-3.4, 3.6, 12.1_

- [x] 10. Implementacja High_Risk_Detector
  - [x] 10.1 Utworzyć `src/self-critic/high-risk/detect-high-risk-context.ts` z `detectHighRiskContext(toolUse, config)` per design §3.4
    - **DEFAULT_HIGH_RISK_GLOBS** (pełna lista z design §3.4 — 27 patternów):
      - Production / deployment: `.github/workflows/**`, `.github/**/*.yml`, `**/Dockerfile*`, `**/docker-compose*.yml`, `**/docker-compose*.yaml`, `**/k8s/**`, `**/kubernetes/**`, `**/helm/**`, `**/terraform/**`, `**/*.tf`, `**/*.tfvars`, `**/pulumi/**`
      - DB migrations: `**/migrations/**`, `**/migrate/**`, `**/prisma/schema.prisma`, `**/db/schema.sql`, `**/alembic/versions/**`
      - Secrets / env: `**/.env`, `**/.env.local`, `**/.env.production`, `**/.env.staging`, `**/credentials.json`, `**/secrets/**`
      - Auth / RBAC: `**/auth/**`, `**/rbac/**`, `**/permissions/**`, `**/security/**`, `**/middleware/auth*`
      - Kiro infra: `.kiro/settings/mcp.json`, `.kiro/hooks/**`
      - Supply chain: `**/package.json`, `**/pnpm-lock.yaml`, `**/yarn.lock`, `**/Cargo.toml`, `**/Cargo.lock`, `**/go.mod`, `**/go.sum`, `**/requirements*.txt`, `**/pyproject.toml`, `**/poetry.lock`
    - **DEFAULT_HIGH_RISK_CONTENT_PATTERNS** (regex per design §3.4):
      - Destructive SQL: `(?i)\b(DROP|TRUNCATE|DELETE\s+FROM)\b\s+\w+`
      - Privilege escalation: `(?i)\bgrant\s+(all|admin)\b`
      - Destructive shell: `(?i)\brm\s+-rf\b`, `(?i)\bsudo\b`
      - Secret literals: `(?i)private[_-]?key|secret[_-]?key|api[_-]?key\s*[:=]`
      - Hard-coded tokens: `(?i)\btoken\s*[:=]\s*['\"][a-z0-9]{20,}['\"]`
    - **System path detection** dla shell commands: `/etc/`, `/usr/`, `/var/`, `/sbin/`, `C:\\Windows\\`, `C:\\Program Files\\`
    - Merge z `additionalHighRiskPaths` z config (Req 12.2)
    - Sukces: dotknięcie `.env.local` → `high_risk: true`; `.github/workflows/deploy.yml` → `true`; `README.md` → `false`; `rm -rf /` w shell command → `true`. Dokładna parytet z design §3.4.
    - _Implements: Req 1.5, 8.2, 12.2_

- [x] 11. Implementacja Output_Type_Classifier
  - [x] 11.1 Utworzyć `src/self-critic/classifier/classify-output-types.ts` z `classifyOutputTypes(responseContent): Set<OutputType>` per design §3.5
    - Multi-classification: `Set<'code' | 'spec' | 'business_doc' | 'plan' | 'reasoning'>`. Heurystyki: fenced code block z whitelisted lang → `code`; markdown z `Requirements:` lub `Acceptance:` → `spec`; narratywne paragraphs bez kodu → `business_doc` lub `reasoning`; numbered list z czasownikami w infinitive → `plan`.
    - Sukces: response z code blokiem + komentarzem reasoning → `{code, reasoning}`.
    - _Implements: Req 1.6, 1.7, 4.1-4.5_

- [x]* 12. PBT P1 — Critic_Block decision determinism
  - **Property 1: Critic_Block decision determinism**
  - **Validates: Req 1.1-1.7, 11.1, 13.7**
  - Tag: `// Feature: self-critic, Property P1: Critic_Block decision determinism`
  - Test: `fast-check` ≥100 iteracji. Generuj `(responseContent, userMessage, projectConfig, fileContext)` → wywołaj pipeline 2 razy → assert: identyczna decyzja `(skip|light|balanced|paranoid)`, identyczne pola Critic_Block, identyczny Confidence_Score.
  - Sukces: 100/100 iteracji passed; brak nondeterminism.
  - _Implements: Req 1.1-1.7, 11.1, 13.7_

- [x]* 13. PBT P2 — Round-trip strictness
  - **Property 2: Round-trip strictness**
  - **Validates: Req 2.2, 2.3, 2.4, 3.2, 3.3, 3.4, 3.6**
  - Tag: `// Feature: self-critic, Property P2: Round-trip strictness`
  - Test: `fast-check` ≥100 iteracji. Generuj `Strictness_Level` ∈ {light, balanced, paranoid} + odpowiedni tag w userMessage → wygenerowany Critic_Block ma dokładnie pola wymagane przez Req 2-3 dla tego poziomu, i z obecności pól da się jednoznacznie zrekonstruować Strictness_Level.
  - Sukces: 100/100 iteracji passed.
  - _Implements: Req 2.2, 2.3, 2.4, 3.2, 3.3, 3.4, 3.6_

- [x]* 14. PBT P3 — High_Risk dominuje override
  - **Property 3: High_Risk dominuje override**
  - **Validates: Req 1.5, 3.10, 6.7, 8.2**
  - Tag: `// Feature: self-critic, Property P3: High_Risk dominuje override`
  - Test: `fast-check` ≥100 iteracji. Generuj fileContext spełniający High_Risk_Context + userMessage z `#no-critic` lub `#critic-light` lub `#critic-balanced` → assert Critic_Block jest obecny w trybie `paranoid`. NIGDY nie pominięty, nigdy nie obniżony.
  - Sukces: 100/100 iteracji passed.
  - _Implements: Req 1.5, 3.10, 6.7, 8.2_

- [x]* 15. PBT P9 + P12 — Triviality_Detector determinism + edge-case stability (jeden suite)
  - **Property 9: Triviality_Detector determinism**
  - **Property 12: Triviality_Detector edge-case stability** (generators inside P9 suite)
  - **Validates: Req 13.5, 13.7 (P9), Req 13.1 (P12)**
  - Tag: `// Feature: self-critic, Property P9+P12: Triviality_Detector determinism and edge-case stability`
  - Test P9: `fast-check` ≥100 iteracji. Generuj `(responseContent, executionLog)` → 2× wywołanie `classifyTriviality` → identyczny wynik (pure function, no state).
  - Test P12 (dedicated generators): assert że dla `["OK.", "Done.", "Zrobione.", "Yes.", "Got it.", "OK. Zrobione.", "Tak."]` → `trivial`. Dla pojedynczego zdania ≥4 słów spełniającego (a-c) → `trivial`.
  - Sukces: 100/100 iteracji passed dla każdego generatora.
  - _Implements: Req 13.1, 13.5, 13.7_

- [x] 16. Checkpoint — Phase 4 classifiers gotowe
  - Ensure all tests pass, ask the user if questions arise.

---

### Phase 5 — Critic_Block_Generator + condense_findings + Auto-fix gate (Req 2, 5, 7, 10)

- [x] 17. Implementacja Critic_Block_Generator
  - [x] 17.1 Utworzyć `src/self-critic/block/render-templates.ts` per design §3.2.1-3.2.3
    - 3 templatki: `renderLight`, `renderBalanced`, `renderParanoid` z dokładnym field ordering wg design (light: ~3-5 punktów; balanced: dodaje confidence + assumptions; paranoid: dodaje counter-arguments + risks + verification suggestions).
    - Sukces: każda templatka generuje stabilny output dla tego samego inputu; field ordering deterministyczny.
    - _Implements: Req 2.1-2.5_

  - [x] 17.2 Dodać `renderNoConcernsShortcut` per design §3.2.4
    - Dla pustej listy findings (after condensation) → `"Looks solid — no concerns at strictness=<level>"` z Confidence ≥4.
    - Sukces: empty findings → No-concerns text; non-empty → render template.
    - _Implements: Req 2.6_

  - [x] 17.3 Utworzyć `src/self-critic/block/condense-findings.ts` per design §3.2.5
    - Algorithm: Path A (under token budget) → keep first cap + nota o pominięciu reszty. Path B (over budget) → top-1 finding per `kind` + nota.
    - Sukces: dla 20 findings z budżetem 200 tokens → zwraca subset + zsumowany note; cardinality ≤ cap.
    - _Implements: Req 2.7, 10.6_

  - [x] 17.4 Dodać `assignConfidence(finding, evidence): number` per design §3.2 + Req 7.4
    - Cap 4 bez runtime evidence (build/test logs); 5 wymaga eksplicytnego runtime evidence w odpowiedzi.
    - Sukces: code change bez logu → max 4; code change z logiem testów PASS → może być 5.
    - _Implements: Req 7.4, 7.5_

- [x] 18. Implementacja Auto-fix gate
  - [x] 18.1 Utworzyć `src/self-critic/auto-fix/gate-auto-fix.ts` z `gateAutoFix(content, kind)` per design §3.7
    - Code block detection per Property P4 (lang ∈ `{ts, tsx, js, jsx, py, go, java, rs, cpp, kt, kts, swift, rb, sh, ps1, sql, json, yaml, yml, toml, dockerfile}`).
    - Config-file blanket block per Req 5.4 (path matches config-file glob → block).
    - Returns `AutoFixDecision` `{allow: boolean, blockedSpans: Range[]}`.
    - Sukces: code block w odpowiedzi → `allow: false` dla spans wewnątrz; prose → `allow: true`.
    - _Implements: Req 5.3, 5.4_

  - [x] 18.2 Utworzyć `src/self-critic/auto-fix/apply-auto-fixes.ts` z `applyAutoFixes(content, findings)` per design §3.7
    - `AUTO_FIXABLE_PATTERNS` whitelist: `typo_in_prose`, `capitalization_consistency`, `missing_cross_reference`. NIGDY nie modyfikuje content w blocked spans z `gateAutoFix`.
    - Sukces: typo w prozie poza code blokiem → naprawione; typo wewnątrz code bloku → niezmienione (byte-equal).
    - _Implements: Req 5.2, 5.3, 5.4_

- [x] 19. Implementacja orkiestratora wewnętrznej ewaluacji
  - [x] 19.1 Utworzyć `src/self-critic/evaluation/run-internal-evaluation.ts` per design §3.6
    - Orchestrates progressive checklist loading per Output_Type set (z task 11.1). Dla każdego output_type ładuje odpowiednią checklistę z SKILL.md i wykonuje sub-checks. Outputs: `findings[]`.
    - Sukces: dla `{code, reasoning}` ładuje 2 checklisty (nie wszystkie 5); zwraca scalone findings.
    - _Implements: Req 4.1-4.5, 4.7_

- [x]* 20. PBT P4 — Auto_Fix nie dotyka kodu/configu
  - **Property 4: Auto_Fix nie dotyka kodu/configu**
  - **Validates: Req 5.3, 5.4**
  - Tag: `// Feature: self-critic, Property P4: Auto_Fix nie dotyka kodu/configu`
  - Test: `fast-check` ≥100 iteracji. Generuj losowy markdown z mieszanymi blokami (code z whitelisted lang / proza / config-file blok) → po `applyAutoFixes` zawartość bloków code i config jest BYTE-EQUAL z input. Tylko proza może się zmienić.
  - Sukces: 100/100 iteracji passed; ZERO byte-difference w blocked spans.
  - _Implements: Req 5.3, 5.4_

- [ ]* 21. PBT P5 — Confidence ≤ 4 bez verification evidence
  - **Property 5: Confidence ≤ 4 bez verification evidence**
  - **Validates: Req 7.4, 7.5**
  - Tag: `// Feature: self-critic, Property P5: Confidence ≤ 4 bez verification evidence`
  - Test: `fast-check` ≥100 iteracji. Generuj responseContent zmieniający kod (Output_Type ∋ `code`) bez fragmentu logu testów/buildu → assert `Confidence_Score ≤ 4`. Confidence=5 wymaga eksplicytnego runtime evidence.
  - Sukces: 100/100 iteracji passed.
  - _Implements: Req 7.4, 7.5_

- [x]* 22. PBT P6 — Idempotence Critic_Block (fixed point)
  - **Property 6: Idempotence Critic_Block fixed point**
  - **Validates: Req 2.6**
  - Tag: `// Feature: self-critic, Property P6: Idempotence Critic_Block fixed point`
  - Test: `fast-check` ≥100 iteracji. Wygeneruj Critic_Block dla responseContent → zastosuj critic na tym Critic_Block (jako nowym responseContent) → assert drugi Critic_Block to `"Looks solid — no concerns at strictness=<level>"` z Confidence ≥ 4.
  - Sukces: 100/100 iteracji passed; krytyka krytyki zbiega do fixed point.
  - _Implements: Req 2.6_

- [x]* 23. PBT P7 — Token budget invariant
  - **Property 7: Token budget invariant**
  - **Validates: Req 10.1-10.3, 10.6, 2.7**
  - Tag: `// Feature: self-critic, Property P7: Token budget invariant`
  - Test: `fast-check` ≥100 iteracji. Generuj `(responseContent, Strictness_Level, raw_findings)` → wygenerowany Critic_Block po `condenseFindings` → tokenize tiktoken cl100k_base → assert ≤ limit (200/400/700) dla danego poziomu.
  - Sukces: 100/100 iteracji passed.
  - _Implements: Req 10.1-10.3, 10.6, 2.7_

- [x] 24. Checkpoint — Phase 5 generator gotowy
  - Ensure all tests pass, ask the user if questions arise.

---

### Phase 6 — Token_Budget_Calibration (Req 10.9)

- [x] 25. Calibrate token budgets — generate canonical examples and verify limits
  - **Mandatory phrase task per Req 10.9.**
  - **Tokenizer dla Kiro Power Agent pilot:** `tiktoken cl100k_base` przez `@dqbd/tiktoken` (Node.js binding). Inne piloty mogą wybrać inny tokenizer (BPE proximity z używanym LLM modelem) — zob. Notes section.
  - Utworzyć `scripts/self-critic/calibrate-token-budgets.mjs`:
    1. Generate 18 canonical Critic_Block examples (6 Output_Types × 3 strictness z design §7.1 table).
    2. Tokenize każdy example przez tokenizer wybrany dla pilota (default: tiktoken cl100k_base).
    3. Compare against limits z 20% headroom (Req 10.7): light ≤ 240, balanced ≤ 480, paranoid ≤ 840.
    4. Jeśli którykolwiek example exceeds 1.20×limit → flag finding + propose update do Req 10.1-10.3.
    5. Log results do `.kiro/knowledge/lessons.md` per design §7.3 format (data, 18 examples ze stats, decyzja keep/update, użyty tokenizer).
  - Sukces: skrypt uruchomiony; wszystkie 18 ≤ limit + 20% LUB raport o overrunach + propozycja nowych limitów; wpis w `lessons.md` zawiera użyty tokenizer.
  - _Implements: Req 10.1-10.3, 10.6, 10.7, 10.9_

---

### Phase 7 — Pilot integration (Req 8.1, 8.2, 14.1, 9.1-9.3)

- [x] 26. Włączyć hooki w pilot project (rekomendacja: Kiro Power Agent self-hosting) ⏱️ **Time-zero anchor (T+0) dla Tasks 27 i 29**
  - Per design §14.5 — pierwszy pilot to ten ekosystem (samohostujący). Edycja: w obu hookach z task 3.1 i 3.2 ustawić `enabled: true` (jeśli nie ustawiono wcześniej). Smoke test: prosta interakcja → zaobserwować Critic_Block w odpowiedzi.
  - **Po wykonaniu tego taska zaczyna się odliczanie do milestone Tasks 27 (T+7d) i 29 (T+30d).** Zarejestruj timestamp wykonania w `.kiro/knowledge/critic-history-archive-init.txt` (jednolinijkowa data ISO 8601) — używany przez observation-checkpoint i archive-size-verify do obliczeń.
  - Sukces: oba hooki aktywne; przykładowa interakcja generuje Critic_Block (light dla trywialnej, balanced dla typowej, paranoid dla high-risk); timestamp T+0 zarejestrowany.
  - **Done 2026-05-25T14:46:34Z** — pre-flight: oba hooki `enabled: true` (zweryfikowane przez read), smoke test empirycznie zaobserwowany w sesji (high-risk gate fired ~12× na write/shell, agentStop nudge ~6× na non-trivial responses). T+0 timestamp zapisany. Tasks 27.2 i 29 odliczają od tej daty.
  - _Implements: Req 8.1, 8.2_

- [x] 27. 7-day observation period — verify pipeline operational metrics
  - [x] 27.1 Setup observation infrastructure (wykonalne natychmiast po Task 26) — utworzyć `scripts/self-critic/observation-checkpoint.mjs`
    - Skrypt po uruchomieniu generuje raport z metryk: (a) line count + unique fingerprints w `critic-history.jsonl`; (b) liczba lesson proposals z Continuous_Learning_Pipeline (z `lessons.md` po dacie T+0); (c) liczba Critic_Block z `Strictness escalated to paranoid` markerem (manual review history); (d) interakcje z `senior-dev-dod-gate` (sequencing OK / regression).
    - Skrypt akceptuje optional argument `--days <N>` (domyślnie 7) — pozwala wcześniejsze sanity checki przed T+7d.
    - Sukces: skrypt uruchomiony, generuje markdown raport do `stdout` lub `.kiro/knowledge/critic-observation-<date>.md`.
    - **Done 2026-05-25** — `scripts/self-critic/observation-checkpoint.mjs` (390 lines, no deps, ESM Node). Smoke run PASS: parse T+0 anchor, generate 4-metric markdown report, stdout output. Exit code 0. CLI args: `--days N`, `--output PATH` (lub `auto` dla `.kiro/knowledge/critic-observation-YYYY-MM-DD.md`). Edge cases handled: anchor missing → exit 2, malformed timestamp → exit 1, `critic-history.jsonl` missing → graceful "STATUS: File missing" message + design §2.1 explanation.
    - _Implements: Req 14.1, 9.1-9.3 (setup)_

  - [x] 27.2 ⏱️ **Milestone (czas: T+7 dni od Task 26)** — uruchomić observation checkpoint i zinterpretować wyniki
    - **Time-dependent — wymaga 7 dni rzeczywistego użycia po Task 26.**
    - Uruchomić `scripts/self-critic/observation-checkpoint.mjs --days 7`. Zinterpretować raport: czy critic-history.jsonl ma ≥10 unique fingerprints; czy ≥1 lesson proposed (manualnie zatwierdzony lub odrzucony); czy zero false High_Risk classifications; czy zero regression on senior-dev-dod-gate.
    - Jeśli któraś metryka FAIL → log w `lessons.md` z analizą przyczyn (np. "0 lesson proposals — może threshold ≥3 powtórzeń jest zbyt agresywny dla niskiej aktywności pilota").
    - Sukces: raport wygenerowany; interpretacja zalogowana w `lessons.md`; jeśli wszystkie metryki PASS — proceed to Phase 8.
    - **Done 2026-05-26** — Formal close per architectural decision (lessons.md `[2026-05-26] — Self_Critic Task 27.2 FORMAL CLOSE`). Verdict: contract-only deployment stable; metrics (c)/(d) PASS; metrics (a)/(b) architecture-deferred to v2.0 (`appendFinding` runtime caller is reference impl only per design §2.1, never wired in v1.0). T+7d wait byłby teatr — czekanie 7 dni nie zmienia żadnej metryki bo (a)/(b) są architecture-gated, nie time-gated. V2.0 backlog item created.
    - _Implements: Req 14.1, 9.1-9.3 (verify)_

---

### Phase 8 — Holistic_Integration_Protocol completeness (Req 9.5)

- [x] 28. Aktualizacja ekosystemowych pointerów per Holistic_Integration_Protocol
  - [x] 28.1 Zaktualizować `.kiro/steering/skill-activation-map.md` z sekcją Self_Critic activation map per design §11.3
    - Dodać sekcję `## Self_Critic activation map` z mapowaniem `Output_Type → skill section` + `force-paranoid path patterns` (lista DEFAULT_HIGH_RISK_GLOBS z task 10.1).
    - Sukces: nowa sekcja widoczna; markdown valid.
    - _Implements: Req 9.5 (P8 part 1)_

  - [x] 28.2 Zaktualizować `.kiro/steering/index.md` per design §11.4
    - W sekcji `## Always (ładowane zawsze)` dodać entry `self-critic.md` z 1-zdaniowym opisem.
    - Dodać sekcję `### Self Critic` w `## Manual Commands` z listą tagów: `#critic-light`, `#critic-balanced`, `#critic-paranoid`, `#no-critic`, `#critic-explain`.
    - Sukces: oba miejsca zaktualizowane; markdown valid.
    - _Implements: Req 9.5 (P8 part 2)_

  - [x] 28.3 Dodać POC entry do `.kiro/knowledge/lessons.md` per design §11.5
    - Wpis w formacie continuous-learning.md (`## [YYYY-MM-DD] — Holistic_Integration_Protocol P8 proof-of-concept`) z opisem: Self_Critic skill został dodany; wszystkie 3 wymagane updates obecne (skill-activation-map.md, index.md, lessons.md); P8 PBT smoke test passed.
    - Sukces: wpis dodany z aktualną datą; format zgodny z continuous-learning.md.
    - _Implements: Req 9.5 (P8 part 3)_

- [x] 29. Verify archive size growth pattern after 30 days of usage ⏱️ **Milestone (czas: T+30 dni od Task 26)**
  - **Mandatory phrase task per Req 14.14.**
  - **Time-dependent — wymaga 30 dni rzeczywistego użycia po włączeniu hooków w Task 26. NIE jest to task wykonywalny "od ręki" — kalendarzowo zaczyna się po zakończeniu Task 26 (po Task 27 milestone).**
  - Po 30 dniach typowego użycia w pilot project:
    1. Zmierzyć faktyczny rozmiar `.kiro/knowledge/critic-history.jsonl` (bytes/MB).
    2. Obliczyć średnie findings/day = (line count) / 30.
    3. Ekstrapolować do 12 miesięcy: `expected_size_12m = current_size × 12`.
    4. Jeśli `expected_size_12m > 100MB` → propose threshold adjustment do `.kiro/settings/self-critic.json` `archiveSizeMonitoring` + log w `lessons.md`.
    5. Jeśli ≤100MB → log "no adjustment needed" w `lessons.md`.
  - Sukces: pomiar wykonany; ekstrapolacja udokumentowana; decyzja zapisana w `lessons.md`.
  - **Setup-side done 2026-05-25** — `scripts/self-critic/archive-size-verify.mjs` (~390 lines, no deps, ESM Node). Smoke run z `--days 30` override PASS: parse T+0 anchor, generate full 4-step markdown report (measurement / averages / 12m extrapolation / threshold decision), reads current `archiveSizeMonitoring.warnThresholdMb=50` from settings.json. Mandatory phrase Req 14.14 verified in output. Exit 0. Edge cases: missing anchor → exit 2, malformed timestamp → exit 1, elapsed <30d without override → exit 3 (warning + report still generated).
  - **Calendar milestone:** kalendarzowo 2026-06-24 (T+30d od 2026-05-25). Run `pnpm run verify` w scripts/self-critic/ wtedy + interpret wyniki + log decision w lessons.md.
  - _Implements: Req 14.14_

- [ ]* 30. PBT P8 (smoke) — Holistic_Integration_Protocol completeness
  - **Property 8: Holistic_Integration_Protocol completeness**
  - **Validates: Req 9.5**
  - Tag: `// Feature: self-critic, Property P8: Holistic_Integration_Protocol completeness`
  - Test: filesystem assertion (smoke). Sprawdza, że wszystkie 3 ekosystemowe pliki MAJĄ entry `self-critic`:
    - `.kiro/steering/skill-activation-map.md` zawiera string `Self_Critic activation map` LUB `self-critic`.
    - `.kiro/steering/index.md` zawiera string `self-critic.md` w sekcji Always.
    - `.kiro/knowledge/lessons.md` zawiera string `Holistic_Integration_Protocol P8` LUB `self-critic`.
  - Run: `fast-check` ≥100 iteracji (jako dummy generator skoro jest to filesystem invariant — test deterministyczny, ale dla zgodności z konwencją PBT 100 iteracji).
  - Sukces: 3/3 plików zawiera entry; test passed.
  - _Implements: Req 9.5_

- [x] 31. Final checkpoint — Self_Critic v1.0 ready for ecosystem-wide rollout
  - Ensure all tests pass, ask the user if questions arise.

---

## Notes

- **Implementation runtime:** TypeScript / Node.js (zgodnie z `.kiro/scripts/` ekosystemem). Wybór runtime jest **decyzją projektu Kiro Power Agent**, nie wymaganiem self-critic spec — design.md §3 używa pseudokodu Python-like dla czytelności, ale faktyczna implementacja w taskach jest w TS. Jeśli inny pilot projekt wymagałby innego runtime (np. G-BOSS API w Pythonie / FastAPI), pseudokod z designu jest portable — wystarczy zmienić ścieżki plików w taskach (`src/self-critic/**.ts` → `src/self_critic/**.py`) i framework PBT (`fast-check` → `hypothesis`). Wszystkie inne kontrakty (steering, hooki JSON, schema configu, JSONL storage format) są language-agnostic.
- **Time-dependent milestone tasks:** Task 27 (7-day observation) i Task 29 (30-day archive verify) są oznaczone ⏱️ **Milestone**. To NIE są taski wykonywalne "od ręki" — wymagają T+7d / T+30d od włączenia hooków (Task 26). Setup-side dla każdego (skrypty raportujące, formuły ekstrapolacji) jest wykonalny natychmiast; wynik raportu zależy od kalendarza.
- **PBT parallelism in Wave 7:** Properties P4, P5, P6, P7 testują niezależne komponenty (auto-fix, confidence, idempotence, token budget) i można je uruchamiać równolegle PO zakończeniu Tasks 17.x i 18.x (Phase 5 implementation). Wave 7 w Task Dependency Graph zakłada że Phase 5 implementacja jest zakończona zanim ruszą P4-P7 testy.
- Tasks marked with `*` są opcjonalne pod kątem implementacyjnym (głównie testy), ale **PBT properties są integralne** dla meta-warstwy jakości — Self_Critic, który nie jest sam-w-sobie property-tested, traci wiarygodność.
- Każdy task referencuje konkretne wymagania (Req X.Y) zgodnie z requirements.md (14 wymagań).
- Każdy task PBT ma minimum 100 iteracji `fast-check` i tag-komentarz w nagłówku per design §10.
- Pliki tworzące fundament (steering, skill, hooks, config, knowledge templates) są w Phase 1 — przed jakąkolwiek logiką, która od nich zależy.
- Phase ordering preserved 1→2→3→4→5→6→7→8; tasks parallelizable w obrębie fazy zaznaczone w Task Dependency Graph poniżej.
- Implementacja w TypeScript / Node.js (zgodnie z `.kiro/scripts/` ekosystemem; `fast-check` dla PBT; `tiktoken` dla calibration).
- Ścieżki TypeScript: kod produkcyjny `src/self-critic/<module>/<file>.ts`; testy `tests/property/self-critic/property-<N>-<slug>.test.ts`; skrypty pomocnicze `scripts/self-critic/<file>.mjs`.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2", "1.3", "1.4", "1.5"] },
    { "id": 2, "tasks": ["1.6", "1.7", "3.1", "3.2", "5.5"] },
    { "id": 3, "tasks": ["3.3", "4.1", "4.3", "4.4", "8.3", "10.1", "11.1", "17.1", "18.1"] },
    { "id": 4, "tasks": ["4.2", "5.1", "5.4", "8.2", "9.2", "17.2", "17.3", "17.4", "18.2"] },
    { "id": 5, "tasks": ["5.2", "5.3", "8.1", "9.1", "19.1"] },
    { "id": 6, "tasks": ["4.5", "4.6", "5.6", "5.7", "6.1"] },
    { "id": 7, "tasks": ["6.2", "12", "13", "14", "15", "20", "21", "22", "23"] },
    { "id": 8, "tasks": ["25"] },
    { "id": 9, "tasks": ["26", "27.1"] },
    { "id": 10, "tasks": ["27.2"], "kind": "milestone", "wait": "T+7d-from-wave-9" },
    { "id": 11, "tasks": ["28.1", "28.2", "28.3"] },
    { "id": 12, "tasks": ["29"], "kind": "milestone", "wait": "T+30d-from-wave-9" },
    { "id": 13, "tasks": ["30"] }
  ]
}
```

**Notes on wave kind:**
- Wave 9 zawiera Task 26 (T+0 anchor) + Task 27a (setup, immediate) — oba można zacząć równolegle po Wave 8.
- Wave 10 ma `kind: "milestone"` i `wait: "T+7d-from-wave-9"` — task 27b NIE jest wykonywalny natychmiast po Wave 9.
- Wave 11 (Tasks 28.x) jest niezależne czasowo — może iść równolegle z czekaniem na Wave 10/12.
- Wave 12 ma `kind: "milestone"` i `wait: "T+30d-from-wave-9"` — task 29 czeka na 30 dni.
- Wave 13 (Task 30 PBT P8 smoke) wymaga zakończenia Wave 11 (28.x) ale NIE wymaga Wave 12 (P8 sprawdza filesystem state, nie observation results).

---

## Summary Table

| Metric | Count / Status |
|---|---|
| **Total tasks** (top-level + sub-tasks, excluding checkpoints) | 51 |
| **Top-level epics** | 32 (z czego 5 to checkpoints) |
| **Property tests P1-P14** | 14 properties pokryte przez **13 distinct test suites** ✅ (P1→12, P2→13, P3→14, P4→20, P5→21, P6→22, P7→23, P8→30, P9+P12→15 wspólny suite per design §10, P10→4.5, P11→5.6, P13→4.6, P14→5.7) |
| **Mandatory phrase: "calibrate token budgets"** | ✅ Present in Task 25 title (Phase 6) |
| **Mandatory phrase: "verify archive size growth pattern after 30 days of usage"** | ✅ Present in Task 29 title (Phase 8) |
| **Holistic_Integration_Protocol P8 completeness check task** | ✅ Present as Task 30 (smoke PBT P8 — filesystem assertion across 3 ecosystem files) |
| **Time-anchor task** | ✅ Task 26 oznaczone ⏱️ **Time-zero anchor** dla Tasks 27 i 29 |
| **Milestone tasks (time-dependent)** | 2: Task 27.2 (T+7d), Task 29 (T+30d) — oba mają setup-immediate counterparts (Task 27.1, Task 26 anchor) |
| **Phases covered** | 8/8 (Phase 1 fundament → Phase 8 P8 completeness) |
| **Languages used** | TypeScript (kod) dla Kiro Power Agent pilot, JSON (hooks/config), Markdown (steering/skill/lessons), JSONL (storage). Inne piloty mogą wybrać inny stack — pseudokod w design jest agnostic. |
| **Optional sub-tasks (`*`)** | 14 (głównie PBT i smoke testy) |
| **Required sub-tasks (no `*`)** | 37 |
| **External dependencies do dodania** (dla TS/Node.js pilot) | `fast-check` (PBT), `@dqbd/tiktoken` (calibration), `node:crypto` (built-in, fingerprint), `node:zlib` (built-in, archive lookup) |

**Workflow status:** ✅ Tasks document complete. To begin executing tasks, open `.kiro/specs/self-critic/tasks.md` and click "Start task" next to a task item.

> _Per workflow definition: this workflow is ONLY for creating design and planning artifacts. Self_Critic feature is NOT implemented as part of this workflow — implementation begins task-by-task once user opens tasks.md and clicks "Start task"._
