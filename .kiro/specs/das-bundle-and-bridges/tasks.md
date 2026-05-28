# Implementation Plan: DAS Bundle and Bridges

## Overview

Plan implementacji bundlingu esbuild i warstwy MCP Bridge dla Direction Advisory Simulator. Zadania budują się inkrementalnie — od konfiguracji bundlera, przez nowy moduł `bridge.js`, modyfikacje istniejących modułów, po testy property-based i integracyjne. Język implementacji: JavaScript (ES modules + esbuild IIFE bundle).

## Tasks

- [x] 1. Konfiguracja esbuild i skryptów build
  - [x] 1.1 Dodaj esbuild do devDependencies i skrypty build/dev w `direction-advisory-simulator/package.json`
    - Dodaj `"esbuild": "^0.25.0"` do `devDependencies`
    - Dodaj skrypt `"build": "esbuild js/app-entry.js --bundle --format=iife --global-name=DAS --outfile=js/das-bundle.js --sourcemap --target=es2020 --log-level=info"`
    - Dodaj skrypt `"dev": "esbuild js/app-entry.js --bundle --format=iife --global-name=DAS --outfile=js/das-bundle.js --sourcemap --target=es2020 --watch"`
    - Zachowaj istniejący skrypt `"test"`
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 9.1, 9.2, 9.3, 9.4_

  - [x] 1.2 Uruchom `npm install` i zweryfikuj że `npm run build` produkuje `js/das-bundle.js` i `js/das-bundle.js.map`
    - Uruchom `npm install` w katalogu `direction-advisory-simulator/`
    - Uruchom `npm run build` i sprawdź że pliki wyjściowe istnieją
    - Zweryfikuj że bundle jest w formacie IIFE z globalnym `DAS`
    - Zweryfikuj że source map jest generowany
    - _Requirements: 1.2, 1.5, 2.1, 2.2, 9.1_

- [x] 2. Checkpoint — Verify build pipeline
  - Ensure build produces valid output, ask the user if questions arise.

- [x] 3. Implementacja modułu bridge.js
  - [x] 3.1 Utwórz nowy plik `direction-advisory-simulator/js/bridge.js` z pełną implementacją warstwy komunikacyjnej
    - Zaimplementuj stan wewnętrzny: `_bridgeStatus` ('connected'|'disconnected'|'error'), `_bridgeHandler`, `_statusListeners`
    - Zaimplementuj `getBridgeStatus()` — zwraca aktualny status bridge
    - Zaimplementuj `onBridgeStatusChange(listener)` — rejestruje listener, zwraca unsubscribe function
    - Zaimplementuj `initBridge()` — rejestruje 3 globalne funkcje na `window`:
      - `window.__DAS_MCP_CALL__(source, toolName, data)` — waliduje source (musi być jednym z MCP_SOURCES), waliduje data (nie null/undefined), zapisuje dane przez `setData()`, zwraca `true`/`false`
      - `window.__DAS_MCP_REQUEST__(source, toolName, args)` — jeśli handler zarejestrowany: forwarduje żądanie z timeoutem 30s; jeśli nie: reject z 'Bridge not connected'
      - `window.__DAS_BRIDGE_REGISTER__(handler)` — rejestruje handler, ustawia status 'connected', zwraca unregister function
    - Importuj `MCP_SOURCES`, `setData` z `./mcp-client.js`
    - Eksportuj: `getBridgeStatus`, `onBridgeStatusChange`, `initBridge`
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 5.1, 5.2, 5.3, 5.4, 5.5, 6.1, 6.2, 6.3_

  - [ ]* 3.2 Napisz property test: Bridge callback stores and persists valid data (Property 3)
    - **Property 3: Bridge callback stores and persists valid data**
    - Dla dowolnego valid source, non-null toolName i non-null data, `__DAS_MCP_CALL__` zapisuje dane w Data_Store i localStorage
    - Użyj `fast-check` z `fc.constantFrom('ssp','stem','foresight','vinyaas','quicksight','skeds')` dla source
    - Plik: `tests/bridge.test.js`
    - **Validates: Requirements 4.2, 4.6**

  - [ ]* 3.3 Napisz property test: Bridge callback rejects invalid sources (Property 4)
    - **Property 4: Bridge callback rejects invalid sources**
    - Dla dowolnego stringa NIE będącego valid MCP source, `__DAS_MCP_CALL__` zwraca `false` i nie modyfikuje Data_Store
    - Użyj `fc.string()` z filtrem wykluczającym valid sources
    - Plik: `tests/bridge.test.js`
    - **Validates: Requirements 4.3, 4.4**

  - [ ]* 3.4 Napisz property test: Bridge request forwarding round-trip (Property 5)
    - **Property 5: Bridge request forwarding round-trip**
    - Dla dowolnego valid source, toolName i args, gdy handler jest zarejestrowany i zwraca transformowaną odpowiedź, `__DAS_MCP_REQUEST__` resolve'uje z dokładnie tą wartością
    - Plik: `tests/bridge.test.js`
    - **Validates: Requirements 5.2**

  - [ ]* 3.5 Napisz property test: Bridge error logging on failure (Property 6)
    - **Property 6: Bridge error logging on failure**
    - Dla dowolnego failed request (handler rzuca wyjątek), error log zawiera wpis z poprawnym source, non-empty message i valid ISO timestamp
    - Plik: `tests/bridge.test.js`
    - **Validates: Requirements 5.5**

  - [ ]* 3.6 Napisz property test: Bridge status invariant (Property 7)
    - **Property 7: Bridge status invariant**
    - Dla dowolnej sekwencji operacji bridge (register, unregister, success, failure), status jest zawsze jednym z: 'connected', 'disconnected', 'error'
    - Użyj `fc.commands()` do generowania sekwencji operacji
    - Plik: `tests/bridge.test.js`
    - **Validates: Requirements 6.1**

  - [ ]* 3.7 Napisz unit testy dla bridge.js
    - Test: `initBridge()` rejestruje 3 globalne funkcje na window
    - Test: status transitions: disconnected → connected → disconnected po register/unregister
    - Test: `__DAS_MCP_REQUEST__` timeout po 30s (z fake timers)
    - Test: `__DAS_MCP_CALL__` z null/undefined data zwraca false
    - Test: `__DAS_MCP_REQUEST__` bez handlera reject z 'Bridge not connected'
    - Plik: `tests/bridge.test.js`
    - _Requirements: 4.1, 4.5, 5.3, 5.4, 6.1, 6.2, 6.3_

- [x] 4. Checkpoint — Verify bridge module
  - Ensure all tests pass, ask the user if questions arise.

- [x] 5. Modyfikacja mcp-client.js — dodanie fetchAllViaBridge
  - [x] 5.1 Dodaj funkcję `fetchAllViaBridge()` do `direction-advisory-simulator/js/mcp-client.js`
    - Zaimplementuj `fetchAllViaBridge()` — iteruje po wszystkich 6 MCP_SOURCES, dla każdego wywołuje `window.__DAS_MCP_REQUEST__`
    - Zwraca `{ results: Record<string, any>, errors: Record<string, string> }` — wyniki i błędy per source
    - Dla każdego udanego żądania: zapisz dane przez `setData()`
    - Dla każdego nieudanego: zapisz error w `_errors[]`
    - Eksportuj `fetchAllViaBridge` z modułu
    - Dodaj mapowanie `SOURCE_DEFAULT_TOOLS` (source → domyślny toolName) zgodnie z designem
    - _Requirements: 5.1, 5.2, 8.1, 8.3_

  - [ ]* 5.2 Napisz unit testy dla fetchAllViaBridge
    - Test: 6 żądań do 6 źródeł, wszystkie sukces → results zawiera 6 wpisów
    - Test: 3/6 fail, 3/6 sukces → results ma 3, errors ma 3
    - Test: brak bridge handlera → wszystkie 6 w errors
    - Plik: `tests/mcp-client-manual.test.js`
    - _Requirements: 8.1, 8.3_

- [x] 6. Modyfikacja app-entry.js — integracja bridge
  - [x] 6.1 Dodaj import i inicjalizację bridge w `direction-advisory-simulator/js/app-entry.js`
    - Dodaj import: `import { initBridge, getBridgeStatus, onBridgeStatusChange } from './bridge.js'`
    - Dodaj import: `import { fetchAllViaBridge } from './mcp-client.js'` (do istniejącego bloku importów mcp-client)
    - W funkcji `init()`: wywołaj `initBridge()` przed `wireEvents()`
    - W funkcji `init()`: podepnij `onBridgeStatusChange()` do aktualizacji UI panelu Data Sources
    - Zmodyfikuj handler `btn-refresh`: jeśli `getBridgeStatus() === 'connected'`, użyj `fetchAllViaBridge()` zamiast tylko `refreshAllData()`
    - Dodaj re-eksporty: `initBridge`, `getBridgeStatus`, `onBridgeStatusChange`, `fetchAllViaBridge`
    - _Requirements: 2.2, 2.4, 6.4, 6.5, 8.1, 8.2, 8.4, 8.5_

  - [ ]* 6.2 Napisz testy integracyjne dla refresh button z bridge
    - Test: btn-refresh disabled podczas fetch, re-enabled po zakończeniu
    - Test: bridge connected → fetchAllViaBridge wywołane
    - Test: bridge disconnected → fallback na refreshAllData + cached data
    - Test: partial failure → 3/6 sukces, UI aktualizowane dla udanych źródeł
    - Plik: `tests/app-integration.test.js`
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [x] 7. Checkpoint — Verify integration
  - Ensure all tests pass, ask the user if questions arise.

- [x] 8. Weryfikacja index.html i przebudowa bundle
  - [x] 8.1 Zweryfikuj `direction-advisory-simulator/index.html` i przebuduj bundle
    - Sprawdź że `index.html` ma dokładnie jeden `<script src="js/das-bundle.js" defer></script>` tag
    - Sprawdź że nie ma żadnych `<script type="module">` tagów
    - Uruchom `npm run build` aby wygenerować nowy bundle zawierający bridge.js i fetchAllViaBridge
    - Zweryfikuj że bundle zawiera identyfikatory z bridge.js (`__DAS_MCP_CALL__`, `__DAS_BRIDGE_REGISTER__`)
    - _Requirements: 3.1, 3.2, 2.1, 2.3, 2.5_

- [ ] 9. Property testy — manual data i bundle
  - [ ]* 9.1 Napisz property test: Manual data round-trip for valid JSON (Property 8)
    - **Property 8: Manual data round-trip for valid JSON**
    - Dla dowolnego valid JSON object/array i valid source, `setManualData(source, JSON.stringify(data))` → getter zwraca deeply equal data
    - Plik: `tests/mcp-client-manual.test.js`
    - **Validates: Requirements 7.2**

  - [ ]* 9.2 Napisz property test: Manual data rejection for invalid JSON (Property 9)
    - **Property 9: Manual data rejection for invalid JSON**
    - Dla dowolnego stringa NIE będącego valid JSON, `setManualData(source, invalidString)` rzuca Error z "JSON" lub "parse" w message
    - Plik: `tests/mcp-client-manual.test.js`
    - **Validates: Requirements 7.3**

  - [ ]* 9.3 Napisz property test: Bundle exports completeness (Property 1)
    - **Property 1: Bundle exports completeness**
    - Dla każdego named export z app-entry.js, obiekt `DAS` zawiera property o tej samej nazwie
    - Wymaga uruchomienia bundle w środowisku DOM (happy-dom)
    - Plik: `tests/bundle-exports.test.js`
    - **Validates: Requirements 2.2, 10.1**

  - [ ]* 9.4 Napisz property test: Round-trip ES module ≡ bundle output (Property 2)
    - **Property 2: Round-trip — ES module ≡ bundle output**
    - Dla dowolnych valid argumentów, wywołanie pure function przez ES module import daje identyczny wynik jak przez DAS global
    - Testuj na pure functions: `validateParam`, `getSlotColor`, `generateFilename`
    - Plik: `tests/bundle-roundtrip.test.js`
    - **Validates: Requirements 10.2**

- [x] 10. Smoke testy i weryfikacja końcowa
  - [ ]* 10.1 Napisz smoke testy weryfikujące build output
    - Test: `package.json` zawiera skrypty `build` i `dev`, esbuild w devDependencies
    - Test: `index.html` ma jeden `<script>` tag, brak `type="module"`, atrybut `defer`
    - Test: bundle nie zawiera zewnętrznych URL (CDN), zawiera identyfikatory z każdego modułu
    - Test: `npm run build` produkuje `das-bundle.js` i `das-bundle.js.map`
    - Plik: `tests/build.test.js`
    - _Requirements: 1.1, 1.2, 1.5, 2.5, 3.1, 3.2, 9.1, 9.4_

  - [x] 10.2 Uruchom pełny zestaw testów i napraw ewentualne błędy
    - Uruchom `npm run test` w katalogu `direction-advisory-simulator/`
    - Zweryfikuj że wszystkie istniejące testy nadal przechodzą (regresja)
    - Napraw ewentualne błędy
    - _Requirements: 10.1, 10.2, 10.3_

- [x] 11. Final checkpoint — Ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie odwołuje się do konkretnych wymagań z requirements.md
- Checkpointy zapewniają inkrementalną walidację
- Property testy weryfikują uniwersalne właściwości poprawności (9 properties z designu)
- Unit testy weryfikują konkretne przykłady i edge cases
- Pliki źródłowe pozostają modułami ES — bundle jest artefaktem produkcyjnym
- Testy (vitest) importują bezpośrednio z modułów ES, nie z bundle
