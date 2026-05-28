# Requirements Document

## Introduction

Narzędzie do symulacji i walidacji advisory kierunków (direction/route/stacking filter) na site KTW3. Upper management decyduje o nowych kierunkach, a zespół site'u musi zweryfikować, czy dodanie nowego kierunku w danej godzinie nie naruszy ograniczeń operacyjnych site'u.

Główne problemy:
- **Nazwy kierunków różnią się między systemami** — SKEDS, CRISP, SSP i STEM używają różnych nazw dla tych samych kierunków, co utrudnia mapowanie
- **Brak narzędzia do symulacji** — zespół nie ma sposobu, aby przed wdrożeniem sprawdzić, czy nowy kierunek nie przekroczy limitów (max loads/h, max CPT/h, max chutów)
- **Ograniczenia site'u** — dane o limitach pochodzą z QuickSight i zmieniają się rzadko, ale muszą być łatwo edytowalne

Narzędzie działa jako przeglądarkowa aplikacja HTML/JS (analogicznie do istniejącego `dea-report/`), korzystająca z dostępnych MCP serverów do pobierania danych w czasie rzeczywistym.

Źródła danych:
- **QuickSight** (MCP bridge: do zbudowania) — constrainty operacyjne site'u (max loads/h, max CPT/h, max chutów), dashboardy z limitami
- **SKEDS** (MCP bridge: do zbudowania) — harmonogram nowych kierunków planowanych przez management (nazwy mogą się różnić od SSP)
- **CRISP** — kierunki z czytelniejszymi nazwami
- **SSP** (MCP: `ssp_get_outbound_loads`, `ssp_summary`, `ssp_gate_directions`) — aktualne loady OB, mapowanie gate→kierunek
- **STEM** (MCP: `stem_get_sortation_rules`, `stem_summary`, `stem_get_equipment`) — reguły sortowania, przypisania chute→kierunek
- **Foresight** (MCP: `foresight_projections`, `foresight_sf_stats`, `foresight_config`) — projekcje wolumenów, obciążenie chutów
- **Vinyaas** (MCP: `vinyaas_sort_codes`, `vinyaas_stacking_filters`) — sort codes, definicje stacking filters

## Glossary

- **Direction**: kierunek sortowania/trasa — identyfikowany przez stacking filter w STEM, route w SSP, lub nazwę w SKEDS/CRISP
- **Stacking_Filter**: identyfikator kierunku w systemie STEM (np. `AMZL-DAH1-ND`, `AIR-EDDP`)
- **Direction_Name_Map**: słownik mapujący nazwy kierunków między systemami (SKEDS ↔ CRISP ↔ SSP ↔ STEM)
- **Constraint_Config**: edytowalny zestaw ograniczeń operacyjnych site'u (max loads/h, max CPT/h, max chutów w użyciu)
- **Simulation**: symulacja "what-if" — sprawdzenie czy dodanie kierunku X w godzinie Y naruszy ograniczenia
- **Constraint_Violation**: naruszenie ograniczenia — sytuacja gdy aktualny lub symulowany stan przekracza limit z Constraint_Config
- **SSP**: Shipment Sortation Planner — system zarządzania loadami outbound, mapowanie gate→kierunek
- **STEM**: System for Tracking Equipment and Maintenance — reguły sortowania, przypisania chute→stacking filter
- **Foresight**: system prognozowania wolumenów outbound — WIP, projekcje, obciążenie chutów
- **Vinyaas**: system konfiguracji sort codes — mapowanie atrybutów paczek na stacking filters
- **SKEDS**: system harmonogramowania kierunków — źródło nowych kierunków planowanych przez management
- **CRISP**: system z czytelniejszymi nazwami kierunków — alternatywne źródło informacji o kierunkach
- **Load**: jednostka transportowa outbound — truck/trailer przypisany do kierunku z CPT
- **CPT**: Critical Pull Time — deadline na załadunek paczek do loadu
- **Chute**: zjazd na sorterze, identyfikowany przez label (np. `S01485`, `BOX-078-A`)
- **MCP**: Model Context Protocol — protokół komunikacji z zewnętrznymi systemami przez bridge'e
- **Hourly_Slot**: godzinowy slot czasowy używany w symulacji — stan systemu w danej godzinie
- **Dashboard**: wizualny panel prezentujący aktualny stan vs ograniczenia w czasie rzeczywistym
- **Simulator**: moduł symulacji "what-if" — pozwala dodać/usunąć kierunek i zobaczyć wpływ na ograniczenia
- **Sort_Code**: kod sortowania w Vinyaas — mapuje atrybuty paczki na stacking filter
- **QuickSight**: usługa AWS do dashboardów BI — źródło constraintów operacyjnych site'u (max loads/h, max CPT/h, max chutów)
- **QuickSight_MCP_Bridge**: MCP server do pobierania danych z dashboardów QuickSight — wymaga budowy jako nowy bridge
- **SKEDS_MCP_Bridge**: MCP server do pobierania harmonogramu kierunków ze SKEDS — wymaga budowy jako nowy bridge
- **Advisory**: awizacja kierunku — zaplanowane dodanie nowego kierunku na site w określonym czasie

## Requirements

### Requirement 1: Constraint Configuration — edytowalny config ograniczeń site'u

**User Story:** Jako operator site'u chcę definiować i edytować ograniczenia operacyjne (max loads/h, max CPT/h, max chutów), aby system wiedział jakie limity obowiązują na KTW3.

#### Acceptance Criteria

1. THE Constraint_Config SHALL przechowywać następujące parametry: max_loads_per_hour (domyślnie: 8), max_cpts_per_hour (domyślnie: 6), max_chutes_in_use (domyślnie: 120)
2. WHEN operator edytuje wartość ograniczenia w UI, THE Constraint_Config SHALL zapisać nową wartość w localStorage i natychmiast zastosować ją we wszystkich walidacjach
3. THE Constraint_Config SHALL walidować wprowadzone wartości: max_loads_per_hour akceptuje 1-50, max_cpts_per_hour akceptuje 1-30, max_chutes_in_use akceptuje 10-300
4. IF operator wprowadzi wartość poza dozwolonym zakresem, THEN THE Constraint_Config SHALL wyświetlić komunikat błędu i nie zapisać niepoprawnej wartości
5. WHEN aplikacja uruchamia się po raz pierwszy, THE Constraint_Config SHALL załadować wartości domyślne i wyświetlić je w formularzu konfiguracji
6. THE Constraint_Config SHALL umożliwiać eksport i import konfiguracji jako JSON, aby operator mógł przenosić ustawienia między sesjami
7. THE Constraint_Config SHALL wyświetlić przycisk "Pobierz z QuickSight" umożliwiający automatyczne załadowanie constraintów z dashboardu QuickSight (patrz Requirement 21)


### Requirement 2: Direction Name Mapping — słownik mapowania nazw kierunków między systemami

**User Story:** Jako operator site'u chcę mieć słownik mapujący nazwy kierunków między SKEDS, CRISP, SSP i STEM, aby jednoznacznie identyfikować ten sam kierunek niezależnie od systemu źródłowego.

#### Acceptance Criteria

1. THE Direction_Name_Map SHALL przechowywać mapowania w formacie: { skeds_name, crisp_name, ssp_route, stem_stacking_filter, display_name }
2. WHEN operator otwiera panel mapowania, THE Direction_Name_Map SHALL wyświetlić tabelę ze wszystkimi znanymi kierunkami i ich nazwami w każdym systemie
3. WHEN operator ręcznie przypisuje sort code (stem_stacking_filter) do kierunku, THE Direction_Name_Map SHALL zapisać mapowanie w localStorage
4. THE Direction_Name_Map SHALL umożliwiać wyszukiwanie kierunku po dowolnej nazwie (SKEDS, CRISP, SSP lub STEM) z filtrowaniem w czasie rzeczywistym
5. IF kierunek istnieje w jednym systemie ale nie ma mapowania do innego, THEN THE Direction_Name_Map SHALL oznaczyć go jako "unmapped" z wizualnym wyróżnieniem (żółte tło)
6. WHEN dane z SSP lub STEM są pobierane przez MCP, THE Direction_Name_Map SHALL automatycznie uzupełniać kolumny ssp_route i stem_stacking_filter dla znanych kierunków
7. THE Direction_Name_Map SHALL umożliwiać eksport i import mapowań jako JSON, aby operator mógł współdzielić słownik z innymi operatorami
8. WHEN operator dodaje nowy kierunek ręcznie, THE Direction_Name_Map SHALL wymagać co najmniej jednej nazwy (z dowolnego systemu) i opcjonalnego display_name

### Requirement 3: Current State Monitor — pobieranie aktualnego stanu z MCP

**User Story:** Jako operator site'u chcę widzieć aktualny stan operacyjny (ile loadów, ile CPT, ile chutów w użyciu) w czasie rzeczywistym, aby porównać go z ograniczeniami.

#### Acceptance Criteria

1. WHEN operator klika "Odśwież dane", THE Dashboard SHALL pobrać aktualne dane z SSP (ssp_get_outbound_loads, ssp_summary), STEM (stem_get_sortation_rules, stem_summary) i Foresight (foresight_projections, foresight_sf_stats)
2. THE Dashboard SHALL obliczyć i wyświetlić metryki per godzina: aktualną liczbę loadów, liczbę unikalnych CPT, liczbę chutów z przypisanym kierunkiem
3. WHEN metryka przekracza limit z Constraint_Config, THE Dashboard SHALL oznaczyć ją kolorem czerwonym i wyświetlić ikonę ostrzeżenia
4. WHEN metryka jest w zakresie 80-100% limitu, THE Dashboard SHALL oznaczyć ją kolorem żółtym (warning zone)
5. WHEN metryka jest poniżej 80% limitu, THE Dashboard SHALL oznaczyć ją kolorem zielonym
6. IF połączenie z MCP serverem nie powiedzie się, THEN THE Dashboard SHALL wyświetlić komunikat błędu z nazwą niedostępnego źródła i kontynuować wyświetlanie danych z pozostałych źródeł
7. THE Dashboard SHALL wyświetlić timestamp ostatniego odświeżenia danych z każdego źródła

### Requirement 4: Hourly Timeline View — widok osi czasu per godzina

**User Story:** Jako operator site'u chcę widzieć oś czasu z podziałem na godziny, pokazującą stan ograniczeń w każdym slocie, aby szybko identyfikować godziny z potencjalnymi problemami.

#### Acceptance Criteria

1. THE Dashboard SHALL wyświetlić oś czasu obejmującą 24 godziny (od 00:00 do 23:59) z podziałem na sloty godzinowe
2. WHEN dane z SSP są dostępne, THE Dashboard SHALL wyświetlić w każdym slocie: liczbę loadów, liczbę CPT, listę aktywnych kierunków
3. WHEN dane ze STEM są dostępne, THE Dashboard SHALL wyświetlić w każdym slocie liczbę chutów z przypisanym kierunkiem
4. THE Dashboard SHALL kolorować każdy slot zgodnie z regułami z Requirement 3 (zielony/żółty/czerwony) na podstawie najgorszej metryki w danym slocie
5. WHEN operator najedzie myszką na slot, THE Dashboard SHALL wyświetlić tooltip z detalami: lista loadów, lista CPT, lista kierunków, lista chutów
6. THE Dashboard SHALL umożliwiać wybór dnia (dzisiaj, jutro, pojutrze) do wyświetlenia na osi czasu

### Requirement 5: Simulation Engine — symulacja "what-if"

**User Story:** Jako operator site'u chcę zasymulować dodanie nowego kierunku w wybranej godzinie, aby sprawdzić czy nie naruszy to ograniczeń operacyjnych.

#### Acceptance Criteria

1. WHEN operator wybiera kierunek i godzinę w panelu symulacji, THE Simulator SHALL obliczyć nowy stan systemu uwzględniający dodatkowy load, CPT i wymagane chuty
2. THE Simulator SHALL porównać symulowany stan z Constraint_Config i wyświetlić wynik: PASS (wszystkie ograniczenia spełnione) lub FAIL (co najmniej jedno ograniczenie naruszone)
3. IF symulacja wykryje naruszenie, THEN THE Simulator SHALL wyświetlić szczegóły: które ograniczenie naruszone, o ile przekroczone, aktualny stan vs limit
4. THE Simulator SHALL umożliwiać dodanie wielu kierunków jednocześnie (batch simulation) — np. "dodaj kierunek A o 10:00 i kierunek B o 12:00"
5. WHEN symulacja jest aktywna, THE Dashboard SHALL wyświetlić symulowane dane obok rzeczywistych z wizualnym rozróżnieniem (np. przerywana linia vs ciągła)
6. THE Simulator SHALL umożliwiać usunięcie symulowanego kierunku bez wpływu na rzeczywiste dane
7. WHEN operator klika "Reset symulacji", THE Simulator SHALL usunąć wszystkie symulowane kierunki i przywrócić widok do stanu rzeczywistego

### Requirement 6: Direction Lookup — wyszukiwanie kierunku po nazwie z dowolnego systemu

**User Story:** Jako operator site'u chcę wyszukać kierunek po nazwie z dowolnego systemu (SKEDS, CRISP, SSP, STEM), aby szybko znaleźć go w symulatorze.

#### Acceptance Criteria

1. WHEN operator wpisuje tekst w pole wyszukiwania, THE Simulator SHALL przeszukać Direction_Name_Map po wszystkich polach (skeds_name, crisp_name, ssp_route, stem_stacking_filter, display_name)
2. THE Simulator SHALL wyświetlić wyniki wyszukiwania w formie dropdown z podświetleniem dopasowania i informacją z którego systemu pochodzi nazwa
3. WHEN operator wybiera kierunek z wyników, THE Simulator SHALL automatycznie wypełnić formularz symulacji danymi kierunku (stacking filter, powiązane loady, wymagane chuty)
4. IF wyszukiwany kierunek nie istnieje w Direction_Name_Map, THEN THE Simulator SHALL umożliwić ręczne dodanie go z minimalnym zestawem danych (nazwa + szacowana liczba chutów)

### Requirement 7: Constraint Validation Report — raport walidacji ograniczeń

**User Story:** Jako operator site'u chcę wygenerować raport walidacji, który pokaże godziny z naruszeniami ograniczeń, aby przekazać go managementowi jako uzasadnienie decyzji.

#### Acceptance Criteria

1. WHEN operator klika "Generuj raport", THE Dashboard SHALL wygenerować raport HTML zawierający: datę, konfigurację ograniczeń, stan per godzina, listę naruszeń
2. THE Dashboard SHALL oznaczyć w raporcie godziny z naruszeniami kolorem czerwonym z opisem: "Godzina [X]: [metryka] = [wartość] > limit [limit]"
3. IF symulacja jest aktywna, THEN THE Dashboard SHALL uwzględnić symulowane kierunki w raporcie z oznaczeniem "(symulacja)"
4. THE Dashboard SHALL umożliwiać kopiowanie raportu do schowka (clipboard) w formacie HTML zachowującym formatowanie
5. THE Dashboard SHALL umożliwiać zapisanie raportu jako plik HTML


### Requirement 8: Stacking Filter Auto-Discovery — automatyczne pobieranie stacking filters z Vinyaas i STEM

**User Story:** Jako operator site'u chcę aby system automatycznie pobierał listę znanych stacking filters z Vinyaas i STEM, aby Direction_Name_Map był wstępnie wypełniony danymi z systemów.

#### Acceptance Criteria

1. WHEN operator klika "Pobierz z systemów", THE Direction_Name_Map SHALL pobrać stacking filters z Vinyaas (vinyaas_stacking_filters) i reguły sortowania ze STEM (stem_get_sortation_rules)
2. THE Direction_Name_Map SHALL automatycznie utworzyć wpisy dla stacking filters znalezionych w Vinyaas z wypełnionym polem stem_stacking_filter
3. WHEN stacking filter istnieje w STEM ale nie w Direction_Name_Map, THE Direction_Name_Map SHALL dodać go jako nowy wpis z oznaczeniem "auto-discovered from STEM"
4. THE Direction_Name_Map SHALL nie nadpisywać ręcznych mapowań operatora — auto-discovery uzupełnia tylko puste pola
5. IF auto-discovery znajdzie nowe kierunki nieobecne w mapie, THEN THE Direction_Name_Map SHALL wyświetlić powiadomienie: "Znaleziono [N] nowych kierunków — sprawdź mapowania"

### Requirement 9: SSP Data Integration — pobieranie danych o loadach i gate'ach z SSP

**User Story:** Jako operator site'u chcę aby system pobierał dane o aktualnych loadach outbound i mapowaniu gate→kierunek z SSP, aby mieć pełny obraz stanu operacyjnego.

#### Acceptance Criteria

1. WHEN Dashboard odświeża dane, THE Dashboard SHALL wywołać ssp_get_outbound_loads i ssp_gate_directions przez MCP
2. THE Dashboard SHALL z danych SSP obliczyć: liczbę loadów per godzina (grupując po CPT/SDT), liczbę unikalnych CPT per godzina, listę aktywnych kierunków (routes) per godzina
3. WHEN dane SSP zawierają load ze statusem LOADING_IN_PROGRESS lub READY_FOR_LOADING, THE Dashboard SHALL uwzględnić go w obliczeniach aktualnej godziny
4. THE Dashboard SHALL wyświetlić mapowanie gate→kierunek z SSP w panelu informacyjnym, aby operator widział które gate'y obsługują które kierunki
5. IF SSP zwróci błąd lub timeout, THEN THE Dashboard SHALL wyświetlić ostrzeżenie "SSP niedostępny" i kontynuować z danymi z pozostałych źródeł

### Requirement 10: STEM Data Integration — pobieranie reguł sortowania

**User Story:** Jako operator site'u chcę aby system pobierał aktualne reguły sortowania ze STEM, aby wiedzieć ile chutów jest przypisanych do kierunków.

#### Acceptance Criteria

1. WHEN Dashboard odświeża dane, THE Dashboard SHALL wywołać stem_get_sortation_rules i stem_summary przez MCP
2. THE Dashboard SHALL z danych STEM obliczyć: liczbę chutów z przypisanym kierunkiem (non-empty reservations), liczbę unikalnych kierunków (stacking filters), listę chutów bez przypisania
3. WHEN chute ma przypisany stacking filter w STEM, THE Dashboard SHALL uwzględnić go w metryce "chutes in use"
4. THE Dashboard SHALL wyświetlić podsumowanie STEM: total chutów, chutów z przypisaniem, chutów wolnych, top 5 kierunków wg liczby chutów
5. IF STEM zwróci błąd lub timeout, THEN THE Dashboard SHALL wyświetlić ostrzeżenie "STEM niedostępny" i kontynuować z danymi z pozostałych źródeł

### Requirement 11: Foresight Data Integration — projekcje wolumenów

**User Story:** Jako operator site'u chcę aby system pobierał projekcje wolumenów z Foresight, aby widzieć prognozowane obciążenie chutów i sortera.

#### Acceptance Criteria

1. WHEN Dashboard odświeża dane, THE Dashboard SHALL wywołać foresight_projections i foresight_sf_stats przez MCP
2. THE Dashboard SHALL z danych Foresight wyświetlić: WIP per chute, projekcje wolumenów per stacking filter, obciążenie sortera (% capacity)
3. WHEN Foresight zwraca dane o stacking filter statistics, THE Dashboard SHALL wyświetlić slammedVolume i recircVolume per kierunek
4. THE Dashboard SHALL wykorzystać dane Foresight do wzbogacenia symulacji — przy dodawaniu kierunku system szacuje wymagane chuty na podstawie prognozowanego wolumenu
5. IF Foresight zwróci błąd lub timeout, THEN THE Dashboard SHALL wyświetlić ostrzeżenie "Foresight niedostępny" i kontynuować z danymi z pozostałych źródeł

### Requirement 12: Application Structure — przeglądarkowa aplikacja HTML/JS

**User Story:** Jako operator site'u chcę aby narzędzie działało jako strona HTML otwierana w przeglądarce (analogicznie do dea-report), aby nie wymagało instalacji dodatkowego oprogramowania.

#### Acceptance Criteria

1. THE Application SHALL składać się z plików HTML, CSS i JavaScript w katalogu `direction-advisory-simulator/` w workspace
2. THE Application SHALL działać po otwarciu pliku `index.html` w przeglądarce (tryb file://) bez potrzeby serwera HTTP
3. THE Application SHALL używać czystego JavaScript (vanilla JS) bez zewnętrznych frameworków (React, Vue itp.) — analogicznie do istniejącego `dea-report/`
4. THE Application SHALL przechowywać stan (konfigurację, mapowania, historię symulacji) w localStorage przeglądarki
5. THE Application SHALL mieć interfejs w języku polskim (etykiety, komunikaty) z terminami technicznymi w języku angielskim (stacking filter, load, CPT)
6. THE Application SHALL stosować konwencje UI z istniejącego `dea-report/`: karty (cards), formularze, przyciski, kolory statusów (zielony=#27ae60, żółty=#f39c12, czerwony=#e74c3c)

### Requirement 13: MCP Integration Layer — warstwa komunikacji z MCP serverami

**User Story:** Jako developer chcę aby aplikacja miała wydzieloną warstwę komunikacji z MCP, aby łatwo podmieniać źródła danych i testować z danymi mock.

#### Acceptance Criteria

1. THE Application SHALL mieć moduł `mcp-client.js` odpowiedzialny za komunikację z MCP serverami (SSP, STEM, Foresight, Vinyaas)
2. WHEN MCP server jest niedostępny, THE Application SHALL umożliwiać ręczne wklejenie danych JSON (fallback mode) — analogicznie do trybu CSV w dea-report
3. THE Application SHALL logować wszystkie wywołania MCP (tool name, arguments, response time, status) w konsoli przeglądarki
4. IF żaden MCP server nie jest dostępny, THEN THE Application SHALL działać w trybie offline z danymi z localStorage (ostatni znany stan) lub z ręcznie wklejonymi danymi
5. THE Application SHALL mieć konfigurowalny timeout dla wywołań MCP (domyślnie: 30 sekund)


### Requirement 14: Simulation History — historia symulacji

**User Story:** Jako operator site'u chcę aby system zapisywał historię przeprowadzonych symulacji, abym mógł wrócić do wcześniejszych scenariuszy i porównać wyniki.

#### Acceptance Criteria

1. WHEN operator przeprowadza symulację, THE Simulator SHALL zapisać ją w localStorage z: timestamp, lista dodanych/usuniętych kierunków, wynik (PASS/FAIL), szczegóły naruszeń
2. THE Simulator SHALL wyświetlić listę ostatnich 20 symulacji w panelu historii z możliwością załadowania dowolnej symulacji
3. WHEN operator ładuje symulację z historii, THE Simulator SHALL przywrócić stan symulacji (dodane kierunki) i ponownie obliczyć wynik na podstawie aktualnych danych
4. THE Simulator SHALL umożliwiać usunięcie pojedynczej symulacji z historii lub wyczyszczenie całej historii

### Requirement 15: Direction Estimation — szacowanie wymagań nowego kierunku

**User Story:** Jako operator site'u chcę aby system szacował ile loadów, CPT i chutów wymaga nowy kierunek, aby symulacja była realistyczna nawet bez pełnych danych.

#### Acceptance Criteria

1. WHEN operator dodaje kierunek do symulacji, THE Simulator SHALL umożliwiać ręczne podanie: liczby loadów, liczby CPT, liczby wymaganych chutów
2. IF operator nie poda ręcznych wartości, THEN THE Simulator SHALL użyć wartości domyślnych: 1 load, 1 CPT, 2 chuty (konfigurowalne w Constraint_Config)
3. WHEN kierunek istnieje w danych SSP (historyczne loady), THE Simulator SHALL zaproponować wartości na podstawie danych historycznych: średnia liczba loadów/dzień, typowa liczba CPT
4. THE Simulator SHALL wyświetlić formularz z polami: kierunek (z wyszukiwarki), godzina startu, godzina końca, liczba loadów, liczba CPT, liczba chutów — z możliwością edycji każdego pola

### Requirement 16: Multi-Day View — widok wielodniowy

**User Story:** Jako operator site'u chcę widzieć stan ograniczeń na kilka dni do przodu, aby planować wdrożenie nowych kierunków z wyprzedzeniem.

#### Acceptance Criteria

1. THE Dashboard SHALL umożliwiać przełączanie widoku: 1 dzień (szczegółowy, godzinowy) lub 3 dni (kompaktowy, 4-godzinne bloki)
2. WHEN widok 3-dniowy jest aktywny, THE Dashboard SHALL wyświetlić zagregowane metryki per 4-godzinny blok: max loadów, max CPT, max chutów w bloku
3. THE Dashboard SHALL kolorować bloki 3-dniowe zgodnie z regułami z Requirement 3 (zielony/żółty/czerwony)
4. WHEN operator klika na blok w widoku 3-dniowym, THE Dashboard SHALL przełączyć się na widok 1-dniowy dla wybranego dnia

### Requirement 17: Data Export — eksport danych do analizy

**User Story:** Jako operator site'u chcę eksportować dane z dashboardu i symulacji, aby móc je analizować w Excelu lub przekazać managementowi.

#### Acceptance Criteria

1. THE Dashboard SHALL umożliwiać eksport aktualnego stanu (metryki per godzina) jako CSV
2. THE Simulator SHALL umożliwiać eksport wyników symulacji (stan bazowy + symulowany) jako CSV
3. THE Direction_Name_Map SHALL umożliwiać eksport pełnej mapy kierunków jako JSON i CSV
4. WHEN eksport jest generowany, THE Application SHALL zawrzeć w nazwie pliku: datę, typ eksportu i site code (np. `KTW3_constraints_2025-07-15.csv`)

### Requirement 18: Visual Constraint Gauges — wizualne wskaźniki ograniczeń

**User Story:** Jako operator site'u chcę widzieć wizualne wskaźniki (gauge/progress bar) pokazujące aktualny stan vs limit dla każdego ograniczenia, aby na pierwszy rzut oka ocenić sytuację.

#### Acceptance Criteria

1. THE Dashboard SHALL wyświetlić dla każdego ograniczenia (loads/h, CPT/h, chutes) wskaźnik typu progress bar z: aktualną wartością, limitem, procentem wykorzystania
2. WHEN wskaźnik jest poniżej 80%, THE Dashboard SHALL kolorować go na zielono (#27ae60)
3. WHEN wskaźnik jest w zakresie 80-100%, THE Dashboard SHALL kolorować go na żółto (#f39c12)
4. WHEN wskaźnik przekracza 100%, THE Dashboard SHALL kolorować go na czerwono (#e74c3c) z animacją pulsowania
5. THE Dashboard SHALL wyświetlić wskaźniki w górnej części strony (summary bar) widocznej bez scrollowania
6. WHEN symulacja jest aktywna, THE Dashboard SHALL wyświetlić obok wskaźnika rzeczywistego dodatkowy wskaźnik symulowany z oznaczeniem "(sim)"

### Requirement 19: Direction Alert Detection — wykrywanie nowych kierunków

**User Story:** Jako operator site'u chcę aby system wykrywał nowe kierunki pojawiające się w SSP lub STEM, które nie istnieją w Direction_Name_Map, aby szybko reagować na zmiany.

#### Acceptance Criteria

1. WHEN Dashboard odświeża dane z SSP i STEM, THE Dashboard SHALL porównać znalezione kierunki z Direction_Name_Map
2. IF nowy kierunek (route w SSP lub stacking filter w STEM) nie istnieje w Direction_Name_Map, THEN THE Dashboard SHALL wyświetlić alert: "Nowy kierunek wykryty: [nazwa] z [źródło] — dodaj mapowanie"
3. THE Dashboard SHALL wyświetlić listę nowych/niezmapowanych kierunków w dedykowanym panelu "Alerty" z przyciskiem "Dodaj do mapy"
4. WHEN operator klika "Dodaj do mapy", THE Direction_Name_Map SHALL otworzyć formularz dodawania z wstępnie wypełnioną nazwą z systemu źródłowego

### Requirement 20: Constraint Config Presets — predefiniowane zestawy ograniczeń

**User Story:** Jako operator site'u chcę mieć predefiniowane zestawy ograniczeń (np. "dzień normalny", "peak day", "weekend"), aby szybko przełączać się między konfiguracjami.

#### Acceptance Criteria

1. THE Constraint_Config SHALL umożliwiać zapisanie aktualnej konfiguracji jako preset z nazwą (np. "Normal Day", "Peak", "Weekend")
2. WHEN operator wybiera preset z listy, THE Constraint_Config SHALL załadować zapisane wartości i zastosować je natychmiast
3. THE Constraint_Config SHALL przechowywać co najmniej 10 presetów w localStorage
4. THE Constraint_Config SHALL umożliwiać usunięcie i edycję istniejących presetów
5. WHEN aplikacja uruchamia się, THE Constraint_Config SHALL załadować ostatnio używany preset lub wartości domyślne jeśli brak presetów


### Requirement 21: QuickSight MCP Bridge — automatyczne pobieranie constraintów z QuickSight

**User Story:** Jako operator site'u chcę aby system automatycznie pobierał constrainty operacyjne (max loads/h, max CPT/h, max chutów) z dashboardu QuickSight, aby nie musieć ręcznie przepisywać wartości i mieć pewność że konfiguracja jest aktualna.

#### Acceptance Criteria

1. THE Application SHALL komunikować się z QuickSight przez dedykowany MCP bridge (QuickSight_MCP_Bridge) do pobierania danych z dashboardów constraintów
2. WHEN operator klika "Pobierz constrainty z QuickSight", THE Constraint_Config SHALL wywołać QuickSight_MCP_Bridge i pobrać aktualne wartości: max_loads_per_hour, max_cpts_per_hour, max_chutes_in_use
3. THE Constraint_Config SHALL wyświetlić pobrane wartości z QuickSight obok aktualnych wartości w configu, aby operator mógł porównać i zaakceptować zmiany
4. WHEN operator akceptuje wartości z QuickSight, THE Constraint_Config SHALL zaktualizować config i zastosować nowe wartości we wszystkich walidacjach
5. IF QuickSight_MCP_Bridge jest niedostępny, THEN THE Constraint_Config SHALL wyświetlić ostrzeżenie "QuickSight niedostępny — używam lokalnych wartości" i kontynuować z wartościami z localStorage
6. THE QuickSight_MCP_Bridge SHALL być zbudowany jako osobny MCP server (Python, wzorzec Session Bridge) z autentykacją przez cookies przeglądarki
7. THE Application SHALL logować timestamp ostatniego pobrania constraintów z QuickSight, aby operator wiedział jak aktualne są dane


### Requirement 22: SKEDS MCP Bridge — automatyczne pobieranie harmonogramu kierunków ze SKEDS

**User Story:** Jako operator site'u chcę aby system automatycznie pobierał harmonogram nowych kierunków ze SKEDS, aby widzieć jakie kierunki są planowane i automatycznie zasilać symulator danymi.

#### Acceptance Criteria

1. THE Application SHALL komunikować się ze SKEDS przez dedykowany MCP bridge (SKEDS_MCP_Bridge) do pobierania harmonogramu kierunków
2. WHEN operator klika "Pobierz ze SKEDS", THE Dashboard SHALL wywołać SKEDS_MCP_Bridge i pobrać listę planowanych kierunków z: nazwą kierunku (SKEDS), datą/godziną startu, datą/godziną końca, liczbą planowanych loadów
3. THE Dashboard SHALL wyświetlić pobrane kierunki ze SKEDS w dedykowanym panelu "Harmonogram SKEDS" z oznaczeniem statusu: nowy (nie istnieje w Direction_Name_Map), zmapowany (ma mapowanie), aktywny (już w SSP/STEM)
4. WHEN kierunek ze SKEDS nie istnieje w Direction_Name_Map, THE Dashboard SHALL automatycznie utworzyć wpis z wypełnionym polem skeds_name i oznaczyć jako "unmapped — wymaga mapowania"
5. THE Simulator SHALL umożliwiać jednoklikowe dodanie kierunku ze SKEDS do symulacji — z automatycznym wypełnieniem godziny i szacowanej liczby loadów na podstawie danych SKEDS
6. IF SKEDS_MCP_Bridge jest niedostępny, THEN THE Dashboard SHALL wyświetlić ostrzeżenie "SKEDS niedostępny" i umożliwić ręczne wprowadzenie harmonogramu kierunków
7. THE SKEDS_MCP_Bridge SHALL być zbudowany jako osobny MCP server (Python, wzorzec Session Bridge) z autentykacją przez cookies przeglądarki
8. WHEN dane ze SKEDS zawierają kierunek z nazwą różniącą się od nazwy w SSP, THE Dashboard SHALL wyświetlić alert z sugestią mapowania: "Kierunek SKEDS '[nazwa]' — przypisz do kierunku SSP"
