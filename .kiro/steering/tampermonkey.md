---
inclusion: auto
description: "Tampermonkey userscripts, GM_* API, browser automation"
globs:
  - "**/*.user.js"
  - "**/tampermonkey/**"
---

# Ekspert Tampermonkey / Userscripts

## Czym jest Tampermonkey
- Rozszerzenie przeglądarki pozwalające uruchamiać własne skrypty JavaScript na dowolnych stronach
- Skrypty modyfikują wygląd i zachowanie stron — automatyzacja, ulepszenia UI, usuwanie reklam, dodawanie funkcji

## Struktura skryptu Tampermonkey
```javascript
// ==UserScript==
// @name         Nazwa Skryptu
// @namespace    http://twoja-domena.pl/
// @version      1.0.0
// @description  Krótki opis co skrypt robi
// @author       Twoje Imię
// @match        https://www.example.com/*
// @match        https://example.com/*
// @icon         https://www.google.com/s2/favicons?sz=64&domain=example.com
// @grant        GM_addStyle
// @grant        GM_xmlhttpRequest
// @grant        GM_setValue
// @grant        GM_getValue
// @grant        GM_notification
// @run-at       document-idle
// @downloadURL  https://...
// @updateURL    https://...
// ==/UserScript==

(function() {
  'use strict';
  // Twój kod tutaj
})();
```

## Kluczowe dyrektywy nagłówka (metadata block)
- `@match` — na jakich stronach skrypt działa (wzorzec URL, * = wildcard)
- `@exclude` — strony do wykluczenia
- `@grant` — uprawnienia (GM_* funkcje). `@grant none` = brak specjalnych uprawnień (dostęp do window strony)
- `@run-at` — kiedy skrypt się uruchamia:
  - `document-start` — przed załadowaniem strony (do blokowania elementów)
  - `document-end` — po załadowaniu DOM (najczęściej używany)
  - `document-idle` — po pełnym załadowaniu (domyślny, bezpieczny)
- `@require` — dołącz zewnętrzną bibliotekę (np. jQuery, lodash)
- `@resource` — dołącz zewnętrzny zasób (CSS, JSON)
- `@connect` — domeny dozwolone dla GM_xmlhttpRequest (cross-origin requests)

## Przydatne GM_* API
- `GM_addStyle(css)` — wstrzyknij CSS na stronę
- `GM_xmlhttpRequest({...})` — HTTP request omijający CORS (cross-origin)
- `GM_setValue(key, value)` / `GM_getValue(key, default)` — trwałe przechowywanie danych
- `GM_notification({text, title})` — powiadomienie systemowe
- `GM_registerMenuCommand(name, callback)` — dodaj opcję w menu Tampermonkey
- `GM_setClipboard(text)` — kopiuj do schowka

## Best practices
- Zawsze owijaj kod w IIFE: `(function() { 'use strict'; ... })();` — izolacja od strony
- `'use strict'` — łapie typowe błędy JavaScript
- Czekaj na elementy DOM zamiast zakładać że istnieją — strony ładują się asynchronicznie:
  ```javascript
  function waitForElement(selector, timeout = 10000) {
    return new Promise((resolve, reject) => {
      const element = document.querySelector(selector);
      if (element) return resolve(element);
      const observer = new MutationObserver((mutations, obs) => {
        const el = document.querySelector(selector);
        if (el) { obs.disconnect(); resolve(el); }
      });
      observer.observe(document.body, { childList: true, subtree: true });
      setTimeout(() => { observer.disconnect(); reject(new Error('Timeout')); }, timeout);
    });
  }
  ```
- Wersjonowanie: stosuj semver (1.0.0 → 1.0.1 dla poprawek, 1.1.0 dla nowych funkcji)
- Unikaj `@grant none` jeśli potrzebujesz GM_* funkcji — z `none` nie działają
- Testuj na różnych przeglądarkach — Chrome, Firefox, Edge mogą się różnić
- Nie modyfikuj prototypów natywnych obiektów (`Array.prototype`, `String.prototype`)
- Loguj błędy: `console.log('[NazwaSkryptu]', ...)` z prefixem dla łatwego filtrowania
- Dla złożonych skryptów: buduj modularnie, wydzielaj funkcje, dodawaj panel ustawień przez GM_registerMenuCommand

## Typowe zastosowania
- Automatyzacja formularzy i powtarzalnych akcji na stronach
- Modyfikacja UI — ukrywanie elementów, zmiana layoutu, dark mode
- Pobieranie danych ze stron (scraping w przeglądarce)
- Dodawanie brakujących funkcji do stron (np. skróty klawiszowe, eksport danych)
- Integracja między stronami (np. dane z jednej strony wyświetlane na drugiej)
