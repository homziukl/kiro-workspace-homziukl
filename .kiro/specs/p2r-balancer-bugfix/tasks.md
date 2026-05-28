# Implementation Plan

## Plik źródłowy: `projekt p2r/P2R Skrypt Rainbow V2.9.txt`

> **Środowisko**: Tampermonkey userscript, vanilla JS/ES5, brak test runnera.
> Weryfikacja bugów i preservation odbywa się przez manualne testy w konsoli przeglądarki
> na NIEZMIENIONYM kodzie (przed fixem) i po fixie.
> Kolejność tasków: priorytet z design doc (critical → medium → low), zależności między fixami.

---

- [x] 1. Write bug condition exploration test
  - **Property 1: Bug Condition** — Weryfikacja 10 bugów na niezmienionym kodzie
  - **CRITICAL**: Ten test MUSI FAILOWAĆ na niezmienionym kodzie — failure potwierdza istnienie bugów
  - **DO NOT** próbuj naprawiać test ani kod gdy failuje
  - **NOTE**: Ten test koduje oczekiwane zachowanie — zwaliduje fix gdy przejdzie po implementacji
  - **GOAL**: Potwierdzić counterexamples demonstrujące każdy bug
  - **Metoda**: Skrypt diagnostyczny w konsoli przeglądarki (IIFE) testujący każdy bug condition
  - Testy do wykonania na NIEZMIENIONYM kodzie:
  - **Bug 1.1**: Ustaw `balExcludedLogins={'testuser':true}`, dodaj 'testuser' do `workerHistory` → uruchom `runBalancerAlgorithm()` → sprawdź czy 'testuser' jest w `allWorkers` (EXPECTED: TAK — bug istnieje)
  - **Bug 1.3**: Ustaw `CONFIG.FLOOR_ORDER=[1]` → uruchom algorytm → sprawdź czy `totalReb` jest `NaN` (EXPECTED: TAK — crash)
  - **Bug 1.5**: Ustaw `balExcludedLogins={'x':true}` → wywołaj `openBalancer()` → sprawdź `Object.keys(balExcludedLogins).length` (EXPECTED: >0 — nie zresetowane)
  - **Bug 1.6**: Ustaw `balTrainingLogins={'x':true}`, puste excluded/extra → sprawdź warunek rerun (EXPECTED: `applyChanges=false`)
  - **Bug 1.7**: Dodaj klasy `.bal-worker-excluded` do kart → symuluj "bez zmian" → sprawdź czy klasy istnieją (EXPECTED: TAK — UI nie odświeżone)
  - **Bug 1.9**: Pracownik A: `avgRebinUPH=200, currentRole='rebin'` → `rebinScore=200`. Pracownik B: `avgRebinUPH=160, currentRole='pack'` → `rebinScore=210` (EXPECTED: B>A — zniekształcenie)
  - **Bug 1.4**: Załaduj dane RODEO → sprawdź `getRodeoFloorSummary(floor).required.walls` (EXPECTED: 0 — wymaga eksploracji root cause)
  - **Bug 1.8**: Pracownicy na różnych piętrach z podobnym UPH → policz cross-floor moves (EXPECTED: dużo — brak affinity)
  - **Bug 1.10**: `balKeepCurrentWalls=true`, 8 ścian, 12 pracowników → sprawdź brak `staffingWarning` (EXPECTED: brak — nie zaimplementowane)
  - **Bug 1.2**: `balForceRotateRebin=true`, pracownik z `currentRole='rebin'` → sprawdź czy zostaje rebinerem (EXPECTED: TAK — brak historii)
  - **EXPECTED OUTCOME**: Wszystkie testy FAILUJĄ (potwierdzają istnienie bugów)
  - Udokumentuj counterexamples dla każdego buga
  - Oznacz task jako complete gdy testy napisane, uruchomione i failure udokumentowany
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 1.10_

- [x] 2. Write preservation property tests (BEFORE implementing fix)
  - **Property 2: Preservation** — Weryfikacja zachowania nie-bugowych ścieżek na niezmienionym kodzie
  - **IMPORTANT**: Obserwuj zachowanie na NIEZMIENIONYM kodzie, zapisz wyniki jako baseline
  - **Metoda**: Skrypt diagnostyczny w konsoli testujący preservation requirements
  - Obserwacje do wykonania na NIEZMIENIONYM kodzie:
  - **Pres 3.1**: Pracownik NIE w `balExcludedLogins`, NIE w `workerHistory` → zbierany normalnie z `parsedWorkers` → zapisz wynik `allWorkers.length`
  - **Pres 3.2**: `balForceRotateRebin=false` → uruchom algorytm → zapisz przydziały ról (powinny być identyczne po fixie)
  - **Pres 3.3**: `CONFIG.FLOOR_ORDER=[2,3,4]` → oblicz `totalReb` → zapisz wartość numeryczną (musi być identyczna po fixie dynamicznej iteracji)
  - **Pres 3.4**: Brak danych RODEO dla piętra → `getRodeoFloorSummary()` zwraca `required.walls: 0` → zapisz
  - **Pres 3.5**: `openBalancer()` bez poprzedniej sesji → zapisz wartości domyślne wszystkich zmiennych
  - **Pres 3.6**: Rerun z wykluczonymi i dodanymi → `applyChanges=true` → zapisz
  - **Pres 3.7**: Przycisk "ze zmianami" → identyczne zachowanie → zapisz
  - **Pres 3.8**: Dwóch pracowników z identycznym TPH na tym samym piętrze → zapisz kolejność sortowania
  - **Pres 3.9**: Bonus za zmianę roli nadal przyznawany → zapisz że bonus istnieje (wartość się zmieni)
  - **Pres 3.10**: `balKeepCurrentWalls=false` → brak ostrzeżeń → zapisz
  - **EXPECTED OUTCOME**: Wszystkie testy PASS (potwierdzają baseline do zachowania)
  - Oznacz task jako complete gdy testy napisane, uruchomione i passing na niezmienionym kodzie
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 3.9, 3.10_

- [x] 3. Fix grupa A — Proste fixy krytyczne i średnie (Bug 1.1, 1.3, 1.5, 1.6, 1.7)

  - [x] 3.1 Fix 1.1 — Filtrowanie wykluczonych z workerHistory
    - W `runBalancerAlgorithm()`, Phase 0, pętla `workerHistory` (linie ~2918-2925)
    - Po `if(seen[whbLogin])continue;` dodaj: `if(balExcludedLogins[whbLogin])continue;`
    - Jedna linia kodu — filtruje wykluczonych pracowników z historii cache
    - _Bug_Condition: isBugCondition(input) where input.hasExcludedWorkersInHistory_
    - _Expected_Behavior: allWorkers NIE zawiera loginów z balExcludedLogins (Property 1, design 2.1)_
    - _Preservation: Pracownicy NIE wykluczeni zbierani normalnie (3.1)_
    - _Requirements: 2.1_

  - [x] 3.2 Fix 1.3 — Dynamiczna iteracja FLOOR_ORDER dla totalReb
    - W `runBalancerAlgorithm()`, Phase 3B (linia ~3260) i Phase 5 (linia ~3530)
    - Zamień `var totalReb=floorRebUPH[2]+floorRebUPH[3]+floorRebUPH[4]` na dynamiczną pętlę po `CONFIG.FLOOR_ORDER` z `||0` jako fallback
    - Dwa miejsca do zmiany — identyczna zamiana w obu
    - _Bug_Condition: isBugCondition(input) where CONFIG.FLOOR_ORDER NOT IN [[2,3,4]]_
    - _Expected_Behavior: totalReb jest liczbą (nie NaN) dla dowolnego FLOOR_ORDER (Property 5, design 2.3)_
    - _Preservation: Dla FLOOR_ORDER=[2,3,4] wynik numerycznie identyczny (3.3)_
    - _Requirements: 2.3_

  - [x] 3.3 Fix 1.5 — Reset balExcludedLogins w openBalancer() + usunięcie duplikatu
    - W `openBalancer()` (linie ~3624-3635)
    - Dodaj `balExcludedLogins={};` po `balPrePhase=true;`
    - Usuń zduplikowaną linię `balExtraLogins=[];` (linia ~3631)
    - Wynikowa kolejność: `balPrePhase=true; balExcludedLogins={}; balExtraLogins=[]; balKeepCurrentWalls=false; balTrainingLogins={}; balSelectedQuarter=0; balForceRotateRebin=true;`
    - _Bug_Condition: isBugCondition(input) where input.hasPreviousSessionExclusions_
    - _Expected_Behavior: balExcludedLogins={} po openBalancer() (Property 9, design 2.5)_
    - _Preservation: Bez poprzedniej sesji — identyczne wartości domyślne (3.5)_
    - _Requirements: 2.5_

  - [x] 3.4 Fix 1.6 — Rerun uwzględnia balTrainingLogins
    - W handlerze `bal-rerun-btn` (linia ~5937)
    - Zmień warunek z `Object.keys(balExcludedLogins).length>0||balExtraLogins.length>0`
    - Na: `Object.keys(balExcludedLogins).length>0||balExtraLogins.length>0||Object.keys(balTrainingLogins).length>0`
    - Jedna zmiana w jednej linii
    - _Bug_Condition: isBugCondition(input) where input.hasOnlyTrainingLogins AND rerunClicked_
    - _Expected_Behavior: applyChanges=true gdy balTrainingLogins niepuste (Property 11, design 2.6)_
    - _Preservation: Rerun z wykluczonymi/dodanymi nadal applyChanges=true (3.6)_
    - _Requirements: 2.6_

  - [x] 3.5 Fix 1.7 — Odświeżenie UI kart po "Uruchom bez zmian"
    - W handlerze `bal-run-no-changes` (linie ~4006-4011)
    - Po resecie danych (`balExcludedLogins={}; balTrainingLogins={}; balExtraLogins=[];`)
    - Dodaj usunięcie klas CSS i ikon z kart pracowników:
    - `document.querySelectorAll('.bal-worker-excluded').forEach(el => el.classList.remove('bal-worker-excluded'));`
    - `document.querySelectorAll('.bal-worker-training').forEach(el => el.classList.remove('bal-worker-training'));`
    - `document.querySelectorAll('.bal-exclude-icon,.bal-training-icon').forEach(el => el.remove());`
    - ⚠️ UWAGA: Użyj pętli `for` zamiast `forEach` (ES5 compatibility — NodeList nie ma forEach w starszych przeglądarkach)
    - _Bug_Condition: isBugCondition(input) where input.runNoChangesClicked AND hasUICards_
    - _Expected_Behavior: Brak klas .bal-worker-excluded/.bal-worker-training po kliknięciu (Property 13, design 2.7)_
    - _Preservation: Przycisk "ze zmianami" działa identycznie (3.7)_
    - _Requirements: 2.7_

  - [x] 3.6 Verify bug condition exploration tests now pass (grupa A)
    - **Property 1: Expected Behavior** — Weryfikacja fixów 1.1, 1.3, 1.5, 1.6, 1.7
    - **IMPORTANT**: Uruchom ponownie TEN SAM skrypt diagnostyczny z task 1 — NIE pisz nowego testu
    - Testy z task 1 kodują oczekiwane zachowanie — gdy przejdą, potwierdzają fix
    - Uruchom testy dla bugów 1.1, 1.3, 1.5, 1.6, 1.7 na ZMIENIONYM kodzie
    - **EXPECTED OUTCOME**: Testy PASS (potwierdzają naprawę bugów)
    - _Requirements: 2.1, 2.3, 2.5, 2.6, 2.7_

  - [x] 3.7 Verify preservation tests still pass (grupa A)
    - **Property 2: Preservation** — Weryfikacja preservation requirements 3.1, 3.3, 3.5, 3.6, 3.7
    - **IMPORTANT**: Uruchom ponownie TE SAME testy z task 2 — NIE pisz nowych testów
    - Porównaj wyniki z baseline zapisanym w task 2
    - **EXPECTED OUTCOME**: Testy PASS (brak regresji)
    - Potwierdź że: normalny worker collection, standardowy totalReb, fresh session init, rerun z exclusions — wszystko identyczne

- [x] 4. Fix grupa B — Moderate changes (Bug 1.9, 1.4, 1.8, 1.10)

  - [x] 4.1 Fix 1.9 — Procentowy SWAP_BONUS zamiast stałej wartości 50
    - W `runBalancerAlgorithm()`, Phase 0 enrichment (linie ~2932-2933)
    - Dodaj `CONFIG.SWAP_BONUS_PCT = 0.12;` do sekcji CONFIG (linia ~156)
    - Zmień `rebinScore`: z `allWorkers[w].avgRebinUPH+(currentRole==='pack'?CONFIG.SWAP_BONUS:0)`
    - Na: `allWorkers[w].avgRebinUPH+(allWorkers[w].currentRole==='pack'?Math.round(allWorkers[w].avgRebinUPH*CONFIG.SWAP_BONUS_PCT):0)`
    - Analogicznie `packScore`: `allWorkers[w].avgPackUPH+(allWorkers[w].currentRole==='rebin'?Math.round(allWorkers[w].avgPackUPH*CONFIG.SWAP_BONUS_PCT):0)`
    - Zachowaj `CONFIG.SWAP_BONUS=50` dla backward compat (nie usuwaj)
    - _Bug_Condition: isBugCondition(input) where input.swapBonusIsAbsolute_
    - _Expected_Behavior: Pracownik z avgRebinUPH=200 ma wyższy rebinScore niż pracownik z avgRebinUPH=160 (Property 17, design 2.9)_
    - _Preservation: Bonus nadal przyznawany przy zmianie roli — tylko wartość procentowa (3.9)_
    - _Requirements: 2.9_

  - [x] 4.2 Fix 1.4 — RODEO requiredWalls (eksploracja + fix)
    - ⚠️ Ten bug wymaga eksploracji — root cause nie jest w pełni potwierdzony
    - W `computeRodeoRequirements()` (linia ~2530) i `getRodeoFloorSummary()` (linia ~2793)
    - KROK 1: Sprawdź czy `computeRodeoRequirements()` jest wywoływane PRZED `runBalancerAlgorithm()`
    - KROK 2: Sprawdź czy `fd.requiredWalls` jest faktycznie ustawiane (kod sugeruje że TAK na liniach ~2793-2800)
    - KROK 3: Jeśli problem w kolejności wywołań — dodaj wywołanie `computeRodeoRequirements(parsedWorkers)` przed algorytmem
    - KROK 4: Jeśli problem w braku danych — dodaj fallback: `walls: fd.requiredWalls || Math.max(fd.requiredRebiners||0, Math.ceil((fd.requiredPackers||0)/2))`
    - KROK 5: Dodaj `||0` fallback w `getRodeoFloorSummary()` dla bezpieczeństwa
    - _Bug_Condition: isBugCondition(input) where input.hasRodeoData_
    - _Expected_Behavior: getRodeoFloorSummary(floor).required.walls > 0 gdy RODEO ma dane (Property 7, design 2.4)_
    - _Preservation: Gdy brak danych RODEO — required.walls=0 (3.4)_
    - _Requirements: 2.4_

  - [x] 4.3 Fix 1.8 — Floor affinity bonus przy przydziale rebinerów i packerów
    - W `runBalancerAlgorithm()`, Phase 3B (linie ~3210-3230) i Phase 4 STEP 1 (linie ~3325-3330)
    - Dodaj `CONFIG.FLOOR_AFFINITY_BONUS = 0.1;` do sekcji CONFIG
    - **Phase 3B (rebiners)**: Przy wyborze piętra z najniższym effective TPH, jeśli `rebiners[ri].currentFloor === floorNum` → zastosuj mnożnik `(1 - CONFIG.FLOOR_AFFINITY_BONUS)` do effectiveTPH tego piętra
    - **Phase 4 STEP 1 (packers)**: Przy przydziale packera do ściany, preferuj ścianę na `currentFloor` packera (jeśli dostępna i ma wolne sloty)
    - Fallback: jeśli brak wolnych ścian na piętrze pracownika → obecna logika (sekwencyjny przydział)
    - _Bug_Condition: isBugCondition(input) where input.workersOnDifferentFloors_
    - _Expected_Behavior: Mniej cross-floor moves, pracownik z tego samego piętra preferowany (Property 15, design 2.8)_
    - _Preservation: Identyczny TPH na tym samym piętrze — ta sama kolejność (3.8)_
    - _Requirements: 2.8_

  - [x] 4.4 Fix 1.10 — Ostrzeżenie o niedoborze kadrowym
    - W `runBalancerAlgorithm()`, po Phase 2 (po obliczeniu `openWalls` i `allWorkers`)
    - Dodaj walidację: `if(balKeepCurrentWalls){ var minReq=openWalls.length*2; var avail=allWorkers.filter(function(w){return !w.isTraining;}).length; if(avail<minReq) staffingWarning={deficit:minReq-avail, available:avail, required:minReq, walls:openWalls.length}; }`
    - Dodaj `staffingWarning` do obiektu `return` na końcu algorytmu
    - W `renderBalancerResult()`: jeśli `result.staffingWarning` — wyświetl banner ostrzegawczy z informacją o deficycie
    - _Bug_Condition: isBugCondition(input) where input.keepCurrentWalls AND workersLessThanMinimum_
    - _Expected_Behavior: result.staffingWarning istnieje z poprawnym deficit count (Property 19, design 2.10)_
    - _Preservation: Gdy balKeepCurrentWalls=false — brak ostrzeżeń (3.10)_
    - _Requirements: 2.10_

  - [x] 4.5 Verify bug condition exploration tests now pass (grupa B)
    - **Property 1: Expected Behavior** — Weryfikacja fixów 1.9, 1.4, 1.8, 1.10
    - **IMPORTANT**: Uruchom ponownie TEN SAM skrypt diagnostyczny z task 1 — NIE pisz nowego testu
    - Uruchom testy dla bugów 1.9, 1.4, 1.8, 1.10 na ZMIENIONYM kodzie
    - **EXPECTED OUTCOME**: Testy PASS (potwierdzają naprawę bugów)
    - _Requirements: 2.4, 2.8, 2.9, 2.10_

  - [x] 4.6 Verify preservation tests still pass (grupa B)
    - **Property 2: Preservation** — Weryfikacja preservation requirements 3.4, 3.8, 3.9, 3.10
    - **IMPORTANT**: Uruchom ponownie TE SAME testy z task 2 — NIE pisz nowych testów
    - Porównaj wyniki z baseline zapisanym w task 2
    - **EXPECTED OUTCOME**: Testy PASS (brak regresji)

- [x] 5. Fix grupa C — Złożona zmiana (Bug 1.2 — Quarter rotation persistence)

  - [x] 5.1 Fix 1.2 — Rotacja oparta na historii przydziałów via GM_setValue/GM_getValue
    - Najbardziej złożony fix — wymaga nowego mechanizmu persystencji
    - **KROK 1**: Na końcu `runBalancerAlgorithmWithOptions()`, po `var result=runBalancerAlgorithm()`:
    - Zbierz mapę `{login: assignedRole}` z wyniku algorytmu
    - Zapisz: `GM_setValue('balLastAssignments', JSON.stringify({quarter: balSelectedQuarter, assignments: map}))`
    - **KROK 2**: Na początku `runBalancerAlgorithm()`, przed Phase 0:
    - Odczytaj: `var lastAssignments = JSON.parse(GM_getValue('balLastAssignments','{}'))`
    - **KROK 3**: W Phase 3A (linia ~3097), zmień warunek rotacji:
    - Zamiast: `var isCurrentRebiner=aw3.currentRole==='rebin'`
    - Na: `var wasRebinerLastRun=(lastAssignments.assignments&&lastAssignments.assignments[aw3.login]==='rebin'); var isCurrentRebiner=wasRebinerLastRun||aw3.currentRole==='rebin';`
    - ⚠️ UWAGA: `GM_setValue`/`GM_getValue` muszą być zadeklarowane w `@grant` w nagłówku userscriptu — sprawdź czy już są
    - _Bug_Condition: isBugCondition(input) where input.forceRotateRebin AND noAssignmentHistory_
    - _Expected_Behavior: Rotacja bazuje na historii przydziałów, nie na currentRole z API (Property 3, design 2.2)_
    - _Preservation: Gdy balForceRotateRebin=false — przydziały ról identyczne (3.2)_
    - _Requirements: 2.2_

  - [x] 5.2 Verify bug condition exploration test now passes (Bug 1.2)
    - **Property 1: Expected Behavior** — Weryfikacja fix 1.2 (quarter rotation)
    - **IMPORTANT**: Uruchom ponownie TEN SAM test z task 1 dla buga 1.2
    - **EXPECTED OUTCOME**: Test PASS (rotacja działa na podstawie historii)
    - _Requirements: 2.2_

  - [x] 5.3 Verify preservation tests still pass (Bug 1.2)
    - **Property 2: Preservation** — Weryfikacja preservation requirement 3.2
    - **IMPORTANT**: Uruchom ponownie TEN SAM test z task 2 dla preservation 3.2
    - **EXPECTED OUTCOME**: Test PASS (brak rotacji gdy wyłączona)

- [x] 6. Checkpoint — Ensure all tests pass
  - Uruchom pełny skrypt diagnostyczny z task 1 — wszystkie 10 bugów powinny być naprawione
  - Uruchom pełny skrypt preservation z task 2 — wszystkie 10 preservation requirements spełnione
  - Sprawdź czy nie ma nowych błędów składniowych w pliku (szukaj niezamkniętych nawiasów, brakujących średników)
  - Przetestuj pełny przepływ: otwórz panel → wyklucz pracownika → uruchom → sprawdź wynik
  - Przetestuj przepływ AFE: `CONFIG.FLOOR_ORDER=[1]` → uruchom → brak crash
  - Przetestuj przepływ rotacji: uruchom → zapisz → uruchom ponownie z `balForceRotateRebin=true`
  - Zapytaj użytkownika jeśli pojawią się pytania lub wątpliwości
