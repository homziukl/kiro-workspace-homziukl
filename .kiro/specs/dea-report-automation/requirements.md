# Requirements Document — DEA Report Automation

## Wprowadzenie

System automatyzacji generowania tygodniowego raportu DEA (Delivery Excellence Analysis) dla regionu EU11. Raport DEA mierzy jakość dostarczania przesyłek w jednostkach BPS (Basis Points) w podziale na Pre-SLAM i Post-SLAM, per FC (Fulfillment Center). Obecnie raport jest przygotowywany ręcznie w Excelu z danymi pobieranymi ze Skynet. Celem jest zastąpienie tego procesu web-skryptem, który automatycznie pobiera dane przez MCP Bridge do Skynet, przetwarza je i generuje gotowy raport.

## Słownik (Glossary)

- **DEA_System**: Główny system web-skryptowy automatyzujący generowanie raportu DEA
- **Skynet_Bridge**: Komponent MCP Bridge odpowiedzialny za pobieranie danych z portalu Skynet (skynet.amazon.dev)
- **Data_Fetcher**: Moduł pobierający surowe dane CSV z raportów Skynet DEA Overview
- **Data_Processor**: Moduł przetwarzający surowe dane Skynet do formatu raportowego (obliczenia BPS, pivoty, porównania WoW/YoY)
- **Report_Generator**: Moduł generujący końcowy raport DEA w formacie HTML/email
- **BPS**: Basis Points — jednostka miary jakości dostarczania (1 BPS = 0.01%)
- **Pre-SLAM**: Metryka obejmująca IB Excellence (Inbound) + OB Excellence (Outbound) — mierzy jakość procesów przed etapem SLAM
- **Post-SLAM**: Metryka Ship Excellence — mierzy jakość procesów po etapie SLAM (wysyłka)
- **Total_FC**: Suma Pre-SLAM + Post-SLAM dla danego FC
- **WoW**: Week-over-Week — porównanie tydzień do tygodnia
- **YoY**: Year-over-Year — porównanie rok do roku
- **YTD**: Year-to-Date — wynik od początku roku do bieżącego tygodnia
- **5WKs**: Średnia z ostatnich 5 tygodni
- **FC**: Fulfillment Center — magazyn realizujący zamówienia (BRQ2, KTW3, KTW5, LCJ2, POZ1, POZ2, PRG2, SZZ1, WRO2)
- **IOS_Split**: Podział danych Skynet na kategorie: IB Excellence, OB Excellence, Ship Excellence
- **PSDC**: Post-SLAM Defect Compliance — metryka zgodności defektów po SLAM
- **RTT**: Regional RTT Commenting Compliance — metryka zgodności komentowania
- **VAST**: VAST Alerts — alerty jakościowe z systemu VAST
- **DACS**: DACS Compliance — metryka zgodności DACS
- **Stage_Audit**: Audyt kontenerów/palet na etapie stage
- **WBR_Template**: Szablon Weekly Business Review zawierający zagregowane dane DEA
- **Miss_Categorization**: Klasyfikacja przyczyn przekroczenia targetów (Pre-SLAM, Late SLAM, Late Stow, Non-Reactive Transfers, Post-SLAM, FC Rolled Freight, VPM, FC Missort)

## Wymagania

### Requirement 1: Pobieranie danych z Skynet przez MCP Bridge

**User Story:** Jako analityk DEA, chcę automatycznie pobierać dane z portalu Skynet, aby nie musieć ręcznie kopiować CSV do Excela.

#### Acceptance Criteria

1. WHEN użytkownik uruchomi generowanie raportu dla danego tygodnia, THE Skynet_Bridge SHALL nawiązać sesję z portalem skynet.amazon.dev wykorzystując aktywne cookies/sesję użytkownika
2. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać raport "Weekly Post Slam Per FC in BPS" dla bieżącego roku z parametrami: Time Granularity = Weekly, Region = EU11, PDD Start Date = początek roku, PDD End Date = koniec tygodnia raportowego
3. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać raport "YTD Post Slam Per FC in BPS" dla poprzedniego roku z parametrami: Time Granularity = Yearly, Region = EU11
4. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać raport "YTD Post Slam Per FC in BPS" dla bieżącego roku z parametrami: Time Granularity = Yearly, Region = EU11
5. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać raport "Last 5 WKS" z parametrami: Time Granularity = Weekly, Region = EU11, zakres = 5 ostatnich tygodni
6. IF połączenie z Skynet nie powiedzie się, THEN THE Skynet_Bridge SHALL zwrócić komunikat błędu z opisem przyczyny i sugestią rozwiązania (np. odświeżenie sesji)
7. THE Data_Fetcher SHALL zapisać pobrane dane w formacie JSON z metadanymi (timestamp pobrania, tydzień raportowy, źródło raportu)

### Requirement 2: Przetwarzanie danych DEA

**User Story:** Jako analityk DEA, chcę aby system automatycznie obliczał wszystkie metryki BPS, aby uniknąć błędów ręcznych obliczeń.

#### Acceptance Criteria

1. WHEN surowe dane Skynet są dostępne, THE Data_Processor SHALL obliczyć Pre-SLAM jako sumę IB Excellence + OB Excellence dla każdego FC i tygodnia
2. WHEN surowe dane Skynet są dostępne, THE Data_Processor SHALL obliczyć Post-SLAM jako wartość Ship Excellence dla każdego FC i tygodnia
3. WHEN surowe dane Skynet są dostępne, THE Data_Processor SHALL obliczyć Total FC jako sumę Pre-SLAM + Post-SLAM dla każdego FC
4. WHEN dane z bieżącego i poprzedniego tygodnia są dostępne, THE Data_Processor SHALL obliczyć WoW delta w BPS (wartość bieżącego tygodnia minus wartość poprzedniego tygodnia)
5. WHEN dane z bieżącego roku i poprzedniego roku dla tego samego tygodnia są dostępne, THE Data_Processor SHALL obliczyć YoY delta w BPS oraz YoY delta procentowe
6. WHEN dane YTD z bieżącego i poprzedniego roku są dostępne, THE Data_Processor SHALL obliczyć YTD delta w BPS oraz YTD delta procentowe
7. WHEN dane z ostatnich 5 tygodni są dostępne, THE Data_Processor SHALL obliczyć średnią 5WKs dla każdego FC
8. THE Data_Processor SHALL wygenerować zagregowane wyniki dla całego regionu EU11 (średnia ważona lub suma, zgodnie z metodologią Skynet)

### Requirement 3: Generowanie tabeli WBR Template

**User Story:** Jako analityk DEA, chcę otrzymać gotową tabelę WBR z danymi per FC, aby móc ją bezpośrednio wykorzystać w raporcie.

#### Acceptance Criteria

1. WHEN przetworzone dane są dostępne, THE Report_Generator SHALL wygenerować tabelę WBR zawierającą kolumny: FC, Pre-SLAM (WK, 4WKs), Post-SLAM (WK, 4WKs), Total (WK, 4WKs), YTD
2. WHEN przetworzone dane są dostępne, THE Report_Generator SHALL wygenerować sekcję "Post SLAM DEA Performance" z kolumnami: FC, WK (wartość), WoW bps, 5WKs, YoY WK (wartość poprzedniego roku), YoY bps, YoY %, YTD (poprzedni rok), YTD (bieżący rok), YTD bps, YTD %
3. WHEN przetworzone dane są dostępne, THE Report_Generator SHALL wygenerować sekcję "Pre SLAM DEA Performance" z identyczną strukturą kolumn jak Post SLAM
4. THE Report_Generator SHALL wyświetlić dane dla wszystkich 9 FC regionu EU11: BRQ2, KTW3, KTW5, LCJ2, POZ1, POZ2, PRG2, SZZ1, WRO2
5. THE Report_Generator SHALL wyświetlić wiersz podsumowujący dla całego regionu EU11 na górze każdej tabeli

### Requirement 4: Generowanie raportu email

**User Story:** Jako analityk DEA, chcę otrzymać gotowy raport w formacie email z tabelami i narracją, aby móc go wysłać do stakeholderów.

#### Acceptance Criteria

1. WHEN wszystkie dane są przetworzone, THE Report_Generator SHALL wygenerować raport HTML zawierający sekcję "PERFORMANCE OVERVIEW" z tabelami Pre-SLAM i Post-SLAM
2. WHEN raport jest generowany, THE Report_Generator SHALL zawrzeć sekcję "Highlights" z automatycznie wykrytymi pozytywnymi wynikami (np. ranking EU11 w EU, FC w top 10)
3. WHEN raport jest generowany, THE Report_Generator SHALL zawrzeć sekcję "Lowlights" z automatycznie wykrytymi FC przekraczającymi wewnętrzne targety
4. WHEN raport jest generowany, THE Report_Generator SHALL zawrzeć sekcję "Miss Categorization" z szablonem do uzupełnienia przez użytkownika (kategorie: Pre-SLAM/Late SLAM, Late Stow, Non-Reactive Transfers, Post-SLAM/FC Rolled Freight, VPM, FC Missort)
5. THE Report_Generator SHALL sformatować raport zgodnie z szablonem email DEA Weekly Report (tytuł: "EU11 DEA Weekly Report – WK{numer}")
6. THE Report_Generator SHALL umożliwić kopiowanie raportu HTML do schowka w celu wklejenia do klienta email

### Requirement 5: Pobieranie danych compliance (PSDC, Stage Audit, RTT, VAST, DACS)

**User Story:** Jako analityk DEA, chcę automatycznie pobierać dane compliance ze Skynet, aby uzupełnić raport DEA Call.

#### Acceptance Criteria

1. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać dane PSDC Compliance dla regionu EU11 i tygodnia raportowego (wartości procentowe per site)
2. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać dane Stage Audit (Containers Audited and Findings per site) dla regionu EU11 i tygodnia raportowego
3. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać dane Regional RTT Commenting Compliance dla regionu EU11 i tygodnia raportowego
4. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać dane VAST Alerts per region dla regionu EU11 i tygodnia raportowego
5. WHEN sesja z Skynet jest aktywna, THE Data_Fetcher SHALL pobrać dane DACS Compliance dla regionu EU11 i tygodnia raportowego
6. IF którykolwiek z raportów compliance nie jest dostępny, THEN THE Data_Fetcher SHALL oznaczyć brakujące dane i kontynuować generowanie raportu z dostępnymi danymi

### Requirement 6: Konfiguracja i parametryzacja

**User Story:** Jako analityk DEA, chcę móc skonfigurować parametry raportu (region, tydzień, rok), aby generować raporty dla różnych okresów.

#### Acceptance Criteria

1. THE DEA_System SHALL umożliwić użytkownikowi wybór tygodnia raportowego (np. WK14) i roku (np. 2026)
2. THE DEA_System SHALL automatycznie obliczyć daty PDD Start/End na podstawie wybranego tygodnia i roku
3. THE DEA_System SHALL domyślnie ustawić region na EU11
4. WHERE użytkownik chce zmienić region, THE DEA_System SHALL umożliwić wybór innego regionu
5. THE DEA_System SHALL przechowywać listę FC dla danego regionu (EU11: BRQ2, KTW3, KTW5, LCJ2, POZ1, POZ2, PRG2, SZZ1, WRO2)
6. THE DEA_System SHALL umożliwić konfigurację wewnętrznych targetów BPS dla Pre-SLAM i Post-SLAM

### Requirement 7: Interfejs użytkownika web

**User Story:** Jako analityk DEA, chcę mieć prosty interfejs webowy do uruchamiania generowania raportu i przeglądania wyników.

#### Acceptance Criteria

1. THE DEA_System SHALL udostępnić interfejs webowy (HTML/JS) do konfiguracji i uruchamiania generowania raportu
2. WHEN użytkownik kliknie przycisk generowania, THE DEA_System SHALL wyświetlić postęp pobierania danych (etap: Skynet Weekly, Skynet YTD, Skynet 5WKs, Compliance)
3. WHEN generowanie zakończy się pomyślnie, THE DEA_System SHALL wyświetlić podgląd raportu w formacie HTML
4. THE DEA_System SHALL udostępnić przycisk "Kopiuj do schowka" umożliwiający skopiowanie raportu HTML
5. IF generowanie zakończy się błędem, THEN THE DEA_System SHALL wyświetlić czytelny komunikat błędu z informacją o etapie, na którym wystąpił problem

### Requirement 8: Walidacja i spójność danych

**User Story:** Jako analityk DEA, chcę mieć pewność że dane w raporcie są poprawne i spójne, aby uniknąć wysyłania błędnych informacji.

#### Acceptance Criteria

1. WHEN dane są pobrane z Skynet, THE Data_Processor SHALL zweryfikować że dane zawierają wpisy dla wszystkich 9 FC regionu EU11
2. WHEN dane są pobrane z Skynet, THE Data_Processor SHALL zweryfikować że wartości BPS mieszczą się w zakresie 0-1000 BPS
3. IF brakuje danych dla któregokolwiek FC, THEN THE Data_Processor SHALL oznaczyć brakujące dane w raporcie i wyświetlić ostrzeżenie
4. WHEN obliczenia WoW/YoY/YTD są wykonane, THE Data_Processor SHALL zweryfikować spójność sum (Pre-SLAM + Post-SLAM = Total FC) z tolerancją zaokrąglenia 0.01 BPS
5. THE Data_Processor SHALL zachować precyzję obliczeń do minimum 6 miejsc po przecinku (zgodnie z formatem danych Skynet)
