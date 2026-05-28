# Plan Implementacji: PerfectMile DEA Analyzer

## Przegląd

Implementacja systemu PerfectMile DEA Analyzer w trzech warstwach: (1) MCP Bridge w Pythonie do pobierania danych z PerfectMile, (2) moduły analizy komentarzy DEA w JavaScript (parser, printer, summarizer, pattern store), (3) generator wizualizacji i raportów WoW w JavaScript. Testy właściwości (property-based) z fast-check dla 8 zdefiniowanych właściwości poprawności. Testy jednostkowe i integracyjne dla edge case'ów i obsługi błędów.

## Zadania

- [x] 1. Implementacja parsera i printera komentarzy DEA
  - [x] 1.1 Utwórz `dea-report/js/comment-parser.js` z funkcją `parseComment(rawText)`
    - Zaimplementuj normalizację tekstu (trim, collapse whitespace)
    - Zaimplementuj ekstrakcję ASIN-ów regex: `/\b[A-Z0-9]{10}\b/g`
    - Zaimplementuj rozpoznawanie kategorii przez keyword matching (ordered by specificity): Late Stow, Non-Reactive Transfers, Post-SLAM/FC Rolled Freight, VPM, FC Missort, Pre-SLAM/Late SLAM, Carrier Miss, Uncategorized
    - Zaimplementuj ekstrakcję site code: `/\b(KTW3|SZZ1|POZ1|POZ2|LCJ2|WRO2|KTW5|BRQ2|PRG2)\b/i`
    - Zaimplementuj ekstrakcję opisu (tekst po usunięciu ASIN-ów i site code)
    - Eksportuj typ `DEACategory` i interfejs `ParsedComment`
    - _Wymagania: 2.1, 2.4, 2.5_

  - [x] 1.2 Utwórz `dea-report/js/comment-printer.js` z funkcją `formatComment(parsed)`
    - Format wyjściowy: `[Category] Description. ASINs: B0XXX, B0YYY. Site: KTW3.`
    - Pomiń sekcję "ASINs:" gdy brak ASIN-ów, pomiń "Site:" gdy brak site'u
    - _Wymagania: 2.2_

  - [x]* 1.3 Napisz test właściwości dla round-trip parsowania komentarzy
    - **Property 1: Round-trip parsowania komentarzy**
    - Dla dowolnego poprawnego `ParsedComment`, `parseComment(formatComment(parsed))` SHALL wyprodukować obiekt z tą samą kategorią, tymi samymi ASIN-ami (w dowolnej kolejności), tym samym opisem i tym samym site'em
    - Plik: `dea-report/tests/comment-parser.test.js`
    - **Waliduje: Wymagania 2.3**

  - [x]* 1.4 Napisz test właściwości dla rozpoznawania kategorii i ekstrakcji pól
    - **Property 2: Rozpoznawanie kategorii i ekstrakcja pól**
    - Dla dowolnego surowego komentarza zawierającego słowo kluczowe kategorii DEA Miss + opcjonalnie ASIN-y i kod site'u EU11, `parseComment()` SHALL zwrócić poprawną kategorię, tablicę ASIN-ów i site
    - Plik: `dea-report/tests/comment-parser.test.js`
    - **Waliduje: Wymagania 2.1, 2.5**

  - [x]* 1.5 Napisz test właściwości dla komentarzy bez rozpoznawalnej struktury
    - **Property 3: Komentarze bez rozpoznawalnej struktury (Uncategorized fallback)**
    - Dla dowolnego ciągu znaków niezawierającego słów kluczowych kategorii, `parseComment()` SHALL zwrócić kategorię `"Uncategorized"` i opis zawierający pełny oryginalny tekst
    - Plik: `dea-report/tests/comment-parser.test.js`
    - **Waliduje: Wymagania 2.4**

  - [x]* 1.6 Napisz testy jednostkowe dla parsera i printera
    - Testuj konkretne przykłady komentarzy DEA (Late Stow, VPM, Carrier Miss itp.)
    - Testuj edge cases: pusty komentarz, komentarz z wieloma ASIN-ami, komentarz z wieloma site'ami
    - Testuj formatowanie specyficznych przypadków (brak ASIN-ów, brak site'u)
    - Plik: `dea-report/tests/comment-parser.test.js`
    - _Wymagania: 2.1, 2.2, 2.4, 2.5_

- [x] 2. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 3. Implementacja sumaryzatora komentarzy
  - [x] 3.1 Utwórz `dea-report/js/comment-summarizer.js` z funkcjami sumaryzacji
    - Zaimplementuj `summarizeSingle(parsed)` — zwięzłe podsumowanie (max 2 zdania), `commentCount`, `categoryDistribution` (procenty)
    - Zaimplementuj `summarizeGroup(comments, site)` — podsumowanie grupowe z `dominantCategories` (top 3)
    - Zaimplementuj `summarizeWoW(currentWeek, previousWeek)` — porównanie WoW z `siteComparison`
    - Każde podsumowanie zawiera liczbę komentarzy i rozkład procentowy kategorii
    - _Wymagania: 3.1, 3.2, 3.3, 3.4_

  - [x]* 3.2 Napisz test właściwości dla niezmienników sumaryzacji
    - **Property 4: Niezmienniki sumaryzacji**
    - Dla dowolnej niepustej listy `ParsedComment`: (a) `commentCount` === długość listy, (b) rozkład procentowy sumuje się do 100% (±1%), (c) tekst max 2 zdania
    - Plik: `dea-report/tests/comment-summarizer.test.js`
    - **Waliduje: Wymagania 3.1, 3.4**

  - [x]* 3.3 Napisz testy jednostkowe dla sumaryzatora
    - Testuj konkretne scenariusze: pojedynczy komentarz, grupa z jednego site'u, porównanie WoW
    - Testuj edge cases: pusta lista, jeden komentarz, wszystkie komentarze tej samej kategorii
    - Plik: `dea-report/tests/comment-summarizer.test.js`
    - _Wymagania: 3.1, 3.2, 3.3, 3.4_

- [x] 4. Implementacja bazy wzorców
  - [x] 4.1 Utwórz `dea-report/js/pattern-store.js` z zarządzaniem wzorcami
    - Zaimplementuj `savePattern(comment, summary, category)` — zapis pary (komentarz, podsumowanie) z normalizacją i tokenizacją
    - Zaimplementuj `findSimilarPattern(comment)` — wyszukanie podobnego wzorca przez Jaccard similarity na tokenach
    - Zaimplementuj `rejectAndSave(comment, newSummary, category)` — odrzucenie sugestii i zapis nowego wzorca
    - Zaimplementuj normalizację: lowercase, usunięcie ASIN-ów, dat, liczb
    - Zaimplementuj progi pewności: >= 0.8 → high, >= 0.5 → medium, >= 0.3 → low, < 0.3 → null
    - Auto-suggest "high" gdy kategoria ma >= 10 zatwierdzonych par
    - Persystencja w pliku `patterns.json` (JSON) z obsługą uszkodzonego/brakującego pliku
    - _Wymagania: 4.1, 4.2, 4.3, 4.4, 4.5, 7.3_

  - [x]* 4.2 Napisz test właściwości dla round-trip bazy wzorców
    - **Property 5: Round-trip bazy wzorców**
    - Po `savePattern()` i serializacji do JSON, deserializacja i `findSimilarPattern()` z identycznym komentarzem SHALL zwrócić dopasowanie z similarity >= 0.8. `JSON.parse(JSON.stringify(store))` SHALL wyprodukować równoważny obiekt
    - Plik: `dea-report/tests/pattern-store.test.js`
    - **Waliduje: Wymagania 4.1, 4.2, 4.3, 4.4**

  - [x]* 4.3 Napisz testy jednostkowe dla bazy wzorców
    - Testuj CRUD operacje: zapis, wyszukanie, odrzucenie
    - Testuj obsługę uszkodzonego pliku patterns.json (tworzenie nowej bazy)
    - Testuj progi pewności z konkretnymi wartościami similarity
    - Plik: `dea-report/tests/pattern-store.test.js`
    - _Wymagania: 4.1, 4.2, 4.3, 4.4, 4.5, 7.3_

- [x] 5. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 6. Implementacja generatora wykresów HTML
  - [x] 6.1 Utwórz `dea-report/js/chart-generator.js` z generowaniem wykresów
    - Zaimplementuj `generateBarChart(data)` — wykres słupkowy rozkładu kategorii (CategoryCount[])
    - Zaimplementuj `generateGroupedBarChart(data)` — wykres porównawczy per site (SiteCategoryCount[])
    - Zaimplementuj `generateTrendChart(data)` — wykres trendowy line chart (WeeklyCategoryCount[])
    - Standalone HTML z inline `<canvas>` i JavaScript (Canvas 2D API, brak zależności zewnętrznych)
    - Stała paleta 8 kolorów dla kategorii, responsywny layout
    - Każdy wykres zawiera: tytuł, legendę, etykiety osi, wartości liczbowe
    - _Wymagania: 5.1, 5.2, 5.3, 5.4, 5.5_

  - [x]* 6.2 Napisz test właściwości dla kompletności danych w wykresach
    - **Property 6: Kompletność danych w wykresach**
    - Dla dowolnej niepustej tablicy danych wejściowych, wygenerowany HTML SHALL: (a) zawierać `<html>` i `<canvas>`, (b) zawierać nazwy wszystkich kategorii, (c) zawierać wszystkie wartości liczbowe, (d) zawierać tytuł, legendę i etykiety osi
    - Plik: `dea-report/tests/chart-generator.test.js`
    - **Waliduje: Wymagania 5.1, 5.2, 5.3, 5.4, 5.5**

  - [x]* 6.3 Napisz testy jednostkowe dla generatora wykresów
    - Testuj generowanie konkretnych wykresów z known data
    - Testuj poprawność struktury HTML
    - Plik: `dea-report/tests/chart-generator.test.js`
    - _Wymagania: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 7. Implementacja raportu WoW
  - [x] 7.1 Utwórz `dea-report/js/wow-report.js` z generowaniem raportu WoW
    - Zaimplementuj `generateWoWReport(currentWeek, previousWeek)` zwracający `{ tableHtml, narrative, hasComparison }`
    - Tabela HTML: kolumny Kategoria | Bieżący tydzień | Poprzedni tydzień | Delta | Trend (↑/↓/→)
    - Kodowanie kolorów: czerwony (#fde8e8 / #e74c3c) dla pogorszenia (delta > 0), zielony (#e8fde8 / #27ae60) dla poprawy (delta < 0)
    - Styl inline (email-compatible, wzorowany na istniejącym `reporter.js`)
    - Narracja tekstowa: 2-3 zdania opisujące główne zmiany WoW
    - Obsługa braku danych poprzedniego tygodnia (previousWeek === null): raport bez porównania + adnotacja
    - _Wymagania: 6.1, 6.2, 6.3, 6.4, 6.5_

  - [x]* 7.2 Napisz test właściwości dla poprawności delty WoW z kodowaniem kolorów
    - **Property 7: Poprawność delty WoW z kodowaniem kolorów**
    - Dla dowolnych dwóch tablic `CategoryCount[]`: (a) delta === currentCount - previousCount, (b) trend ↑ gdy delta > 0, ↓ gdy delta < 0, → gdy delta = 0, (c) kolor czerwony dla delta > 0, (d) kolor zielony dla delta < 0
    - Plik: `dea-report/tests/wow-report.test.js`
    - **Waliduje: Wymagania 6.1, 6.2, 6.4**

  - [x]* 7.3 Napisz test właściwości dla długości narracji WoW
    - **Property 8: Długość narracji WoW**
    - Dla dowolnych danych WoW, narracja SHALL zawierać od 2 do 3 zdań (liczone jako sekwencje zakończone `.`, `!` lub `?`)
    - Plik: `dea-report/tests/wow-report.test.js`
    - **Waliduje: Wymagania 6.3**

  - [x]* 7.4 Napisz testy jednostkowe dla raportu WoW
    - Testuj konkretne scenariusze: poprawa, pogorszenie, brak zmian, brak danych poprzedniego tygodnia
    - Testuj poprawność struktury HTML tabeli
    - Plik: `dea-report/tests/wow-report.test.js`
    - _Wymagania: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 8. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 9. Implementacja MCP Bridge do PerfectMile
  - [x] 9.1 Utwórz strukturę katalogów `mcp-bridges/perfectmile/` i plik `mcp_bridge_perfectmile.py`
    - Zaimplementuj serwer MCP z narzędziem `perfectmile_dea_comments(sites?, date_start?, date_end?)`
    - Wzoruj się na istniejącym `mcp_bridge_skynet.py` dla struktury i wzorców
    - Zaimplementuj autoryzację: preferuj zmienną `PERFECTMILE_COOKIE`, fallback na `browser_cookie3.firefox()`
    - Zaimplementuj parsowanie HTML z PerfectMile (BeautifulSoup4) — ekstrakcja tabeli DEA Misses
    - Zwracaj JSON: `[{site, date, subbucket, comment, value}]`
    - Domyślne wartości: wszystkie 9 site'ów EU11 gdy brak parametru `sites`, bieżący tydzień ISO gdy brak dat
    - Logowanie na stderr z prefixem `[perfectmile-bridge]`
    - _Wymagania: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8_

  - [x] 9.2 Zaimplementuj obsługę błędów w MCP Bridge
    - Brak sieci / timeout → komunikat o VPN
    - HTTP 401 / redirect SSO → komunikat o wygaśnięciu sesji
    - HTTP 5xx → komunikat o błędzie serwera
    - Nieoczekiwany format HTML → częściowe dane + ostrzeżenie
    - Brak cookies → komunikat o braku cookies SSO
    - _Wymagania: 1.5, 7.1, 7.2, 7.4_

  - [x]* 9.3 Napisz testy integracyjne dla MCP Bridge z mockowanymi odpowiedziami HTTP
    - Testuj parsowanie representative HTML samples z PerfectMile
    - Testuj obsługę błędów: timeout, 401, 5xx, nieoczekiwany format
    - Testuj domyślne wartości parametrów (sites, daty)
    - Plik: `mcp-bridges/perfectmile/test_mcp_bridge_perfectmile.py`
    - _Wymagania: 1.1, 1.2, 1.3, 1.5, 1.6, 1.7, 7.1, 7.2_

- [x] 10. Integracja i podłączenie komponentów
  - [x] 10.1 Podłącz MCP Bridge do modułu analizy
    - Dodaj konfigurację MCP Bridge do `.kiro/settings/mcp.json` (ścieżka do `mcp_bridge_perfectmile.py`)
    - Upewnij się, że wyjście Bridge'a (JSON) jest kompatybilne z wejściem parsera (`parseComment`)
    - Dodaj logowanie na stderr z prefixem `[perfectmile-dea]` w modułach Node.js
    - _Wymagania: 1.1, 7.4_

  - [x] 10.2 Utwórz moduł orkiestracji łączący parser → summarizer → chart generator → wow report
    - Zaimplementuj przepływ: surowe komentarze → parsowanie → agregacja kategorii → wykresy + raport WoW
    - Eksportuj funkcje orkiestracji do użycia przez Kiro
    - _Wymagania: 3.2, 3.3, 5.1, 6.1_

  - [x]* 10.3 Napisz testy integracyjne dla pełnego przepływu danych
    - Testuj end-to-end: surowe komentarze → parsowanie → sumaryzacja → wykres + raport WoW
    - Testuj z representative sample danych DEA
    - Plik: `dea-report/tests/integration.test.js`
    - _Wymagania: 2.1, 3.1, 5.1, 6.1_

- [x] 11. Checkpoint końcowy — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

## Uwagi

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie odwołuje się do konkretnych wymagań dla traceability
- Checkpointy zapewniają inkrementalną walidację
- Testy właściwości walidują uniwersalne właściwości poprawności (Properties 1-8 z design.md)
- Testy jednostkowe walidują konkretne przykłady i edge cases
- MCP Bridge (Python) testowany jest testami integracyjnymi z mockowanym HTTP, nie PBT
