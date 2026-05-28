# Next-Steps Ordering — Standard kolejności sekcji odpowiedzi

## Cel

Ten steering plik kodyfikuje **wiążącą kolejność sekcji** w odpowiedziach
agenta zawierających raport z wykonanej pracy. Decyzja właściciela repo:
"Następne kroki / propozycje" zawsze JAKO OSTATNIA SEKCJA, po Self-Critic
i po DoD Audit.

## Reguła (WIĄŻĄCA)

W każdej odpowiedzi która spełnia warunki **Skill 8** (`senior-dev.md`)
albo zawiera Self-Critic Review (per `self-critic.md`), kolejność sekcji
musi być następująca:

1. **Treść merytoryczna** — co zostało zrobione, opis zmian, kluczowe
   decyzje, fragmenty logów, błędy które wystąpiły i jak zostały
   rozwiązane.
2. **Self-Critic Review** (`## 🔍 Self-Critic Review`) — sense check,
   correctness, gaps & edge cases, quality level, alternative considered,
   Confidence_Score N/5. Format zgodny z `self-critic.md` design.md §3.2
   dla resolved Strictness_Level.
3. **DoD Audit** (`## ✅ DoD Audit Passed` / `## ⚠️ DoD Audit Failed`) —
   evidence per Skill 3 (`senior-dev.md`): build/test/lint logs, commit
   hash, push state. Self-Critic Review NIE zastępuje DoD Audit — to są
   dwa różne kontrole (jakość intencji vs evidence wykonania).
4. **Następne kroki / propozycje** — ZAWSZE OSTATNIA SEKCJA. Jeśli
   nic sensownego nie sugerujesz dla bardzo drobnych zmian — można
   pominąć, ale NIGDY nie umieszczać przed Self-Critic albo DoD.

## Dlaczego ta kolejność

User decyzję "co dalej" podejmuje na podstawie pełnego obrazu:
1. **Co zrobiliśmy** (treść).
2. **Co krytyk widzi jako słabe punkty** (Self-Critic).
3. **Co zostało udokumentowane jako działające** (DoD).
4. **Co warto zrobić następnie** (Następne kroki).

Odwrócenie kolejności (np. propozycje przed self-critic) prowadzi do tego,
że user akceptuje "co dalej" zanim zobaczy że obecna zmiana ma gap
zidentyfikowany przez krytyka — i wpada w spiralę narastającego długu.

## Warunki linkowania Self-Critic ↔ Następne kroki

Reguła nadrzędna: **Self-Critic informuje propozycje "Następne kroki"**.

Jeśli Self-Critic zidentyfikował gap, edge case nie pokryty, weak property,
wątpliwą decyzję — sekcja "Następne kroki" musi mieć ten gap **pierwszym
punktem**. Format:

```markdown
### Następne kroki (propozycja, nie wykonanie)

1. **Naprawa gap X** zidentyfikowanego w Self-Critic Review:
   [konkretne działanie, plik, kontekst]
2. [Następne propozycje rytmu / slice'ów / refactorów]
```

Jeśli DoD wykrył niezweryfikowany element (np. "nie udało się uruchomić
testów z powodu brakującego runtime") — pierwszy punkt = jego weryfikacja:

```markdown
### Następne kroki (propozycja, nie wykonanie)

1. **Weryfikacja niezweryfikowanego elementu Y** wymienionego w DoD Audit:
   [komenda / kontekst do uruchomienia]
2. [Następne propozycje]
```

Jeśli zarówno Self-Critic jak DoD czyste i nie ma nic do dopisania —
"Następne kroki" zawiera tylko czysto strategiczne propozycje (kolejny
slice, refactor, większy scope). Format dotychczasowy (lista propozycji
bez priorytetu z gap/DoD).

## Kiedy NIE pomijać "Następne kroki"

- Po nietrywialnej zmianie kodu (jak Skill 8 raport definiuje).
- Po slice'u rytmu (PBT, refactor, feature increment).
- Po debugowaniu które dało nową lekcję.
- Po krytycznej decyzji architektonicznej (ADR-grade).

## Kiedy MOŻNA pominąć "Następne kroki"

- Bardzo drobne zmiany (1-2 linie, typo fix, prefix change).
- Read-only requests (user pyta o status, listę plików, opis kodu — bez zmian).
- Trivial responses (per `self-critic.md` Triviality_Detector).

## Kompatybilność z innymi standardami

- **`senior-dev.md` Skill 8** — zawiera ten sam standard (źródło prawdy
  dla pełnego formatu raportu). Ten plik dodaje wyłącznie dyspozycję
  *kolejności sekcji* i regułę linkowania Self-Critic ↔ Następne kroki.
- **`self-critic.md`** — definiuje treść Critic_Block per Strictness_Level.
  Ten plik nie zmienia treści Critic_Block, tylko jego pozycję w odpowiedzi.
- **`agent-patterns.md`** — verification loop, RIPER. Ten plik
  komplementarny: VL i RIPER definiują *jak* się weryfikuje, ten plik
  *jak* prezentuje wynik weryfikacji.
- **`continuous-learning.md`** — gap zidentyfikowany w Self-Critic
  i przeniesiony do "Następne kroki" jest naturalnym kandydatem do wpisu
  w `lessons.md` jeśli pattern się powtarza (≥3 wystąpienia w 7d, per
  Continuous_Learning_Pipeline). Ten plik nie wymusza tego — wymusza
  tylko *widoczność* gapów w propozycjach następnych kroków.

## Egzekucja

Ten plik jest **always-loaded** (default behaviour). Każda sesja Kiro
w tym workspace wczytuje go automatycznie. Naruszenie kolejności =
naruszenie kontraktu — w next-turn hook `self-critic-pre-response` można
rozszerzyć o weryfikację kolejności, ale na MVP tej weryfikacji nie ma —
kontrakt steeringa jest defaultem.

## Decyzja

Decyzja podjęta przez właściciela repo (Łukasz Dzieciaszek, lddzieci) na
2026-05-21. Powód: "Chcę zobaczyć krytykę i evidence ZANIM zobaczę
propozycje kolejnych kroków — żeby decyzja co dalej była podejmowana
z pełną wiedzą o stanie aktualnej zmiany". Single source of truth dla
formatu: ten plik + `senior-dev.md` Skill 8.
