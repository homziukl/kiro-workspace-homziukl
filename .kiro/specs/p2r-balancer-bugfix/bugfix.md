# Bugfix Requirements Document

## Introduction

Skrypt P2R Rainbow Balancer V2.9 (Tampermonkey userscript) zawiera 10 błędów w module balansowania pracowników. Błędy powodują: przydzielanie wykluczonych osób, brak rotacji kwartałowej pick↔pack, crash algorytmu w trybie AFE (piętro 1), ignorowanie danych RODEO o wymaganych ścianach, niepoprawny reset stanu UI, nadmierne ruchy między piętrami oraz zniekształcenie priorytetyzacji TPH przez zbyt wysoki bonus SWAP.

Plik źródłowy: `projekt p2r/P2R Skrypt Rainbow V2.9.txt` (~6140 linii, vanilla JS/ES5).

## Bug Analysis

### Current Behavior (Defect)

1.1 WHEN pracownik jest na liście `balExcludedLogins` ALE istnieje w `workerHistory` (np. poszedł do łazienki) THEN system włącza go z powrotem do puli algorytmu balansowania, ponieważ `workerHistory` nie jest filtrowany przez `balExcludedLogins` (linie ~2918-2925)

1.2 WHEN `balForceRotateRebin=true` i balancer uruchamiany jest w kolejnym kwartale THEN system sprawdza `currentRole` z bieżącego stanu API zamiast z historii przydziałów — jeśli nikt fizycznie nie przeniósł pracownika, `currentRole` się nie zmienia i ta sama osoba zostaje przydzielona do tego samego procesu ponownie (linie ~3093-3107)

1.3 WHEN balancer działa w trybie AFE (piętro 1, `CONFIG.FLOOR_ORDER=[1]`) THEN system oblicza `totalReb = floorRebUPH[2] + floorRebUPH[3] + floorRebUPH[4]` co daje `NaN` (undefined + undefined + undefined), powodując crash lub niepoprawne wyniki (linie ~3260 i ~3530)

1.4 WHEN RODEO dostarcza dane o wymaganej liczbie ścian dla piętra THEN system zwraca `requiredWalls: 0` ponieważ `fd.requiredWalls` nigdy nie jest obliczane w `computeRodeoRequirements()` — RODEO nie może wpłynąć na liczbę otwartych ścian (linia ~2793)

1.5 WHEN użytkownik otwiera panel balancera (`openBalancer()`) po poprzedniej sesji z wykluczonymi osobami THEN system nie resetuje `balExcludedLogins` — stare wykluczenia z poprzedniej sesji pozostają aktywne (linie ~3624-3635). Dodatkowo `balExtraLogins=[]` jest zduplikowane (linie 3629 i 3632)

1.6 WHEN użytkownik kliknie "Uruchom ponownie" (`bal-rerun-btn`) mając TYLKO osoby w treningu (bez wykluczonych/dodanych) THEN system przekazuje `applyChanges=false` ponieważ warunek nie sprawdza `balTrainingLogins` — osoby w treningu są ignorowane (linia ~5937)

1.7 WHEN użytkownik kliknie "Uruchom bez zmian" (`bal-run-no-changes`) THEN system resetuje `balExcludedLogins`, `balTrainingLogins`, `balExtraLogins` w danych, ale karty pracowników w UI nadal pokazują stare ikony ❌/🎓 (linie ~4006-4011)

1.8 WHEN algorytm przydziela rebinerów (Phase 3B) i packerów (Phase 4 STEP 1) THEN system wybiera pracowników wyłącznie po TPH/UPH, ignorując ich aktualne piętro — powoduje to nadmierne ruchy między piętrami

1.9 WHEN algorytm oblicza `rebinScore` i `packScore` THEN system dodaje stały `SWAP_BONUS=50` do UPH pracownika zmieniającego rolę — pracownik z `avgRebinUPH=160` + bonus 50 = 210 pokonuje rebinera z `avgRebinUPH=200`, zniekształcając priorytetyzację (linie ~2932-2933)

1.10 WHEN `balKeepCurrentWalls=true` i liczba pracowników < ściany × 2 THEN system przydziela 0 packerów do wielu ścian bez ostrzeżenia użytkownika o niedoborze kadrowym

### Expected Behavior (Correct)

2.1 WHEN pracownik jest na liście `balExcludedLogins` THEN system SHALL wykluczyć go z puli algorytmu niezależnie od źródła (zarówno `parsedWorkers` jak i `workerHistory`) — filtrowanie `balExcludedLogins` SHALL nastąpić po zebraniu wszystkich pracowników w Phase 0

2.2 WHEN `balForceRotateRebin=true` i balancer uruchamiany jest ponownie THEN system SHALL przechowywać historię przydziałów z poprzednich uruchomień (via `GM_setValue`) i używać jej do określenia czy pracownik był rebinerem w poprzednim kwartale — rotacja SHALL bazować na historii przydziałów, nie na bieżącym stanie API

2.3 WHEN balancer działa w dowolnym trybie (AFE piętro 1, lub piętra 2/3/4) THEN system SHALL obliczać `totalReb` dynamicznie iterując po `CONFIG.FLOOR_ORDER` zamiast hardkodowanych indeksów `[2,3,4]`

2.4 WHEN `computeRodeoRequirements()` przetwarza dane RODEO dla piętra THEN system SHALL obliczać `fd.requiredWalls` na podstawie wymaganych rebinerów i packerów (np. `Math.max(reqRebiners, Math.ceil(reqPackers/2))`) i zwracać tę wartość w `getRodeoFloorSummary()`

2.5 WHEN użytkownik otwiera panel balancera (`openBalancer()`) THEN system SHALL resetować `balExcludedLogins={}` wraz z innymi zmiennymi stanu sesji. Zduplikowana linia `balExtraLogins=[]` SHALL zostać usunięta

2.6 WHEN użytkownik kliknie "Uruchom ponownie" (`bal-rerun-btn`) THEN system SHALL przekazywać `applyChanges=true` gdy KTÓRYKOLWIEK z warunków jest spełniony: `balExcludedLogins` niepuste LUB `balExtraLogins` niepuste LUB `balTrainingLogins` niepuste

2.7 WHEN użytkownik kliknie "Uruchom bez zmian" (`bal-run-no-changes`) THEN system SHALL resetować zarówno dane (`balExcludedLogins`, `balTrainingLogins`, `balExtraLogins`) JAK I odświeżyć UI kart pracowników, usuwając ikony ❌/🎓

2.8 WHEN algorytm przydziela rebinerów i packerów THEN system SHALL preferować pracowników już znajdujących się na danym piętrze (floor affinity bonus) — przy równym lub zbliżonym TPH, pracownik z tego samego piętra SHALL mieć priorytet nad pracownikiem z innego piętra

2.9 WHEN algorytm oblicza `rebinScore` i `packScore` THEN system SHALL stosować bonus procentowy (10-15% średniego UPH) zamiast stałej wartości 50, aby nie zniekształcać priorytetyzacji TPH

2.10 WHEN `balKeepCurrentWalls=true` i liczba dostępnych pracowników < wymagane minimum (ściany × 2) THEN system SHALL wyświetlić ostrzeżenie użytkownikowi o niedoborze kadrowym z informacją ile osób brakuje

### Unchanged Behavior (Regression Prevention)

3.1 WHEN pracownik NIE jest na liście `balExcludedLogins` i NIE jest w `workerHistory` THEN system SHALL CONTINUE TO zbierać go normalnie z `parsedWorkers` i włączać do puli algorytmu

3.2 WHEN `balForceRotateRebin=false` (rotacja wyłączona) THEN system SHALL CONTINUE TO przydzielać role wyłącznie na podstawie TPH/UPH bez wymuszania rotacji

3.3 WHEN balancer działa w standardowym trybie (piętra 2/3/4) THEN system SHALL CONTINUE TO obliczać `totalReb` poprawnie dla tych pięter — zmiana na dynamiczną iterację nie może zmienić wyniku dla standardowej konfiguracji

3.4 WHEN RODEO nie dostarcza danych dla danego piętra THEN system SHALL CONTINUE TO zwracać domyślne wartości (`required.walls: 0`) w `getRodeoFloorSummary()`

3.5 WHEN użytkownik otwiera panel balancera bez poprzedniej sesji THEN system SHALL CONTINUE TO inicjalizować wszystkie zmienne stanu na wartości domyślne

3.6 WHEN użytkownik kliknie "Uruchom ponownie" z wykluczonymi i dodanymi osobami THEN system SHALL CONTINUE TO poprawnie przekazywać `applyChanges=true` i stosować wykluczenia/dodania

3.7 WHEN użytkownik kliknie "Uruchom ze zmianami" (`bal-run-with-changes`) THEN system SHALL CONTINUE TO działać identycznie jak dotychczas

3.8 WHEN dwóch pracowników ma identyczny TPH i jest na tym samym piętrze THEN system SHALL CONTINUE TO sortować ich według dotychczasowej logiki (rebinScore/packScore)

3.9 WHEN pracownik zmienia rolę (rebin→pack lub pack→rebin) THEN system SHALL CONTINUE TO przyznawać bonus za zmianę roli — jedynie wartość bonusu się zmienia (z stałej na procentową)

3.10 WHEN `balKeepCurrentWalls=false` THEN system SHALL CONTINUE TO automatycznie obliczać optymalną liczbę ścian bez ostrzeżeń o niedoborze
