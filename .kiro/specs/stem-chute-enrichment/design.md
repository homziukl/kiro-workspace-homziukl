# Design Document — STEM Chute Enrichment

## Overview

STEM Chute Enrichment to rozszerzenie Ship Map Builder o warstwę danych sortacji z platformy STEM (System for Tracking Equipment and Maintenance). Moduł pobiera dane o rezerwacjach (przypisaniach kierunków do chutów) i zasobach (pełna lista chutów) z STEM GraphQL API, łączy je w spójną mapę, a następnie wyświetla informacje o kierunkach bezpośrednio na chute bubbles na canvas.

Userscript działa na domenie `stem-eu.corp.amazon.com` (jest w `@match`), więc ma bezpośredni dostęp do STEM API przez same-origin fetch — bez CORS, bez GM_xmlhttpRequest, z automatycznymi cookies sesji SSO.

### Kluczowe decyzje projektowe

1. **Same-origin fetch zamiast GM_xmlhttpRequest** — skrypt działa na domenie STEM, więc standardowy `fetch()` wystarczy. Prostsze, szybsze, bez potrzeby `@connect`.
2. **Wzorzec modułu danych (data source module)** — nowy moduł `STEM` jako `const STEM = { ... }` z metodami `fetchData()`, `startAutoRefresh()`, `stopAutoRefresh()` — identyczny wzorzec jak `VISTA`, `FMC`, `YMS`.
3. **Merge Reservations + Resources** — Reservations zwraca tylko chuty z aktywnymi rezerwacjami. Resources zwraca wszystkie chuty. Merge pozwala oznaczyć chuty bez przypisania.
4. **Reużycie `simplifyStackingFilter()`** — istniejąca funkcja normalizuje stackingFilter do krótkiego labela kierunku. Nie duplikujemy logiki.
5. **Reużycie `MatchIndex`** — dopasowanie labeli STEM do elementów mapy przez istniejący moduł O(1) lookup.
6. **Kolor teal/cyan (#00bcd4)** — wyraźnie odróżnia się od istniejących kolorów: gold (SSP), blue (YMS), green/yellow/red (Vista), purple (FMC).
7. **Badge po Vista, przed Focus** — STEM badge renderowany w `_drawElements()` po Vista badge, przed Focus badge, zachowując istniejącą kolejność warstw.

## Architecture

### Diagram przepływu danych

```mermaid
sequenceDiagram
    participant Timer as Lifecycle Timer
    participant STEM as STEM Module
    participant CSRF as /csrfToken
    participant GQL as /graphql
    participant State as State Object
    participant MI as MatchIndex
    participant R as Renderer

    Timer->>STEM: fetchData() (co 120s)
    STEM->>STEM: State.stemLoading = true
    STEM->>CSRF: GET /csrfToken (same-origin fetch)
    CSRF-->>STEM: CSRF token string
    STEM->>GQL: POST /graphql (Reservations query)
    GQL-->>STEM: { data: { reservations: [...] } }
    STEM->>GQL: POST /graphql (Resources query, type=CHUTE)
    GQL-->>STEM: { data: { resources: [...] } }
    STEM->>STEM: merge reservations + resources
    STEM->>MI: MatchIndex.getMatching(chuteLabel)
    MI-->>STEM: matched elements[]
    STEM->>State: State.stemElementMap = { ... }
    STEM->>State: State.stemLastUpdated = new Date()
    STEM->>State: State.stemLoading = false
    STEM->>R: R.requestRender()
```

### Diagram komponentów

```mermaid
graph TD
    A[CONFIG.data.stemRefreshInterval] --> B[Lifecycle Timer]
    B --> C[STEM.fetchData]
    C --> D[STEM._fetchCsrf]
    C --> E[STEM._gql - Reservations]
    C --> F[STEM._gql - Resources]
    D --> G[fetch /csrfToken]
    E --> H[fetch /graphql]
    F --> H
    C --> I[STEM._mergeData]
    I --> J[MatchIndex.getMatching]
    J --> K[State.stemElementMap]
    K --> L[R._drawElements - STEM badge]
    K --> M[R._drawTooltip - STEM section]
    K --> N[R._drawHUD - STEM status badge]
```

### Integracja z istniejącymi komponentami

| Komponent | Punkt integracji | Opis |
|-----------|-----------------|------|
| `CONFIG.data` | Nowe pola | `stemRefreshInterval`, `stemEnabled`, `stemGraphqlUrl` |
| `State` | Nowe pola | `stemElementMap`, `stemLastUpdated`, `stemLoading` |
| `STEM` module | Nowy moduł | `const STEM = { ... }` — analogiczny do `VISTA` |
| `_drawElements()` | Nowy blok badge | Po Vista badge, przed Focus badge |
| `_drawTooltip()` | Nowa sekcja | Między Vista a FMC |
| `_drawHUD()` | Nowy status badge | `🔀STEM` obok `📦VIS` i `🚛FMC` |
| `_initDataPanel()` | Startup + refresh | `STEM.startAutoRefresh()` + dodanie do `b-refresh` onclick |
| `Lifecycle` | Timer registration | `Lifecycle.register('stem-refresh', ...)` |

## Components and Interfaces

### 1. Konfiguracja — rozszerzenie CONFIG.data

```javascript
CONFIG.data.stemRefreshInterval = 120000;  // 2 min, analogicznie do Vista
CONFIG.data.stemEnabled = true;            // flag on/off
CONFIG.data.stemGraphqlUrl = '/graphql';   // relative URL (same-origin)
```

### 2. Rozszerzenie State

```javascript
// Nowe pola na obiekcie State:
State.stemElementMap = {};      // { [elKey]: StemElementData }
State.stemLastUpdated = null;   // Date | null
State.stemLoading = false;      // boolean
```

### 3. Moduł STEM

```javascript
const STEM = {
    _csrfToken: null,

    async _fetchCsrf() { ... },
    // GET /csrfToken, zwraca token string
    // Rzuca wyjątek przy 401/403

    async _gql(query, variables) { ... },
    // POST /graphql z CSRF header
    // Zwraca parsed JSON response.data

    _mergeData(reservations, resources) { ... },
    // Łączy dane: reservations (chuty z kierunkami) + resources (wszystkie chuty)
    // Zwraca Map<chuteLabel, StemChuteData>

    async fetchData() { ... },
    // Główna metoda: fetch CSRF → fetch Reservations + Resources → merge → match → update State

    startAutoRefresh() { ... },
    stopAutoRefresh() { ... },
};
```

#### `_fetchCsrf() -> string`
- `fetch('/csrfToken', { credentials: 'same-origin' })`
- Zwraca `response.text()` (token string)
- Cachuje w `this._csrfToken`
- Przy HTTP 401/403 — loguje warning, rzuca wyjątek

#### `_gql(query, variables) -> object`
- `fetch('/graphql', { method: 'POST', headers: { 'anti-csrftoken-a2z': token, 'Content-Type': 'application/json' }, body: JSON.stringify({ query, variables }), credentials: 'same-origin' })`
- Timeout: 30s (AbortController)
- Sprawdza `response.data.errors` — jeśli są, loguje i zwraca pusty wynik
- Zwraca `data` z response

#### `_mergeData(reservations, resources) -> Map`
- Buduje mapę `chuteLabel → { directions, startTime, endTime, userLogin, assigned: true }`
- Iteruje resources — jeśli chute nie ma wpisu w mapie, dodaje z `assigned: false`
- Zwraca kompletną mapę wszystkich chutów

#### `fetchData()`
1. Ustawia `State.stemLoading = true`
2. Pobiera CSRF token (jeśli brak cached)
3. Wykonuje równolegle: `Promise.all([Reservations query, Resources query])`
4. Merge danych
5. Iteruje po merged map, dla każdego chute:
   - `MatchIndex.getMatching(chuteLabel)` → matched elements
   - Dla każdego matched element: `State.stemElementMap[elKey] = { ... }`
6. `State.stemLastUpdated = new Date()`
7. `State.stemLoading = false`
8. `R.requestRender()`

#### `startAutoRefresh()` / `stopAutoRefresh()`
- Wzorzec identyczny jak `VISTA.startAutoRefresh()`:
  - `stopAutoRefresh()` → `clearInterval`
  - `fetchData()` natychmiast
  - `setInterval(fetchData, CONFIG.data.stemRefreshInterval)`

### 4. Rendering — STEM badge w `_drawElements()`

Nowy blok po Vista badge, przed Focus badge:

```javascript
// ── STEM badge (no highlight, no dim, no focus) ──
if (!isHL && !dimmed && !searchDimmed && !focusData && el.w >= 60 && el.h >= 28) {
    const sd = State.stemElementMap?.[el.name || el.id];
    if (sd) {
        const yBase = /* oblicz pozycję Y pod Vista badge */;
        if (yBase) {
            ctx.font = 'bold 8px "Amazon Ember",Arial,sans-serif';
            ctx.fillStyle = sd.assigned ? '#00bcd4' : '#78909C';
            const label = sd.assigned ? `🔀${sd.direction}` : '🔀⊘';
            ctx.fillText(label, el.x + 4, yBase);
        }
    }
}
```

Pozycja Y badge'a STEM zależy od tego, czy Vista badge jest widoczny:
- Jeśli Vista badge jest renderowany → STEM badge idzie poniżej niego
- Jeśli nie → STEM badge zajmuje pozycję Vista badge'a

### 5. Rendering — STEM sekcja w `_drawTooltip()`

Nowa sekcja między Vista a FMC:

```javascript
const stemData = State.stemElementMap?.[el.name || el.id];
if (stemData) {
    lines.push({ text: '── STEM ──', color: '#5a6a7a', font: '9px ...' });
    if (stemData.assigned) {
        lines.push({ text: `🔀 ${stemData.direction}`, color: '#00bcd4', font: 'bold 11px ...' });
        if (stemData.allDirections.length > 1) {
            lines.push({ text: `+ ${stemData.allDirections.slice(1).join(', ')}`, color: '#80deea', font: '9px ...' });
        }
        if (stemData.startTime || stemData.endTime) {
            lines.push({ text: `⏱ ${stemData.startTime || '?'} → ${stemData.endTime || '?'}`, color: '#8899aa', font: '10px ...' });
        }
        if (stemData.userLogin) {
            lines.push({ text: `👤 ${stemData.userLogin}`, color: '#78909C', font: '9px ...' });
        }
    } else {
        lines.push({ text: '⊘ Brak przypisania', color: '#78909C', font: '10px ...' });
    }
}
```

### 6. Rendering — HUD status badge w `_drawHUD()`

Po Vista badge, przed FMC badge:

```javascript
if (State.stemLastUpdated) {
    const t = '🔀STEM';
    const tw = ctx.measureText(t).width + 20;
    ctx.fillStyle = 'rgba(0,0,0,0.5)';
    ctx.beginPath(); ctx.roundRect(cx, c.height - 42, tw, 28, 6); ctx.fill();
    ctx.fillStyle = '#00bcd4';
    ctx.fillText(t, cx + 10, c.height - 28);
    cx += tw + 10;
}
```

### 7. Startup i refresh — `_initDataPanel()`

```javascript
// W b-refresh onclick — dodanie STEM.fetchData():
document.getElementById('b-refresh').onclick = () => {
    SSP.fetchData(); if(YMS._token) YMS.fetchData(); VISTA.fetchData(); FMC.fetchData();
    if (CONFIG.data.stemEnabled) STEM.fetchData();
};

// W sekwencji startowej — po VISTA.startAutoRefresh():
if (CONFIG.data.stemEnabled) {
    setTimeout(() => STEM.startAutoRefresh(), 5000);
}
```

## Data Models

### GraphQL Queries (reużyte z STEM bridge)

#### Reservations Query
```graphql
query Reservations($nodeId: String!) {
  reservations(nodeId: $nodeId, cached: true) {
    reservationId
    stackingFilters
    startTime
    endTime
    lastUpdateTime
    userLogin
    reservationProperties { key value }
    resources { resourceId label resourceType }
  }
}
```

#### Resources Query
```graphql
query Resources($nodeId: String!, $resourceType: String) {
  resources(nodeId: $nodeId, resourceType: $resourceType) {
    resourceId
    label
    resourceType
    properties { key value }
  }
}
```

### StemChuteData (wynik merge)

```javascript
// Struktura po merge reservations + resources:
{
    chuteLabel: 'CH-01',           // label z STEM
    assigned: true,                 // true jeśli ma rezerwację
    direction: 'WAW1',             // simplifyStackingFilter(stackingFilters[0]) lub ''
    allDirections: ['WAW1'],       // wszystkie stackingFilters po simplify
    rawDirections: ['WAW1->CH-01-BAG'], // oryginalne stackingFilters
    startTime: '2024-01-15T06:00', // ISO string lub null
    endTime: '2024-01-15T18:00',   // ISO string lub null
    userLogin: 'jkowalski',        // login twórcy rezerwacji lub ''
    reservationId: 'uuid-456',     // ID rezerwacji lub ''
    resourceId: 'uuid-123',        // ID zasobu
    properties: {}                 // dodatkowe właściwości z Resources
}
```

### StemElementData (w State.stemElementMap)

```javascript
// Struktura przechowywana w State.stemElementMap[elKey]:
{
    direction: 'WAW1',             // główny kierunek (simplified)
    allDirections: ['WAW1'],       // wszystkie kierunki
    assigned: true,                 // czy ma aktywną rezerwację
    startTime: '06:00',            // czas rozpoczęcia (HH:MM) lub null
    endTime: '18:00',              // czas zakończenia (HH:MM) lub null
    userLogin: 'jkowalski',        // login użytkownika
    reservationId: 'uuid-456',     // ID rezerwacji
    chuteLabel: 'CH-01'            // oryginalny label STEM
}
```

### Epoch ms → czas lokalny

STEM zwraca `startTime` i `endTime` jako epoch milliseconds. Konwersja:

```javascript
function epochMsToTime(ms) {
    if (!ms) return null;
    const d = new Date(ms);
    return d.toLocaleTimeString('pl-PL', { hour: '2-digit', minute: '2-digit' });
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Site code propagation to GraphQL queries

*For any* configured site code string (CONFIG.warehouseId), all STEM GraphQL queries (both Reservations and Resources) should include that string as the `nodeId` variable in the query variables object.

**Validates: Requirements 2.1, 3.1, 8.3**

### Property 2: GraphQL request includes CSRF token in headers

*For any* CSRF token string obtained from `/csrfToken`, the subsequent GraphQL POST request should include the header `anti-csrftoken-a2z` with that exact token value, and `Content-Type: application/json`.

**Validates: Requirements 2.2**

### Property 3: Reservation normalization produces all required fields

*For any* valid GraphQL reservation object (containing `reservationId`, `stackingFilters`, `startTime`, `endTime`, `userLogin`, `resources`), the normalized output should contain: `chuteLabel` (from `resources[0].label`), `direction` (simplified first stacking filter), `allDirections` (all simplified stacking filters), `startTime`, `endTime`, and `userLogin`.

**Validates: Requirements 2.3**

### Property 4: Direction simplification via simplifyStackingFilter

*For any* stacking filter string from a reservation, the direction label stored in the merged data should equal the result of `simplifyStackingFilter()` applied to that string. This is a round-trip-like property: the stored direction must be the canonical simplified form.

**Validates: Requirements 2.4**

### Property 5: Resource normalization produces required fields

*For any* valid GraphQL resource object (containing `resourceId`, `label`, `resourceType`, `properties`), the normalized output should contain at minimum: `label`, `resourceType`, and `properties` (as a key-value map).

**Validates: Requirements 3.3**

### Property 6: Merge completeness — union of reservations and resources

*For any* set of reservations R and resources S, the merged chute map should satisfy: (a) every chute label appearing in R is present in the merged map with `assigned: true`, (b) every chute label appearing in S but not in R is present with `assigned: false`, (c) the total count of entries in the merged map equals the count of unique chute labels across R ∪ S.

**Validates: Requirements 3.4**

### Property 7: Element mapping completeness

*For any* merged chute map and any MatchIndex state, the resulting `stemElementMap` should contain an entry for every element key returned by `MatchIndex.getMatching(chuteLabel)` for each chute in the merged map, and should contain no entries for element keys that were not returned by any `getMatching()` call.

**Validates: Requirements 4.4, 4.5**

### Property 8: stemElementMap entries contain all required fields

*For any* entry in `stemElementMap`, the object should contain all required fields: `direction` (string), `allDirections` (array of strings), `assigned` (boolean), `startTime` (string or null), `endTime` (string or null), `userLogin` (string), and `chuteLabel` (string).

**Validates: Requirements 4.2**

### Property 9: Badge content reflects assigned/unassigned status

*For any* STEM element data entry, if `assigned` is true then the badge text should contain the simplified direction label; if `assigned` is false then the badge text should contain the unassigned indicator (e.g., "⊘").

**Validates: Requirements 5.1, 5.4**

### Property 10: Badge visibility conditions

*For any* map element with STEM data, the STEM badge should be rendered if and only if all of the following conditions hold: element width ≥ 60, element height ≥ 28, element is not highlighted (isHL is false), element is not dimmed, element is not search-dimmed, and focus mode is not active for that element.

**Validates: Requirements 5.5, 5.6, 5.7**

### Property 11: Loading flag invariant

*For any* STEM fetch cycle, `State.stemLoading` should be `true` from the moment `fetchData()` begins execution until it completes (success or failure), and `false` at all other times.

**Validates: Requirements 6.6**

### Property 12: Tooltip content reflects assigned/unassigned status

*For any* STEM element data entry displayed in a tooltip, if `assigned` is true then the tooltip lines should include: the direction label, the time range (startTime → endTime), and the userLogin; if `assigned` is false then the tooltip should include an unassigned indicator text.

**Validates: Requirements 7.1, 7.3**

### Property 13: stemEnabled kill switch

*For any* state where `CONFIG.data.stemEnabled` is `false`, the STEM module should not initiate any GraphQL requests, should not populate `stemElementMap`, and should not render any STEM badges or tooltip sections.

**Validates: Requirements 8.2**

## Error Handling

### Strategia obsługi błędów

Moduł STEM stosuje defensywną obsługę błędów — żaden błąd STEM nie powinien wpływać na działanie pozostałych źródeł danych (SSP, YMS, Vista, FMC).

### 1. Błędy CSRF token

| Warunek | Akcja |
|---------|-------|
| HTTP 401/403 z `/csrfToken` | `console.warn('[ShipMap:STEM] Auth failed')`, skip cyklu, `stemLoading = false` |
| Network error (fetch rejected) | `console.error('[ShipMap:STEM] CSRF fetch failed')`, skip cyklu, retry przy następnym refresh |
| Pusty response | Traktuj jako błąd, skip cyklu |

### 2. Błędy GraphQL

| Warunek | Akcja |
|---------|-------|
| `errors` w JSON response | `console.warn('[ShipMap:STEM] GraphQL errors:', messages)`, traktuj response jako pusty |
| HTTP 5xx | `console.error('[ShipMap:STEM] Server error')`, skip cyklu |
| Timeout (30s AbortController) | `console.warn('[ShipMap:STEM] Timeout')`, skip cyklu |
| JSON parse error | `console.error('[ShipMap:STEM] Invalid JSON')`, skip cyklu |

### 3. Błędy merge/mapping

| Warunek | Akcja |
|---------|-------|
| Resources query fails, Reservations OK | Fallback: użyj tylko Reservations, `console.warn` |
| Reservations query fails, Resources OK | Fallback: wszystkie chuty jako unassigned |
| Oba query fail | Skip cyklu, zachowaj poprzedni `stemElementMap` |
| MatchIndex.getMatching rzuca wyjątek | `silentCatch('STEM-match', ...)`, skip tego chute'a |

### 4. Wzorzec try/catch w fetchData

```javascript
async fetchData() {
    if (State.stemLoading) return;  // prevent concurrent
    State.stemLoading = true;
    try {
        if (!this._csrfToken) await this._fetchCsrf();
        const [reservations, resources] = await Promise.allSettled([
            this._gql(RESERVATIONS_QUERY, { nodeId: CONFIG.warehouseId }),
            this._gql(RESOURCES_QUERY, { nodeId: CONFIG.warehouseId, resourceType: 'CHUTE' }),
        ]);
        // ... merge, match, update State
    } catch (err) {
        console.error('[ShipMap:STEM]', err.message);
    } finally {
        State.stemLoading = false;
    }
}
```

Użycie `Promise.allSettled` zamiast `Promise.all` pozwala na graceful degradation — jeśli jedno query się nie powiedzie, drugie nadal dostarcza dane.

### 5. CSRF token retry

Jeśli GraphQL zwróci 403 i mamy cached CSRF token — wyczyść token i spróbuj ponownie (max 1 retry), analogicznie do wzorca w `VISTA.fetchData()`:

```javascript
if (err.message?.includes('403') && this._csrfToken && retryCount < 1) {
    this._csrfToken = null;
    return this.fetchData(retryCount + 1);
}
```

## Testing Strategy

### Podejście dualne: unit tests + property-based tests

Moduł STEM wymaga dwóch komplementarnych strategii testowania:

1. **Unit tests** — konkretne przykłady, edge cases, integracja komponentów
2. **Property-based tests** — uniwersalne właściwości na losowych danych

### Biblioteka PBT

**fast-check** — standardowa biblioteka property-based testing dla JavaScript/TypeScript.

```
npm install --save-dev fast-check
```

Userscript nie ma systemu budowania (to plain JS w Tampermonkey), więc testy będą w osobnym katalogu z importami funkcji wyekstrahowanych do testowania.

### Konfiguracja PBT

- Minimum **100 iteracji** na test (`{ numRuns: 100 }`)
- Każdy test property oznaczony komentarzem: `// Feature: stem-chute-enrichment, Property N: <opis>`

### Ekstrakcja funkcji do testowania

Ponieważ userscript to monolityczny plik, funkcje logiki biznesowej STEM (normalizacja, merge, badge content) powinny być wyekstrahowane jako pure functions testowalne w izolacji:

```javascript
// Testowalne pure functions:
function normalizeReservation(raw) { ... }
function normalizeResource(raw) { ... }
function mergeReservationsAndResources(reservations, resources) { ... }
function stemBadgeContent(stemData) { ... }
function stemBadgeVisible(el, isHL, dimmed, searchDimmed, focusData) { ... }
function stemTooltipLines(stemData) { ... }
```

### Unit tests — zakres

| Obszar | Testy |
|--------|-------|
| `normalizeReservation()` | Pełna rezerwacja, brak resources, puste stackingFilters, null fields |
| `normalizeResource()` | Pełny resource, puste properties, brak label |
| `mergeReservationsAndResources()` | Oba puste, tylko reservations, tylko resources, overlap, disjoint |
| `stemBadgeContent()` | assigned z jednym kierunkiem, assigned z wieloma, unassigned |
| `stemBadgeVisible()` | Wszystkie warunki spełnione, za mały element, highlight aktywny, focus aktywny |
| `stemTooltipLines()` | assigned z pełnymi danymi, unassigned, brak czasu, brak loginu |
| `epochMsToTime()` | Poprawny epoch, null, 0, ujemny |
| CONFIG defaults | stemRefreshInterval=120000, stemEnabled=true, stemGraphqlUrl='/graphql' |
| CSRF retry | 403 → retry z nowym tokenem, max 1 retry |
| Error handling | Network error, timeout, GraphQL errors, JSON parse error |

### Property-based tests — mapowanie

| Property | Test | Tag |
|----------|------|-----|
| Property 1 | Generuj losowe site codes, sprawdź że nodeId w variables == site code | `// Feature: stem-chute-enrichment, Property 1: Site code propagation to GraphQL queries` |
| Property 2 | Generuj losowe CSRF tokeny, sprawdź że header zawiera token | `// Feature: stem-chute-enrichment, Property 2: GraphQL request includes CSRF token in headers` |
| Property 3 | Generuj losowe obiekty rezerwacji, sprawdź że output ma wymagane pola | `// Feature: stem-chute-enrichment, Property 3: Reservation normalization produces all required fields` |
| Property 4 | Generuj losowe stackingFilter stringi, sprawdź że direction == simplifyStackingFilter(input) | `// Feature: stem-chute-enrichment, Property 4: Direction simplification via simplifyStackingFilter` |
| Property 5 | Generuj losowe obiekty resource, sprawdź wymagane pola w output | `// Feature: stem-chute-enrichment, Property 5: Resource normalization produces required fields` |
| Property 6 | Generuj losowe zestawy reservations + resources, sprawdź union completeness i assigned flags | `// Feature: stem-chute-enrichment, Property 6: Merge completeness — union of reservations and resources` |
| Property 7 | Generuj losowe merged maps + mock MatchIndex, sprawdź stemElementMap keys | `// Feature: stem-chute-enrichment, Property 7: Element mapping completeness` |
| Property 8 | Generuj losowe stemElementMap entries, sprawdź obecność wymaganych pól | `// Feature: stem-chute-enrichment, Property 8: stemElementMap entries contain all required fields` |
| Property 9 | Generuj losowe stemData z assigned=true/false, sprawdź badge content | `// Feature: stem-chute-enrichment, Property 9: Badge content reflects assigned/unassigned status` |
| Property 10 | Generuj losowe kombinacje (w, h, isHL, dimmed, searchDimmed, focusData), sprawdź visibility | `// Feature: stem-chute-enrichment, Property 10: Badge visibility conditions` |
| Property 11 | Generuj losowe scenariusze fetch (success/failure), sprawdź stemLoading flag | `// Feature: stem-chute-enrichment, Property 11: Loading flag invariant` |
| Property 12 | Generuj losowe stemData, sprawdź tooltip lines content | `// Feature: stem-chute-enrichment, Property 12: Tooltip content reflects assigned/unassigned status` |
| Property 13 | Generuj losowe stany z stemEnabled=false, sprawdź brak fetch/render | `// Feature: stem-chute-enrichment, Property 13: stemEnabled kill switch` |

### Strategia generatorów (fast-check)

```javascript
import fc from 'fast-check';

// Generator losowej rezerwacji GraphQL
const reservationArb = fc.record({
    reservationId: fc.uuid(),
    stackingFilters: fc.array(fc.string({ minLength: 0, maxLength: 30 }), { maxLength: 5 }),
    startTime: fc.option(fc.integer({ min: 0, max: 2000000000000 })),
    endTime: fc.option(fc.integer({ min: 0, max: 2000000000000 })),
    userLogin: fc.string({ minLength: 1, maxLength: 20 }),
    resources: fc.array(fc.record({
        resourceId: fc.uuid(),
        label: fc.string({ minLength: 1, maxLength: 20 }),
        resourceType: fc.constantFrom('CHUTE', 'LANE', 'STACKING_AREA'),
    }), { minLength: 0, maxLength: 3 }),
});

// Generator losowego resource GraphQL
const resourceArb = fc.record({
    resourceId: fc.uuid(),
    label: fc.string({ minLength: 1, maxLength: 20 }),
    resourceType: fc.constant('CHUTE'),
    properties: fc.array(fc.record({
        key: fc.string({ minLength: 1, maxLength: 15 }),
        value: fc.string({ maxLength: 50 }),
    }), { maxLength: 5 }),
});

// Generator losowego elementu mapy
const elementArb = fc.record({
    id: fc.uuid(),
    name: fc.string({ minLength: 1, maxLength: 20 }),
    type: fc.constantFrom('chute', 'stage', 'dockDoor'),
    w: fc.integer({ min: 10, max: 200 }),
    h: fc.integer({ min: 10, max: 200 }),
    x: fc.integer({ min: 0, max: 1000 }),
    y: fc.integer({ min: 0, max: 1000 }),
});

// Generator losowego stemElementData
const stemElementDataArb = fc.record({
    direction: fc.string({ maxLength: 20 }),
    allDirections: fc.array(fc.string({ maxLength: 20 }), { maxLength: 5 }),
    assigned: fc.boolean(),
    startTime: fc.option(fc.string({ maxLength: 10 })),
    endTime: fc.option(fc.string({ maxLength: 10 })),
    userLogin: fc.string({ maxLength: 20 }),
    chuteLabel: fc.string({ minLength: 1, maxLength: 20 }),
});
```

### Struktura plików testowych

```
tests/
└── stem-chute-enrichment/
    ├── stem-logic.js           # wyekstrahowane pure functions
    ├── test-unit.js            # unit tests
    └── test-properties.js      # property-based tests (fast-check)
```
