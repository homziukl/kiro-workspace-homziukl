# Dokument Wymagań

## Wprowadzenie

Rozszerzenie przeglądarki Firefox działające jako menedżer skryptów użytkownika (userscripts), wzorowane na Tampermonkey, dostosowane do środowiska narzędzi wewnętrznych Amazon. Rozszerzenie umożliwia instalację, edycję, zarządzanie i wstrzykiwanie skryptów JavaScript na stronach internetowych na podstawie wzorców URL, z uwzględnieniem specyfiki ekosystemu Amazon (SSO, narzędzia wewnętrzne). Celem jest osiągnięcie pełnej parytetu funkcjonalnego 1:1 z Tampermonkey, włącznie z kompletnym GM_API, wszystkimi dyrektywami nagłówka, zarządzaniem zasobami, synchronizacją w chmurze, koszem na skrypty, snapshotami wersji i wdrożeniem korporacyjnym.

## Słownik

- **Rozszerzenie**: Rozszerzenie przeglądarki Firefox (browser extension) będące przedmiotem tego dokumentu
- **Skrypt_Użytkownika**: Skrypt JavaScript instalowany i zarządzany przez Rozszerzenie, wstrzykiwany na strony zgodnie ze zdefiniowanymi wzorcami URL
- **Menedżer_Skryptów**: Moduł Rozszerzenia odpowiedzialny za operacje CRUD na Skryptach_Użytkownika (instalacja, edycja, usuwanie, włączanie/wyłączanie)
- **Silnik_Wstrzykiwania**: Moduł Rozszerzenia odpowiedzialny za dopasowywanie URL i wstrzykiwanie Skryptów_Użytkownika do stron
- **Edytor_Skryptów**: Wbudowany edytor kodu z podświetlaniem składni do tworzenia i modyfikacji Skryptów_Użytkownika
- **Panel_Popup**: Interfejs popup Rozszerzenia wyświetlany po kliknięciu ikony w pasku narzędzi
- **Strona_Opcji**: Pełnostronicowy interfejs konfiguracji i zarządzania Rozszerzeniem
- **Nagłówek_Meta**: Blok komentarzy na początku Skryptu_Użytkownika definiujący metadane (nazwa, opis, wzorce URL, uprawnienia)
- **GM_API**: Zestaw funkcji API udostępnianych Skryptom_Użytkownika (np. GM_xmlhttpRequest, GM_setValue, GM_getValue)
- **Wzorzec_URL**: Wzorzec dopasowania adresów URL (match pattern lub wyrażenie regularne) określający, na których stronach Skrypt_Użytkownika ma być wstrzykiwany
- **Magazyn_Danych**: Lokalne przechowywanie danych Rozszerzenia (skrypty, ustawienia, dane GM_API) z wykorzystaniem browser storage API
- **Sandbox**: Izolowane środowisko wykonawcze zapewniające bezpieczeństwo uruchamianych Skryptów_Użytkownika
- **Zasób_Zewnętrzny**: Plik zadeklarowany dyrektywą `@resource` w Nagłówku_Meta (CSS, tekst, obraz), pobierany i cache'owany lokalnie, dostępny przez GM_getResourceText i GM_getResourceURL
- **Kosz_Skryptów**: Tymczasowe miejsce przechowywania usuniętych Skryptów_Użytkownika umożliwiające ich odzyskanie przed trwałym usunięciem
- **Snapshot_Wersji**: Zapisana kopia poprzedniej wersji Skryptu_Użytkownika, tworzona automatycznie przy każdym zapisie, umożliwiająca przywrócenie wcześniejszego stanu
- **Synchronizacja_Chmurowa**: Mechanizm synchronizacji Skryptów_Użytkownika i ustawień między urządzeniami za pośrednictwem browser sync API lub dedykowanego backendu
- **Biała_Lista_Domen**: Globalna lista domen, na których Rozszerzenie jest aktywne, niezależnie od per-skryptowych wzorców @match/@exclude
- **Czarna_Lista_Domen**: Globalna lista domen, na których Rozszerzenie jest wyłączone, niezależnie od per-skryptowych wzorców @match/@exclude
- **Wdrożenie_Korporacyjne**: Mechanizm zarządzanej instalacji i konfiguracji Rozszerzenia w środowisku enterprise (managed storage, provisioning JSON, extension ID)
- **Pretty_Printer**: Moduł formatujący obiekty metadanych z powrotem do prawidłowego bloku Nagłówka_Meta
- **unsafeWindow**: Bezpośrednia referencja do obiektu `window` strony docelowej, omijająca izolację Sandboxa
- **Nasłuchiwacz_Zmian_Wartości**: Callback zarejestrowany przez GM_addValueChangeListener, wywoływany przy zmianie wartości w Magazynie_Danych (lokalnej lub zdalnej)
- **Lazy_Injection**: Mechanizm leniwego wstrzykiwania skryptów, uruchamiający skrypt dopiero po pojawieniu się docelowego elementu DOM (via MutationObserver)
- **Profiler_Skryptów**: Moduł mierzący czas wykonania, zużycie pamięci, liczbę operacji DOM i żądań sieciowych per Skrypt_Użytkownika per załadowanie strony
- **Throttling**: Technika ograniczania częstotliwości wywoływania funkcji do maksymalnie raz na określony interwał czasowy
- **Debouncing**: Technika opóźniania wywołania funkcji do momentu, gdy minie określony czas od ostatniego wywołania
- **Cache_Prekompilacji**: Mechanizm cache'owania skompilowanych skryptów jako zoptymalizowanych blobów, unikający ponownego parsowania przy kolejnych ładowaniach stron
- **Ładowanie_Warunkowe**: Mechanizm ewaluacji warunków (obecność elementu, pora dnia, dzień tygodnia) przed wstrzyknięciem skryptu
- **Live_Reload**: Mechanizm automatycznego ponownego wstrzykiwania skryptu na pasujących kartach po zapisaniu zmian w edytorze, bez przeładowania strony
- **Transpiler_TypeScript**: Moduł transpilujący kod TypeScript do JavaScript w przeglądarce, z obsługą definicji typów GM_API
- **Biblioteka_Snippetów**: Wbudowana kolekcja gotowych fragmentów kodu (snippetów) dostępna z poziomu Edytora_Skryptów
- **Marketplace**: Wewnętrzny katalog Skryptów_Użytkownika z wersjonowaniem, ocenami, licznikiem instalacji i systemem recenzji
- **Skrypt_Wieloplikowy**: Skrypt_Użytkownika składający się z wielu plików (modułów ES), bundlowanych przed wstrzyknięciem
- **Debugger_Wbudowany**: Moduł debugowania zintegrowany z Edytorem_Skryptów, umożliwiający ustawianie breakpointów, krokowe wykonanie i inspekcję zmiennych
- **Łańcuch_Skryptów**: Zdefiniowana sekwencja Skryptów_Użytkownika wykonywanych kolejno, gdzie wynik jednego skryptu jest przekazywany jako wejście do następnego
- **Harmonogram_Skryptów**: Mechanizm planowania wykonania skryptów w określonych porach (cron-like), działający w tle przez service worker
- **Wyzwalacz_Zdarzeń**: Mechanizm uruchamiania skryptów w odpowiedzi na zdarzenia przeglądarki (nowa karta, zmiana połączenia, bezczynność systemu)
- **Makro**: Zarejestrowana sekwencja akcji użytkownika (kliknięcia, wpisywanie, przewijanie) na stronie, możliwa do odtworzenia i eksportu jako Skrypt_Użytkownika
- **Panel_Uprawnień**: Wizualny interfejs prezentujący mapę uprawnień: który skrypt ma dostęp do których domen, API i danych
- **Dziennik_Audytu**: Pełna historia operacji per Skrypt_Użytkownika: uruchomienia, wysłane żądania, zapisane dane, zmodyfikowane elementy DOM
- **Sieć_Piaskownicy**: Mechanizm per-skryptowego limitowania żądań sieciowych (rate limiting, timeout, budżet transferu)
- **Weryfikacja_Integralności**: Mechanizm obliczania i weryfikacji hashy zawartości skryptów w celu wykrywania nieautoryzowanych modyfikacji
- **Motyw_Interfejsu**: Konfiguracja wyglądu UI Rozszerzenia (ciemny/jasny), stosowana spójnie do edytora, Strony_Opcji i Panelu_Popup
- **Folder_Skryptów**: Logiczna grupa Skryptów_Użytkownika umożliwiająca organizację, zbiorcze włączanie/wyłączanie i kolorowe oznaczenia
- **Szybkie_Akcje**: Skróty klawiszowe i paleta poleceń umożliwiające szybkie wykonywanie typowych operacji w Rozszerzeniu
- **Pulpit**: Strona główna w Stronie_Opcji prezentująca podsumowanie: aktywne skrypty, błędy, najczęściej używane skrypty, oś czasu aktywności
- **Centrum_Powiadomień**: Centralne miejsce agregujące powiadomienia Rozszerzenia: aktualizacje, błędy, konflikty synchronizacji, alerty bezpieczeństwa
- **Tryb_CSS**: Dedykowany tryb dla skryptów zawierających wyłącznie CSS, z uproszczonym edytorem i podglądem na żywo
- **Mockowanie_API**: Mechanizm przechwytywania i zastępowania odpowiedzi API na stronach, z wizualnym edytorem reguł
- **Framework_Testowy**: Wbudowany runner testów dla Skryptów_Użytkownika z funkcjami asercji i panelem wyników

## Wymagania

### Wymaganie 1: Instalacja Skryptów Użytkownika

**User Story:** Jako użytkownik, chcę instalować skrypty użytkownika z różnych źródeł, aby rozszerzać funkcjonalność odwiedzanych stron.

#### Kryteria Akceptacji

1. WHEN użytkownik otwiera plik z rozszerzeniem `.user.js` w przeglądarce, THE Rozszerzenie SHALL wyświetlić dialog instalacji zawierający nazwę, opis, wersję, autora i listę wymaganych uprawnień Skryptu_Użytkownika
2. WHEN użytkownik potwierdza instalację w dialogu, THE Menedżer_Skryptów SHALL zapisać Skrypt_Użytkownika w Magazynie_Danych i aktywować go
3. WHEN użytkownik klika przycisk "Nowy skrypt" w Stronie_Opcji, THE Menedżer_Skryptów SHALL utworzyć nowy Skrypt_Użytkownika z domyślnym szablonem Nagłówka_Meta i otworzyć go w Edytorze_Skryptów
4. IF plik `.user.js` zawiera nieprawidłowy Nagłówek_Meta, THEN THE Rozszerzenie SHALL wyświetlić komunikat błędu wskazujący brakujące lub nieprawidłowe pola metadanych
5. WHEN użytkownik wkleja URL skryptu w Stronie_Opcji, THE Menedżer_Skryptów SHALL pobrać skrypt z podanego URL i wyświetlić dialog instalacji

### Wymaganie 2: Zarządzanie Skryptami Użytkownika

**User Story:** Jako użytkownik, chcę zarządzać zainstalowanymi skryptami (włączać, wyłączać, usuwać, aktualizować), aby kontrolować działanie Rozszerzenia.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL wyświetlać listę zainstalowanych Skryptów_Użytkownika z nazwą, wersją, statusem (włączony/wyłączony) i datą ostatniej modyfikacji
2. WHEN użytkownik przełącza przełącznik statusu Skryptu_Użytkownika, THE Menedżer_Skryptów SHALL zmienić status Skryptu_Użytkownika na włączony lub wyłączony w ciągu 200ms
3. WHEN użytkownik klika przycisk usunięcia Skryptu_Użytkownika i potwierdza operację, THE Menedżer_Skryptów SHALL przenieść Skrypt_Użytkownika i powiązane dane do Kosza_Skryptów zamiast trwałego usunięcia
4. WHEN Skrypt_Użytkownika posiada zdefiniowany URL aktualizacji w Nagłówku_Meta, THE Menedżer_Skryptów SHALL sprawdzać dostępność nowej wersji co 24 godziny
5. WHEN nowa wersja Skryptu_Użytkownika jest dostępna, THE Menedżer_Skryptów SHALL wyświetlić powiadomienie z informacją o dostępnej aktualizacji i umożliwić użytkownikowi zatwierdzenie lub odrzucenie aktualizacji
6. WHEN użytkownik zmienia kolejność Skryptów_Użytkownika metodą drag-and-drop, THE Menedżer_Skryptów SHALL zachować nową kolejność wykonywania skryptów

### Wymaganie 3: Wstrzykiwanie Skryptów na Strony

**User Story:** Jako użytkownik, chcę aby moje skrypty były automatycznie wstrzykiwane na odpowiednie strony, aby modyfikować ich zachowanie bez ręcznej interwencji.

#### Kryteria Akceptacji

1. WHEN użytkownik nawiguje do strony, THE Silnik_Wstrzykiwania SHALL dopasować URL strony do Wzorców_URL zdefiniowanych w Nagłówkach_Meta aktywnych Skryptów_Użytkownika
2. WHEN URL strony pasuje do Wzorca_URL Skryptu_Użytkownika, THE Silnik_Wstrzykiwania SHALL wstrzyknąć Skrypt_Użytkownika w kontekście strony zgodnie z dyrektywą `@run-at` (document-start, document-end, document-idle)
3. THE Silnik_Wstrzykiwania SHALL obsługiwać wzorce dopasowania w formatach: match patterns (np. `*://*.amazon.com/*`), wyrażenia regularne i wzorce glob
4. WHILE Skrypt_Użytkownika jest wyłączony, THE Silnik_Wstrzykiwania SHALL pomijać ten skrypt podczas dopasowywania i wstrzykiwania
5. WHEN wiele Skryptów_Użytkownika pasuje do tej samej strony, THE Silnik_Wstrzykiwania SHALL wstrzyknąć skrypty w kolejności zdefiniowanej przez użytkownika w Menedżerze_Skryptów
6. IF Skrypt_Użytkownika zawiera błąd wykonania, THEN THE Rozszerzenie SHALL przechwycić błąd, zalogować go w konsoli Rozszerzenia i kontynuować wykonywanie pozostałych skryptów
7. WHEN Skrypt_Użytkownika deklaruje dyrektywę `@noframes`, THE Silnik_Wstrzykiwania SHALL wstrzyknąć skrypt wyłącznie w kontekście głównej ramki strony, pomijając wszystkie elementy iframe

### Wymaganie 4: GM_API — Podstawowe Funkcje

**User Story:** Jako autor skryptów, chcę mieć dostęp do podstawowych funkcji GM_API (żądania HTTP, style, powiadomienia, schowek, karty, menu), aby moje skrypty mogły wykonywać operacje niedostępne w standardowym kontekście strony.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_xmlhttpRequest` umożliwiającą wykonywanie żądań HTTP bez ograniczeń CORS
2. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_addStyle` do wstrzykiwania arkuszy stylów CSS na stronę
3. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_notification` do wyświetlania powiadomień systemowych
4. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_setClipboard` do kopiowania tekstu do schowka systemowego
5. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_openInTab` do otwierania nowych kart przeglądarki z opcjami (active, insert, setParent)
6. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_registerMenuCommand` do rejestrowania poleceń w menu kontekstowym Rozszerzenia, zwracając identyfikator polecenia
7. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_unregisterMenuCommand(menuCmdId)` do wyrejestrowania wcześniej zarejestrowanego polecenia menu na podstawie identyfikatora
8. WHEN Skrypt_Użytkownika deklaruje wymagane funkcje GM_API w dyrektywie `@grant` Nagłówka_Meta, THE Rozszerzenie SHALL udostępnić wyłącznie zadeklarowane funkcje temu skryptowi
9. IF Skrypt_Użytkownika wywołuje funkcję GM_API bez odpowiedniej deklaracji `@grant`, THEN THE Rozszerzenie SHALL zgłosić błąd z komunikatem wskazującym brakującą deklarację

### Wymaganie 5: GM_API — Przechowywanie Danych (Storage)

**User Story:** Jako autor skryptów, chcę trwale przechowywać dane, nasłuchiwać zmian i zarządzać kluczami w izolowanym magazynie per-skrypt, aby moje skrypty mogły zachowywać stan między sesjami i reagować na zmiany danych.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcje `GM_setValue(key, value)` i `GM_getValue(key, defaultValue)` do trwałego przechowywania i odczytu danych w Magazynie_Danych, izolowanych per Skrypt_Użytkownika
2. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_deleteValue(key)` do usuwania pojedynczego klucza z Magazynu_Danych danego skryptu
3. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_listValues()` zwracającą tablicę wszystkich kluczy zapisanych w Magazynie_Danych danego skryptu
4. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_setValues(values)` do atomowego zapisu wielu par klucz-wartość jednocześnie w Magazynie_Danych
5. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_getValues(keysOrDefaults)` do odczytu wielu wartości jednocześnie, przyjmując tablicę kluczy lub obiekt klucz-domyślna_wartość
6. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_deleteValues(keys)` do atomowego usunięcia wielu kluczy jednocześnie z Magazynu_Danych
7. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_addValueChangeListener(key, callback)` rejestrującą Nasłuchiwacz_Zmian_Wartości, gdzie callback otrzymuje parametry: key, old_value, new_value, remote (boolean wskazujący czy zmiana pochodzi z innej karty)
8. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_removeValueChangeListener(listenerId)` do wyrejestrowania wcześniej zarejestrowanego Nasłuchiwacza_Zmian_Wartości na podstawie identyfikatora zwróconego przez GM_addValueChangeListener
9. FOR ALL operacji GM_setValue a następnie GM_getValue z tym samym kluczem, odczytana wartość SHALL być identyczna z zapisaną wartością (właściwość round-trip)
10. FOR ALL operacji GM_setValues a następnie GM_getValues z tymi samymi kluczami, odczytane wartości SHALL być identyczne z zapisanymi wartościami (właściwość round-trip dla operacji batch)

### Wymaganie 6: GM_API — DOM i Elementy

**User Story:** Jako autor skryptów, chcę programowo dodawać elementy DOM na stronę oraz mieć dostęp do obiektu window strony, aby w pełni kontrolować zawartość i zachowanie strony.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_addElement(tag_name, attributes)` do tworzenia elementu DOM o podanym tagu i atrybutach, dodawanego do elementu `<head>` lub `<body>` strony
2. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_addElement(parent_node, tag_name, attributes)` do tworzenia elementu DOM o podanym tagu i atrybutach, dodawanego jako dziecko wskazanego parent_node
3. WHEN Skrypt_Użytkownika wywołuje GM_addElement z tagiem `script`, THE Rozszerzenie SHALL utworzyć element `<script>` z podanymi atrybutami (src, textContent, type) i wstrzyknąć go na stronę
4. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika obiekt `unsafeWindow` zapewniający bezpośredni dostęp do obiektu `window` strony docelowej, omijając izolację Sandboxa
5. WHEN Skrypt_Użytkownika deklaruje `@grant unsafeWindow`, THE Rozszerzenie SHALL udostępnić referencję unsafeWindow do kontekstu wykonania skryptu
6. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `window.close` umożliwiającą zamknięcie bieżącej karty przeglądarki z poziomu skryptu
7. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `window.focus` umożliwiającą przeniesienie fokusu na bieżącą kartę przeglądarki

### Wymaganie 7: GM_API — Sieć i Pobieranie

**User Story:** Jako autor skryptów, chcę pobierać pliki, przechwytywać żądania HTTP i zarządzać ciasteczkami, aby moje skrypty mogły w pełni kontrolować komunikację sieciową.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_download(details)` do pobierania plików, gdzie details zawiera: url, name, headers, saveAs, onload, onerror, onprogress, ontimeout
2. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_download(url, name)` jako skróconą formę pobierania pliku z podanego URL pod wskazaną nazwą
3. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_webRequest(rules, listener)` do przechwytywania i modyfikowania żądań HTTP zgodnie z podanymi regułami (redirect, cancel)
4. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_cookie.list(details, callback)` do listowania ciasteczek dla podanej domeny, gdzie details zawiera: url, domain, name, path
5. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_cookie.set(details, callback)` do ustawiania ciasteczka z podanymi parametrami (url, name, value, domain, path, secure, httpOnly, expirationDate)
6. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_cookie.delete(details, callback)` do usuwania ciasteczka identyfikowanego przez url, name i ewentualnie path
7. WHEN Skrypt_Użytkownika wywołuje GM_cookie bez deklaracji `@grant GM_cookie` w Nagłówku_Meta, THE Rozszerzenie SHALL zgłosić błąd z komunikatem wskazującym brakującą deklarację

### Wymaganie 8: GM_API — Karty i Komunikacja Międzykartowa

**User Story:** Jako autor skryptów, chcę komunikować się między kartami przeglądarki i zarządzać obiektami kart, aby moje skrypty mogły koordynować działanie w wielu oknach.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_getTab(callback)` zwracającą trwały obiekt karty powiązany z bieżącą kartą przeglądarki, umożliwiający przechowywanie danych per-karta
2. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_saveTab(tab, callback)` do zapisywania zmodyfikowanego obiektu karty z powrotem do trwałego magazynu
3. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_getTabs(callback)` zwracającą obiekt zawierający wszystkie obiekty kart ze wszystkich otwartych kart, umożliwiający komunikację międzykartową
4. FOR ALL operacji GM_getTab a następnie GM_saveTab a następnie GM_getTab, odczytany obiekt karty SHALL zawierać zapisane dane (właściwość round-trip)

### Wymaganie 9: GM_API — Narzędzia i Informacje

**User Story:** Jako autor skryptów, chcę mieć dostęp do informacji o skrypcie, środowisku wykonawczym, logowania i kontroli audio, aby moje skrypty mogły adaptować się do kontekstu i diagnozować problemy.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika obiekt `GM_info` zawierający metadane skryptu (script.name, script.version, script.author, script.description, script.includes, script.matches, script.excludes, script.resources) oraz informacje o środowisku (scriptHandler, version, scriptMetaStr)
2. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_log(message)` do logowania wiadomości w konsoli Rozszerzenia, z automatycznym prefiksem nazwy skryptu
3. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_getResourceText(name)` zwracającą tekstową zawartość Zasobu_Zewnętrznego zadeklarowanego dyrektywą `@resource` o podanej nazwie
4. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_getResourceURL(name)` zwracającą Base64 Data URI Zasobu_Zewnętrznego zadeklarowanego dyrektywą `@resource` o podanej nazwie
5. IF Skrypt_Użytkownika wywołuje GM_getResourceText lub GM_getResourceURL z nazwą niezadeklarowaną w `@resource`, THEN THE Rozszerzenie SHALL zgłosić błąd z komunikatem wskazującym brakującą deklarację zasobu
6. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika API `GM_audio` z funkcjami: setMute(mute), getState(), addStateChangeListener(callback), removeStateChangeListener(listenerId) do kontroli stanu audio bieżącej karty
7. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika zdarzenie `window.onurlchange` wywoływane przy zmianie URL w aplikacjach SPA (Single Page Application), umożliwiające detekcję nawigacji bez przeładowania strony

### Wymaganie 10: Edytor Skryptów

**User Story:** Jako autor skryptów, chcę edytować skrypty w wbudowanym edytorze z podświetlaniem składni, aby wygodnie tworzyć i modyfikować kod.

#### Kryteria Akceptacji

1. THE Edytor_Skryptów SHALL wyświetlać kod Skryptu_Użytkownika z podświetlaniem składni JavaScript, numeracją linii i automatycznym wcięciem
2. WHEN użytkownik edytuje Nagłówek_Meta, THE Edytor_Skryptów SHALL walidować strukturę nagłówka w czasie rzeczywistym i podświetlać błędy
3. WHEN użytkownik naciska Ctrl+S w Edytorze_Skryptów, THE Menedżer_Skryptów SHALL zapisać bieżącą wersję Skryptu_Użytkownika w Magazynie_Danych
4. THE Edytor_Skryptów SHALL obsługiwać wyszukiwanie i zamianę tekstu (Ctrl+F, Ctrl+H)
5. THE Edytor_Skryptów SHALL oferować autouzupełnianie dla funkcji GM_API zadeklarowanych w dyrektywie `@grant`

### Wymaganie 11: Import i Eksport Skryptów

**User Story:** Jako użytkownik, chcę importować i eksportować skrypty, aby przenosić je między urządzeniami i tworzyć kopie zapasowe.

#### Kryteria Akceptacji

1. WHEN użytkownik klika "Eksportuj wszystkie" w Stronie_Opcji, THE Menedżer_Skryptów SHALL wygenerować plik ZIP zawierający wszystkie Skrypty_Użytkownika wraz z ich ustawieniami i danymi GM_API
2. WHEN użytkownik wybiera plik ZIP do importu, THE Menedżer_Skryptów SHALL zaimportować Skrypty_Użytkownika z pliku, wyświetlając listę skryptów do zatwierdzenia przed importem
3. THE Menedżer_Skryptów SHALL umożliwiać eksport pojedynczego Skryptu_Użytkownika jako pliku `.user.js`
4. WHEN importowany Skrypt_Użytkownika ma tę samą nazwę co istniejący, THE Menedżer_Skryptów SHALL zapytać użytkownika czy nadpisać istniejący skrypt, zachować oba, czy anulować import tego skryptu
5. FOR ALL prawidłowych Skryptów_Użytkownika, eksport a następnie import SHALL zachować identyczną treść skryptu, metadane i dane GM_API (właściwość round-trip)

### Wymaganie 12: Interfejs Użytkownika — Panel Popup

**User Story:** Jako użytkownik, chcę szybko przeglądać i kontrolować skrypty aktywne na bieżącej stronie z poziomu panelu popup.

#### Kryteria Akceptacji

1. WHEN użytkownik klika ikonę Rozszerzenia w pasku narzędzi, THE Panel_Popup SHALL wyświetlić listę Skryptów_Użytkownika dopasowanych do bieżącej strony z przełącznikami włącz/wyłącz
2. THE Panel_Popup SHALL wyświetlać globalny przełącznik umożliwiający włączenie lub wyłączenie całego Rozszerzenia
3. WHEN użytkownik klika nazwę Skryptu_Użytkownika w Panelu_Popup, THE Rozszerzenie SHALL otworzyć Edytor_Skryptów dla tego skryptu w nowej karcie
4. THE Panel_Popup SHALL wyświetlać liczbę aktywnych skryptów na bieżącej stronie jako badge na ikonie Rozszerzenia
5. WHEN żaden Skrypt_Użytkownika nie pasuje do bieżącej strony, THE Panel_Popup SHALL wyświetlić komunikat "Brak aktywnych skryptów na tej stronie" i przycisk "Utwórz skrypt dla tej strony"

### Wymaganie 13: Bezpieczeństwo i Sandboxing

**User Story:** Jako użytkownik, chcę aby Rozszerzenie zapewniało bezpieczeństwo wykonywania skryptów, aby chronić moje dane i przeglądarkę.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL wykonywać każdy Skrypt_Użytkownika w izolowanym Sandboxie, uniemożliwiając bezpośredni dostęp do wewnętrznych API Rozszerzenia
2. THE Rozszerzenie SHALL izolować dane GM_setValue/GM_getValue per Skrypt_Użytkownika, uniemożliwiając jednemu skryptowi odczyt danych innego skryptu
3. WHEN Skrypt_Użytkownika deklaruje `@grant none`, THE Rozszerzenie SHALL uruchomić skrypt bezpośrednio w kontekście strony bez dostępu do GM_API
4. THE Rozszerzenie SHALL obsługiwać nagłówki Content Security Policy (CSP) stron, wstrzykując skrypty w sposób zgodny z polityką bezpieczeństwa przeglądarki Firefox
5. IF Skrypt_Użytkownika próbuje uzyskać dostęp do zasobu spoza zadeklarowanych domen w `@connect`, THEN THE Rozszerzenie SHALL zablokować żądanie i zalogować próbę naruszenia
6. THE Rozszerzenie SHALL szyfrować dane wrażliwe przechowywane w Magazynie_Danych z wykorzystaniem klucza powiązanego z profilem przeglądarki
7. WHEN Skrypt_Użytkownika deklaruje dyrektywę `@sandbox` z wartością (raw, JavaScript, DOM), THE Rozszerzenie SHALL uruchomić skrypt w odpowiednim trybie sandboxa kontrolującym poziom izolacji od strony

### Wymaganie 14: Kompatybilność z Firefox i Manifest

**User Story:** Jako użytkownik Firefox, chcę aby Rozszerzenie działało stabilnie z aktualną wersją przeglądarki i spełniało wymagania Mozilla Add-ons.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL być zbudowane z wykorzystaniem Manifest V2 API przeglądarki Firefox (WebExtensions API)
2. THE Rozszerzenie SHALL obsługiwać Firefox w wersji 115 ESR i nowszych
3. THE Rozszerzenie SHALL wykorzystywać `browser.*` API (namespace Firefox) z polyfill dla kompatybilności z `chrome.*` API
4. THE Rozszerzenie SHALL deklarować minimalne wymagane uprawnienia w pliku manifest.json, stosując zasadę najmniejszych uprawnień
5. WHEN użytkownik instaluje Rozszerzenie, THE Rozszerzenie SHALL żądać uprawnień opcjonalnych (np. dostęp do konkretnych domen) dopiero w momencie gdy Skrypt_Użytkownika ich wymaga

### Wymaganie 15: Nagłówek Meta — Parsowanie i Walidacja

**User Story:** Jako autor skryptów, chcę definiować metadane skryptu w standardowym formacie nagłówka z pełnym zestawem dyrektyw Tampermonkey, aby Rozszerzenie poprawnie interpretowało konfigurację skryptu.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL parsować Nagłówek_Meta w formacie bloku komentarza `// ==UserScript==` ... `// ==/UserScript==` zgodnie ze specyfikacją Tampermonkey
2. THE Rozszerzenie SHALL obsługiwać dyrektywy podstawowe: `@name`, `@namespace`, `@version`, `@description`, `@author`, `@copyright`, `@license`
3. THE Rozszerzenie SHALL obsługiwać dyrektywy dopasowania URL: `@match`, `@include`, `@exclude`, `@exclude-match`
4. THE Rozszerzenie SHALL obsługiwać dyrektywy wykonania: `@run-at` (document-start, document-end, document-idle, document-body, context-menu), `@run-in`, `@noframes`, `@unwrap`
5. THE Rozszerzenie SHALL obsługiwać dyrektywy zasobów: `@require`, `@resource`, `@icon`, `@icon64`, `@icon64URL`
6. THE Rozszerzenie SHALL obsługiwać dyrektywy uprawnień i bezpieczeństwa: `@grant`, `@connect`, `@sandbox`
7. THE Rozszerzenie SHALL obsługiwać dyrektywy aktualizacji: `@updateURL`, `@downloadURL`, `@version`
8. THE Rozszerzenie SHALL obsługiwać dyrektywy informacyjne: `@homepage`, `@homepageURL`, `@website`, `@source`, `@supportURL`, `@antifeature`, `@tag`
9. THE Rozszerzenie SHALL obsługiwać dyrektywę `@webRequest` do deklaratywnego definiowania reguł przechwytywania żądań HTTP
10. IF Nagłówek_Meta nie zawiera wymaganej dyrektywy `@name`, THEN THE Rozszerzenie SHALL odrzucić skrypt z komunikatem błędu wskazującym brakującą dyrektywę
11. THE Pretty_Printer SHALL formatować obiekt metadanych Skryptu_Użytkownika z powrotem do prawidłowego bloku Nagłówka_Meta
12. FOR ALL prawidłowych Nagłówków_Meta, parsowanie a następnie formatowanie a następnie ponowne parsowanie SHALL zwrócić równoważny obiekt metadanych (właściwość round-trip)

### Wymaganie 16: Dyrektywa @require — Ładowanie Zewnętrznych Bibliotek

**User Story:** Jako autor skryptów, chcę dołączać zewnętrzne biblioteki JavaScript (np. jQuery, lodash) do moich skryptów, aby korzystać z gotowych rozwiązań.

#### Kryteria Akceptacji

1. WHEN Skrypt_Użytkownika deklaruje dyrektywę `@require` z URL biblioteki, THE Silnik_Wstrzykiwania SHALL pobrać i zcache'ować bibliotekę lokalnie, a następnie wstrzyknąć ją przed kodem Skryptu_Użytkownika
2. WHEN zcache'owana biblioteka jest dostępna lokalnie, THE Silnik_Wstrzykiwania SHALL użyć wersji lokalnej zamiast pobierać ponownie z sieci
3. IF URL biblioteki w dyrektywie `@require` jest nieosiągalny, THEN THE Rozszerzenie SHALL wyświetlić ostrzeżenie i pominąć wstrzykiwanie tego Skryptu_Użytkownika na stronie
4. WHEN dyrektywa `@require` zawiera atrybut integralności (hash SRI — sha256, sha384 lub sha512), THE Silnik_Wstrzykiwania SHALL zweryfikować integralność pobranej biblioteki przed wstrzyknięciem
5. IF weryfikacja SRI biblioteki z `@require` nie powiedzie się, THEN THE Rozszerzenie SHALL odrzucić bibliotekę, zalogować błąd integralności i pominąć wstrzykiwanie Skryptu_Użytkownika

### Wymaganie 17: Dyrektywa @resource — Zarządzanie Zasobami Zewnętrznymi

**User Story:** Jako autor skryptów, chcę deklarować i ładować zewnętrzne zasoby (CSS, tekst, obrazy) w nagłówku skryptu, aby moje skrypty mogły korzystać z plików zewnętrznych bez dodatkowych żądań HTTP w runtime.

#### Kryteria Akceptacji

1. WHEN Skrypt_Użytkownika deklaruje dyrektywę `@resource nazwa URL` w Nagłówku_Meta, THE Rozszerzenie SHALL pobrać zasób z podanego URL podczas instalacji lub aktualizacji skryptu i zcache'ować go lokalnie jako Zasób_Zewnętrzny
2. WHEN zcache'owany Zasób_Zewnętrzny jest dostępny lokalnie, THE Rozszerzenie SHALL udostępnić go przez GM_getResourceText(nazwa) i GM_getResourceURL(nazwa) bez ponownego pobierania z sieci
3. WHEN dyrektywa `@resource` zawiera atrybut integralności (hash SRI), THE Rozszerzenie SHALL zweryfikować integralność pobranego zasobu przed zapisaniem w cache
4. IF URL zasobu w dyrektywie `@resource` jest nieosiągalny podczas instalacji, THEN THE Rozszerzenie SHALL wyświetlić ostrzeżenie z informacją o niedostępnym zasobie i nazwie zasobu
5. THE Rozszerzenie SHALL obsługiwać zasoby tekstowe (CSS, JSON, XML, TXT) dostępne przez GM_getResourceText oraz zasoby binarne (obrazy, fonty) dostępne przez GM_getResourceURL jako Base64 Data URI
6. FOR ALL prawidłowych Zasobów_Zewnętrznych, pobranie a następnie odczyt przez GM_getResourceText SHALL zwrócić identyczną zawartość tekstową jak oryginalne źródło (właściwość round-trip)

### Wymaganie 18: Konsola i Logowanie

**User Story:** Jako autor skryptów, chcę mieć dostęp do logów wykonania moich skryptów, aby diagnozować problemy i debugować kod.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL zawierać zakładkę "Logi" wyświetlającą chronologiczną listę zdarzeń: instalacje, aktualizacje, błędy wykonania i ostrzeżenia
2. WHEN Skrypt_Użytkownika generuje błąd wykonania, THE Rozszerzenie SHALL zapisać w logach: nazwę skryptu, URL strony, treść błędu, numer linii i znacznik czasu
3. THE Rozszerzenie SHALL przechowywać logi z ostatnich 7 dni, automatycznie usuwając starsze wpisy
4. WHEN użytkownik klika przycisk "Wyczyść logi", THE Rozszerzenie SHALL usunąć wszystkie wpisy z logów
5. WHEN Skrypt_Użytkownika wywołuje GM_log(message), THE Rozszerzenie SHALL zapisać wiadomość w logach Rozszerzenia z prefiksem nazwy skryptu i znacznikiem czasu

### Wymaganie 19: Kosz Skryptów i Odzyskiwanie

**User Story:** Jako użytkownik, chcę aby usunięte skrypty trafiały do kosza zamiast być trwale usuwane, abym mógł je odzyskać w razie pomyłki.

#### Kryteria Akceptacji

1. WHEN użytkownik usuwa Skrypt_Użytkownika, THE Menedżer_Skryptów SHALL przenieść skrypt wraz z powiązanymi danymi (ustawienia, dane GM_API) do Kosza_Skryptów zamiast trwałego usunięcia
2. THE Strona_Opcji SHALL zawierać zakładkę "Kosz" wyświetlającą listę usuniętych Skryptów_Użytkownika z nazwą, datą usunięcia i przyciskami "Przywróć" oraz "Usuń trwale"
3. WHEN użytkownik klika "Przywróć" przy skrypcie w Koszu_Skryptów, THE Menedżer_Skryptów SHALL przywrócić Skrypt_Użytkownika do listy aktywnych skryptów wraz z powiązanymi danymi
4. WHEN użytkownik klika "Usuń trwale" przy skrypcie w Koszu_Skryptów i potwierdza operację, THE Menedżer_Skryptów SHALL trwale usunąć Skrypt_Użytkownika i powiązane dane z Magazynu_Danych
5. THE Menedżer_Skryptów SHALL automatycznie usuwać trwale skrypty z Kosza_Skryptów po 30 dniach od daty usunięcia
6. WHEN użytkownik klika "Opróżnij kosz", THE Menedżer_Skryptów SHALL trwale usunąć wszystkie skrypty z Kosza_Skryptów po potwierdzeniu operacji

### Wymaganie 20: Snapshoty i Wersjonowanie Skryptów

**User Story:** Jako autor skryptów, chcę aby Rozszerzenie automatycznie zachowywało poprzednie wersje moich skryptów, abym mógł przywrócić wcześniejszy stan w razie błędu.

#### Kryteria Akceptacji

1. WHEN użytkownik zapisuje Skrypt_Użytkownika w Edytorze_Skryptów, THE Menedżer_Skryptów SHALL automatycznie utworzyć Snapshot_Wersji zawierający pełną treść skryptu, metadane i znacznik czasu
2. THE Strona_Opcji SHALL wyświetlać historię wersji Skryptu_Użytkownika jako listę Snapshotów_Wersji z datą, godziną i opcjonalnym opisem zmiany
3. WHEN użytkownik wybiera Snapshot_Wersji z historii, THE Edytor_Skryptów SHALL wyświetlić porównanie (diff) między wybraną wersją a bieżącą wersją skryptu
4. WHEN użytkownik klika "Przywróć" przy wybranym Snapshocie_Wersji, THE Menedżer_Skryptów SHALL zastąpić bieżącą wersję Skryptu_Użytkownika treścią wybranego snapshota, tworząc nowy snapshot bieżącej wersji przed przywróceniem
5. THE Menedżer_Skryptów SHALL przechowywać co najmniej 20 ostatnich Snapshotów_Wersji per Skrypt_Użytkownika, automatycznie usuwając najstarsze po przekroczeniu limitu

### Wymaganie 21: Synchronizacja w Chmurze

**User Story:** Jako użytkownik, chcę synchronizować moje skrypty i ustawienia między urządzeniami, aby mieć spójne środowisko pracy na każdym komputerze.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL zawierać sekcję "Synchronizacja" umożliwiającą włączenie i konfigurację Synchronizacji_Chmurowej
2. WHEN użytkownik włącza Synchronizację_Chmurową, THE Rozszerzenie SHALL synchronizować Skrypty_Użytkownika, ustawienia i dane GM_API między urządzeniami za pośrednictwem browser sync API (Firefox Sync) lub dedykowanego backendu
3. WHEN Skrypt_Użytkownika jest modyfikowany na jednym urządzeniu, THE Rozszerzenie SHALL propagować zmianę do pozostałych urządzeń w ciągu 5 minut od synchronizacji
4. IF ten sam Skrypt_Użytkownika jest modyfikowany na dwóch urządzeniach jednocześnie, THEN THE Rozszerzenie SHALL wykryć konflikt i zapytać użytkownika o wybór wersji (lokalna, zdalna, lub scalenie)
5. THE Rozszerzenie SHALL synchronizować wyłącznie dane skryptów i ustawienia, wykluczając dane tymczasowe i logi

### Wymaganie 22: Biała i Czarna Lista Domen

**User Story:** Jako użytkownik, chcę globalnie kontrolować na których domenach Rozszerzenie jest aktywne, aby zarządzać bezpieczeństwem i wydajnością niezależnie od per-skryptowych wzorców URL.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL zawierać sekcję "Listy domen" umożliwiającą zarządzanie Białą_Listą_Domen i Czarną_Listą_Domen
2. WHEN domena jest dodana do Czarnej_Listy_Domen, THE Silnik_Wstrzykiwania SHALL pomijać wstrzykiwanie wszystkich Skryptów_Użytkownika na stronach tej domeny, niezależnie od dyrektyw @match i @include w Nagłówkach_Meta
3. WHEN domena jest dodana do Białej_Listy_Domen, THE Silnik_Wstrzykiwania SHALL zezwalać na wstrzykiwanie Skryptów_Użytkownika wyłącznie na stronach domen z Białej_Listy_Domen (tryb whitelist)
4. THE Rozszerzenie SHALL obsługiwać wzorce wildcard w listach domen (np. `*.amazon.com` obejmuje wszystkie subdomeny)
5. WHEN użytkownik dodaje domenę do Czarnej_Listy_Domen z poziomu Panelu_Popup, THE Rozszerzenie SHALL natychmiast zatrzymać wykonywanie skryptów na bieżącej stronie

### Wymaganie 23: Wdrożenie Korporacyjne (Enterprise/Managed Deployment)

**User Story:** Jako administrator IT, chcę wdrażać i konfigurować Rozszerzenie centralnie w środowisku korporacyjnym, aby zapewnić spójną konfigurację na wszystkich stacjach roboczych.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać plik provisioning JSON umożliwiający predefiniowanie konfiguracji (domyślne ustawienia, preinstalowane skrypty, listy domen) podczas wdrożenia korporacyjnego
2. THE Rozszerzenie SHALL obsługiwać managed storage schema przeglądarki Firefox, umożliwiając administratorom IT wymuszanie ustawień przez polityki grupowe lub pliki konfiguracyjne
3. THE Rozszerzenie SHALL posiadać stabilny extension ID dla Firefox, umożliwiający referencję w plikach konfiguracyjnych wdrożenia korporacyjnego
4. WHEN Rozszerzenie wykryje konfigurację managed storage, THE Rozszerzenie SHALL zastosować wymuszone ustawienia i oznaczyć je jako nieedytowalne w Stronie_Opcji
5. THE Rozszerzenie SHALL obsługiwać konfigurację Content Script API settings określającą sposób interakcji skryptów zawartości ze stronami w środowisku korporacyjnym

### Wymaganie 24: Obsługa Bloków CDATA i Specjalnych Konstrukcji Składniowych

**User Story:** Jako autor skryptów, chcę używać bloków CDATA i innych specjalnych konstrukcji składniowych w moich skryptach, aby zachować kompatybilność ze skryptami napisanymi dla Tampermonkey i Greasemonkey.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać składnię bloków CDATA (`<><![CDATA[...]]></>`) w Skryptach_Użytkownika, poprawnie interpretując zawartość bloku jako kod JavaScript
2. WHEN Skrypt_Użytkownika zawiera blok CDATA, THE Silnik_Wstrzykiwania SHALL wyodrębnić kod JavaScript z bloku CDATA i wstrzyknąć go na stronę bez znaczników CDATA
3. THE Rozszerzenie SHALL obsługiwać dyrektywę `@unwrap` w Nagłówku_Meta, wstrzykując kod Skryptu_Użytkownika bezpośrednio na stronę bez opakowywania w funkcję wrapper


---

## Nowe Wymagania — Wydajność i Płynność

### Wymaganie 25: Lazy Injection (Leniwe Wstrzykiwanie)

**User Story:** Jako autor skryptów, chcę aby moje skrypty ładowały się dopiero po pojawieniu się docelowego elementu DOM, aby uniknąć zbędnego wykonywania kodu na stronach, gdzie wymagane elementy jeszcze nie istnieją.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać nową dyrektywę `@wait-for` w Nagłówku_Meta, przyjmującą selektor CSS jako wartość
2. WHEN Skrypt_Użytkownika deklaruje dyrektywę `@wait-for` z selektorem CSS, THE Silnik_Wstrzykiwania SHALL monitorować DOM strony za pomocą MutationObserver i wstrzyknąć skrypt dopiero po pojawieniu się elementu pasującego do selektora
3. WHEN element pasujący do selektora `@wait-for` nie pojawi się w DOM w ciągu skonfigurowanego czasu (domyślnie 10 sekund), THE Silnik_Wstrzykiwania SHALL pominąć wstrzyknięcie skryptu lub wykonać go mimo braku elementu, zgodnie z konfiguracją fallback w ustawieniach skryptu
4. THE Strona_Opcji SHALL umożliwiać konfigurację domyślnego czasu timeout dla dyrektywy `@wait-for` (wartość domyślna: 10 sekund)
5. WHEN Skrypt_Użytkownika deklaruje zarówno `@wait-for` jak i `@run-at`, THE Silnik_Wstrzykiwania SHALL najpierw zastosować dyrektywę `@run-at`, a następnie oczekiwać na element z `@wait-for` przed wykonaniem skryptu

### Wymaganie 26: Script Profiler (Profilowanie Skryptów)

**User Story:** Jako autor skryptów, chcę mierzyć wydajność moich skryptów (czas wykonania, zużycie pamięci, operacje DOM, żądania sieciowe), aby identyfikować i optymalizować wąskie gardła.

#### Kryteria Akceptacji

1. THE Profiler_Skryptów SHALL mierzyć czas wykonania każdego Skryptu_Użytkownika per załadowanie strony z dokładnością do milisekund
2. THE Profiler_Skryptów SHALL śledzić liczbę operacji DOM, zużycie pamięci i liczbę żądań sieciowych per Skrypt_Użytkownika per załadowanie strony
3. THE Strona_Opcji SHALL zawierać zakładkę "Profiler" wyświetlającą wykresy: trendy czasu wykonania, zużycie pamięci i ranking najwolniejszych skryptów
4. THE Profiler_Skryptów SHALL prezentować rozbicie per-strona: które skrypty uruchomiły się na danej stronie i ile czasu zajęło wykonanie każdego z nich
5. WHEN użytkownik klika "Eksportuj dane profilowania", THE Profiler_Skryptów SHALL wygenerować plik w formacie JSON lub CSV zawierający zebrane dane profilowania
6. THE Strona_Opcji SHALL umożliwiać globalne włączanie i wyłączanie profilowania (domyślnie wyłączone ze względu na wydajność)

### Wymaganie 27: Wbudowany Throttling/Debouncing

**User Story:** Jako autor skryptów, chcę mieć dostęp do wbudowanych mechanizmów throttlingu i debouncingu oraz automatycznego wykrywania nadmiernych zdarzeń, aby moje skrypty nie obciążały przeglądarki.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL automatycznie wykrywać Skrypty_Użytkownika generujące nadmierną liczbę zdarzeń (scroll, resize, mousemove, input) i logować ostrzeżenie w konsoli Rozszerzenia
2. THE Strona_Opcji SHALL umożliwiać konfigurację limitów throttle i debounce per typ zdarzenia w ustawieniach każdego Skryptu_Użytkownika
3. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_throttle(fn, ms)` zwracającą nową funkcję ograniczoną do maksymalnie jednego wywołania na podany interwał milisekund
4. THE Rozszerzenie SHALL udostępniać Skryptom_Użytkownika funkcję `GM_debounce(fn, ms)` zwracającą nową funkcję opóźniającą wywołanie do momentu, gdy minie podany interwał od ostatniego wywołania
5. WHEN Skrypt_Użytkownika przekracza skonfigurowany limit częstotliwości zdarzeń, THE Rozszerzenie SHALL zalogować ostrzeżenie zawierające nazwę skryptu, typ zdarzenia i aktualną częstotliwość

### Wymaganie 28: Precompiled Script Cache (Cache Prekompilowanych Skryptów)

**User Story:** Jako użytkownik, chcę aby skrypty były kompilowane raz i cache'owane jako zoptymalizowane bloby, aby przyspieszyć ładowanie stron przy kolejnych wizytach.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL kompilować każdy Skrypt_Użytkownika jednokrotnie i zapisywać skompilowaną wersję w Cache_Prekompilacji jako zoptymalizowany blob
2. WHEN zawartość Skryptu_Użytkownika zmienia się (wykryta przez porównanie hashy zawartości), THE Rozszerzenie SHALL unieważnić wpis w Cache_Prekompilacji i ponownie skompilować skrypt
3. WHEN skompilowana wersja Skryptu_Użytkownika jest dostępna w Cache_Prekompilacji, THE Silnik_Wstrzykiwania SHALL użyć wersji z cache zamiast ponownego parsowania kodu źródłowego
4. THE Strona_Opcji SHALL umożliwiać konfigurację maksymalnego rozmiaru Cache_Prekompilacji (wartość domyślna: 50MB)
5. WHEN Cache_Prekompilacji przekracza skonfigurowany limit rozmiaru, THE Rozszerzenie SHALL usunąć najstarsze wpisy z cache aż do osiągnięcia limitu

### Wymaganie 29: Conditional Loading (Warunkowe Ładowanie)

**User Story:** Jako autor skryptów, chcę definiować warunki ładowania skryptów (obecność elementu, pora dnia, dzień tygodnia), aby oszczędzać zasoby i uruchamiać skrypty tylko wtedy, gdy są potrzebne.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać nową dyrektywę `@if-element` w Nagłówku_Meta, przyjmującą selektor CSS — skrypt ładuje się wyłącznie gdy element pasujący do selektora istnieje na stronie
2. THE Rozszerzenie SHALL obsługiwać nową dyrektywę `@if-time` w Nagłówku_Meta, przyjmującą zakres godzin (np. `08:00-17:00`) — skrypt ładuje się wyłącznie w podanym przedziale czasowym
3. THE Rozszerzenie SHALL obsługiwać nową dyrektywę `@if-day` w Nagłówku_Meta, przyjmującą listę dni tygodnia (np. `mon,tue,wed`) — skrypt ładuje się wyłącznie w podanych dniach
4. THE Silnik_Wstrzykiwania SHALL ewaluować warunki `@if-element`, `@if-time` i `@if-day` przed wstrzyknięciem skryptu, pomijając skrypty niespełniające warunków
5. WHEN Skrypt_Użytkownika deklaruje wiele dyrektyw warunkowych jednocześnie, THE Silnik_Wstrzykiwania SHALL wymagać spełnienia wszystkich warunków (logiczne AND) przed wstrzyknięciem


---

## Nowe Wymagania — Developer Experience

### Wymaganie 30: Live Reload (Przeładowanie na Żywo)

**User Story:** Jako autor skryptów, chcę aby po zapisaniu skryptu w edytorze, nowa wersja była automatycznie wstrzykiwana na pasujących kartach bez przeładowania strony, aby przyspieszyć cykl rozwoju.

#### Kryteria Akceptacji

1. WHEN użytkownik zapisuje Skrypt_Użytkownika w Edytorze_Skryptów, THE Rozszerzenie SHALL automatycznie ponownie wstrzyknąć zaktualizowany skrypt na wszystkich otwartych kartach pasujących do Wzorców_URL skryptu bez przeładowania strony
2. WHEN Live_Reload wstrzykuje nową wersję skryptu, THE Rozszerzenie SHALL najpierw wyczyścić instancję poprzedniej wersji skryptu (usunąć dodane elementy DOM, odrejestrować listenery, wyczyścić timery) przed wstrzyknięciem nowej wersji
3. WHEN skrypt zostaje przeładowany przez Live_Reload, THE Rozszerzenie SHALL wyświetlić na stronie krótkie powiadomienie toast (dismissowalne) informujące o przeładowaniu skryptu
4. THE Strona_Opcji SHALL umożliwiać włączanie i wyłączanie Live_Reload (domyślnie włączony w trybie deweloperskim)

### Wymaganie 31: TypeScript Support (Obsługa TypeScript)

**User Story:** Jako autor skryptów, chcę pisać skrypty w TypeScript z transpilacją w przeglądarce i pełnymi definicjami typów GM_API, aby korzystać z bezpieczeństwa typów i lepszego autouzupełniania.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać pisanie Skryptów_Użytkownika w TypeScript z transpilacją do JavaScript w przeglądarce za pomocą Transpilera_TypeScript
2. THE Rozszerzenie SHALL udostępniać pełne definicje typów (type definitions) dla wszystkich funkcji GM_API (GM_xmlhttpRequest, GM_setValue, GM_getValue i pozostałych)
3. THE Edytor_Skryptów SHALL wyświetlać błędy typów TypeScript w czasie rzeczywistym z podświetlaniem błędnych fragmentów kodu
4. THE Rozszerzenie SHALL rozpoznawać skrypty TypeScript na podstawie nowej dyrektywy `@ts` w Nagłówku_Meta lub rozszerzenia pliku `.user.ts`
5. THE Rozszerzenie SHALL cache'ować wynik transpilacji TypeScript do JavaScript w Cache_Prekompilacji, unikając ponownej transpilacji przy kolejnych ładowaniach

### Wymaganie 32: Snippet Library (Biblioteka Snippetów)

**User Story:** Jako autor skryptów, chcę mieć dostęp do wbudowanej biblioteki gotowych fragmentów kodu, aby szybciej tworzyć skrypty bez pisania powtarzalnego kodu od zera.

#### Kryteria Akceptacji

1. THE Edytor_Skryptów SHALL udostępniać wbudowaną Bibliotekę_Snippetów zawierającą gotowe fragmenty kodu pogrupowane w kategorie: manipulacja DOM, przechwytywanie sieci, wstrzykiwanie UI, ekstrakcja danych, automatyzacja
2. THE Biblioteka_Snippetów SHALL zawierać przykładowe snippety: "Czekaj na element", "Przechwytuj fetch", "Modyfikuj odpowiedź", "Wstrzyknij komponent React", "Dodaj pływający przycisk", "Eksportuj dane tabeli do CSV"
3. WHEN użytkownik klika snippet w Bibliotece_Snippetów lub używa skrótu klawiszowego, THE Edytor_Skryptów SHALL wstawić wybrany snippet w bieżącej pozycji kursora
4. THE Biblioteka_Snippetów SHALL umożliwiać użytkownikowi zapisywanie własnych snippetów z nazwą, opisem i kategorią
5. THE Edytor_Skryptów SHALL udostępniać menu kontekstowe i skrót klawiszowy do szybkiego wstawiania snippetów

### Wymaganie 33: Script Marketplace/Hub

**User Story:** Jako użytkownik, chcę przeglądać i instalować skrypty z wewnętrznego katalogu z ocenami i recenzjami, aby łatwo znajdować przydatne skrypty bez szukania ich w zewnętrznych źródłach.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL zawierać zakładkę "Marketplace" wyświetlającą katalog Skryptów_Użytkownika z wersjonowaniem, ocenami, liczbą instalacji i opisami
2. WHEN użytkownik klika "Zainstaluj" przy skrypcie w Marketplace, THE Menedżer_Skryptów SHALL pobrać i zainstalować wybrany Skrypt_Użytkownika jednym kliknięciem
3. THE Marketplace SHALL umożliwiać autorom publikowanie i aktualizowanie Skryptów_Użytkownika w katalogu
4. THE Marketplace SHALL umożliwiać wyszukiwanie i filtrowanie skryptów po kategorii, domenie docelowej i ocenie
5. THE Marketplace SHALL umożliwiać użytkownikom dodawanie recenzji i komentarzy do opublikowanych skryptów

### Wymaganie 34: Multi-File Scripts (Skrypty Wieloplikowe)

**User Story:** Jako autor skryptów, chcę tworzyć skrypty składające się z wielu plików (modułów ES), aby lepiej organizować kod większych projektów.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać nową dyrektywę `@module` w Nagłówku_Meta, deklarującą Skrypt_Użytkownika jako Skrypt_Wieloplikowy składający się z wielu plików
2. THE Rozszerzenie SHALL obsługiwać import i eksport między plikami Skryptu_Wieloplikowego z wykorzystaniem standardowej składni modułów ES (import/export)
3. THE Edytor_Skryptów SHALL wyświetlać drzewo plików (file tree) dla Skryptów_Wieloplikowych, umożliwiając nawigację między plikami skryptu
4. WHEN Silnik_Wstrzykiwania wstrzykuje Skrypt_Wieloplikowy, THE Rozszerzenie SHALL zbundlować wszystkie pliki skryptu w jeden plik JavaScript przed wstrzyknięciem na stronę
5. WHEN użytkownik dodaje lub usuwa plik w Skrypcie_Wieloplikowym, THE Edytor_Skryptów SHALL automatycznie zaktualizować drzewo plików i przebudować bundle

### Wymaganie 35: Debugger Integration (Integracja z Debuggerem)

**User Story:** Jako autor skryptów, chcę debugować skrypty bezpośrednio w edytorze Rozszerzenia (breakpointy, krokowe wykonanie, inspekcja zmiennych), aby diagnozować problemy bez otwierania DevTools przeglądarki.

#### Kryteria Akceptacji

1. THE Debugger_Wbudowany SHALL umożliwiać ustawianie breakpointów bezpośrednio w Edytorze_Skryptów przez kliknięcie na marginesie numeru linii
2. THE Debugger_Wbudowany SHALL obsługiwać krokowe wykonanie kodu (step over, step into, step out) oraz podgląd zmiennych i stosu wywołań
3. THE Debugger_Wbudowany SHALL umożliwiać inspekcję stanu GM_API: bieżące wartości w Magazynie_Danych, zarejestrowane polecenia menu i aktywne listenery
4. THE Edytor_Skryptów SHALL zawierać panel konsoli wyświetlający wyjście skryptu (console.log, GM_log, błędy) w czasie rzeczywistym
5. WHEN użytkownik uruchamia debugowanie, THE Debugger_Wbudowany SHALL połączyć się z kontekstem wykonania skryptu na aktywnej karcie bez konieczności otwierania DevTools przeglądarki


---

## Nowe Wymagania — Automatyzacja i Workflow

### Wymaganie 36: Script Chains (Łańcuchy Skryptów)

**User Story:** Jako użytkownik, chcę definiować sekwencje skryptów wykonywanych kolejno (po zakończeniu skryptu A uruchom skrypt B z wynikiem A jako wejściem), aby automatyzować złożone wieloetapowe procesy.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL umożliwiać definiowanie Łańcuchów_Skryptów jako uporządkowanych sekwencji Skryptów_Użytkownika, gdzie wynik jednego skryptu jest przekazywany jako wejście do następnego
2. THE Strona_Opcji SHALL zawierać wizualny edytor łańcuchów (drag-and-drop) umożliwiający budowanie sekwencji przez przeciąganie skryptów
3. THE Rozszerzenie SHALL przekazywać dane między skryptami w Łańcuchu_Skryptów za pośrednictwem współdzielonego obiektu kontekstu
4. IF Skrypt_Użytkownika w Łańcuchu_Skryptów zakończy się błędem, THEN THE Rozszerzenie SHALL umożliwić konfigurację reakcji: pominięcie skryptu, ponowna próba lub przerwanie łańcucha
5. THE Rozszerzenie SHALL zapisywać logi wykonania Łańcuchów_Skryptów zawierające status każdego kroku, czas wykonania i ewentualne błędy

### Wymaganie 37: Scheduled Scripts (Skrypty Zaplanowane)

**User Story:** Jako użytkownik, chcę planować wykonanie skryptów w określonych porach (co godzinę, codziennie o 9:00, w każdy poniedziałek), aby automatyzować powtarzalne zadania bez ręcznej interwencji.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać planowanie wykonania Skryptów_Użytkownika w formacie cron-like (np. "co godzinę", "codziennie o 9:00", "w każdy poniedziałek")
2. WHEN nadchodzi zaplanowany czas wykonania, THE Rozszerzenie SHALL uruchomić Skrypt_Użytkownika w tle (service worker), nawet gdy żadna pasująca karta nie jest otwarta
3. WHEN zaplanowany Skrypt_Użytkownika wymaga kontekstu strony, THE Rozszerzenie SHALL otworzyć docelowy URL w karcie w tle, uruchomić skrypt i opcjonalnie zamknąć kartę po zakończeniu
4. THE Strona_Opcji SHALL zawierać wizualny edytor harmonogramu (cron builder) umożliwiający konfigurację planów wykonania
5. THE Rozszerzenie SHALL przechowywać historię zaplanowanych wykonań z wynikami (sukces, błąd, czas trwania) dostępną w Stronie_Opcji

### Wymaganie 38: Event Triggers (Wyzwalacze Zdarzeń)

**User Story:** Jako autor skryptów, chcę uruchamiać skrypty w odpowiedzi na zdarzenia przeglądarki (nowa karta, utrata połączenia, zmiana rozdzielczości, bezczynność systemu), aby reagować na zmiany kontekstu automatycznie.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać nową dyrektywę `@on-event` w Nagłówku_Meta, deklarującą zdarzenia przeglądarki wyzwalające wykonanie skryptu
2. THE Rozszerzenie SHALL obsługiwać następujące typy Wyzwalaczy_Zdarzeń: otwarcie nowej karty, przełączenie karty, utrata i przywrócenie połączenia sieciowego, zmiana rozdzielczości ekranu, poziom baterii, bezczynność systemu
3. WHEN zadeklarowane zdarzenie przeglądarki wystąpi, THE Rozszerzenie SHALL uruchomić powiązany Skrypt_Użytkownika, przekazując dane zdarzenia jako parametr do skryptu
4. THE Rozszerzenie SHALL umożliwiać powiązanie wielu Wyzwalaczy_Zdarzeń z jednym Skryptem_Użytkownika (wiele dyrektyw `@on-event`)
5. WHEN Skrypt_Użytkownika deklaruje `@on-event` bez dyrektywy `@match`, THE Rozszerzenie SHALL uruchomić skrypt w kontekście aktywnej karty w momencie wystąpienia zdarzenia

### Wymaganie 39: Macro Recorder (Rejestrator Makr)

**User Story:** Jako użytkownik, chcę nagrywać moje akcje na stronie (kliknięcia, wpisywanie, przewijanie) i generować z nich skrypt użytkownika, aby automatyzować powtarzalne czynności bez pisania kodu.

#### Kryteria Akceptacji

1. THE Panel_Popup SHALL zawierać przycisk "Nagrywaj makro" uruchamiający rejestrowanie akcji użytkownika na bieżącej stronie (kliknięcia, wpisywanie tekstu, przewijanie, nawigacja)
2. WHEN użytkownik kończy nagrywanie, THE Rozszerzenie SHALL wygenerować Skrypt_Użytkownika odtwarzający nagrane akcje w kolejności ich wykonania
3. THE Edytor_Skryptów SHALL umożliwiać edycję wygenerowanego Makra: dostosowanie czasów, dodawanie warunków i pętli
4. THE Rozszerzenie SHALL umożliwiać odtwarzanie nagranego Makra z kontrolą prędkości (0.5x, 1x, 2x, 5x)
5. WHEN użytkownik klika "Eksportuj makro", THE Rozszerzenie SHALL wyeksportować Makro jako samodzielny plik `.user.js` z prawidłowym Nagłówkiem_Meta


---

## Nowe Wymagania — Bezpieczeństwo i Kontrola

### Wymaganie 40: Permission Dashboard (Panel Uprawnień)

**User Story:** Jako użytkownik, chcę mieć wizualny przegląd uprawnień wszystkich skryptów (które domeny, API, dane), aby kontrolować bezpieczeństwo i szybko identyfikować skrypty z nadmiernymi uprawnieniami.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL zawierać zakładkę "Uprawnienia" wyświetlającą wizualną mapę: który Skrypt_Użytkownika ma dostęp do których domen, funkcji GM_API i danych
2. THE Panel_Uprawnień SHALL prezentować widok macierzowy: skrypty × uprawnienia, umożliwiający szybkie porównanie uprawnień między skryptami
3. THE Panel_Uprawnień SHALL wyróżniać Skrypty_Użytkownika z nadmiernymi uprawnieniami (dostęp do wielu domen, szerokie wzorce @match, wiele funkcji GM_API)
4. WHEN użytkownik klika "Cofnij uprawnienie" przy wybranym skrypcie i uprawnieniu, THE Rozszerzenie SHALL usunąć odpowiednią deklarację z Nagłówka_Meta skryptu i wyłączyć dostęp
5. WHEN nowo zainstalowany Skrypt_Użytkownika żąda nietypowych uprawnień (np. dostęp do wszystkich domen, GM_cookie, unsafeWindow), THE Rozszerzenie SHALL wyświetlić alert bezpieczeństwa z opisem ryzyka

### Wymaganie 41: Script Audit Log (Dziennik Audytu Skryptów)

**User Story:** Jako użytkownik, chcę mieć pełną historię operacji każdego skryptu (uruchomienia, żądania sieciowe, zapisane dane, modyfikacje DOM), aby monitorować zachowanie skryptów i diagnozować problemy.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL zapisywać w Dzienniku_Audytu pełną historię operacji per Skrypt_Użytkownika: czas uruchomienia, wysłane żądania HTTP, zapisane dane w Magazynie_Danych i zmodyfikowane elementy DOM
2. THE Strona_Opcji SHALL wyświetlać Dziennik_Audytu z możliwością filtrowania po nazwie skryptu, dacie i typie operacji
3. WHEN użytkownik klika "Eksportuj dziennik audytu", THE Rozszerzenie SHALL wygenerować plik JSON zawierający przefiltrowane wpisy Dziennika_Audytu
4. THE Strona_Opcji SHALL umożliwiać konfigurację czasu retencji Dziennika_Audytu (wartość domyślna: 30 dni), automatycznie usuwając starsze wpisy
5. THE Strona_Opcji SHALL umożliwiać wyłączenie logowania audytu dla wybranych Skryptów_Użytkownika (tryb prywatności)

### Wymaganie 42: Sandboxed Network (Sieć w Piaskownicy)

**User Story:** Jako użytkownik, chcę ograniczać ruch sieciowy per skrypt (limity żądań, timeout, budżet transferu), aby zapobiegać nadmiernemu zużyciu zasobów sieciowych przez skrypty.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL umożliwiać konfigurację per-skryptowego limitu żądań sieciowych: maksymalna liczba żądań na sekundę i maksymalny transfer danych na minutę
2. THE Rozszerzenie SHALL stosować konfigurowalny timeout na wywołania GM_xmlhttpRequest per Skrypt_Użytkownika (wartość domyślna: 30 sekund)
3. THE Strona_Opcji SHALL umożliwiać konfigurację globalnego budżetu sieciowego: łączny limit przepustowości dla wszystkich Skryptów_Użytkownika
4. WHEN Skrypt_Użytkownika jest ograniczany przez limity Sieci_Piaskownicy, THE Rozszerzenie SHALL wyświetlić wizualny wskaźnik throttlingu w Panelu_Popup przy nazwie skryptu
5. IF Skrypt_Użytkownika przekracza skonfigurowane limity sieciowe, THEN THE Rozszerzenie SHALL zablokować kolejne żądania tego skryptu i zalogować ostrzeżenie z nazwą skryptu i przekroczonym limitem

### Wymaganie 43: Content Hash Verification (Weryfikacja Integralności)

**User Story:** Jako użytkownik, chcę aby Rozszerzenie automatycznie weryfikowało integralność skryptów przy każdym ładowaniu, aby wykrywać nieautoryzowane modyfikacje.

#### Kryteria Akceptacji

1. WHEN użytkownik zapisuje Skrypt_Użytkownika, THE Rozszerzenie SHALL automatycznie obliczyć hash zawartości skryptu i zapisać go w Magazynie_Danych
2. WHEN Rozszerzenie ładuje Skrypt_Użytkownika do wykonania, THE Rozszerzenie SHALL zweryfikować czy hash bieżącej zawartości skryptu odpowiada zapisanemu hashowi (Weryfikacja_Integralności)
3. IF hash zawartości Skryptu_Użytkownika nie odpowiada zapisanemu hashowi, THEN THE Rozszerzenie SHALL wyświetlić alert użytkownikowi informujący o wykryciu modyfikacji skryptu poza Rozszerzeniem
4. THE Strona_Opcji SHALL umożliwiać zablokowanie wybranych Skryptów_Użytkownika (tryb lock), uniemożliwiając modyfikację bez jawnego odblokowania przez użytkownika
5. WHEN użytkownik próbuje edytować zablokowany Skrypt_Użytkownika, THE Edytor_Skryptów SHALL wyświetlić komunikat o konieczności odblokowania skryptu przed edycją


---

## Nowe Wymagania — UI/UX

### Wymaganie 44: Dark/Light Theme (Motyw Ciemny/Jasny)

**User Story:** Jako użytkownik, chcę aby Rozszerzenie obsługiwało pełny tryb ciemny i jasny, aby interfejs był spójny z moimi preferencjami systemowymi i komfortowy dla oczu.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać pełny Motyw_Interfejsu ciemny (dark mode) i jasny (light mode) we wszystkich komponentach UI: Edytor_Skryptów, Strona_Opcji i Panel_Popup
2. THE Rozszerzenie SHALL domyślnie stosować Motyw_Interfejsu zgodny z preferencją systemową użytkownika (prefers-color-scheme)
3. THE Strona_Opcji SHALL umożliwiać ręczne przełączanie Motywu_Interfejsu między trybem ciemnym, jasnym i automatycznym (zgodnym z systemem)
4. THE Rozszerzenie SHALL stosować wybrany Motyw_Interfejsu spójnie do wszystkich komponentów UI, zapewniając czytelność tekstu i kontrast elementów interaktywnych

### Wymaganie 45: Script Groups/Folders (Grupy i Foldery Skryptów)

**User Story:** Jako użytkownik, chcę organizować skrypty w foldery i kategorie, aby łatwo zarządzać dużą liczbą skryptów.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL umożliwiać tworzenie Folderów_Skryptów do organizowania Skryptów_Użytkownika w kategorie (np. "Narzędzia Amazon", "Produktywność", "Testowanie")
2. THE Strona_Opcji SHALL umożliwiać przenoszenie Skryptów_Użytkownika między Folderami_Skryptów metodą drag-and-drop
3. WHEN użytkownik przełącza przełącznik statusu Folderu_Skryptów, THE Menedżer_Skryptów SHALL włączyć lub wyłączyć wszystkie Skrypty_Użytkownika w tym folderze jednocześnie
4. THE Strona_Opcji SHALL umożliwiać przypisywanie kolorów do Folderów_Skryptów dla wizualnego rozróżnienia
5. THE Strona_Opcji SHALL wyświetlać domyślne foldery: "Wszystkie", "Aktywne", "Wyłączone", "Ostatnio modyfikowane"

### Wymaganie 46: Quick Actions (Szybkie Akcje)

**User Story:** Jako użytkownik, chcę mieć skróty klawiszowe i paletę poleceń do szybkiego wykonywania typowych operacji, aby pracować efektywniej bez klikania w menu.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać konfigurowalne skróty klawiszowe dla typowych operacji: przełączanie skryptu, otwieranie edytora, przeładowanie skryptu, przełączanie Rozszerzenia
2. THE Strona_Opcji SHALL umożliwiać konfigurację przypisań skrótów klawiszowych w sekcji "Skróty klawiszowe"
3. THE Rozszerzenie SHALL udostępniać paletę poleceń (styl Ctrl+Shift+P) umożliwiającą wyszukiwanie i wykonywanie akcji po nazwie
4. THE Edytor_Skryptów SHALL obsługiwać szybkie przełączanie między otwartymi skryptami za pomocą skrótu klawiszowego (Ctrl+Tab)

### Wymaganie 47: Dashboard View (Widok Pulpitu)

**User Story:** Jako użytkownik, chcę mieć stronę główną z podsumowaniem stanu Rozszerzenia (aktywne skrypty, błędy, najczęściej używane skrypty), aby szybko ocenić sytuację.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL zawierać stronę główną Pulpit wyświetlającą podsumowanie: liczba aktywnych skryptów, liczba błędów w bieżącym tygodniu, top 5 najczęściej używanych skryptów
2. THE Pulpit SHALL wyświetlać oś czasu aktywności: ostatnie instalacje, aktualizacje i błędy skryptów
3. THE Pulpit SHALL wyświetlać przegląd wydajności: średni czas wykonania skryptów i ranking najwolniejszych skryptów
4. THE Pulpit SHALL zawierać przyciski szybkich akcji: "Utwórz nowy skrypt", "Importuj", "Otwórz Marketplace"

### Wymaganie 48: Notification Center (Centrum Powiadomień)

**User Story:** Jako użytkownik, chcę mieć centralne miejsce dla wszystkich powiadomień Rozszerzenia (aktualizacje, błędy, konflikty synchronizacji, alerty bezpieczeństwa), aby nie przegapić ważnych informacji.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL agregować wszystkie powiadomienia w Centrum_Powiadomień: dostępne aktualizacje skryptów, błędy wykonania, konflikty Synchronizacji_Chmurowej i alerty bezpieczeństwa
2. THE Rozszerzenie SHALL wyświetlać badge z liczbą nieprzeczytanych powiadomień na ikonie Rozszerzenia w pasku narzędzi
3. WHEN użytkownik otwiera Centrum_Powiadomień, THE Rozszerzenie SHALL wyświetlić listę powiadomień z opcjami: oznacz jako przeczytane, odrzuć lub wykonaj powiązaną akcję
4. THE Strona_Opcji SHALL umożliwiać konfigurację preferencji powiadomień: wybór typów powiadomień do wyświetlania (błędy, aktualizacje, bezpieczeństwo)


---

## Nowe Wymagania — Integracja

### Wymaganie 49: CSS Injection Mode (Tryb Wstrzykiwania CSS)

**User Story:** Jako użytkownik, chcę mieć dedykowany tryb dla skryptów CSS z uproszczonym edytorem i podglądem na żywo, aby łatwo modyfikować wygląd stron bez pisania JavaScript.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL obsługiwać dedykowany Tryb_CSS dla skryptów zawierających wyłącznie CSS, rozpoznawany na podstawie rozszerzenia pliku `.user.css` lub dyrektywy `@type css` w Nagłówku_Meta
2. THE Edytor_Skryptów SHALL wyświetlać uproszczony interfejs dla skryptów CSS z podświetlaniem składni CSS i podglądem zmian na stronie w czasie rzeczywistym
3. THE Rozszerzenie SHALL obsługiwać zmienne CSS (CSS custom properties) oraz opcjonalną transpilację SCSS i LESS do CSS w Trybie_CSS
4. THE Strona_Opcji SHALL wyświetlać osobną sekcję zarządzania dla skryptów CSS, oddzieloną od skryptów JavaScript
5. WHEN użytkownik edytuje skrypt w Trybie_CSS, THE Edytor_Skryptów SHALL natychmiast stosować zmiany CSS na pasującej stronie bez konieczności zapisywania (podgląd na żywo)

### Wymaganie 50: API Mocking (Mockowanie API)

**User Story:** Jako deweloper, chcę przechwytywać i mockować odpowiedzi API na stronach, aby testować różne scenariusze bez modyfikowania backendu.

#### Kryteria Akceptacji

1. THE Strona_Opcji SHALL zawierać sekcję "Mockowanie API" z wizualnym edytorem reguł: dopasowanie wzorca URL → zwrócenie niestandardowej odpowiedzi
2. THE Rozszerzenie SHALL przechwytywać żądania HTTP pasujące do zdefiniowanych reguł mockowania i zwracać skonfigurowane odpowiedzi zamiast rzeczywistych odpowiedzi serwera
3. THE Strona_Opcji SHALL umożliwiać import i eksport reguł mockowania jako pliku JSON
4. THE Rozszerzenie SHALL umożliwiać włączanie i wyłączanie mockowania per reguła oraz globalnie
5. WHEN mockowanie jest aktywne dla danej reguły, THE Rozszerzenie SHALL wyświetlić wizualny wskaźnik w Panelu_Popup informujący o aktywnym mockowaniu na bieżącej stronie

### Wymaganie 51: Userscript Testing Framework (Framework Testowy dla Skryptów)

**User Story:** Jako autor skryptów, chcę mieć wbudowany runner testów z funkcjami asercji, aby weryfikować poprawność moich skryptów bez zewnętrznych narzędzi.

#### Kryteria Akceptacji

1. THE Rozszerzenie SHALL udostępniać wbudowany Framework_Testowy z funkcjami asercji: element istnieje, wartość się zmieniła, tekst zawiera, żądanie zostało wysłane
2. THE Edytor_Skryptów SHALL umożliwiać uruchamianie testów bezpośrednio z edytora z panelem wyników wyświetlającym status każdego testu (pass/fail)
3. THE Framework_Testowy SHALL umożliwiać skryptom testowym korzystanie ze wszystkich funkcji GM_API dostępnych dla testowanego Skryptu_Użytkownika
4. WHEN użytkownik uruchamia testy, THE Framework_Testowy SHALL wygenerować raport testowy zawierający liczbę testów, wyniki (pass/fail), czas wykonania i szczegóły błędów
5. THE Rozszerzenie SHALL rozpoznawać skrypty testowe na podstawie konwencji nazewnictwa (np. `*.test.user.js`) lub dyrektywy `@test` w Nagłówku_Meta