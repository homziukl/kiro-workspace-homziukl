# Requirements Document — PHC Planner

## Wprowadzenie

Narzędzie webowe (plik HTM z bundlowanym JS) do tworzenia optymalnej alokacji PHC (Per Headcount) na zmianę w magazynie fulfillment. Narzędzie łączy dane z wielu źródeł (ALPS, RODEO, EULER, Gambler, FCLM, CRISP) i na ich podstawie generuje najlepszy możliwy rozkład osób na departamenty. Priorytet alokacji: (1) mitygacja ryzyk, (2) realizacja planu, (3) jeśli HC nie wystarcza — najbliższy możliwy wynik. Narzędzie działa jako samodzielny plik HTML otwierany z dysku (file://), analogicznie do istniejących narzędzi w workspace (np. dea-report).

## Słownik (Glossary)

- **PHC_Planner**: Główny system webowy do planowania alokacji headcount na zmianę
- **Allocation_Engine**: Moduł obliczeniowy odpowiedzialny za optymalne rozdzielenie osób na departamenty
- **Input_Panel**: Panel interfejsu do wprowadzania danych wejściowych z różnych źródeł
- **Result_Panel**: Panel interfejsu wyświetlający wynikową alokację PHC
- **HC**: Headcount — liczba osób (pracowników) dostępnych do alokacji
- **PHC**: Per Headcount — alokacja osób na poszczególne departamenty/ścieżki
- **UPH**: Units Per Hour — rate (tempo pracy) wyrażone w jednostkach na godzinę na osobę
- **TPH**: Throughput Per Hour — przepustowość na godzinę
- **BL**: Backlog — ilość dostępnej pracy (jednostek) oczekującej na przetworzenie
- **ALPS**: System planowania zmian dostarczający dane o planie, godzinach, absencjach i TPH
- **RODEO**: System dostarczający informacje o ilości dostępnej pracy dla CE i TSO
- **EULER**: System dostarczający estymację ilości pracy, która ma nadejść
- **Gambler**: System dostarczający estymację pracy, która może nadejść (probabilistycznie)
- **FCLM**: FC Labor Management — system zarządzania pracą w magazynie, źródło danych o rate vs poprzedni tydzień i rozkładach zmian
- **CRISP**: System oceny ryzyka na poszczególnych ścieżkach procesowych
- **SPOT**: System rozkładów zmian (potencjalne przyszłe źródło danych)
- **Effective_Hours**: Efektywne godziny pracy na osobę na zmianę (domyślnie 9.3h = ~10h minus przerwy)
- **SHIP**: Departament Post-Slam odpowiedzialny za wysyłkę przetworzonych jednostek
- **TSO**: Transshipment — departament przeładunku, pobiera osoby z puli SHIP
- **PICK**: Departament Pre-Slam odpowiedzialny za kompletację zamówień
- **PACK**: Departament Pre-Slam odpowiedzialny za pakowanie (4 sub-ścieżki)
- **AFE**: Amazon Fulfillment Engine — departament ze ściankami (walls), ściśle determinowany liczbą otwartych ścianek
- **P2R**: Pick to Rebin — departament samodeterminujący się, 4 piętra
- **Wall**: Ścianka w AFE — 1 ścianka = 1 inducter + 2 rebinners + do 6 packers
- **Inducter**: Rola w AFE — osoba wprowadzająca paczki na ściankę
- **Rebinner**: Rola w AFE — osoba sortująca paczki na ściance
- **Packer_AFE**: Rola w AFE — osoba pakująca paczki ze ścianki (max 6 na ściankę)
- **Flow_Lead**: Osoba zarządzająca przepływem w departamencie (rola indirect)
- **Indirect_Role**: Rola wspierająca (nie bezpośrednio produkcyjna), pobierana z puli departamentu
- **MISC_Data**: Zbiór dodatkowych danych wpływających na dostępny HC (transfery, support, VET/VTO, AFM, admin, dilution, training itp.)
- **Da_Transfer**: Godziny potrzebne na TSO (zależne od ilości TSO z RODEO)
- **Inbound_Transfer**: Osoby do wzięcia/wysłania z IB (Inbound)
- **VET**: Voluntary Extra Time — nadgodziny dobrowolne
- **VTO**: Voluntary Time Off — dobrowolne wolne
- **Dilution**: Możliwe straty godzinowe (np. przestoje, problemy systemowe)

## Wymagania

### Requirement 1: Wprowadzanie danych ALPS

**User Story:** Jako AM (Area Manager), chcę wprowadzić dane z systemu ALPS dla danej zmiany, aby system wiedział jaki jest plan i ile osób jest dostępnych.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić sekcję "ALPS" z polami do wprowadzenia: Plan (w jednostkach), Hours Needed (godziny potrzebne), Scheduled Hours (dostępne godziny — ile osób przyjdzie), Absence (estymowana absencja w godzinach), TPH (rate na osobę), BL (backlog na koniec zmiany)
2. WHEN użytkownik wprowadzi Scheduled Hours i Absence, THE PHC_Planner SHALL obliczyć Available HC jako (Scheduled Hours minus Absence) podzielone przez Effective_Hours
3. THE Input_Panel SHALL wyświetlić obliczone Available HC jako wartość tylko do odczytu obok pól ALPS
4. WHEN użytkownik wprowadzi Plan i TPH, THE PHC_Planner SHALL obliczyć minimalny wymagany HC jako Plan podzielony przez (TPH razy Effective_Hours), zaokrąglony w górę do pełnej osoby
5. IF Available HC jest mniejsze niż minimalny wymagany HC, THEN THE PHC_Planner SHALL wyświetlić ostrzeżenie o niedoborze osób z podaniem różnicy

### Requirement 2: Wprowadzanie danych o rozkładach zmian

**User Story:** Jako AM, chcę wprowadzić dane o rozkładach zmian z FCLM, aby system uwzględnił liczbę osób na skróconych grafikach.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić sekcję "Rozkłady zmian" z polami do wprowadzenia liczby osób na poszczególnych typach rozkładów (np. skrócone grafiki)
2. WHEN dane o rozkładach zmian są wprowadzone, THE PHC_Planner SHALL uwzględnić skrócone grafiki przy obliczaniu efektywnych godzin dostępnych na zmianę
3. THE Input_Panel SHALL umożliwić edycję domyślnej wartości Effective_Hours (domyślnie 9.3h)

### Requirement 3: Wprowadzanie danych RODEO, EULER i Gambler

**User Story:** Jako AM, chcę wprowadzić dane o dostępnej i oczekiwanej pracy, aby system mógł prawidłowo zaplanować alokację na departamenty zależne od wolumenu.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić sekcję "Wolumen pracy" z polami: RODEO CE (dostępna praca CE), RODEO TSO (dostępna praca TSO), EULER (oczekiwana praca), Gambler (potencjalna praca)
2. WHEN dane RODEO TSO są wprowadzone, THE Allocation_Engine SHALL wykorzystać je do obliczenia wymaganego HC na departament TSO
3. WHEN dane RODEO CE są wprowadzone, THE Allocation_Engine SHALL wykorzystać je do walidacji czy alokacja na departamenty Pre-Slam jest adekwatna do dostępnej pracy
4. THE Input_Panel SHALL wyświetlić sumę całkowitej oczekiwanej pracy (RODEO + EULER + Gambler) jako wartość referencyjną

### Requirement 4: Wprowadzanie danych MISC

**User Story:** Jako AM, chcę wprowadzić dodatkowe dane wpływające na dostępny HC (transfery, support, VET/VTO, training itp.), aby alokacja uwzględniała wszystkie czynniki.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić sekcję "MISC" z polami (w godzinach): Da Transfers, Inbound Transfers, Support (ICQA), Vret Transfers, VET/VTO, AFM, Admin/Facilities/Support, Dilution, Facilities 5S, Shift Swap, Training
2. WHEN dane MISC są wprowadzone, THE Allocation_Engine SHALL obliczyć łączne godziny MISC i przeliczyć je na ekwiwalent HC (godziny MISC podzielone przez Effective_Hours)
3. WHEN dane MISC są wprowadzone, THE Allocation_Engine SHALL odjąć ekwiwalent HC MISC od Available HC, uzyskując Net Available HC do alokacji na departamenty produkcyjne
4. THE Input_Panel SHALL wyświetlić podsumowanie: Available HC, MISC HC, Net Available HC

### Requirement 5: Wprowadzanie danych FCLM (rate vs poprzedni tydzień)

**User Story:** Jako AM, chcę wprowadzić dane o osiągniętym rate w porównaniu do poprzedniego tygodnia z FCLM, aby system mógł dostosować domyślne rate do rzeczywistej wydajności.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić sekcję "FCLM Rate" z polami do wprowadzenia osiągniętego rate w podziale na kierunki (directions) — lista kierunków do uzgodnienia
2. WHEN dane FCLM Rate są wprowadzone, THE PHC_Planner SHALL wyświetlić porównanie: domyślny rate vs osiągnięty rate z poprzedniego tygodnia dla każdego kierunku
3. WHERE użytkownik chce skorygować domyślne rate na podstawie danych FCLM, THE PHC_Planner SHALL umożliwić nadpisanie domyślnych rate wartościami z FCLM

### Requirement 6: Wprowadzanie danych PHC od AM-ów

**User Story:** Jako AM, chcę wprowadzić liczbę osób per departament z obliczeń odpowiedzialnych AM-ów, aby porównać je z wynikiem algorytmu.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić sekcję "PHC od AM-ów" z polami do wprowadzenia liczby osób per departament (SHIP, TSO, PICK, PACK, AFE, P2R)
2. WHEN dane PHC od AM-ów i wynik Allocation_Engine są dostępne, THE Result_Panel SHALL wyświetlić porównanie: PHC od AM-ów vs PHC z algorytmu, z podświetleniem różnic

### Requirement 7: Obliczanie alokacji SHIP (Post-Slam)

**User Story:** Jako AM, chcę aby system obliczył wymagany HC na SHIP na podstawie planu i rate, aby wiedzieć ile osób potrzebuję na wysyłkę.

#### Acceptance Criteria

1. WHEN Plan i SHIP Rate są dostępne, THE Allocation_Engine SHALL obliczyć wymagany HC na SHIP jako: Plan podzielony przez SHIP_Rate podzielony przez Effective_Hours, zaokrąglony w górę do pełnej osoby
2. THE PHC_Planner SHALL ustawić domyślny SHIP_Rate na 610 UPH
3. THE Input_Panel SHALL umożliwić edycję domyślnego SHIP_Rate
4. WHEN wymagany HC na SHIP jest obliczony, THE Allocation_Engine SHALL zarezerwować tę liczbę osób z Net Available HC

### Requirement 8: Obliczanie alokacji TSO

**User Story:** Jako AM, chcę aby system obliczył wymagany HC na TSO na podstawie dostępnej pracy w RODEO, aby wiedzieć ile osób przeznaczyć na przeładunek.

#### Acceptance Criteria

1. WHEN dane RODEO TSO i TSO Rate są dostępne, THE Allocation_Engine SHALL obliczyć wymagany HC na TSO jako: RODEO_TSO podzielone przez TSO_Rate podzielone przez Effective_Hours, zaokrąglony w górę do pełnej osoby
2. THE PHC_Planner SHALL ustawić domyślny TSO_Rate na 190 UPH
3. THE Input_Panel SHALL umożliwić edycję domyślnego TSO_Rate
4. WHEN wymagany HC na TSO jest obliczony, THE Allocation_Engine SHALL pobrać te osoby z puli SHIP (TSO pobiera z puli SHIP)

### Requirement 9: Obliczanie alokacji AFE

**User Story:** Jako AM, chcę aby system obliczył wymagany HC na AFE na podstawie liczby otwartych ścianek, aby wiedzieć ile osób potrzebuję na AFE.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić pole do wprowadzenia liczby otwartych ścianek (walls) w AFE (zakres 0-10)
2. WHEN liczba otwartych ścianek jest wprowadzona, THE Allocation_Engine SHALL obliczyć wymagany HC na AFE jako: liczba_ścianek razy (1 inducter + 2 rebinners + liczba_packers_na_ściankę)
3. THE Input_Panel SHALL udostępnić pole do wprowadzenia liczby packers na ściankę (domyślnie 6, zakres 1-6)
4. THE Allocation_Engine SHALL walidować że liczba otwartych ścianek nie przekracza 10
5. THE Result_Panel SHALL wyświetlić rozbicie HC na AFE: łączna liczba inducters, rebinners i packers

### Requirement 10: Obliczanie alokacji PACK (4 sub-ścieżki)

**User Story:** Jako AM, chcę aby system obliczył wymagany HC na PACK z podziałem na 4 sub-ścieżki, aby wiedzieć ile osób potrzebuję na każdą ścieżkę pakowania.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić pola do wprowadzenia danych dla 4 sub-ścieżek PACK: PPSingleMedium, PPSingleMedium2, PPSingleMediumMix, PPSingleNoSLAM
2. WHEN dane o wolumenie i rate dla każdej sub-ścieżki są dostępne, THE Allocation_Engine SHALL obliczyć wymagany HC per sub-ścieżka jako: wolumen podzielony przez rate podzielony przez Effective_Hours, zaokrąglony w górę
3. THE Input_Panel SHALL umożliwić edycję domyślnych rate dla każdej sub-ścieżki PACK
4. THE Allocation_Engine SHALL obliczyć łączny HC na PACK jako sumę HC ze wszystkich 4 sub-ścieżek

### Requirement 11: Obliczanie alokacji P2R

**User Story:** Jako AM, chcę aby system obliczył wymagany HC na P2R z uwzględnieniem proporcji picker/packer, aby utrzymać przepływ pracy.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić pola do wprowadzenia danych dla P2R z podziałem na piętra: PPPickToRebin2, PPPickToRebin3, PPPickToRebin4
2. WHEN liczba pickerów na P2R jest określona, THE Allocation_Engine SHALL obliczyć liczbę packerów według formuły: (liczba_pickerów razy 2) minus 1
3. THE Allocation_Engine SHALL obliczyć łączny HC na P2R jako sumę pickerów i packerów ze wszystkich pięter
4. THE Input_Panel SHALL umożliwić ręczne nadpisanie proporcji picker/packer dla P2R

### Requirement 12: Obliczanie alokacji PICK

**User Story:** Jako AM, chcę aby system obliczył wymagany HC na PICK na podstawie zapotrzebowania departamentów AFE, PACK i TSO, aby zapewnić im wystarczającą ilość pracy.

#### Acceptance Criteria

1. WHEN alokacja na AFE, PACK i TSO jest obliczona, THE Allocation_Engine SHALL obliczyć wymagany HC na PICK tak, aby zapewnić wystarczający wolumen pracy dla tych departamentów
2. WHEN rate PICK i rate departamentów downstream (AFE, PACK, TSO) są znane, THE Allocation_Engine SHALL obliczyć HC na PICK uwzględniając przepustowość każdego departamentu downstream
3. THE Input_Panel SHALL umożliwić edycję domyślnego rate dla PICK
4. IF obliczony HC na PICK przekracza dostępny HC, THEN THE Allocation_Engine SHALL wyświetlić ostrzeżenie o niedoborze pickerów

### Requirement 13: Uwzględnianie ról Indirect

**User Story:** Jako AM, chcę aby system uwzględnił role indirect (wspierające) pobierane z puli każdego departamentu, aby alokacja była realistyczna.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić pola do wprowadzenia liczby osób na rolach indirect per departament
2. THE Input_Panel SHALL udostępnić osobne pole dla Flow Lead per departament
3. WHEN dane o rolach indirect są wprowadzone, THE Allocation_Engine SHALL odjąć osoby indirect od puli produkcyjnej każdego departamentu
4. THE Result_Panel SHALL wyświetlić rozbicie per departament: HC produkcyjny + HC indirect + Flow Lead = HC łączny

### Requirement 14: Uwzględnianie ryzyka (CRISP)

**User Story:** Jako AM, chcę aby system uwzględnił dane o ryzyku z CRISP, aby alokować więcej osób na zagrożone ścieżki i uniknąć missów.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić sekcję "Ryzyko (CRISP)" z polami do oznaczenia poziomu ryzyka per ścieżka (np. brak ryzyka, niskie, średnie, wysokie)
2. WHEN ryzyko na danej ścieżce jest oznaczone jako średnie lub wysokie, THE Allocation_Engine SHALL zwiększyć alokację HC na tę ścieżkę o konfigurowalny współczynnik (domyślnie: średnie +10%, wysokie +20%)
3. THE Allocation_Engine SHALL priorytetyzować mitygację ryzyk przed realizacją pełnego planu (ryzyko ma wyższy priorytet niż plan)
4. THE Result_Panel SHALL wyświetlić informację o dodatkowym HC przydzielonym z powodu ryzyka per ścieżka

### Requirement 15: Uwzględnianie backlogu

**User Story:** Jako AM, chcę aby system uwzględnił aktualny backlog (dostępną pracę) przy alokacji, aby nie przydzielać zbyt wielu osób na ścieżkę z małym backlogiem.

#### Acceptance Criteria

1. THE Input_Panel SHALL udostępnić pola do wprowadzenia aktualnego backlogu (BL) per ścieżka (głównie z RODEO)
2. WHEN backlog na danej ścieżce jest niski, THE Allocation_Engine SHALL ograniczyć alokację HC na tę ścieżkę tak, aby praca nie została skonsumowana zbyt szybko (BL podzielony przez rate podzielony przez Effective_Hours daje maksymalny sensowny HC)
3. IF obliczony HC na ścieżkę przekracza HC uzasadniony backlogiem, THEN THE PHC_Planner SHALL wyświetlić ostrzeżenie z sugestią redukcji HC na tej ścieżce
4. THE Result_Panel SHALL wyświetlić per ścieżka: wymagany HC (z planu), HC uzasadniony backlogiem, finalny przydzielony HC

### Requirement 16: Algorytm optymalizacji alokacji

**User Story:** Jako AM, chcę aby system wygenerował optymalną alokację HC, która najpierw mityguje ryzyka, potem realizuje plan, a jeśli HC nie wystarcza — daje najbliższy możliwy wynik.

#### Acceptance Criteria

1. WHEN wszystkie dane wejściowe są wprowadzone, THE Allocation_Engine SHALL obliczyć optymalną alokację HC w następującej kolejności priorytetów: (1) mitygacja ryzyk z CRISP, (2) realizacja planu, (3) jeśli HC nie wystarcza — najbliższy możliwy wynik
2. WHEN Net Available HC jest mniejsze niż suma wymaganego HC na wszystkie departamenty, THE Allocation_Engine SHALL rozdzielić dostępne HC proporcjonalnie do priorytetów, zachowując minimalne obsady na departamentach krytycznych
3. THE Allocation_Engine SHALL respektować zależności między departamentami: PICK zależy od AFE + PACK + TSO, TSO pobiera z puli SHIP, P2R ma wewnętrzną proporcję picker/packer
4. THE Result_Panel SHALL wyświetlić informację czy plan jest w pełni realizowalny, częściowo realizowalny, lub nierealny z podaniem procentu realizacji

### Requirement 17: Wyświetlanie wyników alokacji

**User Story:** Jako AM, chcę zobaczyć wynikową alokację HC w czytelnej formie, aby szybko podjąć decyzje o rozmieszczeniu osób.

#### Acceptance Criteria

1. WHEN alokacja jest obliczona, THE Result_Panel SHALL wyświetlić tabelę z kolumnami: Departament, Wymagany HC, Przydzielony HC, Różnica, Status (OK/Niedobór/Nadmiar)
2. THE Result_Panel SHALL wyświetlić rozbicie PACK na 4 sub-ścieżki i AFE na role (inducter/rebinner/packer)
3. THE Result_Panel SHALL wyświetlić podsumowanie: Total Available HC, Total Allocated HC, Unallocated HC, Plan Realization %
4. WHEN alokacja jest obliczona, THE Result_Panel SHALL wyświetlić ostrzeżenia i rekomendacje (np. "Niedobór 3 osób na PICK — rozważ redukcję AFE o 1 ściankę")
5. THE Result_Panel SHALL kolorować statusy: zielony (OK), pomarańczowy (niedobór <10%), czerwony (niedobór ≥10%)

### Requirement 18: Edytowalne domyślne rate

**User Story:** Jako AM, chcę móc edytować domyślne rate dla każdego departamentu, aby dostosować je do aktualnej wydajności zespołu.

#### Acceptance Criteria

1. THE PHC_Planner SHALL przechowywać domyślne rate: SHIP 610 UPH, TSO 190 UPH, oraz konfigurowalne rate dla PICK, PACK (per sub-ścieżka), AFE, P2R
2. THE Input_Panel SHALL wyświetlić domyślne rate jako edytowalne pola przy każdym departamencie
3. WHEN użytkownik zmieni rate, THE Allocation_Engine SHALL natychmiast przeliczyć alokację z nowymi wartościami
4. THE PHC_Planner SHALL zapisać zmienione rate w localStorage przeglądarki, aby zachować je między sesjami

### Requirement 19: Interfejs użytkownika

**User Story:** Jako AM, chcę mieć przejrzysty interfejs z ciemnym motywem, aby wygodnie korzystać z narzędzia podczas zmiany.

#### Acceptance Criteria

1. THE PHC_Planner SHALL być zaimplementowany jako pojedynczy plik HTM z bundlowanym JS (analogicznie do istniejących narzędzi w workspace)
2. THE PHC_Planner SHALL obsługiwać ciemny motyw (dark mode) zgodnie z konwencjami workspace
3. THE PHC_Planner SHALL używać czytelnych kolorów: czarny tekst (#000) w jasnym motywie, biały tekst (#fff) w ciemnym motywie, font-weight minimum 600 dla etykiet, 700-800 dla wartości
4. THE PHC_Planner SHALL działać poprawnie otwierany z dysku (protokół file://) bez potrzeby serwera
5. THE PHC_Planner SHALL być responsywny i czytelny na ekranach od 1024px szerokości
6. THE Input_Panel SHALL grupować pola wejściowe w logiczne sekcje (ALPS, Rozkłady zmian, Wolumen pracy, MISC, FCLM Rate, PHC od AM-ów, Ryzyko, Backlog)
7. THE PHC_Planner SHALL umożliwić zwijanie/rozwijanie sekcji wejściowych, aby nie przytłaczać użytkownika

### Requirement 20: Eksport i zapis wyników

**User Story:** Jako AM, chcę móc wyeksportować wynikową alokację, aby udostępnić ją zespołowi lub zachować jako referencję.

#### Acceptance Criteria

1. THE PHC_Planner SHALL udostępnić przycisk "Kopiuj wynik" kopiujący tabelę alokacji do schowka w formacie HTML (do wklejenia w email/chat)
2. THE PHC_Planner SHALL udostępnić przycisk "Zapisz HTML" generujący plik HTML z wynikami alokacji
3. THE PHC_Planner SHALL zapisywać ostatnio wprowadzone dane w localStorage, aby użytkownik mógł kontynuować pracę po odświeżeniu strony

### Requirement 21: Walidacja danych wejściowych

**User Story:** Jako AM, chcę aby system walidował wprowadzone dane, aby uniknąć błędnych obliczeń z powodu literówek lub brakujących danych.

#### Acceptance Criteria

1. WHEN użytkownik wprowadzi wartość ujemną w polu liczbowym, THE Input_Panel SHALL wyświetlić błąd walidacji i nie przekazać wartości do Allocation_Engine
2. WHEN użytkownik wprowadzi liczbę ścianek AFE większą niż 10, THE Input_Panel SHALL wyświetlić błąd walidacji "Maksymalna liczba ścianek to 10"
3. WHEN wymagane pola (Plan, Scheduled Hours) nie są wypełnione, THE PHC_Planner SHALL wyświetlić informację o brakujących danych i nie uruchamiać obliczeń
4. THE Input_Panel SHALL akceptować wyłącznie wartości liczbowe w polach numerycznych (z obsługą separatora dziesiętnego)

### Requirement 22: Parser i printer danych wejściowych

**User Story:** Jako AM, chcę móc zapisać i wczytać konfigurację danych wejściowych, aby szybko przygotować plan na kolejną zmianę.

#### Acceptance Criteria

1. THE PHC_Planner SHALL umożliwić eksport wszystkich danych wejściowych do formatu JSON (przycisk "Eksportuj dane")
2. THE PHC_Planner SHALL umożliwić import danych wejściowych z formatu JSON (przycisk "Importuj dane")
3. WHEN dane JSON są importowane, THE PHC_Planner SHALL zwalidować strukturę i typy danych przed załadowaniem
4. FOR ALL poprawnych zestawów danych wejściowych, eksport do JSON a następnie import z tego JSON SHALL odtworzyć identyczny stan formularza (round-trip property)
