# Requirements Document

## Introduction

**Feature:** Self Critic — always-on meta-warstwa jakości dla ekosystemu Kiro Power Agent.

Self Critic to **always-on meta-warstwa jakości** wbudowana w ekosystem Kiro Power Agent. Jej celem jest jedno: zanim agent przedstawi cokolwiek użytkownikowi (kod, spec, dokument biznesowy, plan, rozumowanie), automatycznie sam siebie skontroluje pod kątem sensowności, poprawności, kompletności i odpowiedniego poziomu jakości — i ten przegląd ma być widoczny w odpowiedzi.

System NIE jest pojedynczym skillem. To **zestaw artefaktów** zintegrowanych z istniejącym ekosystemem (steering files, hooks, skill, agent-router):

1. **steering file** `self-critic.md` — kontrakt zachowania, definiuje kiedy critic się odpala, format inline blocku, 3 strictness levels, cross-domain checklisty, integrację z istniejącymi mechanizmami (senior-dev DoD, ai-effort MAX, verification-loop).
2. **skill** `self-critic` — pełny SKILL.md z domain-specific checklistami (kod / spec / writing / planning / reasoning) jako progressive disclosure.
3. **hook** `self-critic-pre-response.kiro.hook` — `agentStop` hook przypominający o uruchomieniu self-critique przed zamknięciem odpowiedzi (nudge).
4. **hook** `self-critic-high-risk-gate.kiro.hook` — `preToolUse` na write+shell dla ścieżek wysokiego ryzyka (prod config, secrets, migration files) wymuszający paranoid review.
5. **integracja** z istniejącą architekturą: `skill-activation-map.md`, `index.md` w steering, `rules-common.md` Holistic Integration Protocol, `continuous-learning.md` (lessons + learnings z critic findings).

System NIE duplikuje:
- senior-dev.md DoD (build/tests/lint logs po zmianach kodu) — Self Critic dodaje warstwę **wcześniej**, na poziomie sensu i jakości intencji, nie tylko evidence po fakcie.
- ai-effort.md MAX (głębokość rozumowania) — Self Critic dodaje **widoczny output** tej głębokości, żeby user mógł zwalidować czy agent faktycznie pomyślał.
- verification-loop (build/test/lint po zmianach) — to jest weryfikacja artefaktu; Self Critic to weryfikacja **odpowiedzi jako całości** zanim trafi do usera.

Zasada nadrzędna: jeśli Self Critic koliduje z wygodą skracania odpowiedzi — pierwszeństwo ma Self Critic. Jedynym wyjątkiem są `safety_guardrails`, `git_safety` z system promptu, oraz egzekwujące hooki senior-dev (DoD-gate / DoD-reminder), które działają na innym poziomie.

## Glossary

- **Self_Critic**: Cały podsystem (steering + skill + 2 hooki + integracje) jako jeden funkcjonalny komponent.
- **Critic_Block**: Sekcja na końcu odpowiedzi agenta zatytułowana `🔍 Self-Critic Review`, zawierająca pola wymagane przez bieżący strictness level.
- **Strictness_Level**: Jeden z trzech trybów intensywności krytyki: `light` / `balanced` / `paranoid`. Domyślny: `balanced`.
- **Triviality_Detector**: Rule-based klasyfikator decydujący czy bieżąca odpowiedź jest trywialna (Critic_Block pomijany) czy nietrywialna (Critic_Block wymagany). Działa jako deterministyczna kaskada heurystyk (długość odpowiedzi, presence of code blocks, liczba kroków logicznych, file modification flag) ewaluowanych w stałej kolejności — NIE jest LLM-based prompt classifier. Pełna specyfikacja w Requirement 13. Trywialne: pojedynczy 1-zdaniowy fakt, krótkie potwierdzenie wykonanej akcji bez zmiany stanu, czyste recall z oczywistego kontekstu.
- **High_Risk_Context**: Kontekst, w którym Critic_Block jest wymagany w trybie `paranoid` niezależnie od triviality. Obejmuje: pliki w produkcji, security-related changes (auth, RBAC, secrets), infrastructure-as-code, database migrations, deployment configs (zgodnie z senior-dev.md Skill 9 "Wymaga potwierdzenia").
- **Output_Type**: Klasyfikacja artefaktu, którego dotyczy odpowiedź agenta: `code` / `spec` / `business_doc` / `plan` / `reasoning` / `mixed`. Self_Critic ma osobne checklisty per Output_Type.
- **Critic_Domain_Checklist**: Lista pytań kontrolnych specyficznych dla Output_Type, ładowana progressive disclosure (skill `self-critic` ma 5 sekcji).
- **Override_Tag**: Tag w wiadomości usera sterujący zachowaniem Self_Critic w bieżącej turze. `#no-critic` (skip), `#critic` (force nawet dla trywialnych), `#critic-light`, `#critic-balanced`, `#critic-paranoid` (level override).
- **Confidence_Score**: Liczba 1-5 wstawiana przez agenta w Critic_Block, oznaczająca pewność co do poprawności i kompletności bieżącej odpowiedzi. 1=fundamental doubt, 5=fully verified.
- **Critic_Finding**: Pojedynczy zapis w Critic_Block. Trzy typy: `✅ Strength` (co jest OK), `⚠️ Risk` (co może być problemem), `🔄 Could improve` (gdzie jest miejsce na poprawę).
- **Auto_Fixable_Issue**: Issue, który Self_Critic może poprawić bez pytania, bo jest oczywisty i niskiego ryzyka. Whitelist: literówki w dokumentach (nie w kodzie), niespójność terminologii w specach, brakujące cross-references w dokumentach. Reszta jest `Propose_And_Ask`.
- **Propose_And_Ask**: Domyślny tryb naprawiania problemów w Critic_Block. Self_Critic proponuje fix w blokach `🔄 Could improve`, ale nie modyfikuje outputu bez potwierdzenia usera. Wyjątek: Auto_Fixable_Issue.
- **Holistic_Integration_Protocol**: Procedura z `rules-common.md` wymagająca, żeby każdy nowy komponent ekosystemu zaktualizował: skill-activation-map.md, index.md, miał kompletny SKILL.md, łączył się z agentami, był zalogowany w lessons.md.
- **Senior_Dev_DoD**: Definition of Done z `senior-dev.md` Skill 3 — wymagane evidence (build log, test result, lint status) PO zmianie kodu. Self_Critic działa **wcześniej** i **szerzej** (też na nie-kodowych odpowiedziach).
- **Continuous_Learning_Pipeline**: Mechanizm z `continuous-learning.md` — Self_Critic findings (powtarzające się ⚠️ Risk lub 🔄 Could improve) zasilają `.kiro/knowledge/lessons.md` jako wzorce do uniknięcia w przyszłości.
- **PBT_Property**: Property-Based Testing property — niezmiennik, którego Self_Critic system musi spełniać dla każdego wejścia w danej domenie (patrz "Correctness Properties" niżej).
- **Critic_History_Store**: Append-only plik `.kiro/knowledge/critic-history.jsonl` zawierający znormalizowane fingerprinty Critic_Findings (typ + wzorzec + Output_Type + timestamp). Używany wyłącznie przez Continuous_Learning_Pipeline (Requirement 9) do liczenia powtarzających się findings w 7-dniowym oknie. NIE jest audit logiem treści odpowiedzi — przechowuje tylko abstrakcyjne wzorce, nie pełne teksty (zgodnie z Requirement 11.5 transient-feedback principle).
- **Token_Budget_Calibration**: Procedura empirycznej walidacji limitów tokenów z Requirement 10 (200/400/700) na zestawie 6 kanonicznych przykładów odpowiedzi (po 1 per Output_Type + 1 mixed), wykonywana raz w fazie design i powtarzana raz na 90 dni. Wynik (rzeczywiste zużycie tokenów per strictness) loguje się w `lessons.md`, a jeśli jakikolwiek przykład przekracza limit o >20%, limit SHALL zostać podniesiony w designie zanim ruszy implementacja.

---

## Requirements

### Requirement 1: Trigger — kiedy Self Critic się aktywuje

**User Story:** Jako użytkownik chcę, żeby Self Critic włączał się automatycznie dla każdej nietrywialnej odpowiedzi agenta, bez konieczności pamiętania o jakimkolwiek tagu, żeby krytyka jakości była zawsze obecna i nie wymagała ode mnie dyscypliny.

#### Acceptance Criteria

1. WHEN agent przygotowuje odpowiedź zawierającą kod (nowy lub zmodyfikowany), spec/requirements/design/tasks, dokument biznesowy, plan zmian, lub rozumowanie wieloskładnikowe (>3 kroki logiczne), THE Self_Critic SHALL dołączyć Critic_Block na końcu odpowiedzi.
2. WHEN odpowiedź agenta klasyfikuje się jako trywialna (pojedynczy fakt, jednolinijkowe potwierdzenie wykonanej akcji bez zmiany stanu, czyste recall), THE Self_Critic SHALL pominąć Critic_Block.
3. WHEN wiadomość usera zawiera tag `#critic`, THE Self_Critic SHALL dołączyć Critic_Block niezależnie od klasyfikacji triviality.
4. WHEN wiadomość usera zawiera tag `#no-critic`, THE Self_Critic SHALL pominąć Critic_Block dla bieżącej tury, nawet jeśli odpowiedź byłaby nietrywialna.
5. IF kontekst odpowiedzi spełnia kryteria High_Risk_Context (zmiana w plikach produkcyjnych, security-related, infrastructure-as-code, database migration, deployment config), THEN THE Self_Critic SHALL dołączyć Critic_Block w trybie `paranoid` niezależnie od triviality i niezależnie od `#no-critic` (override blokowany dla bezpieczeństwa).
6. THE Self_Critic SHALL klasyfikować Output_Type odpowiedzi (`code` / `spec` / `business_doc` / `plan` / `reasoning` / `mixed`) i dobierać Critic_Domain_Checklist odpowiednią dla tej klasyfikacji.
7. WHERE odpowiedź zawiera artefakty wielu typów (np. zarówno fragment kodu, jak i krok planu, jak i fragment dokumentu), THE Self_Critic SHALL przypisać wiele Output_Type równolegle (multi-classification) i potraktować wszystkie jako relevant w Requirement 4.6, zamiast wybierać tylko dominujący typ.

---

### Requirement 2: Format Critic Block — co dokładnie się pojawia

**User Story:** Jako użytkownik chcę widzieć krytykę w stałym, przewidywalnym formacie na końcu odpowiedzi, żeby szybko rozpoznać czy są realne ryzyka, czy odpowiedź jest gotowa do akceptacji.

#### Acceptance Criteria

1. THE Self_Critic SHALL umieszczać Critic_Block jako ostatnią sekcję odpowiedzi agenta, oddzieloną od głównej treści wizualnym separatorem (linia pozioma `---` lub nagłówek `## 🔍 Self-Critic Review`).
2. THE Critic_Block SHALL zawierać minimum trzy pola: `Sense check`, `Correctness`, `Confidence` (1-5).
3. WHERE Strictness_Level jest `balanced` lub `paranoid`, THE Critic_Block SHALL dodatkowo zawierać pola: `Gaps & edge cases`, `Quality level`, `Alternative considered`.
4. WHERE Strictness_Level jest `paranoid`, THE Critic_Block SHALL dodatkowo zawierać pole `Counter-arguments` (co by powiedział senior dev L7 / krytyk wyłapujący błędy), oraz pole `Risks if shipped as-is`.
5. THE Critic_Block SHALL używać trzech etykiet do oznaczania ustaleń: `✅ Strength`, `⚠️ Risk`, `🔄 Could improve`.
6. WHEN żadnych istotnych zastrzeżeń nie ma, THE Critic_Block SHALL zawierać pojedynczą linię `Looks solid — no concerns at strictness=<level>` plus pole `Confidence: <N>/5`, zamiast wymuszania sztucznych findings.
7. THE Critic_Block SHALL mieć maksymalnie 8 punktów łącznie (sumując Strength + Risk + Could improve), żeby nie przesłaniać głównej odpowiedzi. Wyjątek: `paranoid` może mieć do 12. THE Self_Critic SHALL hard-enforce ten limit poprzez priorytetyzację (top severity Risk → top impact Could improve → top relevance Strength) i obcięcie reszty z notką zgodnie z Requirement 10.6, zamiast pozwolić na overrun.
8. THE Critic_Block SHALL być w języku usera (PL/EN/DE itp. zgodnie z `style.md` auto-detect), niezależnie od języka komentarzy w kodzie (te zawsze EN per coding-standards).

---

### Requirement 3: Strictness levels — konfigurowalność intensywności

**User Story:** Jako użytkownik chcę móc regulować jak głęboka jest krytyka (od lekkiej po paranoiczną), żeby dopasować ją do bieżącej fazy pracy (eksperyment vs production-ready).

#### Acceptance Criteria

1. THE Self_Critic SHALL obsługiwać dokładnie trzy Strictness_Level o identyfikatorach `light`, `balanced`, `paranoid` (dopasowanie wielkości liter: case-insensitive), z domyślną wartością `balanced` przy braku konfiguracji i braku tagu w wiadomości.
2. WHERE Strictness_Level jest `light`, THE Self_Critic SHALL wyświetlać w Critic_Block wyłącznie pola `Sense check`, `Correctness` i `Confidence`, oraz SHALL pomijać pola `Gaps` i `Alternatives`.
3. WHERE Strictness_Level jest `balanced`, THE Self_Critic SHALL wyświetlać w Critic_Block pełną listę pól zdefiniowaną w Requirement 2 punkt 3, bez dodawania ani pomijania pól.
4. WHERE Strictness_Level jest `paranoid`, THE Self_Critic SHALL wyświetlać dodatkowo pola `Counter-arguments` oraz `Risks if shipped as-is` w Critic_Block.
5. WHERE Strictness_Level jest `paranoid`, THE Self_Critic SHALL wymagać w Critic_Block minimum 1 pozycji w polu `Risks if shipped as-is` LUB minimum 1 pozycji w polu `Could improve`, a w przypadku niespełnienia tego warunku SHALL wygenerować Critic_Block ponownie przed zwróceniem odpowiedzi użytkownikowi.
6. WHEN wiadomość użytkownika zawiera dokładnie jeden z tagów `#critic-light`, `#critic-balanced` lub `#critic-paranoid` (case-insensitive, jako osobny token oddzielony białym znakiem lub na początku/końcu wiadomości), THE Self_Critic SHALL użyć poziomu odpowiadającego temu tagowi dla bieżącej tury, nadpisując wartość domyślną oraz wartość z pliku konfiguracyjnego.
7. IF wiadomość użytkownika zawiera więcej niż jeden tag strictness (np. `#critic-light` i `#critic-paranoid` jednocześnie), THEN THE Self_Critic SHALL użyć tagu o najwyższym poziomie spośród obecnych (kolejność: `paranoid` > `balanced` > `light`) dla bieżącej tury i SHALL dołączyć w Critic_Block jednolinijkową notę informującą o wyborze.
8. WHERE plik `.kiro/settings/self-critic.json` istnieje, jest poprawnym JSON-em i zawiera pole `defaultStrictness` o wartości należącej do zbioru {`light`, `balanced`, `paranoid`}, THE Self_Critic SHALL użyć tej wartości jako domyślnej zamiast `balanced`.
9. IF plik `.kiro/settings/self-critic.json` istnieje, ale jest niepoprawnym JSON-em lub pole `defaultStrictness` ma wartość spoza zbioru {`light`, `balanced`, `paranoid`}, THEN THE Self_Critic SHALL użyć wartości `balanced` jako domyślnej i SHALL dołączyć w Critic_Block ostrzeżenie wskazujące przyczynę (niepoprawny JSON lub niedozwolona wartość).
10. IF kontekst spełnia warunki High_Risk_Context, THEN THE Self_Critic SHALL podnieść Strictness_Level do `paranoid` dla bieżącej tury, nadpisując wartość domyślną, wartość z pliku konfiguracyjnego oraz tag użytkownika niższego poziomu (`#critic-light`, `#critic-balanced`).
11. IF detekcja High_Risk_Context lub mechanizm eskalacji do `paranoid` zawiedzie (wyjątek, timeout, brak odpowiedzi w ciągu 5 sekund), THEN THE Self_Critic SHALL kontynuować z aktualnie wyznaczonym Strictness_Level (graceful degradation) bez przerywania generowania odpowiedzi i SHALL dołączyć w Critic_Block ostrzeżenie wskazujące, że eskalacja nie powiodła się oraz jaki Strictness_Level został faktycznie zastosowany.

---

### Requirement 4: Cross-domain checklists — co konkretnie sprawdzić

**User Story:** Jako użytkownik chcę, żeby Self Critic stosował konkretne, domain-specific pytania kontrolne (co innego dla kodu, co innego dla specu, co innego dla pisania), żeby krytyka była rzeczowa, nie ogólnikowa.

#### Acceptance Criteria

1. WHERE Output_Type jest `code`, THE Self_Critic SHALL stosować checklistę zawierającą minimum: czy edge cases są obsłużone (null/undefined, empty, boundary), czy error handling istnieje, czy testy pokrywają happy + sad path, czy nazewnictwo jest zgodne z konwencjami repo, czy brak hardcoded values, czy zmiana mieści się w "surgical scope" senior-dev.md Skill 4.
2. WHERE Output_Type jest `spec` (requirements/design/tasks), THE Self_Critic SHALL stosować checklistę zawierającą minimum: czy każde wymaganie ma testowalną klauzulę EARS, czy Glossary definiuje wszystkie terminy techniczne, czy nie ma vague terms ("quickly", "user-friendly", "appropriate"), czy nie ma negative statements (kiedy SHALL może być pozytywny), czy parsery/serializery mają round-trip property.
3. WHERE Output_Type jest `business_doc` (Amazon doc, WBR, OP, promo), THE Self_Critic SHALL stosować checklistę zawierającą minimum: czy claims są data-driven (nie speculation), czy customer-centric framing istnieje, czy LP alignment jest widoczny, czy tenets są trade-offami a nie truizmami, czy scope odpowiada poziomowi (L4/L5/L6/L7+).
4. WHERE Output_Type jest `plan`, THE Self_Critic SHALL stosować checklistę zawierającą minimum: czy każdy krok ma weryfikację ("how to know it worked"), czy zależności są jawne, czy ryzyka są wymienione, czy rollback jest opisany dla zmian wysokiego ryzyka, czy timeline jest realistyczny (nie no-padding).
5. WHERE Output_Type jest `reasoning`, THE Self_Critic SHALL stosować checklistę zawierającą minimum: czy alternatywy zostały rozważone (min. 2), czy założenia są jawne, czy jest skok logiczny niezweryfikowany, czy wniosek wynika z premis, czy są counter-arguments.
6. WHERE Output_Type jest `mixed` (multiple Output_Types z Requirement 1.7), THE Self_Critic SHALL łączyć checklisty wszystkich relevant Output_Types i sprawdzić wszystkie pozycje z każdej checklisty, niezależnie od limitu z Requirement 2.7 — limit 2.7 dotyczy tylko liczby findings prezentowanych w Critic_Block (nie liczby pytań sprawdzonych wewnętrznie); kondensacja findings działa zgodnie z 10.6.
7. THE Self_Critic SHALL ładować checklisty progressively (skill `self-critic` ma 5 sekcji, ładowane on-demand), żeby nie zaśmiecać kontekstu, gdy bieżąca odpowiedź dotyczy tylko jednego Output_Type.

---

### Requirement 5: Auto-fix vs propose-and-ask — co Self Critic może zmieniać

**User Story:** Jako użytkownik chcę, żeby Self Critic naprawiał oczywiste drobne błędy bez pytania (literówki w dokumencie, niespójność nazwy w specu), ale w sprawach merytorycznych tylko proponował zmianę i pytał, żeby zachować kontrolę.

#### Acceptance Criteria

1. THE Self_Critic SHALL domyślnie operować w trybie Propose_And_Ask: krytyka pojawia się jako `🔄 Could improve` w Critic_Block, output główny pozostaje niezmieniony, do decyzji usera.
2. WHERE issue jest na whiteliście Auto_Fixable_Issue (literówki w prozaicznym tekście dokumentu, niespójna kapitalizacja terminu w obrębie tego samego specu, brakujący cross-reference do glosariusza dla użytego terminu), THE Self_Critic SHALL zastosować poprawkę bezpośrednio w outpucie i odnotować ją w Critic_Block jako `✅ Auto-fixed: <opis>`. WHERE issue jest typo w tekście dokumentu i pasuje do whitelisty, THE Self_Critic SHALL zastosować fix niezależnie od confidence (whitelist domyślnie zakłada wysoką pewność dla danego patternu, dodatkowy próg confidence nie jest stosowany).
3. THE Self_Critic SHALL NIE auto-fixować żadnej zmiany w kodzie produkcyjnym (`*.ts`, `*.js`, `*.py`, `*.go`, `*.java`, `*.rs`, `*.cpp`, `*.kt`, `*.swift`, `*.rb` itp.) — wszystkie code-level fixes są Propose_And_Ask, nawet drobne; user może je zastosować ręcznie z propozycji, ale Self_Critic ich nie zastosuje samodzielnie.
4. THE Self_Critic SHALL NIE auto-fixować żadnej zmiany w plikach konfiguracyjnych runtime (`.env*`, `*.yaml`, `*.yml`, `*.json` w `.github/`, `mcp.json`, `Dockerfile*`, `docker-compose*`, `tsconfig.json`, `package.json`).
5. WHEN Self_Critic proponuje zmianę przez Propose_And_Ask, THE Critic_Block SHALL podawać w `🔄 Could improve` konkretną sugestię (z fragmentem proponowanego kodu/tekstu), nie ogólnik typu "rozważ refactoring".
6. IF Self_Critic znajdzie błąd merytoryczny krytyczny (logiczny błąd w kodzie, naruszenie wymagania w specie, faktyczny błąd w business_doc), THEN THE Self_Critic SHALL umieścić to jako `⚠️ Risk` z najwyższym priorytetem (jako pierwszy wpis Critic_Block) i zaproponować fix przez Propose_And_Ask.

---

### Requirement 6: Integracja z istniejącym ekosystemem — bez duplikacji

**User Story:** Jako maintainer ekosystemu chcę, żeby Self Critic NIE duplikował istniejących mechanizmów (senior-dev DoD, ai-effort MAX, verification-loop), tylko dodawał ortogonalną warstwę i wyraźnie do nich linkował, żeby nie powstał chaos sprzecznych instrukcji.

#### Acceptance Criteria

1. THE Self_Critic SHALL NIE powtarzać DoD checklisty z `senior-dev.md` Skill 3 (build log + test result + lint status) — zamiast tego, gdy Output_Type jest `code` i zmiana jest substantial, Critic_Block SHALL zawierać pole `DoD pointer: zob. senior-dev.md Skill 3 — wymagane evidence: build/tests/lint`.
2. THE Self_Critic SHALL NIE powtarzać `verification-loop` ze `ai-effort.md` punkt 3 i `agent-patterns.md` Verification Loop — zamiast tego, dla `code` z efektem runtime, Critic_Block SHALL referować "verification-loop owns runtime checks; Self-Critic checks structural correctness pre-run".
3. THE steering file `self-critic.md` SHALL deklarować w sekcji `## Spięcie z resztą ekosystemu` mapowanie: jakie inne pliki ten plik uzupełnia (ai-effort, agent-patterns, senior-dev) i gdzie kończą się jego granice (NIE robi DoD evidence collection, NIE robi runtime verification, NIE robi security audit od zera — używa `security-review` skill).
4. THE skill `self-critic` SHALL deklarować w sekcji `Related Skills` minimum: `code-review`, `security-review`, `verification-loop`, `tdd-workflow`, `eval-harness`, `audit-context-building`, `differential-review`, `sharp-edges`, `ask-questions` — i wyjaśnić jak Self_Critic używa ich jako sub-tooli zamiast je powielać.
5. WHEN agent rozpoznaje, że bieżąca odpowiedź wymaga głębszej analizy z konkretnej domeny (np. security review po zmianie auth), THE Self_Critic SHALL aktywować odpowiedni skill (`security-review`) zamiast samodzielnie improwizować analizę, i wynik tego skilla zacytować w Critic_Block.
6. THE Self_Critic SHALL respektować `safety_guardrails` i `git_safety` z system promptu — jeśli któreś z nich wymaga potwierdzenia użytkownika, Self_Critic NIE może go ominąć przez auto-fix ani przez "ja sprawdziłem, jest OK". WHERE Self_Critic mógłby zaproponować fix, który użytkownik mógłby zastosować ręcznie (a Self_Critic nie ma uprawnień do auto-fix per 5.3/5.4), THE Self_Critic SHALL i tak umieścić sugestię w `🔄 Could improve` z explicit notą `Manual fix only — requires user confirmation before applying`.
7. WHERE wiadomość usera zawiera tag `#no-critic` ALE kontekst jest High_Risk_Context (Requirement 1.5), THE Self_Critic SHALL pokazać Critic_Block z notatką `Override #no-critic odrzucony — wysokie ryzyko (security/prod/infra). Powód: <konkretny>` PO przeprowadzeniu pełnej analizy paranoid (komunikat o odrzuceniu override pojawia się jako pierwsza linia Critic_Block, nie przed analizą).

---

### Requirement 7: Confidence score — jawna miara pewności agenta

**User Story:** Jako użytkownik chcę widzieć liczbę 1-5 mówiącą jak pewny jest agent swojej odpowiedzi, żeby szybko ocenić czy potrzebny jest mój głęboki review, czy mogę polegać na agencie.

#### Acceptance Criteria

1. THE Critic_Block SHALL zawsze zawierać pole `Confidence: <N>/5`, gdzie N ∈ {1, 2, 3, 4, 5}.
2. THE Self_Critic SHALL używać następującej skali:
   - 5 = fully verified (build/test/lint zielone w tej turze, kod przeczytany linijka po linijce, brak otwartych pytań)
   - 4 = high confidence (logika sprawdzona, brak runtime evidence ale solid reasoning)
   - 3 = balanced (są niewiadome ale sensible default)
   - 2 = uncertain (kilka założeń niezweryfikowanych, możliwe pominięcie edge case)
   - 1 = fundamental doubt (potrzebna walidacja przez usera lub dodatkowe info)
3. IF Confidence ≤ 2, THEN THE Critic_Block SHALL zawierać sekcję `What I would need to raise confidence:` z konkretną listą rzeczy do sprawdzenia (np. "uruchomienie testów na hoście, dostęp do logu z wczorajszego deploymentu").
4. THE Self_Critic SHALL NIE inflować Confidence — jeśli agent nie uruchomił build/test, Confidence MAX 4 (nie 5), niezależnie od jak "oczywista" wydaje się zmiana.
5. IF zmiana dotyczy High_Risk_Context i Confidence < 4, THEN THE Critic_Block SHALL zawierać `🛑 Recommend pause for user review before proceeding` jako wyróżnione ostrzeżenie. WHERE Confidence wynosi 5 (full verification z runtime evidence) nawet w High_Risk_Context, THE Self_Critic SHALL NIE pokazywać `🛑 Recommend pause` (Confidence=5 oznacza, że zmiana została fizycznie zwalidowana — wymaga jednak stricte spełnionego Requirement 7.4: bez evidence Confidence MAX 4, więc bypass jest możliwy tylko z prawdziwym evidence).

---

### Requirement 8: Hooki — egzekucja gdy steering nie wystarcza

**User Story:** Jako maintainer ekosystemu chcę, żeby oprócz steering file istniały twarde hooki, które przypominają agentowi o Self Critic na końcu sesji i blokują wysokie ryzyko bez paranoid review, bo same kontrakty (steering) bywają omijane.

#### Acceptance Criteria

1. THE Self_Critic SHALL dostarczyć hook `.kiro/hooks/self-critic-pre-response.kiro.hook` typu `agentStop`, który po zakończeniu sesji przypomina agentowi o sprawdzeniu czy ostatnia odpowiedź zawierała Critic_Block (gdy wymagany), w trybie `askAgent` (nudge, nie blokada).
2. THE hook `self-critic-high-risk-gate.kiro.hook` SHALL używać `eventType: "preToolUse"` z `toolTypes: "write,shell"` i w prompcie do agenta wymagać paranoid Critic_Block dla każdej zmiany na ścieżce wysokiego ryzyka — niezależnie od oszacowania faktycznego ryzyka pojedynczej zmiany; pattern matching na ścieżce jest źródłem prawdy, nie ocena agenta. Agent NIE może uniknąć paranoid Critic_Block argumentując "ta konkretna zmiana jest niska-ryzyko mimo ścieżki".
3. THE hook `self-critic-pre-response.kiro.hook` SHALL działać w trybie `askAgent` (nie `runCommand`), żeby nie wprowadzać twardej blokady całego flow — agent ma rozpoznać czy critic był wymagany i sam się skorygować jeśli pominął.
4. THE hook `self-critic-high-risk-gate.kiro.hook` SHALL używać `toolTypes: "write,shell"` i w prompcie do agenta zawierać explicit listę ścieżek wysokiego ryzyka oraz instrukcję eskalacji do `paranoid` z fallbackiem na pytanie usera, jeśli agent nie ma wystarczających danych do paranoid review.
5. THE hooki SHALL NIE duplikować istniejących hooków (`senior-dev-dod-reminder`, `senior-dev-dod-gate`, `tdd-guard`, `security-prewrite-check`, `self-improvement-check`, `post-task-summary`) — w prompcie hooka MUSI być explicit notatka "ten hook skupia się na Self_Critic Critic_Block; DoD/security/TDD są w osobnych hookach i nadal obowiązują".
6. IF agent rozpoznaje, że któryś z hooków `self-critic-*` koliduje z `senior-dev-dod-gate` (oba odpalają się w tej samej fazie), THEN THE Self_Critic SHALL respektować pierwszeństwo `senior-dev-dod-gate` (DoD evidence to twardsza brama niż review jakości intencji) i Critic_Block dołączyć po DoD evidence. WHERE `senior-dev-dod-gate` jest dezaktywowany lub nie odpala się w bieżącej sesji, THE Self_Critic SHALL i tak czekać z Critic_Block do momentu zebrania DoD evidence (jeśli zmiana wymaga DoD per senior-dev.md Skill 3) — DoD sequencing jest zachowywany niezależnie od stanu hooka, bo to kontrakt steering, nie tylko hook enforcement.

---

### Requirement 9: Continuous learning — zasilanie ekosystemu uczeniem się

**User Story:** Jako maintainer chcę, żeby powtarzające się Self_Critic findings (np. "agent znowu zapomniał o edge case dla null") trafiały do `.kiro/knowledge/lessons.md`, żeby ekosystem uczył się i unikał tych samych błędów w przyszłości.

#### Acceptance Criteria

1. WHEN ten sam typ Critic_Finding (`⚠️ Risk` lub `🔄 Could improve`) pojawia się 3+ razy w ciągu 7 dni w różnych odpowiedziach, THE Self_Critic SHALL zaproponować dodanie lessons learned w `.kiro/knowledge/lessons.md` zgodnie z formatem `continuous-learning.md`.
2. THE proponowane lessons learned SHALL zawierać: datę, typ findingu (Risk/Could improve), wzorzec problemu (np. "missing null check for optional fields"), proponowaną regułę zapobiegawczą (np. "always check optional inputs explicitly with `?? defaultValue`").
3. THE Self_Critic SHALL NIE zapisywać do `lessons.md` automatycznie — proponowanie wpisu jest przez `🔄 Could improve` w Critic_Block (Propose_And_Ask), wpis robi user lub agent po zatwierdzeniu.
4. WHERE w `.kiro/knowledge/lessons.md` istnieje wpis dotyczący wzorca, na który Self_Critic chce zwrócić uwagę, THE Critic_Block SHALL zacytować ten wpis w `⚠️ Risk` (zamiast generować od zera) i zalinkować do `lessons.md`.
5. THE Self_Critic SHALL respektować Holistic_Integration_Protocol z `rules-common.md` — przy dodawaniu skilla `self-critic` aktualizuje `skill-activation-map.md` (mapowanie na Output_Type / file pattern), `index.md` (entry o skill), i loguje pierwszy wpis w `lessons.md` (jako proof-of-concept że pipeline działa).

---

### Requirement 10: Performance — Self Critic nie może spowalniać

**User Story:** Jako użytkownik chcę, żeby Self Critic dodawał minimalny overhead do odpowiedzi (czas i tokeny), żeby krytyka była rutynowa, nie irytująca.

#### Acceptance Criteria

1. THE Critic_Block dla Strictness_Level `light` SHALL mieścić się w 200 tokenach (~150 słów).
2. THE Critic_Block dla Strictness_Level `balanced` SHALL mieścić się w 400 tokenach (~300 słów).
3. THE Critic_Block dla Strictness_Level `paranoid` SHALL mieścić się w 700 tokenach (~500 słów).
4. THE Self_Critic SHALL NIE uruchamiać żadnych dodatkowych narzędzi (read_file, grep_search, execute_pwsh) tylko po to, żeby wygenerować Critic_Block, JEŚLI te informacje są już w kontekście — używa istniejącego kontekstu odpowiedzi.
5. WHERE Self_Critic potrzebuje dodatkowej weryfikacji (np. przeczytanie targetowego pliku przed zaproponowaniem fixu), THE Self_Critic SHALL używać `read_file` lub `grep_search` z explicit notką w Critic_Block "Verified by reading <file>:<line-range>", maksymalnie 2 dodatkowe wywołania na turę, żeby nie eksplodować kontekstem.
6. IF Critic_Block przekracza limit tokenów dla bieżącego strictness, THEN THE Self_Critic SHALL skondensować findings: zachować top 1 Risk + top 1 Could improve + top 1 Strength, resztę pominąć z notką "<N> additional findings condensed — increase strictness to see all".
7. THE Self_Critic SHALL podlegać Token_Budget_Calibration zdefiniowanej w glosariuszu — w fazie design ZESPÓŁ MUSI wygenerować 6 kanonicznych przykładów Critic_Block (po jednym per Output_Type: code, spec, business_doc, plan, reasoning + 1 mixed) dla każdego z trzech Strictness_Level, zmierzyć faktyczne zużycie tokenów i zalogować wyniki w `.kiro/knowledge/lessons.md`. IF którykolwiek z 18 przykładów (6 typów × 3 levels) przekracza limit z Requirement 10 punkt 1-3 o więcej niż 20%, THEN limit SHALL zostać podniesiony w designie do najbliższej setki tokenów powyżej zaobserwowanej wartości, a Requirement 10 punkt 1-3 SHALL zostać zaktualizowany przed rozpoczęciem implementacji (faza tasks).
8. THE Token_Budget_Calibration SHALL być powtórzona po każdej zmianie struktury Critic_Block (dodanie pola w Requirement 2, zmiana checklist w Requirement 4) oraz nie rzadziej niż raz na 90 dni od ostatniej walidacji, z wynikami w `lessons.md` z timestampem i hash'em wersji checklisty.
9. THE Token_Budget_Calibration SHALL być reprezentowana jako jawny task w `.kiro/specs/self-critic/tasks.md` (przy generowaniu fazy tasks) o tytule zawierającym frazę "calibrate token budgets" lub równoważną, z dependency na zaimplementowanym steering file `self-critic.md` i skill `self-critic`. IF tasks.md zostanie wygenerowany BEZ takiego taska, THEN faza implementacji SHALL być traktowana jako niekompletna (Holistic_Integration_Protocol completeness — analogicznie do Property P8) — Requirement 10 punkty 1-3 pozostaną wtedy nieskalibrowane i system będzie operował na nieskonsolidowanych estymatach.

---

### Requirement 11: Observability — user może zobaczyć decyzje critic'a

**User Story:** Jako użytkownik chcę móc sprawdzić, dlaczego Self Critic zdecydował się na konkretny strictness level / pominął critic / podniósł do paranoid, żeby debugować zachowanie i sprawdzać czy klasyfikacja jest sensowna.

#### Acceptance Criteria

1. WHEN Self_Critic pomija Critic_Block (triviality), THE Self_Critic SHALL na końcu odpowiedzi (lub w execution log) wstawić jednoliniową notatkę `<!-- self-critic: skipped (trivial response) -->` w komentarzu HTML, niewidocznym w finalnym rendering ale obecnym w transkrypcie. THE komentarz HTML SHALL być wstawiany WYŁĄCZNIE w przypadku skip-z-powodu-triviality; inne powody pominięcia (błąd klasyfikatora, brak konfiguracji, runtime issue) NIE generują tego komentarza, żeby nie zacierał on diagnostyki innych ścieżek.
2. WHEN Self_Critic eskaluje do `paranoid` z powodu High_Risk_Context, THE Critic_Block SHALL zawierać pierwszą linię `Strictness escalated to paranoid: <konkretny powód>` (np. "edits to .github/workflows/deploy.yml").
3. WHERE Override_Tag był obecny w wiadomości usera, THE Critic_Block SHALL wskazać go w pierwszej linii (np. `Strictness: paranoid (forced by #critic-paranoid)` albo `Skipped (blocked: #no-critic, but escalated to paranoid by High_Risk_Context)`). WHEN Critic_Block jest pominięty z powodu triviality (Requirement 1.2) ALE wiadomość usera zawierała Override_Tag (np. `#no-critic`, `#critic-light`), THE komentarz HTML z Requirement 11.1 SHALL zostać rozszerzony do formy `<!-- self-critic: skipped (trivial response, override=<tag>) -->`, żeby nie tracić śladu o intencji usera.
4. WHEN user wpisuje komendę `#critic-explain`, THE Self_Critic SHALL w następnej turze zacytować ostatni Critic_Block i wyjaśnić jak doszedł do każdego findingu i Confidence score, w formie checklisty.
5. THE Self_Critic SHALL NIE zapisywać Critic_Block findings do żadnego trwałego pliku poza `lessons.md` (i to tylko po zatwierdzeniu przez usera) — to ma być transient feedback, nie audit log.

---

### Requirement 12: Configuration file — konfiguracja per-projekt

**User Story:** Jako maintainer projektu chcę móc skonfigurować domyślny strictness, output types objęte critic'iem, dodatkowe ścieżki high-risk, i listę override'ów per-projekt, żeby Self Critic dopasować do specyfiki projektu (G-BOSS MVP, Strong Finisz, Kiro Power Agent).

#### Acceptance Criteria

1. THE Self_Critic SHALL czytać konfigurację z pliku `.kiro/settings/self-critic.json` (jeśli istnieje), z fallback na embedded defaults.
2. THE konfiguracja SHALL obsługiwać klucze: `defaultStrictness` (`light`/`balanced`/`paranoid`), `outputTypesEnabled` (lista Output_Types objętych critic'iem; domyślnie wszystkie), `additionalHighRiskPaths` (lista glob patterns dodawanych do High_Risk_Context), `disabledTags` (lista override tagów, których nie wolno respektować w tym projekcie), `lessonsAutoPropose` (boolean, domyślnie `true`, sterujący Requirement 9.1), `tokenLooksLikeAction` (boolean, domyślnie `false`, fallback heurystyka dla Triviality_Detector w językach spoza whitelisty per Requirement 13.1.d.iii i 13.10), `additionalArchivePaths` (lista stringów; domyślnie `[]`, alternatywne lokalizacje archiwum Critic_History_Store per Requirement 14.10-14.11), `defaultLanguageConvention` (string z {`ts`, `js`, `py`, `rb`, `rs`, `kt`, `go`, `java`, `swift`}; domyślnie `ts`, używany przez kaskadę detekcji języka w Requirement 14.3 jako det.3 fallback gdy `repo-language-stats.json` niedostępny), `archiveSizeMonitoring` (object z polami `enabled` (boolean, domyślnie `true`), `warnThresholdMb` (number, domyślnie 50), `errorThresholdMb` (number, domyślnie 200) — sterujący Requirement 14.13).
3. IF plik `.kiro/settings/self-critic.json` istnieje ale zawiera niepoprawny JSON, THEN THE Self_Critic SHALL zalogować ostrzeżenie w execution log (komentarz HTML jak w 11.1, w formie `<!-- self-critic: config invalid JSON, using embedded defaults -->`) i użyć embedded defaults zamiast zatrzymywać agenta lub używać częściowo sparsowanej konfiguracji.
4. THE plik `.kiro/settings/self-critic.json` SHALL mieć zestaw bezpiecznych defaultów embedded w steering file `self-critic.md`, żeby brak pliku konfiguracyjnego nie wyłączał systemu — Self_Critic z brakiem konfigu działa jak `defaultStrictness=balanced, outputTypesEnabled=all, additionalHighRiskPaths=[], disabledTags=[], lessonsAutoPropose=true`.
5. WHERE projekt ma plik `.kiro/settings/self-critic.json` z `defaultStrictness="paranoid"`, THE Self_Critic SHALL NIE pozwalać na obniżenie strictness przez `#critic-light` w wiadomości usera (override blokowany w stronę "weakening", dozwolony w stronę "strengthening").

---

### Requirement 13: Triviality_Detector — deterministyczny klasyfikator trywialności

**User Story:** Jako maintainer i jako użytkownik chcę, żeby decyzja "czy odpowiedź jest trywialna" była deterministyczna, oparta na obserwowalnych regułach (długość, struktura, typ akcji), a nie na nieprzewidywalnym LLM-based zgadywaniu, żeby Property P1 (determinizm) był testowalny i żebym mógł audytować decyzje critic'a w razie wątpliwości.

#### Acceptance Criteria

1. THE Triviality_Detector SHALL klasyfikować odpowiedź jako trywialną wtedy i tylko wtedy, gdy spełnione są WSZYSTKIE poniższe warunki: (a) długość odpowiedzi ≤ 60 słów po stripped markdown, (b) brak bloku ```<lang>``` (heurystyka jak w Property P4: lang ∈ {ts, js, py, go, java, rs, cpp, kt, swift, rb, sh, ps1, sql, json, yaml, yml, toml, dockerfile}), (c) odpowiedź NIE zawiera fragmentu z modyfikacją pliku (brak referencji do `fs_write`, `str_replace`, `fs_append` w execution log dla tej tury), (d) odpowiedź zawiera nie więcej niż 1 KROK_LOGICZNY, gdzie KROK_LOGICZNY jest zdefiniowany jako: zdanie zakończone kropką, średnikiem, wykrzyknikiem lub znakiem zapytania zawierające MINIMUM 4 słowa po stripped markdown ORAZ spełniające co najmniej jeden z trzech warunków językowych: (d.i) zawiera czasownik z whitelisty PL+EN+DE+ES+FR+IT+CS+PT (regex w punkcie 1.5 niżej), (d.ii) zawiera dowolny token zakończony charakterystyczną końcówką fleksyjną z whitelisty końcówek (regex `\w{3,}(uje|ują|ujemy|ujecie|isz|emy|ecie|ies|ied|ing|en|et|ert|ieren|amos|emos|imos|aient|ions|ent|iamo|iate|ate|ujeme|ujete|amo|emo|imo|amos|emos|ção|aram)\b` — pokrywa formy osobowe i imiesłowy w głównych językach europejskich), (d.iii) konfiguracja `.kiro/settings/self-critic.json` zawiera klucz `tokenLooksLikeAction: true` (fallback heurystyka — każdy token alfanumeryczny ≥3 znaki w zdaniu liczy się jako potencjalny verb, używać tylko gdy user pisze w języku spoza whitelist). Krótkie potwierdzenia bez tokenu spełniającego d.i/d.ii/d.iii ("Tak.", "Zrobione.", "OK.", "Done.", "Ja.", "Sí.", "Oui.") NIE liczą się jako KROK_LOGICZNY. Lista markdown z >1 elementem spełniającym definicję KROK_LOGICZNY to ≥2 kroki.
2. IF którykolwiek z warunków (a)-(d) z punktu 1 NIE jest spełniony, THEN Triviality_Detector SHALL sklasyfikować odpowiedź jako nietrywialną i wymagać Critic_Block.
3. THE Triviality_Detector SHALL ewaluować warunki (a)-(d) w stałej kolejności (długość → presence of code → file mods → liczba kroków) — pierwsza warunek niespełniona kończy ewaluację z wynikiem "nietrywialne".
4. THE Triviality_Detector SHALL używać tej samej heurystyki dla `lang` w warunku (b) co Property P4 punkt 1 (synchronizacja whitelisty języków) — IF whitelist w P4 zostanie zmieniona, THEN Requirement 13 punkt 1.b SHALL zostać zaktualizowany w tej samej iteracji designu/implementacji.
5. THE Triviality_Detector SHALL być implementowany jako deterministyczna funkcja `classify(response_content, execution_log) -> {trivial, non_trivial}` bez żadnych LLM-based prompt evaluations — wszystkie decyzje wynikają wyłącznie z parsowania struktury odpowiedzi i execution log.
6. IF Triviality_Detector napotka odpowiedź której nie da się sparsować (malformed markdown, nieoczekiwany format), THEN SHALL zwrócić "non_trivial" jako fail-safe (zachować Critic_Block) i zalogować w komentarzu HTML `<!-- self-critic: triviality parse error, defaulting to non_trivial -->` zgodnie z Requirement 11.1 wzorcem komentarzy.
7. THE Triviality_Detector SHALL zwracać identyczną klasyfikację dla dwóch tożsamych wejść (response_content, execution_log) — to jest formalna gwarancja Property P1 (Critic_Block determinizm) na poziomie warstwy klasyfikującej.
8. THE warunek 1.d.i SHALL używać następującej multilingual whitelisty czasowników (case-insensitive, word boundaries), z aktywacją regex'u WYŁĄCZNIE dla wykrytego języka odpowiedzi (auto-detekcja zgodnie z `style.md`) — nie dla wszystkich jednocześnie, żeby uniknąć cross-language false-positives (np. polskie końcówki `-uje` dopasujące angielskie "argue"). Mapowanie język → regex whitelist:
   - **PL**: `\b(jest|są|ma|mają|robi|robią|zwraca|zwracają|tworzy|tworzą|usuwa|usuwają|aktualizuje|dodaje|zmienia|wymaga|musi|powinien|wystarczy|wynika|implikuje|oznacza)\b`
   - **EN**: `\b(is|are|has|have|does|do|returns|creates|removes|updates|adds|changes|requires|must|should|implies|means)\b`
   - **DE**: `\b(ist|sind|hat|haben|macht|machen|gibt|geben|erzeugt|braucht|muss|sollte|bedeutet)\b`
   - **ES**: `\b(es|son|tiene|tienen|hace|hacen|devuelve|crea|elimina|actualiza|requiere|debe|significa)\b`
   - **FR**: `\b(est|sont|a|ont|fait|font|retourne|crée|supprime|met|change|nécessite|doit|signifie)\b`
   - **IT**: `\b(è|sono|ha|hanno|fa|fanno|restituisce|crea|rimuove|aggiorna|cambia|richiede|deve|significa)\b`
   - **CS**: `\b(je|jsou|má|mají|dělá|dělají|vrací|vytváří|odstraňuje|aktualizuje|vyžaduje|musí|znamená)\b`
   - **PT**: `\b(é|são|tem|têm|faz|fazem|retorna|cria|remove|atualiza|muda|requer|deve|significa)\b`

   THE Triviality_Detector SHALL używać whitelisty TYLKO dla wykrytego języka. IF auto-detekcja zwróci kod języka, dla którego whitelist istnieje, THEN użyj odpowiedniej whitelisty. IF zwróci kod spoza whitelisty (8 języków UE), THEN przejdź do warunku 1.d.iii (fallback) bez próbowania innych whitelist.
9. THE warunek 1.d.ii SHALL używać regex'u końcówek fleksyjnych aktywowanego TYLKO dla wykrytego języka, zgodnie z mapowaniem:
   - **PL**: `\w{3,}(uje|ują|ujemy|ujecie|ujesz|ujemy)\b`
   - **EN**: `\w{3,}(ies|ied|ing|s)\b` (uwaga: ostrożnie z bare `s` — wymaga dodatkowej heurystyki w designie żeby uniknąć rzeczowników w l.mn.; jeśli design uzna `s` za zbyt ryzykowne, pomija ten suffix dla EN)
   - **DE**: `\w{3,}(en|et|ert|ieren)\b`
   - **ES**: `\w{3,}(amos|emos|imos|aron|ieron)\b`
   - **FR**: `\w{3,}(aient|ions|ent|issent)\b`
   - **IT**: `\w{3,}(iamo|iate|ate|isce)\b`
   - **CS**: `\w{3,}(ujeme|ujete|uje|ují)\b`
   - **PT**: `\w{3,}(amos|emos|imos|aram|eram|ção)\b`

   THE Triviality_Detector SHALL stosować TYLKO regex odpowiadający wykrytemu językowi — nigdy nie kombinować końcówek z różnych języków w jeden regex. IF wykryty język spoza whitelisty 8 języków UE, THEN warunek d.ii NIE aktywuje się (przechodzi do d.iii fallback).
10. WHERE wiadomość użytkownika i odpowiedź agenta są w języku spoza whitelisty z punktów 8 i 9 (auto-detekcja zwróciła kod inny niż `pl|en|de|es|fr|it|cs|pt`), THE Triviality_Detector SHALL automatycznie aktywować fallback z punktu 1.d.iii (treating każdy token alfanumeryczny ≥3 znaki jako potencjalny verb), niezależnie od wartości w `.kiro/settings/self-critic.json`. To zapewnia że Triviality_Detector NIE klasyfikuje wszystkich odpowiedzi w nieobsługiwanym języku jako trivial (bezpieczny default: częściej wymagać Critic_Block niż go pomijać).
11. IF auto-detekcja języka zawiedzie (brak danych, ambigwitne wejście, mieszane języki), THEN THE Triviality_Detector SHALL fail-safe na "non_trivial" (zachować Critic_Block) — analogicznie do Requirement 13.6 dla malformed markdown.

---

### Requirement 14: Critic_History_Store — storage dla powtarzających się findings

**User Story:** Jako maintainer chcę, żeby system liczenia powtarzających się findings w 7-dniowym oknie (Requirement 9.1) miał konkretny mechanizm storage, żeby propozycje wpisów do `lessons.md` były oparte na faktycznych danych a nie na pamięci agenta między sesjami.

#### Acceptance Criteria

1. THE Self_Critic SHALL używać pliku `.kiro/knowledge/critic-history.jsonl` jako Critic_History_Store — append-only JSON Lines, jeden finding na linię.
2. WHEN Critic_Block zawiera ⚠️ Risk lub 🔄 Could improve, THE Self_Critic SHALL dopisać do Critic_History_Store rekord o strukturze: `{timestamp: ISO8601, type: "risk"|"could_improve", outputType: <Output_Type>, fingerprint: <hash>, normalizedPattern: <string>, firstExampleSnippet: <string|null>, occurrenceCount: <integer>}`. Pole `fingerprint` to SHA-256 z `normalizedPattern`. Pole `firstExampleSnippet` zawiera de-identyfikowany ale czytelny snippet (max 200 znaków, z usuniętymi nazwami plików/ścieżek/sekretów ale ZACHOWANYMI nazwami zmiennych/symboli generycznymi placeholderami w stylu `var_1`, `func_2`) WYŁĄCZNIE dla pierwszego wystąpienia danego `fingerprint` w Critic_History_Store; dla kolejnych wystąpień pole jest `null` żeby uniknąć duplikacji. Pole `occurrenceCount` to liczba dotychczasowych zapisów z tym samym `fingerprint` w aktualnym (nie zarchiwizowanym) Critic_History_Store, używane jako szybki indeks dla Continuous_Learning_Pipeline.
3. THE `normalizedPattern` SHALL być wygenerowany jako: lower-cased treść findingu po usunięciu cytatów kodu, nazw plików, ścieżek i konkretnych liczb (zamienione na placeholdery `<FILE>`, `<NUM>`, `<CODE>`, `<IDENT>`), z następującymi regułami zachowania semantycznych prefiksów dla identyfikatorów. THE rozpoznawanie języka programowania SHALL stosować wieloźródłową kaskadę detekcji w stałej kolejności: (det.1) rozszerzenie pliku w `firstExampleSnippet` (`.ts/.tsx` → TS, `.js/.jsx` → JS, `.py` → Python, `.rb` → Ruby, `.rs` → Rust, `.kt/.kts` → Kotlin, `.go` → Go, `.java` → Java, `.swift` → Swift), (det.2) gdy snippet nie zawiera ścieżki pliku, ale Output_Type to `code` — Self_Critic SHALL odczytać dominujący język z pliku `.kiro/knowledge/repo-language-stats.json` (struktura: `{"primary": "ts", "secondary": ["py", "rs"], "lastUpdated": ISO8601}`), generowanego wcześniej przez setup hook lub odświeżanego przez `pnpm run check:context-drift` na podstawie liczby plików per rozszerzenie w repo, (det.3) gdy plik repo-language-stats.json nie istnieje — Self_Critic SHALL fallback na konwencję wskazaną w `.kiro/settings/self-critic.json` przez nowy klucz `defaultLanguageConvention` (typ: string z {`ts`, `js`, `py`, `rb`, `rs`, `kt`, `go`, `java`, `swift`}; domyślnie `ts`), (det.4) gdy żadne ze źródeł nie zwróci języka — fallback na TS (najczęstszy w obsługiwanych projektach), z dołączeniem komentarza HTML `<!-- self-critic: language detection unavailable, normalized as ts -->` zgodnie z wzorcem Requirement 11.1.

   Następnie, na podstawie wykrytego języka, stosuj reguły:
   - **JS/TS/Python/Java/Swift** (camelCase, prefix-based getters): identyfikatory pasujące do regex `^(get|set|has|is|can|should|will|do|did|update|create|delete|remove|add|find|fetch|parse|validate|render|handle)[A-Z]\w*` SHALL być znormalizowane jako `<IDENT:get>`, `<IDENT:set>`, `<IDENT:has>` itd. (zachowanie prefiksu jako semantyczny tag).
   - **Ruby** (snake_case, suffix-based predicates): identyfikatory pasujące do regex `^\w+\?$` SHALL być znormalizowane jako `<IDENT:predicate>`; identyfikatory pasujące do regex `^\w+!$` SHALL być znormalizowane jako `<IDENT:bang>` (mutacja); reszta `<IDENT>`. Identyfikatory zaczynające się od `set_`/`get_`/`has_`/`is_` SHALL być znormalizowane jak w JS/TS (prefix-based).
   - **Rust** (snake_case z prefiksami konwersji): identyfikatory pasujące do regex `^(as|to|into|from|try_into|try_from|is|has)_\w+` SHALL być znormalizowane jako `<IDENT:as>`, `<IDENT:to>`, `<IDENT:into>` itd. (zachowanie prefiksu konwersji).
   - **Kotlin** (camelCase, ale getters mogą być property access bez prefiksu): identyfikatory pasujące do regex `^(get|set|is|has)[A-Z]\w*` SHALL być znormalizowane jak w JS/TS. DLA identyfikatorów zaczynających się od małej litery i niemających prefiksu, Self_Critic SHALL stosować kontekstową heurystykę na poziomie `firstExampleSnippet`: (kt.a) IF identyfikator występuje po znaku `=` lub przed `=` w pozycji left-hand-side (regex `\b<ident>\s*=` lub `=\s*<ident>\b` w odległości ≤80 znaków od wzmianki w findingu), THEN znormalizuj jako `<IDENT:property-write>`, (kt.b) IF identyfikator występuje przed `(` lub po `.` w pozycji property access (regex `\.\s*<ident>\b` lub `<ident>\s*\(`), THEN znormalizuj jako `<IDENT:property-read>`, (kt.c) IF żadne nie pasuje (np. snippet zbyt krótki by określić kontekst, finding nie cytuje konkretnej linii), THEN znormalizuj jako generic `<IDENT>`. To zmniejsza false-positive merge'y dla projektów Kotlin-heavy bez wymagania pełnego parsera AST.
   - **Go** (PascalCase publiczne, camelCase prywatne): identyfikatory pasujące do regex `^(Get|Set|Has|Is|New|Make)[A-Z]\w*` SHALL być znormalizowane jako `<IDENT:Get>`, `<IDENT:Set>` itd.; reszta `<IDENT>`.
   - **Inne języki / nierozpoznane rozszerzenie / brak `firstExampleSnippet`**: stosuj konwencję wynikającą z kaskady detekcji det.2-det.4 powyżej (NIE hardcoded JS/TS — kaskada zwraca decyzję per repo). Pozostałe identyfikatory bez rozpoznawalnego prefiksu (np. `userId`, `email`, `payload`) SHALL być znormalizowane jako generic `<IDENT>`.

   THE `firstExampleSnippet` z punktu 2 SHALL zachowywać poziom kontekstu wystarczający do diagnostyki konkretnego buga (np. dla wzorca "missing null check for `<IDENT>`" snippet zachowa "missing null check for userId in deal-room-checklist.controller.ts:147"), ale BEZ wartości sekretów, tokenów, ani fragmentów z plików zawierających `secret`/`password`/`token`/`api_key` w nazwie zmiennej.
4. THE Critic_History_Store SHALL NIE przechowywać pełnej treści odpowiedzi agenta ani pełnego tekstu findingu — wyłącznie znormalizowany wzorzec i jego hash, zgodnie z Requirement 11.5 zasadą transient feedback.
5. WHEN Continuous_Learning_Pipeline z Requirement 9.1 sprawdza powtórzenia, THE Self_Critic SHALL czytać Critic_History_Store i zliczać rekordy z tym samym `fingerprint` w ostatnich 7 dniach (timestamp ≥ now - 7 days). IF liczba ≥ 3, THEN propozycja wpisu w `lessons.md` SHALL zostać dołączona do Critic_Block jako 🔄 Could improve.
6. THE Self_Critic SHALL stosować rotację Critic_History_Store: gdy plik przekroczy 5000 linii LUB rozmiar 2 MB, najstarsze rekordy (sortowane po `timestamp`) SHALL zostać przeniesione do `.kiro/knowledge/critic-history-archive-<YYYY-MM>.jsonl` w paczkach miesięcznych. Aktywny plik zachowuje wyłącznie ostatnie 30 dni (window większy niż 7-day liczenie z 9.1, żeby uniknąć boundary effects).
7. IF Critic_History_Store nie istnieje (pierwsze uruchomienie systemu), THEN Self_Critic SHALL utworzyć pusty plik przy pierwszym zapisie i NIE traktować braku pliku jako błąd. IF zapis do Critic_History_Store zawiedzie (filesystem error, permission denied), THEN Self_Critic SHALL zalogować ostrzeżenie w komentarzu HTML `<!-- self-critic: history store write failed: <reason> -->` i kontynuować generowanie odpowiedzi (Continuous_Learning_Pipeline degraduje gracefully — Critic_Block dalej się pokazuje, tylko liczenie powtórzeń tymczasowo nieaktywne).
8. THE plik `.kiro/knowledge/critic-history.jsonl` SHALL być dodany do `.gitignore` projektu jako lokalny artefakt (każdy maintainer ma własną historię), z wyjątkiem szablonu `.kiro/knowledge/critic-history.jsonl.template` (pusty plik zatwierdzony do repo) który dokumentuje strukturę.
9. WHEN Continuous_Learning_Pipeline z Requirement 9.1 proponuje wpis do `lessons.md` na podstawie ≥3 powtórzeń, THE propozycja SHALL zacytować `firstExampleSnippet` z najwcześniejszego rekordu o danym `fingerprint` (zgodnie z Requirement 14.2) jako konkretny przykład problemu, oraz aktualne `occurrenceCount` jako uzasadnienie pilności. To gwarantuje że propozycja w `lessons.md` jest oparta na faktycznym, czytelnym przykładzie a nie wyłącznie na zanonimizowanym wzorcu.
10. THE Critic_History_Store archive lookup (referowany w Property P11) SHALL działać według następujących reguł: (a) podstawowa lokalizacja archiwum to `.kiro/knowledge/critic-history-archive-<YYYY-MM>.jsonl` (relatywnie do roota repo), (b) IF archiwum jest skompresowane (`.gz` lub `.zst` suffix dodany do nazwy), THEN Continuous_Learning_Pipeline SHALL spróbować dekompresji w pamięci (bez modyfikacji pliku) używając w kolejności: (b.i) PRIMARY — natywna biblioteka runtime'u agenta (Node.js `zlib.gunzipSync` dla `.gz`, Python `gzip.decompress` dla `.gz`), preferowana zawsze gdy dostępna bez dodatkowej instalacji, (b.ii) SECONDARY — system binary z PATH (`gzip -dc`, `zstd -dc`) jako fallback gdy native unavailable, (b.iii) BRAK — gdy ani native ani binary niedostępne, traktować jako "archive unavailable" z konkretną notą wskazującą czego brakuje (np. `archive compressed with .zst but neither runtime native nor zstd binary available`). Format `.zst` SHALL być wspierany WYŁĄCZNIE jeśli (b.ii) zwróci sukces, ponieważ Node.js i Python nie mają natywnego zstd w stdlib. (c) IF archiwum jest poza repo (np. plik symlinkuje do storage zewnętrznego, lub został przeniesiony per `additionalArchivePaths` w `.kiro/settings/self-critic.json`), THEN Continuous_Learning_Pipeline SHALL czytać z dodatkowych ścieżek wymienionych w `additionalArchivePaths` (lista absolute paths albo glob patterns; domyślnie pusta), z zachowaniem 5-sekundowego timeoutu na pojedynczy odczyt. (d) IF żadna z lokalizacji nie jest dostępna w czasie 5 sekund łącznego budżetu lookup, THEN Continuous_Learning_Pipeline SHALL zwrócić propozycję bez `firstExampleSnippet` z eksplicytną notą `first example archived; archive unavailable: <reason>` zamiast snippetu (graceful degradation per Property P11).
11. THE konfiguracja `.kiro/settings/self-critic.json` SHALL obsługiwać dodatkowy klucz `additionalArchivePaths` (typ: lista stringów; domyślnie `[]`) — pozwala maintainerowi wskazać alternatywne lokalizacje archiwów (np. backup na NAS, S3 mount, share filesystem) używane wyłącznie przez Critic_History_Store archive lookup z punktu 10.
12. THE Self_Critic SHALL domyślnie zapisywać archiwum BEZ kompresji (czysty `.jsonl`) — to zapewnia że primary lookup (10.a) działa niezależnie od dostępności bibliotek/binarek. Kompresja archiwum (`.gz` lub `.zst`) jest opcjonalna i wymaga jawnej akcji maintainera (np. cron `gzip` na archiwum starsze niż 90 dni); Self_Critic NIE kompresuje plików sam z siebie. To eliminuje główne ryzyko platform-specific (Windows nie ma `zstd` w PATH domyślnie) — kompresja jest wyłącznie inicjowana przez maintainera świadomego co zainstalował.
13. THE Self_Critic SHALL monitorować łączny rozmiar Critic_History_Store + wszystkich archiwów w `.kiro/knowledge/critic-history*.jsonl` (z uwzględnieniem skompresowanych wariantów) i zwracać ostrzeżenie w komentarzu HTML zgodnie z Requirement 11.1, gdy rozmiar przekroczy próg `warnThresholdMb` z konfiguracji `archiveSizeMonitoring` (domyślnie 50 MB), oraz `🛑 Critic_History_Store size critical: <size>MB > <error_threshold>MB; consider archive cleanup or compression` jako wyróżnione ostrzeżenie w `Critic_Block` (z najwyższym priorytetem, jako pierwszy wpis), gdy rozmiar przekroczy `errorThresholdMb` (domyślnie 200 MB). THE pomiar SHALL być wykonywany maksymalnie raz na 24 godziny (cache wyniku z timestamp w pamięci sesji), żeby nie eksplodować I/O. IF `archiveSizeMonitoring.enabled` jest `false`, THEN monitoring SHALL być pominięty.
14. THE faza tasks.md (generowana w fazie design) SHALL zawierać jawny task w sekcji "Critic_History_Store maintenance" o tytule zawierającym frazę "verify archive size growth pattern after 30 days of usage" lub równoważną, z dependency na zaimplementowanym Critic_History_Store (Requirement 14.1-14.7). THE task SHALL wymagać: (a) zmierzenia faktycznego rozmiaru `.kiro/knowledge/critic-history.jsonl` po 30 dniach typowego użycia w pilotowym projekcie (G-BOSS MVP, Strong Finisz, lub Kiro Power Agent), (b) policzenia średniej liczby findings/dzień i extrapolacji na 12 miesięcy, (c) jeśli ekstrapolacja na 12 miesięcy przekracza 100 MB, propozycji obniżenia `warnThresholdMb`/`errorThresholdMb` w domyślach lub aktywacji opcjonalnej kompresji. Wynik SHALL być zalogowany w `lessons.md` jako entry kalibracyjny analogicznie do Token_Budget_Calibration (Requirement 10.7).

---

## Correctness Properties (PBT-style invariants)

Te niezmienniki Self_Critic SHALL spełniać dla każdego wejścia. Posłużą do walidacji w fazie design / tasks.

### Property P1: Critic_Block obecność jest deterministyczna

For all (response_content, user_message, project_config, file_context):
- WHEN Self_Critic sklasyfikuje (Output_Type, triviality, High_Risk, Override_Tag) tak samo dla dwóch identycznych wejść, THE decyzja "Critic_Block dołączony / pominięty / paranoid" SHALL być identyczna.

### Property P2: Round-trip strictness

For all Strictness_Level ∈ {light, balanced, paranoid}:
- IF user wpisze `#critic-<level>` w wiadomości, THEN Critic_Block w tej turze SHALL zawierać pola dokładnie odpowiadające Strictness_Level z Requirement 2 i 3.
- IF Critic_Block zawiera pola P, Q, R, THEN da się jednoznacznie wywnioskować Strictness_Level z których P, Q, R wynikają.

### Property P3: High_Risk dominuje override

For all (user_message, file_context):
- IF file_context spełnia High_Risk_Context AND user_message zawiera `#no-critic` lub `#critic-light`, THEN Critic_Block SHALL być obecny w trybie `paranoid` (nigdy nie pominięty, nigdy nie obniżony).

### Property P4: Auto_Fix nie dotyka kodu/configu

For all (response_content):
- IF response_content zawiera fragment kodu (heurystyka: blok ```<lang>``` z lang ∈ {ts, js, py, go, java, rs, cpp, kt, swift, rb, sh, ps1}), THEN Self_Critic SHALL NIE zastosować Auto_Fixable_Issue do tego fragmentu — wszystko Propose_And_Ask.
- IF response_content zawiera fragment z plikiem konfiguracyjnym z whitelisty 5.4, THEN to samo.

### Property P5: Confidence ≤ 4 bez verification evidence

For all (response_content):
- IF response_content zmienia kod ALE nie zawiera fragmentu logu uruchomienia testów / build'u w tej samej odpowiedzi, THEN Confidence_Score SHALL być ≤ 4. (Confidence=5 wymaga evidence że agent fizycznie sprawdził runtime.)

### Property P6: Idempotence Critic_Block

For all (response_content):
- WHEN Self_Critic dołącza Critic_Block do response_content i potem ten sam Critic_Block trafia na drugą rundę critic'a (rzadki case, ale teoretyczny), THE drugi Critic_Block SHALL zwrócić `Looks solid — no concerns at strictness=<level>` z Confidence_Score ≥ 4 dla pierwszego (znormalizowanego) Critic_Block. Innymi słowy: krytyka krytyki zbiega do fixed pointu.

### Property P7: Token budget invariant

For all (response_content, Strictness_Level):
- WHEN Critic_Block jest generowany dla Strictness_Level, THE liczba tokenów Critic_Block SHALL nie przekroczyć limitu z Requirement 10 (200/400/700) dla tego poziomu — z mechanizmem kondensacji z 10.6 jako bezpiecznikiem.

### Property P8: Holistic_Integration_Protocol completeness

For all addition of `self-critic` to ekosystem:
- WHEN skill `self-critic` jest dodany do `.kiro/skills/self-critic/SKILL.md`, THEN MUSI istnieć równocześnie: aktualizacja `.kiro/steering/skill-activation-map.md`, wpis w `.kiro/steering/index.md` (jeśli ma sekcję skills), wpis (lub propozycja) w `.kiro/knowledge/lessons.md` o pierwszej iteracji.
- IF któraś z tych zależności nie jest spełniona, THEN integracja SHALL być traktowana jako niekompletna i build/setup hook SHALL ostrzec.

### Property P9: Triviality_Detector determinism

For all (response_content, execution_log):
- WHEN Triviality_Detector klasyfikuje to samo (response_content, execution_log) dwukrotnie, THE wynik (`trivial` lub `non_trivial`) SHALL być identyczny — gwarantowane przez Requirement 13.5 (rule-based, nie LLM-based) i Requirement 13.7 (idempotent function signature).
- IF którykolwiek z warunków a-d z Requirement 13.1 zwróci niedeterministyczny wynik (np. liczenie słów daje różne wartości dla tego samego tekstu), THEN implementacja MUSI być uznana za buggy i wymaga regression testu.

### Property P10: Critic_History_Store fingerprint stability

For all pairs (finding_1, finding_2) gdzie finding_1 i finding_2 różnią się tylko nazwami plików, konkretnymi liczbami lub fragmentami kodu:
- THEIR `normalizedPattern` SHALL być identyczny (Requirement 14.3 normalization rules).
- THEIR `fingerprint` (SHA-256 z `normalizedPattern`) SHALL być identyczny.
- Implication: liczenie powtórzeń w Continuous_Learning_Pipeline (Requirement 9.1) jest oporne na cosmetic differences i wykrywa prawdziwe wzorce.

For all (finding_1, finding_2) gdzie różnią się ZNACZĄCO (różny typ findingu, różny Output_Type, różny intent):
- THEIR `fingerprint` SHALL być różny — fingerprint nie powinien dawać kolizji dla różnych klas problemów.

### Property P11: First-example preservation invariant

For all findings F1, F2, ..., Fn z tym samym `fingerprint` w Critic_History_Store (uporządkowane chronologicznie po `timestamp`):
- F1 SHALL mieć niepuste pole `firstExampleSnippet` (Requirement 14.2).
- F2..Fn SHALL mieć `firstExampleSnippet = null` (Requirement 14.2 — anti-duplication).
- WHEN Continuous_Learning_Pipeline proponuje wpis w `lessons.md` (Requirement 14.9), THE propozycja SHALL zawsze cytować snippet z F1 (najwcześniejszego rekordu) — nie z F2..Fn (które są null) ani z bieżącego findingu (który po wpisaniu staje się Fn+1 i też ma null).
- IF F1 zostanie zarchiwizowany (rotacja per Requirement 14.6), THEN Continuous_Learning_Pipeline SHALL zastosować archive lookup zgodnie z Requirement 14.10 (wszystkie 4 reguły a-d) zanim zwróci propozycję bez snippetu — gwarantowane graceful behavior: archive available → snippet retrieved; archive unavailable → propozycja zawiera notę `first example archived; archive unavailable: <reason>`.

### Property P12: Triviality_Detector edge-case stability

For all (response_content, execution_log) gdzie response_content jest krótkim potwierdzeniem typu "Tak.", "Zrobione.", "OK.", "Done.", "Yes.", "Got it.":
- Triviality_Detector SHALL zwrócić `trivial` (Requirement 13.1.d definicja KROK_LOGICZNY wymaga ≥4 słów + czasownika osobowego, więc 1-2 słowne potwierdzenia nie liczą się jako kroki).

For all (response_content, execution_log) gdzie response_content zawiera dwa zdania, każde ≤3 słowa, bez czasowników osobowych (np. "OK. Zrobione." — 2 zdania, 0 KROK_LOGICZNY):
- Triviality_Detector SHALL zwrócić `trivial` — to chroni przed false-positive nietrywialności dla minimalistycznych odpowiedzi.

For all (response_content, execution_log) gdzie response_content zawiera jedno zdanie ≥4 słów z czasownikiem osobowym (np. "Plik został zaktualizowany pomyślnie."):
- Triviality_Detector SHALL ewaluować dalej (warunki a-c z Requirement 13.1) zanim zdecyduje — pojedynczy KROK_LOGICZNY nie wystarcza do uznania za nietrywialne, jeśli warunki a-c są spełnione (≤60 słów, brak kodu, brak modyfikacji).

### Property P13: Language detection cascade fallback safety

For all findings F z brakującą lub niejednoznaczną informacją o języku programowania (snippet bez rozszerzenia pliku, spec/business_doc bez referencji do konkretnego pliku, plik o nietypowym rozszerzeniu):
- Language detection cascade z Requirement 14.3 (det.1 → det.2 → det.3 → det.4) SHALL ZAWSZE zwrócić jakąś wartość — nigdy nie zawiesić się ani nie zwrócić undefined.
- Każda kolejna warstwa kaskady SHALL być zdolna do gracefulnej degradacji do następnej, gwarantując że końcowa det.4 zawsze daje deterministyczny output (TS jako absolute last-resort, z komentarzem HTML).
- IF kaskada zatrzyma się przed det.4 (znajdzie odpowiedź wcześniej), THEN wynik SHALL być stabilny w czasie — drugie wywołanie z tym samym findingiem SHALL zwrócić tę samą warstwę (det.1, det.2 lub det.3) i ten sam język, dopóki źródło danych (rozszerzenie / `repo-language-stats.json` / config) się nie zmieni.

### Property P14: Critic_History_Store size monitoring telemetry

For all run-time stanów Critic_History_Store, gdy `archiveSizeMonitoring.enabled = true`:
- WHEN łączny rozmiar (Critic_History_Store + archiwa) przekroczy `warnThresholdMb`, THE Self_Critic SHALL wstawić komentarz HTML `<!-- self-critic: history store size <X>MB exceeds warn threshold <Y>MB -->` w aktualnej odpowiedzi, gdzie X to faktyczna mierzona wielkość, Y to skonfigurowany próg.
- WHEN rozmiar przekroczy `errorThresholdMb`, THE Critic_Block SHALL zawierać `🛑 Critic_History_Store size critical` jako pierwszy wpis (wyróżniony, wyższy priorytet niż inne Risk).
- WHEN rozmiar jest poniżej `warnThresholdMb`, THE Self_Critic SHALL pomijać monitoring output całkowicie (brak komentarzy, brak Risk wpisów) — żeby nie zaśmiecać Critic_Block irrelevant info.
- THE pomiar SHALL być cache'owany na 24h zgodnie z Requirement 14.13 — Property gwarantuje że dwa wywołania w obrębie 24h zwrócą tę samą wartość (cache idempotent), a po 24h cache się odświeża.
