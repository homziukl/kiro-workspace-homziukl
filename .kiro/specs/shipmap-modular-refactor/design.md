# Design Document — Ship Map Builder: Modular Refactor

## Przegląd

Refaktoryzacja monolitycznego skryptu Tampermonkey "Ship Map Builder" (5797 linii, wersja 3.4.1) do modularnej struktury wieloplikowej. Kluczowy element: build script Node.js (`build.js`) konkatenujący moduły z powrotem w jeden plik `shipmap.user.js` gotowy do instalacji w Tampermonkey.

Zasada nadrzędna: **zero zmian w logice** — wynikowy plik musi działać identycznie jak oryginał. Jedyne dozwolone różnice to wersja (3.5.0), nazwa pliku, URL-e update/download i formatowanie (białe znaki między sekcjami).

Wzorzec organizacji katalogów pochodzi z projektu WatchSorter 2.0 (`api/`, `utils/`, `views/`).

## Architektura

### Diagram struktury katalogów

```mermaid
graph TD
    ROOT["Ship Map Builder/"]
    ROOT --> HEADER["header.js"]
    ROOT --> UTILS["utils/"]
    ROOT --> STATE["state.js"]
    ROOT --> API["api/"]
    ROOT --> VIEWS["views/"]
    ROOT --> GITSYNC["git-sync.js"]
    ROOT --> APP["app.js"]
    ROOT --> BUILD["build.js"]
    ROOT --> OUTPUT["shipmap.user.js ← output"]

    UTILS --> CONST["constants.js"]
    UTILS --> HELP["helpers.js"]
    UTILS --> LIFE["lifecycle.js"]
    UTILS --> MATCH["match-index.js"]
    UTILS --> SITE["site-settings.js"]

    API --> SSP["ssp.js"]
    API --> YMS["yms.js"]
    API --> VISTA["vista.js"]
    API --> STEM["stem.js"]
    API --> FMC["fmc.js"]
    API --> DOCK["dockmaster.js"]
    API --> RELAT_F["relat.js"]

    VIEWS --> MM["map-manager.js"]

    style OUTPUT fill:#ff9900,color:#000
    style BUILD fill:#4CAF50,color:#fff
```


### Diagram procesu budowania

```mermaid
flowchart LR
    subgraph SOURCE["Moduły źródłowe"]
        H["header.js"]
        M1["utils/constants.js"]
        M2["utils/helpers.js"]
        M3["...pozostałe moduły..."]
        MN["app.js"]
    end

    BUILD["build.js\nnode build.js"]

    subgraph OUTPUT["shipmap.user.js"]
        OH["// ==UserScript== header"]
        IIFE_OPEN["(function () { 'use strict';"]
        SEP1["// === CONSTANTS ==="]
        CODE1["...kod constants..."]
        SEP2["// === HELPERS ==="]
        CODE2["...kod helpers..."]
        DOTS["..."]
        IIFE_CLOSE["})();"]
    end

    H --> BUILD
    M1 --> BUILD
    M2 --> BUILD
    M3 --> BUILD
    MN --> BUILD
    BUILD --> OUTPUT
```


### Kolejność konkatenacji (Concatenation Order)

Kolejność jest krytyczna — moduły zależą od siebie w sposób liniowy (brak cyklicznych zależności). Build script definiuje tę kolejność w tablicy na początku pliku:

| # | Moduł | Zależności | Linie w monolicie |
|---|-------|-----------|-------------------|
| 1 | `header.js` | brak (poza IIFE) | 1–24 |
| 2 | `utils/constants.js` | brak | 95–279 (polyfill, CONFIG, types, MODE) |
| 3 | `utils/helpers.js` | CONFIG | 106–128, 205–241, 266–279, 310–434 |
| 4 | `utils/lifecycle.js` | brak | 129–150 |
| 5 | `utils/match-index.js` | brak | 280–309 |
| 6 | `utils/site-settings.js` | CONFIG | 178–204 |
| 7 | `state.js` | MODE, CONFIG | 436–602 |
| 8 | `api/ssp.js` | CONFIG, State | 603–665 |
| 9 | `api/yms.js` | CONFIG, State | 666–895 |
| 10 | `api/vista.js` | CONFIG, State | 896–964 |
| 11 | `api/stem.js` | CONFIG, State | 965–1119 |
| 12 | `api/fmc.js` | CONFIG, State | 1120–1509 |
| 13 | `api/dockmaster.js` | CONFIG, State | 1509–1729 |
| 14 | `api/relat.js` | CONFIG, State | 1729–1824 |
| 15 | `views/map-manager.js` | State, all APIs, all utils | 1825–5550 |
| 16 | `git-sync.js` | MapManager, State | 5550–5770 |
| 17 | `app.js` | FMC Shell, YMS Token, bootMain | 28–80, 81–94, 5771–5797 |


## Komponenty i interfejsy

### 1. `header.js` — Tampermonkey Header

Kompletny blok `// ==UserScript==` z metadanymi. Umieszczany PRZED IIFE w pliku wyjściowym.

Zmiany względem 3.4.1:
- `@version 3.5.0`
- `@updateURL` → wskazuje na `shipmap.user.js`
- `@downloadURL` → wskazuje na `shipmap.user.js`

Wszystkie `@match`, `@grant`, `@connect` pozostają identyczne.

### 2. `utils/constants.js` — Stałe i typy

Zawiera:
- Polyfill `roundRect` (linie 95–105)
- `CONFIG` object (linie 151–177)
- `DEFAULT_TYPES`, `ELEMENT_TYPES` (linie 242–265)
- `MODE` enum (linie 266–279)

### 3. `utils/helpers.js` — Funkcje narzędziowe

Zawiera wszystkie utility functions:
- `debounce`, `silentCatch`, `parseRoute` (linie 106–128)
- Equipment helpers: `isSwapBody`, `detectEquipmentType` (linie 205–227)
- BG Image management (linie 228–241)
- `snap`, `matchElement` (linie 266–279)
- Shared utilities: `formatDuration`, `dwellTime`, route helpers, CPT, YMS helpers, Vista helpers (linie 310–411)
- Auto max containers (linie 412–434)

### 4. `utils/lifecycle.js` — Timer management

Obiekt `Lifecycle` z metodami `register`, `unregister`, `stopAll`. Centralny rejestr timerów z cleanup na `beforeunload`.

### 5. `utils/match-index.js` — MatchIndex

Klasa/obiekt `MatchIndex` zapewniający O(1) lookup elementów mapy po nazwie/ID.

### 6. `utils/site-settings.js` — Ustawienia site

`SiteSettings` (czasy zmian, ustawienia wyświetlania) + shift helpers (funkcje czasu/zmiany).

### 7. `state.js` — Stan aplikacji

Obiekt `State` (~166 linii) — centralny stan aplikacji z polami: mode, editMode, elements, selectedIds, scale, offset, SSP/YMS/Vista/STEM data, focus routes, undo stack.

### 8. `api/*.js` — Moduły API (7 plików)

Każdy plik zawiera logikę komunikacji z jednym zewnętrznym API:
- `ssp.js` — SSP API (~60 linii)
- `yms.js` — YMS API (~230 linii)
- `vista.js` — VISTA API (~65 linii)
- `stem.js` — STEM API (~155 linii)
- `fmc.js` — FMC API (~390 linii)
- `dockmaster.js` — Dockmaster (~220 linii)
- `relat.js` — RELAT (~95 linii)

Każdy plik zaczyna się komentarzem identyfikującym: `// === [NAZWA] API ===`

### 9. `views/map-manager.js` — MapManager

Największy moduł (~3725 linii): rendering canvas, zarządzanie elementami, panele UI, nakładki danych, modalne okna, GitHub maps.

### 10. `git-sync.js` — GitSync

Auto-push zmian mapy do GitHub (~220 linii). Zależy od MapManager i State.

### 11. `app.js` — Bootstrap

Zawiera trzy logicznie odrębne sekcje:
1. FMC Shell (linie 28–80) — przechwytywanie site code na stronach FMC
2. YMS Token Capture (linie 81–94) — ekstrakcja JWT z YMS
3. `bootMain()` (linie 5771–5797) — inicjalizacja aplikacji + DOMContentLoaded listener

### 12. `build.js` — Build Script

Skrypt Node.js (pure `fs` module, zero npm dependencies):

```javascript
// Concatenation order — change this array to modify build order
const MODULES = [
  { name: 'CONSTANTS',     path: 'utils/constants.js' },
  { name: 'HELPERS',       path: 'utils/helpers.js' },
  { name: 'LIFECYCLE',     path: 'utils/lifecycle.js' },
  { name: 'MATCH INDEX',   path: 'utils/match-index.js' },
  { name: 'SITE SETTINGS', path: 'utils/site-settings.js' },
  { name: 'STATE',         path: 'state.js' },
  { name: 'SSP API',       path: 'api/ssp.js' },
  { name: 'YMS API',       path: 'api/yms.js' },
  { name: 'VISTA API',     path: 'api/vista.js' },
  { name: 'STEM API',      path: 'api/stem.js' },
  { name: 'FMC API',       path: 'api/fmc.js' },
  { name: 'DOCKMASTER',    path: 'api/dockmaster.js' },
  { name: 'RELAT',         path: 'api/relat.js' },
  { name: 'MAP MANAGER',   path: 'views/map-manager.js' },
  { name: 'GIT SYNC',      path: 'git-sync.js' },
  { name: 'APP',           path: 'app.js' },
];
```

Algorytm budowania:
1. Wczytaj `header.js` → zapisz jako początek output
2. Dodaj `(function () {\n'use strict';\n\n`
3. Dla każdego modułu z `MODULES`:
   - Sprawdź czy plik istnieje (jeśli nie → `process.exit(1)` z komunikatem)
   - Wczytaj zawartość
   - Dodaj komentarz separujący (3 linie)
   - Dodaj zawartość modułu + `\n\n`
4. Dodaj `})();\n`
5. Zapisz jako `shipmap.user.js`
6. Wypisz podsumowanie: liczba plików, rozmiar, ścieżka


## Modele danych

Brak nowych modeli danych. Refaktoryzacja nie zmienia żadnych struktur danych — wszystkie obiekty (`State`, `CONFIG`, `ELEMENT_TYPES`, `MODE`, etc.) pozostają identyczne.

Jedyny "model" specyficzny dla build scriptu to tablica `MODULES`:

```typescript
// Pseudotyp — build.js jest czystym JS
interface ModuleEntry {
  name: string;   // display name for separator comment
  path: string;   // relative path to source file
}
```

Format komentarza separującego w output:

```
// ============================================================
// [NAME] — source: [path]
// ============================================================
```

## Correctness Properties

*Właściwość (property) to cecha lub zachowanie, które powinno być prawdziwe we wszystkich poprawnych wykonaniach systemu — formalny opis tego, co system powinien robić. Właściwości stanowią pomost między specyfikacją czytelną dla człowieka a gwarancjami poprawności weryfikowalnymi maszynowo.*

### Property 1: Round-trip — podział i złożenie zachowuje logikę kodu

*Dla dowolnego* zestawu plików modułów źródłowych, uruchomienie build scriptu powinno wyprodukować plik wyjściowy, którego logiczna zawartość (po usunięciu komentarzy separujących i różnic w białych znakach) jest identyczna z oryginalnym monolitem 3.4.1 — z wyjątkiem dozwolonych różnic: wersja (3.5.0), nazwa pliku w URL-ach, i URL-e @updateURL/@downloadURL.

**Validates: Requirements 8.1, 8.3, 8.4**

### Property 2: Kolejność konkatenacji — moduły w zdefiniowanej kolejności

*Dla dowolnego* poprawnego zestawu modułów źródłowych, plik wyjściowy powinien zawierać zawartość każdego modułu w dokładnie takiej kolejności, w jakiej jest zdefiniowana w tablicy `MODULES` w build scripcie. Tzn. dla dowolnych dwóch modułów A i B, jeśli A jest przed B w tablicy, to zawartość A pojawia się przed zawartością B w pliku wyjściowym.

**Validates: Requirements 7.2**

### Property 3: Struktura IIFE — header poza IIFE, moduły wewnątrz

*Dla dowolnego* poprawnego buildu, plik wyjściowy powinien mieć strukturę: (1) zawartość `header.js` na początku, (2) otwarcie IIFE `(function () { 'use strict';`, (3) zawartość wszystkich modułów, (4) zamknięcie IIFE `})();`. Header NIGDY nie powinien znajdować się wewnątrz IIFE.

**Validates: Requirements 6.4, 7.3**

### Property 4: Brakujący plik — build przerywa z komunikatem

*Dla dowolnego* pliku z tablicy `MODULES`, jeśli ten plik nie istnieje na dysku, build script powinien zakończyć się błędem (exit code ≠ 0) i wypisać komunikat zawierający ścieżkę brakującego pliku.

**Validates: Requirements 7.5**

### Property 5: Podsumowanie buildu — informacje o wyniku

*Dla dowolnego* pomyślnego buildu, stdout powinien zawierać: (a) liczbę połączonych plików, (b) rozmiar pliku wyjściowego, (c) ścieżkę pliku wyjściowego.

**Validates: Requirements 7.6**

### Property 6: Komentarze separujące — każdy moduł oznaczony w output

*Dla dowolnego* modułu z tablicy `MODULES`, plik wyjściowy powinien zawierać komentarz separujący bezpośrednio przed zawartością tego modułu, w formacie trzech linii: linia `// ====...`, linia `// [NAZWA] — source: [ścieżka]`, linia `// ====...`.

**Validates: Requirements 10.1, 10.2**

### Property 7: Komentarze identyfikujące w plikach API

*Dla dowolnego* pliku w folderze `api/`, pierwsza niepusta linia powinna być komentarzem identyfikującym sekcję w formacie `// === [NAZWA] API ===` lub podobnym wzorcu komentarza sekcji.

**Validates: Requirements 2.4**


## Obsługa błędów

### Build Script — scenariusze błędów

| Scenariusz | Zachowanie | Exit code |
|-----------|-----------|-----------|
| Brakujący plik modułu | Wypisz `ERROR: Missing file: [ścieżka]` → `process.exit(1)` | 1 |
| Brakujący `header.js` | Wypisz `ERROR: Missing header: header.js` → `process.exit(1)` | 1 |
| Błąd zapisu output | Wypisz `ERROR: Cannot write output: [message]` → `process.exit(1)` | 1 |
| Pusty plik modułu | Ostrzeżenie `WARN: Empty file: [ścieżka]` — kontynuuj build | 0 |
| Brak folderu wyjściowego | `fs.writeFileSync` tworzy plik w bieżącym katalogu | 0 |

### Walidacja przed buildem

Build script powinien:
1. Sprawdzić istnienie WSZYSTKICH plików z `MODULES` + `header.js` PRZED rozpoczęciem konkatenacji
2. Przy pierwszym brakującym pliku — wypisać błąd i przerwać (fail-fast)
3. Nie tworzyć częściowego pliku wyjściowego w przypadku błędu

## Strategia testowania

### Podejście dualne: testy jednostkowe + testy właściwości

Oba typy testów są komplementarne i wymagane:
- **Testy jednostkowe**: konkretne przykłady, edge cases, warunki błędów
- **Testy właściwości (property-based)**: uniwersalne właściwości weryfikowane na wielu losowych danych wejściowych

### Biblioteka PBT

Język: JavaScript/Node.js
Biblioteka property-based testing: **fast-check** (`npm install --save-dev fast-check`)

### Testy jednostkowe (przykłady i edge cases)

1. **Struktura katalogów** — sprawdzenie istnienia folderów `api/`, `utils/`, `views/` i plików korzeniowych (Req 1.1, 1.2)
2. **Pliki API** — sprawdzenie istnienia 7 plików w `api/` (Req 2.1)
3. **Pliki utils** — sprawdzenie istnienia 5 plików w `utils/` (Req 3.1)
4. **Zawartość header.js** — `@version 3.5.0`, URL-e wskazujące na `shipmap.user.js` (Req 6.2, 6.3)
5. **Zawartość constants.js** — definicja `CONFIG` (Req 3.2)
6. **Zawartość state.js** — definicja `State` (Req 5.1)
7. **Build z pustym modułem** — ostrzeżenie, ale build kontynuuje
8. **Nazwa pliku wyjściowego** — `shipmap.user.js` (Req 9.1)

### Testy właściwości (property-based)

Każdy test powinien wykonywać minimum 100 iteracji. Każda właściwość z sekcji Correctness Properties MUSI być zaimplementowana jako JEDEN test property-based.

| # | Właściwość | Tag |
|---|-----------|-----|
| 1 | Round-trip: split → join = equivalent | Feature: shipmap-modular-refactor, Property 1: Round-trip split-join preserves code logic |
| 2 | Kolejność konkatenacji | Feature: shipmap-modular-refactor, Property 2: Concatenation order preserved |
| 3 | Struktura IIFE | Feature: shipmap-modular-refactor, Property 3: IIFE structure correct |
| 4 | Brakujący plik → error | Feature: shipmap-modular-refactor, Property 4: Missing file causes build error |
| 5 | Podsumowanie buildu | Feature: shipmap-modular-refactor, Property 5: Build summary contains required info |
| 6 | Komentarze separujące | Feature: shipmap-modular-refactor, Property 6: Section separators present for all modules |
| 7 | Komentarze identyfikujące API | Feature: shipmap-modular-refactor, Property 7: API files start with identifying comment |

### Strategia generatorów (fast-check)

- **Generatory modułów**: losowe stringi kodu JS (bez `// ==UserScript==`) jako zawartość modułów
- **Generator tablicy MODULES**: losowe permutacje nazw i ścieżek
- **Generator brakujących plików**: losowe usunięcie 1+ plików z zestawu
- **Generator nazw sekcji**: losowe stringi alfanumeryczne jako nazwy sekcji

### Konfiguracja testów

```javascript
// Each property test must reference its design document property
// Tag format: Feature: shipmap-modular-refactor, Property N: description
// Minimum 100 iterations per property test
fc.assert(fc.property(
  generator,
  (input) => { /* property check */ }
), { numRuns: 100 });
```
