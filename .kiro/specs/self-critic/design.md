# Design Document — Self Critic

> **Source of truth:** wszystkie odwołania do wymagań mają formę `Req X.Y` i odsyłają do `requirements.md`. Ten dokument NIE duplikuje treści wymagań — opisuje **jak** je spełnić.

> **Implementation runtime decision:** Wszystkie pseudokod fragmenty w sekcjach §3-§4 są **agnostic** — używają Python-like syntaxu dla czytelności, ale są portable do dowolnego runtime'u. Decyzja runtime (TypeScript/Node.js vs Python vs Go vs Rust) jest podejmowana w fazie tasks per pilot projekt. Domyślna rekomendacja dla pierwszego pilota (Kiro Power Agent self-hosting): **TypeScript / Node.js** ze względu na zgodność z `.kiro/scripts/` ekosystemem i dostępność `fast-check` dla PBT. Wybrane języki dla każdego pilota: zob. tasks.md "Notes — Implementation runtime".

---

## Overview

Self_Critic to **always-on meta-warstwa jakości** ekosystemu Kiro Power Agent (Req cały dokument). Architektonicznie składa się z **6 artefaktów** + **3 integracji ekosystemowych**, ułożonych jako pipeline odpalany przed zwróceniem każdej odpowiedzi agenta:

| # | Artefakt | Ścieżka | Rola |
|---|---|---|---|
| 1 | Steering | `.kiro/steering/self-critic.md` | Kontrakt zachowania, embedded defaults, mapowanie do reszty ekosystemu (Req 6.3, 12.4) |
| 2 | Skill | `.kiro/skills/self-critic/SKILL.md` | 5 progresywnie ładowanych checklist per Output_Type (Req 4.1-4.5, 4.7) |
| 3 | Hook | `.kiro/hooks/self-critic-pre-response.kiro.hook` | `agentStop` nudge — przypomnienie o Critic_Block (Req 8.1, 8.3) |
| 4 | Hook | `.kiro/hooks/self-critic-high-risk-gate.kiro.hook` | `preToolUse` na write+shell — paranoid wymuszony dla High_Risk_Context (Req 8.2, 8.4) |
| 5 | Config | `.kiro/settings/self-critic.json` | Per-projekt overrides z fallback na embedded defaults (Req 12.1-12.5) |
| 6 | Storage | `.kiro/knowledge/critic-history.jsonl` (+ archiwa) | Append-only fingerprinty findings dla Continuous_Learning_Pipeline (Req 14.1-14.14) |

Integracje ekosystemowe (Req 9.5, Holistic_Integration_Protocol):
- aktualizacja `.kiro/steering/skill-activation-map.md` (mapowanie file pattern → skill `self-critic`)
- aktualizacja `.kiro/steering/index.md` (entry w sekcji "Always" lub "Manual Commands")
- POC entry w `.kiro/knowledge/lessons.md` (Property P8 completeness)

### 1.1 Component Diagram

```mermaid
flowchart TD
    UM[User Message] --> SC{Self_Critic Pipeline}

    SC --> TD[Triviality_Detector<br/>Req 13]
    SC --> SR[Strictness_Resolver<br/>Req 3]
    SC --> OTC[Output_Type_Classifier<br/>Req 1.6, 1.7]
    SC --> HRD[High_Risk_Detector<br/>Req 1.5, 12.2]

    TD --> DEC{decyzja:<br/>skip / level}
    SR --> DEC
    OTC --> DEC
    HRD --> DEC

    DEC -- skip --> SKIP[HTML comment per Req 11.1<br/>brak Critic_Block]
    DEC -- generate --> CDC[Critic_Domain_Checklist<br/>Req 4 — load on-demand]

    CDC --> CBG[Critic_Block_Generator<br/>Req 2 — format per level]
    CBG --> COND[Condensation Algorithm<br/>Req 2.7, 10.6 — cap findings]
    COND --> AFW[Auto-Fix Whitelist<br/>Req 5.2 — apply or propose]

    AFW --> RESP[Response with Critic_Block]
    AFW --> CHS[Critic_History_Store<br/>append-only JSONL<br/>Req 14]

    CHS --> CLP[Continuous_Learning_Pipeline<br/>≥3 in 7d → propose lesson<br/>Req 9, P11]
    CLP -. propose only, no auto-write .-> LM[lessons.md]

    SKIP --> RESP

    HOOK1[Hook agentStop<br/>self-critic-pre-response] -. nudge .-> SC
    HOOK2[Hook preToolUse<br/>self-critic-high-risk-gate] -. force paranoid .-> HRD

    CFG[(.kiro/settings/<br/>self-critic.json)] -. read once per turn .-> SR
    CFG -. additionalHighRiskPaths .-> HRD
    CFG -. archiveSizeMonitoring .-> CHS

    style HRD fill:#fee,stroke:#c33
    style CHS fill:#eef,stroke:#338
    style CLP fill:#efe,stroke:#383
```

### 1.2 Granice systemu (czego Self_Critic NIE robi)

Per Req 6.1, 6.2, 6.3, 6.4 — Self_Critic NIE duplikuje:
- **DoD evidence collection** (build/test/lint logs po zmianach kodu) — to robi `senior-dev.md` Skill 3 + hook `senior-dev-dod-gate.kiro.hook`. Self_Critic w Output_Type=`code` cytuje pointer: "DoD pointer: zob. senior-dev.md Skill 3" (Req 6.1).
- **Runtime verification** (uruchomienie testów, build) — to robi `verification-loop` skill + hook `senior-dev-dod-reminder.kiro.hook`. Self_Critic dodaje notę: "verification-loop owns runtime checks; Self-Critic checks structural correctness pre-run" (Req 6.2).
- **Security audit od zera** — Self_Critic aktywuje `security-review` skill jako sub-tool i cytuje wynik (Req 6.4, 6.5).
- **TDD enforcement** — to robi hook `tdd-guard.json`. Self_Critic w `code` checkliscie sprawdza obecność testu, ale nie wymusza red-green sekwencji.

---

## Architecture

### 2.1 Punkty wpięcia w cykl życia odpowiedzi

| Faza | Trigger | Komponent |
|---|---|---|
| Przed wykonaniem write/shell na High_Risk path | preToolUse | hook `self-critic-high-risk-gate` → ustawia `force_paranoid` flag |
| Generowanie odpowiedzi | (ręcznie przez agenta zgodnie ze steering kontraktem) | pipeline z 1.1 |
| Po zakończeniu sesji | agentStop | hook `self-critic-pre-response` → nudge |

Self_Critic NIE jest fizyczną biblioteką uruchamianą jako proces — to **kontrakt zachowania zaszyty w steering + skill** plus 2 hooki egzekwujące. Implementacja "pipeline" istnieje wyłącznie w warstwie LLM reasoning agenta sterowanym przez steering. Wszystkie deterministyczne klasyfikatory (Triviality_Detector, Strictness_Resolver, normalize finding) są spisane jako pseudokod w tym design document — agent SHALL replikować ich logikę krok po kroku (Req 13.5 explicitly: "deterministyczna funkcja `classify()` bez żadnych LLM-based prompt evaluations").

### 2.2 Sekwencja per turn

```
1. Pre-classification (deterministyczna, ~50 ms equivalent reasoning):
   a. Output_Type_Classifier(response_draft) → Set<Output_Type>     (Req 1.6, 1.7)
   b. High_Risk_Detector(file_paths, content) → bool                  (Req 1.5)
   c. Triviality_Detector(response_draft, execution_log) → bool       (Req 13)
   d. Strictness_Resolver(High_Risk, override_tag, config, default)
      → Strictness_Level                                                (Req 3.1-3.10)

2. Decision:
   - if Triviality_Detector=true AND not High_Risk AND tag != #critic*
     → skip + HTML comment per Req 11.1
   - else → generate Critic_Block at resolved Strictness_Level

3. Critic_Domain_Checklist load:
   - load checklist sections from skill `self-critic` for each Output_Type in Set
     (progressive disclosure per Req 4.7 — only relevant sections)

4. Internal evaluation (silent — agent sprawdza wszystkie pytania checklisty):
   - generate raw findings list

5. Critic_Block_Generator:
   - format per Strictness_Level (Req 2.2-2.4)
   - condense findings if > limit (Req 2.7, 10.6)
   - render in user language (Req 2.8)

6. Auto-fix decision:
   - for each finding, check if it matches Auto_Fixable_Issue whitelist
     (Req 5.2) AND fragment is NOT inside ```<lang>``` block (Req 5.3, P4)
     AND NOT inside Req 5.4 config-file path
   - if all 3 conditions → apply silently, mark "✅ Auto-fixed"
   - else → place in 🔄 Could improve as Propose_And_Ask

7. Critic_History_Store append:
   - for each ⚠️ Risk and 🔄 Could improve:
     normalize_finding(...) → fingerprint → append JSONL line (Req 14.2)

8. Continuous_Learning_Pipeline check (Req 9.1):
   - count records with same fingerprint in last 7 days
   - if ≥ 3 AND lessons.md doesn't have matching entry yet:
     append "🔄 Could improve: propose lesson learned" to Critic_Block
     with firstExampleSnippet from earliest record (Req 14.9, P11)

9. Render final response: main content + Critic_Block (or skip + HTML comment)
```

---

## Components and Interfaces

### 3.1 Triviality_Detector — pseudokod

Implementuje Req 13 jako **rule-based kaskada** (Req 13.5 zakazuje LLM-based evaluation). Pseudokod jako kontrakt dla agenta — wszystkie podkroki muszą być wykonywalne mechanicznie z wejścia.

```python
def classify_triviality(response_content: str, execution_log: list[dict]) -> Literal["trivial", "non_trivial"]:
    """
    Returns 'trivial' or 'non_trivial' deterministically based on Req 13.1 rules a-d.
    Cascade order is fixed (Req 13.3): a → b → c → d. First failing condition returns 'non_trivial'.
    """
    try:
        # ── (a) word count ≤ 60 after stripped markdown ────────────────────
        plain = strip_markdown(response_content)        # remove **, _, ```, ##, []()
        word_count = len(plain.split())
        if word_count > 60:
            return "non_trivial"

        # ── (b) no fenced code block with whitelisted lang ─────────────────
        # Whitelist synced with Property P4 (Req 13.4)
        CODE_LANGS = {"ts","tsx","js","jsx","py","go","java","rs","cpp","kt","kts",
                      "swift","rb","sh","ps1","sql","json","yaml","yml","toml","dockerfile"}
        for fence in re.finditer(r"```(\w+)", response_content, re.IGNORECASE):
            if fence.group(1).lower() in CODE_LANGS:
                return "non_trivial"

        # ── (c) no file modification this turn ─────────────────────────────
        WRITE_TOOLS = {"fs_write", "fs_append", "str_replace", "smartRelocate"}
        for entry in execution_log:
            if entry.get("tool") in WRITE_TOOLS:
                return "non_trivial"

        # ── (d) ≤ 1 KROK_LOGICZNY ──────────────────────────────────────────
        lang = detect_language(response_content)        # 'pl'|'en'|'de'|...|'unknown'
        sentences = split_sentences(plain)              # split on .!?; (preserve quoted)
        krok_count = 0
        for s in sentences:
            tokens = s.split()
            if len(tokens) < 4:                          # Req 13.1.d minimum 4 słowa
                continue
            if matches_any(tokens, lang):                # d.i OR d.ii OR d.iii
                krok_count += 1
                if krok_count > 1:
                    return "non_trivial"

        return "trivial"

    except Exception:
        # Req 13.6 fail-safe — malformed markdown / parse error → non_trivial
        emit_html_comment("self-critic: triviality parse error, defaulting to non_trivial")
        return "non_trivial"


def matches_any(tokens: list[str], lang: str) -> bool:
    """
    Req 13.1.d.i / d.ii / d.iii — verb whitelist OR inflexion suffix OR config fallback.
    Active regex is selected per detected language (Req 13.8, 13.9).
    """
    text = " ".join(tokens).lower()

    # d.i — multilingual verb whitelist (case-insensitive, word boundaries)
    VERB_WHITELIST = {
        "pl": r"\b(jest|są|ma|mają|robi|robią|zwraca|zwracają|tworzy|tworzą|usuwa|usuwają|aktualizuje|dodaje|zmienia|wymaga|musi|powinien|wystarczy|wynika|implikuje|oznacza)\b",
        "en": r"\b(is|are|has|have|does|do|returns|creates|removes|updates|adds|changes|requires|must|should|implies|means)\b",
        "de": r"\b(ist|sind|hat|haben|macht|machen|gibt|geben|erzeugt|braucht|muss|sollte|bedeutet)\b",
        "es": r"\b(es|son|tiene|tienen|hace|hacen|devuelve|crea|elimina|actualiza|requiere|debe|significa)\b",
        "fr": r"\b(est|sont|a|ont|fait|font|retourne|crée|supprime|met|change|nécessite|doit|signifie)\b",
        "it": r"\b(è|sono|ha|hanno|fa|fanno|restituisce|crea|rimuove|aggiorna|cambia|richiede|deve|significa)\b",
        "cs": r"\b(je|jsou|má|mají|dělá|dělají|vrací|vytváří|odstraňuje|aktualizuje|vyžaduje|musí|znamená)\b",
        "pt": r"\b(é|são|tem|têm|faz|fazem|retorna|cria|remove|atualiza|muda|requer|deve|significa)\b",
    }
    # d.ii — inflexion suffix (≥3 char stem)
    SUFFIX_REGEX = {
        "pl": r"\w{3,}(uje|ują|ujemy|ujecie|ujesz)\b",
        "en": r"\w{3,}(ies|ied|ing)\b",        # bare 's' dropped — false-positive risk z rzeczownikami
        "de": r"\w{3,}(en|et|ert|ieren)\b",
        "es": r"\w{3,}(amos|emos|imos|aron|ieron)\b",
        "fr": r"\w{3,}(aient|ions|ent|issent)\b",
        "it": r"\w{3,}(iamo|iate|ate|isce)\b",
        "cs": r"\w{3,}(ujeme|ujete|uje|ují)\b",
        "pt": r"\w{3,}(amos|emos|imos|aram|eram|ção)\b",
    }
    if lang in VERB_WHITELIST:
        if re.search(VERB_WHITELIST[lang], text, re.IGNORECASE): return True   # d.i
        if re.search(SUFFIX_REGEX[lang],  text, re.IGNORECASE): return True   # d.ii
        return False

    # Lang spoza 8-language whitelist (Req 13.10) — auto-fallback do d.iii
    # niezależnie od config (bezpieczny default)
    if lang == "unknown" or read_config().get("tokenLooksLikeAction", False):
        return any(len(t) >= 3 and t.isalnum() for t in tokens)               # d.iii
    return False


def detect_language(text: str) -> str:
    """
    Req 13.11 — fail-safe to 'unknown' on ambiguous/missing input.
    Real implementation can use langid / cld3 / heuristic; for unit testing,
    inject deterministic stub.
    """
    if not text or len(text.strip()) < 2:
        return "unknown"
    # Use existing language auto-detect from style.md (heuristic on diacritics + common words)
    candidates = score_languages(text, supported={"pl","en","de","es","fr","it","cs","pt"})
    if not candidates or candidates[0].score < 0.6:
        return "unknown"
    return candidates[0].lang
```

**Determinism guarantees (P9):**
- `strip_markdown`, `split_sentences` są pure functions na string.
- `re.finditer` deterministyczne dla danego regex.
- `read_config()` cache-owane na turę — czytane raz, używane wielokrotnie.
- `detect_language` ma fixed snapshot bibliotek/ heuristyk (unit testy injectują stub).

### 3.2 Critic_Block — format templates per Strictness_Level

#### 3.2.1 Light (Req 3.2 + Req 2.2)

```markdown
---

## 🔍 Self-Critic Review

**Sense check:** [1-2 zdania — czy odpowiedź odnosi się do tego co user chciał]

**Correctness:** [1-2 zdania — czy główna teza/zmiana wygląda prawidłowo]

**Confidence:** N/5
```

Pola: `Sense check`, `Correctness`, `Confidence`. Limit findings: maksymalnie 8 ✅/⚠️/🔄 łącznie (Req 2.7), zwykle 0-2 dla `light`. Token budget: ≤200 (Req 10.1).

#### 3.2.2 Balanced (Req 3.3 + Req 2.3) — domyślny

```markdown
---

## 🔍 Self-Critic Review

**Sense check:** ...

**Correctness:** ...

**Gaps & edge cases:**
- ⚠️ Risk: <konkret>
- 🔄 Could improve: <konkret z fragmentem proponowanego kodu/tekstu>

**Quality level:** [krótka ocena — np. "production-ready / draft / proof-of-concept"]

**Alternative considered:** [1 alternatywa, dlaczego odrzucona]

**Confidence:** N/5
```

Limit findings: ≤8 łącznie. Token budget: ≤400 (Req 10.2).

#### 3.2.3 Paranoid (Req 3.4, 3.5 + Req 2.4)

```markdown
---

## 🔍 Self-Critic Review

[opcjonalna pierwsza linia — jedno z:]
[Strictness escalated to paranoid: <powód>]                       (Req 11.2)
[Strictness: paranoid (forced by #critic-paranoid)]                (Req 11.3)
[Override #no-critic odrzucony — wysokie ryzyko (...)]             (Req 6.7)

**Sense check:** ...

**Correctness:** ...

**Gaps & edge cases:**
- ⚠️ Risk: ...
- 🔄 Could improve: ...

**Quality level:** ...

**Alternative considered:** ...

**Counter-arguments:** [co powiedziałby senior dev L7 oglądając tę odpowiedź — minimum 1 punkt]

**Risks if shipped as-is:**
- ⚠️ <ryzyko 1 + impact + mitigation>
- ⚠️ <ryzyko 2 + impact + mitigation>
[Req 3.5 wymaga MIN 1 wpis tu LUB w Could improve — fail = regenerate przed zwrotem do usera]

**Confidence:** N/5

[opcjonalnie:] 🛑 Recommend pause for user review before proceeding   (Req 7.5 jeśli High_Risk + Confidence < 4)
```

Limit findings: ≤12 łącznie (Req 2.7 wyjątek). Token budget: ≤700 (Req 10.3).

#### 3.2.4 No-concerns shortcut (Req 2.6)

Jeśli wszystkie checklist sections produkują zero findings:

```markdown
---

## 🔍 Self-Critic Review

Looks solid — no concerns at strictness=<level>

**Confidence:** N/5
```

To jest **dozwolone i preferowane** (Req 2.6 explicitly: "zamiast wymuszania sztucznych findings"). Wyjątek: w `paranoid` Req 3.5 wymaga ≥1 wpis w Risks lub Could improve — agent nie może użyć shortcut, nawet jeśli "wszystko wygląda OK". Jeśli agent uważa że nie ma ryzyk w paranoid, MUSI wpisać minimum jedno `🔄 Could improve: <plausible improvement>` (np. "Add property test verifying edge case X"); to jest świadomy tax za paranoid level.

#### 3.2.5 Algorytm kondensacji (Req 2.7 + 10.6)

Gdy raw findings > limit (8 dla `light`/`balanced`, 12 dla `paranoid`):

```python
def condense_findings(raw: list[Finding], strictness: str) -> list[Finding]:
    cap = {"light": 8, "balanced": 8, "paranoid": 12}[strictness]

    # Priorytety wg Req 2.7
    risks = sorted([f for f in raw if f.kind == "risk"], key=lambda f: -f.severity)
    improves = sorted([f for f in raw if f.kind == "could_improve"], key=lambda f: -f.impact)
    strengths = sorted([f for f in raw if f.kind == "strength"], key=lambda f: -f.relevance)

    # Algorithm: top severity Risks → top impact Could improve → top relevance Strength
    # Token check (Req 10.6 — second cap): jeśli i tak przepełni token budget,
    # tnij do top-1 z każdej kategorii + nota o pominięciu reszty.
    ordered = risks + improves + strengths
    if len(ordered) <= cap and tokenize(render(ordered, strictness)) <= TOKEN_LIMITS[strictness]:
        return ordered

    # Path A — over count, under tokens: keep first `cap`, add note
    if tokenize(render(ordered[:cap], strictness)) <= TOKEN_LIMITS[strictness]:
        omitted = len(ordered) - cap
        return ordered[:cap] + [Finding.note(f"<{omitted} additional findings condensed — increase strictness to see all>")]

    # Path B — over tokens: top-1 per kind + note
    keep = (risks[:1] + improves[:1] + strengths[:1])
    omitted = len(ordered) - len(keep)
    return keep + [Finding.note(f"<{omitted} additional findings condensed — increase strictness to see all>")]
```

Token limit checks używają tokenizer-agnostic estymatora (np. `len(text) / 4` jako proxy ~1 token per 4 chars), zweryfikowane podczas Token_Budget_Calibration (sekcja 14).

### 3.3 Strictness_Resolver — algorytm precedencji

Kaskada precedencji per Req 3.6, 3.7, 3.10, 12.5:

```python
STRICTNESS_ORDER = {"light": 1, "balanced": 2, "paranoid": 3}

def resolve_strictness(
    file_context: FileContext,
    user_message: str,
    config: dict,
    high_risk_detector_failed: bool = False,
) -> tuple[str, list[str]]:
    """
    Returns (resolved_level, notes_for_critic_block).
    Cascade priority (highest wins):
      1. High_Risk_Context → paranoid (Req 1.5, 3.10)
      2. user override tag (#critic-paranoid > #critic-balanced > #critic-light) (Req 3.6, 3.7)
      3. config.defaultStrictness (Req 3.8)
      4. embedded default 'balanced' (Req 3.1)

    Floor: config 'paranoid' blocks weakening tags (Req 12.5).
    Graceful degradation: HRD failure → keep current resolved level + warning (Req 3.11).
    """
    notes = []

    # ── Step 1: High_Risk detection ──────────────────────────────
    high_risk = False
    if not high_risk_detector_failed:
        try:
            high_risk = detect_high_risk_context(file_context, config)
        except Exception as e:
            notes.append(f"High_Risk detection failed: {e!s}; using current strictness")
            high_risk_detector_failed = True

    # ── Step 2: parse user override tags (Req 3.6 word-boundary, case-insensitive) ──
    tags_present = parse_strictness_tags(user_message, disabled=config.get("disabledTags", []))
    # tags_present is a list ⊆ {"light","balanced","paranoid"} (Req 3.7)
    user_max = max(tags_present, key=lambda t: STRICTNESS_ORDER[t]) if tags_present else None

    if len(tags_present) > 1:
        notes.append(f"Multiple strictness tags ({tags_present}); chose '{user_max}' (highest)")

    # ── Step 3: config default ──────────────────────────────────
    cfg_default = config.get("defaultStrictness")
    if cfg_default not in {"light", "balanced", "paranoid"}:
        if cfg_default is not None:
            notes.append(f"Config defaultStrictness={cfg_default!r} invalid; falling back to 'balanced'")
        cfg_default = "balanced"

    # ── Step 4: compose ────────────────────────────────────────
    candidates = []
    if high_risk:
        candidates.append(("high_risk", "paranoid"))
    if user_max:
        candidates.append(("user_tag", user_max))
    candidates.append(("config", cfg_default))

    # Floor (Req 12.5): config 'paranoid' floor — block weakening
    if cfg_default == "paranoid" and user_max in {"light", "balanced"}:
        notes.append(f"Config defaultStrictness='paranoid'; ignoring weakening tag #critic-{user_max}")
        user_max = None
        candidates = [c for c in candidates if c[0] != "user_tag"]

    # Pick highest level among candidates
    resolved = max(candidates, key=lambda c: STRICTNESS_ORDER[c[1]])
    return resolved[1], notes


def parse_strictness_tags(msg: str, disabled: list[str]) -> list[str]:
    """
    Req 3.6 — word-boundary, case-insensitive, jako osobny token.
    Disabled tags (Req 12.2 disabledTags) są ignorowane.
    """
    pattern = re.compile(r"(?:^|\s)#critic-(light|balanced|paranoid)(?=\s|$)", re.IGNORECASE)
    found = {m.group(1).lower() for m in pattern.finditer(msg)}
    return [t for t in found if f"#critic-{t}" not in disabled]
```

Edge cases:
- Brak tagów + brak config + brak High_Risk → `balanced` (Req 3.1).
- Conflict: `#critic-light #critic-paranoid` w jednej wiadomości → `paranoid` z notką (Req 3.7).
- Config `paranoid` + user `#critic-light` → `paranoid` z notką (Req 12.5).
- Config invalid JSON → embedded defaults + warning HTML comment per Req 12.3.
- HRD throws → keep current + warning w Critic_Block per Req 3.11.

### 3.4 High_Risk_Detector — patterns + content heuristics

Pattern matching jest źródłem prawdy (Req 8.2 explicitly). Listy bazowe pochodzą z `senior-dev.md` Skill 9 "Wymaga potwierdzenia". Merge z `additionalHighRiskPaths` z config (Req 12.2).

```python
# Embedded defaults — bazowy zestaw z senior-dev.md Skill 9
DEFAULT_HIGH_RISK_GLOBS = [
    # Production / deployment configs
    ".github/workflows/**",
    ".github/**/*.yml",
    "**/Dockerfile*",
    "**/docker-compose*.yml",
    "**/docker-compose*.yaml",
    "**/k8s/**",
    "**/kubernetes/**",
    "**/helm/**",
    "**/terraform/**",
    "**/*.tf",
    "**/*.tfvars",
    "**/pulumi/**",

    # Database migrations & schema
    "**/migrations/**",
    "**/migrate/**",
    "**/prisma/schema.prisma",
    "**/db/schema.sql",
    "**/alembic/versions/**",

    # Secrets / env / credentials
    "**/.env",
    "**/.env.local",
    "**/.env.production",
    "**/.env.staging",
    "**/credentials.json",
    "**/secrets/**",

    # Auth / RBAC / security-critical
    "**/auth/**",
    "**/rbac/**",
    "**/permissions/**",
    "**/security/**",
    "**/middleware/auth*",

    # Kiro infrastructure
    ".kiro/settings/mcp.json",
    ".kiro/hooks/**",

    # Package manifest changes (supply-chain)
    "**/package.json",
    "**/pnpm-lock.yaml",
    "**/yarn.lock",
    "**/Cargo.toml",
    "**/Cargo.lock",
    "**/go.mod",
    "**/go.sum",
    "**/requirements*.txt",
    "**/pyproject.toml",
    "**/poetry.lock",
]

# Content heuristics — apply to file contents regardless of path
DEFAULT_HIGH_RISK_CONTENT_PATTERNS = [
    r"(?i)\b(DROP|TRUNCATE|DELETE\s+FROM)\b\s+\w+",            # destructive SQL
    r"(?i)\bgrant\s+(all|admin)\b",                              # privilege escalation
    r"(?i)\brm\s+-rf\b",                                         # destructive shell
    r"(?i)private[_-]?key|secret[_-]?key|api[_-]?key\s*[:=]",   # secret-looking literals
    r"(?i)\btoken\s*[:=]\s*['\"][a-z0-9]{20,}['\"]",             # hard-coded tokens
    r"(?i)\bsudo\b",                                             # privileged commands in shell scripts
]

def detect_high_risk_context(ctx: FileContext, config: dict) -> bool:
    """
    Returns True iff ANY of:
      a) modified path matches DEFAULT_HIGH_RISK_GLOBS ∪ config.additionalHighRiskPaths
      b) modified content (diff) contains any DEFAULT_HIGH_RISK_CONTENT_PATTERNS
      c) tool execution touches shell write to a system directory (/etc, /usr, C:\Windows, etc.)
    """
    additional = config.get("additionalHighRiskPaths", [])
    all_globs = DEFAULT_HIGH_RISK_GLOBS + additional

    # (a) path-based
    for path in ctx.modified_paths:
        for glob_pat in all_globs:
            if fnmatch_glob(path, glob_pat):
                return True

    # (b) content-based — only on actual diff to avoid false-positives on read-only access
    for diff in ctx.diffs:
        for pat in DEFAULT_HIGH_RISK_CONTENT_PATTERNS:
            if re.search(pat, diff.added_text or ""):
                return True

    # (c) shell tool with system path target
    SYSTEM_PATHS = ("/etc/", "/usr/", "/var/", "/sbin/", "C:\\Windows\\", "C:\\Program Files\\")
    for cmd in ctx.shell_commands:
        if any(sp in cmd for sp in SYSTEM_PATHS):
            return True

    return False
```

Reguła `paranoid jest wymuszony niezależnie od oszacowania faktycznego ryzyka pojedynczej zmiany` (Req 8.2) — agent NIE ma uprawnień do "ja oceniam że ta konkretna zmiana w `.github/workflows/` jest mała-ryzyko, więc pominę paranoid". Pattern matching wygrywa.

### 3.5 Output_Type_Classifier — multi-classification

Per Req 1.6, 1.7. Funkcja zwraca `Set[Output_Type]` (nie pojedyncza wartość — mixed jest reprezentowany jako zbiór ≥2 elementów).

```python
OutputType = Literal["code", "spec", "business_doc", "plan", "reasoning", "mixed"]

def classify_output_types(response_draft: str, modified_paths: list[str]) -> set[OutputType]:
    types: set[OutputType] = set()

    # ── code: fenced code blocks with whitelisted lang OR modification of source files
    if has_fenced_code_with_whitelisted_lang(response_draft) or any(
        is_source_file(p) for p in modified_paths
    ):
        types.add("code")

    # ── spec: edits to .kiro/specs/**/{requirements,design,tasks}.md
    if any(re.match(r".*\.kiro/specs/[^/]+/(requirements|design|tasks)\.md$", p)
           for p in modified_paths):
        types.add("spec")

    # ── business_doc: amazon-style markers (PR/FAQ template, 6-pager headers, OP1/OP2, WBR, promo)
    if any(marker in response_draft for marker in [
        "Working Backwards", "## Tenets", "OP1", "OP2",
        "WBR Metrics", "Press Release", "FAQ section",
        "## Vision", "Promo Doc", "STAR story",
    ]):
        types.add("business_doc")

    # ── plan: numbered steps + verification markers
    has_numbered_steps = bool(re.search(r"^\s*\d+\.\s+\S", response_draft, re.MULTILINE))
    has_verification = any(m in response_draft.lower() for m in [
        "verify", "how to know", "rollback", "milestone", "deadline"
    ])
    if has_numbered_steps and has_verification:
        types.add("plan")

    # ── reasoning: > 3 logical steps in prose, alternatives discussed
    logical_steps = count_logical_steps(response_draft)        # reuse Triviality_Detector helper
    has_alternatives = any(m in response_draft.lower() for m in [
        "alternative", "alternatywa", "option a", "trade-off", "vs.", "instead of"
    ])
    if logical_steps > 3 and (has_alternatives or "because" in response_draft.lower()):
        types.add("reasoning")

    # ── fallback: jeśli nic nie pasuje ale odpowiedź jest nietrywialna — generic 'reasoning'
    if not types:
        types.add("reasoning")

    return types
```

**Progressive checklist loading order (Req 4.7):** dla każdego typu w `types` ładuj odpowiednią sekcję z skill `self-critic`. Kolejność ładowania nie wpływa na wynik (idempotentność union); konwencja: alfabetycznie według nazwy typu, żeby logi były stabilne.

Mixed (Req 1.7, 4.6): jeśli `len(types) >= 2`, agent stosuje WSZYSTKIE checklisty wewnętrznie (sprawdza WSZYSTKIE pytania), ale w Critic_Block prezentuje tylko top-N findings zgodnie z limitem 2.7. Limit liczby _findings_ jest niezależny od liczby _pytań sprawdzonych wewnętrznie_ (Req 4.6 wprost).

### 3.6 Cross-domain checklists — content w skill `self-critic`

Skill `.kiro/skills/self-critic/SKILL.md` zawiera 5 statycznych sekcji checklist + sekcję orchestration. Pełna struktura w sekcji 11 (Ecosystem integration plan); tu specyfikujemy zawartość każdej sekcji.

#### 3.6.1 Sekcja `### Code Output Type` (Req 4.1)

Pytania sprawdzane wewnętrznie:
1. **Edge cases**: czy null/undefined/empty/zero/negative/boundary zostały rozważone w głównym ścieżce funkcji?
2. **Error handling**: czy każda operacja IO/external ma try/catch z konkretnym typem błędu (nie bare `catch (e)`)?
3. **Test coverage**: czy zmiana ma test pokrywający happy path + ≥1 sad path? (jeśli `tasks.md` ma item TDD na ten plik — czy test był pierwszy?)
4. **Naming convention**: czy nazwy zmiennych/funkcji/klas są zgodne z konwencją repo (camelCase/snake_case/PascalCase per `coding-standards.md`)?
5. **No hardcoded values**: czy URL-e, porty, timeout-y, secrety są w `.env` / config / constants, nie inline?
6. **Surgical scope**: czy zmiana dotyka WYŁĄCZNIE plików wymaganych przez bieżące zadanie (`senior-dev.md` Skill 4)?
7. **Immutability**: czy nie ma mutacji obiektów/tablic — używa się spread/`Object.assign`/map/filter (`coding-standards.md`)?
8. **Console pollution**: czy nie ma pozostawionych `console.log`/`print`/`debugger` (Req 6.1 cross-ref senior-dev.md DoD)?

Output: Critic_Block findings priorytetyzowane jako Risk dla #2/#3/#5/#8, Could improve dla #1/#4/#6/#7.

#### 3.6.2 Sekcja `### Spec Output Type` (Req 4.2)

Pytania:
1. **EARS testability**: czy każdy `SHALL/SHOULD/MUST` ma testowalną klauzulę (WHEN/IF/WHERE … THEN …)?
2. **Glossary completeness**: czy każdy termin techniczny używany w wymaganiach ma definicję w sekcji Glossary?
3. **No vague terms**: czy nie ma `quickly`, `user-friendly`, `appropriate`, `efficient`, `optimal` bez konkretu (liczba, próg, definicja)?
4. **Positive statements**: czy wymaganie jest sformułowane pozytywnie (co system MA robić) zamiast negatywnie (czego NIE MA robić)?
5. **Round-trip property**: jeśli wymaganie dotyczy parsera/serializera, czy jest property dla `parse(format(x)) == x`?
6. **Acceptance criteria coverage**: czy każde User Story ma ≥1 acceptance criterion?
7. **No conflicting requirements**: czy żadne dwa wymagania się nie wykluczają (sprawdź pary z tym samym aktorem/zasobem)?

Output: Risk dla #2/#3/#5/#7, Could improve dla #1/#4/#6.

#### 3.6.3 Sekcja `### Business Doc Output Type` (Req 4.3)

Pytania:
1. **Data-driven claims**: każde twierdzenie liczbowe ma source (link, raport, system)? Brak speculation typu "około X%"?
2. **Customer-centric framing**: dokument zaczyna od/wraca do customer impact, nie tylko internal metrics?
3. **LP alignment**: identifikowalne dla minimum 2 Leadership Principles z STAR-like evidence?
4. **Tenets are trade-offs**: każdy tenet ma formę "We prioritize X over Y" (Req 4.3 explicitly), nie truizm?
5. **Level calibration**: scope/impact/decision-making poziom odpowiada target level (L4=team, L5=cross-team, L6=org, L7+=multi-org)?
6. **Narrative prose**: dokument jest narracją, nie bulletami (z wyjątkiem appendiksów)?
7. **Quantified result**: każda STAR story ma quantified result (number/percentage/dollar)?

Output: Risk dla #1/#3/#4, Could improve dla #2/#5/#6/#7.

#### 3.6.4 Sekcja `### Plan Output Type` (Req 4.4)

Pytania:
1. **Verification per step**: każdy krok ma "how to know it worked" (test, metric, observable behavior)?
2. **Explicit dependencies**: jeśli krok B wymaga krok A, jest to wprost zaznaczone?
3. **Risks listed**: każdy phase ma listę top-3 ryzyk z mitigation?
4. **Rollback for high-risk**: zmiany w produkcji/migracje DB/security mają opis rollback procedury?
5. **Realistic timeline**: brak zero-padding (każdy krok ma buffer time), brak >5 days bez breakdown?
6. **Resource clarity**: kto wykonuje, jakie skill levels, jakie narzędzia?
7. **Communication plan**: dla planów >1 sprint — kto jest informowany kiedy?

Output: Risk dla #1/#3/#4, Could improve dla #2/#5/#6/#7.

#### 3.6.5 Sekcja `### Reasoning Output Type` (Req 4.5)

Pytania:
1. **Alternatives considered**: minimum 2 alternatywy zostały rozważone i odrzucone z uzasadnieniem?
2. **Explicit assumptions**: założenia są wyartykułowane jako "Assuming X..." nie milcząco zakładane?
3. **No unverified leaps**: każde twierdzenie wynika z premiss albo cytuje source (kod, dokumentację, test)?
4. **Conclusion follows**: wniosek logicznie wynika z przedstawionego rozumowania, nie jest dodany "z powietrza"?
5. **Counter-arguments**: minimum 1 counter-argument przedstawiony i odrzucony lub zaakceptowany jako trade-off?
6. **Confidence calibration**: jeśli reasoning opiera się na nieznanych faktach (system X, runtime Y), czy Confidence_Score odzwierciedla tę niepewność (≤3)?

Output: Risk dla #2/#3/#4, Could improve dla #1/#5/#6.

#### 3.6.6 Selection algorithm (Req 4.6 / 2.7)

```python
def run_internal_evaluation(types: set[OutputType], content: str, context: dict) -> list[Finding]:
    """
    Internal — sprawdza WSZYSTKIE pytania ze WSZYSTKICH relevant checklist (no cap).
    Output of this stage is raw findings list for consensation downstream.
    """
    raw = []
    for t in sorted(types):                                 # alphabetical for log stability
        section = load_skill_section(f"self-critic#{t}")    # progressive disclosure (Req 4.7)
        for question in section.questions:
            verdict = evaluate_question(question, content, context)
            if verdict.failed:
                raw.append(Finding.from_verdict(question, verdict))
    # Down-stream condense_findings() applies cap from Req 2.7 (sekcja 3.2.5).
    return raw
```

Wszystkie pytania checked, top-N reported (zgodnie z Req 4.6). Pominięte findings są wzmiankowane przez kondensację `<N additional findings condensed — increase strictness to see all>`.

### 3.7 Auto-fix whitelist enforcement

Per Req 5.2-5.4 + Property P4. Auto_Fixable_Issue jest **biała lista**, wszystko inne to Propose_And_Ask.

```python
AUTO_FIXABLE_PATTERNS = [
    # 1. Typos in prose — based on dictionary lookup outside code/config
    AutoFixRule(
        name="typo_in_prose",
        detector=is_typo_in_prose,                    # uses spell-checker over plain text only
        fixer=apply_typo_fix,
        applies_only_outside=["code_block", "config_block"],
    ),

    # 2. Inconsistent capitalization of a defined term within a single spec
    AutoFixRule(
        name="capitalization_consistency",
        detector=detect_capitalization_drift,         # term defined as "Self_Critic" but used "self_critic"
        fixer=normalize_capitalization,
        applies_only_inside_kind=["spec", "business_doc"],
    ),

    # 3. Missing cross-reference to glossary
    AutoFixRule(
        name="missing_cross_reference",
        detector=detect_first_use_without_glossary_link,
        fixer=add_glossary_anchor_link,
        applies_only_inside_kind=["spec", "business_doc"],
    ),
]


def gate_auto_fix(content: str, kind: str) -> AutoFixDecision:
    """
    Property P4 enforcement: never auto-fix inside code blocks of whitelisted languages
    OR inside config-file scope.
    """
    # Code block detection heuristic (synced with Property P4 + Triviality_Detector Req 13.4)
    CODE_LANGS = {"ts","tsx","js","jsx","py","go","java","rs","cpp","kt","kts",
                  "swift","rb","sh","ps1","sql","json","yaml","yml","toml","dockerfile"}

    code_spans = []                                   # list[(start, end)] of fenced blocks
    for m in re.finditer(r"```(\w+)?\n(.*?)```", content, re.DOTALL):
        lang = (m.group(1) or "").lower()
        if lang in CODE_LANGS:
            code_spans.append((m.start(), m.end()))

    # Req 5.4 — runtime config files: globalna blokada na całość zawartości
    CONFIG_FILE_HINTS = (
        ".env", ".yaml", ".yml", ".json", "Dockerfile", "docker-compose",
        "tsconfig.json", "package.json", "pyproject.toml", "Cargo.toml",
    )
    if any(hint in (kind or "") for hint in CONFIG_FILE_HINTS):
        return AutoFixDecision(allowed=False, reason="config_file_blanket_block_per_req_5_4")

    return AutoFixDecision(allowed=True, blocked_spans=code_spans)


def apply_auto_fixes(content: str, raw_findings: list[Finding], kind: str) -> tuple[str, list[Finding]]:
    """
    Returns (modified_content, remaining_findings).
    Auto-fixed findings są usuwane z listy i konwertowane do '✅ Auto-fixed: <opis>' note.
    """
    decision = gate_auto_fix(content, kind)
    if not decision.allowed:
        return content, raw_findings                  # all stay as Propose_And_Ask

    out = content
    remaining = []
    auto_fixed_notes = []

    for finding in raw_findings:
        rule = match_rule(finding, AUTO_FIXABLE_PATTERNS)
        if not rule:
            remaining.append(finding)
            continue
        # P4 — finding nie może dotykać żadnego span'u w `decision.blocked_spans`
        if any(span_overlaps(finding.range, span) for span in decision.blocked_spans):
            remaining.append(finding)                 # blocked, propose only
            continue
        out = rule.fixer(out, finding)
        auto_fixed_notes.append(Finding.note(f"✅ Auto-fixed: {rule.name} — {finding.summary}"))

    return out, remaining + auto_fixed_notes
```

Property P4 invariant gwarancja: żaden `AutoFixRule.fixer` nie jest wywołany jeśli `finding.range` przecina `code_span` lub jeśli `kind` matchuje config-file path. Test PBT (Property P4): generuj losowy markdown z bloków kod/proza/config, sprawdź że po `apply_auto_fixes` zawartość bloków kod i config jest niezmieniona (byte-equal).

### 3.8 Critic_History_Store — schema, normalize, fingerprint

#### 3.8.1 JSONL record schema (Req 14.2)

```json
{
  "timestamp": "2026-05-13T14:32:11.000Z",
  "type": "risk",
  "outputType": "code",
  "fingerprint": "a3f4b9e2c5d8f1...",
  "normalizedPattern": "missing null check for <IDENT:get> in <FILE>:<NUM>",
  "firstExampleSnippet": "missing null check for getUserId in deal-room-checklist.controller.ts:147",
  "occurrenceCount": 1
}
```

Pola:
- `timestamp` — ISO 8601 UTC z milisekundami.
- `type` ∈ `{"risk", "could_improve"}` (Req 14.2 — `strength` NIE jest zapisywany, transient feedback per Req 11.5).
- `outputType` ∈ `{code, spec, business_doc, plan, reasoning, mixed}`.
- `fingerprint` — SHA-256 hex digest z `normalizedPattern` (Req 14.2).
- `normalizedPattern` — opisany w 3.8.2.
- `firstExampleSnippet` — snippet ≤200 znaków, **niepusty TYLKO dla pierwszego wystąpienia** danego fingerprint w aktywnym pliku (Req 14.2 + Property P11). Dla F2..Fn: `null`.
- `occurrenceCount` — liczba dotychczasowych zapisów z tym samym `fingerprint` w aktywnym pliku (po inkrementacji, więc F1 ma `1`, F2 ma `2` itd.).

#### 3.8.2 `normalize_finding` — algorytm

```python
def normalize_finding(finding: Finding, snippet: str | None) -> str:
    """
    Returns canonical lower-cased pattern with placeholders.
    Req 14.3 — language-aware identifier normalization with semantic prefix preservation.
    """
    text = finding.summary_text.lower()

    # Step 1 — language detection cascade (Req 14.3 det.1 → det.4)
    lang = detect_programming_language(snippet)
    if lang is None:
        emit_html_comment("self-critic: language detection unavailable, normalized as ts")
        lang = "ts"                                  # det.4 final fallback

    # Step 2 — replace file paths
    text = re.sub(r"\b[\w./\-]+\.(ts|tsx|js|jsx|py|go|java|rs|cpp|kt|kts|swift|rb|md|sql|yaml|yml|json|toml|dockerfile)\b", "<FILE>", text, flags=re.IGNORECASE)
    text = re.sub(r"\b[\w./\-]+/[\w./\-]+\b", "<FILE>", text)

    # Step 3 — replace numbers (line numbers, magic constants)
    text = re.sub(r"\b\d+\b", "<NUM>", text)

    # Step 4 — replace inline code spans (`...`) with <CODE>
    text = re.sub(r"`[^`]+`", "<CODE>", text)

    # Step 5 — language-specific identifier normalization
    text = normalize_identifiers(text, lang)

    # Step 6 — collapse whitespace (Kotlin multiline `=` patterns sensitive — Req 14.3 kt.a)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def normalize_identifiers(text: str, lang: str) -> str:
    """
    Req 14.3 — preserve semantic prefixes per language convention.
    """
    if lang in {"js", "ts", "java", "swift", "py"}:
        text = re.sub(
            r"\b(get|set|has|is|can|should|will|do|did|update|create|delete|remove|add|find|fetch|parse|validate|render|handle)([A-Z]\w*)",
            r"<IDENT:\1>", text)
    elif lang == "rb":
        text = re.sub(r"\b\w+\?\b", "<IDENT:predicate>", text)
        text = re.sub(r"\b\w+!\b", "<IDENT:bang>", text)
        text = re.sub(r"\b(set|get|has|is)_\w+\b", lambda m: f"<IDENT:{m.group(1)}>", text)
    elif lang == "rs":
        text = re.sub(
            r"\b(as|to|into|from|try_into|try_from|is|has)_\w+\b",
            lambda m: f"<IDENT:{m.group(1)}>", text)
    elif lang == "kt":
        # Standard prefixes — same as JS/TS
        text = re.sub(
            r"\b(get|set|is|has)([A-Z]\w*)",
            r"<IDENT:\1>", text)
        # Contextual heuristic (Req 14.3 kt.a/b/c) — uses surrounding text in `text` itself
        text = apply_kotlin_contextual_normalization(text)
    elif lang == "go":
        text = re.sub(
            r"\b(Get|Set|Has|Is|New|Make)([A-Z]\w*)",
            r"<IDENT:\1>", text)
    # Generic fallback for any remaining identifier-like tokens
    text = re.sub(r"\b[a-z][a-zA-Z0-9_]{2,}\b", "<IDENT>", text)
    return text


def apply_kotlin_contextual_normalization(text: str) -> str:
    """
    Req 14.3 kt.a/kt.b/kt.c — whitespace-aware (multi-line `=` patterns).
    Window is ≤80 chars from identifier mention.
    """
    # kt.a — left/right of '=' within ±80 chars
    text = re.sub(
        r"(?:[ \t\n\r]*=[ \t\n\r]*)?\b([a-z]\w*)\b[ \t\n\r]*=",
        lambda m: text_before(m, 80) + "<IDENT:property-write>" + " =",
        text, flags=re.MULTILINE)
    text = re.sub(
        r"=[ \t\n\r]*\b([a-z]\w*)\b",
        "= <IDENT:property-write>", text, flags=re.MULTILINE)

    # kt.b — property-read pattern (after `.` or before `(`)
    text = re.sub(r"\.\s*([a-z]\w*)\b", ". <IDENT:property-read>", text)
    text = re.sub(r"\b([a-z]\w*)\s*\(", "<IDENT:property-read>(", text)

    # kt.c — generic fallback handled by caller
    return text


def detect_programming_language(snippet: str | None) -> str | None:
    """
    Req 14.3 cascade det.1 → det.4. Returns None to trigger HTML comment fallback.
    """
    # det.1 — file extension in snippet
    if snippet:
        m = re.search(r"\.(ts|tsx|js|jsx|py|rb|rs|kt|kts|go|java|swift)\b", snippet, re.IGNORECASE)
        if m:
            ext = m.group(1).lower()
            return {"tsx":"ts","jsx":"js","kts":"kt"}.get(ext, ext)

    # det.2 — repo language stats
    stats = read_repo_language_stats()                # see sekcja 4 below
    if stats and stats.get("primary"):
        return stats["primary"]

    # det.3 — config defaultLanguageConvention
    cfg = read_config()
    default_conv = cfg.get("defaultLanguageConvention")
    if default_conv in {"ts","js","py","rb","rs","kt","go","java","swift"}:
        return default_conv

    # det.4 — final fallback handled by caller
    return None
```

Property P10 invariant: dla każdej pary findings różniących się TYLKO placeholderami (nazwą pliku, liczbą, fragmentem kodu, identyfikatorem bez prefiksu) → identyczny `normalizedPattern` → identyczny `fingerprint`. Test PBT generuje pary findings i sprawdza fingerprint equality.

#### 3.8.3 Append-only writes, rotation

Per Req 14.6:
- Aktywny plik: `.kiro/knowledge/critic-history.jsonl`
- Threshold rotation: **5000 linii LUB 2 MB** (whichever first).
- Rotation procedura:
  1. Sortuj rekordy po `timestamp` ascending.
  2. Wybierz wszystkie z `timestamp < (now - 30 days)` (window większy niż 7-day liczenie z 9.1, żeby uniknąć boundary effects).
  3. Pisz do `.kiro/knowledge/critic-history-archive-<YYYY-MM>.jsonl` (per miesiąc — appendowane jeśli archiwum tego miesiąca już istnieje).
  4. Truncate aktywny plik do pozostałych rekordów.

Procedura jest atomowa: jeśli archive write zawiedzie, aktywny plik NIE jest truncowany (Req 14.7 — graceful degradation).

```python
def append_finding(finding_record: dict) -> None:
    path = ".kiro/knowledge/critic-history.jsonl"
    try:
        ensure_file_exists(path)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(finding_record) + "\n")
    except Exception as e:
        emit_html_comment(f"self-critic: history store write failed: {e!s}")
        return                                      # Req 14.7 — continue without raising

    if should_rotate(path):                         # checks line count + file size
        rotate(path)


def should_rotate(path: str) -> bool:
    return file_line_count(path) >= 5000 or file_size_bytes(path) >= 2 * 1024 * 1024
```

#### 3.8.4 Archive lookup cascade (Req 14.10)

```python
def archive_lookup(fingerprint: str, deadline_seconds: float = 5.0) -> Snippet | None:
    """
    Req 14.10 — 4-step cascade: native zlib → system binary → additionalArchivePaths → fail-soft.
    Returns earliest firstExampleSnippet found, or None with explicit reason in HTML comment.
    """
    deadline = time.time() + deadline_seconds
    candidates = list_archive_candidates()                        # ".kiro/knowledge/critic-history-archive-*.jsonl[.gz|.zst]"
    candidates += [Path(p) for p in read_config().get("additionalArchivePaths", [])]

    for archive_path in candidates:
        if time.time() > deadline:
            emit_html_comment(f"self-critic: archive lookup timeout after {deadline_seconds}s")
            return None

        # b.i — native runtime decompression
        if archive_path.suffix == ".gz":
            try:
                content = native_gzip_decompress(archive_path.read_bytes())  # Node zlib / Python gzip
            except Exception:
                # b.ii — fallback to system binary
                content = system_gzip_decompress(archive_path)               # subprocess gzip -dc
                if content is None:
                    continue
        elif archive_path.suffix == ".zst":
            # zstd — only via system binary (Req 14.10 b.ii)
            content = system_zstd_decompress(archive_path)                   # subprocess zstd -dc
            if content is None:
                continue
        else:
            content = archive_path.read_text(encoding="utf-8")

        for line in content.splitlines():
            try:
                rec = json.loads(line)
                if rec.get("fingerprint") == fingerprint and rec.get("firstExampleSnippet"):
                    return Snippet(rec["firstExampleSnippet"])
            except json.JSONDecodeError:
                continue

    # b.iii — none accessible — Req 14.10.d graceful
    return None


def native_gzip_decompress(blob: bytes) -> str:
    """ Req 14.10 b.i — PRIMARY: zlib stdlib (Node.js / Python). """
    import zlib                                     # always available in Python stdlib
    return zlib.decompress(blob, wbits=16+zlib.MAX_WBITS).decode("utf-8")


def system_gzip_decompress(p: Path) -> str | None:
    """ Req 14.10 b.ii — SECONDARY: system binary fallback. """
    try:
        result = subprocess.run(
            ["gzip", "-dc", str(p)],
            capture_output=True, timeout=2, check=True)
        return result.stdout.decode("utf-8")
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None


def system_zstd_decompress(p: Path) -> str | None:
    """ Req 14.10 b.ii — `.zst` only via system binary. """
    try:
        result = subprocess.run(
            ["zstd", "-dc", str(p)],
            capture_output=True, timeout=2, check=True)
        return result.stdout.decode("utf-8")
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None
```

Self_Critic NIE kompresuje archiwów samodzielnie (Req 14.12) — to jawna decyzja maintainer'a (np. `gzip` cron na pliki >90 dni). Domyślnie wszystkie archiwa są niekompresowane (`.jsonl`), co eliminuje główne ryzyko platform-specific (Windows bez `zstd` w PATH).

#### 3.8.5 Size monitoring (Req 14.13 + Property P14)

```python
SIZE_MONITOR_CACHE_KEY = "self_critic_size_monitor"
SIZE_MONITOR_TTL_SECONDS = 24 * 3600

def maybe_emit_size_monitoring(config: dict) -> tuple[list[str], list[Finding]]:
    """
    Returns (html_comments, critic_block_findings).
    Property P14 — cache 24h to avoid I/O explosion.
    """
    if not config.get("archiveSizeMonitoring", {}).get("enabled", True):
        return [], []

    cached = read_session_cache(SIZE_MONITOR_CACHE_KEY)
    if cached and time.time() - cached["measured_at"] < SIZE_MONITOR_TTL_SECONDS:
        size_mb = cached["size_mb"]
    else:
        size_mb = sum_jsonl_sizes(".kiro/knowledge/critic-history*.jsonl*") / (1024 * 1024)
        write_session_cache(SIZE_MONITOR_CACHE_KEY, {"size_mb": size_mb, "measured_at": time.time()})

    warn_mb = config.get("archiveSizeMonitoring", {}).get("warnThresholdMb", 50)
    error_mb = config.get("archiveSizeMonitoring", {}).get("errorThresholdMb", 200)

    comments, findings = [], []
    if size_mb >= error_mb:
        findings.append(Finding.priority_risk(
            f"🛑 Critic_History_Store size critical: {size_mb:.1f}MB > {error_mb}MB; "
            f"consider archive cleanup or compression"
        ))
    elif size_mb >= warn_mb:
        comments.append(
            f"<!-- self-critic: history store size {size_mb:.1f}MB exceeds warn threshold {warn_mb}MB -->"
        )
    # < warn → no output (Property P14 invariant)

    return comments, findings
```

Property P14 invariant: dwa wywołania w obrębie 24h zwracają tę samą wartość rozmiaru (cache idempotent). Po 24h cache się odświeża.

---

## Data Models

### 4.1 `repo-language-stats.json` — language detection cascade source (Req 14.3 det.2 + Property P13)

**Lokalizacja:** `.kiro/knowledge/repo-language-stats.json` (dodany do tracked files w repo, refresh przez script).

**Schema:**

```json
{
  "primary": "ts",
  "secondary": ["py", "rs"],
  "lastUpdated": "2026-05-13T14:32:11.000Z",
  "stats": {
    "ts": 487,
    "tsx": 142,
    "js": 23,
    "py": 89,
    "rs": 12,
    "kt": 4
  },
  "ignoredPatterns": [
    "node_modules/**",
    "**/dist/**",
    "**/.venv/**",
    "**/__pycache__/**"
  ]
}
```

Pola:
- `primary` — najczęstszy język w repo (najwięcej plików source code).
- `secondary` — pozostałe języki ze ≥5% udziałem (max 3, ordered desc).
- `lastUpdated` — ISO 8601 timestamp ostatniego refresh.
- `stats` — pełna mapa rozszerzenie → liczba plików.
- `ignoredPatterns` — patterns wykluczone z liczenia.

**Komponent generujący stats:** rozszerzenie istniejącego skryptu `pnpm run check:context-drift` z `gboss-project-state.md`. Aktualnie skrypt sprawdza session-context drift; rozszerzamy go o:

```javascript
// W skrypcie scripts/check-context-drift.mjs (extension)
async function generateLanguageStats() {
  const SOURCE_EXTENSIONS = ['ts','tsx','js','jsx','py','go','java','rs','cpp','kt','kts','swift','rb'];
  const IGNORE_GLOBS = ['node_modules/**','**/dist/**','**/.venv/**','**/__pycache__/**','**/.git/**'];

  const stats = {};
  for (const ext of SOURCE_EXTENSIONS) {
    const files = await glob(`**/*.${ext}`, { ignore: IGNORE_GLOBS });
    if (files.length > 0) stats[ext] = files.length;
  }

  // Normalize tsx → ts, jsx → js, kts → kt for primary calculation
  const normalized = {...stats};
  ['tsx','jsx','kts'].forEach(special => {
    const target = special === 'kts' ? 'kt' : special.slice(0,-1);
    normalized[target] = (normalized[target] || 0) + (normalized[special] || 0);
    delete normalized[special];
  });

  const sorted = Object.entries(normalized).sort((a,b) => b[1] - a[1]);
  const total = sorted.reduce((sum, [_,n]) => sum + n, 0);
  const primary = sorted[0]?.[0] || 'ts';
  const secondary = sorted.slice(1, 4).filter(([_,n]) => n / total >= 0.05).map(([e]) => e);

  return {
    primary,
    secondary,
    lastUpdated: new Date().toISOString(),
    stats,
    ignoredPatterns: IGNORE_GLOBS,
  };
}
```

**Refresh trigger:**
- Manual: `pnpm run check:context-drift` (już istnieje per `gboss-project-state.md`).
- Auto: pre-commit hook (jeśli zmiana w `**/*.{ts,py,go,...}` count > 10) — opcjonalnie.
- Self_Critic używa pliku read-only — nigdy nie modyfikuje.

Property P13 invariant: jeśli `repo-language-stats.json` istnieje i jest valid, det.2 zwraca stabilny wynik dopóki plik się nie zmieni. det.3 (`config.defaultLanguageConvention`) zwraca stabilny wynik dopóki config się nie zmieni. det.4 (TS) jest absolutnie stabilne. Cascade zawsze terminuje (max 4 kroki).

### 4.2 `.kiro/settings/self-critic.json` — JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Self_Critic Configuration",
  "type": "object",
  "additionalProperties": false,
  "properties": {
    "defaultStrictness": {
      "type": "string",
      "enum": ["light", "balanced", "paranoid"],
      "default": "balanced",
      "description": "Default Strictness_Level when no override tag and no High_Risk_Context (Req 3.1, 3.8)."
    },
    "outputTypesEnabled": {
      "type": "array",
      "items": { "type": "string", "enum": ["code","spec","business_doc","plan","reasoning","mixed"] },
      "default": ["code","spec","business_doc","plan","reasoning","mixed"],
      "description": "Output_Types subject to Critic_Block (Req 12.2). Empty array = critic disabled completely."
    },
    "additionalHighRiskPaths": {
      "type": "array",
      "items": { "type": "string" },
      "default": [],
      "description": "Glob patterns appended to DEFAULT_HIGH_RISK_GLOBS (Req 12.2)."
    },
    "disabledTags": {
      "type": "array",
      "items": { "type": "string", "enum": ["#no-critic","#critic","#critic-light","#critic-balanced","#critic-paranoid"] },
      "default": [],
      "description": "Override tags that this project refuses to honor (Req 12.2)."
    },
    "lessonsAutoPropose": {
      "type": "boolean",
      "default": true,
      "description": "Toggle for Continuous_Learning_Pipeline propose-lesson behavior (Req 12.2 → Req 9.1)."
    },
    "tokenLooksLikeAction": {
      "type": "boolean",
      "default": false,
      "description": "Triviality_Detector fallback heuristic for languages outside whitelist (Req 13.1.d.iii)."
    },
    "additionalArchivePaths": {
      "type": "array",
      "items": { "type": "string" },
      "default": [],
      "description": "Alternative archive locations for Critic_History_Store lookup (Req 14.10.c, 14.11)."
    },
    "defaultLanguageConvention": {
      "type": "string",
      "enum": ["ts","js","py","rb","rs","kt","go","java","swift"],
      "default": "ts",
      "description": "Language fallback for normalize_finding when repo-language-stats.json unavailable (Req 14.3 det.3)."
    },
    "archiveSizeMonitoring": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "enabled": { "type": "boolean", "default": true },
        "warnThresholdMb": { "type": "number", "default": 50, "minimum": 1 },
        "errorThresholdMb": { "type": "number", "default": 200, "minimum": 1 }
      },
      "default": { "enabled": true, "warnThresholdMb": 50, "errorThresholdMb": 200 },
      "description": "Size monitoring thresholds (Req 12.2 → Req 14.13, Property P14). errorThresholdMb SHOULD be > warnThresholdMb."
    }
  }
}
```

**Embedded defaults (w `self-critic.md` steering — Req 12.4):**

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

**Parser robustness (Req 12.3):** invalid JSON → embedded defaults + HTML comment `<!-- self-critic: config invalid JSON, using embedded defaults -->`. NIE używa się partially-parsed config.

### 4.3 `Critic_Finding` typ (in-memory)

```typescript
type FindingKind = "strength" | "risk" | "could_improve" | "auto_fixed" | "note";

interface Finding {
  kind: FindingKind;
  summary_text: string;
  severity?: 1 | 2 | 3 | 4 | 5;        // for risk
  impact?: 1 | 2 | 3 | 4 | 5;          // for could_improve
  relevance?: 1 | 2 | 3 | 4 | 5;       // for strength
  range?: { start: number; end: number }; // span in response_content
  source_question?: string;            // checklist question that produced this finding
  proposed_fix?: string;               // for could_improve — concrete code/text snippet
}
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Te property są źródłem prawdy dla fazy implementacji (PBT testy w `tasks.md`). Każda property odsyła do wymagania, którego pilnuje, oraz do komponentu w sekcjach 3-4, który ją realizuje.

### Property 1: Critic_Block decision determinism

*For all* `(response_content, user_message, project_config, file_context)` — gdy te wejścia są identyczne dla dwóch wywołań, decyzja Self_Critic `(skip | light | balanced | paranoid)` SHALL być identyczna, i jeśli generowany — Critic_Block SHALL mieć identyczne pola, identyczne findings (po normalize) i identyczny Confidence_Score.

**Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 11.1, 13.7**

*Implemented by: §3.1 Triviality_Detector + §3.3 Strictness_Resolver + §3.5 Output_Type_Classifier (wszystkie pure functions).*

### Property 2: Round-trip strictness

*For all* `Strictness_Level ∈ {light, balanced, paranoid}` — jeśli wiadomość użytkownika zawiera `#critic-<level>` (i poziom nie jest disabled przez config, i nie jest weakening contra config-floor), THEN Critic_Block w tej turze SHALL zawierać dokładnie pola wymagane przez Req 2-3 dla tego poziomu, i odwrotnie — z obecności pól da się jednoznacznie zrekonstruować Strictness_Level.

**Validates: Requirements 2.2, 2.3, 2.4, 3.2, 3.3, 3.4, 3.6**

*Implemented by: §3.2 format templates + §3.3 Strictness_Resolver.*

### Property 3: High_Risk dominuje override

*For all* `(user_message, file_context)` — jeśli `file_context` spełnia High_Risk_Context AND `user_message` zawiera `#no-critic` lub `#critic-light` lub `#critic-balanced`, THEN Critic_Block SHALL być obecny w trybie `paranoid`. Nigdy nie pominięty, nigdy nie obniżony.

**Validates: Requirements 1.5, 3.10, 6.7, 8.2**

*Implemented by: §3.3 Strictness_Resolver kaskada + §3.4 High_Risk_Detector.*

### Property 4: Auto_Fix nie dotyka kodu/configu

*For all* `response_content` — jeśli zawiera fragment ```<lang>``` z lang ∈ {ts, tsx, js, jsx, py, go, java, rs, cpp, kt, kts, swift, rb, sh, ps1}, THEN Self_Critic SHALL NIE zastosować Auto_Fixable_Issue do tego fragmentu (byte-equal preservation). Tak samo dla `response_content` zawierającego config-file blok (Req 5.4).

**Validates: Requirements 5.3, 5.4**

*Implemented by: §3.7 `gate_auto_fix` + `apply_auto_fixes`.*

### Property 5: Confidence ≤ 4 bez verification evidence

*For all* `response_content` — jeśli zmienia kod (Output_Type ∋ `code`) ALE nie zawiera fragmentu logu uruchomienia testów / build'u w odpowiedzi, THEN `Confidence_Score` SHALL być ≤ 4. Confidence=5 wymaga eksplicytnego evidence runtime.

**Validates: Requirements 7.4, 7.5**

*Implemented by: §3.2 Critic_Block_Generator (Confidence assignment rules).*

### Property 6: Idempotence Critic_Block (fixed point)

*For all* `response_content` — jeśli Critic_Block zostanie wygenerowany dla `response_content`, a następnie ten Critic_Block trafi na drugą rundę critic'a (jego treść staje się nowym `response_content`), THEN drugi Critic_Block SHALL zwrócić `Looks solid — no concerns at strictness=<level>` z Confidence ≥ 4 dla pierwszego Critic_Block (znormalizowanego). Krytyka krytyki zbiega do fixed pointu.

**Validates: Requirements 2.6**

*Implemented by: §3.2.4 No-concerns shortcut + §3.6 internal evaluation (krytyka krytyki nie generuje raw findings dla well-formed Critic_Block).*

### Property 7: Token budget invariant

*For all* `(response_content, Strictness_Level, raw_findings)` — wygenerowany Critic_Block po `condense_findings` SHALL zawierać liczbę tokenów ≤ limit Req 10.1-10.3 (200 / 400 / 700) dla danego poziomu.

**Validates: Requirements 10.1, 10.2, 10.3, 10.6, 2.7**

*Implemented by: §3.2.5 condensation algorithm (Path A + Path B).*

### Property 8: Holistic_Integration_Protocol completeness

*For all* dodanie skill `self-critic` do ekosystemu — MUSI istnieć równocześnie:
- entry w `.kiro/steering/skill-activation-map.md`,
- entry w `.kiro/steering/index.md` (jeśli ma sekcję skills),
- entry (lub propozycja) w `.kiro/knowledge/lessons.md` o pierwszej iteracji.

Jeśli któraś z tych zależności nie jest spełniona, integracja jest niekompletna.

**Validates: Requirements 9.5**

*Implemented by: §11 Ecosystem integration plan + smoke test w fazie tasks.*

### Property 9: Triviality_Detector determinism

*For all* `(response_content, execution_log)` — `classify_triviality` zwraca identyczny wynik dla identycznego wejścia, w każdym wywołaniu, niezależnie od stanu agenta i sesji. Pure function, no LLM evaluation.

**Validates: Requirements 13.5, 13.7**

*Implemented by: §3.1 Triviality_Detector pseudokod (wszystkie operacje są deterministycznymi regex/parsing).*

### Property 10: Critic_History_Store fingerprint stability

*For all* par `(finding_a, finding_b)` różniących się tylko w nazwach plików, konkretnych liczbach, fragmentach kodu lub identyfikatorach (po prefiks-aware normalization) → ich `normalizedPattern` SHALL być identyczny → ich `fingerprint` (SHA-256) SHALL być identyczny. *For all* par różniących się znacząco (różny `type`, `outputType`, lub semantyczna treść findingu) → `fingerprint` SHALL być różny (no collisions for distinct problem classes).

**Validates: Requirements 14.2, 14.3**

*Implemented by: §3.8.2 `normalize_finding` + `normalize_identifiers` + `apply_kotlin_contextual_normalization`.*

### Property 11: First-example preservation invariant

*For all* sekwencji findings F1, F2, ..., Fn z tym samym `fingerprint` w Critic_History_Store (uporządkowane chronologicznie):
- F1 SHALL mieć niepuste `firstExampleSnippet`.
- F2..Fn SHALL mieć `firstExampleSnippet = null`.
- Continuous_Learning_Pipeline propozycja w `lessons.md` SHALL ZAWSZE cytować snippet z F1.
- Jeśli F1 zostanie zarchiwizowany (rotacja), cascade z §3.8.4 SHALL zwrócić snippet z archiwum LUB explicit notę `archive unavailable: <reason>` — nigdy nie zaproponuje wpisu bez snippetu I bez noty.

**Validates: Requirements 14.2, 14.9, 14.10**

*Implemented by: §3.8.1 schema (write-once `firstExampleSnippet`) + §3.8.4 archive_lookup cascade.*

### Property 12: Triviality_Detector edge-case stability

*For all* `response_content` ∈ {`"Tak."`, `"Zrobione."`, `"OK."`, `"Done."`, `"Yes."`, `"Got it."`, `"OK. Zrobione."`} z pustym `execution_log` → `classify_triviality` SHALL zwrócić `trivial`. *For all* `response_content` zawierającego pojedyncze zdanie ≥4 słów z czasownikiem osobowym i spełniającego warunki a-c (≤60 słów, brak kodu, brak modyfikacji) → `classify_triviality` SHALL zwrócić `trivial` (1 KROK_LOGICZNY ≤ 1).

**Validates: Requirements 13.1**

*Implemented by: §3.1 Triviality_Detector — tested via dedicated edge-case generators inside Property 9 PBT suite.*

### Property 13: Language detection cascade fallback safety

*For all* findings F z brakującą lub niejednoznaczną informacją o języku — kaskada det.1 → det.2 → det.3 → det.4 SHALL ZAWSZE zwrócić wartość (nigdy `undefined`, nigdy hang). Każda warstwa graceful degraduje do następnej. det.4 (TS) jest deterministycznym last-resort z HTML comment. *For all* dwóch wywołań kaskady z tym samym F i niezmienionym stanem source files → wynik SHALL być identyczny (stabilność w czasie).

**Validates: Requirements 14.3**

*Implemented by: §3.8.2 `detect_programming_language` + §4.1 `repo-language-stats.json`.*

### Property 14: Critic_History_Store size monitoring telemetry

*For all* run-time stanów Critic_History_Store gdy `archiveSizeMonitoring.enabled = true`:
- `size_mb >= errorThresholdMb` → Critic_Block zawiera `🛑 Critic_History_Store size critical` jako pierwszy entry.
- `warnThresholdMb <= size_mb < errorThresholdMb` → HTML comment `<!-- self-critic: history store size <X>MB exceeds warn threshold <Y>MB -->`.
- `size_mb < warnThresholdMb` → ZERO output (no comment, no finding).
- Dwa wywołania w obrębie 24h → ten sam `size_mb` (cache idempotent).

**Validates: Requirements 14.13**

*Implemented by: §3.8.5 `maybe_emit_size_monitoring` + 24h session cache.*

---

## 6. Hooks Specifications

### 6.1 `self-critic-pre-response.kiro.hook` — agentStop nudge

**Cel:** Przypomnieć agentowi pod koniec sesji, że jeśli ostatnia odpowiedź była nietrywialna, MUSI mieć Critic_Block. Tryb `askAgent` (nie blokada) — agent ma rozpoznać i sam się skorygować (Req 8.1, 8.3).

**Plik:** `.kiro/hooks/self-critic-pre-response.kiro.hook`

```json
{
  "enabled": true,
  "name": "Self Critic: Pre-Response Nudge",
  "description": "Po zakończeniu sesji przypomina o Self_Critic Critic_Block (Req 8.1, 8.3). Tryb nudge — agent sam ocenia czy ostatnia odpowiedź była nietrywialna i czy zawierała Critic_Block. NIE duplikuje senior-dev-dod-* (te dotyczą evidence po zmianie kodu) ani security-prewrite-check (ten dotyczy prewrite secret scan).",
  "version": "1",
  "when": {
    "type": "agentStop"
  },
  "then": {
    "type": "askAgent",
    "prompt": "Self_Critic agentStop nudge — sprawdź ostatnią odpowiedź w tej sesji.\n\n1. Czy ostatnia odpowiedź jest nietrywialna w rozumieniu Triviality_Detector (zob. design.md §3.1)? Jeśli spełnia którykolwiek z warunków:\n   - >60 słów po stripped markdown,\n   - zawiera blok ```<lang>``` z lang ∈ {ts,tsx,js,jsx,py,go,java,rs,cpp,kt,kts,swift,rb,sh,ps1,sql,json,yaml,yml,toml,dockerfile},\n   - była towarzyszona modyfikacją pliku (fs_write/str_replace/fs_append/smartRelocate w execution log),\n   - ma >1 KROK_LOGICZNY (zdanie ≥4 słów z czasownikiem osobowym lub końcówką fleksyjną),\n   → odpowiedź jest nietrywialna i WYMAGA Critic_Block.\n\n2. Sprawdź czy ostatnia odpowiedź zawiera sekcję `## 🔍 Self-Critic Review` ZE wszystkimi polami wymaganymi dla aktualnego Strictness_Level (zob. self-critic.md → embedded defaults; default `balanced` = Sense check + Correctness + Gaps & edge cases + Quality level + Alternative considered + Confidence).\n\n3. Sprawdź czy w komentarzu HTML jest <!-- self-critic: skipped (trivial response) --> jeśli ją pominięto z powodu trywialności (Req 11.1). Inne powody pominięcia (parse error, config invalid) mają swoje własne komentarze HTML.\n\nIF nietrywialne BUT brak Critic_Block AND brak HTML comment → następna odpowiedź agenta SHALL zacząć się od krótkiego retroaktywnego Critic_Block o ostatniej zmianie i kontynuować normalnie. Format Critic_Block dokładnie jak w design.md §3.2 dla resolved Strictness_Level.\n\nIF Critic_Block obecny → OK, kontynuuj normalnie.\n\nIF skipped (trivial) z prawidłowym HTML comment → OK, kontynuuj normalnie.\n\nNOTE: ten hook fokusuje się WYŁĄCZNIE na Critic_Block. DoD evidence jest egzekwowane przez senior-dev-dod-* hooki (które działają niezależnie). TDD jest egzekwowane przez tdd-guard.json. Security prewrite jest egzekwowany przez security-prewrite-check.json. NIE duplikuj ich w tej weryfikacji."
  }
}
```

### 6.2 `self-critic-high-risk-gate.kiro.hook` — preToolUse force paranoid

**Cel:** Wymusić paranoid Critic_Block dla każdej zmiany na ścieżce wysokiego ryzyka, niezależnie od oszacowania ryzyka pojedynczej zmiany przez agenta (Req 8.2, 8.4). Pattern matching jest źródłem prawdy.

**Plik:** `.kiro/hooks/self-critic-high-risk-gate.kiro.hook`

```json
{
  "enabled": true,
  "name": "Self Critic: High-Risk Gate (force paranoid)",
  "description": "Przed write/shell na ścieżce wysokiego ryzyka wymusza paranoid Critic_Block (Req 8.2, 8.4). Pattern matching nie pozwala agentowi argumentować 'ta zmiana jest niska-ryzyko mimo ścieżki'. NIE duplikuje senior-dev-dod-gate (ten waliduje DoD przed startem nowego taska) ani security-prewrite-check (ten skanuje secrety w content).",
  "version": "1",
  "when": {
    "type": "preToolUse",
    "toolTypes": ["write", "shell"]
  },
  "then": {
    "type": "askAgent",
    "prompt": "Self_Critic high-risk gate — przed wykonaniem tej operacji write/shell sprawdź czy target spełnia High_Risk_Context (zob. self-critic.md + design.md §3.4 High_Risk_Detector).\n\nHIGH-RISK PATH PATTERNS (pattern match jest źródłem prawdy — nie oceniaj 'ta zmiana jest niskiego ryzyka'):\n- .github/workflows/** (CI/CD pipelines)\n- **/Dockerfile*, **/docker-compose*.{yml,yaml}\n- **/k8s/**, **/kubernetes/**, **/helm/**\n- **/terraform/**, *.tf, *.tfvars, **/pulumi/**\n- **/migrations/**, **/migrate/**, **/prisma/schema.prisma, **/db/schema.sql, **/alembic/versions/**\n- **/.env, **/.env.local, **/.env.production, **/.env.staging, **/credentials.json, **/secrets/**\n- **/auth/**, **/rbac/**, **/permissions/**, **/security/**, **/middleware/auth*\n- .kiro/settings/mcp.json, .kiro/hooks/**\n- **/package.json, **/pnpm-lock.yaml, **/Cargo.{toml,lock}, **/go.{mod,sum}, **/requirements*.txt, **/pyproject.toml, **/poetry.lock\n- additional patterns from .kiro/settings/self-critic.json → additionalHighRiskPaths\n\nHIGH-RISK CONTENT PATTERNS (apply to write content / shell command):\n- Destructive SQL: DROP TABLE, TRUNCATE, DELETE FROM\n- Privilege escalation: GRANT ALL, GRANT ADMIN\n- Destructive shell: rm -rf, sudo\n- Hard-coded secrets: api_key=\"...\", token=\"<long string>\", private_key=...\n\nDECISION:\n\nIF target path matches ANY high-risk pattern OR write content matches ANY high-risk content pattern OR shell command writes to /etc, /usr, /var, /sbin, C:\\Windows, C:\\Program Files:\n  → Po wykonaniu tej operacji, NASTĘPNA odpowiedź agenta MUSI zawierać Critic_Block w trybie PARANOID (zob. design.md §3.2.3) z:\n    - pierwszą linią `Strictness escalated to paranoid: <konkretny powód, np. 'edits to .github/workflows/deploy.yml'>` (Req 11.2)\n    - polem 'Counter-arguments' (co powiedziałby senior dev L7)\n    - polem 'Risks if shipped as-is' z minimum 1 wpisem (Req 3.5)\n    - jeśli Confidence_Score < 4 → wyróżnione `🛑 Recommend pause for user review before proceeding` (Req 7.5)\n    - paranoid Critic_Block jest wymagany NIEZALEŻNIE od oszacowania ryzyka pojedynczej zmiany — pattern matching wygrywa (Req 8.2 explicitly)\n  → Override #no-critic, #critic-light, #critic-balanced — w High_Risk_Context są BLOKOWANE w stronę weakening (Req 1.5, 6.7, 12.5). #no-critic w high-risk → Critic_Block i tak się pokazuje z notką `Override #no-critic odrzucony — wysokie ryzyko (security/prod/infra). Powód: <konkretny>` jako pierwszą linią Critic_Block.\n  → IF nie masz wystarczających danych do paranoid review (np. nie znasz pełnego kontekstu zmiany, brakuje kluczowej dokumentacji) → fallback: zatrzymaj wykonanie i zapytaj usera o brakujące informacje przed proceeding (Req 8.4).\n\nIF target NIE jest high-risk → kontynuuj normalnie. Self_Critic (steering kontrakt) sam zdecyduje o resolved Strictness_Level zgodnie z kaskadą §3.3.\n\nNOTE: ten hook fokusuje się WYŁĄCZNIE na Self_Critic eskalacji do paranoid. DoD evidence (build/tests/lint logs) jest egzekwowane przez senior-dev-dod-* hooki — działają niezależnie i NADAL OBOWIĄZUJĄ. Security prewrite (no hardcoded secrets) jest egzekwowany przez security-prewrite-check.json — też niezależnie. Coordination z senior-dev-dod-gate (Req 8.6): jeśli oba hooki odpalą się w tej samej fazie, senior-dev-dod-gate ma pierwszeństwo (DoD evidence to twardsza brama niż review jakości intencji). Critic_Block dołączany jest PO zebraniu DoD evidence — w sequencingu nie obniża to bezpieczeństwa, bo Critic_Block i tak zostanie pokazany usere przed kolejnym taskiem."
  }
}
```

### 6.3 Coordination z istniejącymi hookami (Req 8.5, 8.6)

| Hook | Rola | Kolizja z Self_Critic? | Resolution |
|---|---|---|---|
| `senior-dev-dod-gate.kiro.hook` | preTaskExecution — wymaga DoD evidence przed startem nowego taska | Tak — oba odpalają się przy granicach tasków | **senior-dev-dod-gate ma pierwszeństwo** (Req 8.6). Self_Critic Critic_Block jest dołączany PO zebraniu DoD evidence. Jeśli `senior-dev-dod-gate` jest zdezaktywowany, Self_Critic wciąż czeka na DoD evidence (kontrakt steering, nie tylko hook). |
| `senior-dev-dod-reminder.kiro.hook` | postToolUse na write — przypomina o DoD po zmianie kodu | Nie | Działają równolegle. DoD evidence + Critic_Block są w tej samej odpowiedzi (osobne sekcje). |
| `tdd-guard.json` | preToolUse na write w `src/**` — przypomina o test-first | Nie | Self_Critic w `code` checkliscie sprawdza obecność testu (Req 4.1 punkt 3) — komplementarne do TDD red-green sequence. |
| `security-prewrite-check.json` | preToolUse na write — skanuje hardcoded secrets | Częściowo (oba sprawdzają content) | Komplementarne. `security-prewrite-check` to point-check przed write; Self_Critic to holistyczny review po. |
| `self-improvement-check.json` | (istniejący hook continuous-learning) | Nie | Działają niezależnie. |
| `post-task-summary.json` | Generuje raport po tasku | Nie | Działają niezależnie. |

**Sequencing przy code change na high-risk path:**

```
1. preToolUse fires:
   - security-prewrite-check.json   (secret scan)
   - tdd-guard.json                  (if src/**)
   - self-critic-high-risk-gate.kiro.hook  (sets force_paranoid flag for this turn)

2. Tool executes (fs_write etc.)

3. postToolUse fires:
   - senior-dev-dod-reminder.kiro.hook  (reminds about DoD)

4. Agent generates response:
   - First runs senior-dev DoD checks (build/tests/lint with logs)
   - Then runs Self_Critic pipeline (paranoid forced by step 1 flag)
   - Critic_Block appears AFTER DoD evidence section in response

5. preTaskExecution (for next task):
   - senior-dev-dod-gate.kiro.hook  (verifies DoD evidence in conversation history)
   - if missing → blocks next task start
```

---

## 7. Token_Budget_Calibration Procedure (Req 10.7-10.9)

**Cel:** Empiryczna walidacja limitów 200/400/700 tokenów na zestawie 18 kanonicznych przykładów (6 Output_Types × 3 Strictness_Levels), wykonywana raz w fazie design + raz na 90 dni.

### 7.1 Zestaw 18 kanonicznych przykładów

| # | Output_Type | Strictness | Scenariusz |
|---|---|---|---|
| 1 | code | light | Refactor 3-line function (rename variable) |
| 2 | code | balanced | Add error handling + null check to existing function |
| 3 | code | paranoid | Auth middleware change in `**/auth/**` |
| 4 | spec | light | Add 1 acceptance criterion to existing requirement |
| 5 | spec | balanced | New requirement section with EARS criteria + glossary updates |
| 6 | spec | paranoid | Spec for security-critical feature with 5+ requirements |
| 7 | business_doc | light | 1-paragraph executive summary |
| 8 | business_doc | balanced | WBR narrative (3 metrics, exception-based commentary) |
| 9 | business_doc | paranoid | Promo doc L5→L6 with 5 STAR stories |
| 10 | plan | light | Quick rollout plan (3 steps, no dependencies) |
| 11 | plan | balanced | Cross-team release plan (5 steps with verification, dependencies) |
| 12 | plan | paranoid | DB migration plan with rollback procedure (10+ steps) |
| 13 | reasoning | light | "Why X over Y" — 2-paragraph justification |
| 14 | reasoning | balanced | Architecture decision (3 alternatives, trade-offs) |
| 15 | reasoning | paranoid | Post-incident root cause analysis (5 Whys + counter-arguments) |
| 16 | mixed | light | Code snippet + 1-paragraph explanation |
| 17 | mixed | balanced | Spec change + accompanying code prototype |
| 18 | mixed | paranoid | Plan + code change + business justification (full integration) |

### 7.2 Methodology

```
For each example #N:
  1. Generate canonical Critic_Block manually following design.md §3.2 templates.
  2. Tokenize using project's tokenizer (default: tiktoken cl100k_base, OpenAI-compatible).
     Justification: agentopodobne LLM tokenizery są w tej rodzinie; 1 token ≈ 4 chars dla EN, ≈ 3 chars dla PL.
  3. Record measured_tokens.
  4. Compare against limit:
     - light:    target 200, allowed up to 240 (limit + 20% per Req 10.7)
     - balanced: target 400, allowed up to 480
     - paranoid: target 700, allowed up to 840
  5. If measured > 1.20 × limit → flag as overrun.

Aggregate:
  - If ANY of 18 overruns → adjust corresponding limit in design.md to next 100-token bucket above max measured value.
  - Update Req 10.1-10.3 BEFORE moving to implementation phase (Req 10.7).
  - Log result in lessons.md (format below).
```

### 7.3 lessons.md logging format

```markdown
## YYYY-MM-DD — Self_Critic Token Budget Calibration

**Calibration version:** v<N> (hash of self-critic.md + skill self-critic SKILL.md)
**Tokenizer:** tiktoken cl100k_base
**Trigger:** initial design / 90-day refresh / structure change

### Measurements

| # | Output_Type | Strictness | Measured | Limit | Headroom | Status |
|---|---|---|---|---|---|---|
| 1 | code        | light     | 142 | 200 | 29% | OK |
| 2 | code        | balanced  | 318 | 400 | 21% | OK |
| 3 | code        | paranoid  | 612 | 700 | 13% | OK |
| ... | ... | ... | ... | ... | ... | ... |

### Findings
- All 18 examples within 20% of limit ✅ — no design changes needed
[OR]
- Example #N (paranoid mixed) measured 845 tokens vs 700 limit (+20.7%) — limit raised to 900 in design.md §10.3 + Req 10.3.

### Action items
- [next calibration after 90 days OR after structure change]
```

### 7.4 Re-calibration triggers (Req 10.8)

- **Mandatory:** raz na 90 dni od ostatniej walidacji.
- **Mandatory:** po dodaniu pola w Critic_Block format (zmiana Req 2 lub Req 3).
- **Mandatory:** po zmianie checklist w Req 4.
- **Optional:** po zmianie LLM modelu / tokenizera.

### 7.5 Task w `tasks.md` (Req 10.9)

W fazie tasks.md MUSI istnieć task z frazą **"calibrate token budgets"** w tytule, dependency na zaimplementowanym `self-critic.md` steering + `self-critic` skill SKILL.md. Brak takiego taska = niekompletna implementacja per Holistic_Integration_Protocol (analogicznie do Property P8).

---

## 8. Continuous_Learning_Pipeline (Req 9 + 14)

### 8.1 Detekcja powtórzeń (Req 9.1)

```python
def check_repetition_for_lessons(current_finding: dict) -> LessonProposal | None:
    """
    Req 9.1 — gdy ten sam fingerprint pojawia się ≥3 razy w ostatnich 7 dniach
    AND lessons.md nie ma jeszcze entry dla tego patternu → zaproponuj wpis.
    """
    fingerprint = current_finding["fingerprint"]
    cutoff = datetime.utcnow() - timedelta(days=7)

    # Liczenie z aktywnego pliku (rotacja gwarantuje że zawiera ostatnie 30d — Req 14.6)
    matching = [
        rec for rec in read_jsonl(".kiro/knowledge/critic-history.jsonl")
        if rec["fingerprint"] == fingerprint
        and parse_iso(rec["timestamp"]) >= cutoff
    ]

    if len(matching) < 3:
        return None

    # Sprawdź czy lessons.md już nie ma wpisu o tym wzorcu
    if lessons_already_has(fingerprint):
        return None

    # Pobierz firstExampleSnippet z najwcześniejszego rekordu (P11)
    earliest = min(matching, key=lambda r: r["timestamp"])
    snippet = earliest.get("firstExampleSnippet")

    # Fallback to archive lookup if F1 jest zarchiwizowany (Req 14.10)
    if snippet is None:
        snippet = archive_lookup(fingerprint, deadline_seconds=5.0)

    return LessonProposal(
        fingerprint=fingerprint,
        pattern=earliest["normalizedPattern"],
        finding_type=earliest["type"],
        output_type=earliest["outputType"],
        occurrence_count=len(matching),
        time_window_days=7,
        first_example_snippet=snippet,                    # may be None
        archive_unavailable_reason=None if snippet else "archive unavailable: timeout/no decompressor",
    )
```

### 8.2 Format propozycji w Critic_Block (Req 9.2, 9.3)

Propozycja pojawia się jako `🔄 Could improve` (Propose_And_Ask — Self_Critic NIE zapisuje do `lessons.md` automatycznie per Req 9.3):

```markdown
🔄 Could improve: Lesson learned proposal — same finding seen 4× in last 7 days

Pattern: missing null check for <IDENT:get> in <FILE>:<NUM>
Finding type: risk
Output_Type: code

First example (from earliest occurrence):
  "missing null check for getUserId in deal-room-checklist.controller.ts:147"

Suggested addition to .kiro/knowledge/lessons.md:

```markdown
## 2026-05-13 — Recurring null check omissions for prefix-based getter calls

**Problem:** Functions named getX/findX/fetchX often return optional values, but call sites
often forget the null guard.
**Pattern:** missing null check for <IDENT:get> in <FILE>:<NUM>
**Solution:** wrap getter calls with `?? defaultValue` or `if (!result) return …`.
**Takeaway:** treat any get*/find*/fetch* return as potentially nullish in TypeScript/JS;
add explicit guard at every call site.
```

Apply by writing this entry to `.kiro/knowledge/lessons.md`?
```

Po zatwierdzeniu przez usera — agent wykonuje zwykły `fs_append` z tym entry. Nigdy nie zapisuje samodzielnie (Req 9.3).

### 8.3 Lessons.md citation w `⚠️ Risk` (Req 9.4)

Jeśli `lessons.md` ma już entry dla bieżącego fingerprint, Self_Critic w Critic_Block cytuje ten entry zamiast generować od zera:

```markdown
⚠️ Risk: Pattern previously documented in `.kiro/knowledge/lessons.md`

> **2026-05-13 — Recurring null check omissions for prefix-based getter calls**
> Pattern: missing null check for <IDENT:get>
> Solution: wrap with `?? defaultValue` or `if (!result) return …`

Bieżąca odpowiedź pasuje do tego patternu (4× w ostatnich 7 dniach). Apply known solution.
```

---

## 9. Failure Modes — Graceful Degradation Table

Per Req 3.11, 13.6, 14.7, 14.10.d — system MUSI graceful-degradować przy każdym znanym typie błędu, raportując HTML comment per Req 11.1.

| # | Trigger | Component | Behavior | HTML comment / Critic_Block emission | Reference |
|---|---|---|---|---|---|
| 1 | High_Risk_Detector throws / timeout (>5s) | Strictness_Resolver | Continue with current strictness (NIE re-attempt) | `<!-- self-critic: high-risk detection failed: <reason>, current strictness <level> -->` + Critic_Block first line `Strictness escalation failed: <reason>` | Req 3.11 |
| 2 | Triviality_Detector parse error (malformed markdown) | Triviality_Detector | Fail-safe to `non_trivial` | `<!-- self-critic: triviality parse error, defaulting to non_trivial -->` | Req 13.6 |
| 3 | Language detection ambiguous | Language detection cascade | Falls through det.1 → det.2 → det.3 → det.4 (TS) | `<!-- self-critic: language detection unavailable, normalized as ts -->` (only when det.4 used) | Req 14.3 det.4, P13 |
| 4 | Critic_History_Store write fails | append_finding | Continue without rais; pipeline continues, only repetition counting temporarily inactive | `<!-- self-critic: history store write failed: <reason> -->` | Req 14.7 |
| 5 | Critic_History_Store missing on first run | append_finding | Create empty file; NIE traktować braku jako błąd | (none — silent first-run) | Req 14.7 |
| 6 | Archive lookup native zlib unavailable | archive_lookup b.i | Fall through to b.ii (system binary) | (none unless final fallback fails) | Req 14.10 b.i → b.ii |
| 7 | Archive lookup system binary unavailable (`gzip`/`zstd` missing in PATH) | archive_lookup b.ii | Fall through to b.iii (mark unavailable) | (none unless final fallback fails) | Req 14.10 b.ii → b.iii |
| 8 | Archive lookup all fail / timeout 5s | archive_lookup | Return None; lesson proposal includes explicit note `first example archived; archive unavailable: <reason>` | `<!-- self-critic: archive lookup timeout after 5s -->` (only if timeout) | Req 14.10.d, P11 |
| 9 | `additionalArchivePaths` path inaccessible | archive_lookup | Skip that path, continue with next | (none — silent skip) | Req 14.11 |
| 10 | Config invalid JSON | Config loader | Use embedded defaults; warn explicit | `<!-- self-critic: config invalid JSON, using embedded defaults -->` | Req 12.3 |
| 11 | Config valid JSON but `defaultStrictness` value invalid | Config loader | Use 'balanced' (Req 3.9); warn explicit | Note in Critic_Block `Config defaultStrictness=<bad value> invalid; using 'balanced'` | Req 3.9 |
| 12 | Disabled tag user attempted | parse_strictness_tags | Tag silently ignored (no warning visible) | (none — silent ignore per Req 12.2 disabledTags semantics) | Req 12.2 |
| 13 | Token budget overflow after condensation | render Critic_Block | Path B condensation (top-1 per kind + note) | Note in Critic_Block `<N additional findings condensed — increase strictness to see all>` | Req 10.6, P7 |
| 14 | Confidence ≥ 5 but no runtime evidence | Critic_Block_Generator | Cap to 4; warn in note | Note in Critic_Block: `Confidence capped at 4 — no runtime evidence in turn` | Req 7.4, P5 |
| 15 | Self_Critic checklist evaluation throws on a question | run_internal_evaluation | Skip that question, continue with rest | (none if other questions produced findings) — else: `<!-- self-critic: checklist evaluation degraded — N questions skipped -->` | (defensive coding — not Req-specified, included as graceful default) |
| 16 | Auto-fix attempted on code/config block (P4 violation) | gate_auto_fix | Block; revert to Propose_And_Ask | (none — silent block; finding stays as 🔄 Could improve) | Req 5.3, 5.4, P4 |
| 17 | Critic_History_Store size > errorThresholdMb | maybe_emit_size_monitoring | Insert priority Risk in Critic_Block | `🛑 Critic_History_Store size critical: <size>MB > <error>MB` (priority Risk, first entry) | Req 14.13, P14 |
| 18 | `repo-language-stats.json` malformed | read_repo_language_stats | Fall through to det.3 | `<!-- self-critic: repo-language-stats malformed, falling to config defaultLanguageConvention -->` | Req 14.3 |

**Reguła ogólna:** żaden tryb degradacji NIE wstrzymuje generowania odpowiedzi (Req 3.11 wprost: "graceful degradation bez przerywania generowania odpowiedzi"). System zawsze produkuje albo Critic_Block albo HTML comment skip — nigdy "tichy" failure.

---

## 10. Property Test Mapping

Mapa Property → komponent uphołdający → test scenariusz w fazie tasks.md (PBT implementation).

| Property | Komponent (sekcja design) | Co testuje | Generator scenariuszy | Sugerowany test framework |
|---|---|---|---|---|
| **P1** Critic_Block determinism | §3.1 + §3.3 + §3.5 | Pure-function classify dla całej decyzji | Random `(content, msg, config, context)`; check identical inputs → identical outputs (×100 iter) | fast-check (TS) lub Hypothesis (Py) |
| **P2** Round-trip strictness | §3.2 + §3.3 | Tag → fields → tag bijection | Random Strictness_Level → tag → resolve → check fields → infer Strictness_Level | fast-check |
| **P3** High_Risk dominuje override | §3.3 + §3.4 | Override blocked when high-risk | Generate (high_risk_path | content_pattern, override_tag) → assert resolved=paranoid | fast-check |
| **P4** Auto_Fix nie dotyka kodu/configu | §3.7 | Byte-equal preservation of code blocks | Random markdown z mieszanymi blokami code/prose/config; apply auto-fix; assert byte-equal w blokach kodu | fast-check |
| **P5** Confidence ≤ 4 bez evidence | §3.2 Critic_Block_Generator | Confidence cap rule | Generate code-change response z/bez log fragments; assert max_confidence per case | fast-check |
| **P6** Idempotence Critic_Block | §3.2.4 + §3.6 | Fixed point under double critic | Generate Critic_Block, feed as input do drugiej critic, assert "Looks solid" | fast-check (manual driver) |
| **P7** Token budget invariant | §3.2.5 condensation | Token count ≤ limit per Strictness | Generate N findings (1..30) × strictness; tokenize; assert ≤ limit + 20% (calibrated) | fast-check + tiktoken |
| **P8** Holistic_Integration_Protocol | §11 ecosystem integration | File-system existence | Smoke test: assert skill-activation-map.md, index.md, lessons.md mają entry self-critic | jest/vitest unit test (filesystem) |
| **P9** Triviality_Detector determinism | §3.1 | Idempotency of `classify_triviality` | Random `(content, log)` × 8 languages × edge cases; double-call assert equal | fast-check |
| **P10** Critic_History_Store fingerprint stability | §3.8.2 | Pair-equivalence under cosmetic change | Generate finding pairs differing in (file, num, code, ident no-prefix); assert fingerprint equal. Generate semantically different pairs; assert fingerprint different | fast-check + hash assertions |
| **P11** First-example preservation invariant | §3.8.1 + §3.8.4 | Sequence invariant + archive cascade | Generate sequence of N findings same fingerprint; assert F1.snippet ≠ null, F2..Fn.snippet=null. Mock archive scenarios for cascade | fast-check + mocks |
| **P12** Triviality_Detector edge-case stability | §3.1 (covered by P9 generators) | Edge case generators inside P9 suite | Hardcoded edge cases ("OK.", "Tak.", "Done.") + 1-sentence-with-verb generator | (subset of P9 tests) |
| **P13** Language detection cascade safety | §3.8.2 detect_programming_language + §4.1 | Cascade always returns + stability over time | Mock state: file_ext|stats|config combinations; double-call assert stable | fast-check + mock fs |
| **P14** Size monitoring telemetry | §3.8.5 | Threshold invariant + cache idempotency | Mock filesystem size at boundaries (warn-1, warn, warn+, error-1, error, error+); double-call within 24h assert equal | fast-check + mock fs |

**Test budget per property:** minimum 100 iterations (zgodnie z PBT best practices i guidance ze steering `testing.md`). Każdy test tagowany komentarzem:

```typescript
// Feature: self-critic, Property P9: Triviality_Detector determinism
// Validates: Req 13.5, 13.7
test.prop([genResponseContent(), genExecutionLog()])(
  'classify_triviality is idempotent',
  (content, log) => {
    expect(classifyTriviality(content, log)).toBe(classifyTriviality(content, log));
  },
  { numRuns: 100 },
);
```

---

## 11. Ecosystem Integration Plan

Per Req 6.3, 9.5 + Holistic_Integration_Protocol z `rules-common.md`. Wszystkie zmiany wykonane w fazie tasks.md jako jawne tasks z DoD evidence.

### 11.1 Steering: `.kiro/steering/self-critic.md`

**Frontmatter (always-loaded):**
```yaml
---
inclusion: always
description: "Self_Critic — meta-warstwa jakości; format Critic_Block, strictness levels, integracja z ai-effort/agent-patterns/senior-dev"
---
```

**Sekcje wymagane (Req 6.3 mapowanie do reszty):**

```markdown
# Self Critic — Meta-warstwa jakości

## Cel
[1-akapit cel — auto-uruchomiony review przed każdą nietrywialną odpowiedzią]

## Kontrakt
[Reguły: kiedy odpalany, format Critic_Block, 3 strictness levels — link do design.md §3.1-3.3]

## Embedded defaults (fallback gdy brak .kiro/settings/self-critic.json)
[YAML defaults z sekcji 4.2 design.md]

## High_Risk_Context — patterns
[Lista globów z §3.4 + content patterns; fallback jeśli config niedostępny]

## Override tags
- `#critic` — force Critic_Block dla trywialnych
- `#no-critic` — skip (poza High_Risk)
- `#critic-light` / `#critic-balanced` / `#critic-paranoid` — level override

## Spięcie z resztą ekosystemu

### Co Self_Critic dodaje (ortogonalnie)
- **Sense check + Correctness review** PRZED zwrotem odpowiedzi do usera (każdy Output_Type)
- **Confidence_Score 1-5** widoczny dla usera
- **Counter-arguments** w paranoid (krytyk wyłapujący błędy)

### Co Self_Critic NIE robi (delega do innych)
- **DoD evidence collection** (build/tests/lint logs po zmianach kodu) → `senior-dev.md` Skill 3 + hook `senior-dev-dod-gate.kiro.hook`. Self_Critic w `code` cytuje pointer.
- **Runtime verification** (uruchomienie testów, build) → `verification-loop` skill + hook `senior-dev-dod-reminder.kiro.hook`.
- **Security audit od zera** → `security-review` skill jako sub-tool.
- **TDD red-green sequence enforcement** → hook `tdd-guard.json`.
- **Pattern extraction & lessons.md persistence** → `continuous-learning.md` (Self_Critic tylko *proponuje* wpisy via Propose_And_Ask).

### Pliki ekosystemu używane przez Self_Critic
- `.kiro/settings/self-critic.json` — config (Req 12)
- `.kiro/knowledge/critic-history.jsonl` — history store (Req 14)
- `.kiro/knowledge/repo-language-stats.json` — language detection (Req 14.3 det.2)
- `.kiro/knowledge/lessons.md` — propose entries (Req 9)
- `.kiro/skills/self-critic/SKILL.md` — progressive checklists (Req 4)

### Powiązane steering
- `ai-effort.md` — MAX reasoning depth (Self_Critic dodaje *widoczny output* tej głębokości)
- `agent-patterns.md` — RIPER, verification loop, fail-fast (Self_Critic używa fail-fast w Triviality parse error)
- `senior-dev.md` — 11 żelaznych skilli (Self_Critic linkuje do Skill 3 DoD i Skill 4 surgical scope; nie duplikuje)
- `continuous-learning.md` — pipeline lessons (Self_Critic zasila przez Critic_History_Store)
- `rules-common.md` — Holistic_Integration_Protocol (Self_Critic wymaga aktualizacji 3 plików ekosystemu)
- `coding-standards.md` — naming, formatting (Self_Critic używa w `code` checkliscie)

## Hooki egzekwujące
- `.kiro/hooks/self-critic-pre-response.kiro.hook` — agentStop nudge
- `.kiro/hooks/self-critic-high-risk-gate.kiro.hook` — preToolUse force paranoid
[notatka o niedyplikacji z senior-dev-dod-* / security-prewrite-check / tdd-guard]
```

### 11.2 Skill: `.kiro/skills/self-critic/SKILL.md`

**Frontmatter:**
```yaml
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
```

**Struktura sekcji:**

```markdown
# Self Critic

## Kiedy używać
[Aktywuje się automatycznie zgodnie z self-critic.md steering. Manual activation: `#critic` tag w wiadomości.]

## Instrukcje
[Pipeline z design.md §2.2 — 9 kroków]

## Related Skills
- `code-review` — Self_Critic używa jako sub-tool dla code Output_Type
- `security-review` — aktywowany dla auth/RBAC/secret changes
- `verification-loop` — owns runtime checks (Self_Critic NIE duplikuje)
- `tdd-workflow` — Self_Critic sprawdza obecność testu (komplementarne)
- `eval-harness` — Self_Critic używa pojęć grader / pass@k
- `audit-context-building` — Self_Critic używa dla deep code review
- `differential-review` — Self_Critic używa dla code change scope analysis
- `sharp-edges` — Self_Critic cytuje dla `code` checkliscie footgun detection
- `ask-questions` — Self_Critic eskaluje gdy brak wystarczających danych do paranoid
- `continuous-learning` — Self_Critic zasila pipeline przez Critic_History_Store

## Cross-domain checklists

### Code Output Type
[8 pytań z design.md §3.6.1]

### Spec Output Type
[7 pytań z §3.6.2]

### Business Doc Output Type
[7 pytań z §3.6.3]

### Plan Output Type
[7 pytań z §3.6.4]

### Reasoning Output Type
[6 pytań z §3.6.5]

## Przykłady
[3-4 konkretne Critic_Block dla różnych Output_Types i Strictness_Level]

## Anty-wzorce
- Pomijanie Critic_Block dla nietrywialnych odpowiedzi z powodu "wygody"
- Inflowanie Confidence_Score do 5 bez runtime evidence
- Auto-fixing kodu (P4 violation)
- Generowanie sztucznych findings żeby wypełnić paranoid (Req 2.6 — `Looks solid` jest dozwolone w light/balanced; w paranoid tax wpisuje 1 plausible Could improve)
- Duplikowanie DoD evidence collection (to robi senior-dev.md)
```

### 11.3 Aktualizacja `.kiro/steering/skill-activation-map.md`

Dodać sekcję `## Self_Critic activation map`:

```markdown
## Self_Critic activation map

| Output_Type / Trigger | Skill section to load |
|---|---|
| Modyfikacja `**/*.{ts,tsx,js,jsx,py,go,java,rs,cpp,kt,kts,swift,rb}` | `self-critic#code` |
| Modyfikacja `.kiro/specs/**/{requirements,design,tasks}.md` | `self-critic#spec` |
| Marker `Working Backwards`, `## Tenets`, `WBR Metrics`, `STAR story` w response | `self-critic#business_doc` |
| Numerowane kroki + verification markers | `self-critic#plan` |
| >3 logical steps + alternatives discussed | `self-critic#reasoning` |
| Multiple matches above | `self-critic` UNION wszystkich relevantnych sekcji (mixed) |

| Path pattern | Force paranoid |
|---|---|
| `.github/workflows/**`, `**/Dockerfile*`, `**/docker-compose*`, `**/k8s/**`, `**/migrations/**`, `**/auth/**`, `**/.env*`, `.kiro/settings/mcp.json`, `.kiro/hooks/**` | yes |
```

### 11.4 Aktualizacja `.kiro/steering/index.md`

W sekcji `## Always (ładowane zawsze)` dodać:
```markdown
- `self-critic` — meta-warstwa jakości (Critic_Block, 3 strictness levels, progressive checklists per Output_Type)
```

W sekcji `## Manual Commands (wywoływane przez # w czacie)` dodać podsekcję:
```markdown
### Self Critic
- `#critic` — force Critic_Block dla trywialnych odpowiedzi
- `#no-critic` — skip Critic_Block (blokowane w High_Risk_Context)
- `#critic-light` / `#critic-balanced` / `#critic-paranoid` — strictness override
- `#critic-explain` — rozszerzone wyjaśnienie ostatniego Critic_Block
```

### 11.5 POC entry w `.kiro/knowledge/lessons.md`

Per Property P8 + Req 9.5 — dowód że pipeline działa. Wpis dodawany w fazie tasks.md jako jeden z pierwszych:

```markdown
## YYYY-MM-DD — Self_Critic POC entry (Holistic_Integration_Protocol P8)

**Source:** wprowadzenie skill `self-critic` do ekosystemu Kiro Power Agent.

**Problem:** brak meta-warstwy jakości — agent mógł zwrócić nietrywialną odpowiedź bez sense check, correctness review, lub Confidence_Score, co wymagało od usera ręcznej walidacji każdej zmiany.

**Solution:** dodano steering `self-critic.md` + skill `self-critic` + 2 hooki (`self-critic-pre-response`, `self-critic-high-risk-gate`) + Critic_History_Store + integracja z continuous-learning.

**Takeaway:** wszystkie nowe komponenty ekosystemu MUSZĄ przejść Holistic_Integration_Protocol — aktualizacja skill-activation-map.md, index.md, i POC entry w lessons.md (jak ten). Brak któregokolwiek z 3 = niekompletna integracja per Property P8.

**Verification:**
- skill-activation-map.md: dodano sekcję `Self_Critic activation map` z patternami file → skill section.
- index.md: dodano `self-critic` w sekcji Always + sub-sekcję Self Critic w Manual Commands.
- lessons.md: ten wpis jest POC.

**Related:** Req 6.3, Req 9.5, Property P8, design.md §11 Ecosystem integration plan.
```

### 11.6 `.gitignore` aktualizacja (Req 14.8)

Dodać:
```
.kiro/knowledge/critic-history.jsonl
.kiro/knowledge/critic-history-archive-*.jsonl
.kiro/knowledge/critic-history-archive-*.jsonl.gz
.kiro/knowledge/critic-history-archive-*.jsonl.zst
```

Wyjątek: `.kiro/knowledge/critic-history.jsonl.template` (pusty plik dokumentujący strukturę) — committed.

---

## Error Handling

Wszystkie ścieżki błędów są wymienione w sekcji Failure Modes (Graceful Degradation Table). Reguły ogólne:

1. **Żadnych throwów do agent runtime z self-critic pipeline.** Każdy `try/except` produkuje albo `(html_comment, fallback_value)` albo cichy fallback (gdy degradacja jest oczywista i nie wymaga sygnalizacji).

2. **Wszystkie HTML comments mają jednolity prefix `self-critic:`** (Req 11.1 wzorzec) dla łatwego grep'owania w transkryptach.

3. **Błędy krytyczne (rzadkie) idą jako `🛑` Risk z najwyższym priorytetem w Critic_Block**, nie jako exception. Przykłady:
   - `🛑 Critic_History_Store size critical: 250MB > 200MB` (Req 14.13)
   - `🛑 Recommend pause for user review before proceeding` (Req 7.5)

4. **NIE swallowuj błędów cicho.** Każdy fallback path ma odpowiadający HTML comment albo wpis w Critic_Block — user zawsze widzi że coś poszło nie tak.

5. **Distinguish "expected degradation" vs "real bug":**
   - Expected: archive native zlib unavailable → fall to system binary (no warning, that's design intent).
   - Real bug: parse error in `normalize_finding` → HTML comment + fallback to raw text fingerprint.

6. **Concurrency:** `critic-history.jsonl` jest append-only single-writer (jedna sesja agent na maszynę). Jeśli concurrent write byłby wykryty (advisory file lock fails) → emit comment i pomiń zapis, NIE czekaj na lock (per Req 14.7 graceful degradation).

---

## Testing Strategy

### Dual approach (zgodnie z Property-Based Testing OK)

Self_Critic spełnia kryteria PBT applicability:
- Pure functions (Triviality_Detector, normalize_finding, Strictness_Resolver, classify_output_types) — Property 9, 10, 13, 1.
- Universal properties hold across input space (Properties P1-P14 explicitly).
- Large input space (response content, user messages, file contexts).
- Cost-effective do uruchamiania 100+ iteracji (no AWS calls — wszystko in-memory + filesystem mocks).

**Wyjątki — non-PBT:**
- Hook pliki JSON są deklaratywne → smoke / schema validation.
- Steering markdown → manual review (treść, nie behavior).
- Skill SKILL.md → smoke (frontmatter present, sections present).

### 13.2 Test pyramid

| Layer | Coverage | Framework | Examples |
|---|---|---|---|
| **Unit (PBT)** | 13 properties (P1-P11, P13, P14; P12 jako edge generators inside P9) | fast-check (TS) lub Hypothesis (Py) — wybór per implementation language | §10 Property Test Mapping |
| **Unit (example)** | Edge cases dla checklist content (each Output_Type ma ≥1 example test per checklist question) | jest/vitest (TS) lub pytest (Py) | "code checklist flags missing null check on `getUserId()`" |
| **Integration** | Hook coordination, lessons.md proposal flow, archive lookup | jest/vitest + filesystem fixtures | "self-critic-high-risk-gate sets force_paranoid + senior-dev-dod-gate verifies DoD evidence in correct order" |
| **Smoke** | File existence + JSON schema validity | filesystem checks | `assert exists('.kiro/skills/self-critic/SKILL.md')`, `validate(config, schema)` |
| **Calibration** | Token budget calibration on 18 canonical examples | tiktoken + manual fixtures | §7 Token_Budget_Calibration |

### 13.3 PBT configuration per Req 10 + steering `testing.md`

- **Minimum iterations:** 100 per property (default fast-check `numRuns: 100`).
- **Tag każdego testu:** `Feature: self-critic, Property P<N>: <title>` w komentarzu nad `test.prop(...)`.
- **Każdy property test odsyła do design.md sekcji**, która ją upholdsuje (np. `// Implements: design.md §3.1 Triviality_Detector`).
- **Generator stability:** wszystkie generatory są deterministycznie seedowane w CI (`fc.assert(prop, { seed: 42, numRuns: 100 })`); poza CI seed jest losowy ale logowany przy fail.

### 13.4 Generators design (kluczowe dla PBT quality)

```typescript
// fast-check arbitraries (TS example — to be ported to Hypothesis if implementation in Py)

const arbStrictness = fc.constantFrom("light", "balanced", "paranoid");

const arbOutputType = fc.constantFrom("code","spec","business_doc","plan","reasoning","mixed");

const arbLanguage = fc.constantFrom("pl","en","de","es","fr","it","cs","pt","unknown");

const arbResponseContent = fc.oneof(
  // trivial responses
  fc.constantFrom("Tak.", "OK.", "Done.", "Zrobione.", "Got it."),
  // single-sentence with verb
  fc.tuple(arbLanguage, fc.string({ minLength: 4, maxLength: 30 }))
    .map(([lang, words]) => makeSimpleSentence(lang, words)),
  // with code block
  fc.tuple(
    fc.constantFrom("ts","py","go","kt"),
    fc.string({ minLength: 10, maxLength: 200 })
  ).map(([lang, code]) => `Tu jest opis.\n\n\`\`\`${lang}\n${code}\n\`\`\``),
  // long prose with logical steps
  fc.array(fc.string({ minLength: 4, maxLength: 50 }), { minLength: 5, maxLength: 20 })
    .map(arr => arr.join(". ") + "."),
);

const arbExecutionLog = fc.array(
  fc.record({
    tool: fc.constantFrom("fs_write","fs_append","str_replace","read_file","grep_search"),
    path: fc.string(),
  }),
  { maxLength: 10 }
);

const arbHighRiskPath = fc.constantFrom(
  ".github/workflows/deploy.yml",
  "src/auth/middleware.ts",
  ".env.production",
  "migrations/001_init.sql",
  "Dockerfile",
);

const arbBenignPath = fc.constantFrom(
  "README.md",
  "src/utils/helpers.ts",
  "docs/notes.md",
);

const arbConfig = fc.record({
  defaultStrictness: fc.option(arbStrictness, { nil: undefined }),
  outputTypesEnabled: fc.option(fc.array(arbOutputType, { minLength: 1, maxLength: 6 })),
  additionalHighRiskPaths: fc.option(fc.array(fc.string())),
  disabledTags: fc.option(fc.array(fc.constantFrom("#no-critic","#critic","#critic-light"))),
  lessonsAutoPropose: fc.option(fc.boolean()),
  defaultLanguageConvention: fc.option(fc.constantFrom("ts","js","py","rb","rs","kt","go","java","swift")),
});
```

Dla normalize_finding (P10):

```typescript
const arbFindingPair = fc.record({
  baseTemplate: fc.constantFrom(
    "missing null check for {IDENT} in {FILE}:{NUM}",
    "function {IDENT} returns {CODE}",
    "unhandled error in {FILE}:{NUM}",
  ),
  ident1: fc.constantFrom("getUserId", "fetchData", "validatePayload"),
  ident2: fc.constantFrom("getEmail", "fetchUser", "validateRequest"),
  file1: fc.constantFrom("controller.ts", "service.ts", "handler.ts"),
  file2: fc.constantFrom("helper.ts", "utils.ts", "model.ts"),
  num1: fc.integer({ min: 1, max: 999 }),
  num2: fc.integer({ min: 1, max: 999 }),
}).map(({ baseTemplate, ident1, ident2, file1, file2, num1, num2 }) => ({
  finding_a: instantiate(baseTemplate, { IDENT: ident1, FILE: file1, NUM: num1 }),
  finding_b: instantiate(baseTemplate, { IDENT: ident2, FILE: file2, NUM: num2 }),
}));

// P10 test: same baseTemplate (semantic identity) + different placeholder values
// → identical fingerprint
test.prop([arbFindingPair])(
  'P10: cosmetic difference produces identical fingerprint',
  ({ finding_a, finding_b }) => {
    const fpA = computeFingerprint(normalize(finding_a, 'ts'));
    const fpB = computeFingerprint(normalize(finding_b, 'ts'));
    expect(fpA).toBe(fpB);
  },
  { numRuns: 100 },
);
```

### 13.5 Filesystem-dependent tests

- **Critic_History_Store** tests use temp directory (`fs.mkdtempSync`).
- **Archive lookup cascade** tests use mock `subprocess.run` to simulate `gzip`/`zstd` availability.
- **`repo-language-stats.json`** tests use in-memory fixtures.
- **Smoke tests for ecosystem integration** read actual files from `.kiro/` (CI runs against real workspace).

### 13.6 CI integration

```yaml
# .github/workflows/self-critic-tests.yml (sketch — added in fazie tasks)
name: Self_Critic Tests
on: [push, pull_request]
jobs:
  pbt:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pnpm install
      - run: pnpm test -- self-critic.pbt.spec.ts --run
      - run: pnpm test -- self-critic.smoke.spec.ts --run
      - run: pnpm test -- self-critic.integration.spec.ts --run
  calibration:
    runs-on: ubuntu-latest
    if: github.event_name == 'schedule' || contains(github.event.head_commit.message, 'recalibrate')
    steps:
      - run: pnpm test -- self-critic.calibration.spec.ts --run
```

### 13.7 Manual review checklist (for spec/business_doc/plan/reasoning checklist content)

Niektóre aspekty checklist są jakościowe (np. "czy customer-centric framing jest widoczny" w business_doc) i NIE są mechanically testable. Dla tych:
- Manual review `.kiro/skills/self-critic/SKILL.md` w fazie tasks.md przez maintainera (1 task).
- Cytowanie istniejących skills (`amazon-leadership-principles`, `wbr-narrative-writer`) jako anchor — Self_Critic w runtime używa ich semantyki, nie wymyśla od zera.
- Iteracja na podstawie real-use feedback (Continuous_Learning_Pipeline zasila lessons.md, które poprawiają checklisty w v1.1, v1.2 itd.).

---

## 14. Open Questions / Decyzje do walidacji

Lista punktów które wymagają potwierdzenia / iteracji w fazie tasks lub po pierwszym pilocie:

1. **Token budget v1.0 == 200/400/700 czy zmieniony?** — odpowiedź po wykonaniu Token_Budget_Calibration na 18 przykładach (§7). Jeśli >20% overrun, limity podniesione w design + Req 10.1-10.3.
2. **Tokenizer wybór (tiktoken cl100k_base vs alternatywy)** — domyślnie cl100k_base ze względu na compatibility z Claude/GPT family; opcjonalnie konfigurowalne w v1.1.
3. **Język dla lessons.md proposed entries** — auto-detect z bieżącej sesji (zgodnie z `style.md`). Jeśli mixed-language workflow, jaki język wygrywa? Decyzja: język `firstExampleSnippet` (najczęściej EN dla code findings, PL dla business_doc).
4. **`#critic-explain` (Req 11.4) — interaction model** — czy odpowiedź ma format Critic_Block on Critic_Block? Decyzja: tak, plus added "How I reached each finding" sekcja.
5. **Pierwszy pilot** — który projekt? Rekomendacja: Kiro Power Agent (samohostujące), potem G-BOSS MVP (high-risk path heavy), potem Strong Finisz (mostly code, simple).

---

## 15. Implementation Phasing (high-level — szczegóły w tasks.md)

| Phase | Cel | DoD |
|---|---|---|
| **Phase 1 — Steering + Skill** | Plik `.kiro/steering/self-critic.md` + skill `self-critic` SKILL.md z 5 sekcjami | Manual review 2 plików; entries w skill-activation-map.md + index.md (P8) |
| **Phase 2 — Hooks** | 2 hooki JSON; coordination notes z senior-dev-dod-* | Smoke test obu hooków loaduje się bez crash; przegląd promptów ręczny |
| **Phase 3 — Critic_History_Store + Continuous_Learning_Pipeline** | Implementacja jako pure functions + filesystem operations; SHA-256 fingerprinting; archive lookup cascade | PBT P9, P10, P11, P13, P14; integration test propose-lesson flow |
| **Phase 4 — Triviality_Detector + Strictness_Resolver + Output_Type_Classifier** | Pure-function classifiers per pseudokod | PBT P1, P2, P3, P9, P12 |
| **Phase 5 — Critic_Block_Generator + condense_findings + Auto-fix gate** | Render templates per strictness; condensation Path A/B; P4 enforcement | PBT P4, P5, P6, P7 |
| **Phase 6 — Token_Budget_Calibration** | Run 18 canonical examples; log results in lessons.md | Wszystkie 18 ≤ limit + 20%; jeśli nie, update Req 10.1-10.3 |
| **Phase 7 — Pilot integration** | Włączenie hooków enabled=true; observation period 7 days | Critic_History_Store rośnie; Continuous_Learning proposes ≥1 lesson |
| **Phase 8 — Holistic_Integration_Protocol completeness check** | POC entry w lessons.md; gitignore update; .config.kiro entry verified | Wszystkie 3 P8-required updates obecne |

---

## 16. Risks & Mitigations

| Ryzyko | Impact | Mitigation |
|---|---|---|
| Critic_Block staje się szum (user disengaged) | Reduces value; users dodają `#no-critic` ad-hoc | Token budget cap (Req 10) + condensation algorithm + `Looks solid` shortcut (Req 2.6) — minimalizujemy noise |
| Triviality_Detector klasyfikuje za szeroko jako trivial → missing reviews | Quality regression | Fail-safe to non_trivial (Req 13.6); High_Risk_Context bypasses (Req 1.5); 18-example calibration weryfikuje |
| Critic_History_Store rośnie unbounded → disk pressure | Operational | Rotation 30 days (Req 14.6) + size monitoring (Req 14.13, P14) + 30-day verify task in tasks.md (Req 14.14) |
| Multilingual whitelist false-positives (np. "argue" matched as PL `-uje`) | Triviality miscalassification | Per-language regex aktywowany TYLKO dla wykrytego języka (Req 13.8 — explicit "nie kombinować końcówek z różnych języków") |
| Auto-fix violates P4 invariant | Korupcja kodu | `gate_auto_fix` BEFORE każdego fix; PBT P4 z 100 iter; double-check span overlap |
| Token tokenizer mismatch (tiktoken vs actual LLM) → Critic_Block przekracza realny limit | LLM context overflow | Calibration with 20% headroom (Req 10.7); fallback: agent może dać krótszy Critic_Block jeśli detect overflow |
| Hook coordination kolizja `senior-dev-dod-gate` blokuje Self_Critic w ważnych momentach | Quality gap | Sekwencja per §6.3 — `senior-dev-dod-gate` ma pierwszeństwo, Critic_Block dołączany PO DoD evidence; nigdy nie tracony |
| Archive lookup cascade fails silently → lesson proposal bez snippetu staje się niewytestowany | Quality of lessons drops | Explicit nota `archive unavailable: <reason>` per Req 14.10.d (P11); user widzi że snippet brak; proposal nadal użyteczny dla pattern |

---

## 17. Summary

Self_Critic dodaje **6 artefaktów** + **3 ecosystem integrations** + **18 sub-checks per turn** (silent), wszystko spojone deterministycznymi pure functions opisanymi w §3 i §4. **14 PBT properties** (sekcja 5) + **smoke testy P8** + **calibration procedure** (§7) gwarantują że meta-warstwa jakości jest sama-w-sobie jakościowo zweryfikowana.

Kluczowe decyzje designu:
- **Pattern matching > agent judgment** dla High_Risk_Context (Req 8.2 wprost; pseudokod §3.4).
- **Pure functions > LLM evaluation** dla Triviality_Detector (Req 13.5; §3.1).
- **Fingerprint-based learning** zamiast pełnego storage (transient feedback per Req 11.5; §3.8).
- **Graceful degradation everywhere** (sekcja 9 jednolita tabela; HTML comments wszędzie).
- **NIE duplikacja** istniejących mechanizmów (DoD, verification-loop, security-review, TDD) — Self_Critic używa ich jako sub-tools z explicit pointer (Req 6.1-6.5; §1.2 + §11.1).

Faza implementacji w tasks.md MUSI zawierać:
- 14 PBT property tests (P1-P11, P13, P14; P12 jako generators inside P9).
- Token_Budget_Calibration task (Req 10.9 wymaga frazy "calibrate token budgets" w tytule).
- Critic_History_Store 30-day verify task (Req 14.14 wymaga frazy "verify archive size growth pattern after 30 days of usage").
- Holistic_Integration_Protocol completeness validation (P8: skill-activation-map.md + index.md + lessons.md POC entry).
