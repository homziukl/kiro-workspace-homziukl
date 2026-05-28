# Auto-Correct Gaps — Self-Critic i DoD jako autokorekta

## Cel

Ten steering plik kodyfikuje **wiążącą zmianę zachowania**: Self-Critic
Review i DoD Audit nie są listą kontrolną dla usera — są **autokorektą
agenta**. Każdy gap zidentyfikowany przez Self-Critic albo niezweryfikowany
element wykryty w DoD MUSI być przeanalizowany w tej samej sesji,
sklasyfikowany jako critical/non-critical, i naprawiony jeśli critical
(albo jasno uzasadnione skip jeśli non-critical) — ZANIM odpowiedź
zostanie zwrócona userowi.

User otrzymuje **gotowy etap**, nie listę "do przemyślenia".

## Reguła (WIĄŻĄCA)

W każdej odpowiedzi która zawierałaby Self-Critic Review albo DoD Audit:

1. **Zidentyfikuj wszystkie gaps / niezweryfikowane elementy / weak
   properties / wątpliwe decyzje** — tak jak dotychczas.
2. **Sklasyfikuj każdy** jako CRITICAL albo NON-CRITICAL (kryteria niżej).
3. **Napraw każdy CRITICAL gap w tej samej sesji** — bez czekania na
   user feedback. Pokaż w odpowiedzi co znalazłeś i co naprawiłeś.
4. **Pokaż NON-CRITICAL gaps** z uzasadnieniem dlaczego nie zostały
   naprawione (deferred do user decyzji albo intentionally accepted).
5. **Re-weryfikuj** po naprawkach — pełna pętla DoD evidence ponownie.

User powinien dostać odpowiedź w formacie:

```markdown
## 🔍 Self-Critic Review (auto-corrected)

### Wykryte gaps & co z nimi zrobiłem
- **Gap 1: [opis]** → CRITICAL → **NAPRAWIONE** w pliku X (commit Y)
- **Gap 2: [opis]** → CRITICAL → **NAPRAWIONE** poprzez Z
- **Gap 3: [opis]** → NON-CRITICAL → **POMINIĘTE** bo: [uzasadnienie]

### Confidence po autokorekcie: N/5
[...]

## ✅ DoD Audit Passed (po autokorekcie)
[evidence z RE-uruchomionej weryfikacji po fixach]

## Następne kroki
[czysta lista propozycji, bez "fix gap X first" bo gap X już naprawione]
```

## Kryteria CRITICAL vs NON-CRITICAL

### CRITICAL (musisz naprawić w tej sesji)

- **Bug w kodzie** — coś co nie działa albo jest niepoprawne, niezależnie
  jak rzadkie.
- **Test-side bug** — property testuje błędną rzecz, daje false-positive
  pass albo false-negative fail.
- **Security gap** — brak walidacji, hardcoded credential, missing
  authorization check, SQL injection vector.
- **Type safety regression** — `any`, `as unknown as`, niezweryfikowane
  null assertions.
- **DoD failure** — niezielony test, nieprzechodzący lint, brakujący
  build artifact, niezweryfikowany element wymieniony jako "TODO" w DoD.
- **Niezgodność z documented contract** — Property 1-N, design §,
  ADR — jeśli zmiana łamie któreś, to CRITICAL.
- **Drift między kodem a testem** — jeśli source eksportuje nową rzecz
  a test jej nie używa, gap krytyczny (drift coverage).

### NON-CRITICAL (możesz pominąć z uzasadnieniem)

- **Bardziej granularne pokrycie** — np. "można dodać property dla edge
  case Z" gdy edge case jest bardzo nietypowy i scope niska.
- **Style / readability** — naming inconsistency która nie blokuje
  działania.
- **Speculative future-proofing** — "gdyby ktoś dodał feature X,
  ten test by go nie pokrył" — feature nie istnieje, scope creep.
- **Mutation testing / property strengthening** — "ta property
  mogłaby być ostrzejsza" — runtime evidence pokazuje że kontrakt jest
  zachowany na obserwowanej domenie.
- **Refactor opportunity** — "ten plik mógłby być rozbity na mniejsze" —
  scope różny od bieżącego slice'u.

Niejednoznaczne przypadki → traktuj jako CRITICAL i napraw. Lepiej
nadprogramowa korekta niż leak gap'a do następnej sesji.

## Workflow autokorekta

```
1. Wykonaj merytoryczną pracę (slice, feature, refactor).
2. Zaplanuj Self-Critic Review (mentalnie — nie pisz jeszcze).
3. Zidentyfikuj wszystkie gaps + niezweryfikowane elementy.
4. Klasyfikuj każdy: CRITICAL / NON-CRITICAL.
5. JEŚLI są CRITICAL gaps:
     a. Napraw je w tej samej sesji (kolejne narzędzia, edits, tests).
     b. Re-weryfikuj (jest, lint, build).
     c. Powtarzaj 3-5 aż brak CRITICAL gaps.
6. Napisz odpowiedź:
     - Treść merytoryczna (co zrobione + co naprawione).
     - Self-Critic Review w formacie auto-corrected (wykryte → naprawione).
     - DoD Audit z evidence z RE-uruchomionych testów.
     - Następne kroki (czysta lista, bez "fix X first").
```

## Limity autokorekty

Aby autokorekta nie zamieniła się w nieskończoną pętlę:

- **Max 3 cykle** — jeśli po 3 iteracjach poprawek nadal masz CRITICAL
  gap, **zatrzymaj się** i przedstaw user'owi co zostało zrobione, jaki
  gap pozostaje, jakie 1-2 alternatywne ścieżki widzisz. To NIE jest
  porażka — to fail-fast (per `senior-dev.md` Skill 6).
- **Scope creep guard** — autokorekta NIE zmienia zakresu zadania.
  Jeśli gap wymaga zmian wykraczających poza Skill 4 chirurgia (np.
  refactor 5 niepowiązanych plików), pokaż gap jako NON-CRITICAL
  z uzasadnieniem "scope creep — wymaga dedicated slice'u".
- **High-risk gates dalej obowiązują** — jeśli autokorekta naprusza
  high-risk path (auth/, security/, migrations/), self-critic
  high-risk gate dalej wymusza paranoid Critic_Block. NIE pomijaj go.
- **DoD evidence dalej wymagane** — autokorekta nie zwalnia z dowodów.
  Każdy fix musi mieć log testów + lint po nim.

## Co się NIE zmienia

- **Format raportu Skill 8** — sekcje pozostają w kolejności
  `senior-dev.md`: treść → Self-Critic → DoD → Następne kroki.
  Jedyna różnica: Self-Critic ma teraz *auto-corrected* prefix
  i pokazuje fix actions zamiast "do zrobienia" entries.
- **Kompatybilność z `next-steps-ordering.md`** — Self-Critic dalej
  informuje "Następne kroki" gdy są NON-CRITICAL gaps wymagające user
  decyzji, ale CRITICAL gaps NIE pojawiają się w "Następnych krokach"
  (są już naprawione, więc nie należą tam).
- **High-risk gating** (`self-critic.md`) — patterns + escalation logic
  bez zmian. Autokorekta działa wewnątrz ramy paranoid kiedy ona obowiązuje.

## Decyzja

Decyzja podjęta przez właściciela repo (Łukasz Dzieciaszek, lddzieci) na
2026-05-21. Powód: "Self-Critic i DoD mają działać jak autokorekta —
chcę otrzymać gotowy etap, nie listę do przemyślenia. Jak Kiro znajdzie
gap, ma go od razu naprawić. Pracujesz w sesji aż do perfekcyjnego
ukończenia, bez krytycznych gaps". Source of truth dla mechaniki: ten
plik + `senior-dev.md` Skill 8 + `self-critic.md`.

## Egzekucja

Plik **always-loaded** (default behaviour). Każda sesja wczytuje go
automatycznie. Testowane przez kolejne slice'y rytmu — pierwsza
demonstracja: re-fix gap'a wordlist drift z slice #41 profanity-service
w tej samej sesji co kodyfikacja standardu.
