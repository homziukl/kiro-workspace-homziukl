# P2R Balancer Bugfix Design

## Overview

Skrypt P2R Rainbow Balancer V2.9 zawiera 10 błędów w module balansowania pracowników (`runBalancerAlgorithm()` i powiązanych funkcjach). Błędy obejmują: brak filtrowania wykluczonych pracowników z historii, rotację opartą na bieżącym stanie zamiast historii przydziałów, crash w trybie AFE przez hardkodowane indeksy pięter, brak obliczania wymaganych ścian RODEO, niekompletny reset stanu UI, ignorowanie osób w treningu przy rerun, brak odświeżania kart UI, brak preferencji piętra przy przydziale, zniekształcony bonus SWAP oraz brak ostrzeżenia o niedoborze kadrowym.

Strategia naprawy: minimalne, chirurgiczne zmiany w istniejących funkcjach — bez refaktoryzacji architektury. Każdy bug ma izolowaną poprawkę, co minimalizuje ryzyko regresji.

## Glossary

- **Bug_Condition (C)**: Warunek wejściowy powodujący błędne zachowanie algorytmu balansowania
- **Property (P)**: Oczekiwane poprawne zachowanie po naprawie
- **Preservation**: Istniejące zachowania, które muszą pozostać niezmienione po naprawie
- **`runBalancerAlgorithm()`**: Główna funkcja algorytmu (~660 linii, linie 2891-3550) — 3-fazowy algorytm przydziału pracowników do ścian
- **`runBalancerAlgorithmWithOptions(applyChanges)`**: Wrapper (linie 3552-3621) — stosuje wykluczenia/dodania przed uruchomieniem algorytmu
- **`openBalancer()`**: Inicjalizacja panelu UI (linie 3624-3648) — resetuje stan sesji
- **`renderBalPreAnalysis()`**: Pre-analiza UI (linie 3650-4077) — renderuje karty pracowników i przyciski akcji
- **`computeRodeoRequirements(parsed)`**: Obliczanie wymagań RODEO (linia ~2530) — przetwarza dane o deadlinach
- **`getRodeoFloorSummary(floorNum)`**: Helper zwracający podsumowanie piętra (linia 2793)
- **`workerHistory`**: Cache pracowników z 20-minutowym TTL — przechowuje pracowników nieobecnych w API (łazienka/przerwa)
- **`balExcludedLogins`**: Obiekt `{login: true}` — pracownicy wykluczeni przez użytkownika
- **`balTrainingLogins`**: Obiekt `{login: true}` — pracownicy oznaczeni jako w treningu
- **`CONFIG.FLOOR_ORDER`**: Dynamiczna tablica pięter — `[2,3,4]` dla P2R, `[1]` dla AFE
- **`CONFIG.SWAP_BONUS`**: Stała wartość 50 dodawana do UPH przy zmianie roli

## Bug Details

### Bug Condition

System zawiera 10 powiązanych błędów w module balansowania. Każdy bug manifestuje się w innym kontekście, ale wszystkie dotyczą tego samego przepływu: zbieranie pracowników → klasyfikacja → przydzielanie do ścian → prezentacja wyników.

**Formal Specification:**
```
FUNCTION isBugCondition(input)
  INPUT: input of type BalancerInput (workers, config, UI state)
  OUTPUT: boolean
  
  RETURN (input.hasExcludedWorkersInHistory)           // Bug 1.1
         OR (input.forceRotateRebin AND noAssignmentHistory) // Bug 1.2
         OR (input.floorOrder NOT IN [[2,3,4]])        // Bug 1.3
         OR (input.hasRodeoData)                        // Bug 1.4
         OR (input.hasPreviousSessionExclusions)        // Bug 1.5
         OR (input.hasOnlyTrainingLogins AND rerunClicked) // Bug 1.6
         OR (input.runNoChangesClicked AND hasUICards)  // Bug 1.7
         OR (input.workersOnDifferentFloors)            // Bug 1.8
         OR (input.swapBonusIsAbsolute)                 // Bug 1.9
         OR (input.keepCurrentWalls AND workersLessThanMinimum) // Bug 1.10
END FUNCTION
```

### Examples

- **Bug 1.1**: Pracownik `jsmith` jest na liście `balExcludedLogins`, poszedł do łazienki 5 min temu → `workerHistory` go zawiera → algorytm włącza go z powrotem do puli → zostaje przydzielony do ściany mimo wykluczenia
- **Bug 1.2**: `balForceRotateRebin=true`, pracownik `akowal` był rebinerem w Q1 → w Q2 `currentRole` nadal = `'rebin'` (bo nikt go nie przeniósł) → algorytm ponownie widzi go jako rebinera → brak rotacji
- **Bug 1.3**: Tryb AFE, `CONFIG.FLOOR_ORDER=[1]` → `floorRebUPH[2]+floorRebUPH[3]+floorRebUPH[4]` = `undefined+undefined+undefined` = `NaN` → `avgTPH=NaN` → `deviation=NaN` → crash lub niepoprawne wyniki
- **Bug 1.4**: RODEO dostarcza dane: piętro 3 potrzebuje 4 rebinerów i 6 packerów → `computeRodeoRequirements()` oblicza `requiredRebiners` i `requiredPackers` ale nigdy nie ustawia `requiredWalls` → `getRodeoFloorSummary()` zwraca `walls: 0`
- **Bug 1.5**: Użytkownik wyklucza 3 osoby, zamyka panel, otwiera ponownie → `openBalancer()` nie resetuje `balExcludedLogins` → stare wykluczenia aktywne w nowej sesji
- **Bug 1.6**: Użytkownik oznacza 2 osoby jako w treningu (bez wykluczeń/dodań) → klika "Uruchom ponownie" → warunek `Object.keys(balExcludedLogins).length>0||balExtraLogins.length>0` = `false` → `applyChanges=false` → trening ignorowany
- **Bug 1.7**: Użytkownik wyklucza osobę (karta ma ❌), klika "Uruchom bez zmian" → dane resetowane (`balExcludedLogins={}`) → ale karta UI nadal pokazuje ❌
- **Bug 1.8**: Pracownik `mnowak` jest na piętrze 3 z `avgPackUPH=180`, pracownik `pziel` jest na piętrze 2 z `avgPackUPH=185` → algorytm przydziela `pziel` do ściany na piętrze 3 (wyższy UPH) → niepotrzebny ruch między piętrami
- **Bug 1.9**: Pracownik A: `avgRebinUPH=200`, `currentRole='rebin'` → `rebinScore=200`. Pracownik B: `avgRebinUPH=160`, `currentRole='pack'` → `rebinScore=160+50=210` → B wygrywa mimo niższego UPH
- **Bug 1.10**: `balKeepCurrentWalls=true`, 8 ścian otwartych, 12 pracowników → minimum = 8×2 = 16 → brakuje 4 osób → algorytm przydziela 0 packerów do wielu ścian bez ostrzeżenia

## Expected Behavior

### Preservation Requirements

**Unchanged Behaviors:**
- Pracownicy NIE wykluczeni i NIE w historii zbierani normalnie z `parsedWorkers` (3.1)
- Gdy `balForceRotateRebin=false` — przydzielanie ról wyłącznie na podstawie TPH/UPH (3.2)
- W trybie standardowym (piętra 2/3/4) — `totalReb` obliczany poprawnie (3.3)
- Gdy RODEO nie dostarcza danych — domyślne wartości `required.walls: 0` (3.4)
- Otwarcie panelu bez poprzedniej sesji — inicjalizacja na wartości domyślne (3.5)
- Rerun z wykluczonymi i dodanymi — `applyChanges=true` i poprawne stosowanie (3.6)
- Przycisk "Uruchom ze zmianami" — identyczne działanie (3.7)
- Identyczny TPH na tym samym piętrze — sortowanie wg dotychczasowej logiki (3.8)
- Bonus za zmianę roli nadal przyznawany — jedynie wartość zmienia się na procentową (3.9)
- Gdy `balKeepCurrentWalls=false` — automatyczne obliczanie bez ostrzeżeń (3.10)

**Scope:**
Wszystkie inputy, które NIE spełniają żadnego z 10 warunków bugów, powinny być całkowicie niezmienione przez poprawki. Dotyczy to:
- Standardowego przepływu P2R (piętra 2/3/4) bez wykluczeń
- Normalnego przydziału bez rotacji
- UI bez poprzednich sesji z modyfikacjami

## Hypothesized Root Cause

Na podstawie analizy kodu źródłowego:

1. **Bug 1.1 — Brak filtrowania historii**: W Phase 0 (linie 2918-2925) pętla `workerHistory` sprawdza tylko `seen[login]` i TTL, ale nie sprawdza `balExcludedLogins`. Filtrowanie wykluczeń odbywa się w `runBalancerAlgorithmWithOptions()` na poziomie `parsedWorkers`, ale `workerHistory` jest czytany bezpośrednio w `runBalancerAlgorithm()` — po zastosowaniu wykluczeń na `parsedWorkers`.

2. **Bug 1.2 — Rotacja oparta na bieżącym stanie**: Linia ~3097 sprawdza `aw3.currentRole==='rebin'` — ta wartość pochodzi z bieżącego stanu API (Phase 0), nie z historii przydziałów. Brak mechanizmu `GM_setValue`/`GM_getValue` do przechowywania poprzednich przydziałów.

3. **Bug 1.3 — Hardkodowane indeksy pięter**: Linie ~3260 i ~3530 zawierają `floorRebUPH[2]+floorRebUPH[3]+floorRebUPH[4]` zamiast dynamicznej iteracji po `CONFIG.FLOOR_ORDER`. W trybie AFE (`FLOOR_ORDER=[1]`) te indeksy nie istnieją → `undefined`.

4. **Bug 1.4 — Brak `requiredWalls`**: `computeRodeoRequirements()` oblicza `fd.requiredRebiners` i `fd.requiredPackers`, ale linia `fd.requiredWalls=Math.max(...)` jest obecna w kodzie (linia ~2793). Jednak `getRodeoFloorSummary()` zwraca `required.walls: fd.requiredWalls` — jeśli `fd` nie istnieje, zwraca domyślne `walls: 0`. Problem może leżeć w tym, że `computeRodeoRequirements()` nie jest wywoływane lub `rodeoData[floorNum]` jest puste.

   ⚠️ **Aktualizacja po analizie kodu**: Kod na liniach ~2793-2800 ZAWIERA `fd.requiredWalls=Math.max(reqRebiners,Math.ceil(reqPackers/2))`. Jednak `getRodeoFloorSummary()` poprawnie zwraca `required.walls: fd.requiredWalls`. Root cause wymaga dalszej eksploracji — możliwe że `computeRodeoRequirements()` nie jest wywoływane przed uruchomieniem balancera, lub dane RODEO nie są jeszcze załadowane.

5. **Bug 1.5 — Brak resetu `balExcludedLogins`**: `openBalancer()` (linia 3624-3635) resetuje `balExtraLogins`, `balKeepCurrentWalls`, `balTrainingLogins`, `balSelectedQuarter`, `balForceRotateRebin` — ale NIE resetuje `balExcludedLogins`. Dodatkowo `balExtraLogins=[]` pojawia się dwukrotnie (linie 3628 i 3631).

6. **Bug 1.6 — Brak sprawdzenia `balTrainingLogins`**: Linia ~5937: `runBalancerWithOptions(Object.keys(balExcludedLogins).length>0||balExtraLogins.length>0)` — warunek nie uwzględnia `Object.keys(balTrainingLogins).length>0`.

7. **Bug 1.7 — Brak odświeżenia UI**: Linie ~4006-4011: handler `bal-run-no-changes` resetuje dane (`balExcludedLogins={}`, `balTrainingLogins={}`, `balExtraLogins=[]`) ale nie odświeża kart pracowników w DOM — ikony ❌/🎓 pozostają.

8. **Bug 1.8 — Brak floor affinity**: Phase 3B (linie ~3210-3230) przydziela rebinerów do piętra z najniższym effective TPH, ale nie uwzględnia `currentFloor` pracownika. Phase 4 STEP 1 (linie ~3325-3330) przydziela packerów sekwencyjnie po `avgPackUPH` bez preferencji piętra.

9. **Bug 1.9 — Stały SWAP_BONUS**: `CONFIG.SWAP_BONUS=50` (linia 156) dodawany bezwarunkowo do UPH (linie 2932-2933). Przy niskim UPH (np. 160) bonus 50 stanowi 31% — drastycznie zniekształca ranking.

10. **Bug 1.10 — Brak ostrzeżenia o niedoborze**: Gdy `balKeepCurrentWalls=true`, algorytm nie sprawdza czy `allWorkers.length >= openWalls.length * 2`. Brak walidacji przed przydziałem.

## Correctness Properties

Property 1: Bug Condition — Excluded Workers Filtered From All Sources

_For any_ input where a worker's login exists in `balExcludedLogins` AND that worker appears in `workerHistory`, the fixed `runBalancerAlgorithm()` SHALL exclude that worker from `allWorkers` array, ensuring they are never assigned to any wall.

**Validates: Requirements 2.1**

Property 2: Preservation — Non-Excluded Workers Collected Normally

_For any_ input where a worker is NOT in `balExcludedLogins` and NOT in `workerHistory`, the fixed code SHALL produce the same `allWorkers` collection as the original code, preserving normal worker collection from `parsedWorkers`.

**Validates: Requirements 3.1**

Property 3: Bug Condition — Quarter Rotation Uses Assignment History

_For any_ input where `balForceRotateRebin=true`, the fixed algorithm SHALL determine rotation eligibility based on stored assignment history (via `GM_setValue`/`GM_getValue`), not on `currentRole` from the API.

**Validates: Requirements 2.2**

Property 4: Preservation — No Rotation When Disabled

_For any_ input where `balForceRotateRebin=false`, the fixed code SHALL produce the same role assignments as the original code, preserving TPH/UPH-only assignment logic.

**Validates: Requirements 3.2**

Property 5: Bug Condition — Dynamic Floor Iteration for totalReb

_For any_ `CONFIG.FLOOR_ORDER` (including `[1]` for AFE), the fixed algorithm SHALL compute `totalReb` by iterating over `CONFIG.FLOOR_ORDER` dynamically, never producing `NaN`.

**Validates: Requirements 2.3**

Property 6: Preservation — Standard Floor Order Unchanged

_For any_ input with `CONFIG.FLOOR_ORDER=[2,3,4]`, the fixed `totalReb` calculation SHALL produce the same numeric result as the original hardcoded `floorRebUPH[2]+floorRebUPH[3]+floorRebUPH[4]`.

**Validates: Requirements 3.3**

Property 7: Bug Condition — RODEO requiredWalls Computed

_For any_ input where RODEO provides floor data with `requiredRebiners > 0` or `requiredPackers > 0`, the fixed `computeRodeoRequirements()` SHALL set `fd.requiredWalls` and `getRodeoFloorSummary()` SHALL return a non-zero `required.walls` value.

**Validates: Requirements 2.4**

Property 8: Preservation — RODEO Default When No Data

_For any_ input where RODEO has no data for a floor, `getRodeoFloorSummary()` SHALL continue to return `required.walls: 0`.

**Validates: Requirements 3.4**

Property 9: Bug Condition — Session State Fully Reset on Open

_For any_ call to `openBalancer()`, the fixed function SHALL reset `balExcludedLogins={}` along with all other session variables, and the duplicate `balExtraLogins=[]` SHALL be removed.

**Validates: Requirements 2.5**

Property 10: Preservation — Fresh Session Initialization

_For any_ call to `openBalancer()` without a previous session, the fixed code SHALL initialize all variables to the same default values as the original code.

**Validates: Requirements 3.5**

Property 11: Bug Condition — Rerun Considers Training Logins

_For any_ click on `bal-rerun-btn` where `balTrainingLogins` is non-empty (but `balExcludedLogins` and `balExtraLogins` are empty), the fixed handler SHALL pass `applyChanges=true`.

**Validates: Requirements 2.6**

Property 12: Preservation — Rerun With Exclusions Unchanged

_For any_ click on `bal-rerun-btn` where `balExcludedLogins` or `balExtraLogins` are non-empty, the fixed handler SHALL continue to pass `applyChanges=true` identically to the original code.

**Validates: Requirements 3.6**

Property 13: Bug Condition — UI Cards Refreshed on Reset

_For any_ click on `bal-run-no-changes`, the fixed handler SHALL remove ❌/🎓 icons from all worker cards in the DOM after resetting data variables.

**Validates: Requirements 2.7**

Property 14: Preservation — Run With Changes Unchanged

_For any_ click on `bal-run-with-changes`, the fixed code SHALL produce identical behavior to the original code.

**Validates: Requirements 3.7**

Property 15: Bug Condition — Floor Affinity in Worker Assignment

_For any_ worker assignment in Phase 3B (rebiners) and Phase 4 STEP 1 (packers), when two workers have equal or similar TPH (within 10%), the fixed algorithm SHALL prefer the worker already on the target floor over a worker from a different floor.

**Validates: Requirements 2.8**

Property 16: Preservation — Same-Floor Same-TPH Ordering

_For any_ two workers with identical TPH on the same floor, the fixed code SHALL maintain the original sorting order (by `rebinScore`/`packScore`).

**Validates: Requirements 3.8**

Property 17: Bug Condition — Percentage-Based Swap Bonus

_For any_ worker changing roles, the fixed algorithm SHALL compute swap bonus as a percentage (10-15%) of the worker's average UPH instead of the fixed `CONFIG.SWAP_BONUS=50`.

**Validates: Requirements 2.9**

Property 18: Preservation — Swap Bonus Still Applied

_For any_ worker changing roles (rebin→pack or pack→rebin), the fixed code SHALL continue to apply a swap bonus — only the calculation method changes from absolute to percentage.

**Validates: Requirements 3.9**

Property 19: Bug Condition — Staffing Shortage Warning

_For any_ input where `balKeepCurrentWalls=true` AND `allWorkers.length < openWalls.length * 2`, the fixed algorithm SHALL include a warning in the result object with the deficit count.

**Validates: Requirements 2.10**

Property 20: Preservation — No Warning When Auto-Calculating Walls

_For any_ input where `balKeepCurrentWalls=false`, the fixed code SHALL not produce staffing shortage warnings, preserving automatic wall calculation behavior.

**Validates: Requirements 3.10**

## Fix Implementation

### Changes Required

Assuming our root cause analysis is correct:


**File**: `projekt p2r/P2R Skrypt Rainbow V2.9.txt`

---

#### Fix 1.1 — Filtrowanie wykluczonych z workerHistory

**Function**: `runBalancerAlgorithm()`, Phase 0 (linie ~2918-2925)

**Specific Changes**:
1. **Dodaj sprawdzenie `balExcludedLogins`** w pętli `workerHistory`:
   - Po `if(seen[whbLogin])continue;` i przed `if((nowBal-whb.lastSeen)>WORKER_HISTORY_TTL)continue;`
   - Dodaj: `if(balExcludedLogins[whbLogin])continue;`
2. **Alternatywnie**: Dodaj filtrowanie po zebraniu wszystkich pracowników (po pętli workerHistory), usuwając z `allWorkers` każdego kto jest w `balExcludedLogins`

**Rekomendacja**: Opcja 1 (filtrowanie w pętli) — prostsza, mniej kodu, nie wymaga drugiego przejścia.

---

#### Fix 1.2 — Rotacja oparta na historii przydziałów

**Function**: `runBalancerAlgorithm()`, Phase 3A (linie ~3093-3107) + nowy mechanizm persystencji

**Specific Changes**:
1. **Dodaj zapis historii przydziałów** po zakończeniu algorytmu:
   - W `runBalancerAlgorithmWithOptions()`, po `var result=runBalancerAlgorithm()`:
   - Zbierz mapę `{login: assignedRole}` z `result.workers` lub `result.walls`
   - Zapisz via `GM_setValue('balLastAssignments', JSON.stringify({quarter: currentQuarter, assignments: map}))`
2. **Dodaj odczyt historii** na początku `runBalancerAlgorithm()`:
   - `var lastAssignments = JSON.parse(GM_getValue('balLastAssignments','{}'))`
3. **Zmień warunek rotacji** w Phase 3A:
   - Zamiast `var isCurrentRebiner=aw3.currentRole==='rebin'`
   - Użyj: `var wasRebinerLastQuarter = lastAssignments.assignments && lastAssignments.assignments[aw3.login]==='rebin'`
   - `var isCurrentRebiner = wasRebinerLastQuarter || aw3.currentRole==='rebin'`

---

#### Fix 1.3 — Dynamiczna iteracja po FLOOR_ORDER dla totalReb

**Function**: `runBalancerAlgorithm()`, Phase 5 (linie ~3260 i ~3530)

**Specific Changes**:
1. **Zamień hardkodowane sumowanie** w dwóch miejscach:
   - Linia ~3260: `var totalReb=floorRebUPH[2]+floorRebUPH[3]+floorRebUPH[4];`
   - Linia ~3530: `var totalFloorReb=floorRebUPH[2]+floorRebUPH[3]+floorRebUPH[4];`
2. **Zamień na dynamiczną iterację**:
   ```
   var totalReb=0;
   for(var tri=0;tri<CONFIG.FLOOR_ORDER.length;tri++){
       totalReb+=(floorRebUPH[CONFIG.FLOOR_ORDER[tri]]||0);
   }
   ```
3. **Użyj `||0`** jako zabezpieczenie przed `undefined` → `NaN`

---

#### Fix 1.4 — RODEO requiredWalls

**Function**: `computeRodeoRequirements()` (linia ~2530) + `getRodeoFloorSummary()` (linia ~2793)

**Specific Changes**:
1. **Weryfikacja**: Sprawdzić czy `fd.requiredWalls` jest faktycznie ustawiane w `computeRodeoRequirements()` — kod na liniach ~2793-2800 sugeruje że TAK
2. **Jeśli problem leży w kolejności wywołań**: Upewnić się że `computeRodeoRequirements()` jest wywoływane PRZED `runBalancerAlgorithm()`
3. **Jeśli problem leży w braku danych**: Dodać fallback w `getRodeoFloorSummary()`:
   ```
   required:{reb:fd.requiredRebiners||0, pack:fd.requiredPackers||0, walls:fd.requiredWalls||0}
   ```
4. **Eksploracja wymagana**: Ten bug wymaga potwierdzenia root cause przez testy eksploracyjne

---

#### Fix 1.5 — Reset balExcludedLogins w openBalancer()

**Function**: `openBalancer()` (linie 3624-3635)

**Specific Changes**:
1. **Dodaj reset `balExcludedLogins`**: Po `balPrePhase=true;` dodaj `balExcludedLogins={};`
2. **Usuń zduplikowaną linię**: Usuń drugą `balExtraLogins=[];` (linia 3631)
3. Wynikowy kod:
   ```
   balPrePhase=true;
   balExcludedLogins={};
   balExtraLogins=[];
   balKeepCurrentWalls=false;
   balTrainingLogins={};
   balSelectedQuarter=0;
   balForceRotateRebin=true;
   ```

---

#### Fix 1.6 — Rerun uwzględnia balTrainingLogins

**Function**: Handler `bal-rerun-btn` (linia ~5937)

**Specific Changes**:
1. **Rozszerz warunek `applyChanges`**:
   - Obecny: `Object.keys(balExcludedLogins).length>0||balExtraLogins.length>0`
   - Nowy: `Object.keys(balExcludedLogins).length>0||balExtraLogins.length>0||Object.keys(balTrainingLogins).length>0`

---

#### Fix 1.7 — Odświeżenie UI kart po "Uruchom bez zmian"

**Function**: Handler `bal-run-no-changes` (linie ~4006-4011)

**Specific Changes**:
1. **Po resecie danych**, dodaj odświeżenie kart:
   ```
   // Remove exclusion/training icons from worker cards
   var excludedCards=document.querySelectorAll('.bal-worker-excluded');
   for(var ec=0;ec<excludedCards.length;ec++){
       excludedCards[ec].classList.remove('bal-worker-excluded');
   }
   var trainingCards=document.querySelectorAll('.bal-worker-training');
   for(var tc=0;tc<trainingCards.length;tc++){
       trainingCards[tc].classList.remove('bal-worker-training');
   }
   // Remove icon elements
   var icons=document.querySelectorAll('.bal-exclude-icon,.bal-training-icon');
   for(var ic=0;ic<icons.length;ic++){icons[ic].remove();}
   ```
2. **Alternatywnie**: Wywołać `renderBalPreAnalysis()` po resecie (prostsze, ale wolniejsze)

---

#### Fix 1.8 — Floor affinity bonus przy przydziale

**Function**: `runBalancerAlgorithm()`, Phase 3B (linie ~3210-3230) + Phase 4 STEP 1 (linie ~3325-3330)

**Specific Changes**:
1. **Phase 3B — Rebiners**: Przy wyborze piętra z najniższym effective TPH, dodaj floor affinity:
   - Jeśli pracownik jest już na danym piętrze (`rebiners[ri].currentFloor === bfn`), zastosuj mnożnik 0.9 do `effectiveTPH` (10% bonus)
   - To sprawia że piętro pracownika "wygląda" na mniej obciążone → preferowane
2. **Phase 4 STEP 1 — Packers**: Zmień sekwencyjny przydział na przydział z preferencją piętra:
   - Zamiast prostego `pIdx++`, dla każdego packera znajdź ścianę na jego piętrze z najwyższym `rebinUPH` (najsilniejsza ściana bez packera)
   - Fallback: jeśli brak wolnych ścian na piętrze pracownika, przydziel do dowolnej ściany (obecna logika)
3. **Parametr**: `CONFIG.FLOOR_AFFINITY_BONUS = 0.1` (10% redukcja effective TPH)

---

#### Fix 1.9 — Procentowy SWAP_BONUS

**Function**: `runBalancerAlgorithm()`, Phase 0 enrichment (linie 2932-2933)

**Specific Changes**:
1. **Zmień obliczanie `rebinScore` i `packScore`**:
   - Obecny: `rebinScore = avgRebinUPH + (currentRole==='pack' ? CONFIG.SWAP_BONUS : 0)`
   - Nowy: `rebinScore = avgRebinUPH + (currentRole==='pack' ? Math.round(avgRebinUPH * CONFIG.SWAP_BONUS_PCT) : 0)`
2. **Zmień CONFIG**:
   - Usuń lub zachowaj `SWAP_BONUS: 50` (backward compat)
   - Dodaj `SWAP_BONUS_PCT: 0.12` (12% — środek zakresu 10-15%)
3. **Analogicznie dla `packScore`**:
   - `packScore = avgPackUPH + (currentRole==='rebin' ? Math.round(avgPackUPH * CONFIG.SWAP_BONUS_PCT) : 0)`

---

#### Fix 1.10 — Ostrzeżenie o niedoborze kadrowym

**Function**: `runBalancerAlgorithm()`, po Phase 2 (po obliczeniu `openWalls`)

**Specific Changes**:
1. **Dodaj walidację** po ustaleniu `openWalls` i `allWorkers`:
   ```
   var staffingWarning=null;
   if(balKeepCurrentWalls){
       var minRequired=openWalls.length*2; // 1 rebiner + 1 packer minimum
       var available=allWorkers.filter(function(w){return !w.isTraining;}).length;
       if(available<minRequired){
           staffingWarning={
               deficit:minRequired-available,
               available:available,
               required:minRequired,
               walls:openWalls.length
           };
       }
   }
   ```
2. **Dodaj `staffingWarning` do obiektu `return`** na końcu algorytmu
3. **W UI (`renderBalancerResult`)**: Jeśli `result.staffingWarning`, wyświetl banner ostrzegawczy

---

## Testing Strategy

### Validation Approach

Strategia testowania opiera się na dwóch fazach: (1) eksploracja — potwierdzenie bugów na niezmienionym kodzie, (2) weryfikacja — sprawdzenie poprawek i zachowanie istniejącego zachowania.

Ze względu na specyfikę projektu (monolityczny userscript Tampermonkey, vanilla JS/ES5, brak systemu modułów, zależność od DOM i API GM_*), testy będą wymagały:
- Mockowania `GM_setValue`/`GM_getValue`
- Mockowania DOM (`document.getElementById`, `querySelectorAll`)
- Izolacji funkcji algorytmu od UI

### Exploratory Bug Condition Checking

**Goal**: Potwierdzić każdy bug na niezmienionym kodzie. Jeśli test nie wykaże buga — root cause wymaga rewizji.

**Test Cases**:
1. **Bug 1.1 — Excluded in History**: Utwórz `workerHistory` z loginem w `balExcludedLogins` → uruchom Phase 0 → sprawdź czy login jest w `allWorkers` (powinien BYĆ na niezmienionym kodzie)
2. **Bug 1.2 — Rotation Without History**: Ustaw `balForceRotateRebin=true`, pracownik z `currentRole='rebin'` → uruchom Phase 3A → sprawdź czy zostaje rebinerem (powinien na niezmienionym kodzie, bo `currentRole` się nie zmienia)
3. **Bug 1.3 — AFE Crash**: Ustaw `CONFIG.FLOOR_ORDER=[1]` → uruchom algorytm → sprawdź czy `totalReb` jest `NaN` (powinien BYĆ na niezmienionym kodzie)
4. **Bug 1.4 — RODEO requiredWalls**: Załaduj dane RODEO → sprawdź `getRodeoFloorSummary()` → `required.walls` powinien być 0 na niezmienionym kodzie (jeśli bug istnieje)
5. **Bug 1.5 — Session State**: Ustaw `balExcludedLogins={'test':true}` → wywołaj `openBalancer()` → sprawdź `balExcludedLogins` (powinien nadal mieć 'test' na niezmienionym kodzie)
6. **Bug 1.6 — Training Rerun**: Ustaw `balTrainingLogins={'test':true}`, puste excluded/extra → symuluj klik rerun → sprawdź `applyChanges` (powinien być `false` na niezmienionym kodzie)
7. **Bug 1.7 — UI Icons**: Dodaj klasy `.bal-worker-excluded` do kart → symuluj klik "bez zmian" → sprawdź czy klasy nadal istnieją (powinny na niezmienionym kodzie)
8. **Bug 1.8 — Cross-Floor Moves**: Utwórz pracowników na różnych piętrach z podobnym UPH → uruchom algorytm → policz ruchy między piętrami (powinno być dużo na niezmienionym kodzie)
9. **Bug 1.9 — SWAP_BONUS Distortion**: Pracownik A: `avgRebinUPH=200, currentRole='rebin'`, Pracownik B: `avgRebinUPH=160, currentRole='pack'` → sprawdź `rebinScore` (B powinien mieć wyższy na niezmienionym kodzie: 210 vs 200)
10. **Bug 1.10 — No Warning**: `balKeepCurrentWalls=true`, 8 ścian, 12 pracowników → uruchom algorytm → sprawdź brak `staffingWarning` w wyniku (powinien brakować na niezmienionym kodzie)

**Expected Counterexamples**:
- Testy 1, 2, 3, 5, 6, 9 powinny jednoznacznie potwierdzić bugi
- Test 4 wymaga eksploracji — root cause może być inny niż zakładany
- Testy 7, 8, 10 potwierdzają brak funkcjonalności (nie crash)


### Fix Checking

**Goal**: Dla każdego buga — po zastosowaniu poprawki, zweryfikować że bug jest naprawiony.

**Pseudocode:**
```
FOR ALL input WHERE isBugCondition(input) DO
  result := runBalancerAlgorithm_fixed(input)
  ASSERT expectedBehavior(result)
END FOR
```

**Konkretne asercje per bug:**
- 1.1: `allWorkers` NIE zawiera loginów z `balExcludedLogins`
- 1.2: Pracownik który był rebinerem w poprzednim kwartale → przydzielony do pack (rotacja działa)
- 1.3: `totalReb` jest liczbą (nie `NaN`) dla `CONFIG.FLOOR_ORDER=[1]`
- 1.4: `getRodeoFloorSummary(floor).required.walls > 0` gdy RODEO ma dane
- 1.5: `balExcludedLogins` jest pusty po `openBalancer()`
- 1.6: `applyChanges=true` gdy tylko `balTrainingLogins` niepuste
- 1.7: Brak klas `.bal-worker-excluded`/`.bal-worker-training` po kliknięciu "bez zmian"
- 1.8: Liczba ruchów między piętrami zmniejszona vs niezmienionym kodem
- 1.9: Pracownik z `avgRebinUPH=200` ma wyższy `rebinScore` niż pracownik z `avgRebinUPH=160` (niezależnie od bonusu)
- 1.10: `result.staffingWarning` istnieje gdy `available < required`

### Preservation Checking

**Goal**: Dla wszystkich inputów gdzie bug condition NIE zachodzi — zachowanie identyczne.

**Pseudocode:**
```
FOR ALL input WHERE NOT isBugCondition(input) DO
  ASSERT runBalancerAlgorithm_original(input) = runBalancerAlgorithm_fixed(input)
END FOR
```

**Testing Approach**: Property-based testing jest rekomendowane dla preservation checking ponieważ:
- Generuje wiele przypadków testowych automatycznie
- Łapie edge case'y których manualne testy mogą nie pokryć
- Daje silne gwarancje że zachowanie jest niezmienione dla nie-bugowych inputów

**Test Plan**: Obserwuj zachowanie na NIEZMIENIONYM kodzie dla standardowych inputów, następnie napisz testy property-based weryfikujące że to zachowanie się nie zmienia.

**Test Cases**:
1. **Worker Collection Preservation**: Dla pracowników NIE w `balExcludedLogins` i NIE w `workerHistory` — `allWorkers` identyczny
2. **No-Rotation Preservation**: Gdy `balForceRotateRebin=false` — przydziały ról identyczne
3. **Standard Floor Preservation**: Dla `CONFIG.FLOOR_ORDER=[2,3,4]` — `totalReb` identyczny numerycznie
4. **RODEO Default Preservation**: Gdy brak danych RODEO — `required.walls=0`
5. **Fresh Session Preservation**: `openBalancer()` bez poprzedniej sesji — identyczne wartości domyślne
6. **Rerun With Exclusions Preservation**: Rerun z wykluczonymi — `applyChanges=true` jak dotychczas
7. **Run With Changes Preservation**: Przycisk "ze zmianami" — identyczne zachowanie
8. **Same-Floor Ordering Preservation**: Pracownicy z identycznym TPH na tym samym piętrze — ta sama kolejność
9. **Swap Bonus Applied Preservation**: Bonus nadal przyznawany — tylko wartość się zmienia
10. **Auto-Walls Preservation**: Gdy `balKeepCurrentWalls=false` — brak ostrzeżeń, automatyczne obliczanie

### Unit Tests

- Test filtrowania `balExcludedLogins` w Phase 0 (z `parsedWorkers` i `workerHistory`)
- Test zapisu/odczytu historii przydziałów via `GM_setValue`/`GM_getValue`
- Test dynamicznego `totalReb` dla różnych `CONFIG.FLOOR_ORDER` (`[1]`, `[2,3,4]`, `[2,3]`)
- Test `computeRodeoRequirements()` — `requiredWalls` obliczane poprawnie
- Test `openBalancer()` — wszystkie zmienne zresetowane, brak duplikatów
- Test warunku `applyChanges` w rerun handler — uwzględnia training
- Test DOM cleanup po "Uruchom bez zmian"
- Test floor affinity bonus — pracownik z tego samego piętra preferowany
- Test procentowego SWAP_BONUS — nie zniekształca rankingu
- Test staffing warning — poprawny deficit count

### Property-Based Tests

- Generuj losowe konfiguracje pracowników i pięter → weryfikuj że `totalReb` nigdy nie jest `NaN`
- Generuj losowe `balExcludedLogins` → weryfikuj że żaden wykluczony login nie pojawia się w `allWorkers`
- Generuj losowe UPH i role → weryfikuj że `rebinScore` pracownika z wyższym `avgRebinUPH` jest zawsze >= `rebinScore` pracownika z niższym `avgRebinUPH` (po naprawie bonusu procentowego)
- Generuj losowe stany sesji → weryfikuj że `openBalancer()` zawsze resetuje do wartości domyślnych
- Generuj losowe konfiguracje ścian i pracowników → weryfikuj że floor affinity zmniejsza liczbę ruchów między piętrami

### Integration Tests

- Pełny przepływ: otwórz panel → wyklucz pracownika → uruchom algorytm → sprawdź że wykluczony nie jest przydzielony
- Pełny przepływ AFE: `CONFIG.FLOOR_ORDER=[1]` → uruchom algorytm → sprawdź poprawne wyniki (brak crash)
- Pełny przepływ rotacji: uruchom Q1 → zapisz historię → uruchom Q2 z `balForceRotateRebin=true` → sprawdź rotację
- Pełny przepływ UI: wyklucz → "bez zmian" → sprawdź brak ikon ❌ → uruchom → sprawdź poprawne wyniki
- Pełny przepływ niedoboru: `balKeepCurrentWalls=true` z za małą liczbą pracowników → sprawdź ostrzeżenie w UI
