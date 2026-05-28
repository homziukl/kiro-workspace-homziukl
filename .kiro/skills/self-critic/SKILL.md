---
name: "Self Critic"
version: "1.0.0"
description: "Always-on meta-quality review with progressive Output_Type checklists, 3 strictness levels, fingerprint-based pattern learning"
tags:
  - self-critic
  - quality-assurance
  - meta-review
  - confidence-scoring
  - continuous-learning
---

# Self Critic

## Kiedy używać

Self_Critic to meta-warstwa jakości — uruchamiana **automatycznie** dla każdej nietrywialnej odpowiedzi agenta zgodnie z kontraktem ze steering `.kiro/steering/self-critic.md` (zawsze załadowanym). Skill SKILL.md jest źródłem checklist domain-specific i pełnego pipeline'u — agent ładuje go progressive disclosure (Req 4.7) tylko sekcje odpowiadające wykrytym Output_Type.

Aktywuj świadomie w następujących sytuacjach:

- **Auto-aktywacja:** każda odpowiedź zawierająca kod (nowy/zmieniony), spec/requirements/design/tasks, dokument biznesowy (Amazon doc, WBR, OP, promo), plan zmian, lub rozumowanie >3 kroki logiczne (Req 1.1).
- **Manual `#critic` tag** w wiadomości usera → wymuś Critic_Block niezależnie od Triviality_Detector (Req 1.3).
- **High_Risk_Context** — zmiany w plikach produkcyjnych, security/RBAC, infrastructure-as-code, DB migrations, deployment configs → Strictness_Level wymuszony na `paranoid` niezależnie od `#no-critic` (Req 1.5, 3.10).
- **Override tags** dla precyzyjnej kontroli: `#critic-light`, `#critic-balanced`, `#critic-paranoid`, `#no-critic`, `#critic-explain` (Req 3.6, 11.4).

NIE aktywuj dla:
- Odpowiedzi trywialnych klasyfikowanych przez Triviality_Detector (≤60 słów, brak code block, brak modyfikacji pliku, ≤1 KROK_LOGICZNY) — Req 13.1, 1.2.
- Czysty recall faktu z oczywistego kontekstu (np. "Plik znajduje się w `src/utils.ts`").
- Pojedyncze potwierdzenie wykonanej akcji bez zmiany stanu ("Zrobione.", "OK.", "Done.").

## Instrukcje

Pełna sekwencja per turn (design §2.2 — 9 kroków). Agent wykonuje deterministycznie, NIE LLM-based zgadywanie (Req 13.5):

1. **Pre-classification** (deterministyczna, ~50 ms equivalent reasoning):
   - `Output_Type_Classifier(response_draft) → Set<Output_Type>` (multi-classification per Req 1.6, 1.7).
   - `High_Risk_Detector(file_paths, content) → bool` (pattern matching ze ścieżek + content regex per design §3.4, Req 1.5).
   - `Triviality_Detector(response_draft, execution_log) → bool` (rule-based kaskada warunków a→b→c→d w stałej kolejności per Req 13.1, 13.3, 13.5).
   - `Strictness_Resolver(High_Risk, override_tag, config, default) → Strictness_Level` (kaskada: High_Risk → user tag → config → default `balanced`; konflikt resolution: paranoid > balanced > light per Req 3.6, 3.7, 3.10).

2. **Decision:**
   - JEŚLI `Triviality_Detector=true AND not High_Risk AND tag != #critic*` → skip + HTML comment `<!-- self-critic: skipped (trivial response) -->` (Req 11.1).
   - W PRZECIWNYM RAZIE → wygeneruj Critic_Block przy resolved Strictness_Level.

3. **Critic_Domain_Checklist load:**
   - Załaduj sekcje checklist z tego SKILL.md dla każdego Output_Type w zbiorze (progressive disclosure per Req 4.7 — tylko relevant sections, NIE wszystkie 5).
   - Dla `mixed` (≥2 Output_Types) ładuj wszystkie odpowiadające sekcje i sprawdzaj wszystkie pytania (Req 4.6).

4. **Internal evaluation** (silent — agent sprawdza wszystkie pytania checklisty wewnętrznie, generuje raw findings list bez cap-a; cap z Req 2.7 stosuje się dopiero przy renderowaniu).

5. **Critic_Block_Generator:**
   - Format per Strictness_Level (Req 2.2-2.4): `light` = 3 pola; `balanced` = 6 pól; `paranoid` = 8 pól + Counter-arguments + Risks if shipped.
   - Kondensacja jeśli > limit (Req 2.7, 10.6): top-1 Risk + top-1 Could improve + top-1 Strength + nota `<N additional findings condensed — increase strictness to see all>`.
   - Render w języku usera per `style.md` auto-detect (Req 2.8). Komentarze w kodzie zawsze EN.

6. **Auto-fix decision** (per finding):
   - JEŚLI matchuje Auto_Fixable_Issue whitelist (Req 5.2: typo w prozie, niespójna kapitalizacja, brakujący cross-reference) AND fragment NIE jest wewnątrz `` ```<lang>`` ` block (Req 5.3, P4) AND NIE jest w config-file path (Req 5.4) → zastosuj silently, oznacz `✅ Auto-fixed`.
   - W PRZECIWNYM RAZIE → umieść w `🔄 Could improve` jako Propose_And_Ask z konkretną sugestią (NIE ogólnik) — Req 5.5.

7. **Critic_History_Store append:**
   - Dla każdego `⚠️ Risk` i `🔄 Could improve`: `normalize_finding(...)` → `fingerprint = SHA-256(normalizedPattern)` → append JSONL line do `.kiro/knowledge/critic-history.jsonl` (Req 14.1, 14.2).
   - F1 zawiera `firstExampleSnippet` ≤200 znaków (de-identyfikowany — bez sekretów); F2..Fn mają `null` (Req 14.2).

8. **Continuous_Learning_Pipeline check** (Req 9.1):
   - Policz rekordy z tym samym `fingerprint` w ostatnich 7 dniach.
   - JEŚLI ≥3 AND `lessons.md` nie ma jeszcze odpowiadającego entry → dołącz `🔄 Could improve: propose lesson learned` do Critic_Block z `firstExampleSnippet` z najwcześniejszego rekordu (Req 14.9, P11).
   - NIGDY nie zapisuj do `lessons.md` automatycznie — propozycja tylko (Req 9.3).

9. **Render final response:** główna treść + Critic_Block (lub skip + HTML comment).

## Related Skills

Self_Critic NIE duplikuje istniejących mechanizmów — używa ich jako sub-tooli i deklaruje granice (Req 6.4):

- `code-review` — Self_Critic używa jako sub-tool dla code Output_Type. Krytyka strukturalna (czytelność, rozmiar funkcji, immutability) jest w `code-review`; Self_Critic odpala go i cytuje wynik w Critic_Block zamiast improwizować od zera.
- `security-review` — aktywowany dla auth/RBAC/secret changes. Self_Critic NIE robi security audit od zera — gdy Output_Type to `code` AND zmiana dotyka auth/middleware/secrets, eskaluje do `security-review` i cytuje wynik (Req 6.5).
- `verification-loop` — owns runtime checks (build/test/lint po zmianie kodu). Self_Critic NIE duplikuje (Req 6.2) — w `code` checkliście dodaje pole `verification-loop owns runtime checks; Self-Critic checks structural correctness pre-run`.
- `tdd-workflow` — Self_Critic sprawdza obecność testu (komplementarne). W `code` checkliście pyt. #3 weryfikuje test coverage; jeśli `tasks.md` ma item TDD na ten plik, sprawdza też kolejność (test first per `senior-dev.md` Skill 1).
- `eval-harness` — Self_Critic używa pojęć grader / pass@k przy ocenie reasoning Output_Type (gdy odpowiedź jest predykcją lub propozycją wymagającą walidacji). Cytuje pass@k jako ograniczenie Confidence_Score.
- `audit-context-building` — Self_Critic używa dla deep code review w `paranoid` mode. Gdy zmiana jest substantial AND High_Risk_Context, ładuje audit-context-building dla głębokiej analizy zależności przed wygenerowaniem Counter-arguments.
- `differential-review` — Self_Critic używa dla code change scope analysis. Pomaga ocenić czy zmiana mieści się w "surgical scope" (`senior-dev.md` Skill 4) vs niekontrolowanym rozrostem PR — pyt. #6 w code checkliście.
- `sharp-edges` — Self_Critic cytuje dla `code` checkliscie footgun detection. Gdy znajduje wzorzec znanych footgunów (race conditions, off-by-one, type coercion JS), cytuje konkretny wpis ze sharp-edges zamiast generować od zera.
- `ask-questions` — Self_Critic eskaluje gdy brak wystarczających danych do paranoid (Req 8.4). Jeśli Confidence_Score ≤2 AND wymagana paranoid, używa `ask-questions` żeby zaproponować user'owi konkretne pytania zamiast zgadywać.
- `continuous-learning` — Self_Critic zasila pipeline przez Critic_History_Store. Powtarzające się findings (≥3 w 7 dniach, Req 9.1, 14.5) są proponowane do `lessons.md` przez Propose_And_Ask z `firstExampleSnippet` jako konkretny przykład (Req 14.9).

## Cross-domain checklists

Każda sekcja jest ładowana progressive disclosure (Req 4.7) — agent wczytuje TYLKO sekcje odpowiadające wykrytym Output_Type, nie wszystkie 5. Wszystkie pytania są sprawdzane wewnętrznie; raportowanie podlega kondensacji per Req 2.7 / 10.6.

### Code Output Type

Aktywuj gdy `Output_Type ∋ code` (fenced code block z whitelisted lang per Property P4: `ts, tsx, js, jsx, py, go, java, rs, cpp, kt, kts, swift, rb, sh, ps1, sql, json, yaml, yml, toml, dockerfile`). 8 pytań (Req 4.1):

1. **Edge cases** — czy null/undefined/empty/zero/negative/boundary zostały rozważone w głównej ścieżce funkcji?
2. **Error handling** — czy każda operacja IO/external ma try/catch z konkretnym typem błędu (NIE bare `catch (e)` swallowed silently)?
3. **Test coverage** — czy zmiana ma test pokrywający happy path + ≥1 sad path? Jeśli `tasks.md` ma item TDD na ten plik, czy test był pierwszy (`senior-dev.md` Skill 1)?
4. **Naming convention** — czy nazwy zmiennych/funkcji/klas są zgodne z konwencją repo (camelCase JS/TS, snake_case Python, PascalCase classes per `coding-standards.md`)?
5. **No hardcoded values** — czy URL-e, porty, timeout-y, secrety są w `.env` / config / constants, NIE inline?
6. **Surgical scope** — czy zmiana dotyka WYŁĄCZNIE plików wymaganych przez bieżące zadanie (`senior-dev.md` Skill 4 — "Touch only what you were asked to touch")?
7. **Immutability** — czy nie ma mutacji obiektów/tablic — używa się spread / `Object.assign` / `map` / `filter` zamiast `push` / `splice` (`coding-standards.md`)?
8. **Console pollution** — czy nie ma pozostawionych `console.log` / `print` / `debugger` (Req 6.1 cross-ref `senior-dev.md` Skill 3 DoD)?

Output priority: `⚠️ Risk` dla #2/#3/#5/#8 (impact wysoki, łatwo do regresji); `🔄 Could improve` dla #1/#4/#6/#7.

Cross-reference do `verification-loop`: pole `DoD pointer: zob. senior-dev.md Skill 3 — wymagane evidence: build/tests/lint` (Req 6.1, 6.2). Self_Critic NIE wykonuje DoD evidence collection.

### Spec Output Type

Aktywuj gdy `Output_Type ∋ spec` (markdown z `Requirements:`, `Acceptance Criteria:`, EARS-style klauzule WHEN/IF/WHERE/THE … SHALL …). 7 pytań (Req 4.2):

1. **EARS testability** — czy każdy `SHALL/SHOULD/MUST` ma testowalną klauzulę (WHEN / IF / WHERE … THEN …)?
2. **Glossary completeness** — czy każdy termin techniczny używany w wymaganiach ma definicję w sekcji Glossary?
3. **No vague terms** — czy nie ma `quickly`, `user-friendly`, `appropriate`, `efficient`, `optimal` bez konkretu (liczba, próg, definicja)?
4. **Positive statements** — czy wymaganie jest sformułowane pozytywnie (co system MA robić) zamiast negatywnie (czego NIE MA robić)?
5. **Round-trip property** — jeśli wymaganie dotyczy parsera/serializera, czy jest property dla `parse(format(x)) == x`?
6. **Acceptance criteria coverage** — czy każde User Story ma ≥1 acceptance criterion?
7. **No conflicting requirements** — czy żadne dwa wymagania się nie wykluczają (sprawdź pary z tym samym aktorem/zasobem)?

Output priority: `⚠️ Risk` dla #2/#3/#5/#7 (mogą prowadzić do nieimplementowalnych spec'ów); `🔄 Could improve` dla #1/#4/#6.

### Business Doc Output Type

Aktywuj gdy `Output_Type ∋ business_doc` (Amazon PR/FAQ, 6-pager, WBR/OP narrative, promo doc). 7 pytań (Req 4.3):

1. **Data-driven claims** — każde twierdzenie liczbowe ma source (link, raport, system)? Brak speculation typu "około X%"?
2. **Customer-centric framing** — dokument zaczyna od / wraca do customer impact, nie tylko internal metrics?
3. **LP alignment** — identifikowalne dla minimum 2 Leadership Principles z STAR-like evidence?
4. **Tenets are trade-offs** — każdy tenet ma formę "We prioritize X over Y" (Req 4.3 explicitly), NIE truizm typu "Quality matters"?
5. **Level calibration** — scope/impact/decision-making poziom odpowiada target level (L4=team, L5=cross-team, L6=org, L7+=multi-org)?
6. **Narrative prose** — dokument jest narracją, NIE bulletami (z wyjątkiem appendiksów / metryki)?
7. **Quantified result** — każda STAR story ma quantified result (number / percentage / dollar)?

Output priority: `⚠️ Risk` dla #1/#3/#4 (podważają wiarygodność dokumentu); `🔄 Could improve` dla #2/#5/#6/#7.

### Plan Output Type

Aktywuj gdy `Output_Type ∋ plan` (numbered list z czasownikami w infinitive, milestone'y, dependency graf, faza/krok/timeline). 7 pytań (Req 4.4):

1. **Verification per step** — każdy krok ma "how to know it worked" (test, metric, observable behavior)?
2. **Explicit dependencies** — jeśli krok B wymaga krok A, jest to wprost zaznaczone?
3. **Risks listed** — każdy phase ma listę top-3 ryzyk z mitigation?
4. **Rollback for high-risk** — zmiany w produkcji / migracje DB / security mają opis rollback procedury?
5. **Realistic timeline** — brak zero-padding (każdy krok ma buffer time), brak >5 days bez breakdown?
6. **Resource clarity** — kto wykonuje, jakie skill levels, jakie narzędzia?
7. **Communication plan** — dla planów >1 sprint — kto jest informowany kiedy?

Output priority: `⚠️ Risk` dla #1/#3/#4 (brak verification = nieweryfikowalny plan); `🔄 Could improve` dla #2/#5/#6/#7.

### Reasoning Output Type

Aktywuj gdy `Output_Type ∋ reasoning` (narratywne paragraphs >3 kroki logiczne bez kodu/specu/planu, argumentacja, decision rationale). 6 pytań (Req 4.5):

1. **Alternatives considered** — minimum 2 alternatywy zostały rozważone i odrzucone z uzasadnieniem?
2. **Explicit assumptions** — założenia są wyartykułowane jako "Assuming X..." NIE milcząco zakładane?
3. **No unverified leaps** — każde twierdzenie wynika z premiss albo cytuje source (kod, dokumentację, test)?
4. **Conclusion follows** — wniosek logicznie wynika z przedstawionego rozumowania, NIE jest dodany "z powietrza"?
5. **Counter-arguments** — minimum 1 counter-argument przedstawiony i odrzucony lub zaakceptowany jako trade-off?
6. **Confidence calibration** — jeśli reasoning opiera się na nieznanych faktach (system X, runtime Y), czy `Confidence_Score` odzwierciedla tę niepewność (≤3)?

Output priority: `⚠️ Risk` dla #2/#3/#4 (luki logiczne podważają cały reasoning); `🔄 Could improve` dla #1/#5/#6.

## Przykłady

Trzy mini-cases pokazują Critic_Block w 3 strictness levels — light, balanced, paranoid — dla różnych Output_Types.

### Przykład 1 — Light (code, prosta refaktoryzacja)

**Kontekst:** user prosi o zmianę nazwy zmiennej `userName` → `username` w pliku `src/auth/profile.ts`. Wszystkie referencje zaktualizowane przez `semanticRename`.

**Critic_Block (light):**

```markdown
---

## 🔍 Self-Critic Review

**Sense check:** Zmiana nazwy zmiennej zgodna z konwencją camelCase repo (Req 4.1 #4); semantic rename pokrył wszystkie 4 referencje. Output_Type: code; surgical scope OK.

**Correctness:** ✅ Strength — zmiana jest atomowa, nie dotyka logiki, nie wymaga testów (rename-only refactor). Type-checker zwalida zgodność.

**Confidence:** 4/5 — runtime evidence (test PASS) podniosłoby do 5; bez uruchomienia tsc Confidence MAX 4 per Req 7.4.
```

### Przykład 2 — Balanced (spec, nowe wymaganie)

**Kontekst:** user dodał wymaganie do `requirements.md` o auto-skalowanie throttling-u API.

**Critic_Block (balanced):**

```markdown
---

## 🔍 Self-Critic Review

**Sense check:** Wymaganie odpowiada User Story #3 (rate limiting); użyte EARS klauzule WHEN/THE.

**Correctness:**
- ✅ Strength — klauzula WHEN/THE testowalna; wartości progowe (1000 req/s) konkretne.
- ⚠️ Risk — termin "auto-scaling" NIE ma definicji w Glossary (pyt. #2 spec checklist); różne zespoły mogą interpretować inaczej (HPA Kubernetes vs custom backoff).

**Gaps & edge cases:**
- 🔄 Could improve — brak acceptance criterion dla case'u burst > threshold (pyt. #6).
- 🔄 Could improve — brak round-trip property dla serializacji rate-limit config (pyt. #5).

**Quality level:** Spec-grade adequate dla draftu, wymaga 2 dopisków przed implementation phase.

**Alternative considered:** Token bucket vs sliding window — design.md powinien wskazać który (rationale w `🔄 Could improve` #2).

**Confidence:** 3/5 — założenia o "auto-scaling" niezweryfikowane; potrzebny review z infra team (`What I would need to raise confidence:` definicja terminu w Glossary, decyzja o algorytmie).
```

### Przykład 3 — Paranoid (code, High_Risk_Context — zmiana w `.github/workflows/deploy.yml`)

**Kontekst:** user prosi o dodanie nowego stage `deploy-staging` do workflow. Hook `self-critic-high-risk-gate` wykrył ścieżkę `.github/workflows/**` → wymusił `paranoid`. User wpisał `#critic-light` — tag zignorowany per Req 1.5, 3.10.

**Critic_Block (paranoid):**

```markdown
---

## 🔍 Self-Critic Review

**Strictness escalated to paranoid:** edits to `.github/workflows/deploy.yml` (High_Risk_Context per design §3.4). User tag `#critic-light` zignorowany — High_Risk dominuje override (Property P3, Req 1.5).

**Sense check:** Stage `deploy-staging` używa `secrets.STAGING_TOKEN` przez `${{ secrets.* }}` — poprawne dla GitHub Actions; needs: `[build, test]` zachowuje zależność.

**Correctness:**
- ✅ Strength — secret reference przez `${{ secrets.STAGING_TOKEN }}` (NIE inline value); needs poprawne; matrix strategy spójna z istniejącymi stage'ami.
- ⚠️ Risk — brak `if: github.ref == 'refs/heads/main'` — staging odpali się też dla feature branchy (pyt. #1 plan checklist: explicit dependencies; pyt. #4 plan: rollback brak).
- ⚠️ Risk — secret `STAGING_TOKEN` nie jest jeszcze zdefiniowany w repo Settings (sprawdzone: brak w workflow `secrets:` outputs). Stage zfailuje na pierwszym uruchomieniu.

**Gaps & edge cases:**
- 🔄 Could improve — dodać `concurrency: deploy-staging` żeby uniknąć race przy szybkich pushach (pyt. #5 plan).
- 🔄 Could improve — `timeout-minutes: 30` żeby workflow nie wisiał wiecznie.

**Quality level:** Production-grade po naprawie 2 Risk; obecny stan blokuje deploy.

**Alternative considered:** GitHub Environments z required reviewers vs simple stage — environments dają audit trail i manual approval. Trade-off: complexity vs governance. Dla MVP simple stage OK, environments do dodania w V1.1.

**Counter-arguments (co powiedziałby senior dev L7):**
- "Brak rollback procedury — jeśli staging deploy się zfailuje w połowie, jak wracamy?" — Trafne. Rollback przez re-run poprzedniego workflow OK dla idempotent infrastrutury, ale jeśli stage robi DB migration to za mało.
- "Czemu nie używasz `actions/deploy-pages@v3` zamiast custom?" — Bo custom workflow daje kontrolę nad order'em (build → test → deploy) i pre-deploy smoke checks. Trade-off: maintenance vs control.

**Risks if shipped as-is:**
- 🛑 Brak `if: github.ref == 'refs/heads/main'` → każdy push do feature/* odpali staging deploy, zużyje secrets quota i zaśmieci staging env.
- 🛑 Brak `STAGING_TOKEN` w repo Settings → pierwszy run zfailuje, zostawi staging w niespójnym stanie.

**DoD pointer:** zob. `senior-dev.md` Skill 3 — wymagane evidence: workflow lint (`actionlint`), dry-run preview, `STAGING_TOKEN` set in repo Settings przed mergiem.

**verification-loop owns runtime checks:** Self-Critic checked structural correctness pre-run; `actionlint` + workflow dry-run są w verification-loop scope.

**Confidence:** 3/5 — założenia o zachowaniu `actions/checkout@v4` w nowym kontekście niezweryfikowane (`What I would need to raise confidence:` actionlint output, dry-run preview, potwierdzenie że `STAGING_TOKEN` jest dodany).

🛑 **Recommend pause for user review before proceeding** (Confidence < 4 AND High_Risk_Context per Req 7.5).
```

### Przykład 4 — No-concerns shortcut (Req 2.6)

**Kontekst:** user prosi o dopisanie typo-fix w README.md (literówka "configruation" → "configuration"). Auto_Fixable_Issue (typo w prozie) → applied silently per Req 5.2.

**Critic_Block:**

```markdown
---

## 🔍 Self-Critic Review

✅ Auto-fixed: typo "configruation" → "configuration" (line 23, README.md prose section).

Looks solid — no concerns at strictness=balanced.

**Confidence:** 5/5 — change is in prose only (NIE w code block ani config-file path); P4 invariant satisfied.
```

## Anty-wzorce

NIE rób tych rzeczy. Każda jest naruszeniem konkretnego Requirement i podważa cały meta-warstwę jakości.

- **Pomijanie Critic_Block dla nietrywialnych odpowiedzi z powodu "wygody".** Triviality_Detector ma deterministyczne reguły (Req 13.1) — jeśli odpowiedź spełnia warunki nietrywialności, Critic_Block jest WYMAGANY. Jeśli wydaje się "nadmierny", to znaczy że strictness powinien być `light`, NIE że pomijasz.

- **Inflowanie Confidence_Score do 5 bez runtime evidence.** Req 7.4 explicitly: bez uruchomienia build/test Confidence MAX 4. Confidence=5 wymaga widocznego logu z PASS w odpowiedzi. Jeśli "kod wydaje się oczywiście poprawny" — to nadal MAX 4.

- **Auto-fixing kodu (Property P4 violation).** Req 5.3, 5.4: Self_Critic NIGDY nie modyfikuje fragmentów wewnątrz `` ```<lang>`` ` block ani plików konfiguracyjnych runtime. Wszystkie code-level findings są Propose_And_Ask. PBT P4 testuje byte-equality blocked spans — naruszenie = bug.

- **Generowanie sztucznych findings żeby wypełnić paranoid.** Req 2.6: `Looks solid — no concerns at strictness=<level>` jest dozwolone w light/balanced. W paranoid wymagana minimum 1 pozycja w `Risks if shipped as-is` LUB `Could improve` (Req 3.5) — ale to MA być realny finding, NIE wymyślony pretextually. Jeśli nie ma realnego ryzyka, agent SHALL wygenerować Critic_Block ponownie w niższym strictness (zamiast wymyślać).

- **Duplikowanie DoD evidence collection (`senior-dev.md` Skill 3).** Req 6.1: Self_Critic NIE powtarza build/tests/lint logs. Zamiast tego cytuje `DoD pointer: zob. senior-dev.md Skill 3`. DoD evidence jest w domenie senior-dev hooków (`senior-dev-dod-gate`, `senior-dev-dod-reminder`).

- **Pomijanie High_Risk_Context na podstawie własnej oceny ryzyka.** Req 8.2 explicitly: pattern matching na ścieżce jest źródłem prawdy, NIE ocena agenta. Argumentacja "ta konkretna zmiana w `.github/workflows/` jest mała-ryzyko" jest blokowana — paranoid odpala się niezależnie.

- **Zapisywanie Critic_Block findings do trwałego pliku poza `lessons.md`.** Req 11.5: feedback jest transient. Tylko Critic_History_Store (znormalizowane fingerprinty, NIE pełne treści) i ewentualne wpisy w `lessons.md` po zatwierdzeniu przez usera. Brak audit logu treści odpowiedzi.

- **Auto-zapis do `lessons.md` po wykryciu 3 powtórzeń.** Req 9.3: propozycja tylko, użytkownik decyduje. Self_Critic dołącza do Critic_Block `🔄 Could improve: propose lesson learned` z `firstExampleSnippet` — ale `fs_append` do `lessons.md` wykonuje user (lub agent po zatwierdzeniu).

- **Cross-language pollution w Triviality_Detector verb whitelist.** Req 13.8 explicitly: NIGDY nie kombinować końcówek z różnych języków w jeden regex. Polskie `-uje` mogłoby false-positive matchować angielskie "argue" — language detection MUSI poprzedzać wybór whitelisty.

- **Ignorowanie `paranoid` floor z config.** Req 12.5: jeśli `.kiro/settings/self-critic.json` ma `defaultStrictness: "paranoid"`, override `#critic-light` w wiadomości usera jest blokowany w stronę "weakening" (dozwolony tylko "strengthening").
