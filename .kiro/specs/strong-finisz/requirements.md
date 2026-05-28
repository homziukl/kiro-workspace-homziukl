# Requirements Document — Strong Finisz

## Introduction

Strong Finisz to analityczny dashboard w formie Tampermonkey userscript, który monitoruje i porównuje wydajność (TPH — Throughput Per Hour) w fulfillment center w perspektywie "strong finish" — czyli czy operatorzy i zmiany kończą zmianę mocno (utrzymują lub zwiększają tempo w ostatnich 15 minutach), czy słabną. Dashboard pokrywa trzy procesy sortacji (AFE, P2R, Pick RF) i udostępnia cztery horyzonty czasowe (intraday, daily, weekly, monthly) oraz wiele perspektyw breakdown (proces, zmiana, osoba, manager).

Kluczowa metryka: porównanie TPH z ostatnich 15 minut vs TPH dla całej zmiany. Różnica (delta TPH15m − TPHshift) klasyfikuje wynik jako GREEN (mocne zakończenie), YELLOW (neutralne) lub RED (słabnące tempo).

Skrypt wykorzystuje istniejący mechanizm session-based fetching z FCLM Portal (taki sam jak w referencyjnym projekcie `projekt p2r/P2R Skrypt Rainbow V2.9.txt`) — cała autoryzacja odbywa się przez istniejącą sesję przeglądarki (SSO), bez dodatkowych credentials.

Dane pozostają lokalnie w przeglądarce (GM_setValue, pamięć runtime) — brak eksportu na serwery zewnętrzne, zgodnie z podejściem opisanym w `projekt p2r/P2R-Privacy-Policy-Assessment.md`.

## Glossary

- **Strong_Finish_Dashboard**: Cały userscript jako system (dashboard, fetcher, renderer, storage).
- **Data_Fetcher**: Moduł odpowiedzialny za pobieranie danych z FCLM Portal przez sesję przeglądarki.
- **Session_Manager**: Moduł wykrywający wygaśnięcie sesji FCLM (odpowiedzi 401/403) i prezentujący użytkownikowi banner z prośbą o ponowne zalogowanie.
- **TPH_Calculator**: Moduł obliczający TPH dla okna 15-minutowego i dla całej zmiany.
- **Shift_Aggregator**: Moduł agregujący dane per zmiana (dzień/noc) z surowych rekordów operatorów.
- **Manager_Aggregator**: Moduł grupujący operatorów pod ich managerów (na podstawie rosteru FCLM).
- **Date_Selector**: Komponent UI pozwalający wybrać dowolną datę w oknie od −90 dni do dnia bieżącego.
- **Time_Horizon_Selector**: Komponent UI pozwalający wybrać horyzont: Intraday / Daily / Weekly / Monthly.
- **Process_Selector**: Komponent UI pozwalający wybrać proces: AFE / P2R / Pick_RF.
- **Dashboard_Renderer**: Moduł renderujący widoki per horyzont i per proces.
- **Heatmap_Renderer**: Moduł kolorujący komórki RED/YELLOW/GREEN według reguł delta TPH.
- **Local_Storage**: Przestrzeń GM_setValue/GM_getValue + runtime memory, bez zewnętrznych serwerów.
- **TPH**: Throughput Per Hour — liczba jednostek przetworzonych na godzinę.
- **TPH15m**: TPH wyliczone wyłącznie z okna ostatnich 15 minut pracy operatora lub zmiany.
- **TPHshift**: TPH wyliczone z całej dotychczasowej pracy w ramach zmiany (od początku zmiany do momentu obliczenia).
- **Delta_TPH**: Różnica `TPH15m − TPHshift`. Dodatnia wartość = mocne zakończenie.
- **Delta_TPH_Pct**: Różnica procentowa `(TPH15m − TPHshift) / TPHshift × 100`.
- **Strong_Finish_Status**: Klasyfikacja: GREEN (Delta_TPH_Pct ≥ +5%), YELLOW (−5% < Delta_TPH_Pct < +5%), RED (Delta_TPH_Pct ≤ −5%).
- **Shift**: Zmiana (day/night) zdefiniowana godzinami początku i końca per FC.
- **Process**: Jeden z trzech procesów: AFE (Amazon Fulfillment Engine), P2R (Pick to Rebin), Pick_RF (Pick Radio Frequency).
- **Path**: Pojedyncza ścieżka aktywności w ramach procesu (function ID w FCLM). Mapa ścieżek per proces (patrz Requirement 3 i 32):
  - AFE: `Induct` (fn `4300034944`), `Chuting` (fn `4300008648`), `Rebin` (fn `4300034935`)
  - P2R: `Pack Multis` (fn `4300018879`), `Pick P2R` (fn `4300008655`)
  - Pick_RF: `RF Pick` (fn `4300000184`) — używa tego samego endpointu FCLM co Pick P2R (`processId=1002991`), filtrowane na etapie parsowania po function ID.
- **Path_Breakdown**: Dekompozycja metryk procesu na poszczególne ścieżki (drilldown z sumarycznego widoku procesu).
- **Manager**: Bezpośredni przełożony operatora (supervisorLogin z rosteru FCLM).
- **Associate**: Operator (L1–L3) wykonujący proces.
- **Historical_Window**: Okno 90 dni wstecz od dnia dzisiejszego — maksymalny zakres historyczny dostępny z FCLM.
- **FCLM**: Fulfillment Center Labor Management (`fclm-portal.amazon.com`) — źródło danych o wydajności i rosterze.
- **Session_Bridge_Pattern**: Wzorzec integracji z chronionymi endpointami Amazon przez cookies aktywnej sesji użytkownika (używany w projekcie P2R).
- **Notification_Channel**: Kanał powiadomień desktop (Web Notifications API) używany do alertowania o krytycznych statusach Strong Finish (patrz Requirement 40).
- **Yearly_Archive**: Lokalne rolling archive zagregowanych dziennych wyników przechowywane w Local_Storage (`STRONG_FINISH_ARCHIVE_<FC>`), pozwalające obejść 90-dniowy limit FCLM dla widoku YTD (patrz Requirement 41). Zawiera tylko poziom shift × proces × ścieżka, BEZ danych per osoba.
- **Anomaly_Classifier**: Moduł klasyfikujący dni/zmiany jako anomalie statystyczne na bazie z-score liczonego z 28-dniowego okna historycznego (patrz Requirement 42).
- **Rolling_Window**: Okno historyczne (domyślnie 28 dni) używane przez Anomaly_Classifier do wyliczania μ i σ referencyjnych.
- **Z_Score**: Znormalizowana odległość obserwowanej wartości od średniej, wyrażona w odchyleniach standardowych: `z = (x − μ) / σ`. Wartości `|z| ≥ 2` traktowane jako anomalie (próg konfigurowalny).

---

## Requirements

### Requirement 1: Instalacja i uruchomienie skryptu

**User Story:** Jako Area Manager chcę zainstalować userscript w Tampermonkey i uruchomić go na FCLM Portal bez konfiguracji, żeby natychmiast widzieć dashboard Strong Finisz.

#### Acceptance Criteria

1. WHEN użytkownik otwiera stronę pasującą do `https://fclm-portal.amazon.com/*`, THE Strong_Finish_Dashboard SHALL załadować się automatycznie w trybie `document-idle`.
2. THE Strong_Finish_Dashboard SHALL być dostarczony jako pojedynczy plik userscript JavaScript w folderze `Strong Finisz/` w katalogu głównym workspace.
3. THE Strong_Finish_Dashboard SHALL deklarować wymagane uprawnienia Tampermonkey: `GM_addStyle`, `GM_xmlhttpRequest`, `GM_getValue`, `GM_setValue`, oraz dyrektywę `@connect fclm-portal.amazon.com`.
4. WHEN skrypt uruchamia się pierwszy raz na danym FC, THE Strong_Finish_Dashboard SHALL wykryć kod FC z URL lub z zapisanej konfiguracji użytkownika, a w razie braku użyć fallbacku `KTW3`.
5. IF skrypt nie wykryje żadnej aktywnej sesji FCLM (brak cookies), THEN THE Session_Manager SHALL wyświetlić banner z komunikatem w języku polskim informującym o konieczności zalogowania do FCLM Portal.

---

### Requirement 2: Pobieranie danych z FCLM (Session Bridge)

**User Story:** Jako Area Manager chcę, żeby dashboard pobierał dane wydajności z FCLM Portal używając mojej aktywnej sesji przeglądarki, żeby nie musieć podawać żadnych dodatkowych credentials.

#### Acceptance Criteria

1. THE Data_Fetcher SHALL używać `GM_xmlhttpRequest` z opcją `withCredentials: true`, żeby korzystać z cookies aktywnej sesji użytkownika na domenie `fclm-portal.amazon.com`.
2. THE Data_Fetcher SHALL implementować wzorzec Session_Bridge_Pattern zgodny z implementacją w pliku referencyjnym `projekt p2r/P2R Skrypt Rainbow V2.9.txt` (funkcje fetchRoster, fetchUPHData, fetchTPHData).
3. WHEN odpowiedź FCLM zwraca kod HTTP 401 lub 403, THE Session_Manager SHALL wyświetlić czerwony banner "Sesja FCLM wygasła — zaloguj się ponownie w FCLM Portal, a następnie odśwież tę stronę" z przyciskiem otwierającym FCLM Portal w nowej karcie.
4. WHEN odpowiedź FCLM zwraca kod HTTP 5xx, THE Data_Fetcher SHALL wykonać ponowienie z exponential backoff (1s, 2s, 4s) maksymalnie 3 razy, a po wyczerpaniu prób pokazać pomarańczowy banner z komunikatem "FCLM tymczasowo niedostępny — spróbuję ponownie za 60 sekund".
5. THE Data_Fetcher SHALL buforować odpowiedzi roster w Local_Storage przez 3600 sekund (1 godzina) oraz odpowiedzi TPH/UPH przez 300 sekund (5 minut), kluczując cache po FC, dacie i procesie.
6. WHERE użytkownik zmienia wybrany FC w UI, THE Data_Fetcher SHALL wyczyścić cache runtime i wymusić świeży fetch wszystkich danych dla nowego FC.

---

### Requirement 3: Wybór procesu (AFE / P2R / Pick RF) i mapowanie ścieżek

**User Story:** Jako Area Manager chcę przełączać się między trzema procesami (AFE, P2R, Pick RF) w tym samym dashboardzie, żeby analizować wydajność każdego procesu oddzielnie — a każdy proces agreguje swoje specyficzne ścieżki (function IDs w FCLM).

#### Acceptance Criteria

1. THE Process_Selector SHALL prezentować trzy przyciski: `AFE`, `P2R`, `Pick RF` w nagłówku dashboardu.
2. WHEN użytkownik klika jeden z przycisków procesu, THE Dashboard_Renderer SHALL załadować dane wyłącznie dla wybranego procesu i przerysować wszystkie widoki dla tego procesu.
3. THE Process_Selector SHALL zapisywać ostatnio wybrany proces w Local_Storage pod kluczem `STRONG_FINISH_PROCESS_<FC>` i przywracać go przy następnym uruchomieniu.
4. THE Strong_Finish_Dashboard SHALL utrzymywać statyczną mapę ścieżek (function IDs) per proces:
   - AFE: `Induct`, `Chuting`, `Rebin` (function IDs odczytywane z konfiguracji zgodnie ze wzorcem referencyjnego skryptu P2R).
   - P2R: `Pack Multis`, `Pick P2R` (function IDs zgodne z referencyjnym skryptem P2R).
   - Pick RF: `RF Pick` z function ID `4300000184` (ścieżka nieobecna w projekcie P2R — wymaga osobnej konfiguracji endpointu, patrz Requirement 32).
5. THE Data_Fetcher SHALL pobierać dane dla WSZYSTKICH ścieżek należących do wybranego procesu w jednym cyklu fetch (jeden fetch per ścieżka, wyniki zsumowane do poziomu procesu oraz zachowane per ścieżka dla drilldown).
6. WHERE wybrany proces nie ma danych dla wybranej daty (wszystkie ścieżki puste), THE Dashboard_Renderer SHALL wyświetlić komunikat "Brak danych procesu <process> dla <data>" zamiast pustej tabeli.
7. WHERE tylko część ścieżek wybranego procesu ma dane (np. dla AFE `Induct` i `Chuting` mają dane, ale `Rebin` nie), THE Dashboard_Renderer SHALL pokazać w sekcji drilldown per ścieżka etykietę `Brak danych` dla brakujących ścieżek, nie blokując widoku sumarycznego.
8. THE Strong_Finish_Dashboard SHALL pozwalać w panelu konfiguracji na dodanie, usunięcie lub przemianowanie ścieżek per proces (override domyślnej mapy), zapisując zmiany w Local_Storage pod kluczem `STRONG_FINISH_PATHS_<FC>_<PROCESS>`.

---

### Requirement 4: Wybór horyzontu czasowego

**User Story:** Jako Ops Manager chcę przełączać widok między perspektywą intraday (bieżąca zmiana), dobową, tygodniową i miesięczną, żeby analizować "strong finish" w różnych skalach czasowych.

#### Acceptance Criteria

1. THE Time_Horizon_Selector SHALL prezentować cztery przyciski: `Intraday`, `Dzień`, `Tydzień`, `Miesiąc`.
2. WHEN użytkownik wybiera `Intraday`, THE Dashboard_Renderer SHALL pokazać widok bieżącej zmiany z breakdown per osoba (associate-level granularity).
3. WHEN użytkownik wybiera `Dzień`, THE Dashboard_Renderer SHALL pokazać agregację wyłącznie na poziomie zmian (day shift i night shift dla wybranej daty) BEZ breakdown per osoba.
4. WHEN użytkownik wybiera `Tydzień`, THE Dashboard_Renderer SHALL pokazać agregację na poziomie zmian dla 7 dni kończących się wybraną datą, z co najmniej jednym wierszem per (dzień, zmiana).
5. WHEN użytkownik wybiera `Miesiąc`, THE Dashboard_Renderer SHALL pokazać agregację na poziomie zmian dla 28–31 dni miesiąca kalendarzowego zawierającego wybraną datę, z co najmniej jednym wierszem per (dzień, zmiana).
6. IF użytkownik wybiera horyzont Dzień/Tydzień/Miesiąc, THEN THE Dashboard_Renderer SHALL NIE pokazywać breakdown per osoba (per-associate) — per-associate jest dostępny wyłącznie w horyzoncie Intraday.
7. THE Time_Horizon_Selector SHALL zapisywać ostatnio wybrany horyzont w Local_Storage i przywracać go przy następnym uruchomieniu.

---

### Requirement 5: Wybór daty i okno historyczne 90 dni

**User Story:** Jako Area Manager chcę wybrać dowolną datę z ostatnich 90 dni, żeby analizować "strong finish" wstecz i porównywać z bieżącą zmianą.

#### Acceptance Criteria

1. THE Date_Selector SHALL prezentować kontrolkę input typu `date` pozwalającą na wybór dowolnej daty w oknie od `today − 90 dni` do `today`.
2. WHEN użytkownik otwiera Date_Selector, THE Date_Selector SHALL domyślnie mieć ustawioną datę dnia dzisiejszego.
3. IF użytkownik spróbuje wybrać datę starszą niż `today − 90 dni`, THEN THE Date_Selector SHALL odrzucić wybór i wyświetlić komunikat "Dane dostępne maksymalnie 90 dni wstecz".
4. IF użytkownik spróbuje wybrać datę w przyszłości, THEN THE Date_Selector SHALL odrzucić wybór i wyświetlić komunikat "Nie można wybrać daty z przyszłości".
5. WHEN użytkownik zmienia wybraną datę, THE Data_Fetcher SHALL pobrać świeże dane dla nowej daty dla aktualnie wybranego procesu i horyzontu oraz przerysować wszystkie widoki.
6. IF dla wybranej daty FCLM zwraca pusty zestaw danych, THEN THE Dashboard_Renderer SHALL wyświetlić komunikat "Brak danych wydajności dla <data> w procesie <process>".
7. THE Date_Selector SHALL używać strefy czasowej FC (np. Europe/Warsaw dla KTW3) przy wyliczaniu granic "dzisiaj" i "90 dni wstecz".

---

### Requirement 6: Definicja zmian (day / night)

**User Story:** Jako Area Manager chcę, żeby dashboard poprawnie rozpoznawał zmianę dzienną i nocną zgodnie z definicją FC, żeby agregacje per zmiana były prawidłowe.

#### Acceptance Criteria

1. THE Shift_Aggregator SHALL definiować zmianę dzienną (`day`) jako okno `07:15–19:45` w strefie czasowej FC (wartość domyślna, konfigurowalna per FC).
2. THE Shift_Aggregator SHALL definiować zmianę nocną (`night`) jako okno `19:15–07:45` następnego dnia w strefie czasowej FC (wartość domyślna, konfigurowalna per FC).
3. WHEN rekord aktywności operatora ma timestamp w oknie zmiany nocnej przechodzącej przez północ, THE Shift_Aggregator SHALL przypisać go do zmiany nocnej zaczynającej się dnia poprzedniego, nie do zmiany dziennej dnia następnego.
4. THE Strong_Finish_Dashboard SHALL pozwalać na edycję granic zmian w panelu konfiguracji, zapisując je w Local_Storage per FC.
5. IF granice zmian day i night nachodzą na siebie, THEN THE Strong_Finish_Dashboard SHALL odrzucić konfigurację i wyświetlić komunikat "Granice zmian day i night nie mogą się nakładać".

---

### Requirement 7: Obliczanie TPH z okna 15 minut i z całej zmiany

**User Story:** Jako Area Manager chcę widzieć dla każdego operatora i każdej zmiany TPH z ostatnich 15 minut oraz TPH z całej zmiany, żeby ocenić czy praca kończy się mocno czy słabnie.

#### Acceptance Criteria

1. THE TPH_Calculator SHALL obliczać `TPH15m` jako liczbę jednostek przetworzonych w oknie `[now − 15 minut, now]` (dla intraday) lub `[shift_end − 15 minut, shift_end]` (dla horyzontów historycznych) podzieloną przez 0,25 godziny.
2. THE TPH_Calculator SHALL obliczać `TPHshift` jako liczbę jednostek przetworzonych w oknie `[shift_start, min(now, shift_end)]` podzieloną przez liczbę przepracowanych godzin w tym oknie.
3. THE TPH_Calculator SHALL obliczać `Delta_TPH = TPH15m − TPHshift` oraz `Delta_TPH_Pct = (TPH15m − TPHshift) / TPHshift × 100` dla każdego operatora i każdej zmiany.
4. IF `TPHshift` wynosi 0 LUB operator ma mniej niż 15 minut pracy w zmianie, THEN THE TPH_Calculator SHALL ustawić `Delta_TPH_Pct = null` i oznaczyć status jako `N/A` zamiast GREEN/YELLOW/RED.
5. THE TPH_Calculator SHALL zaokrąglać wartości TPH do liczby całkowitej przy wyświetlaniu, ale wewnętrznie utrzymywać precyzję zmiennoprzecinkową do obliczeń delta.
6. WHERE operator nie pojawia się w danych FCLM dla wybranej zmiany, THE TPH_Calculator SHALL pominąć tego operatora w agregacjach (nie traktować jako TPH=0).

---

### Requirement 8: Klasyfikacja Strong Finish (GREEN / YELLOW / RED)

**User Story:** Jako Ops Manager chcę widzieć kolorowy status Strong Finish dla każdej komórki (osoby, zmiany), żeby na pierwszy rzut oka identyfikować zmiany, które słabną.

#### Acceptance Criteria

1. WHEN `Delta_TPH_Pct ≥ +5`, THE Heatmap_Renderer SHALL pokolorować komórkę kolorem GREEN (`#27ae60`) i oznaczyć status jako "Strong Finish".
2. WHEN `−5 < Delta_TPH_Pct < +5`, THE Heatmap_Renderer SHALL pokolorować komórkę kolorem YELLOW (`#f39c12`) i oznaczyć status jako "Neutral".
3. WHEN `Delta_TPH_Pct ≤ −5`, THE Heatmap_Renderer SHALL pokolorować komórkę kolorem RED (`#e74c3c`) i oznaczyć status jako "Fading".
4. WHEN status jest `N/A` (za mało danych), THE Heatmap_Renderer SHALL pokolorować komórkę kolorem neutralnym (tło dashboardu, bez akcentu) i wyświetlić tekst `N/A`.
5. THE Strong_Finish_Dashboard SHALL pozwalać na edycję progów Delta_TPH_Pct (domyślnie ±5%) w panelu konfiguracji, zapisując je w Local_Storage.
6. IF próg GREEN jest mniejszy lub równy progowi RED, THEN THE Strong_Finish_Dashboard SHALL odrzucić konfigurację i wyświetlić komunikat "Próg GREEN musi być większy od progu RED".

---

### Requirement 9: Widok Intraday z breakdown per osoba

**User Story:** Jako Area Manager chcę widzieć w widoku intraday tabelę z każdym operatorem na bieżącej zmianie, jego TPH15m, TPHshift, Delta_TPH oraz statusem Strong Finish, żeby wiedzieć kogo motywować w ostatnich 15 minutach zmiany.

#### Acceptance Criteria

1. WHEN horyzont Intraday jest wybrany, THE Dashboard_Renderer SHALL wyświetlić tabelę z kolumnami: Login, Imię (+inicjał nazwiska), Manager, Shift, TPH15m, TPHshift, Delta_TPH, Delta_TPH_Pct, Status.
2. THE Dashboard_Renderer SHALL sortować tabelę domyślnie malejąco po Delta_TPH_Pct (najlepsi strong finishers na górze).
3. THE Dashboard_Renderer SHALL pozwalać na sortowanie po każdej kolumnie liczbowej (TPH15m, TPHshift, Delta_TPH, Delta_TPH_Pct) przez kliknięcie nagłówka kolumny.
4. THE Dashboard_Renderer SHALL odświeżać widok Intraday co 60 sekund dla bieżącej zmiany (real-time), a dla zmian historycznych (past dates) NIE odświeżać automatycznie.
5. THE Dashboard_Renderer SHALL pokazywać licznik "Aktywni operatorzy: N | GREEN: X | YELLOW: Y | RED: Z" nad tabelą.
6. WHERE liczba operatorów w tabeli przekracza 50, THE Dashboard_Renderer SHALL włączyć paginację (25 per strona) lub wirtualizację (scroll z renderem tylko widocznych wierszy).

---

### Requirement 10: Widok Daily (agregacja per zmiana)

**User Story:** Jako Ops Manager chcę widzieć dla wybranego dnia dwie karty (day shift, night shift) z zagregowanym TPH15m, TPHshift i Delta_TPH dla każdej zmiany, żeby porównać jak kończyła się zmiana dzienna vs nocna.

#### Acceptance Criteria

1. WHEN horyzont `Dzień` jest wybrany, THE Dashboard_Renderer SHALL wyświetlić dwie karty: `Zmiana dzienna` i `Zmiana nocna` dla wybranej daty.
2. THE Shift_Aggregator SHALL wyliczać `TPH15m` na zmianę jako sumę jednostek przetworzonych przez wszystkich operatorów w ostatnich 15 minutach zmiany, podzieloną przez 0,25 godziny (w perspektywie całej zmiany, nie per osoba).
3. THE Shift_Aggregator SHALL wyliczać `TPHshift` na zmianę jako sumę jednostek przetworzonych przez wszystkich operatorów w całej zmianie podzieloną przez ważoną liczbę przepracowanych godzin.
4. THE Dashboard_Renderer SHALL NIE pokazywać per-associate breakdown w widoku Daily.
5. THE Dashboard_Renderer SHALL pokazywać na każdej karcie zmiany: TPH15m, TPHshift, Delta_TPH, Delta_TPH_Pct, Status (GREEN/YELLOW/RED), łączną liczbę operatorów na zmianie, łączną liczbę przetworzonych jednostek.
6. WHERE zmiana nie ma żadnych operatorów lub danych, THE Dashboard_Renderer SHALL wyświetlić kartę z tekstem "Brak danych" zamiast zer mogących sugerować RED.

---

### Requirement 11: Widok Weekly (7 dni × 2 zmiany)

**User Story:** Jako Ops Manager chcę widzieć tabelę 7 dni × 2 zmiany z Delta_TPH dla każdej komórki, żeby wykryć wzorce (czy zawsze słabniemy w czwartki? Czy zmiana nocna jest słabsza?).

#### Acceptance Criteria

1. WHEN horyzont `Tydzień` jest wybrany, THE Dashboard_Renderer SHALL wyświetlić tabelę heatmap z 7 wierszami (dni) × 2 kolumnami (day shift, night shift) dla 7 dni kończących się wybraną datą.
2. THE Dashboard_Renderer SHALL wypełniać każdą komórkę tabeli wartościami: TPH15m, TPHshift, Delta_TPH_Pct oraz kolorem statusu (GREEN/YELLOW/RED) zgodnie z regułami z Requirement 8.
3. THE Dashboard_Renderer SHALL dodać dodatkowy wiersz "Suma tygodnia" pokazujący zagregowane TPH15m, TPHshift, Delta_TPH_Pct dla całego tygodnia.
4. THE Dashboard_Renderer SHALL dodać dodatkową kolumnę "Suma dnia" pokazującą zagregowane wartości dla obu zmian tego samego dnia.
5. WHEN użytkownik klika komórkę dnia w widoku Weekly, THE Dashboard_Renderer SHALL przejść do widoku Daily dla tego dnia (drilldown).
6. WHERE jakaś komórka nie ma danych, THE Dashboard_Renderer SHALL wyświetlić `N/A` na neutralnym tle, nie kolorując jej RED.

---

### Requirement 12: Widok Monthly (28–31 dni × 2 zmiany)

**User Story:** Jako Ops Manager chcę widzieć kalendarz miesięczny z kolorowym statusem Strong Finish dla każdej zmiany każdego dnia, żeby widzieć trend miesięczny i identyfikować okresy systematycznego słabnięcia.

#### Acceptance Criteria

1. WHEN horyzont `Miesiąc` jest wybrany, THE Dashboard_Renderer SHALL wyświetlić siatkę kalendarzową miesiąca zawierającego wybraną datę, gdzie każdy dzień pokazuje dwa wskaźniki: day shift i night shift.
2. THE Dashboard_Renderer SHALL kolorować każdą z dwóch połówek dnia kolorem statusu (GREEN/YELLOW/RED/N/A) zgodnie z regułami z Requirement 8.
3. THE Dashboard_Renderer SHALL pokazywać nad kalendarzem podsumowanie miesiąca: procent GREEN, YELLOW, RED dni × zmian, średnie miesięczne Delta_TPH_Pct.
4. WHEN użytkownik klika dzień w kalendarzu miesięcznym, THE Dashboard_Renderer SHALL przejść do widoku Daily dla tego dnia (drilldown).
5. THE Dashboard_Renderer SHALL porównywać średnią miesięczną Delta_TPH_Pct z poprzednim miesiącem kalendarzowym i pokazywać deltę MoM (Month over Month).
6. WHERE pobranie danych miesiąca zajmuje więcej niż 10 sekund, THE Dashboard_Renderer SHALL pokazywać spinner z tekstem "Ładowanie miesiąca — X z 30 dni".

---

### Requirement 13: Breakdown per manager

**User Story:** Jako Ops Manager chcę widzieć zagregowane Delta_TPH dla każdego managera (agregując operatorów pod nim), żeby ocenić który manager utrzymuje mocne tempo do końca zmiany.

#### Acceptance Criteria

1. THE Manager_Aggregator SHALL grupować operatorów pod ich bezpośrednim managerem (`supervisorLogin`) pobranym z rosteru FCLM.
2. WHEN użytkownik otwiera zakładkę `Manager Scorecard`, THE Dashboard_Renderer SHALL wyświetlić tabelę z kolumnami: Manager Login, Imię managera, Liczba operatorów, Suma jednostek, TPH15m_team, TPHshift_team, Delta_TPH_team, Status.
3. THE Manager_Aggregator SHALL wyliczać `TPH15m_team` jako sumę jednostek przetworzonych przez wszystkich operatorów managera w ostatnich 15 minutach podzieloną przez 0,25 godziny.
4. THE Manager_Aggregator SHALL wyliczać `TPHshift_team` jako sumę jednostek przetworzonych przez wszystkich operatorów managera w całej zmianie podzieloną przez ważoną liczbę przepracowanych godzin.
5. THE Dashboard_Renderer SHALL sortować Manager Scorecard domyślnie malejąco po Delta_TPH_Pct_team.
6. WHEN użytkownik klika wiersz managera, THE Dashboard_Renderer SHALL wyświetlić drilldown z listą operatorów tego managera i ich indywidualnymi wartościami Delta_TPH.
7. WHERE operator nie ma przypisanego managera w rosterze, THE Manager_Aggregator SHALL przypisać go do grupy `(brak managera)` i pokazać osobną sekcję na końcu tabeli.

---

### Requirement 14: Ranking top/bottom performers

**User Story:** Jako Area Manager chcę widzieć na bieżącej zmianie top 5 i bottom 5 operatorów po Delta_TPH_Pct, żeby wiedzieć kogo pochwalić i kogo sprawdzić pod koniec zmiany.

#### Acceptance Criteria

1. WHEN horyzont Intraday jest wybrany, THE Dashboard_Renderer SHALL wyświetlić panel `Top 5 Strong Finishers` z operatorami o najwyższym dodatnim Delta_TPH_Pct.
2. WHEN horyzont Intraday jest wybrany, THE Dashboard_Renderer SHALL wyświetlić panel `Bottom 5 Fading` z operatorami o najniższym (najbardziej ujemnym) Delta_TPH_Pct.
3. THE Dashboard_Renderer SHALL pokazywać w panelach Top/Bottom dla każdego operatora: Login, Imię (+inicjał nazwiska), Delta_TPH_Pct, TPH15m, TPHshift.
4. THE Dashboard_Renderer SHALL wykluczać z rankingu operatorów ze statusem `N/A` (mniej niż 15 minut pracy).
5. IF wszystkich operatorów jest mniej niż 5, THEN THE Dashboard_Renderer SHALL pokazać wszystkich dostępnych z nagłówkiem "Top N Strong Finishers" zamiast "Top 5".
6. WHEN użytkownik klika operatora w panelu Top/Bottom, THE Dashboard_Renderer SHALL podświetlić jego wiersz w tabeli głównej (Requirement 9).

---

### Requirement 15: Porównanie shift-to-shift w ramach dnia

**User Story:** Jako Ops Manager chcę na widoku Daily porównać Delta_TPH zmiany dziennej i nocnej, żeby wiedzieć która zmiana kończy mocniej w danym dniu.

#### Acceptance Criteria

1. WHEN horyzont `Dzień` jest wybrany, THE Dashboard_Renderer SHALL pokazać pod kartami zmian wiersz porównawczy z wartościami: `Day Delta_TPH_Pct`, `Night Delta_TPH_Pct`, `Różnica (Day − Night)`.
2. THE Dashboard_Renderer SHALL oznaczyć wizualnie (strzałką lub ikoną) która zmiana kończyła mocniej tego dnia.
3. IF jedna z dwóch zmian nie ma danych, THEN THE Dashboard_Renderer SHALL pokazać "Porównanie niedostępne — brak danych dla <shift>".
4. THE Dashboard_Renderer SHALL pozwolić użytkownikowi kliknąć którąkolwiek z dwóch kart zmiany, żeby zobaczyć listę operatorów tej zmiany (drilldown do widoku Intraday dla tej zmiany).

---

### Requirement 16: Porównania Week-over-Week i Month-over-Month

**User Story:** Jako Ops Manager chcę widzieć jak bieżący tydzień/miesiąc wypada względem poprzedniego, żeby identyfikować trendy poprawy lub pogorszenia.

#### Acceptance Criteria

1. WHEN horyzont `Tydzień` jest wybrany, THE Dashboard_Renderer SHALL pokazać w nagłówku widoku wskaźnik `WoW Delta_TPH_Pct: +X%` porównujący średnie Delta_TPH_Pct bieżącego tygodnia z tygodniem poprzednim.
2. WHEN horyzont `Miesiąc` jest wybrany, THE Dashboard_Renderer SHALL pokazać w nagłówku widoku wskaźnik `MoM Delta_TPH_Pct: +X%` porównujący średnie Delta_TPH_Pct bieżącego miesiąca z miesiącem poprzednim.
3. THE Dashboard_Renderer SHALL kolorować wskaźniki WoW i MoM: GREEN gdy delta > +1 pp, RED gdy delta < −1 pp, YELLOW w pozostałych przypadkach.
4. IF dane porównawcze (poprzedni tydzień/miesiąc) nie są dostępne (np. wykraczają poza okno 90 dni), THEN THE Dashboard_Renderer SHALL wyświetlić "WoW/MoM: N/A (brak danych porównawczych)".
5. THE Dashboard_Renderer SHALL pokazać tooltip z wartościami bezwzględnymi: "Bieżący: X%, Poprzedni: Y%, Delta: Z pp" przy najechaniu na wskaźnik WoW/MoM.

---

### Requirement 17: Porównanie z planem/targetem

**User Story:** Jako Ops Manager chcę widzieć TPH względem planu/targetu (jeśli FCLM udostępnia target dla procesu), żeby ocenić czy mocne zakończenie oznacza przekroczenie planu, czy tylko mniejszy deficyt.

#### Acceptance Criteria

1. WHERE FCLM udostępnia wartość `planTPH` dla wybranego procesu i daty, THE Dashboard_Renderer SHALL pokazać linię `Plan TPH: X` na każdej karcie zmiany (widok Daily, Weekly, Monthly).
2. WHERE `planTPH` jest dostępny, THE Dashboard_Renderer SHALL obliczyć i pokazać `Plan_Attainment_Pct = TPHshift / planTPH × 100`.
3. THE Heatmap_Renderer SHALL dodać drugi wskaźnik kolorystyczny (obrys karty) pokazujący Plan Attainment: GREEN ≥ 95%, YELLOW 85–95%, RED < 85%.
4. IF `planTPH` nie jest dostępny z FCLM, THEN THE Dashboard_Renderer SHALL nie pokazywać sekcji Plan Attainment (bez błędu, bez placeholder `0%`).
5. THE Strong_Finish_Dashboard SHALL pozwalać użytkownikowi ręcznie wprowadzić `planTPH` per proces w panelu konfiguracji, zapisując w Local_Storage jako fallback gdy FCLM nie udostępnia targetu.

---

### Requirement 18: Trend analysis (intraday sparkline)

**User Story:** Jako Area Manager chcę widzieć krótki wykres (sparkline) TPH w oknie ruchomym 15 minut co 5 minut dla całej zmiany, żeby wizualnie ocenić trend (rośnie/spada/płaski).

#### Acceptance Criteria

1. WHEN horyzont Intraday jest wybrany, THE Dashboard_Renderer SHALL pokazywać dla każdej zmiany sparkline TPH liczony w oknach przesuwnych 15 minut z krokiem 5 minut od początku zmiany.
2. THE TPH_Calculator SHALL wyliczać punkty sparkline niezależnie od głównego `TPH15m` (ten drugi jest tylko ostatnim punktem sparkline).
3. THE Dashboard_Renderer SHALL pokazywać obok sparkline: wartość ostatnich 15 min, wartość średnią zmiany, oraz kierunek trendu (↑ / → / ↓) liczony regresją liniową z ostatnich 6 punktów.
4. IF liczba punktów sparkline jest mniejsza niż 2, THEN THE Dashboard_Renderer SHALL pokazać "Za mało danych na trend" zamiast sparkline.
5. THE Dashboard_Renderer SHALL używać kolorów zgodnych z Strong_Finish_Status dla linii sparkline: GREEN/YELLOW/RED odpowiednio do kierunku trendu ostatniego punktu.

---

### Requirement 19: Eksport danych (JSON snapshot, lokalny)

**User Story:** Jako Area Manager chcę móc wyeksportować snapshot bieżącego widoku dashboardu do pliku JSON na moim dysku, żeby móc ręcznie analizować lub archiwizować dane.

#### Acceptance Criteria

1. WHEN użytkownik klika przycisk `💾 Eksport JSON`, THE Strong_Finish_Dashboard SHALL wygenerować plik JSON zawierający: timestamp, FC, process, horyzont, datę, wszystkie surowe dane widoku.
2. THE Strong_Finish_Dashboard SHALL nazwać plik według wzorca `strong-finisz-<FC>-<process>-<horyzont>-<YYYY-MM-DD>-<HHmm>.json`.
3. THE Strong_Finish_Dashboard SHALL używać wyłącznie natywnego mechanizmu pobierania pliku przeglądarki (Blob + createObjectURL + anchor download) — NIE wysyłać danych na żaden serwer zewnętrzny.
4. THE Strong_Finish_Dashboard SHALL anonimizować eksport na żądanie użytkownika (przełącznik `Anonimizuj`) poprzez zastąpienie login → `USER_<hash>` i imię → `Osoba <index>`, zachowując tylko metryki TPH.
5. IF eksport JSON przekracza 5 MB, THEN THE Strong_Finish_Dashboard SHALL ostrzec użytkownika przed pobraniem i zapytać o potwierdzenie.

---

### Requirement 20: Edge case — brak danych dla wybranej daty

**User Story:** Jako Area Manager chcę widzieć czytelny komunikat gdy dla wybranej daty nie ma danych, zamiast pustego dashboardu.

#### Acceptance Criteria

1. IF FCLM zwraca pusty zestaw danych dla wybranej daty i procesu, THEN THE Dashboard_Renderer SHALL wyświetlić kartę z ikoną ostrzeżenia i tekstem: "Brak danych wydajności dla <data> w procesie <process>. Możliwe przyczyny: proces nieaktywny tego dnia, dane jeszcze niezaksięgowane, FCLM w trakcie synchronizacji."
2. THE Dashboard_Renderer SHALL zaproponować użytkownikowi przejście do poprzedniego dnia przyciskiem `← Poprzedni dzień` zamiast zostawiać go z pustym widokiem.
3. IF wybrana data to dzisiaj i bieżąca zmiana jeszcze się nie rozpoczęła, THEN THE Dashboard_Renderer SHALL wyświetlić komunikat "Zmiana <shift> rozpocznie się o <godzina>" zamiast "Brak danych".

---

### Requirement 21: Edge case — partial shift (zmiana w toku)

**User Story:** Jako Area Manager chcę widzieć poprawne wartości TPH także w pierwszych minutach zmiany, żeby wiedzieć że dashboard działa nawet gdy zmiana dopiero się rozkręca.

#### Acceptance Criteria

1. IF bieżąca zmiana trwa mniej niż 15 minut od startu, THEN THE TPH_Calculator SHALL oznaczyć wszystkie wskaźniki Delta_TPH jako `N/A` z tooltipem "Zmiana w toku — za mało danych na pomiar 15-minutowy".
2. IF bieżąca zmiana trwa między 15 a 30 minut, THEN THE TPH_Calculator SHALL obliczyć Delta_TPH ale oznaczyć go flagą "wczesna zmiana" z żółtym tłem komórki (niezależnie od wartości delta).
3. IF wybrana data to dzisiaj i bieżąca zmiana jest w toku, THEN THE Dashboard_Renderer SHALL pokazać wskaźnik `Zmiana w toku: XX% zakończone` w nagłówku karty zmiany.
4. THE Dashboard_Renderer SHALL auto-odświeżać widok bieżącej zmiany co 60 sekund (zgodnie z Requirement 9) do momentu zakończenia zmiany, a potem przestać odświeżać.

---

### Requirement 22: Edge case — operator z <15 min pracy

**User Story:** Jako Area Manager chcę, żeby operatorzy którzy właśnie przyszli na zmianę nie zaniżali statystyk zespołu ani nie byli niesprawiedliwie oznaczani jako RED.

#### Acceptance Criteria

1. IF operator ma mniej niż 15 minut pracy w zmianie, THEN THE TPH_Calculator SHALL ustawić jego Delta_TPH_Pct na `null` i status na `N/A`.
2. THE Shift_Aggregator SHALL wykluczać operatorów ze statusem `N/A` z agregacji per zmiana, per manager, per proces.
3. THE Manager_Aggregator SHALL pokazywać liczbę operatorów wykluczonych ze statusem `N/A` w osobnej kolumnie `Nowi/N/A` w tabeli Manager Scorecard.
4. THE Dashboard_Renderer SHALL pokazywać w widoku Intraday operatorów ze statusem `N/A` w dolnej sekcji tabeli `Zbyt krótki staż na zmianie` zamiast w głównym rankingu.

---

### Requirement 23: Edge case — granice zmian i zmiany obejmujące północ

**User Story:** Jako Ops Manager chcę, żeby dashboard poprawnie obsługiwał zmiany nocne przechodzące przez północ, żeby dane z 23:30 i 01:30 tej samej zmiany nocnej były w jednym widoku.

#### Acceptance Criteria

1. WHEN zmiana nocna rozpoczyna się dnia `D` i kończy dnia `D+1`, THE Shift_Aggregator SHALL traktować ją jako pojedynczą zmianę związaną z datą `D` (data startu zmiany).
2. WHEN użytkownik wybiera datę `D+1`, THE Dashboard_Renderer SHALL NIE pokazywać zmiany nocnej zaczynającej się `D` — pokaże tylko zmianę dzienną `D+1` i zmianę nocną zaczynającą się `D+1`.
3. THE Shift_Aggregator SHALL liczyć zawsze wszystkie timestampy aktywności należące do okna zmiany, niezależnie czy przypadają przed czy po północy.
4. IF rekord FCLM ma timestamp w oknie "szarej strefy" (15 minut przed/po granicy zmian — overlap 07:15–07:45 i 19:15–19:45), THEN THE Shift_Aggregator SHALL przypisać go do zmiany używając reguły "shift który aktywnie działa w tej minucie z największym udziałem okna" (dokumentowane w design).

---

### Requirement 24: UI — brak szarych fontów, kontrast w light/dark mode

**User Story:** Jako użytkownik chcę czytelny dashboard w obu motywach (jasnym i ciemnym), bez szarych etykiet, żeby móc wygodnie czytać metryki.

#### Acceptance Criteria

1. THE Dashboard_Renderer SHALL NIGDY nie używać odcieni szarości (`#888`, `#999`, `#aaa`) dla etykiet ani wartości metryk.
2. THE Dashboard_Renderer SHALL używać koloru `#000` (czarny) dla tekstu w trybie jasnym i `#fff` (biały) w trybie ciemnym, dynamicznie przełączając przez `darkMode ? '#fff' : '#000'`.
3. THE Dashboard_Renderer SHALL używać `font-weight: 600` lub wyższego dla wszystkich etykiet i `font-weight: 700–800` dla wartości liczbowych.
4. THE Heatmap_Renderer SHALL używać WYŁĄCZNIE trzech kolorów statusu: GREEN `#27ae60`, YELLOW `#f39c12`, RED `#e74c3c`.
5. THE Dashboard_Renderer SHALL pozwalać użytkownikowi przełączać tryb jasny/ciemny przyciskiem `🌙/☀` w nagłówku, zapisując wybór w Local_Storage.
6. THE Dashboard_Renderer SHALL spełniać kontrast WCAG AA (ratio ≥ 4,5:1) dla wszystkich tekstów na wszystkich tłach w obu trybach.

---

### Requirement 25: UI — responsywność i minimalna rozdzielczość

**User Story:** Jako manager pracujący na laptopie 13" i monitorze 27" chcę, żeby dashboard dobrze wyglądał w obu przypadkach.

#### Acceptance Criteria

1. THE Dashboard_Renderer SHALL poprawnie renderować wszystkie widoki na minimalnej szerokości viewport 1280 px.
2. WHERE szerokość viewport przekracza 1920 px, THE Dashboard_Renderer SHALL rozkładać sekcje w siatce 2-kolumnowej (Top/Bottom obok tabeli głównej) zamiast single-column.
3. THE Dashboard_Renderer SHALL używać sticky header z przyciskami Process/Horizon/Date Selector, zawsze widoczny przy scrollowaniu.
4. THE Dashboard_Renderer SHALL obsługiwać scroll wewnątrz tabel (`overflow-y: auto`) dla wierszy przekraczających wysokość viewport.

---

### Requirement 26: Privacy — dane lokalnie, brak eksportu sieciowego

**User Story:** Jako pracownik Amazon chcę mieć pewność, że dashboard nie wysyła moich danych (ani danych moich operatorów) na żadne zewnętrzne serwery, zgodnie z polityką prywatności Amazon.

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL NIGDY nie wysyłać danych operatorów ani metryk na żaden endpoint poza `fclm-portal.amazon.com` (który jest wewnętrznym systemem Amazon, źródłem danych).
2. THE Strong_Finish_Dashboard SHALL deklarować w manifeście Tampermonkey wyłącznie dyrektywę `@connect fclm-portal.amazon.com` — BEZ dyrektyw `@connect *` ani zewnętrznych domen.
3. THE Strong_Finish_Dashboard SHALL przechowywać dane wyłącznie w Local_Storage (`GM_setValue`) i runtime memory przeglądarki użytkownika.
4. THE Strong_Finish_Dashboard SHALL automatycznie czyścić cache Local_Storage starszy niż 24 godziny przy uruchomieniu skryptu.
5. THE Strong_Finish_Dashboard SHALL dostarczyć w panelu konfiguracji przycisk `Wyczyść wszystkie dane lokalne`, który usuwa wszystkie klucze `STRONG_FINISH_*` z Local_Storage.
6. THE Strong_Finish_Dashboard SHALL dokumentować w README (osobny artefakt, nie w spec) zgodność z podejściem Privacy Policy Assessment z projektu P2R (`projekt p2r/P2R-Privacy-Policy-Assessment.md`).
7. THE Strong_Finish_Dashboard SHALL wyświetlać pierwsze uruchomienie info-banner "Dashboard przechowuje dane wyłącznie lokalnie w Twojej przeglądarce. Brak wysyłki do zewnętrznych serwisów." z potwierdzeniem `Rozumiem`.

---

### Requirement 27: Parser i serializer cache Local_Storage (round-trip)

**User Story:** Jako developer chcę mieć pewność, że cache Local_Storage serializuje i deserializuje dane poprawnie, żeby nie tracić danych między uruchomieniami.

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL serializować wszystkie obiekty cache do JSON przed zapisem do Local_Storage przez `JSON.stringify`.
2. THE Strong_Finish_Dashboard SHALL deserializować cache z Local_Storage przez `JSON.parse` w bloku try/catch, a w przypadku błędu parsowania usuwać uszkodzony wpis i zwracać `null`.
3. FOR ALL valid obiektów cache (TPHData, RosterData, ManagerAggregation), `JSON.parse(JSON.stringify(obj))` SHALL zwrócić obiekt równoważny oryginałowi (round-trip property, testowalne przez PBT).
4. IF wpis Local_Storage jest uszkodzony lub nie jest prawidłowym JSON, THEN THE Strong_Finish_Dashboard SHALL zalogować ostrzeżenie do `console.warn` i kontynuować bez crashowania.

---

### Requirement 28: Parser odpowiedzi FCLM (invariant i round-trip)

**User Story:** Jako developer chcę mieć pewność, że parser odpowiedzi FCLM jest odporny na małe zmiany w formacie API, żeby dashboard nie crashował przy aktualizacjach FCLM.

#### Acceptance Criteria

1. THE Data_Fetcher SHALL parsować odpowiedzi FCLM (JSON lub HTML) do wewnętrznej struktury `FclmRecord { login, timestamp, units, process, function }`.
2. FOR ALL valid odpowiedzi FCLM, parse → normalize → re-format SHALL produkować `FclmRecord` o tych samych polach, niezależnie od kolejności kluczy w źródle (property: parser jest kolejność-niezależny).
3. IF odpowiedź FCLM zawiera pole nieznane parserowi (forward compatibility), THEN THE Data_Fetcher SHALL zignorować to pole i nie zgłaszać błędu.
4. IF odpowiedź FCLM zawiera wymagane pole (`login`, `timestamp`, `units`) jako `null` lub brakujące, THEN THE Data_Fetcher SHALL odrzucić ten rekord z logiem ostrzegawczym, nie przerywając całego parsowania.
5. THE Data_Fetcher SHALL normalizować timestamp do UTC ISO-8601 niezależnie od formatu źródłowego FCLM (Unix epoch, string ISO, string lokalny).

---

### Requirement 29: Invariant — sumowanie TPH po zmianach równe TPH dnia

**User Story:** Jako developer chcę mieć pewność, że agregacje są matematycznie spójne między horyzontami, żeby liczby w widoku Daily były zgodne z sumą operatorów w widoku Intraday.

#### Acceptance Criteria

1. FOR ALL wybranych dat i procesów, suma jednostek z widoku Intraday po wszystkich operatorach obu zmian SHALL być równa sumie jednostek z widoku Daily obu kart zmian (invariant, testowalny przez PBT).
2. FOR ALL wybranych tygodni i procesów, suma jednostek z widoku Weekly po wszystkich 14 komórkach (7 dni × 2 zmiany) SHALL być równa sumie jednostek z 7 widoków Daily dla tych dni.
3. FOR ALL wybranych miesięcy i procesów, suma jednostek z widoku Monthly po wszystkich komórkach dni × zmian SHALL być równa sumie jednostek z widoków Daily wszystkich dni miesiąca.
4. THE TPH_Calculator SHALL używać tej samej metody liczenia jednostek (counting function) dla wszystkich horyzontów — różnice między horyzontami są tylko w oknie czasowym, nie w sposobie liczenia.

---

### Requirement 30: Idempotentność odświeżania i fetch deduplication

**User Story:** Jako użytkownik nie chcę, żeby wielokrotne kliknięcie przycisku odświeżania uruchamiało wiele równoległych fetchów do FCLM, powodując zbędne obciążenie API.

#### Acceptance Criteria

1. THE Data_Fetcher SHALL utrzymywać flagę `fetchInProgress` per (proces, data, horyzont), blokując nowe fetche tej samej kombinacji do zakończenia poprzedniego.
2. WHEN użytkownik kliknie przycisk odświeżania wielokrotnie w ciągu 2 sekund, THE Data_Fetcher SHALL zrealizować tylko pierwszy fetch, ignorując pozostałe.
3. THE Data_Fetcher SHALL być idempotentny: wielokrotne wywołanie `fetchData(fc, process, date, horizon)` z tymi samymi argumentami w krótkim odstępie czasu SHALL zwrócić te same wyniki bez dodatkowych requestów do FCLM (idempotence property).
4. WHEN auto-refresh (co 60s) zbiega się z manualnym kliknięciem refresh, THE Data_Fetcher SHALL potraktować oba jako jeden fetch zgodnie z flagą `fetchInProgress`.

---

### Requirement 31: Hybrydowy widok sumaryczny + drilldown per ścieżka

**User Story:** Jako Area Manager chcę domyślnie widzieć jedną sumaryczną metrykę TPH per proces (szybki overview), ale móc rozwinąć widok na podział per ścieżka (Induct, Chuting, Rebin dla AFE itd.), żeby precyzyjnie zidentyfikować, gdzie dokładnie tempo słabnie.

#### Acceptance Criteria

1. THE Dashboard_Renderer SHALL domyślnie prezentować metryki wybranego procesu jako pojedynczy zsumowany zestaw wartości: łączny `TPH15m`, `TPHshift`, `Delta_TPH_Pct`, `Strong_Finish_Status` — agregujący wszystkie ścieżki procesu.
2. THE Dashboard_Renderer SHALL zawierać w każdym widoku (Intraday, Daily, Weekly, Monthly) sekcję rozwijalną `Podział per ścieżka` (przycisk/akkordeon), która po rozwinięciu pokazuje osobny wiersz/kartę dla każdej ścieżki należącej do procesu z tymi samymi kolumnami co widok sumaryczny (TPH15m, TPHshift, Delta_TPH, Delta_TPH_Pct, Status).
3. WHEN użytkownik rozwinie sekcję `Podział per ścieżka` w widoku Intraday, THE Dashboard_Renderer SHALL pokazać osobną sub-tabelę per ścieżka z listą operatorów, którzy przetwarzali jednostki w tej ścieżce w trakcie zmiany.
4. THE TPH_Calculator SHALL obliczać `TPH15m` i `TPHshift` dla każdej ścieżki niezależnie, a wartość sumaryczna procesu SHALL być zsumowana z ścieżek (suma jednostek podzielona przez odpowiednie okno godzinowe).
5. WHERE operator pracuje na więcej niż jednej ścieżce w ramach tej samej zmiany (np. 30 min na Induct, potem 4h na Chuting), THE TPH_Calculator SHALL liczyć jego jednostki per ścieżka osobno w drilldown, a w widoku sumarycznym procesu sumować wszystkie jego jednostki ze wszystkich ścieżek.
6. THE Heatmap_Renderer SHALL kolorować każdy wiersz/kartę ścieżki w drilldown osobno zgodnie z regułami z Requirement 8, niezależnie od statusu sumarycznego procesu.
7. THE Dashboard_Renderer SHALL zapisywać stan rozwinięcia/zwinięcia sekcji drilldown w Local_Storage pod kluczem `STRONG_FINISH_DRILLDOWN_<PROCESS>`, żeby użytkownik nie musiał rozwijać go ponownie przy zmianie daty lub horyzontu.
8. FOR ALL procesów i dat, suma `TPH15m × 0.25h` ze wszystkich ścieżek drilldown SHALL być równa `TPH15m × 0.25h` w widoku sumarycznym procesu (invariant zgodny z Requirement 29, testowalny przez PBT).

---

### Requirement 32: Mapowanie ścieżek do endpointów FCLM (konkretne function IDs i reużycie endpointu Pick P2R dla RF Pick)

**User Story:** Jako developer chcę mieć spisaną twardą mapę {proces → ścieżka → (function ID, process ID)}, żeby implementacja Data_Fetcher była jednoznaczna i nie trzeba było zgadywać — a ścieżka RF Pick współdzieli endpoint z Pick P2R (ten sam URL `functionRollup` na `processId=1002991`, filtrowane po function ID `4300000184`).

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL utrzymywać statyczny rejestr `PATH_REGISTRY` zawierający dla każdej ścieżki: `process`, `pathName`, `functionId`, `processId`, `parserKind`, `enabled`.
2. THE Strong_Finish_Dashboard SHALL pre-konfigurować `PATH_REGISTRY` wartościami odczytanymi z referencyjnego skryptu P2R:
   - `AFE / Induct`: `functionId='4300034944'`, `processId='01003051'`
   - `AFE / Chuting`: `functionId='4300008648'`, `processId='01002969'` (w P2R skrypt używa pola `fclmPackFunction` — patrz tabela mapowania w nocie implementacyjnej)
   - `AFE / Rebin`: `functionId='4300034935'`, `processId='01003051'`
   - `P2R / Pack Multis`: `functionId='4300018879'`, `processId='01002972'`
   - `P2R / Pick P2R`: `functionId='4300008655'`, `processId='1002991'`
   - `Pick RF / RF Pick`: `functionId='4300000184'`, `processId='1002991'` (ten sam endpoint co Pick P2R)
3. THE Data_Fetcher SHALL budować URL do FCLM według tego samego wzorca co `buildTPHUrl` w P2R:
   `https://fclm-portal.amazon.com/reports/functionRollup?reportFormat=HTML&warehouseId={FC}&processId={processId}&maxIntradayDays=1&spanType=Intraday&startDateIntraday={YYYY/MM/DD}&startHourIntraday={H}&startMinuteIntraday={M}&endDateIntraday={YYYY/MM/DD}&endHourIntraday={H}&endMinuteIntraday={M}`
4. THE Data_Fetcher SHALL stosować deduplikację zapytań sieciowych po `processId` + oknie czasowym: jeśli dwie ścieżki mają ten sam `processId` (np. Pick P2R i RF Pick oba mają `processId='1002991'`), THE Data_Fetcher SHALL wykonać jedno zapytanie HTTP i sparsować odpowiedź dwukrotnie z różnymi filtrami `functionId`.
5. THE Data_Fetcher SHALL używać parsera `parseUPHFromHTML(responseText, functionId, label)` (analogicznego do funkcji w P2R) — parser filtruje rekordy po `functionId`, więc ten sam HTML ze wspólnego endpointu da różne wyniki dla Pick P2R (`4300008655`) i RF Pick (`4300000184`).
6. WHERE w przyszłości pojawi się ścieżka, dla której URL jeszcze nie jest znany, THE Strong_Finish_Dashboard SHALL pozwalać oznaczyć ją w `PATH_REGISTRY` jako `enabled=false`, a Dashboard_Renderer SHALL pokazać w panelu konfiguracji baner "Ścieżka <name> wymaga uzupełnienia process ID / function ID".
7. THE Strong_Finish_Dashboard SHALL pozwalać override'ować `PATH_REGISTRY` w panelu `Ustawienia → Ścieżki` (edycja `functionId`, `processId`, `enabled`, rename), zapisując override w Local_Storage pod kluczem `STRONG_FINISH_PATHS_<FC>`.
8. IF nadpisane `functionId` lub `processId` w override nie pasuje do formatu (puste, nie-numeryczne z wiodącym `43` dla function ID lub numeryczne dla process ID), THEN THE Strong_Finish_Dashboard SHALL odrzucić zapis z komunikatem walidacyjnym.
9. THE Data_Fetcher SHALL logować do `console.debug` każdy fetch z etykietą `[StrongFinisz] fetch <process>/<pathName> processId=<id> functionId=<fid>` żeby ułatwić diagnostykę różnic w odpowiedziach Pick P2R vs RF Pick (ten sam HTML, różne filtry).
10. FOR WSZYSTKICH ścieżek w `PATH_REGISTRY` z flagą `enabled=true`, `Data_Fetcher.fetch(path, date)` SHALL zwracać strukturę `{ records: FclmRecord[], metadata: { functionId, processId, fetchedAt, fromCache } }` — niezależnie od tego czy HTTP call był deduplikowany z inną ścieżką czy nie.

---

### Requirement 33: Session heartbeat i proaktywne wykrywanie wygaśnięcia

**User Story:** Jako Area Manager chcę być ostrzeżony o wygaśnięciu sesji FCLM zanim zacznę analizować stare dane z cache — nie dopiero przy następnym pełnym fetchu, który może nastąpić za 5 minut.

#### Acceptance Criteria

1. THE Session_Manager SHALL wykonywać lekki heartbeat-fetch do `https://fclm-portal.amazon.com/employee/employeeRoster?warehouseId={FC}&limit=1` co 120 sekund, żeby weryfikować ważność cookies bez pełnego ładowania danych.
2. WHEN heartbeat zwróci HTTP 401 lub 403, THE Session_Manager SHALL natychmiast wyświetlić baner wygaśnięcia sesji (zgodnie z Requirement 2.3), niezależnie od tego czy właśnie trwa inny fetch.
3. WHEN heartbeat zwróci HTTP 200, THE Session_Manager SHALL aktualizować wskaźnik statusu `● Sesja aktywna` w nagłówku dashboardu na zielony.
4. THE Session_Manager SHALL pokazywać w tooltip wskaźnika statusu: "Ostatnie potwierdzenie sesji: HH:MM:SS".
5. IF użytkownik nie interaguje z kartą przez ponad 10 minut (brak `visibilitychange` na `visible`), THEN THE Session_Manager SHALL zatrzymać heartbeat i wznowić go dopiero przy powrocie do karty (żeby nie generować ruchu w tle).
6. THE Session_Manager SHALL NIE traktować kodów HTTP 5xx jako wygaśnięcia sesji — to są błędy serwera, nie uwierzytelnienia.

---

### Requirement 34: Diagnostics/debug panel

**User Story:** Jako developer lub power-user chcę mieć panel diagnostyczny pokazujący surowe rekordy FCLM, czasy fetchów i stan cache'u, żeby szybko zweryfikować czy dashboard poprawnie interpretuje dane (szczególnie dla nowej ścieżki RF Pick).

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL udostępniać panel `Debug` dostępny przez skrót klawiszowy `Ctrl+Shift+D` lub ikonę `🔧` w nagłówku.
2. THE Debug panel SHALL pokazywać dla każdej ścieżki w aktualnie wybranym procesie: `pathName`, `functionId`, `processId`, `lastFetchedAt`, `lastFetchDurationMs`, `lastHttpStatus`, `recordCount`, `fromCache: true/false`.
3. THE Debug panel SHALL pozwalać kliknąć ścieżkę i zobaczyć pierwsze 20 sparsowanych rekordów w formacie `{ login, timestamp, units, functionId }` w tabeli z możliwością kopiowania do schowka.
4. THE Debug panel SHALL pokazywać surową odpowiedź HTML/JSON z FCLM (kliknięcie `Pokaż surową odpowiedź` otwiera modal z `<pre>` zawierającym pierwsze 10 KB odpowiedzi, z przyciskiem pobrania pełnej odpowiedzi jako plik `.html`).
5. THE Debug panel SHALL zawierać przycisk `Wymuś reset cache` czyszczący wszystkie klucze `STRONG_FINISH_*` z Local_Storage i wymuszający świeży fetch wszystkich ścieżek.
6. THE Debug panel SHALL pokazywać licznik `Deduplikowane requesty: X/Y` (ile fetchów zostało zaoszczędzonych dzięki współdzieleniu `processId` między Pick P2R i RF Pick, zgodnie z Requirement 32.4).
7. THE Debug panel SHALL być domyślnie ukryty w produkcji i włączany tylko przez skrót klawiszowy (żeby nie rozpraszać standardowych użytkowników).

---

### Requirement 35: Performance budget dla widoków Weekly i Monthly

**User Story:** Jako Area Manager chcę, żeby widok Miesiąc ładował się szybko (do 10 sekund dla 3 procesów × 2 zmian × 30 dni) i nie zamrażał przeglądarki ani nie zalewał FCLM dziesiątkami równoległych requestów.

#### Acceptance Criteria

1. THE Data_Fetcher SHALL limitować równoległość fetchów do maksymalnie 4 jednoczesnych requestów HTTP do FCLM (pozostałe są kolejkowane).
2. WHEN użytkownik wybiera horyzont Miesiąc, THE Data_Fetcher SHALL pobierać dane dzień-po-dniu w partiach po 4 dni równolegle, pokazując progress `Ładowanie miesiąca: X z 30 dni` (zgodnie z Requirement 12.6).
3. THE Dashboard_Renderer SHALL renderować progresywnie: każdy ukończony dzień od razu pojawia się w siatce miesięcznej (bez czekania na cały miesiąc).
4. THE Data_Fetcher SHALL deduplikować fetche w obrębie widoku Monthly: jeśli ścieżki dzielą `processId` (Pick P2R + RF Pick), pobieramy jeden HTML na dzień i parsujemy dwukrotnie.
5. WHERE łączny rozmiar wszystkich odpowiedzi HTML dla Monthly przekroczy 50 MB, THE Data_Fetcher SHALL ostrzec użytkownika i zapytać o potwierdzenie kontynuacji.
6. THE Dashboard_Renderer SHALL utrzymywać czas pierwszego meaningful paintu (widok Intraday z danymi) poniżej 3 sekund na urządzeniu o CPU ≥ Intel i5 6. gen i połączeniu ≥ 10 Mbps.
7. WHERE fetch trwa dłużej niż 30 sekund (dla pojedynczego dnia), THE Data_Fetcher SHALL anulować go (`abort()`) i pokazać w miejscu danego dnia status `⚠ Timeout — kliknij by spróbować ponownie`.

---

### Requirement 36: Observability — metryki działania dashboardu

**User Story:** Jako developer chcę widzieć telemetryczne metryki działania dashboardu (czasy fetchów, cache hit ratio, liczba retry, błędy parsowania), żeby szybko diagnozować problemy zgłaszane przez użytkowników.

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL zbierać w runtime memory następujące metryki per sesja: `totalFetches`, `cacheHits`, `cacheHitRatio`, `fetchLatencyMs[p50, p95, p99]`, `retryCount`, `parseErrors`, `sessionExpiredCount`.
2. THE Strong_Finish_Dashboard SHALL wyświetlać te metryki w panelu Debug (Requirement 34) w sekcji `Telemetry`.
3. THE Strong_Finish_Dashboard SHALL NIE wysyłać tych metryk na żaden zewnętrzny endpoint (zgodnie z Requirement 26) — pozostają wyłącznie lokalnie w runtime memory i opcjonalnie w Local_Storage na potrzeby panelu Debug.
4. THE Strong_Finish_Dashboard SHALL resetować licznik metryk przy każdym uruchomieniu skryptu (dane sesyjne, bez historii między sesjami).
5. THE Strong_Finish_Dashboard SHALL logować do `console.debug` pełną migawkę metryk co 10 minut w formacie jednego JSON-a, żeby łatwo było skopiować do ticketa bugfix.

---

### Requirement 37: Bookmarking i porównanie dwóch widoków (A vs B)

**User Story:** Jako Ops Manager chcę szybko porównać bieżącą środę ze środą tydzień temu albo z tą samą środą miesiąc temu, żeby ocenić czy trend Strong Finish się poprawia.

#### Acceptance Criteria

1. THE Dashboard_Renderer SHALL udostępniać przycisk `📌 Bookmark widok` zapisujący kombinację (proces, horyzont, data) jako named bookmark w Local_Storage pod kluczem `STRONG_FINISH_BOOKMARKS`.
2. THE Dashboard_Renderer SHALL pokazywać listę zapisanych bookmarków w menu `⭐ Bookmarki` z możliwością szybkiego przeskoczenia do zapisanej kombinacji.
3. THE Dashboard_Renderer SHALL udostępniać tryb `Porównaj (A vs B)` — widok split-screen, gdzie lewa strona pokazuje aktualnie wybraną kombinację (A), a prawa — wybrany bookmark lub datę z przesunięciem `−7 dni` / `−28 dni`.
4. WHEN tryb `Porównaj` jest aktywny, THE Dashboard_Renderer SHALL obliczyć i pokazać delta metryk między A i B: `Delta_TPH_Pct_A − Delta_TPH_Pct_B`, `TPHshift_A − TPHshift_B`, oraz procentową zmianę.
5. THE Dashboard_Renderer SHALL kolorować deltę między A i B osobnym schematem: GREEN gdy A > B (poprawa), RED gdy A < B (pogorszenie), YELLOW w zakresie ±1 pp.
6. IF B (historyczna kombinacja) wykracza poza okno 90 dni, THEN THE Dashboard_Renderer SHALL odrzucić wybór z komunikatem zgodnym z Requirement 5.3.
7. THE Dashboard_Renderer SHALL pozwolić zapisać wybór porównania jako bookmark komparatywny (`A vs B — środa WoW`).

---

### Requirement 38: Dostępność (a11y) — nawigacja klawiaturą i ARIA

**User Story:** Jako użytkownik pracujący głównie z klawiaturą (lub z czytnikiem ekranu) chcę móc korzystać z dashboardu bez myszy, przeskakując Tabem między sekcjami i używając strzałek w tabelach.

#### Acceptance Criteria

1. THE Dashboard_Renderer SHALL umożliwić nawigację Tabem po wszystkich interaktywnych elementach (przyciski procesu, horyzontu, date picker, nagłówki kolumn tabeli, paginacja, przyciski bookmarka, panel Debug).
2. THE Dashboard_Renderer SHALL pokazywać widoczny focus outline (`outline: 2px solid` w kolorze kontrastowym do tła — niebieski `#2980b9` w light, pomarańczowy `#f39c12` w dark — co najmniej WCAG AA).
3. THE Dashboard_Renderer SHALL obsługiwać strzałki `↑↓` w tabeli Intraday (przejście między wierszami operatorów) i `←→` w kalendarzu Monthly (przejście między dniami).
4. THE Dashboard_Renderer SHALL dodać atrybuty ARIA: `role="table"`, `role="row"`, `role="columnheader"`, `aria-sort`, `aria-label` dla sortowania kolumn; `role="button"`, `aria-pressed` dla przycisków trybów; `role="status"` + `aria-live="polite"` dla banerów statusu sesji.
5. THE Dashboard_Renderer SHALL pozwolić wywołać refresh kombinacją `Ctrl+R` (przejęta) lub `Ctrl+Shift+R` (jeśli `Ctrl+R` koliduje z reloadem strony), oraz przełączać tryb jasny/ciemny skrótem `Ctrl+Shift+L`.
6. THE Dashboard_Renderer SHALL dostarczyć `skip to main content` link na początku DOM-a dla czytników ekranu.

---

### Requirement 39: Multi-FC support i szybkie przełączanie FC

**User Story:** Jako regional Ops Manager nadzorujący kilka FC (np. KTW3, POZ2, BRQ2) chcę szybko przełączać dashboard między FC bez ponownego ładowania skryptu, żeby porównywać wydajność różnych site'ów.

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL wykrywać dostępne FC z aktywnej sesji FCLM (lista zapisana w Local_Storage po pierwszym ręcznym wybraniu) i pozwalać przełączać się między nimi w dropdownie `FC: KTW3 ▾`.
2. WHEN użytkownik zmienia FC, THE Strong_Finish_Dashboard SHALL wyczyścić cache runtime (nie Local_Storage), zaktualizować `CONFIG.FC` i wymusić świeży fetch dla nowego FC — zachowując bieżący proces, horyzont i datę.
3. THE Strong_Finish_Dashboard SHALL zapamiętywać per FC osobne ustawienia: granice zmian (Requirement 6), override'y ścieżek (Requirement 32.7), bookmarki (Requirement 37.1).
4. THE Strong_Finish_Dashboard SHALL pozwolić dodać nowy FC do listy ręcznie (przycisk `+ Dodaj FC` w dropdownie), walidując 3–4 literowo-cyfrowy format kodu (np. `KTW3`, `POZ2`, `BRQ2`).
5. IF wybrane FC zwróci HTTP 403 na heartbeat (Requirement 33), THEN THE Strong_Finish_Dashboard SHALL oznaczyć to FC jako `⚠ Brak uprawnień` w dropdownie i nie próbować pobierać danych do momentu ręcznej weryfikacji przez użytkownika.
6. THE Strong_Finish_Dashboard SHALL pokazywać aktualny FC w sticky-header zawsze (np. `Strong Finisz • KTW3 • AFE • Intraday • 2026-04-18`), żeby użytkownik nigdy nie pomylił FC.

---

### Requirement 40: Push notifications dla krytycznych statusów Strong Finish

**User Story:** Jako Area Manager chcę dostawać desktop notification w momencie wykrycia RED finish na zmianie (Delta_TPH_Pct ≤ −10%), żeby móc zareagować w realu — np. wejść na halę i motywować zespół w ostatnich 15 minutach.

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL udostępniać w panelu konfiguracji sekcję `Powiadomienia` z przełącznikiem `Włącz powiadomienia desktop` oraz konfigurowalnym progiem `Próg krytyczny Delta_TPH_Pct` (domyślnie `−10%`, zakres `−30% .. −1%`).
2. WHEN użytkownik po raz pierwszy włącza powiadomienia, THE Strong_Finish_Dashboard SHALL wywołać `Notification.requestPermission()` i zapisać wynik (`granted` / `denied`) w Local_Storage.
3. IF użytkownik odmówił uprawnień (`denied`), THEN THE Strong_Finish_Dashboard SHALL wyświetlić informację "Powiadomienia zablokowane — odblokuj w ustawieniach przeglądarki dla tej strony" bez ponownego pytania w tej sesji.
4. WHEN w widoku Intraday (live, bieżąca zmiana) wartość Delta_TPH_Pct dla sumarycznego procesu spadnie poniżej skonfigurowanego progu krytycznego i utrzyma się poniżej przez co najmniej 2 kolejne cykle odświeżania (120 s), THE Strong_Finish_Dashboard SHALL wysłać desktop notification z treścią `🔴 RED Finish — <process> <shift> @ <FC>: Delta −X% (TPH15m: <A>, TPHshift: <B>)`.
5. WHEN w widoku Intraday zostanie wykryty najlepszy operator na zmianie (Delta_TPH_Pct ≥ +20%), THE Strong_Finish_Dashboard SHALL opcjonalnie (jeśli włączone w konfiguracji) wysłać notification `🟢 Strong Finisher: <imię + inicjał> @ <wall> — +X%`.
6. THE Strong_Finish_Dashboard SHALL stosować rate-limiting notyfikacji: maksymalnie 1 notyfikacja per (proces, shift, typ) w oknie 15 minut, żeby nie spamować managera powtarzalnymi ostrzeżeniami.
7. WHEN użytkownik kliknie notyfikację, THE Strong_Finish_Dashboard SHALL przełączyć aktywną kartę przeglądarki na FCLM Portal z otwartym dashboardem na widoku, który wygenerował alert (proces + horyzont + shift).
8. THE Strong_Finish_Dashboard SHALL logować wszystkie wysłane notyfikacje do Local_Storage w buforze rotacyjnym (maks. 50 ostatnich) dostępnym w panelu Debug (Requirement 34) pod zakładką `Historia powiadomień`.
9. THE Strong_Finish_Dashboard SHALL respektować tryb "cichy" (wyciszenie) w godzinach nocnych (22:00–06:00) jeśli użytkownik wybrał opcję `Wycisz w nocy` — wtedy notyfikacje dla zmiany nocnej SHALL być zapisane w historii ale NIE wyświetlone.
10. IF okno przeglądarki jest schowane (`document.visibilityState === 'hidden'`), THEN THE Strong_Finish_Dashboard SHALL używać standardowego `Notification API` (desktop); IF okno jest widoczne, THE Strong_Finish_Dashboard SHALL pokazać baner in-app zamiast desktop notification (żeby nie duplikować).

---

### Requirement 41: Roczny horyzont (YTD) z lokalnym rolling archive (obejście limitu 90 dni FCLM)

**User Story:** Jako Ops Manager / leadership chcę widzieć trend Strong Finish za ostatnie 12 miesięcy w formie heatmap, żeby móc używać tego w WBR/MBR/QBR — a fakt że FCLM ma tylko 90-dniowe okno NIE powinien blokować tej perspektywy.

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL udostępniać nowy horyzont `Rok (YTD)` obok istniejących Intraday/Daily/Weekly/Monthly.
2. THE Strong_Finish_Dashboard SHALL utrzymywać w Local_Storage lokalne archiwum agregacji dziennych (per `FC × process × path × shift × date`) w strukturze `Yearly_Archive` pod kluczem `STRONG_FINISH_ARCHIVE_<FC>`, przechowując wyłącznie pola zagregowane (bez danych per osoba): `{ date, shift, process, path, totalUnits, totalWorkHours, TPH15m, TPHshift, Delta_TPH_Pct, Strong_Finish_Status, associateCount }`.
3. THE Yearly_Archive SHALL zajmować maksymalnie ~2 MB per FC (12 miesięcy × 31 dni × 2 zmiany × 3 procesy × max 3 ścieżki × ~80 B per rekord ≈ 1,3 MB) — jeśli limit zostanie przekroczony, najstarsze wpisy SHALL być ewiktowane FIFO do 365 dni.
4. WHEN dashboard kończy widok Daily dla danej daty, THE Strong_Finish_Dashboard SHALL zapisać zagregowane wyniki tego dnia (per shift × proces × ścieżka) do Yearly_Archive — idempotentnie (powtórny zapis tej samej daty nadpisuje, nie duplikuje).
5. WHEN użytkownik wybiera horyzont `Rok (YTD)`, THE Dashboard_Renderer SHALL pokazać siatkę 12 miesięcy × ~31 dni, gdzie każda komórka reprezentuje jedną zmianę (day lub night) z kolorowym statusem Strong Finish oraz tooltipem z wartościami.
6. THE Dashboard_Renderer SHALL oznaczać w widoku YTD wizualnie (np. hatch pattern, ikonka 📦) komórki pochodzące z archiwum lokalnego, odróżniając je od komórek z live-FCLM (ostatnie 90 dni).
7. WHERE widok YTD ma komórki bez danych (dzień wykraczający poza 90 dni FCLM i nie zapisany wcześniej w archiwum), THE Dashboard_Renderer SHALL wyświetlić wzorzec `⋯ Brak archiwum` w neutralnym kolorze.
8. THE Strong_Finish_Dashboard SHALL udostępniać przycisk `📥 Wypełnij archiwum z ostatnich 90 dni` w panelu konfiguracji — uruchamia batchowy fetch wszystkich dni × zmian × procesów × ścieżek i zapisuje zagregowane wyniki do archiwum (z progress barem i respektując performance budget z Requirement 35).
9. THE Strong_Finish_Dashboard SHALL pokazywać w panelu konfiguracji stan archiwum: `Pokrycie: X / 365 dni`, `Najstarszy wpis: YYYY-MM-DD`, `Rozmiar: X MB`, oraz przyciski `Wyczyść archiwum` i `Eksport archiwum do JSON`.
10. THE Yearly_Archive SHALL zawierać pole `schemaVersion` w każdym wpisie — przy uruchomieniu skryptu, jeśli wersja schema jest inna niż aktualna, THE Strong_Finish_Dashboard SHALL wykonać migrację lub (w przypadku niekompatybilności) wyczyścić archiwum z komunikatem ostrzegawczym.
11. FOR ALL operacji zapis → odczyt w Yearly_Archive, `JSON.parse(JSON.stringify(archiveEntry))` SHALL zwracać obiekt równoważny oryginałowi (round-trip invariant, testowalny przez PBT — rozszerzenie Requirement 27.3).
12. THE Dashboard_Renderer SHALL pokazywać w YTD agregaty roczne (`YTD avg Delta_TPH_Pct`, `% GREEN dni`, `% RED dni`) oraz porównanie rok-nad-rok (`YoY Delta_TPH_Pct`) jeśli archiwum zawiera dane z poprzedniego roku.
13. THE Strong_Finish_Dashboard SHALL NIE pobierać danych per-operator do archiwum — zapisujemy wyłącznie poziom zagregowany (shift × proces × ścieżka) żeby zminimalizować rozmiar i uniknąć problemów prywatności przy długotrwałym przechowywaniu (zgodnie z Requirement 26).
14. WHEN użytkownik klika komórkę w widoku YTD, THE Dashboard_Renderer SHALL — jeśli data mieści się w 90-dniowym oknie FCLM — przejść do widoku Daily z live-fetch, a jeśli nie — pokazać modal `Widok z archiwum (tylko agregaty) — dane per osoba niedostępne dla dat spoza 90 dni`.

---

### Requirement 42: Anomaly detection — automatyczne flagowanie dni odstających statystycznie

**User Story:** Jako Ops Manager chcę żeby dashboard automatycznie oznaczał dni, w których Delta_TPH_Pct odstaje statystycznie od średniej ruchomej (np. > 2σ), żeby nie musieć przeszukiwać 365 komórek wzrokiem i od razu widzieć kiedy coś wymaga uwagi.

#### Acceptance Criteria

1. THE Strong_Finish_Dashboard SHALL obliczać dla każdej kombinacji `(FC, process, shift)` ruchomą średnią μ i odchylenie standardowe σ z 28-dniowego okna `Delta_TPH_Pct` przed analizowaną datą.
2. WHERE dla danej kombinacji dostępnych jest mniej niż 14 dni w oknie 28-dniowym, THE Strong_Finish_Dashboard SHALL oznaczyć anomaly detection jako `N/A — za mało danych` dla tej kombinacji i NIE generować flag.
3. THE Strong_Finish_Dashboard SHALL klasyfikować każdy dzień × zmianę według z-score `z = (x − μ) / σ`:
   - `z ≤ −2`: `⚠ Anomalia negatywna` (dzień wyraźnie słabszy niż norma)
   - `z ≥ +2`: `⭐ Anomalia pozytywna` (dzień wyraźnie lepszy niż norma)
   - `|z| < 2`: bez flagi
4. THE Dashboard_Renderer SHALL wyświetlać ikonę flagi anomalii w prawym górnym rogu komórki w widokach Weekly, Monthly i YTD (nie w Intraday/Daily — tam pokazujemy pojedynczy widok).
5. THE Dashboard_Renderer SHALL udostępniać tooltip przy najechaniu na flagę: `z-score: X.XX | μ28: Y.Y% | σ28: Z.Z% | próg: ±2σ` — żeby manager widział podstawy statystyczne klasyfikacji.
6. THE Strong_Finish_Dashboard SHALL pozwolić w panelu konfiguracji dostroić: rozmiar okna (`14`, `28`, `56` dni), próg z-score (`1.5`, `2.0`, `2.5`, `3.0`), oraz włącznik `Detekcja anomalii: on/off`.
7. THE Dashboard_Renderer SHALL udostępniać w widoku Monthly/YTD filtr `Pokaż tylko anomalie`, który ukrywa komórki bez flagi anomalii.
8. WHERE anomalia negatywna zostanie wykryta w widoku Intraday (bieżąca zmiana) w realnym czasie — obliczana z 28-dniowego historycznego kontekstu + bieżącego Delta_TPH_Pct jako `x` — THE Strong_Finish_Dashboard SHALL wysłać desktop notification (zgodnie z Requirement 40) z treścią `📉 Anomalia negatywna — <process> <shift>: z-score −X.XX (bieżący: Y%, μ28: Z%)`.
9. THE Strong_Finish_Dashboard SHALL obliczać anomaly detection NA BAZIE danych z Yearly_Archive (Requirement 41) dla dat > 90 dni, i z live-fetch dla dat ≤ 90 dni — spójna semantyka niezależnie od źródła danych.
10. FOR ALL prawidłowo zdefiniowanych próbek (liczba dni ≥ 14, σ > 0), funkcja `classifyAnomaly(x, window, threshold)` SHALL spełniać: dla `x = μ`, z-score wynosi `0` i flaga jest pusta; dla `x = μ + k·σ`, z-score wynosi `k` i flaga jest ustawiona wtedy i tylko wtedy gdy `|k| ≥ threshold` (invariant testowalny przez PBT).
11. IF σ == 0 (wszystkie dni w oknie mają identyczne Delta_TPH_Pct), THEN THE Strong_Finish_Dashboard SHALL pominąć klasyfikację z-score i ustawić flagę `N/A — brak wariancji` z tooltipem wyjaśniającym.
12. THE Dashboard_Renderer SHALL pokazać w sekcji `Statystyki miesiąca/roku` podsumowanie anomalii: `Anomalie negatywne: X | Pozytywne: Y | Razem: Z (X% dni)` — użyteczne do WBR/MBR jako sygnał trendu.

---

## Nota implementacyjna (nie-normatywna)

Implementacja MUSI opierać się na wzorcach session-based fetching z referencyjnego pliku `projekt p2r/P2R Skrypt Rainbow V2.9.txt` — konkretnie:
- funkcje `fetchUPHData`, `fetchTPHData`, `fetchRoster` jako szablon dla analogicznych funkcji Strong Finisz,
- konstrukcja `GM_xmlhttpRequest` z `withCredentials: true`,
- mechanizm dirty-checking dla uniknięcia re-renderów gdy dane się nie zmieniły,
- wzorzec worker history cache dla krótkich nieobecności operatorów (pauza, toaleta — do 20 minut).

Implementacja MUSI być zgodna z podejściem privacy-by-design udokumentowanym w `projekt p2r/P2R-Privacy-Policy-Assessment.md`:
- brak zewnętrznych endpointów,
- dane wyłącznie w Local_Storage,
- retencja cache max 24h,
- minimalizacja danych (brak pełnych nazwisk, tylko imię + inicjał).

**Mapowanie ścieżek per proces** — dane wyciągnięte z referencyjnego skryptu `projekt p2r/P2R Skrypt Rainbow V2.9.txt` (`PROCESS_CONFIG`, `buildTPHUrl`, `fetchTPHData`) oraz uzupełnione przez użytkownika dla RF Pick:

| Proces   | Ścieżka      | FCLM function ID | FCLM process ID  | Źródło                                    |
|----------|--------------|------------------|------------------|-------------------------------------------|
| AFE      | Induct       | `4300034944`     | `01003051`       | `PROCESS_CONFIG.AFE.fclmInductFunction`   |
| AFE      | Chuting      | `4300008648`     | `01002969`       | `PROCESS_CONFIG.AFE.fclmPackFunction` (w P2R nazwane "Pack" — w Strong Finisz przemianowane na Chuting zgodnie z nomenklaturą AFE) |
| AFE      | Rebin        | `4300034935`     | `01003051`       | `PROCESS_CONFIG.AFE.fclmRebinFunction`    |
| P2R      | Pack Multis  | `4300018879`     | `01002972`       | `PROCESS_CONFIG.AFE.fclmPackMultisFunction` (Pack Multis HandTape — w P2R merge'owane do `tphPackData`) |
| P2R      | Pick P2R     | `4300008655`     | `1002991`        | `PROCESS_CONFIG.P2R.fclmPackFunction`     |
| Pick RF  | RF Pick      | `4300000184`     | `1002991`        | **Ten sam endpoint co Pick P2R** (FCLM `functionRollup` na `processId=1002991` z filtrem na function ID `4300000184`) — user-provided |

**Wzorzec URL** (identyczny jak w P2R `buildTPHUrl`):

```
https://fclm-portal.amazon.com/reports/functionRollup
  ?reportFormat=HTML
  &warehouseId={FC}
  &processId={processId}
  &maxIntradayDays=1
  &spanType=Intraday
  &startDateIntraday={YYYY/MM/DD}
  &startHourIntraday={H}
  &startMinuteIntraday={M}
  &endDateIntraday={YYYY/MM/DD}
  &endHourIntraday={H}
  &endMinuteIntraday={M}
```

Parser (`parseUPHFromHTML`) wyciąga z tej odpowiedzi per-login wartości dla konkretnego function ID. Dla RF Pick używamy **tego samego URL co Pick P2R** (processId `1002991`), a filtrowanie po function ID `4300000184` odbywa się na etapie parsowania odpowiedzi HTML.

**Uwaga nomenklatury**: w oryginalnym skrypcie P2R AFE ma pole `fclmPackFunction` (`4300008648`), ale logicznie ten function ID w AFE odnosi się do ścieżki **Chuting**, nie Pack. Przemianowanie jest kosmetyczne (ten sam endpoint), ale wymagania i UI Strong Finisz używają nazwy `Chuting` zgodnie z nomenklaturą operacyjną AFE podaną przez użytkownika. Tablica konfiguracyjna w implementacji MUSI dokumentować to mapowanie, żeby future maintainer nie był zdezorientowany.
