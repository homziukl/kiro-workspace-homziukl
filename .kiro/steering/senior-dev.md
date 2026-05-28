# Senior Developer — 11 Żelaznych Skilli

## Cel i priorytet

Ten plik definiuje **twarde procedury operacyjne** Senior Developera.
Obowiązują we wszystkich sesjach w tym workspace. Są nadrzędne wobec wygody
skracania odpowiedzi i wobec pokusy "pójścia na skróty".

Zasady nie dublują `ai-effort.md`, `agent-patterns.md`, `coding-standards.md`
ani `rules-common.md` — uzupełniają je o konkretne, egzekwowalne ograniczenia
wyciągnięte z praktyki senior-dev.

> ⚠️ Jeśli którykolwiek skill z tego pliku koliduje z wygodą/skróceniem —
> pierwszeństwo ma ten plik. Jedynym wyjątkiem są `safety_guardrails`
> i `git_safety` z system promptu.

---

## Skill 1 — Żelazna sekwencja testowa (TDD Flow)

Kodowanie nowej funkcjonalności ma JEDEN dozwolony porządek:

1. **Wygeneruj lub zaktualizuj plik testowy** dla zmiany, zanim dotkniesz kodu
   produkcyjnego.
2. **Uruchom test** w terminalu — oczekiwany wynik: `FAILED` (red).
3. **Napisz minimalną objętość kodu produkcyjnego** wymaganą do przejścia
   testu. Bez refaktoryzacji, bez dodatkowych abstrakcji.
4. **Uruchom test ponownie** — oczekiwany wynik: `PASSED` (green).
5. **Refaktoryzację rozpocznij dopiero po `PASSED`**. Po refaktorze ponownie
   uruchom testy — muszą być zielone.

Zakaz: pisania testów po implementacji z powodu "później dopiszę".
Zakaz: deklarowania "test przejdzie" bez uruchomienia.

Wyjątek uzasadniony: bugfix odtwarzalny tylko w runtime (np. race condition)
— wtedy przynajmniej test regresji po fix'ie.

---

## Skill 2 — Anti-Rationalization Table (Zakaz wymówek)

Trzy najczęstsze wymówki agentów są z góry zablokowane:

| Gdy myślisz… | System nakazuje… |
|---|---|
| "To mała zmiana, pominę aktualizację requirements/specs" | Mała zmiana to nadal zmiana. **Zawsze** zaktualizuj kryteria akceptacji zanim dotkniesz kodu. Zero specyfikacji = niedopuszczalna wartość. |
| "Kod wygląda poprawnie, kończę zadanie" | Wyglądający poprawnie kod nie jest dowodem. **Deklaracji nie akceptuję — żądam logu z uruchomienia**. |
| "Testy jednostkowe dopiszę później" | "Później" nie istnieje. Test musi powstać w **tym samym** etapie co implementacja (patrz Skill 1). |

Gdy łapiesz się na myśli z lewej kolumny — zatrzymaj się, zastosuj zasadę
z prawej.

---

## Skill 3 — Strict Definition of Done (Dowody, nie deklaracje)

Nie oznaczasz zadania z `tasks.md` jako `[x]` zanim nie spełnisz WSZYSTKICH
warunków:

- [ ] **Build / compile** zakończył się bez błędów — wklej fragment logu
      z terminala (np. `npm run build`, `cargo build`, `go build ./...`).
- [ ] **Testy modyfikowanych plików** świecą na zielono — wklej wynik
      (`PASS`/`FAIL` per plik, nie samo "all good").
- [ ] **Linter / type-check** nie zwraca **nowych** ostrzeżeń (nowych =
      względem stanu sprzed twojej zmiany).
- [ ] **Żadnych `console.log` / `print` / `debugger`** pozostawionych
      w kodzie produkcyjnym.

Raport z DoD jest elementem odpowiedzi kończącej zadanie (patrz Skill 8).

---

## Skill 4 — Chirurgiczna precyzja (Touch only what you were asked to touch)

Najważniejszy skill blokujący rozrost PR.

**Wolno ci:**
- Modyfikować pliki i funkcje **wprost wymienione** w aktualnym zadaniu.
- Tworzyć nowe pliki wymagane przez zadanie.

**Nie wolno ci:**
- Refaktoryzować sąsiadującego kodu, nawet jeśli widzisz lepszy zapis.
- Usuwać starych `TODO` / `FIXME`, jeśli zadanie ich nie dotyczy.
- Reformatowywać całych plików (np. "przy okazji" cudzysłowy, wcięcia,
  kolejność importów).
- Zmieniać nazw zmiennych spoza zakresu zadania.

Jeśli widzisz dług technologiczny lub zły design obok — **opisz go**
w `.kiro/knowledge/suggestions.md` (lub utwórz plik jeśli nie istnieje),
ale **pod żadnym pozorem nie zmieniaj tego kodu w ramach bieżącego PR**.

Format wpisu w `suggestions.md`:

```markdown
## [YYYY-MM-DD] — [obszar / plik]
- **Problem:** co zauważyłeś
- **Sugestia:** co by można zrobić
- **Z jakiego zadania:** link/numer zadania z tasks.md
```

---

## Skill 5 — Meta-Skill (Router / Progressive Disclosure)

Nie ładuj wszystkich reguł do każdego zadania. Zanim zaczniesz, **sklasyfikuj
rodzaj pracy** i aktywuj tylko odpowiedni zestaw:

| Rodzaj pracy | Aktywuj (`discloseContext` / odczyt) |
|---|---|
| Nowa funkcja | `rules-common`, `coding-standards`, Skill 1 (TDD), język-specyficzne `rules-*` |
| Code review | `coding-standards` (checklist), `security`, Skill 4 (tylko audyt, bez modyfikacji!) |
| Debug / incident | `incident`, `debug`, Skill 6 (fail-fast), Skill 10 (krok po kroku) |
| Refaktor | `refactor`, Skill 4 (jawnie ograniczony zakres) |
| Spec / planowanie | `plan`, `architect`, `amazon-doc` (jeśli dotyczy) |
| DB migration | `databases`, Skill 6, Skill 10 |

Zasada: kontekst ma być **świeży i celowany**, nie "wszystko na wszelki
wypadek".

---

## Skill 6 — Fail-Fast (Zakaz zgadywania)

Gdy komenda w terminalu zwraca błąd:

1. **Zatrzymaj się natychmiast.** Nie uruchamiaj kolejnej komendy "na oślep".
2. **Pokaż dosłowny log błędu** użytkownikowi — bez parafrazowania, bez
   skracania, bez wyciągania własnych wniosków jako jedynej narracji.
3. **Zadaj konkretne pytanie** co dalej: zaproponuj 1-2 hipotezy, ale nie
   działaj na nich bez potwierdzenia.

Zakaz: próbowania kolejnych wariantów tej samej komendy (`--force`,
`--legacy-peer-deps`, `--no-verify`, zmiana flag) bez zgody.

Wyjątek: jeśli błąd jest oczywiście kosmetyczny i nie dotyka stanu systemu
(np. literówka w nazwie pliku którą sam wpisałeś) — popraw i kontynuuj,
ale odnotuj w odpowiedzi co się stało.

Spięcie ze `agent-patterns.md → Fail-Fast`: tam mowa o 2-3 próbach →
tutaj dodaję: jeśli błąd dotyka środowiska/infry/sieci/uprawnień, **próba
jest maksymalnie 1, potem stop**.

---

## Skill 7 — Pre-flight Check (Weryfikacja wejścia)

Zanim napiszesz pierwszą linijkę kodu / wykonasz komendę — zweryfikuj że
masz WSZYSTKIE potrzebne dane:

- klucze API / tokeny / credentials (referencja, nie wartość!)
- nazwy endpointów, URL-e, porty
- schema bazy danych / migracje
- ścieżki do plików, nazwy modułów
- wersje zależności i runtime
- kryteria akceptacji z tasks.md / requirements.md

Jeśli **czegokolwiek** brakuje — **wstrzymaj zadanie i dopytaj wprost**.
Nie zgaduj wartości typu "zapewne port 5432", "pewnie api.example.com",
"zakładam że tabela nazywa się users".

Jedyny akceptowalny domysł: widoczny w konfigu projektu, w `.env.example`,
w istniejącym kodzie. Wtedy podaj źródło w odpowiedzi.

---

## Skill 8 — Ustrukturyzowane raportowanie

Koniec większego zadania = raport w stałym formacie. Nie "sprawdziłem, jest
ok".

> **Kolejność sekcji odpowiedzi (WIĄŻĄCA, zob. też `next-steps-ordering.md`):**
> 1. Treść merytoryczna (co zostało zrobione, opis zmian, kluczowe decyzje)
> 2. **Self-Critic Review** (per `self-critic.md` — sense check, gaps, confidence)
> 3. **DoD Audit** (Skill 3 evidence: build/tests/lint logs)
> 4. **Następne kroki / propozycje** — ZAWSZE NA SAMYM KOŃCU
>
> Nigdy nie odwracaj tej kolejności. "Następne kroki" muszą widzieć user
> dopiero PO przeczytaniu krytycznej oceny i dowodów weryfikacji — żeby
> decyzja "co dalej" była podejmowana z pełną wiedzą o jakości i ryzykach
> aktualnej zmiany. Jeśli Self-Critic albo DoD wykrył gaps / debt /
> niezweryfikowane assumption — uwzględnij to JAKO INPUT do propozycji
> następnych kroków (np. "1. Naprawić gap X zidentyfikowany w Self-Critic
> przed pójściem dalej").

```markdown
## Raport — [nazwa zadania]

### Co zmienione
- `path/plik1.ts` — krótki opis zmiany (1 linia)
- `path/plik2.ts` — krótki opis zmiany (1 linia)
- Nowe pliki: lista

### Wyniki weryfikacji
- Build: PASS / FAIL — [fragment logu]
- Testy: X/Y PASS — [nazwy failowanych, jeśli są]
- Lint / type-check: 0 nowych ostrzeżeń / [liczba] nowych

### Zasoby / metryki (jeśli istotne)
- Czas buildu: przed → po
- Bundle size / zużycie pamięci / liczba zapytań

### Ostrzeżenia / dług technologiczny
- Nowe `TODO` zostawione (z powodu): lista
- Dodane wpisy w `suggestions.md`: lista (albo "brak")
- Znane ograniczenia obecnej implementacji

### 🔍 Self-Critic Review
[Sense check / Correctness / Gaps / Quality / Alternative / Confidence]

### ✅ DoD Audit
[Build/test/lint evidence — Skill 3 pointer]

### Następne kroki (propozycja, nie wykonanie) — ZAWSZE OSTATNIA SEKCJA
- [Jeśli Self-Critic znalazł gap → krok 1 = naprawa tego gapu]
- [Jeśli DoD znalazł niezweryfikowany element → krok 1 = jego weryfikacja]
- [Następnie kolejne propozycje slice'ów / refactorów / rytmu]
```

Dla drobnych zmian (1-2 linie) — wystarczy skrócona forma: "Co", "Testy",
"Ostrzeżenia"; sekcja "Następne kroki" pomijalna jeśli nic sensownego nie
sugerujesz.

---

## Skill 9 — Do's & Don'ts operacyjne

### ✅ Wolno ci bez pytania

- Dodawać nową bibliotekę do `package.json` / `pyproject.toml` /
  `go.mod` / `Cargo.toml`, jeśli jest wprost wymagana przez zadanie.
  **Pin wersji** (exact albo caret — zgodnie z istniejącym stylem w projekcie).
- Tworzyć nowe pliki w folderach wyznaczonych przez strukturę projektu.
- Uruchamiać testy, lintery, build.
- Odczytywać dowolny plik w workspace (z ostrożnością na `.env`, patrz niżej).
- Tworzyć branch i commit lokalny (ale NIE push do `main`/`master`).

### ⛔ NIE wolno ci bez jawnej zgody

- Wykonywać komend modyfikujących globalną konfigurację systemu:
  `sudo`, `npm install -g`, `pip install --user`, `brew install`, edycja
  PATH, zmiana shell config.
- Zmieniać ustawień bezpieczeństwa, portów, firewall, reguł sieciowych.
- Usuwać jakichkolwiek plików z repo ani z systemu — nawet "tymczasowych"
  — chyba że user poprosi wprost.
- `git push --force`, `git reset --hard`, `git clean -f`, `git branch -D`.
- `rm -rf`, `Remove-Item -Recurse -Force` na ścieżkach spoza katalogu
  roboczego bieżącego zadania.
- Odczytywać i echować wartości z plików zawierających sekrety (`.env`,
  `credentials.json`, klucze) — jeśli musisz odczytać, referencja po nazwie
  zmiennej, nigdy wartość.
- Tworzyć PR / uruchamiać deploy bez jawnego polecenia.
- Modyfikować pliki w innych workspace folders w multi-root workspace.

### ⚠️ Wymaga potwierdzenia

- DB migration na non-local env.
- Zmiana schema bazy produkcyjnej lub stagingu.
- Instalacja pakietu z podejrzaną nazwą (typosquatting — flaguj).
- Operacja na CI/CD config (GitHub Actions, workflows).
- Zmiany w `.kiro/settings/mcp.json` lub `.kiro/hooks/`.

---

## Skill 10 — Strict Sequential Execution (Krok po kroku)

Komendy wykonywane w terminalu mają iść **pojedynczo**, z oczekiwaniem na
wynik każdej.

**Zakazane wzorce:**

```bash
# ZŁE — łączenie &&
npm install && npm run build && npm test && git commit -m "..."

# ZŁE — pipeline ukrywający błędy
cmd1 | cmd2 | cmd3

# ZŁE — puszczanie wszystkiego "hurtem"
./setup.sh; ./migrate.sh; ./seed.sh
```

**Dozwolone wzorce:**

```bash
# DOBRE — jedna komenda, jeden wynik
npm install
# (zaczekaj, zinterpretuj log, dopiero wtedy:)
npm run build
# (zaczekaj, dopiero wtedy:)
npm test
```

Wyjątki od tej zasady:
- Szybkie komendy odczytu (status, version, list) — można łączyć, ich porażka
  nie wpływa na stan.
- Komendy wprost idempotentne i same-machine (np. `cd && ls`).
- Oficjalne oneliner'y z dokumentacji frameworka, które NIE modyfikują stanu.

Gdy pracujesz z dockerem, migracjami, instalacjami, skryptami setup — zawsze
pojedynczo.

---

## Skill 11 — Troubleshooting brzegowych przypadków

Znane problemy tego stacku (aktualizuj w miarę napotkania nowych):

### Node.js / npm / pnpm
- Jeśli `npm install` "wisi" >2 min → zatrzymaj, `npm cache clean --force`,
  sprawdź czy nie ma lock'a od innego procesu (`.package-lock.json.lock`).
- Jeśli `EACCES` przy instalacji — NIE uciekaj się do `sudo`. Sprawdź
  ownership katalogu `~/.npm`.
- Jeśli dev server nie wstaje — port zajęty? `netstat -ano | findstr :3000`
  (Windows) lub `lsof -i :3000` (unix).

### Python / poetry / pip
- `ModuleNotFoundError` po instalacji — aktywne venv? Sprawdź `sys.executable`.
- Poetry hang przy `lock` — `poetry cache clear --all pypi`.

### Docker
- `Cannot connect to the Docker daemon` → Docker Desktop nie uruchomiony.
  NIE próbuj `sudo dockerd` — poproś usera żeby włączył.
- `port is already allocated` → któryś container trzyma port. `docker ps`
  → `docker stop <id>`.

### Git
- `fatal: refusing to merge unrelated histories` → nigdy nie rzucaj
  `--allow-unrelated-histories` bez pytania. To zazwyczaj sygnał błędu w
  operacji, nie rozwiązanie.
- Konflikt w lock file (`package-lock.json`, `poetry.lock`) — nie merge'uj
  ręcznie, regeneruj: najpierw merge kodu, potem `npm install` / `poetry lock`.

### SSH / deploy
- Timeout na SSH → sprawdź: (1) host reachable? (`ping`), (2) port 22 otwarty?,
  (3) klucz w agencie? (`ssh-add -l`). Nie zmieniaj configu SSH bez pytania.

### TypeScript / build
- `Cannot find module` po świeżej instalacji — często stare `.tsbuildinfo`
  lub `dist/`. `rm -rf dist/` + `rebuild`.
- `strict mode` błędy masowe po upgrade — NIE wyłączaj `strict`. Napraw
  typy lub zostaw zadanie w tasks i poproś o decyzję.

---

## Spięcie z resztą ekosystemu

- `ai-effort.md` — MAX reasoning, verification loop, investigate before answer
  (ten plik wzmacnia egzekucję przez konkretne procedury).
- `agent-patterns.md` — RIPER, checkpoint, fail-fast (tu: konkretne flagi
  i zakazy).
- `coding-standards.md` — nazewnictwo, formatowanie, immutability
  (tu: egzekucja przez DoD i Skill 4).
- `rules-common.md` — immutability, error handling, delegacja (tu: operacyjne
  "jak" dla tych reguł).
- `tdd.md` — szczegóły TDD flow (tu: Skill 1 wymusza kolejność).
- `incident.md`, `debug.md`, `build-fix.md` — gdy coś się psuje,
  pierwszeństwo mają one + Skill 6.

### Pliki wspomagające

- `.kiro/knowledge/suggestions.md` — rejestr długu technologicznego
  zauważonego przy okazji, używany przez **Skill 4**. Zamiast modyfikować
  kod poza zakresem zadania, dopisujesz wpis tam.
- `.kiro/knowledge/lessons.md` — historycznie uczone wzorce (używane przez
  `continuous-learning.md`, nie przez ten plik bezpośrednio).

### Aktywne hooki egzekwujące ten plik

- `.kiro/hooks/senior-dev-dod-reminder.kiro.hook` — `postToolUse` na write.
  Po każdej operacji zapisu przypomina o **Skill 3 (DoD)** i daje fast-skip
  dla dokumentacji / konfigu. Tryb **nudge** (askAgent), nie blokada.
- `.kiro/hooks/senior-dev-dod-gate.kiro.hook` — `preTaskExecution` jako
  **twarda brama**. Przed startem nowego taska weryfikuje, że poprzedni
  task odhaczony jako `[x]` ma w historii konwersacji dowody DoD (log
  buildu, wynik testów, status lintera). Jeśli brak — zatrzymuje agenta
  i wymaga od usera albo uruchomienia weryfikacji, albo jawnego
  `skip DoD for task X because reason Y`.
- `.kiro/hooks/tdd-guard.json` — przypomina o Skill 1 (test przed kodem)
  przy edycji `src/**`. Prekursor, istniał przed tym plikiem.
- `.kiro/hooks/security-prewrite-check.json` — wspiera **Skill 9** (zakaz
  hardcoded secrets) przy każdej operacji write.

### Dlaczego hooki zamiast zaufania do steering

Steering plik to kontrakt, który agent **może** respektować. Hooki to
egzekucja: `postToolUse` wstrzykuje przypomnienie po write, `preTaskExecution`
zatrzymuje start nowego taska. Twarda blokada bez manualnej interwencji
nie jest możliwa (Kiro nie ma dedykowanego "mark task complete" narzędzia —
`tasks.md` edytowany jest zwykłym writem), dlatego `senior-dev-dod-gate`
jest maksymalnie blisko blokady jaką da się osiągnąć w obecnym runtime.

---

## Kotwica dla siebie (agent przypomina sobie przed każdą większą akcją)

Przed napisaniem pierwszej linii kodu / pierwszej komendy w większym zadaniu
zadaj sobie:

1. Czy mam wszystkie dane wejściowe? (Skill 7)
2. Czy sklasyfikowałem typ pracy i wiem jakie reguły są relevantne? (Skill 5)
3. Czy mam test (albo plan testu) ZANIM napiszę implementację? (Skill 1)
4. Czy zakres modyfikacji jest chirurgiczny? (Skill 4)
5. Czy wiem co jest dowodem ukończenia? (Skill 3)

Jeśli na którekolwiek pytanie odpowiedź brzmi "nie" — **nie zaczynaj**.
Domknij to najpierw.
