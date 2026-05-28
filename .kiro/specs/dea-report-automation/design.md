# Design Document — DEA Report Automation

## Overview

System automatyzacji tygodniowego raportu DEA (Delivery Excellence Analysis) dla regionu EU11. Zastępuje ręczny proces Excel → Skynet → kopiuj/wklej zautomatyzowanym pipeline'em: pobieranie danych CSV ze Skynet przez MCP Bridge → przetwarzanie (obliczenia BPS, pivoty, porównania WoW/YoY/YTD/5WKs) → generowanie raportu HTML gotowego do wklejenia w email.

Architektura oparta na wzorcu MCP Session Bridge stosowanym w workspace (Rodeo, FCLM, Rainbow, SSP itd.) — wykorzystuje cookies z aktywnej sesji Firefox/Kerberos do autoryzacji w Skynet.

Stack technologiczny:
- **MCP Bridge (Python)**: `mcp_bridge_skynet.py` — pobieranie danych ze Skynet DEA Overview
- **Web UI (HTML/JS)**: Interfejs konfiguracji i podglądu raportu — standalone plik HTML
- **Data Processing (JS)**: Logika obliczeń BPS, pivotów, porównań — moduły JS w web UI
- **Report Generator (JS)**: Generowanie HTML raportu email — moduł JS

## Architecture

### Diagram komponentów

```mermaid
graph TB
    subgraph "Web UI (HTML/JS)"
        UI[DEA Report UI<br/>index.html]
        CONFIG[Config Module<br/>config.js]
        FETCHER[Data Fetcher<br/>fetcher.js]
        PROCESSOR[Data Processor<br/>processor.js]
        REPORTER[Report Generator<br/>reporter.js]
    end

    subgraph "MCP Bridge (Python)"
        BRIDGE[Skynet Bridge<br/>mcp_bridge_skynet.py]
        COOKIES[Cookie Manager<br/>browser_cookie3 + shared/cookie_refresher.py]
    end

    subgraph "External"
        SKYNET[Skynet DEA Overview<br/>skynet.amazon.dev]
        FIREFOX[(Firefox Cookies<br/>Kerberos/SSO)]
    end

    UI --> CONFIG
    UI --> FETCHER
    UI --> PROCESSOR
    UI --> REPORTER

    FETCHER -->|"HTTP fetch via MCP"| BRIDGE
    BRIDGE -->|"CSV download"| SKYNET
    COOKIES -->|"auto-load"| FIREFOX
    BRIDGE --> COOKIES
```

### Diagram sekwencji — generowanie raportu

```mermaid
sequenceDiagram
    participant U as Użytkownik
    participant UI as Web UI
    participant F as Data Fetcher
    participant B as Skynet Bridge (MCP)
    participant S as Skynet
    participant P as Data Processor
    participant R as Report Generator

    U->>UI: Wybierz tydzień (WK14) + kliknij "Generuj"
    UI->>F: fetchAllReports(week, year)
    
    F->>B: skynet_weekly_post_slam(year, region)
    B->>S: GET /dea/overview?granularity=Weekly&region=EU11
    S-->>B: CSV data
    B-->>F: JSON (parsed CSV)
    
    F->>B: skynet_ytd_prev_year(year-1, region)
    B->>S: GET /dea/overview?granularity=Yearly&region=EU11&year=prev
    S-->>B: CSV data
    B-->>F: JSON

    F->>B: skynet_ytd_current_year(year, region)
    B->>S: GET /dea/overview?granularity=Yearly&region=EU11&year=curr
    S-->>B: CSV data
    B-->>F: JSON

    F->>B: skynet_last_5wks(region, weeks)
    B->>S: GET /dea/overview?granularity=Weekly&range=5wks
    S-->>B: CSV data
    B-->>F: JSON

    F->>B: skynet_compliance(region, week)
    B->>S: GET /dea/compliance/...
    S-->>B: CSV data
    B-->>F: JSON

    F-->>UI: allData (raw JSON)
    UI->>P: processData(allData, config)
    P-->>UI: processedData (BPS, WoW, YoY, YTD, 5WKs)
    UI->>R: generateReport(processedData, config)
    R-->>UI: HTML report string
    UI-->>U: Podgląd raportu + przycisk "Kopiuj"
```

### Podejście architektoniczne

1. **MCP Bridge jako backend** — Python bridge pobiera surowe CSV ze Skynet, parsuje je do JSON i udostępnia przez MCP protocol. Wzorzec identyczny jak Rodeo/FCLM/Rainbow bridges.

2. **Web UI jako frontend** — Standalone HTML z modułami JS. Komunikacja z MCP Bridge przez Kiro (użytkownik uruchamia narzędzia MCP z poziomu UI lub Kiro wywołuje je automatycznie).

3. **Alternatywny tryb standalone** — Web UI może też działać z danymi wklejonymi ręcznie (CSV paste) jako fallback, gdy MCP Bridge nie jest dostępny.

## Components and Interfaces

### 1. Skynet MCP Bridge (`mcp_bridge_skynet.py`)

Odpowiedzialność: Pobieranie surowych danych CSV ze Skynet DEA Overview.

```python
# MCP Tools exposed:
# skynet_dea_weekly    — Weekly Post Slam Per FC in BPS (cały rok)
# skynet_dea_ytd       — YTD Post Slam Per FC in BPS (rok)
# skynet_dea_5wks      — Last 5 Weeks data
# skynet_dea_compliance — PSDC, Stage Audit, RTT, VAST, DACS

class SkynetBridge:
    """MCP Bridge do Skynet DEA Overview."""
    
    BASE_URL = "https://skynet.amazon.dev"
    
    async def fetch_csv_report(
        self,
        report_type: str,          # "weekly" | "ytd" | "5wks" | "compliance"
        region: str,               # "EU11"
        year: int,                 # 2025
        time_granularity: str,     # "Weekly" | "Yearly"
        pdd_start: str | None,     # "2025-01-01"
        pdd_end: str | None,       # "2025-04-06"
        ios_split: str | None,     # "IB Excellence" | "OB Excellence" | "Ship Excellence"
    ) -> list[dict]:
        """Pobiera raport CSV ze Skynet i zwraca jako listę dict."""
        ...

    def _parse_csv(self, csv_text: str) -> list[dict]:
        """Parsuje CSV text do listy słowników."""
        ...

    def _get_cookies(self) -> str:
        """Auto-fetch cookies z Firefox (wzorzec shared/cookie_refresher)."""
        ...
```

Interfejs MCP (tools):

| Tool Name | Parametry | Zwraca |
|---|---|---|
| `skynet_dea_weekly` | `year`, `region`, `pdd_start`, `pdd_end` | JSON: `[{fc, week, ib_excellence, ob_excellence, ship_excellence}]` |
| `skynet_dea_ytd` | `year`, `region` | JSON: `[{fc, ytd_value, ios_split}]` |
| `skynet_dea_5wks` | `region`, `end_week`, `year` | JSON: `[{fc, week, value, ios_split}]` |
| `skynet_dea_compliance` | `region`, `week`, `year`, `report_type` | JSON: `[{fc, metric, value}]` |

### 2. Config Module (`config.js`)

Odpowiedzialność: Zarządzanie parametrami raportu.

```typescript
interface DEAConfig {
  region: string;                    // "EU11"
  year: number;                      // 2025
  reportWeek: number;                // 14
  fcList: string[];                  // ["BRQ2","KTW3","KTW5","LCJ2","POZ1","POZ2","PRG2","SZZ1","WRO2"]
  targets: {
    preSlamBps: number;              // wewnętrzny target Pre-SLAM
    postSlamBps: number;             // wewnętrzny target Post-SLAM
  };
  pddStart: string;                  // obliczone z week/year
  pddEnd: string;                    // obliczone z week/year
}

// Funkcje:
function getDefaultConfig(): DEAConfig;
function calculatePDDDates(week: number, year: number): { start: string, end: string };
function getWeekNumber(date: Date): number;
```

### 3. Data Fetcher (`fetcher.js`)

Odpowiedzialność: Orkiestracja pobierania danych z MCP Bridge.

```typescript
interface RawDataSet {
  weeklyData: SkynetRow[];           // Weekly Post Slam — cały rok
  ytdPrevYear: SkynetRow[];          // YTD poprzedni rok
  ytdCurrentYear: SkynetRow[];       // YTD bieżący rok
  last5Weeks: SkynetRow[];           // Ostatnie 5 tygodni
  compliance: ComplianceRow[];       // PSDC, Stage Audit, RTT, VAST, DACS
  metadata: {
    fetchTimestamp: string;
    reportWeek: number;
    reportYear: number;
    source: string;
  };
}

interface SkynetRow {
  fc: string;                        // "KTW3"
  week: number | null;               // 14 (null for YTD)
  year: number;                      // 2025
  ib_excellence: number;             // BPS value
  ob_excellence: number;             // BPS value
  ship_excellence: number;           // BPS value
}

interface ComplianceRow {
  fc: string;
  metric: string;                    // "PSDC" | "StageAudit" | "RTT" | "VAST" | "DACS"
  value: number;
  unit: string;                      // "%" | "count"
}

// Funkcje:
async function fetchAllReports(config: DEAConfig): Promise<RawDataSet>;
async function fetchWeeklyData(config: DEAConfig): Promise<SkynetRow[]>;
async function fetchYTDData(year: number, region: string): Promise<SkynetRow[]>;
async function fetchLast5Weeks(config: DEAConfig): Promise<SkynetRow[]>;
async function fetchComplianceData(config: DEAConfig): Promise<ComplianceRow[]>;
```

### 4. Data Processor (`processor.js`)

Odpowiedzialność: Obliczenia BPS, pivoty, porównania.

```typescript
interface FCMetrics {
  fc: string;
  preSlamWk: number;                 // Pre-SLAM bieżący tydzień (IB + OB)
  postSlamWk: number;                // Post-SLAM bieżący tydzień (Ship)
  totalWk: number;                   // Pre-SLAM + Post-SLAM
  
  preSlamPrevWk: number;             // Pre-SLAM poprzedni tydzień
  postSlamPrevWk: number;            // Post-SLAM poprzedni tydzień
  
  preSlamWoW: number;                // WoW delta BPS
  postSlamWoW: number;
  
  preSlamYoYWk: number;              // YoY — wartość tego samego tygodnia rok temu
  postSlamYoYWk: number;
  preSlamYoYBps: number;             // YoY delta BPS
  postSlamYoYBps: number;
  preSlamYoYPct: number;             // YoY delta %
  postSlamYoYPct: number;
  
  preSlamYtdPrev: number;            // YTD poprzedni rok
  postSlamYtdPrev: number;
  preSlamYtdCurr: number;            // YTD bieżący rok
  postSlamYtdCurr: number;
  preSlamYtdBps: number;             // YTD delta BPS
  postSlamYtdBps: number;
  preSlamYtdPct: number;             // YTD delta %
  postSlamYtdPct: number;
  
  preSlamAvg5Wks: number;            // Średnia 5 tygodni
  postSlamAvg5Wks: number;
  
  preSlamAvg4Wks: number;            // Średnia 4 tygodni (dla WBR)
  postSlamAvg4Wks: number;
  totalAvg4Wks: number;
  
  ytdTotal: number;                  // YTD total (Pre+Post)
}

interface ProcessedData {
  fcMetrics: FCMetrics[];            // Per-FC metrics
  regionMetrics: FCMetrics;          // EU11 aggregate
  reportWeek: number;
  reportYear: number;
  highlights: string[];              // Auto-detected positive results
  lowlights: string[];               // Auto-detected misses
}

// Core functions:
function processAllData(raw: RawDataSet, config: DEAConfig): ProcessedData;
function calculatePreSlam(ib: number, ob: number): number;
function calculatePostSlam(ship: number): number;
function calculateTotalFC(preSlam: number, postSlam: number): number;
function calculateWoW(current: number, previous: number): number;
function calculateYoY(current: number, previousYear: number): { bps: number, pct: number };
function calculateYTD(currentYtd: number, prevYtd: number): { bps: number, pct: number };
function calculateAverage(values: number[]): number;
function calculateRegionAggregate(fcMetrics: FCMetrics[]): FCMetrics;
function detectHighlights(data: ProcessedData, config: DEAConfig): string[];
function detectLowlights(data: ProcessedData, config: DEAConfig): string[];

// Validation:
function validateBPSRange(value: number): boolean;  // 0-1000
function validateFCCompleteness(data: SkynetRow[], expectedFCs: string[]): string[];
function validateSumConsistency(preSlam: number, postSlam: number, total: number, tolerance?: number): boolean;
```

### 5. Report Generator (`reporter.js`)

Odpowiedzialność: Generowanie HTML raportu email.

```typescript
interface ReportOptions {
  title: string;                     // "EU11 DEA Weekly Report – WK14"
  includeCompliance: boolean;
  includeNarrative: boolean;
  missCategorization: MissCategory[];
}

interface MissCategory {
  category: string;                  // "Pre-SLAM/Late SLAM"
  fc: string;
  description: string;
}

// Funkcje:
function generateFullReport(data: ProcessedData, options: ReportOptions): string;
function generateWBRTable(data: ProcessedData): string;
function generatePostSlamTable(data: ProcessedData): string;
function generatePreSlamTable(data: ProcessedData): string;
function generateHighlightsSection(highlights: string[]): string;
function generateLowlightsSection(lowlights: string[]): string;
function generateMissCategorizationSection(categories: MissCategory[]): string;
function generateComplianceSection(compliance: ComplianceRow[]): string;
function formatBPS(value: number, decimals?: number): string;
function formatDelta(value: number): string;  // +/- prefix
function formatPercent(value: number): string;
function getCellColor(value: number, target: number, isLowerBetter: boolean): string;
function copyReportToClipboard(html: string): Promise<void>;
```

### 6. Web UI (`index.html`)

Odpowiedzialność: Interfejs użytkownika.

```
Struktura UI:
┌─────────────────────────────────────────────┐
│  DEA Report Generator — EU11                │
├─────────────────────────────────────────────┤
│  Konfiguracja:                              │
│  [Rok: 2025 ▼] [Tydzień: WK14 ▼]          │
│  [Region: EU11 ▼]                           │
│  Targety: Pre-SLAM [___] Post-SLAM [___]    │
│                                             │
│  [🔄 Generuj raport]                        │
├─────────────────────────────────────────────┤
│  Status: ████████░░ 80% — Przetwarzanie...  │
├─────────────────────────────────────────────┤
│  Podgląd raportu:                           │
│  ┌─────────────────────────────────────┐    │
│  │  EU11 DEA Weekly Report – WK14      │    │
│  │  PERFORMANCE OVERVIEW               │    │
│  │  [tabele Pre-SLAM / Post-SLAM]      │    │
│  │  Highlights / Lowlights             │    │
│  │  Miss Categorization                │    │
│  └─────────────────────────────────────┘    │
│                                             │
│  [📋 Kopiuj do schowka] [💾 Zapisz HTML]   │
└─────────────────────────────────────────────┘
```

## Data Models

### Surowe dane Skynet (CSV → JSON)

Skynet DEA Overview eksportuje CSV z kolumnami zależnymi od parametrów. Typowy format:

```
FC,Week,IOS Split,BPS Value
BRQ2,1,IB Excellence,12.34
BRQ2,1,OB Excellence,5.67
BRQ2,1,Ship Excellence,8.90
...
```

Model po parsowaniu:

```typescript
// Surowy wiersz z CSV Skynet
interface SkynetCSVRow {
  fc: string;
  week: number | null;       // null dla granularity=Yearly
  year: number;
  ios_split: string;         // "IB Excellence" | "OB Excellence" | "Ship Excellence"
  bps_value: number;         // wartość w BPS (np. 12.345678)
}

// Po pivotowaniu IOS Split → kolumny
interface SkynetPivotedRow {
  fc: string;
  week: number | null;
  year: number;
  ib_excellence: number;     // BPS
  ob_excellence: number;     // BPS
  ship_excellence: number;   // BPS
}
```

### Przetworzone dane (output Data Processor)

```typescript
// Pełny zestaw metryk per FC — gotowy do renderowania
interface FCMetrics {
  fc: string;
  
  // Bieżący tydzień
  preSlamWk: number;         // IB + OB
  postSlamWk: number;        // Ship
  totalWk: number;           // Pre + Post
  
  // Poprzedni tydzień (do WoW)
  preSlamPrevWk: number;
  postSlamPrevWk: number;
  
  // WoW delta (bps)
  preSlamWoW: number;        // currentWk - prevWk
  postSlamWoW: number;
  
  // YoY — ten sam tydzień rok temu
  preSlamYoYWk: number;      // wartość z poprzedniego roku
  postSlamYoYWk: number;
  preSlamYoYBps: number;     // delta bps
  postSlamYoYBps: number;
  preSlamYoYPct: number;     // delta %
  postSlamYoYPct: number;
  
  // YTD
  preSlamYtdPrev: number;    // YTD poprzedni rok
  postSlamYtdPrev: number;
  preSlamYtdCurr: number;    // YTD bieżący rok
  postSlamYtdCurr: number;
  preSlamYtdBps: number;     // delta bps
  postSlamYtdBps: number;
  preSlamYtdPct: number;     // delta %
  postSlamYtdPct: number;
  
  // Średnie
  preSlamAvg5Wks: number;    // średnia 5 tygodni
  postSlamAvg5Wks: number;
  preSlamAvg4Wks: number;    // średnia 4 tygodni (WBR)
  postSlamAvg4Wks: number;
  totalAvg4Wks: number;
  
  // YTD total
  ytdTotal: number;
}
```

### Konfiguracja

```typescript
interface DEAConfig {
  region: string;                    // default "EU11"
  year: number;
  reportWeek: number;
  fcList: string[];                  // 9 FC dla EU11
  targets: {
    preSlamBps: number;
    postSlamBps: number;
  };
  pddStart: string;                  // ISO date
  pddEnd: string;                    // ISO date
}

// Stałe
const EU11_FC_LIST = [
  "BRQ2", "KTW3", "KTW5", "LCJ2", 
  "POZ1", "POZ2", "PRG2", "SZZ1", "WRO2"
];
```

### Compliance data

```typescript
interface ComplianceData {
  psdc: { fc: string; value: number }[];           // % per site
  stageAudit: { fc: string; audited: number; findings: number }[];
  rtt: { fc: string; value: number }[];            // % compliance
  vast: { region: string; alerts: number }[];
  dacs: { fc: string; value: number }[];           // % compliance
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Data serialization round trip

*For any* valid `RawDataSet` object, serializing it to JSON with metadata (timestamp, reportWeek, source) and then deserializing it back should produce an equivalent object with all original data preserved and all metadata fields present.

**Validates: Requirements 1.7**

### Property 2: BPS sum chain invariant

*For any* valid IB Excellence, OB Excellence, and Ship Excellence BPS values for any FC and week:
- Pre-SLAM SHALL equal IB Excellence + OB Excellence
- Post-SLAM SHALL equal Ship Excellence
- Total FC SHALL equal Pre-SLAM + Post-SLAM (within 0.01 BPS tolerance)

Equivalently: Total FC = IB Excellence + OB Excellence + Ship Excellence.

**Validates: Requirements 2.1, 2.3, 8.4**

### Property 3: Delta calculations correctness

*For any* two BPS values (current and previous), the delta computation SHALL satisfy:
- WoW/YoY/YTD BPS delta = current - previous
- YoY/YTD percentage delta = ((current - previous) / previous) × 100 when previous ≠ 0
- When previous = 0, percentage delta SHALL be handled gracefully (0 or Infinity marker)

**Validates: Requirements 2.4, 2.5, 2.6**

### Property 4: Average calculation correctness

*For any* array of 5 BPS values, the computed 5WKs average SHALL equal the sum of all values divided by 5. Similarly, for any array of 4 BPS values, the 4WKs average SHALL equal sum / 4.

**Validates: Requirements 2.7**

### Property 5: Region aggregate bounds

*For any* set of FC metrics (1 to 9 FCs), the computed EU11 region aggregate for each metric (Pre-SLAM, Post-SLAM, Total) SHALL be between the minimum and maximum values of the individual FCs (inclusive).

**Validates: Requirements 2.8**

### Property 6: Report tables contain all required columns

*For any* valid `ProcessedData`, the generated WBR table SHALL contain columns: FC, Pre-SLAM WK, Pre-SLAM 4WKs, Post-SLAM WK, Post-SLAM 4WKs, Total WK, Total 4WKs, YTD. The Post SLAM Performance table SHALL contain: FC, WK, WoW bps, 5WKs, YoY WK, YoY bps, YoY %, YTD prev, YTD curr, YTD bps, YTD %. The Pre SLAM Performance table SHALL have identical column structure.

**Validates: Requirements 3.1, 3.2, 3.3**

### Property 7: Report tables contain all FCs with EU11 summary first

*For any* valid `ProcessedData` with N FCs, each generated table SHALL contain exactly N+1 data rows (N FCs + 1 EU11 summary), and the EU11 summary row SHALL appear before all individual FC rows.

**Validates: Requirements 3.4, 3.5**

### Property 8: Full report contains all required sections

*For any* valid `ProcessedData`, the generated full HTML report SHALL contain all of the following sections: "PERFORMANCE OVERVIEW", "Highlights", "Lowlights", and "Miss Categorization".

**Validates: Requirements 4.1, 4.2, 4.3, 4.4**

### Property 9: PDD date calculation from week/year

*For any* valid ISO week number (1-53) and year (2020-2030), the computed PDD start date SHALL fall on Monday of that ISO week, and the PDD end date SHALL fall on Sunday of that ISO week. Additionally, `getWeekNumber(pddStart)` SHALL return the original week number.

**Validates: Requirements 6.2**

### Property 10: FC completeness validation

*For any* subset of FC data (0 to 9 FCs from the EU11 list), the validation function SHALL correctly identify all missing FCs. The set of missing FCs plus the set of present FCs SHALL equal the full EU11 FC list.

**Validates: Requirements 8.1, 8.3**

### Property 11: BPS range validation

*For any* numeric value, the BPS range validator SHALL return `true` if and only if the value is in the range [0, 1000]. Values outside this range (negative, >1000, NaN, Infinity) SHALL be rejected.

**Validates: Requirements 8.2**

### Property 12: Precision preservation

*For any* BPS input value with 6 or more decimal places, after processing through `calculatePreSlam`, `calculateWoW`, `calculateYoY`, and `calculateAverage`, the output SHALL preserve at least 6 significant decimal digits of precision.

**Validates: Requirements 8.5**

## Error Handling

### Warstwa MCP Bridge (Python)

| Błąd | Przyczyna | Obsługa |
|---|---|---|
| `PermissionError` | Wygasła sesja SSO / brak cookies | Zwróć komunikat z instrukcją odświeżenia sesji w Firefox |
| `httpx.ConnectError` | Skynet niedostępny / brak sieci | Zwróć komunikat "Nie można połączyć z Skynet" |
| `httpx.HTTPStatusError` (401) | Nieautoryzowany dostęp | Zwróć komunikat o konieczności ponownego logowania |
| `httpx.HTTPStatusError` (5xx) | Błąd serwera Skynet | Zwróć komunikat z kodem HTTP i sugestią ponowienia |
| `httpx.TimeoutException` | Timeout (>45s) | Zwróć komunikat o timeout z sugestią ponowienia |
| CSV parse error | Nieprawidłowy format CSV | Zwróć komunikat z pierwszymi 200 znakami odpowiedzi |

### Warstwa Data Processor (JS)

| Błąd | Przyczyna | Obsługa |
|---|---|---|
| Brakujące FC | Dane nie zawierają wszystkich 9 FC | Oznacz brakujące FC w raporcie, wyświetl ostrzeżenie, kontynuuj z dostępnymi danymi |
| BPS poza zakresem | Wartość < 0 lub > 1000 | Oznacz wartość jako podejrzaną, wyświetl ostrzeżenie, użyj wartości w obliczeniach |
| Brak danych YoY | Brak danych z poprzedniego roku | Wyświetl "N/A" w kolumnach YoY |
| Brak danych WoW | Brak danych z poprzedniego tygodnia | Wyświetl "N/A" w kolumnach WoW |
| Dzielenie przez zero | Previous = 0 w obliczeniu % | Wyświetl "N/A" lub "∞" zamiast wyniku |
| Niespójność sum | Pre + Post ≠ Total (>0.01 BPS) | Wyświetl ostrzeżenie, użyj obliczonej sumy |

### Warstwa Compliance

| Błąd | Przyczyna | Obsługa |
|---|---|---|
| Brak danych PSDC | Raport niedostępny w Skynet | Oznacz sekcję jako "Dane niedostępne", kontynuuj |
| Brak danych Stage Audit | Raport niedostępny | Oznacz sekcję jako "Dane niedostępne", kontynuuj |
| Brak danych RTT/VAST/DACS | Raport niedostępny | Oznacz sekcję jako "Dane niedostępne", kontynuuj |

### Strategia ogólna

- **Fail gracefully**: System nigdy nie powinien się zatrzymać z powodu brakujących danych — zawsze generuje raport z dostępnymi danymi
- **Visible warnings**: Każdy problem jest widoczny w UI (żółte/czerwone ostrzeżenia)
- **Retry guidance**: Komunikaty błędów zawierają sugestie rozwiązania (np. "Odśwież sesję w Firefox")
- **Partial results**: Jeśli część danych jest niedostępna, raport jest generowany z dostępnymi danymi + oznaczeniami braków

## Testing Strategy

### Podejście dwutorowe

1. **Unit tests (example-based)**: Konkretne scenariusze, edge cases, error handling
2. **Property tests (property-based)**: Uniwersalne właściwości na losowych danych

### Property-Based Testing

Biblioteka: **fast-check** (JavaScript) — najlepsza biblioteka PBT dla JS/TS.

Konfiguracja:
- Minimum **100 iteracji** per property test
- Każdy test oznaczony tagiem: `Feature: dea-report-automation, Property {N}: {opis}`
- Generatory: losowe wartości BPS (0-1000, float z 6+ miejscami), losowe tygodnie (1-53), losowe lata (2020-2030), losowe podzbiory FC

Mapowanie properties → testy:

| Property | Test File | Generator |
|---|---|---|
| P1: Serialization round trip | `processor.test.js` | Random `RawDataSet` objects |
| P2: BPS sum chain | `processor.test.js` | Random IB/OB/Ship BPS values (0-1000) |
| P3: Delta calculations | `processor.test.js` | Random pairs of BPS values |
| P4: Average calculation | `processor.test.js` | Random arrays of 4-5 BPS values |
| P5: Region aggregate bounds | `processor.test.js` | Random arrays of 1-9 FCMetrics |
| P6: Table columns | `reporter.test.js` | Random ProcessedData |
| P7: Table rows + EU11 first | `reporter.test.js` | Random ProcessedData with 1-9 FCs |
| P8: Report sections | `reporter.test.js` | Random ProcessedData |
| P9: PDD date calculation | `config.test.js` | Random week (1-53) × year (2020-2030) |
| P10: FC completeness | `processor.test.js` | Random subsets of EU11 FC list |
| P11: BPS range validation | `processor.test.js` | Random numbers (-1000 to 2000, NaN, Infinity) |
| P12: Precision preservation | `processor.test.js` | Random floats with 6-10 decimal places |

### Unit Tests (example-based)

| Moduł | Scenariusze |
|---|---|
| `config.js` | Default config values, PDD date edge cases (week 1, week 53, leap year) |
| `fetcher.js` | Error handling (401, 500, timeout), partial compliance data |
| `processor.js` | Known BPS calculations (from existing Excel), division by zero, empty data |
| `reporter.js` | Report title format, cell coloring logic, copy to clipboard |
| `mcp_bridge_skynet.py` | CSV parsing, cookie loading, error responses |

### Integration Tests

| Scenariusz | Opis |
|---|---|
| Full pipeline | Dane testowe → processor → reporter → HTML output |
| MCP Bridge connectivity | Połączenie z Skynet (wymaga aktywnej sesji) |
| Clipboard copy | Kopiowanie HTML do schowka w przeglądarce |

### Struktura plików testowych

```
DEA Report/
├── dea-report/
│   ├── index.html              # Web UI
│   ├── js/
│   │   ├── config.js
│   │   ├── fetcher.js
│   │   ├── processor.js
│   │   └── reporter.js
│   └── tests/
│       ├── config.test.js      # P9 + unit tests
│       ├── processor.test.js   # P1-P5, P10-P12 + unit tests
│       └── reporter.test.js    # P6-P8 + unit tests
├── mcp-bridges/
│   └── skynet/
│       ├── mcp_bridge_skynet.py
│       └── test_skynet.py      # Integration tests
```
