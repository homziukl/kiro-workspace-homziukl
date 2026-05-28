# Plan Implementacji: Amazon Tampermonkey Firefox Extension

## Przegląd

Implementacja rozszerzenia Firefox (Manifest V2) pełniącego rolę menedżera skryptów użytkownika z pełnym parytetem funkcjonalnym z Tampermonkey. Budowa inkrementalna: infrastruktura → silnik rdzeniowy → GM_API → UI → funkcje zaawansowane → testy. Język: TypeScript, bundler: webpack, testy: Vitest + fast-check.

## Zadania

- [ ] 1. Scaffolding projektu i infrastruktura bazowa
  - [ ] 1.1 Utworzenie struktury katalogów i plików konfiguracyjnych
    - Utworzyć katalog `amazon-tampermonkey-firefox/` z podkatalogami: `src/background/`, `src/content/`, `src/popup/`, `src/options/`, `src/editor/`, `src/core/`, `src/lib/`, `src/assets/`, `test/unit/`, `test/property/`, `test/integration/`, `_locales/en/`, `_locales/pl/`
    - Utworzyć `package.json` z zależnościami: webpack, ts-loader, vitest, fast-check, codemirror, webextension-polyfill
    - Utworzyć `tsconfig.json` z konfiguracją strict mode, target ES2020, module ESNext
    - Utworzyć `webpack.config.js` z entry points: background, content, popup, options, editor
    - Utworzyć `web-ext-config.js` dla Firefox dev tools
    - _Wymagania: 14.1, 14.2, 14.3_

  - [ ] 1.2 Utworzenie pliku manifest.json (Manifest V2)
    - Zdefiniować `manifest_version: 2`, `browser_specific_settings` z `gecko.id`
    - Zadeklarować uprawnienia: `storage`, `tabs`, `webRequest`, `webRequestBlocking`, `notifications`, `clipboardWrite`, `cookies`, `downloads`, `<all_urls>`
    - Zdefiniować `optional_permissions` dla dynamicznego żądania dostępu do domen
    - Skonfigurować `background.scripts`, `content_scripts`, `browser_action`, `options_ui`, `web_accessible_resources`
    - _Wymagania: 14.1, 14.3, 14.4, 14.5_

  - [ ] 1.3 Utworzenie wspólnych typów TypeScript (`src/core/types.ts`)
    - Zdefiniować interfejsy: `UserScript`, `ScriptMetadata`, `RequireDirective`, `ResourceDirective`, `ExtensionSettings`, `TrashedScript`, `Snapshot`, `ProfileResult`, `AuditEntry`, `ScriptChain`, `ChainStep`, `ScheduledScript`, `MacroAction`, `Macro`, `MockRule`, `ScriptFolder`, `MarketplaceEntry`, `GMStorageEntry`, `ValueChangeListener`, `NetworkBudget`, `NetworkLimits`, `ManagedConfig`
    - Zdefiniować typy enum i union: `RunAt`, `SandboxMode`, `ScriptType`, `InstallSource`
    - _Wymagania: 1–51 (typy bazowe dla całego projektu)_

  - [ ] 1.4 Implementacja browser polyfill (`src/lib/browser-polyfill.ts`)
    - Wrapper zapewniający kompatybilność `chrome.*` → `browser.*` API
    - Promise-based API dla callback-based Chrome API
    - _Wymagania: 14.3_

  - [ ] 1.5 Implementacja wrappera IndexedDB (`src/lib/idb-wrapper.ts`)
    - Promise-based wrapper nad IndexedDB z obsługą: otwieranie bazy, tworzenie object stores, CRUD operacje, transakcje
    - Definicja schematów: `scripts`, `gm_storage`, `trash`, `snapshots`, `resources`, `compiled_cache`, `audit_log`
    - Obsługa migracji wersji bazy danych
    - _Wymagania: 5, 11, 16, 17, 19, 20, 28_

  - [ ] 1.6 Implementacja event bus (`src/lib/event-bus.ts`)
    - Wewnętrzny system zdarzeń (publish/subscribe) do komunikacji background ↔ UI
    - Obsługa `browser.runtime.sendMessage` i `browser.runtime.onMessage`
    - Typowane zdarzenia (TypeScript generics)
    - _Wymagania: 14.1_

- [ ] 2. Punkt kontrolny — Weryfikacja scaffoldingu
  - Upewnij się, że projekt kompiluje się bez błędów, zapytaj użytkownika w razie wątpliwości.

- [ ] 3. Silnik rdzeniowy — Parser nagłówka meta i dopasowanie URL
  - [ ] 3.1 Implementacja MetaHeaderParser (`src/core/meta-header-parser.ts`)
    - Funkcja `parse(source: string): ParseResult<ScriptMetadata>` — parsowanie bloku `// ==UserScript==` ... `// ==/UserScript==`
    - Obsługa wszystkich dyrektyw: `@name`, `@namespace`, `@version`, `@description`, `@author`, `@match`, `@include`, `@exclude`, `@exclude-match`, `@run-at`, `@noframes`, `@unwrap`, `@grant`, `@connect`, `@require`, `@resource`, `@updateURL`, `@downloadURL`, `@sandbox`, `@webRequest`, `@wait-for`, `@if-element`, `@if-time`, `@if-day`, `@ts`, `@module`, `@on-event`, `@test`, `@type css`
    - Funkcja `format(metadata: ScriptMetadata): string` — Pretty Printer
    - Funkcja `validate(metadata: ScriptMetadata): ValidationResult` — walidacja wymaganych pól (`@name`)
    - Obsługa bloków CDATA
    - _Wymagania: 15.1–15.12, 24.1–24.3_

  - [ ]* 3.2 Test właściwości: Round-trip parsowania nagłówka meta
    - **Właściwość 1: Meta header parse/format round-trip**
    - **Waliduje: Wymaganie 15.12**
    - Generator `arbitraryScriptMetadata()` — losowe obiekty `ScriptMetadata`
    - Asercja: `parse(format(metadata))` ≡ `metadata`

  - [ ]* 3.3 Testy jednostkowe parsera nagłówka meta (`test/unit/meta-header-parser.test.ts`)
    - Testy konkretnych przykładów: minimalny nagłówek, pełny nagłówek, brakujący `@name`, nieprawidłowe dyrektywy
    - Testy edge cases: puste linie, komentarze, duplikaty dyrektyw, znaki specjalne
    - _Wymagania: 15.1–15.11_

  - [ ] 3.4 Implementacja URL matcher (`src/core/url-matcher.ts`)
    - Obsługa match patterns (`*://*.amazon.com/*`), wyrażeń regularnych, wzorców glob
    - Funkcja `matchUrl(url, patterns): boolean` z logiką: match/include AND NOT exclude/exclude-match
    - _Wymagania: 3.1, 3.3_

  - [ ]* 3.5 Test właściwości: Poprawność dopasowania wzorców URL
    - **Właściwość 6: URL pattern matching correctness**
    - **Waliduje: Wymagania 3.1, 3.3**
    - Generatory `arbitraryMatchPattern()` i `arbitraryUrl()`

  - [ ]* 3.6 Testy jednostkowe URL matcher (`test/unit/url-matcher.test.ts`)
    - Testy match patterns, glob, regex, exclude, exclude-match, edge cases
    - _Wymagania: 3.1, 3.3_

  - [ ] 3.7 Implementacja domain matcher (`src/core/domain-matcher.ts`)
    - Dopasowanie domen z obsługą wildcard (`*.example.com`)
    - Logika białej i czarnej listy
    - _Wymagania: 22.2, 22.3, 22.4_

  - [ ]* 3.8 Test właściwości: Egzekwowanie czarnej i białej listy domen
    - **Właściwość 11: Blacklist/whitelist domain enforcement**
    - **Waliduje: Wymagania 22.2, 22.4**

  - [ ]* 3.9 Testy jednostkowe domain matcher (`test/unit/domain-matcher.test.ts`)
    - Testy wildcard, puste listy, tryb whitelist vs blacklist
    - _Wymagania: 22.2–22.4_

  - [ ] 3.10 Implementacja condition evaluator (`src/core/condition-evaluator.ts`)
    - Ewaluacja `@if-element` (selektor CSS), `@if-time` (zakres godzin), `@if-day` (dni tygodnia)
    - Logika AND — wszystkie warunki muszą być spełnione
    - _Wymagania: 29.1–29.5_

  - [ ]* 3.11 Test właściwości: Ewaluacja warunków ładowania (AND logic)
    - **Właściwość 15: Conditional loading AND logic**
    - **Waliduje: Wymagania 29.4, 29.5**

  - [ ]* 3.12 Testy jednostkowe condition evaluator (`test/unit/condition-evaluator.test.ts`)
    - Testy kombinacji warunków, edge cases (północ, zmiana dnia)
    - _Wymagania: 29.1–29.5_


- [ ] 4. Punkt kontrolny — Weryfikacja silnika rdzeniowego
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika w razie wątpliwości.

- [ ] 5. Warstwa przechowywania danych (Storage Layer)
  - [ ] 5.1 Implementacja StorageManager (`src/background/storage-manager.ts`)
    - CRUD skryptów w IndexedDB (saveScript, loadScript, loadAllScripts, deleteScript)
    - GM_API data storage z izolacją per-skrypt (namespace `{scriptId}::{key}`)
    - Ustawienia rozszerzenia w `browser.storage.local` (getSettings, updateSettings)
    - Kosz skryptów: moveToTrash, restoreFromTrash, getTrash, emptyTrash, autoCleanTrash
    - Snapshoty: createSnapshot, getSnapshots, restoreSnapshot (limit 20 per skrypt)
    - Cache zasobów: cacheResource, getCachedResource
    - Cache prekompilacji: cacheCompiled, getCompiled, pruneCache
    - _Wymagania: 5.1–5.8, 11, 16.1–16.2, 17.1–17.2, 19.1–19.6, 20.1–20.5, 28.1–28.5_

  - [ ]* 5.2 Test właściwości: Round-trip przechowywania danych GM_API
    - **Właściwość 2: GM storage setValue/getValue round-trip**
    - **Waliduje: Wymagania 5.9, 5.10**
    - Generator `arbitraryJsonValue()` — losowe wartości JSON-serializowalne

  - [ ]* 5.3 Test właściwości: Izolacja danych storage między skryptami
    - **Właściwość 9: Per-script storage data isolation**
    - **Waliduje: Wymaganie 13.2**

  - [ ]* 5.4 Test właściwości: Round-trip kosza skryptów
    - **Właściwość 14: Trash delete/restore round-trip**
    - **Waliduje: Wymagania 19.1, 19.3**

  - [ ]* 5.5 Testy jednostkowe StorageManager (`test/unit/storage-manager.test.ts`)
    - Testy CRUD z mock IndexedDB, izolacja per-skrypt, kosz, snapshoty, cache
    - _Wymagania: 5.1–5.8, 19.1–19.6, 20.1–20.5, 28.1–28.5_

- [ ] 6. Bezpieczeństwo i kryptografia
  - [ ] 6.1 Implementacja SecurityManager (`src/background/security-manager.ts`)
    - Tworzenie sandboxa: `createSandbox(script, grants)` z `wrappedJSObject` i `exportFunction`
    - Walidacja @grant: `validateGrant(scriptId, apiName)`
    - Walidacja @connect: `checkConnectDomain(scriptId, url)`
    - Szyfrowanie/deszyfrowanie danych wrażliwych
    - Obliczanie i weryfikacja hashy SHA-256: `computeHash`, `verifyHash`
    - Weryfikacja SRI (sha256/384/512): `verifySRI`
    - _Wymagania: 13.1–13.7, 16.4–16.5, 43.1–43.5_

  - [ ] 6.2 Implementacja crypto-utils (`src/core/crypto-utils.ts`)
    - Funkcje hashujące (SHA-256, SHA-384, SHA-512) z Web Crypto API
    - Szyfrowanie AES-GCM z kluczem powiązanym z profilem
    - _Wymagania: 13.6, 43.1_

  - [ ] 6.3 Implementacja SRI verifier (`src/core/sri-verifier.ts`)
    - Parsowanie formatu SRI hash (`sha256-...`, `sha384-...`, `sha512-...`)
    - Weryfikacja integralności zasobów
    - _Wymagania: 16.4, 16.5_

  - [ ]* 6.4 Test właściwości: Weryfikacja integralności SRI
    - **Właściwość 12: SRI hash verification**
    - **Waliduje: Wymagania 16.4, 16.5**

  - [ ]* 6.5 Test właściwości: Spójność hasha zawartości skryptu
    - **Właściwość 13: Content hash consistency**
    - **Waliduje: Wymagania 43.1, 43.2**

  - [ ]* 6.6 Test właściwości: Egzekwowanie uprawnień @grant
    - **Właściwość 8: @grant access control enforcement**
    - **Waliduje: Wymagania 4.8, 4.9**

  - [ ]* 6.7 Test właściwości: Egzekwowanie domen @connect
    - **Właściwość 10: @connect domain enforcement**
    - **Waliduje: Wymaganie 13.5**

  - [ ]* 6.8 Testy jednostkowe crypto-utils i SRI verifier
    - Testy deterministyczności hashowania, znane wektory testowe, nieprawidłowe formaty
    - _Wymagania: 13.5, 13.6, 16.4, 16.5, 43.1–43.3_

- [ ] 7. Punkt kontrolny — Weryfikacja warstwy storage i bezpieczeństwa
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika w razie wątpliwości.

- [ ] 8. Silnik wstrzykiwania i sandbox
  - [ ] 8.1 Implementacja InjectionEngine (`src/background/injection-engine.ts`)
    - `matchUrl(url, patterns)` — delegacja do url-matcher z logiką include/exclude
    - `getMatchingScripts(url, tabId)` — zwraca skrypty posortowane po `order`, z uwzględnieniem: enabled, domain lists, conditions
    - `inject(tabId, script, frameId?)` — wstrzykiwanie przez `browser.tabs.executeScript` z odpowiednim `runAt`
    - `evaluateConditions(script, tabId)` — delegacja do condition-evaluator
    - `cleanup(tabId, scriptId)` — czyszczenie instancji skryptu
    - Obsługa `@noframes` — pomijanie iframe
    - Obsługa `@unwrap` — wstrzykiwanie bez wrappera
    - Obsługa cache prekompilacji
    - _Wymagania: 3.1–3.7, 16.1–16.3, 24.1–24.3, 25.1–25.5, 29.1–29.5_

  - [ ]* 8.2 Test właściwości: Zachowanie kolejności wstrzykiwania skryptów
    - **Właściwość 7: Script injection order preservation**
    - **Waliduje: Wymaganie 3.5**

  - [ ] 8.3 Implementacja content script (`src/content/content-script.ts`)
    - Główny content script — komunikacja z background, odbieranie skryptów do wstrzyknięcia
    - Nasłuchiwanie na `browser.runtime.onMessage` dla poleceń inject/cleanup
    - Obsługa `@run-at`: document-start, document-end, document-idle, document-body, context-menu
    - _Wymagania: 3.1, 3.2, 3.6_

  - [ ] 8.4 Implementacja sandbox (`src/content/sandbox.ts`)
    - Izolacja skryptów użytkownika przez `wrappedJSObject` i `exportFunction` (Firefox-specific)
    - Obsługa `@sandbox` modes: raw, JavaScript, DOM
    - Obsługa `@grant none` — bezpośrednie wykonanie w kontekście strony
    - Udostępnianie `unsafeWindow` gdy `@grant unsafeWindow`
    - Try/catch wrapper — błąd jednego skryptu nie blokuje pozostałych
    - _Wymagania: 6.4, 6.5, 13.1, 13.3, 13.7_

  - [ ] 8.5 Implementacja MutationObserver (`src/content/mutation-observer.ts`)
    - Obsługa `@wait-for` — monitorowanie DOM i wstrzykiwanie po pojawieniu się elementu
    - Timeout z konfiguracją (domyślnie 10s)
    - Obsługa `@if-element` — sprawdzanie obecności elementu
    - _Wymagania: 25.1–25.5, 29.1_


- [ ] 9. GM_API Bridge — implementacja kompletnego API
  - [ ] 9.1 Implementacja GM_API Bridge (`src/content/gm-api-bridge.ts`)
    - Proxy GM_* do background script przez `browser.runtime.sendMessage`
    - Budowanie obiektu GM_API per skrypt na podstawie deklaracji `@grant`
    - Walidacja uprawnień przed każdym wywołaniem
    - _Wymagania: 4.8, 4.9_

  - [ ] 9.2 Implementacja GM_API Storage (GM_setValue, GM_getValue, GM_deleteValue, GM_listValues, GM_setValues, GM_getValues, GM_deleteValues)
    - Delegacja do StorageManager z izolacją per-skrypt
    - Obsługa wartości JSON-serializowalnych
    - _Wymagania: 5.1–5.6_

  - [ ] 9.3 Implementacja GM_addValueChangeListener i GM_removeValueChangeListener
    - Rejestracja callbacków per klucz per skrypt
    - Powiadamianie o zmianach z parametrem `remote` (zmiana z innej karty)
    - _Wymagania: 5.7, 5.8_

  - [ ] 9.4 Implementacja GM_xmlhttpRequest
    - Proxy żądań HTTP przez background script (omijanie CORS)
    - Obsługa: method, url, headers, data, responseType, timeout, onload, onerror, onprogress, ontimeout
    - Zwracanie AbortHandle do anulowania żądania
    - Walidacja `@connect` domains
    - _Wymagania: 4.1, 13.5_

  - [ ] 9.5 Implementacja GM_addStyle i GM_addElement
    - `GM_addStyle(css)` — wstrzykiwanie `<style>` na stronę
    - `GM_addElement(tag, attrs)` i `GM_addElement(parent, tag, attrs)` — tworzenie elementów DOM
    - Obsługa elementu `<script>` z atrybutami src, textContent, type
    - _Wymagania: 4.2, 6.1–6.3_

  - [ ] 9.6 Implementacja GM_notification, GM_setClipboard, GM_openInTab
    - `GM_notification(details)` — powiadomienia systemowe przez `browser.notifications`
    - `GM_setClipboard(data, type)` — kopiowanie do schowka
    - `GM_openInTab(url, options)` — otwieranie kart z opcjami active, insert, setParent
    - _Wymagania: 4.3, 4.4, 4.5_

  - [ ] 9.7 Implementacja GM_registerMenuCommand i GM_unregisterMenuCommand
    - Rejestracja poleceń w menu kontekstowym rozszerzenia
    - Zwracanie identyfikatora polecenia
    - _Wymagania: 4.6, 4.7_

  - [ ] 9.8 Implementacja GM_download
    - `GM_download(details)` i `GM_download(url, name)` — pobieranie plików
    - Obsługa: headers, saveAs, onload, onerror, onprogress, ontimeout
    - _Wymagania: 7.1, 7.2_

  - [ ] 9.9 Implementacja GM_webRequest
    - `GM_webRequest(rules, listener)` — przechwytywanie i modyfikowanie żądań HTTP
    - Obsługa reguł: redirect, cancel
    - _Wymagania: 7.3_

  - [ ] 9.10 Implementacja GM_cookie (list, set, delete)
    - Proxy do `browser.cookies` API
    - Walidacja `@grant GM_cookie`
    - _Wymagania: 7.4–7.7_

  - [ ] 9.11 Implementacja GM_getTab, GM_saveTab, GM_getTabs
    - Trwałe obiekty kart per-karta
    - Komunikacja międzykartowa
    - _Wymagania: 8.1–8.3_

  - [ ]* 9.12 Test właściwości: Round-trip danych karty
    - **Właściwość 4: Tab data save/get round-trip**
    - **Waliduje: Wymaganie 8.4**

  - [ ] 9.13 Implementacja GM_info, GM_log, GM_getResourceText, GM_getResourceURL
    - `GM_info` — obiekt z metadanymi skryptu i informacjami o środowisku
    - `GM_log(message)` — logowanie z prefiksem nazwy skryptu
    - `GM_getResourceText(name)` i `GM_getResourceURL(name)` — dostęp do zasobów @resource
    - _Wymagania: 9.1–9.5_

  - [ ]* 9.14 Test właściwości: Round-trip zasobów zewnętrznych
    - **Właściwość 5: External resource round-trip**
    - **Waliduje: Wymaganie 17.6**

  - [ ] 9.15 Implementacja GM_audio i window.onurlchange
    - `GM_audio` — setMute, getState, addStateChangeListener, removeStateChangeListener
    - `window.onurlchange` — detekcja nawigacji SPA
    - _Wymagania: 9.6, 9.7_

  - [ ] 9.16 Implementacja GM_throttle i GM_debounce (`src/core/throttle-debounce.ts`)
    - `GM_throttle(fn, ms)` — ograniczenie częstotliwości wywołań
    - `GM_debounce(fn, ms)` — opóźnienie wywołania
    - _Wymagania: 27.3, 27.4_

  - [ ]* 9.17 Testy jednostkowe throttle/debounce (`test/unit/throttle-debounce.test.ts`)
    - Testy timing, wielokrotne wywołania, anulowanie
    - _Wymagania: 27.3, 27.4_

  - [ ] 9.18 Implementacja window.close i window.focus
    - Proxy do `browser.tabs` API
    - _Wymagania: 6.6, 6.7_

- [ ] 10. Punkt kontrolny — Weryfikacja GM_API
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika w razie wątpliwości.

- [ ] 11. ScriptManager i Background Page
  - [ ] 11.1 Implementacja ScriptManager (`src/background/script-manager.ts`)
    - `install(source, origin)` — parsowanie nagłówka meta, walidacja, zapis do storage, dialog instalacji
    - `uninstall(scriptId)` — przeniesienie do kosza (soft delete)
    - `update(scriptId, code)` — aktualizacja kodu, tworzenie snapshota, przeliczenie hasha
    - `toggle(scriptId, enabled)` — włączanie/wyłączanie skryptu
    - `reorder(scriptIds)` — zmiana kolejności (drag-and-drop)
    - `checkUpdates()` — sprawdzanie aktualizacji z @updateURL co 24h
    - Pobieranie i cache'owanie zasobów @require i @resource przy instalacji
    - Weryfikacja SRI dla @require i @resource
    - _Wymagania: 1.1–1.5, 2.1–2.6, 16.1–16.5, 17.1–17.5, 43.1–43.5_

  - [ ] 11.2 Implementacja HashVerifier (`src/background/hash-verifier.ts`)
    - Obliczanie hasha przy zapisie skryptu
    - Weryfikacja hasha przy ładowaniu skryptu
    - Alert przy wykryciu modyfikacji
    - Tryb lock — blokowanie edycji
    - _Wymagania: 43.1–43.5_

  - [ ] 11.3 Implementacja Background Page (`src/background/index.ts`)
    - Inicjalizacja wszystkich modułów (ScriptManager, InjectionEngine, StorageManager, SecurityManager, etc.)
    - Router wiadomości — obsługa `browser.runtime.onMessage` z delegacją do odpowiednich modułów
    - Nasłuchiwanie na `browser.webNavigation.onCompleted` — trigger wstrzykiwania
    - Nasłuchiwanie na `browser.webRequest` — obsługa GM_webRequest rules
    - Zarządzanie badge (liczba aktywnych skryptów)
    - _Wymagania: 14.1, 3.1, 12.4_

  - [ ] 11.4 Implementacja importu i eksportu skryptów
    - Eksport wszystkich skryptów jako ZIP (skrypty + ustawienia + dane GM_API)
    - Eksport pojedynczego skryptu jako `.user.js`
    - Import z ZIP z dialogiem zatwierdzenia
    - Obsługa konfliktów nazw (nadpisz / zachowaj oba / anuluj)
    - _Wymagania: 11.1–11.4_

  - [ ]* 11.5 Test właściwości: Round-trip importu i eksportu
    - **Właściwość 3: Import/export round-trip**
    - **Waliduje: Wymaganie 11.5**


- [ ] 12. Punkt kontrolny — Weryfikacja ScriptManager i background
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika w razie wątpliwości.

- [ ] 13. Interfejs użytkownika — Popup
  - [ ] 13.1 Implementacja Popup HTML i CSS (`src/popup/popup.html`, `src/popup/popup.css`)
    - Layout: globalny przełącznik, lista skryptów z przełącznikami, przycisk nagrywania makr
    - Obsługa motywu dark/light (CSS custom properties)
    - Komunikat "Brak aktywnych skryptów na tej stronie" z przyciskiem "Utwórz skrypt"
    - _Wymagania: 12.1–12.5, 44.1_

  - [ ] 13.2 Implementacja Popup logic (`src/popup/popup.ts`)
    - Pobieranie listy skryptów dopasowanych do bieżącej karty z background
    - Przełączniki włącz/wyłącz per skrypt i globalny
    - Kliknięcie nazwy skryptu → otwarcie edytora w nowej karcie
    - Aktualizacja badge na ikonie rozszerzenia
    - Wskaźniki throttlingu i mockowania
    - _Wymagania: 12.1–12.5, 42.4, 50.5_

- [ ] 14. Interfejs użytkownika — Options Page (shell SPA)
  - [ ] 14.1 Implementacja Options Page shell (`src/options/options.html`, `src/options/options.ts`, `src/options/options.css`)
    - SPA z nawigacją zakładkową (router)
    - Zakładki: Pulpit, Skrypty, Edytor, Marketplace, Logi, Kosz, Profiler, Uprawnienia, Audyt, Mockowanie API, Łańcuchy, Harmonogram, Synchronizacja, Listy domen, Powiadomienia, Ustawienia
    - Obsługa motywu dark/light/auto
    - _Wymagania: 44.1–44.4_

  - [ ] 14.2 Implementacja strony Pulpit (`src/options/pages/dashboard.ts`)
    - Podsumowanie: aktywne skrypty, błędy, top 5 najczęściej używanych
    - Oś czasu aktywności
    - Przegląd wydajności
    - Przyciski szybkich akcji
    - _Wymagania: 47.1–47.4_

  - [ ] 14.3 Implementacja listy skryptów (`src/options/pages/scripts-list.ts`)
    - Lista z folderami, drag-and-drop reorder
    - Filtry: aktywne, wyłączone, ostatnio modyfikowane
    - Przełączniki per skrypt i per folder
    - _Wymagania: 2.1–2.6, 45.1–45.5_

  - [ ] 14.4 Implementacja komponentów UI (`src/options/components/`)
    - `script-card.ts` — karta skryptu (nazwa, wersja, status, akcje)
    - `folder-tree.ts` — drzewo folderów z kolorami
    - `theme-toggle.ts` — przełącznik motywu
    - `command-palette.ts` — paleta poleceń (Ctrl+Shift+P)
    - _Wymagania: 44.3, 45.1–45.4, 46.3_

  - [ ] 14.5 Implementacja strony Kosz (`src/options/pages/trash.ts`)
    - Lista usuniętych skryptów z datą usunięcia
    - Przyciski: Przywróć, Usuń trwale, Opróżnij kosz
    - _Wymagania: 19.2–19.6_

  - [ ] 14.6 Implementacja strony Logi (`src/options/pages/logs.ts`)
    - Chronologiczna lista zdarzeń: instalacje, aktualizacje, błędy, ostrzeżenia
    - Przycisk "Wyczyść logi"
    - Automatyczne usuwanie logów starszych niż 7 dni
    - _Wymagania: 18.1–18.5_

  - [ ] 14.7 Implementacja strony Listy domen (`src/options/pages/domain-lists.ts`)
    - Zarządzanie białą i czarną listą domen
    - Obsługa wzorców wildcard
    - Przełącznik trybu whitelist
    - _Wymagania: 22.1–22.5_

  - [ ] 14.8 Implementacja strony Ustawienia (`src/options/pages/settings.ts`)
    - Konfiguracja globalna: motyw, język, timeout @wait-for, rozmiar cache, retencja kosza/audytu
    - Skróty klawiszowe
    - Preferencje powiadomień
    - _Wymagania: 44.1–44.4, 46.1–46.2_

  - [ ] 14.9 Implementacja strony Synchronizacja (`src/options/pages/sync.ts`)
    - Włączanie/wyłączanie synchronizacji
    - Wybór backendu (Firefox Sync / custom)
    - Status synchronizacji
    - _Wymagania: 21.1–21.5_

  - [ ] 14.10 Implementacja strony Powiadomienia (`src/options/pages/notifications.ts`)
    - Lista powiadomień z akcjami
    - Konfiguracja preferencji
    - _Wymagania: 48.1–48.4_

- [ ] 15. Punkt kontrolny — Weryfikacja UI Popup i Options
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika w razie wątpliwości.

- [ ] 16. Edytor skryptów z CodeMirror 6
  - [ ] 16.1 Implementacja konfiguracji CodeMirror 6 (`src/editor/codemirror-setup.ts`)
    - Podświetlanie składni JS/TS/CSS
    - Numeracja linii, automatyczne wcięcie
    - Wyszukiwanie i zamiana (Ctrl+F, Ctrl+H)
    - Obsługa motywu dark/light
    - _Wymagania: 10.1, 10.4_

  - [ ] 16.2 Implementacja autouzupełniania GM_API (`src/editor/gm-api-completions.ts`)
    - Autouzupełnianie dla funkcji GM_API zadeklarowanych w `@grant`
    - Sygnatury funkcji, opisy parametrów
    - _Wymagania: 10.5_

  - [ ] 16.3 Implementacja walidacji nagłówka meta w edytorze (`src/editor/meta-header-lint.ts`)
    - Walidacja struktury nagłówka w czasie rzeczywistym
    - Podświetlanie błędów (brakujące dyrektywy, nieprawidłowe wartości)
    - _Wymagania: 10.2_

  - [ ] 16.4 Implementacja strony edytora (`src/editor/editor-page.html`, `src/editor/editor-page.ts`)
    - Dedykowana strona edytora (nowa karta)
    - Zapis Ctrl+S z tworzeniem snapshota
    - Integracja z ScriptManager
    - _Wymagania: 10.1–10.5_

  - [ ] 16.5 Implementacja edytora w Options Page (`src/options/pages/editor.ts`)
    - Wrapper CodeMirror 6 osadzony w Options Page
    - Przełączanie między skryptami (Ctrl+Tab)
    - _Wymagania: 10.1–10.5, 46.4_

  - [ ] 16.6 Implementacja biblioteki snippetów (`src/editor/snippet-library.ts`)
    - Wbudowane snippety: manipulacja DOM, przechwytywanie sieci, wstrzykiwanie UI, ekstrakcja danych
    - Wstawianie snippetów z menu kontekstowego i skrótu klawiszowego
    - Zapisywanie własnych snippetów
    - _Wymagania: 32.1–32.5_

  - [ ] 16.7 Implementacja diff viewer (`src/options/components/diff-viewer.ts`)
    - Porównanie wersji (snapshoty)
    - Przywracanie wybranej wersji
    - _Wymagania: 20.2–20.4_


- [ ] 17. Punkt kontrolny — Weryfikacja edytora
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika w razie wątpliwości.

- [ ] 18. Live Reload i TypeScript Support
  - [ ] 18.1 Implementacja Live Reload (`src/content/live-reload.ts`)
    - Nasłuchiwanie na zdarzenie zapisu skryptu z background
    - Cleanup starej wersji (usunięcie elementów DOM, odrejestrowanie listenerów, wyczyszczenie timerów)
    - Wstrzyknięcie nowej wersji bez przeładowania strony
    - Powiadomienie toast na stronie
    - Konfiguracja włącz/wyłącz
    - _Wymagania: 30.1–30.4_

  - [ ] 18.2 Implementacja TypeScript worker (`src/editor/typescript-worker.ts`)
    - Web Worker do transpilacji TS → JS w przeglądarce
    - Definicje typów GM_API
    - Wyświetlanie błędów typów w edytorze
    - Rozpoznawanie skryptów TS na podstawie `@ts` lub `.user.ts`
    - Cache'owanie wyniku transpilacji
    - _Wymagania: 31.1–31.5_

- [ ] 19. Funkcje zaawansowane — Sieć i profilowanie
  - [ ] 19.1 Implementacja NetworkSandbox (`src/background/network-sandbox.ts`)
    - Per-skryptowy rate limiting (żądania/s, transfer/min)
    - Konfigurowalny timeout per skrypt (domyślnie 30s)
    - Globalny budżet sieciowy
    - Blokowanie żądań po przekroczeniu limitu z logowaniem
    - _Wymagania: 42.1–42.5_

  - [ ] 19.2 Implementacja Profiler (`src/background/profiler.ts`)
    - Pomiar czasu wykonania per skrypt per załadowanie strony
    - Śledzenie: operacje DOM, zużycie pamięci, żądania sieciowe
    - Eksport danych (JSON/CSV)
    - Globalne włączanie/wyłączanie
    - _Wymagania: 26.1–26.6_

  - [ ] 19.3 Implementacja strony Profiler (`src/options/pages/profiler-view.ts`)
    - Wykresy: trendy czasu wykonania, zużycie pamięci, ranking najwolniejszych
    - Rozbicie per-strona
    - Przycisk eksportu
    - _Wymagania: 26.3–26.5_

  - [ ] 19.4 Implementacja AuditLogger (`src/background/audit-logger.ts`)
    - Logowanie operacji per skrypt: uruchomienia, żądania HTTP, zapis danych, modyfikacje DOM
    - Filtrowanie, eksport JSON
    - Retencja z konfiguracją (domyślnie 30 dni)
    - Tryb prywatności per skrypt
    - _Wymagania: 41.1–41.5_

  - [ ] 19.5 Implementacja strony Audyt (`src/options/pages/audit.ts`)
    - Dziennik audytu z filtrami
    - Eksport
    - _Wymagania: 41.2–41.3_

  - [ ] 19.6 Implementacja strony Uprawnienia (`src/options/pages/permissions.ts`)
    - Macierz: skrypty × uprawnienia (domeny, GM_API, dane)
    - Wyróżnianie nadmiernych uprawnień
    - Cofanie uprawnień
    - Alert bezpieczeństwa dla nietypowych uprawnień
    - _Wymagania: 40.1–40.5_

  - [ ] 19.7 Implementacja NotificationCenter (`src/background/notification-center.ts`)
    - Agregacja powiadomień: aktualizacje, błędy, konflikty sync, alerty bezpieczeństwa
    - Badge z liczbą nieprzeczytanych
    - _Wymagania: 48.1–48.4_

  - [ ] 19.8 Implementacja SyncManager (`src/background/sync-manager.ts`)
    - Synchronizacja przez Firefox Sync / custom backend
    - Propagacja zmian w ciągu 5 minut
    - Wykrywanie i rozwiązywanie konfliktów
    - _Wymagania: 21.1–21.5_

- [ ] 20. Punkt kontrolny — Weryfikacja funkcji zaawansowanych
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika w razie wątpliwości.

- [ ] 21. Automatyzacja i workflow
  - [ ] 21.1 Implementacja Scheduler (`src/background/scheduler.ts`)
    - Parser wyrażeń cron-like (`src/core/cron-parser.ts`)
    - Planowanie wykonania skryptów w tle
    - Otwieranie karty w tle gdy skrypt wymaga kontekstu strony
    - Historia wykonań z wynikami
    - _Wymagania: 37.1–37.5_

  - [ ] 21.2 Implementacja strony Harmonogram (`src/options/pages/scheduler-view.ts`)
    - Wizualny cron builder (`src/options/components/cron-builder.ts`)
    - Historia zaplanowanych wykonań
    - _Wymagania: 37.4, 37.5_

  - [ ] 21.3 Implementacja ChainExecutor (`src/background/chain-executor.ts`)
    - Wykonywanie sekwencji skryptów
    - Przekazywanie danych przez współdzielony obiekt kontekstu
    - Obsługa błędów: pominięcie, ponowna próba, przerwanie
    - Logowanie wykonania łańcucha
    - _Wymagania: 36.1–36.5_

  - [ ] 21.4 Implementacja strony Łańcuchy (`src/options/pages/chains.ts`)
    - Wizualny edytor łańcuchów (drag-and-drop)
    - _Wymagania: 36.1–36.2_

  - [ ] 21.5 Implementacja Event Triggers
    - Obsługa dyrektywy `@on-event` w InjectionEngine
    - Nasłuchiwanie zdarzeń: nowa karta, przełączenie karty, utrata/przywrócenie połączenia, zmiana rozdzielczości, bateria, bezczynność
    - _Wymagania: 38.1–38.5_

  - [ ] 21.6 Implementacja MacroRecorder (`src/background/macro-recorder.ts`)
    - Nagrywanie akcji: kliknięcia, wpisywanie, przewijanie, nawigacja
    - Generowanie skryptu `.user.js` z nagranych akcji
    - Odtwarzanie z kontrolą prędkości (0.5x, 1x, 2x, 5x)
    - Eksport makra jako `.user.js`
    - _Wymagania: 39.1–39.5_

- [ ] 22. Funkcje zaawansowane — Edytor i integracje
  - [ ] 22.1 Implementacja panelu debuggera (`src/editor/debugger-panel.ts`)
    - Breakpointy na marginesie numeru linii
    - Step over, step into, step out
    - Inspekcja zmiennych i stosu wywołań
    - Inspekcja stanu GM_API
    - _Wymagania: 35.1–35.3_

  - [ ] 22.2 Implementacja panelu konsoli (`src/editor/console-panel.ts`)
    - Wyjście skryptu: console.log, GM_log, błędy w czasie rzeczywistym
    - _Wymagania: 35.4_

  - [ ] 22.3 Implementacja obsługi skryptów wieloplikowych
    - Obsługa dyrektywy `@module`
    - Drzewo plików w edytorze
    - Bundlowanie modułów ES przed wstrzyknięciem
    - _Wymagania: 34.1–34.5_

  - [ ] 22.4 Implementacja CSS Injection Mode
    - Rozpoznawanie `.user.css` i `@type css`
    - Uproszczony edytor CSS z podglądem na żywo
    - Opcjonalna transpilacja SCSS/LESS
    - _Wymagania: 49.1–49.5_

  - [ ] 22.5 Implementacja API Mocker (`src/background/api-mocker.ts`)
    - Przechwytywanie żądań HTTP pasujących do reguł
    - Zwracanie skonfigurowanych odpowiedzi
    - Import/eksport reguł JSON
    - Włączanie/wyłączanie per reguła i globalnie
    - _Wymagania: 50.1–50.5_

  - [ ] 22.6 Implementacja strony Mockowanie API (`src/options/pages/api-mock.ts`)
    - Wizualny edytor reguł
    - _Wymagania: 50.1, 50.3_

  - [ ] 22.7 Implementacja panelu testów (`src/editor/test-runner-panel.ts`)
    - Wbudowany framework testowy z asercjami
    - Uruchamianie testów z edytora
    - Panel wyników (pass/fail)
    - Rozpoznawanie skryptów testowych (`*.test.user.js`, `@test`)
    - _Wymagania: 51.1–51.5_

- [ ] 23. Wdrożenie korporacyjne i Marketplace
  - [ ] 23.1 Implementacja obsługi managed storage i provisioning JSON
    - Odczyt konfiguracji z managed storage
    - Predefiniowane ustawienia, preinstalowane skrypty, listy domen
    - Oznaczanie wymuszonych ustawień jako nieedytowalne
    - _Wymagania: 23.1–23.5_

  - [ ] 23.2 Implementacja strony Marketplace (`src/options/pages/marketplace.ts`)
    - Katalog skryptów z wersjonowaniem, ocenami, liczbą instalacji
    - Instalacja jednym kliknięciem
    - Wyszukiwanie i filtrowanie
    - Recenzje i komentarze
    - _Wymagania: 33.1–33.5_

  - [ ] 23.3 Implementacja wykrywania nadmiernych zdarzeń
    - Automatyczne wykrywanie skryptów generujących nadmierną liczbę zdarzeń
    - Logowanie ostrzeżeń
    - Konfiguracja limitów per typ zdarzenia
    - _Wymagania: 27.1, 27.2, 27.5_

- [ ] 24. Lokalizacja i zasoby
  - [ ] 24.1 Utworzenie plików lokalizacji (`_locales/en/messages.json`, `_locales/pl/messages.json`)
    - Tłumaczenia wszystkich stringów UI
    - _Wymagania: 14.1_

  - [ ] 24.2 Utworzenie ikon rozszerzenia (`src/assets/icons/`)
    - Ikony: 16px, 32px, 48px, 128px
    - _Wymagania: 14.1_

  - [ ] 24.3 Utworzenie motywów CSS (`src/assets/themes/dark.css`, `src/assets/themes/light.css`)
    - CSS custom properties dla dark/light mode
    - _Wymagania: 44.1–44.4_

- [ ] 25. Punkt kontrolny — Weryfikacja kompletności funkcjonalnej
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika w razie wątpliwości.


- [ ] 26. Testy integracyjne
  - [ ]* 26.1 Test integracyjny: pełny flow wstrzykiwania (`test/integration/injection-flow.test.ts`)
    - Scenariusz: ładowanie strony → dopasowanie URL → sandbox → wstrzyknięcie → wywołanie GM_API → odpowiedź
    - Mock browser API (webextensions-polyfill)
    - _Wymagania: 3.1–3.7, 4.1–4.9, 13.1_

  - [ ]* 26.2 Test integracyjny: Live Reload (`test/integration/live-reload.test.ts`)
    - Scenariusz: zapis w edytorze → cleanup starej wersji → wstrzyknięcie nowej → powiadomienie toast
    - _Wymagania: 30.1–30.3_

  - [ ]* 26.3 Test integracyjny: konflikty synchronizacji (`test/integration/sync-conflict.test.ts`)
    - Scenariusz: jednoczesna modyfikacja → wykrycie konfliktu → dialog wyboru → rozwiązanie
    - _Wymagania: 21.4_

- [ ] 27. Podłączenie wszystkich komponentów i finalne wiring
  - [ ] 27.1 Integracja wszystkich modułów w background page
    - Podłączenie: ScriptManager, InjectionEngine, StorageManager, SecurityManager, Profiler, AuditLogger, Scheduler, NetworkSandbox, SyncManager, NotificationCenter, HashVerifier, MacroRecorder, ChainExecutor, APIMocker
    - Routing wiadomości z popup, options, content scripts do odpowiednich modułów
    - _Wymagania: 14.1_

  - [ ] 27.2 Integracja content script z sandbox i GM_API bridge
    - Podłączenie content-script.ts → sandbox.ts → gm-api-bridge.ts → mutation-observer.ts → live-reload.ts
    - _Wymagania: 3.1, 13.1_

  - [ ] 27.3 Integracja Options Page z wszystkimi stronami
    - Podłączenie routera SPA do wszystkich zakładek
    - Komunikacja z background przez event bus
    - _Wymagania: 14.1_

  - [ ] 27.4 Konfiguracja webpack build
    - Entry points: background, content, popup, options, editor
    - Output do `dist/` z prawidłową strukturą
    - Copy plugin dla manifest.json, HTML, ikony, lokalizacje
    - _Wymagania: 14.1_

- [ ] 28. Końcowy punkt kontrolny
  - Upewnij się, że wszystkie testy przechodzą, build webpack generuje prawidłowe rozszerzenie, zapytaj użytkownika w razie wątpliwości.

## Uwagi

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie odwołuje się do konkretnych wymagań dla śledzenia pokrycia
- Punkty kontrolne zapewniają inkrementalną walidację
- Testy właściwości (property-based) walidują uniwersalne właściwości poprawności z dokumentu projektowego
- Testy jednostkowe walidują konkretne przykłady i przypadki brzegowe
- Kolejność zadań zapewnia, że każdy krok buduje na poprzednich — brak osieroconego kodu
