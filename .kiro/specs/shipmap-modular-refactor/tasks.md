# Implementation Plan: Ship Map Builder — Modular Refactor

## Overview

Rozbicie monolitu `Ship Map Builder-3.4.1.user.js` (5797 linii) na modularną strukturę wieloplikową w folderze `Ship Map Builder/` z build scriptem Node.js. Kolejność tasków zapewnia inkrementalny postęp — każdy krok buduje na poprzednim. Język: JavaScript (Tampermonkey userscript).

## Tasks

- [x] 1. Utworzenie struktury katalogów i pliku header.js
  - [x] 1.1 Utworzenie folderu `Ship Map Builder/` z podfolderami `api/`, `utils/`, `views/`
    - Utworzyć katalog `Ship Map Builder/` jako Source_Directory
    - Utworzyć puste podfoldery: `api/`, `utils/`, `views/`
    - _Requirements: 1.1, 1.2, 1.4_

  - [x] 1.2 Utworzenie `header.js` — nagłówek Tampermonkey
    - Skopiować linie 1-24 z `Ship Map Builder-3.4.1.user.js` (blok `// ==UserScript==`)
    - Zmienić `@version` na `3.5.0`
    - Zaktualizować `@updateURL` i `@downloadURL` — zmienić starą nazwę pliku na `shipmap.user.js`
    - Zachować wszystkie dyrektywy `@match`, `@grant`, `@connect` bez zmian
    - _Requirements: 6.1, 6.2, 6.3, 9.1, 9.2, 9.3_

- [x] 2. Ekstrakcja modułów utils
  - [x] 2.1 Utworzenie `utils/constants.js`
    - Wyciąć z monolitu: linie 95-105 (polyfill roundRect), 151-177 (CONFIG), 242-265 (ELEMENT_TYPES), 266-270 (MODE)
    - Dodać komentarz nagłówkowy: `// === CONSTANTS ===`
    - _Requirements: 3.1, 3.2, 3.4_

  - [x] 2.2 Utworzenie `utils/helpers.js`
    - Wyciąć z monolitu: linie 106-128 (debounce, silentCatch, parseRoute), 205-227 (equipment helpers), 228-241 (BgImage), 266-279 (snap, matchElement), 310-434 (shared utilities, route helpers, CPT, YMS helpers, Vista helpers, auto max containers)
    - Dodać komentarz nagłówkowy: `// === HELPERS ===`
    - _Requirements: 3.1, 3.3, 3.4_

  - [x] 2.3 Utworzenie `utils/lifecycle.js`
    - Wyciąć z monolitu: linie 129-150 (Lifecycle — timer management)
    - Dodać komentarz nagłówkowy: `// === LIFECYCLE ===`
    - _Requirements: 3.1, 3.4_

  - [x] 2.4 Utworzenie `utils/match-index.js`
    - Wyciąć z monolitu: linie 280-309 (MatchIndex — O(1) lookup)
    - Dodać komentarz nagłówkowy: `// === MATCH INDEX ===`
    - _Requirements: 3.1, 3.4_

  - [x] 2.5 Utworzenie `utils/site-settings.js`
    - Wyciąć z monolitu: linie 178-204 (SiteSettings, shift helpers)
    - Dodać komentarz nagłówkowy: `// === SITE SETTINGS ===`
    - _Requirements: 3.1, 3.4_

- [x] 3. Ekstrakcja modułu state.js
  - Wyciąć z monolitu: linie 436-602 (obiekt STATE, ~166 linii)
  - Utworzyć plik `state.js` w katalogu korzeniowym `Ship Map Builder/`
  - Dodać komentarz nagłówkowy: `// === STATE ===`
  - _Requirements: 5.1_

- [x] 4. Ekstrakcja modułów API
  - [x] 4.1 Utworzenie `api/ssp.js`
    - Wyciąć z monolitu: linie 603-665 (SSP API)
    - Dodać komentarz nagłówkowy: `// === SSP API ===`
    - _Requirements: 2.1, 2.3, 2.4_

  - [x] 4.2 Utworzenie `api/yms.js`
    - Wyciąć z monolitu: linie 666-895 (YMS API)
    - Dodać komentarz nagłówkowy: `// === YMS API ===`
    - _Requirements: 2.1, 2.2, 2.3, 2.4_

  - [x] 4.3 Utworzenie `api/vista.js`
    - Wyciąć z monolitu: linie 896-964 (VISTA API)
    - Dodać komentarz nagłówkowy: `// === VISTA API ===`
    - _Requirements: 2.1, 2.3, 2.4_

  - [x] 4.4 Utworzenie `api/stem.js`
    - Wyciąć z monolitu: linie 965-1119 (STEM API)
    - Dodać komentarz nagłówkowy: `// === STEM API ===`
    - _Requirements: 2.1, 2.3, 2.4_

  - [x] 4.5 Utworzenie `api/fmc.js`
    - Wyciąć z monolitu: linie 1120-1509 (FMC API)
    - Dodać komentarz nagłówkowy: `// === FMC API ===`
    - _Requirements: 2.1, 2.3, 2.4_

  - [x] 4.6 Utworzenie `api/dockmaster.js`
    - Wyciąć z monolitu: linie 1509-1729 (Dockmaster API)
    - Dodać komentarz nagłówkowy: `// === DOCKMASTER API ===`
    - _Requirements: 2.1, 2.3, 2.4_

  - [x] 4.7 Utworzenie `api/relat.js`
    - Wyciąć z monolitu: linie 1729-1824 (RELAT API)
    - Dodać komentarz nagłówkowy: `// === RELAT API ===`
    - _Requirements: 2.1, 2.3, 2.4_

- [x] 5. Checkpoint — weryfikacja ekstrakcji API i utils
  - Ensure all tests pass, ask the user if questions arise.
  - Sprawdzić czy każdy plik modułu zawiera wyłącznie kod z przypisanych zakresów linii
  - Sprawdzić czy żaden fragment kodu nie został pominięty ani zduplikowany

- [x] 6. Ekstrakcja views/map-manager.js
  - Wyciąć z monolitu: linie 1825-5550 (MapManager, ~3725 linii)
  - Utworzyć plik `views/map-manager.js`
  - Dodać komentarz nagłówkowy: `// === MAP MANAGER ===`
  - Zawartość: logika GitHub maps, rendering canvas, zarządzanie elementami, panele UI, nakładki danych, modalne okna
  - _Requirements: 4.1, 4.2, 4.3_

- [x] 7. Ekstrakcja git-sync.js
  - Wyciąć z monolitu: linie 5550-5770 (GitSync, ~220 linii)
  - Utworzyć plik `git-sync.js` w katalogu korzeniowym `Ship Map Builder/`
  - Dodać komentarz nagłówkowy: `// === GIT SYNC ===`
  - _Requirements: 5.2_

- [x] 8. Utworzenie app.js — bootstrap i orkiestracja
  - Wyciąć z monolitu: linie 28-94 (FMC Shell + YMS Token Capture) oraz linie 5771-5797 (bootMain)
  - Utworzyć plik `app.js` w katalogu korzeniowym `Ship Map Builder/`
  - Dodać komentarz nagłówkowy: `// === APP ===`
  - Plik zawiera: FMC Shell, YMS Token Capture, funkcję bootMain — punkt wejścia aplikacji
  - _Requirements: 5.3, 5.4_

- [x] 9. Utworzenie build.js — skrypt konkatenacji
  - [x] 9.1 Implementacja build.js z tablicą Concatenation_Order
    - Utworzyć plik `build.js` w katalogu korzeniowym `Ship Map Builder/`
    - Zdefiniować tablicę `MODULES` na początku pliku z kolejnością konkatenacji:
      1. `header.js` (poza IIFE)
      2. `utils/constants.js`
      3. `utils/helpers.js`
      4. `utils/lifecycle.js`
      5. `utils/match-index.js`
      6. `utils/site-settings.js`
      7. `state.js`
      8. `api/ssp.js`
      9. `api/yms.js`
      10. `api/vista.js`
      11. `api/stem.js`
      12. `api/fmc.js`
      13. `api/dockmaster.js`
      14. `api/relat.js`
      15. `views/map-manager.js`
      16. `git-sync.js`
      17. `app.js`
    - _Requirements: 7.1, 7.4_

  - [x] 9.2 Implementacja logiki IIFE i komentarzy separujących
    - `header.js` wstawiany jako pierwszy element — poza IIFE
    - Pozostałe moduły opakowywane w IIFE: `(function () { 'use strict'; ... })();`
    - Przed każdą sekcją wstawiać komentarz separujący w formacie:
      ```
      // ============================================================
      // [NAZWA SEKCJI] — source: [ścieżka/do/pliku.js]
      // ============================================================
      ```
    - _Requirements: 7.3, 10.1, 10.2_

  - [x] 9.3 Implementacja walidacji i raportowania
    - Przed konkatenacją sprawdzić czy każdy plik z tablicy MODULES istnieje
    - Jeśli brakuje pliku — przerwać build z komunikatem wskazującym brakujący plik
    - Po sukcesie wypisać: liczbę połączonych plików, rozmiar `shipmap.user.js`, ścieżkę wyjściową
    - Plik wyjściowy: `shipmap.user.js` (w tym samym katalogu co `build.js`)
    - _Requirements: 7.2, 7.5, 7.6, 9.1_

- [x] 10. Checkpoint — weryfikacja kompletności modułów
  - Ensure all tests pass, ask the user if questions arise.
  - Sprawdzić czy struktura `Ship Map Builder/` zawiera wszystkie wymagane pliki i foldery
  - Zweryfikować że każdy moduł zaczyna się komentarzem identyfikującym sekcję

- [x] 11. Build i weryfikacja pliku wyjściowego
  - [x] 11.1 Uruchomienie `node build.js` i weryfikacja outputu
    - Uruchomić build script: `cd "Ship Map Builder" && node build.js`
    - Sprawdzić czy `shipmap.user.js` został wygenerowany
    - Sprawdzić czy build wypisał statystyki (liczba plików, rozmiar, ścieżka)
    - _Requirements: 7.1, 7.2, 7.6_

  - [x] 11.2 Weryfikacja zawartości `shipmap.user.js`
    - Sprawdzić czy plik zaczyna się od bloku `// ==UserScript==` z wersją `3.5.0`
    - Sprawdzić czy `@updateURL` i `@downloadURL` wskazują na `shipmap.user.js`
    - Sprawdzić czy kod modułów jest opakowany w IIFE
    - Sprawdzić czy komentarze separujące są widoczne między sekcjami
    - Sprawdzić czy zachowane są wszystkie dyrektywy `@match`, `@grant`, `@connect`
    - _Requirements: 6.1, 6.2, 6.3, 7.3, 8.1, 8.2, 8.3, 8.4, 9.2, 9.3, 10.1, 10.2_

- [x] 12. Final checkpoint — weryfikacja końcowa
  - Ensure all tests pass, ask the user if questions arise.
  - Porównać logikę `shipmap.user.js` z oryginalnym monolitem — jedyne różnice to: wersja (3.5.0), nazwa pliku, URL-e update/download, formatowanie (białe znaki, komentarze separujące)
  - Potwierdzić że refaktoryzacja nie zmieniła żadnej logiki biznesowej

## Notes

- Każdy task referencuje konkretne wymagania z requirements.md
- Checkpointy zapewniają inkrementalną walidację
- Kolejność tasków odpowiada zależnościom między modułami (utils → state → api → views → git-sync → app → build)
- Kod źródłowy to JavaScript (Tampermonkey userscript) — brak systemu modułów ES/CommonJS, konkatenacja jest jedynym mechanizmem łączenia
