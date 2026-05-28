# Dokument Wymagań — PerfectMile DEA Analyzer

## Wprowadzenie

PerfectMile DEA Analyzer to system składający się z trzech komponentów: (1) MCP Bridge do PerfectMile pobierający komentarze DEA Misses z post-slam dla site'ów EU11, (2) inteligentny moduł sumaryzacji komentarzy z uczeniem się wzorców, (3) generator wykresów i wizualizacji najczęstszych kategorii błędów. System wspiera przygotowanie tygodniowego raportu WBR dla regionu EU11.

## Słownik

- **PerfectMile**: Wewnętrzna platforma Amazon do analizy Delivery Estimate Accuracy (DEA), dostępna pod adresem `https://perfectmile.amazon.com`
- **DEA**: Delivery Estimate Accuracy — metryka dokładności szacowanego czasu dostawy
- **Post_Slam**: Analiza po wysyłce (post-shipment) — etap, w którym analizowane są przyczyny niedokładności DEA
- **DEA_Miss**: Przypadek, w którym rzeczywisty czas dostawy przekroczył szacowany czas (obietnicę)
- **Komentarz_DEA**: Tekstowy komentarz operacyjny opisujący przyczynę DEA Miss, wprowadzany przez zespół site'u w PerfectMile
- **EU11_Sites**: Lista 9 Fulfillment Centers w regionie EU11: KTW3, SZZ1, POZ1, POZ2, LCJ2, WRO2, KTW5, BRQ2, PRG2
- **WBR**: Weekly Business Review — cotygodniowy przegląd metryki biznesowej
- **WoW**: Week over Week — porównanie tydzień do tygodnia
- **Subbucket**: Podkategoria DEA Miss w PerfectMile (np. Late Stow, FC Missort, VPM)
- **Bridge**: Moduł MCP łączący Kiro IDE z zewnętrzną platformą przez web session (cookies SSO)
- **Kategoria_Błędu**: Sklasyfikowany typ przyczyny DEA Miss (np. Late Stow, Non-Reactive Transfers, FC Rolled Freight)
- **Wzorzec_Komentarza**: Powtarzający się schemat w komentarzach DEA, który system uczy się rozpoznawać
- **Parser_Komentarzy**: Moduł analizujący surowy tekst komentarza i wyodrębniający strukturalne informacje
- **Pretty_Printer_Komentarzy**: Moduł formatujący sparsowane dane komentarza z powrotem do czytelnego tekstu

## Wymagania

### Wymaganie 1: Pobieranie danych z PerfectMile (MCP Bridge)

**User Story:** Jako analityk DEA, chcę automatycznie pobierać komentarze DEA Misses z PerfectMile dla site'ów EU11, żeby nie musieć ręcznie kopiować danych z przeglądarki.

#### Kryteria Akceptacji

1. WHEN użytkownik wywołuje narzędzie MCP z zakresem dat i listą site'ów, THE Bridge SHALL pobrać dane DEA Misses z PerfectMile dla podanych parametrów
2. THE Bridge SHALL obsługiwać wszystkie 9 site'ów EU11_Sites: KTW3, SZZ1, POZ1, POZ2, LCJ2, WRO2, KTW5, BRQ2, PRG2
3. WHEN dane są pobierane, THE Bridge SHALL wyodrębnić dla każdego rekordu: nazwę site'u, datę, subbucket, komentarz tekstowy oraz wartość liczbową DEA Miss
4. THE Bridge SHALL autoryzować się do PerfectMile za pomocą cookies SSO z przeglądarki Firefox lub zmiennej środowiskowej
5. IF sesja SSO wygaśnie podczas pobierania, THEN THE Bridge SHALL zwrócić czytelny komunikat błędu z instrukcją ponownego zalogowania
6. WHEN użytkownik nie poda listy site'ów, THE Bridge SHALL domyślnie pobrać dane dla wszystkich 9 site'ów EU11_Sites
7. WHEN użytkownik nie poda zakresu dat, THE Bridge SHALL domyślnie pobrać dane z bieżącego tygodnia ISO (poniedziałek–niedziela)
8. THE Bridge SHALL logować każdy request HTTP i jego status na stderr z prefixem `[perfectmile-bridge]`

### Wymaganie 2: Parsowanie i normalizacja komentarzy DEA

**User Story:** Jako analityk DEA, chcę mieć komentarze DEA sparsowane do ustrukturyzowanej formy, żeby móc je automatycznie analizować i kategoryzować.

#### Kryteria Akceptacji

1. WHEN surowy komentarz DEA jest dostarczony, THE Parser_Komentarzy SHALL wyodrębnić z niego: kategorię błędu, dotknięte ASIN-y (jeśli wymienione), opis przyczyny oraz nazwę site'u (jeśli wymieniona w komentarzu)
2. THE Pretty_Printer_Komentarzy SHALL sformatować sparsowany obiekt komentarza z powrotem do czytelnego tekstu
3. FOR ALL poprawnych obiektów komentarzy, parsowanie a następnie formatowanie a następnie ponowne parsowanie SHALL wyprodukować równoważny obiekt (właściwość round-trip)
4. IF komentarz nie zawiera rozpoznawalnej struktury, THEN THE Parser_Komentarzy SHALL zwrócić obiekt z kategorią "Uncategorized" i pełnym tekstem jako opisem
5. THE Parser_Komentarzy SHALL rozpoznawać standardowe kategorie DEA Miss: Late Stow, Non-Reactive Transfers, Post-SLAM/FC Rolled Freight, VPM, FC Missort, Pre-SLAM/Late SLAM, Carrier Miss, Other

### Wymaganie 3: Ręczna sumaryzacja komentarzy

**User Story:** Jako analityk DEA, chcę móc poprosić system o podsumowanie pojedynczego komentarza DEA lub grupy komentarzy, żeby szybko zrozumieć przyczynę problemu.

#### Kryteria Akceptacji

1. WHEN użytkownik przekazuje pojedynczy komentarz DEA, THE System SHALL wygenerować zwięzłe podsumowanie (maksymalnie 2 zdania) opisujące przyczynę DEA Miss
2. WHEN użytkownik przekazuje listę komentarzy DEA dla jednego site'u, THE System SHALL wygenerować podsumowanie grupowe identyfikujące dominujące przyczyny i ich częstotliwość
3. WHEN użytkownik przekazuje komentarze z wielu site'ów, THE System SHALL wygenerować podsumowanie WoW porównujące wzorce między site'ami
4. THE System SHALL w każdym podsumowaniu podać liczbę przeanalizowanych komentarzy oraz rozkład procentowy kategorii błędów

### Wymaganie 4: Uczenie się wzorców komentarzy

**User Story:** Jako analityk DEA, chcę żeby system z czasem uczył się rozpoznawać powtarzające się wzorce w komentarzach, żeby automatycznie sugerować kategorie i podsumowania dla nowych komentarzy.

#### Kryteria Akceptacji

1. WHEN użytkownik zatwierdzi sumaryzację komentarza, THE System SHALL zapisać parę (komentarz, podsumowanie) w bazie wzorców
2. WHEN nowy komentarz jest podobny do wcześniej zapamiętanego wzorca, THE System SHALL zasugerować automatyczne podsumowanie z oznaczeniem poziomu pewności (wysoki, średni, niski)
3. THE System SHALL przechowywać bazę wzorców w pliku JSON w katalogu projektu
4. WHEN baza wzorców zawiera co najmniej 10 zatwierdzonych par dla danej kategorii, THE System SHALL automatycznie sugerować podsumowania dla nowych komentarzy tej kategorii z poziomem pewności "wysoki"
5. THE System SHALL umożliwiać użytkownikowi odrzucenie sugerowanego podsumowania i podanie własnego, co zaktualizuje bazę wzorców

### Wymaganie 5: Generowanie wykresów kategorii błędów

**User Story:** Jako analityk DEA, chcę widzieć wykresy pokazujące najczęstsze kategorie błędów DEA, żeby szybko identyfikować główne przyczyny problemów.

#### Kryteria Akceptacji

1. WHEN dane DEA Misses są dostępne, THE System SHALL wygenerować wykres słupkowy pokazujący rozkład kategorii błędów (liczba wystąpień na kategorię)
2. WHEN dane obejmują wiele site'ów, THE System SHALL wygenerować wykres porównawczy z podziałem na site'y (grouped bar chart)
3. WHEN dane obejmują wiele tygodni, THE System SHALL wygenerować wykres trendowy (line chart) pokazujący zmianę liczby DEA Misses w czasie per kategoria
4. THE System SHALL generować wykresy jako pliki HTML z osadzonymi danymi, gotowe do otwarcia w przeglądarce
5. THE System SHALL w każdym wykresie zawierać tytuł, legendę, etykiety osi oraz wartości liczbowe na słupkach lub punktach danych

### Wymaganie 6: Generowanie sekcji WoW do raportu WBR

**User Story:** Jako analityk DEA, chcę automatycznie generować sekcję WoW (Week over Week) z podsumowaniem DEA Misses, żeby wkleić ją do cotygodniowego raportu WBR.

#### Kryteria Akceptacji

1. WHEN użytkownik wywołuje generowanie raportu WoW, THE System SHALL porównać dane bieżącego tygodnia z danymi poprzedniego tygodnia
2. THE System SHALL wygenerować tabelę HTML z kolumnami: Kategoria, Bieżący tydzień (count), Poprzedni tydzień (count), Delta, Trend (↑/↓/→)
3. THE System SHALL wygenerować narrację tekstową (2-3 zdania) opisującą główne zmiany WoW
4. THE System SHALL oznaczyć kategorie z pogorszeniem (wzrost DEA Misses) kolorem czerwonym i kategorie z poprawą kolorem zielonym
5. IF dane z poprzedniego tygodnia nie są dostępne, THEN THE System SHALL wygenerować raport tylko z danymi bieżącego tygodnia z adnotacją o braku danych porównawczych

### Wymaganie 7: Obsługa błędów i logowanie

**User Story:** Jako użytkownik systemu, chcę otrzymywać czytelne komunikaty błędów, żeby wiedzieć co poszło nie tak i jak to naprawić.

#### Kryteria Akceptacji

1. IF połączenie z PerfectMile nie powiedzie się z powodu braku sieci, THEN THE System SHALL zwrócić komunikat z sugestią sprawdzenia połączenia VPN
2. IF odpowiedź PerfectMile zawiera nieoczekiwany format HTML, THEN THE System SHALL zwrócić częściowe dane z ostrzeżeniem o możliwej zmianie struktury strony
3. IF plik bazy wzorców jest uszkodzony lub niedostępny, THEN THE System SHALL utworzyć nową pustą bazę wzorców i kontynuować działanie z ostrzeżeniem
4. THE System SHALL logować wszystkie operacje na stderr z prefixem `[perfectmile-dea]` zawierającym timestamp i typ operacji
