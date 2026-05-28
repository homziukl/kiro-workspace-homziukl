# Dokument Projektowy — PerfectMile DEA Analyzer

## Przegląd

PerfectMile DEA Analyzer to system do automatyzacji analizy komentarzy DEA Misses z platformy PerfectMile dla regionu EU11. System składa się z trzech głównych komponentów:

1. **MCP Bridge do PerfectMile** — serwer MCP w Pythonie pobierający dane DEA Misses (komentarze, subbuckety, wartości) z PerfectMile za pomocą cookies SSO z Firefox. Wzorowany na istniejącym `mcp_bridge_skynet.py`.
2. **Moduł analizy komentarzy** — parser komentarzy DEA z normalizacją do strukturalnej formy, sumaryzacja (pojedyncza/grupowa/WoW), oraz uczenie się wzorców z persystencją w JSON.
3. **Generator wizualizacji i raportów** — wykresy HTML (bar chart, grouped bar, line chart) oraz tabela WoW z kolorowym kodowaniem trendów do raportu WBR.

System integruje się z istniejącym projektem `dea-report/` (Node.js/Vitest/fast-check) dla logiki raportowej oraz z ekosystemem MCP bridges (`mcp-bridges/`) dla warstwy pobierania danych.

## Architektura

### Diagram komponentów

```mermaid
graph TB
    subgraph "MCP Bridge (Python)"
        PM[PerfectMile API<br/>perfectmile.amazon.com]
        BR[mcp_bridge_perfectmile.py]
        CK[Cookie Manager<br/>browser-cookie3 / env var]
        BR -->|HTTP + SSO cookies| PM
        CK --> BR
    end

    subgraph "Moduł Analizy (Node.js — dea-report/)"
        PA[comment-parser.js<br/>Parser komentarzy]
        PP[comment-printer.js<br/>Pretty printer]
        SU[comment-summarizer.js<br/>Sumaryzacja]
        PL[pattern-store.js<br/>Baza wzorców JSON]
        PA <--> PP
        SU --> PA
        SU --> PL
    end

    subgraph "Generator Wizualizacji (Node.js — dea-report/)"
        CH[chart-generator.js<br/>Wykresy HTML]
        WW[wow-report.js<br/>Tabela WoW + narracja]
    end

    subgraph "Persystencja"
        PF[(patterns.json<br/>Baza wzorców)]
        HF[(charts/*.html<br/>Pliki wykresów)]
    end

    BR -->|MCP tool call| PA
    PA --> SU
    SU --> WW
    PA --> CH
    PL --> PF
    CH --> HF
    WW --> HF
```

### Przepływ danych

```mermaid
sequenceDiagram
    participant U as Użytkownik (Kiro)
    participant B as MCP Bridge
    participant P as PerfectMile
    participant PA as Parser
    participant SU as Summarizer
    participant PS as Pattern Store
    participant CH as Chart Generator
    participant WR as WoW Report

    U->>B: perfectmile_dea_comments(sites, date_range)
    B->>P: HTTP GET z cookies SSO
    P-->>B: HTML z tabelą DEA Misses
    B-->>U: JSON [{site, date, subbucket, comment, value}]

    U->>PA: parseComment(raw_text)
    PA-->>U: {category, asins, description, site}

    U->>SU: summarizeSingle(comment)
    SU->>PS: findSimilarPattern(comment)
    PS-->>SU: suggestion | null
    SU-->>U: {summary, confidence, category_distribution}

    U->>CH: generateBarChart(data)
    CH-->>U: chart.html

    U->>WR: generateWoWReport(current_week, prev_week)
    WR-->>U: wow_report.html + narrative
```

### Decyzje architektoniczne

1. **Python dla MCP Bridge, Node.js dla analizy** — Bridge w Pythonie (spójność z istniejącymi bridge'ami: skynet, vinyaas, yms). Analiza i wizualizacja w Node.js (spójność z `dea-report/`, wykorzystanie Vitest + fast-check).

2. **HTML z osadzonymi danymi dla wykresów** — Standalone pliki HTML z inline JavaScript i danymi JSON. Brak zależności od CDN — wykresy działają offline. Używamy Canvas API lub SVG zamiast zewnętrznych bibliotek.

3. **JSON file storage dla wzorców** — Prosta persystencja w pliku `patterns.json`. Wystarczająca dla skali operacji (dziesiątki-setki wzorców). Łatwa do inspekcji i edycji ręcznej.

4. **Similarity matching przez normalizację tekstu** — Porównanie komentarzy przez normalizację (lowercase, usunięcie ASIN-ów, usunięcie dat) + Jaccard similarity na tokenach. Proste, deterministyczne, nie wymaga ML.

## Komponenty i interfejsy

### 1. MCP Bridge — `mcp_bridge_perfectmile.py`

**Lokalizacja:** `mcp-bridges/perfectmile/mcp_bridge_perfectmile.py`

**Narzędzia MCP:**

| Narzędzie | Opis | Parametry |
|-----------|------|-----------|
| `perfectmile_dea_comments` | Pobierz komentarze DEA Misses | `sites?: string[]`, `date_start?: string`, `date_end?: string` |

**Interfejs wyjściowy:**
```typescript
interface DEACommentRecord {
  site: string;          // np. "KTW3"
  date: string;          // ISO date "2025-06-15"
  subbucket: string;     // np. "Late Stow", "VPM"
  comment: string;       // surowy tekst komentarza
  value: number;         // wartość DEA Miss (BPS lub count)
}
```

**Zależności Python:** `mcp`, `httpx`, `browser-cookie3`, `beautifulsoup4` (parsowanie HTML z PerfectMile)

**Wzorzec autoryzacji:** Identyczny jak `mcp_bridge_skynet.py`:
- Preferuje zmienną środowiskową `PERFECTMILE_COOKIE`
- Fallback: auto-fetch z Firefox via `browser_cookie3.firefox()`
- Cookie refresher w tle (co 10 min)
- Detekcja wygaśnięcia sesji (HTTP 401 / redirect do SSO)

### 2. Parser komentarzy — `comment-parser.js`

**Lokalizacja:** `dea-report/js/comment-parser.js`

```typescript
// Parsowanie surowego komentarza do struktury
function parseComment(rawText: string): ParsedComment;

// Kategorie DEA Miss
type DEACategory =
  | "Late Stow"
  | "Non-Reactive Transfers"
  | "Post-SLAM/FC Rolled Freight"
  | "VPM"
  | "FC Missort"
  | "Pre-SLAM/Late SLAM"
  | "Carrier Miss"
  | "Other"
  | "Uncategorized";

interface ParsedComment {
  category: DEACategory;
  asins: string[];         // wyodrębnione ASIN-y (B0xxxxxxxxx)
  description: string;     // opis przyczyny
  site: string | null;     // site wymieniony w komentarzu (jeśli jest)
  rawText: string;         // oryginalny tekst
}
```

**Logika parsowania:**
1. Normalizacja tekstu (trim, collapse whitespace)
2. Ekstrakcja ASIN-ów regex: `/\b[A-Z0-9]{10}\b/g`
3. Rozpoznanie kategorii przez keyword matching (ordered by specificity):
   - "late stow" → Late Stow
   - "non-reactive" / "NRT" → Non-Reactive Transfers
   - "rolled freight" / "post-slam" → Post-SLAM/FC Rolled Freight
   - "VPM" / "volume" → VPM
   - "missort" → FC Missort
   - "late slam" / "pre-slam" → Pre-SLAM/Late SLAM
   - "carrier" / "AMZL" / "3PL" → Carrier Miss
   - Brak dopasowania → Uncategorized
4. Ekstrakcja site code: `/\b(KTW3|SZZ1|POZ1|POZ2|LCJ2|WRO2|KTW5|BRQ2|PRG2)\b/i`
5. Opis = tekst po usunięciu ASIN-ów i site code, trimmed

### 3. Pretty Printer — `comment-printer.js`

**Lokalizacja:** `dea-report/js/comment-printer.js`

```typescript
// Formatowanie sparsowanego komentarza z powrotem do tekstu
function formatComment(parsed: ParsedComment): string;
```

**Format wyjściowy:**
```
[Category] Description. ASINs: B0XXXXXXXXX, B0YYYYYYYYY. Site: KTW3.
```

Jeśli brak ASIN-ów — pomija sekcję "ASINs:". Jeśli brak site — pomija "Site:".

### 4. Sumaryzator — `comment-summarizer.js`

**Lokalizacja:** `dea-report/js/comment-summarizer.js`

```typescript
// Podsumowanie pojedynczego komentarza
function summarizeSingle(parsed: ParsedComment): Summary;

// Podsumowanie grupy komentarzy (jeden site)
function summarizeGroup(comments: ParsedComment[], site: string): GroupSummary;

// Podsumowanie WoW (wiele site'ów, 2 tygodnie)
function summarizeWoW(
  currentWeek: ParsedComment[],
  previousWeek: ParsedComment[]
): WoWSummary;

interface Summary {
  text: string;              // max 2 zdania
  commentCount: number;
  categoryDistribution: Record<DEACategory, number>; // procenty
}

interface GroupSummary extends Summary {
  dominantCategories: DEACategory[];  // top 3
  site: string;
}

interface WoWSummary extends Summary {
  siteComparison: Record<string, { current: number; previous: number; delta: number }>;
}
```

### 5. Baza wzorców — `pattern-store.js`

**Lokalizacja:** `dea-report/js/pattern-store.js`

```typescript
// Zapis zatwierdzonego wzorca
function savePattern(comment: string, summary: string, category: DEACategory): void;

// Wyszukanie podobnego wzorca
function findSimilarPattern(comment: string): PatternMatch | null;

// Odrzucenie sugestii i zapis nowego wzorca
function rejectAndSave(comment: string, newSummary: string, category: DEACategory): void;

interface PatternMatch {
  summary: string;
  confidence: "high" | "medium" | "low";
  matchedPattern: string;
  similarity: number;       // 0.0 - 1.0
}
```

**Algorytm similarity:**
1. Normalizacja: lowercase, usunięcie ASIN-ów, dat, liczb
2. Tokenizacja: split na whitespace
3. Jaccard similarity: `|A ∩ B| / |A ∪ B|`
4. Progi pewności:
   - `>= 0.8` → high
   - `>= 0.5` → medium
   - `>= 0.3` → low
   - `< 0.3` → brak dopasowania (null)
5. Auto-suggest "high" gdy kategoria ma >= 10 zatwierdzonych par

### 6. Generator wykresów — `chart-generator.js`

**Lokalizacja:** `dea-report/js/chart-generator.js`

```typescript
// Wykres słupkowy — rozkład kategorii
function generateBarChart(data: CategoryCount[]): string; // HTML

// Wykres porównawczy — grouped bar per site
function generateGroupedBarChart(data: SiteCategoryCount[]): string; // HTML

// Wykres trendowy — line chart per kategoria
function generateTrendChart(data: WeeklyCategoryCount[]): string; // HTML

interface CategoryCount {
  category: DEACategory;
  count: number;
}

interface SiteCategoryCount {
  site: string;
  categories: CategoryCount[];
}

interface WeeklyCategoryCount {
  week: number;
  year: number;
  categories: CategoryCount[];
}
```

**Implementacja wykresów:**
- Standalone HTML z inline `<canvas>` i JavaScript
- Rysowanie przez Canvas 2D API (brak zależności zewnętrznych)
- Kolory kategorii: stała paleta 8 kolorów
- Responsywny layout (viewport-based sizing)
- Tytuł, legenda, etykiety osi, wartości na słupkach/punktach

### 7. Raport WoW — `wow-report.js`

**Lokalizacja:** `dea-report/js/wow-report.js`

```typescript
// Generowanie pełnego raportu WoW
function generateWoWReport(
  currentWeek: CategoryCount[],
  previousWeek: CategoryCount[] | null
): WoWReport;

interface WoWReport {
  tableHtml: string;       // tabela HTML
  narrative: string;       // 2-3 zdania tekstu
  hasComparison: boolean;  // czy dane porównawcze dostępne
}
```

**Tabela HTML:**
- Kolumny: Kategoria | Bieżący tydzień | Poprzedni tydzień | Delta | Trend
- Trend: ↑ (czerwony, wzrost misses), ↓ (zielony, spadek), → (szary, bez zmian)
- Kolor tła wiersza: czerwony (#fde8e8) dla pogorszenia, zielony (#e8fde8) dla poprawy
- Styl inline (email-compatible, jak w istniejącym `reporter.js`)


## Modele danych

### DEACommentRecord (wyjście z MCP Bridge)

```json
{
  "site": "KTW3",
  "date": "2025-06-15",
  "subbucket": "Late Stow",
  "comment": "Late stow due to delayed inbound from WRO2, affected ASINs B0ABCDEFGH, B0IJKLMNOP",
  "value": 12.5
}
```

### ParsedComment (wyjście z parsera)

```json
{
  "category": "Late Stow",
  "asins": ["B0ABCDEFGH", "B0IJKLMNOP"],
  "description": "Late stow due to delayed inbound, affected",
  "site": "WRO2",
  "rawText": "Late stow due to delayed inbound from WRO2, affected ASINs B0ABCDEFGH, B0IJKLMNOP"
}
```

### PatternEntry (wpis w patterns.json)

```json
{
  "id": "uuid-v4",
  "category": "Late Stow",
  "normalizedComment": "late stow due to delayed inbound affected",
  "originalComment": "Late stow due to delayed inbound from WRO2...",
  "summary": "Opóźnione składowanie z powodu opóźnionego inboundu z innego site'u.",
  "tokens": ["late", "stow", "due", "delayed", "inbound", "affected"],
  "approvedAt": "2025-06-15T10:30:00Z"
}
```

### patterns.json (plik bazy wzorców)

```json
{
  "version": 1,
  "patterns": [
    { "id": "...", "category": "Late Stow", "normalizedComment": "...", "summary": "...", "tokens": [...], "approvedAt": "..." },
    { "id": "...", "category": "VPM", "normalizedComment": "...", "summary": "...", "tokens": [...], "approvedAt": "..." }
  ],
  "categoryCounts": {
    "Late Stow": 12,
    "VPM": 8,
    "FC Missort": 3
  },
  "lastUpdated": "2025-06-15T10:30:00Z"
}
```

### CategoryCount (dane do wykresów)

```json
{
  "category": "Late Stow",
  "count": 15
}
```

### WoWRow (wiersz tabeli WoW)

```json
{
  "category": "Late Stow",
  "currentCount": 15,
  "previousCount": 12,
  "delta": 3,
  "trend": "↑"
}
```

### Diagram relacji danych

```mermaid
erDiagram
    DEACommentRecord ||--o| ParsedComment : "parseComment()"
    ParsedComment ||--o| PatternEntry : "savePattern()"
    ParsedComment }|--|| CategoryCount : "aggregate()"
    CategoryCount }|--|| WoWRow : "compare weeks"
    PatternEntry }|--|| PatternsFile : "stored in"

    DEACommentRecord {
        string site
        string date
        string subbucket
        string comment
        float value
    }

    ParsedComment {
        string category
        string[] asins
        string description
        string site
        string rawText
    }

    PatternEntry {
        string id
        string category
        string normalizedComment
        string summary
        string[] tokens
        string approvedAt
    }

    CategoryCount {
        string category
        int count
    }

    WoWRow {
        string category
        int currentCount
        int previousCount
        int delta
        string trend
    }
```


## Właściwości poprawności (Correctness Properties)

*Właściwość (property) to cecha lub zachowanie, które powinno być prawdziwe dla wszystkich poprawnych wykonań systemu — formalny opis tego, co system powinien robić. Właściwości stanowią pomost między specyfikacją czytelną dla człowieka a gwarancjami poprawności weryfikowalnymi maszynowo.*

### Property 1: Round-trip parsowania komentarzy

*Dla dowolnego* poprawnego obiektu `ParsedComment`, sformatowanie go przez `formatComment()` a następnie ponowne sparsowanie przez `parseComment()` SHALL wyprodukować obiekt z tą samą kategorią, tymi samymi ASIN-ami (w dowolnej kolejności), tym samym opisem i tym samym site'em.

**Validates: Requirements 2.3**

### Property 2: Rozpoznawanie kategorii i ekstrakcja pól

*Dla dowolnego* surowego komentarza zawierającego jedno ze słów kluczowych standardowych kategorii DEA Miss (Late Stow, Non-Reactive Transfers, Post-SLAM/FC Rolled Freight, VPM, FC Missort, Pre-SLAM/Late SLAM, Carrier Miss) oraz opcjonalnie ASIN-y i kod site'u EU11, `parseComment()` SHALL zwrócić obiekt z poprawną kategorią odpowiadającą słowu kluczowemu, tablicą zawierającą wszystkie osadzone ASIN-y, oraz site'em odpowiadającym osadzonemu kodowi (jeśli obecny).

**Validates: Requirements 2.1, 2.5**

### Property 3: Komentarze bez rozpoznawalnej struktury

*Dla dowolnego* ciągu znaków niezawierającego żadnego ze słów kluczowych standardowych kategorii DEA Miss, `parseComment()` SHALL zwrócić obiekt z kategorią `"Uncategorized"` i opisem zawierającym pełny oryginalny tekst.

**Validates: Requirements 2.4**

### Property 4: Niezmienniki sumaryzacji

*Dla dowolnej* niepustej listy obiektów `ParsedComment`, wynik sumaryzacji (single, group lub WoW) SHALL zawierać: (a) `commentCount` równy długości listy wejściowej, (b) rozkład procentowy kategorii sumujący się do 100% (±1% tolerancji zaokrąglenia), (c) tekst podsumowania o długości maksymalnie 2 zdań.

**Validates: Requirements 3.1, 3.4**

### Property 5: Round-trip bazy wzorców

*Dla dowolnej* pary (komentarz, podsumowanie, kategoria), po zapisaniu przez `savePattern()` i serializacji do JSON, deserializacja i wyszukanie przez `findSimilarPattern()` z identycznym komentarzem SHALL zwrócić dopasowanie z similarity >= 0.8 i confidence `"high"` (gdy kategoria ma >= 10 wzorców) lub `"medium"`/`"low"` (gdy mniej). Ponadto, `JSON.parse(JSON.stringify(store))` SHALL wyprodukować równoważny obiekt bazy wzorców.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4**

### Property 6: Kompletność danych w wykresach

*Dla dowolnej* niepustej tablicy danych wejściowych (CategoryCount, SiteCategoryCount lub WeeklyCategoryCount), wygenerowany HTML wykresu SHALL: (a) być poprawnym dokumentem HTML zawierającym `<html>` i `<canvas>` lub `<svg>`, (b) zawierać nazwy wszystkich kategorii z danych wejściowych, (c) zawierać wszystkie wartości liczbowe z danych wejściowych, (d) zawierać tytuł wykresu, legendę i etykiety osi.

**Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**

### Property 7: Poprawność delty WoW z kodowaniem kolorów

*Dla dowolnych* dwóch tablic `CategoryCount[]` (bieżący i poprzedni tydzień), wygenerowana tabela WoW SHALL zawierać: (a) dla każdej kategorii deltę równą `currentCount - previousCount`, (b) trend `↑` gdy delta > 0, `↓` gdy delta < 0, `→` gdy delta = 0, (c) kolor czerwony (`#e74c3c` lub `#fde8e8`) dla kategorii z deltą > 0 (pogorszenie), (d) kolor zielony (`#27ae60` lub `#e8fde8`) dla kategorii z deltą < 0 (poprawa).

**Validates: Requirements 6.1, 6.2, 6.4**

### Property 8: Długość narracji WoW

*Dla dowolnych* danych WoW (dwie tablice CategoryCount lub jedna z null), wygenerowana narracja tekstowa SHALL zawierać od 2 do 3 zdań (liczone jako sekwencje zakończone `.`, `!` lub `?`).

**Validates: Requirements 6.3**

## Obsługa błędów

### MCP Bridge (Python)

| Scenariusz | Zachowanie | Komunikat |
|------------|-----------|-----------|
| Brak sieci / timeout | Zwróć TextContent z błędem | "Nie można połączyć z PerfectMile. Sprawdź połączenie VPN i spróbuj ponownie." |
| HTTP 401 / redirect SSO | Zwróć TextContent z błędem | "Sesja SSO wygasła. Zaloguj się ponownie w Firefox na perfectmile.amazon.com." |
| HTTP 5xx | Zwróć TextContent z błędem | "PerfectMile zwrócił błąd serwera (HTTP {code}). Spróbuj ponownie za chwilę." |
| Nieoczekiwany format HTML | Zwróć częściowe dane + ostrzeżenie | "⚠️ Struktura strony PerfectMile mogła się zmienić. Pobrano {n} z oczekiwanych {m} rekordów." |
| Brak cookies | Zwróć TextContent z błędem | "Brak cookies SSO. Zaloguj się w Firefox lub ustaw PERFECTMILE_COOKIE." |

### Moduł analizy (Node.js)

| Scenariusz | Zachowanie | Komunikat |
|------------|-----------|-----------|
| Pusty komentarz | Zwróć ParsedComment z category="Uncategorized" | — |
| Uszkodzony patterns.json | Utwórz nową pustą bazę + ostrzeżenie na stderr | "[perfectmile-dea] ⚠️ Baza wzorców uszkodzona, tworzę nową." |
| Brak pliku patterns.json | Utwórz nowy plik z pustą bazą | "[perfectmile-dea] Tworzę nową bazę wzorców." |
| Brak danych poprzedniego tygodnia (WoW) | Generuj raport bez porównania + adnotacja | "Dane porównawcze z poprzedniego tygodnia niedostępne." |
| Pusta lista komentarzy | Zwróć pustą sumaryzację z count=0 | — |

### Logowanie

Wszystkie operacje logowane na stderr z formatem:
```
[perfectmile-dea] 2025-06-15T10:30:00Z [INFO] Parsing 15 comments for KTW3
[perfectmile-dea] 2025-06-15T10:30:01Z [WARN] Pattern store corrupted, creating new
[perfectmile-bridge] 2025-06-15T10:30:02Z [INFO] GET /dea/misses?site=KTW3 → 200
```

## Strategia testowania

### Podejście dwutorowe

System testowany jest na dwóch poziomach:

1. **Testy jednostkowe (unit tests)** — weryfikacja konkretnych przykładów, edge case'ów i warunków błędów
2. **Testy właściwości (property-based tests)** — weryfikacja uniwersalnych właściwości na losowych danych wejściowych

### Framework i narzędzia

- **Test runner:** Vitest (spójność z istniejącym `dea-report/`)
- **Property-based testing:** fast-check (już zainstalowany w `dea-report/package.json`)
- **Minimum iteracji:** 100 na test właściwości
- **Tag format:** `Feature: perfectmile-dea-analyzer, Property {N}: {opis}`

### Pokrycie testami

| Komponent | Unit tests | Property tests | Uwagi |
|-----------|-----------|---------------|-------|
| comment-parser.js | Konkretne przykłady komentarzy, edge cases | Property 1, 2, 3 | Kluczowy komponent — najwyższe pokrycie |
| comment-printer.js | Formatowanie specyficznych przypadków | Property 1 (round-trip) | Testowany głównie przez round-trip |
| comment-summarizer.js | Konkretne scenariusze sumaryzacji | Property 4 | Invarianty: count, procenty, długość |
| pattern-store.js | CRUD operacje, corrupted file | Property 5 | Round-trip + confidence levels |
| chart-generator.js | Konkretne wykresy z known data | Property 6 | HTML output validation |
| wow-report.js | Konkretne scenariusze WoW | Property 7, 8 | Delta + color + narrative |
| MCP Bridge (Python) | Mocked HTTP responses | — | Integration tests, nie PBT |

### Testy integracyjne

- MCP Bridge: testy z mockowanymi odpowiedziami HTTP (2-3 representative HTML samples)
- End-to-end: pobranie danych → parsowanie → sumaryzacja → wykres (manual smoke test)

### Testy, które NIE są property-based

- Wymagania 1.x (MCP Bridge) — testowane jako integration/smoke tests w Pythonie
- Wymaganie 7.x (obsługa błędów) — testowane jako unit tests z konkretnymi scenariuszami
- Logowanie — weryfikacja formatu przez unit tests

