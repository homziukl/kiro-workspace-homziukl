# Requirements Document

## Introduction

Refaktoryzacja skryptu Tampermonkey "Ship Map Builder" (wersja 3.4.1, 5797 linii w jednym pliku) do modularnej struktury wieloplikowej z build scriptem. Cel: lepsza czytelność, łatwiejsze utrzymanie i rozwój kodu — bez zmiany funkcjonalności.

Obecny monolityczny plik `Ship Map Builder-3.4.1.user.js` zostanie rozbity na logiczne moduły w folderach `api/`, `utils/`, `views/` (wzorzec z projektu WatchSorter 2.0). Build script (Node.js) konkatenuje moduły z powrotem w jeden plik `shipmap.user.js` gotowy do instalacji w Tampermonkey.

Wersja wynikowa: **3.5.0**. Zmiana nazwy pliku wyjściowego z `Ship Map Builder-3.4.1.user.js` na `shipmap.user.js`.

## Glossary

- **Build_Script**: skrypt Node.js (`build.js`) konkatenujący moduły źródłowe w jeden plik `.user.js`
- **Module**: pojedynczy plik `.js` zawierający logicznie spójny fragment kodu źródłowego
- **Tampermonkey_Header**: blok metadanych `// ==UserScript==` wymagany przez Tampermonkey do instalacji skryptu
- **Source_Directory**: folder `Ship Map Builder/` zawierający moduły źródłowe i build script
- **Output_File**: plik `shipmap.user.js` — wynik konkatenacji, gotowy do użycia w Tampermonkey
- **MapManager**: największa sekcja kodu (~3725 linii) odpowiedzialna za rendering canvas, zarządzanie elementami mapy, panele UI, modalne okna i nakładki danych
- **GitSync**: moduł auto-push zmian mapy do GitHub
- **IIFE**: Immediately Invoked Function Expression — wzorzec `(function(){ ... })()` opakowujący cały skrypt
- **WatchSorter_Pattern**: konwencja organizacji kodu w folderach `api/`, `utils/`, `views/` stosowana w projekcie WatchSorter 2.0
- **Concatenation_Order**: kolejność łączenia modułów w build scripcie, zapewniająca poprawne zależności między sekcjami kodu

## Requirements

### Requirement 1: Struktura katalogów źródłowych

**User Story:** Jako developer chcę aby kod Ship Map Builder był zorganizowany w logiczne foldery i pliki, aby łatwo znajdować i edytować poszczególne sekcje.

#### Acceptance Criteria

1. THE Source_Directory SHALL zawierać foldery: `api/`, `utils/`, `views/` zgodnie z WatchSorter_Pattern
2. THE Source_Directory SHALL zawierać pliki korzeniowe: `header.js`, `state.js`, `git-sync.js`, `app.js`, `build.js`
3. WHEN developer otwiera Source_Directory, THE struktura plików SHALL odzwierciedlać logiczne sekcje obecnego monolitu (API, utilities, widoki, stan, synchronizacja)
4. THE Source_Directory SHALL używać nazwy `Ship Map Builder/` jako folderu głównego projektu

### Requirement 2: Moduły API

**User Story:** Jako developer chcę aby każde zewnętrzne API (SSP, YMS, Vista, STEM, FMC, Dockmaster, RELAT) było w osobnym pliku, aby zmiany w jednym API nie wymagały przeszukiwania całego monolitu.

#### Acceptance Criteria

1. THE folder `api/` SHALL zawierać osobne pliki dla każdego API: `ssp.js`, `yms.js`, `vista.js`, `stem.js`, `fmc.js`, `dockmaster.js`, `relat.js`
2. WHEN developer edytuje logikę pobierania danych z YMS, THE zmiana SHALL dotyczyć wyłącznie pliku `api/yms.js`
3. THE każdy plik w `api/` SHALL zawierać wyłącznie kod związany z komunikacją z danym zewnętrznym API
4. THE każdy plik w `api/` SHALL zaczynać się komentarzem identyfikującym sekcję (np. `// === YMS API ===`)

### Requirement 3: Moduły narzędziowe (utils)

**User Story:** Jako developer chcę aby stałe konfiguracyjne, helpery i narzędzia były w osobnych plikach, aby łatwo je znajdować i modyfikować.

#### Acceptance Criteria

1. THE folder `utils/` SHALL zawierać pliki: `constants.js` (CONFIG, ELEMENT_TYPES, MODE), `helpers.js` (debounce, parseRoute, formatDuration, dwell, equipment helpers), `lifecycle.js` (timer management), `match-index.js` (MatchIndex O(1) lookup), `site-settings.js` (SiteSettings, shift helpers)
2. WHEN developer szuka definicji stałej CONFIG, THE stała SHALL znajdować się w `utils/constants.js`
3. THE plik `utils/helpers.js` SHALL zawierać: polyfill roundRect, debounce, silentCatch, parseRoute, formatDuration, dwellTime, route helpers, CPT countdown, equipment helpers, auto max containers, BG image management, snap, matchElement
4. THE każdy plik w `utils/` SHALL zawierać wyłącznie kod narzędziowy bez logiki biznesowej renderingu lub API

### Requirement 4: Moduł widoku — MapManager

**User Story:** Jako developer chcę aby MapManager (~3725 linii) był wydzielony do folderu `views/`, aby oddzielić logikę renderingu od reszty kodu.

#### Acceptance Criteria

1. THE folder `views/` SHALL zawierać plik `map-manager.js` z kodem MapManager
2. THE plik `views/map-manager.js` SHALL zawierać: logikę GitHub maps, rendering canvas, zarządzanie elementami, panele UI, nakładki danych, modalne okna
3. WHEN developer pracuje nad renderingiem mapy, THE cały kod renderingu SHALL znajdować się w `views/map-manager.js`

### Requirement 5: Moduły korzeniowe (state, git-sync, app)

**User Story:** Jako developer chcę aby stan aplikacji, synchronizacja Git i bootstrap były w osobnych plikach korzeniowych, aby jasno rozdzielić odpowiedzialności.

#### Acceptance Criteria

1. THE plik `state.js` SHALL zawierać obiekt STATE (~166 linii) z głównym stanem aplikacji
2. THE plik `git-sync.js` SHALL zawierać logikę GitSync (~220 linii) — auto-push zmian mapy do GitHub
3. THE plik `app.js` SHALL zawierać: FMC Shell, YMS Token Capture oraz funkcję bootMain — logikę startową i orkiestrację
4. WHEN developer szuka punktu wejścia aplikacji, THE plik `app.js` SHALL być jednoznacznym miejscem startu

### Requirement 6: Tampermonkey Header jako osobny moduł

**User Story:** Jako developer chcę aby nagłówek Tampermonkey (`// ==UserScript==`) był w osobnym pliku, aby łatwo aktualizować metadane skryptu.

#### Acceptance Criteria

1. THE plik `header.js` SHALL zawierać kompletny blok `// ==UserScript==` z dyrektywami @match, @grant, @connect
2. THE plik `header.js` SHALL zawierać wersję `3.5.0`
3. THE plik `header.js` SHALL zawierać zaktualizowane URL-e @updateURL i @downloadURL wskazujące na `shipmap.user.js`
4. THE Build_Script SHALL umieszczać zawartość `header.js` jako pierwszy element w Output_File

### Requirement 7: Build Script — konkatenacja modułów

**User Story:** Jako developer chcę prosty build script w Node.js, który łączy moduły źródłowe w jeden plik `shipmap.user.js`, aby zachować kompatybilność z Tampermonkey.

#### Acceptance Criteria

1. THE Build_Script SHALL być plikiem `build.js` w Source_Directory, uruchamianym przez `node build.js`
2. WHEN Build_Script jest uruchomiony, THE Build_Script SHALL konkatenować moduły w zdefiniowanej Concatenation_Order i zapisywać wynik jako `shipmap.user.js`
3. THE Build_Script SHALL opakowywać kod modułów (bez header.js) w IIFE: `(function () { 'use strict'; ... })();`
4. THE Build_Script SHALL definiować Concatenation_Order w tablicy na początku pliku, aby developer mógł łatwo zmienić kolejność
5. IF plik źródłowy z Concatenation_Order nie istnieje, THEN THE Build_Script SHALL przerwać build z komunikatem wskazującym brakujący plik
6. WHEN build zakończy się sukcesem, THE Build_Script SHALL wypisać: liczbę połączonych plików, rozmiar Output_File i ścieżkę wyjściową

### Requirement 8: Zachowanie 100% funkcjonalności

**User Story:** Jako użytkownik Ship Map Builder chcę aby po refaktoryzacji skrypt działał identycznie jak wersja 3.4.1, aby nie stracić żadnej funkcji.

#### Acceptance Criteria

1. THE Output_File SHALL zawierać identyczną logikę co `Ship Map Builder-3.4.1.user.js` — bez dodawania, usuwania ani modyfikacji zachowania kodu
2. WHEN Output_File jest zainstalowany w Tampermonkey, THE skrypt SHALL działać na tych samych stronach (@match) co wersja 3.4.1
3. THE Output_File SHALL zachowywać wszystkie @grant i @connect dyrektywy z wersji 3.4.1
4. WHEN developer porównuje logikę Output_File z monolitem 3.4.1, THE jedyne różnice SHALL dotyczyć: wersji (3.5.0), nazwy pliku, URL-i update/download oraz formatowania (białe znaki między sekcjami)

### Requirement 9: Nazwa i wersja pliku wyjściowego

**User Story:** Jako developer chcę aby plik wyjściowy miał krótszą nazwę `shipmap.user.js` i wersję 3.5.0, aby uprościć zarządzanie plikiem.

#### Acceptance Criteria

1. THE Output_File SHALL mieć nazwę `shipmap.user.js`
2. THE Tampermonkey_Header w Output_File SHALL zawierać `@version 3.5.0`
3. THE Tampermonkey_Header w Output_File SHALL zawierać `@updateURL` i `@downloadURL` wskazujące na `shipmap.user.js` (zamiast starej nazwy z spacjami)

### Requirement 10: Komentarze separujące sekcje w Output_File

**User Story:** Jako developer chcę aby w pliku wyjściowym sekcje były oddzielone komentarzami, aby łatwo identyfikować pochodzenie kodu przy debugowaniu.

#### Acceptance Criteria

1. WHEN Build_Script łączy moduły, THE Build_Script SHALL wstawiać komentarz separujący przed każdą sekcją w formacie: `// ============================================================` + `// [NAZWA SEKCJI] — source: [ścieżka/do/pliku.js]` + `// ============================================================`
2. THE komentarze separujące SHALL być widoczne w Output_File, aby developer mógł szybko zlokalizować sekcję w skonkatenowanym pliku
