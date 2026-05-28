# Design Document — CAR Standalone Migration

## Overview

Migracja Chute Auto-Reassign (CAR) z Tampermonkey userscriptu hostowanego na stronie Foresight (`sort-eu.aka.amazon.com/foresight/`) do samodzielnej aplikacji HTML na Amazon Drive (`drive.corp.amazon.com`). Architektura oparta na sprawdzonym wzorcu WatchSorter 2.0 / Direction Advisory Simulator (DAS).

### Kluczowe decyzje projektowe

1. **Single HTML file z inline JS/CSS** — identycznie jak DAS, cały kod w jednym pliku HTML. Brak zewnętrznych zależności.
2. **Tampermonkey bridge na `drive.corp.amazon.com`** — nowy userscript `car-bridge.user.js` obsługujący GM_xmlhttpRequest i GM_setValue/GM_getValue.
3. **Zachowanie wszystkich ~30 modułów IIFE** — moduły biznesowe (RuleEngine, ProposalEngine, AutoDetector itd.) pozostają bez zmian. Jedynie warstwa I/O (HTTP requests, storage) jest zamieniana na bridge calls.
4. **Kompatybilność wsteczna storage** — te same klucze `car_*` w GM_setValue, dane czytelne zarówno przez stary skrypt jak i nową aplikację.

### Scope migracji

| Warstwa | Zmiana | Opis |
|---------|--------|------|
| HTTP I/O | **Duża** | Wszystkie `GM_xmlhttpRequest` i `unsafeWindow.fetch` → `window.__CAR_BRIDGE_REQUEST__()` |
| Storage I/O | **Duża** | Wszystkie `GM_setValue`/`GM_getValue` → `window.__CAR_STORAGE_GET/SET__()` |
| CSS injection | **Średnia** | `GM_addStyle()` → inline `<style>` w HTML |
| Business logic | **Brak** | RuleEngine, ProposalEngine, AutoDetector, ReasoningEngine, etc. — bez zmian |
| UI rendering | **Minimalna** | DashboardView, CanvasRenderer, OverlayUI, SFPanel, FreeChutePanel — bez zmian w logice, jedynie mount point |
| Initialization | **Średnia** | Nowy flow: HTML load → bridge detection → init modules |

## Architecture

### Diagram komponentów

```mermaid
graph TB
    subgraph "Amazon Drive (drive.corp.amazon.com)"
        HTML["CAR Standalone HTML<br/>index.html"]
        
        subgraph "Bridge Layer (inline JS)"
            BridgeClient["BridgeClient<br/>window.__CAR_BRIDGE_*__"]
            StorageProxy["StorageProxy<br/>async GM_getValue/setValue"]
            HttpProxy["HttpProxy<br/>async GM_xmlhttpRequest"]
        end
        
        subgraph "Data Providers (inline JS)"
            FP["ForesightProvider"]
            SP["StemProvider"]
            VP["VinyaasProvider"]
            GP["GrafanaProvider"]
            ViP["VistaProvider"]
            SSPP["SSPProvider"]
            QSP["QuickSightProvider"]
        end
        
        subgraph "Core Logic (inline JS, unchanged)"
            RE["RuleEngine"]
            PE["ProposalEngine"]
            AD["AutoDetector"]
            AE["ActionExecutor"]
            ML["MainLoop"]
            DM["DataMerger"]
            CLG["ChangeLimitGuard"]
            SM["SnapshotManager"]
            SIL["SingleInstanceLock"]
            RsnE["ReasoningEngine"]
            PR["ProposalReasoning"]
            DistM["DistanceManager"]
            CA["ClusterAnalyzer"]
            CV["ContainerValidator"]
            VA["VolumeAnalyzer"]
        end
        
        subgraph "UI Components (inline JS, unchanged)"
            OUI["OverlayUI"]
            DV["DashboardView"]
            CR["CanvasRenderer"]
            TM["TooltipManager"]
            SFP["SFPanel"]
            FCP["FreeChutePanel"]
        end
        
        subgraph "State (inline JS)"
            SS["StateStore<br/>(via StorageProxy)"]
        end
    end
    
    subgraph "Tampermonkey Bridge (car-bridge.user.js)"
        Bridge["CAR Bridge<br/>GM_xmlhttpRequest<br/>GM_setValue/GM_getValue"]
    end
    
    subgraph "External APIs"
        STEM["stem-eu.corp.amazon.com"]
        FORE["sort-eu.aka.amazon.com"]
        VIN["vinyaas-ui-eu.amazon.com"]
        GRAF["grafana-prod...amazon.dev"]
        VISTA["trans-logistics-eu.amazon.com"]
        QS["us-east-1.quicksight.aws.amazon.com"]
        GH["raw.githubusercontent.com"]
    end
    
    HTML --> BridgeClient
    BridgeClient --> StorageProxy
    BridgeClient --> HttpProxy
    
    FP --> HttpProxy
    SP --> HttpProxy
    VP --> HttpProxy
    GP --> HttpProxy
    ViP --> HttpProxy
    SSPP --> HttpProxy
    QSP --> HttpProxy
    
    SS --> StorageProxy
    DistM --> StorageProxy
    CA --> StorageProxy
    CV --> StorageProxy
    VA --> StorageProxy
    
    HttpProxy -.->|postMessage| Bridge
    StorageProxy -.->|postMessage| Bridge
    Bridge --> STEM
    Bridge --> FORE
    Bridge --> VIN
    Bridge --> GRAF
    Bridge --> VISTA
    Bridge --> QS
    Bridge --> GH
```

### Diagram sekwencji — Bridge Communication

```mermaid
sequenceDiagram
    participant App as CAR Standalone HTML
    participant BC as BridgeClient (window API)
    participant Bridge as car-bridge.user.js
    participant API as External API

    Note over App,Bridge: 1. Initialization
    Bridge->>App: window.__CAR_BRIDGE_REGISTER__(handler)
    App->>App: _setStatus('connected')
    
    Note over App,API: 2. HTTP Request
    App->>BC: __CAR_BRIDGE_REQUEST__('POST', url, {headers, body})
    BC->>Bridge: handler('http', {method, url, headers, body})
    Bridge->>API: GM_xmlhttpRequest({method, url, ...})
    API-->>Bridge: HTTP Response
    Bridge-->>BC: {status, responseText, headers}
    BC-->>App: Promise resolves with response
    
    Note over App,Bridge: 3. Storage Read
    App->>BC: __CAR_STORAGE_GET__('car_rules')
    BC->>Bridge: handler('storage_get', {key: 'car_rules'})
    Bridge->>Bridge: GM_getValue('car_rules', null)
    Bridge-->>BC: stored value
    BC-->>App: Promise resolves with value
    
    Note over App,Bridge: 4. Storage Write
    App->>BC: __CAR_STORAGE_SET__('car_rules', data)
    BC->>Bridge: handler('storage_set', {key, value})
    Bridge->>Bridge: GM_setValue('car_rules', data)
    Bridge-->>BC: true
    BC-->>App: Promise resolves
```

### Porównanie z wzorcem DAS

| Aspekt | DAS Bridge | CAR Bridge |
|--------|-----------|------------|
| Match domain | `drive.corp.amazon.com` | `drive.corp.amazon.com` |
| Registration | `window.__DAS_BRIDGE_REGISTER__` | `window.__CAR_BRIDGE_REGISTER__` |
| Data push | `window.__DAS_MCP_CALL__` | Nie używane (CAR sam fetchuje) |
| Data request | `window.__DAS_MCP_REQUEST__` | `window.__CAR_BRIDGE_REQUEST__` |
| Storage | Brak (DAS nie persystuje) | `window.__CAR_STORAGE_GET/SET__` |
| Connected APIs | 6 domen | 7 domen |
| Mutations | Brak (DAS read-only) | Tak (STEM add/remove reservations) |

## Components and Interfaces

### 1. CAR Bridge Userscript (`tampermonkey/car-bridge.user.js`)

Tampermonkey userscript matchujący `drive.corp.amazon.com`. Odpowiada za:
- Proxy HTTP requests via `GM_xmlhttpRequest`
- Proxy storage via `GM_setValue`/`GM_getValue`
- Rejestrację w standalone app via `window.__CAR_BRIDGE_REGISTER__`

```javascript
// Bridge handler interface
async function bridgeHandler(type, payload) {
  // type: 'http' | 'storage_get' | 'storage_set'
  switch (type) {
    case 'http':
      // payload: { method, url, headers, body, timeout }
      // returns: { status, responseText, responseHeaders }
      return gmFetch(payload);
    
    case 'storage_get':
      // payload: { key }
      // returns: stored value (string | null)
      return GM_getValue(payload.key, null);
    
    case 'storage_set':
      // payload: { key, value }
      GM_setValue(payload.key, payload.value);
      return true;
  }
}
```

**@connect domains:**
- `stem-eu.corp.amazon.com`
- `sort-eu.aka.amazon.com`
- `vinyaas-ui-eu.amazon.com`
- `trans-logistics-eu.amazon.com`
- `us-east-1.quicksight.aws.amazon.com`
- `grafana-prod.prod.eu-west-1.grafana.insights.aft.amazon.dev`
- `raw.githubusercontent.com`

### 2. BridgeClient (inline w HTML)

Moduł kliencki w standalone app. Rejestruje globalne API na `window` i zarządza komunikacją z bridge.

```javascript
// Public API exposed on window
window.__CAR_BRIDGE_REGISTER__(handler)  // Bridge calls this to register
window.__CAR_BRIDGE_REQUEST__(method, url, options)  // App calls for HTTP
window.__CAR_STORAGE_GET__(key)          // App calls for storage read
window.__CAR_STORAGE_SET__(key, value)   // App calls for storage write
```

**Interfejs BridgeClient:**

| Metoda | Parametry | Zwraca | Opis |
|--------|-----------|--------|------|
| `initBridge()` | — | void | Rejestruje globalne API na window |
| `getBridgeStatus()` | — | `'connected' \| 'disconnected' \| 'error'` | Status połączenia |
| `onBridgeStatusChange(fn)` | callback | unsubscribe fn | Listener zmian statusu |
| `httpRequest(opts)` | `{method, url, headers, body, timeout}` | `Promise<{status, responseText}>` | HTTP via bridge |
| `storageGet(key)` | string | `Promise<any>` | Odczyt z GM storage |
| `storageSet(key, value)` | string, any | `Promise<void>` | Zapis do GM storage |

### 3. Moduły wymagające modyfikacji (I/O layer)

Poniższe moduły zawierają bezpośrednie wywołania `GM_xmlhttpRequest` lub `GM_setValue`/`GM_getValue` i wymagają zamiany na bridge calls:

| Moduł | Linie | GM_xmlhttpRequest | GM_setValue/getValue | Zmiana |
|-------|-------|-------------------|---------------------|--------|
| ForesightAPI | 40-218 | ❌ (używa `unsafeWindow.fetch`) | ❌ | `fetch` → `BridgeClient.httpRequest` |
| StemClient | 222-419 | ✅ (via `gmReq`) | ❌ | `gmReq` → `BridgeClient.httpRequest` |
| StateStore | 423-445 | ❌ | ✅ (`ld`/`sv` helpers) | `ld`/`sv` → `BridgeClient.storageGet/Set` |
| DistanceManager | 785-935 | ❌ | ✅ (cache) | `GM_getValue/setValue` → `BridgeClient.storageGet/Set` |
| ClusterAnalyzer | 939-1050 | ❌ | ✅ (threshold) | `GM_getValue/setValue` → `BridgeClient.storageGet/Set` |
| ContainerValidator | 1054-1171 | ❌ | ✅ (identifiers) | `GM_getValue/setValue` → `BridgeClient.storageGet/Set` |
| VolumeAnalyzer | 1175-1233 | ❌ | ✅ (threshold) | `GM_getValue/setValue` → `BridgeClient.storageGet/Set` |
| AutoDetector | 1655-1970 | ❌ | ✅ (settings) | `GM_getValue/setValue` → `BridgeClient.storageGet/Set` |
| OverlayUI | 1974-2582 | ❌ | ✅ (show_clusters, viz_mode) | `GM_getValue/setValue` → `BridgeClient.storageGet/Set` |
| CanvasRenderer | 3210-3457 | ❌ | ✅ (viewport) | `GM_getValue/setValue` → `BridgeClient.storageGet/Set` |
| VinyaasProvider | 2679-2759 | ✅ (via `_gmReq`) | ❌ | `_gmReq` → `BridgeClient.httpRequest` |
| GrafanaProvider | 2763-2919 | ✅ (via `_gmReq`) | ❌ | `_gmReq` → `BridgeClient.httpRequest` |
| VistaProvider | 2923-3032 | ✅ (via `_gmReq`) | ❌ | `_gmReq` → `BridgeClient.httpRequest` |
| SSPProvider | 3036-3107 | ✅ (via `_gmReq`) | ❌ | `_gmReq` → `BridgeClient.httpRequest` |
| QuickSightProvider | 3111-3208 | ✅ (via `_gmReq`) | ❌ | `_gmReq` → `BridgeClient.httpRequest` |
| _loadShipmapAndStartViz | 4266-4316 | ✅ | ✅ (cache) | Oba → bridge calls |

### 4. Moduły BEZ zmian (pure logic)

Te moduły nie mają żadnych wywołań GM_* i pozostają identyczne:

- **RuleEngine** — evaluacja reguł, CRUD
- **ProposalEngine** — generowanie, scoring, zarządzanie propozycjami
- **AutoDetector** — detekcja scenariuszy (po zamianie storage w init)
- **ActionExecutor** — wykonywanie akcji STEM (deleguje do StemClient)
- **MainLoop** — orkiestracja cykli (deleguje do providerów)
- **ChangeLimitGuard** — limity zmian per cykl
- **SnapshotManager** — snapshoty (deleguje do StateStore)
- **ReasoningEngine** — generowanie reasoning text
- **ProposalReasoning** — pełne justification text
- **DataMerger** — merge danych z providerów
- **DashboardView** — rendering kolumnowy
- **TooltipManager** — tooltips na canvas
- **SFPanel** — sidebar stacking filters
- **FreeChutePanel** — modal wolnych chutów

### 5. Standalone HTML Structure

```html
<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Chute Auto-Reassign — KTW3</title>
  <style>
    /* All CSS inline — OverlayUI styles, DashboardView styles, 
       CanvasRenderer styles, SFPanel styles, FreeChutePanel styles,
       dark mode support */
  </style>
</head>
<body>
  <div id="car-app">
    <div id="car-status-bar">
      <!-- Bridge connection status, view switcher -->
    </div>
    <div id="car-main">
      <!-- Mount point for DashboardView / CanvasRenderer -->
    </div>
  </div>
  <script>
    // === BridgeClient module ===
    // === All CAR modules (IIFE pattern preserved) ===
    // === Initialization ===
  </script>
</body>
</html>
```

### 6. Initialization Flow

```mermaid
sequenceDiagram
    participant HTML as CAR HTML
    participant BC as BridgeClient
    participant Bridge as car-bridge.user.js
    participant Modules as CAR Modules

    HTML->>BC: initBridge()
    BC->>BC: Register window.__CAR_BRIDGE_*__ APIs
    BC->>BC: Start 30s bridge detection timeout
    
    Bridge->>BC: window.__CAR_BRIDGE_REGISTER__(handler)
    BC->>BC: _setStatus('connected')
    BC->>HTML: bridgeStatusChange('connected')
    
    HTML->>Modules: initAfterBridge()
    Note over Modules: StateStore.init() — async load all keys
    Note over Modules: SingleInstanceLock.acquireLock()
    Note over Modules: DistanceManager._restore()
    Note over Modules: ClusterAnalyzer._restore()
    Note over Modules: ContainerValidator._restore()
    Note over Modules: VolumeAnalyzer._restore()
    Note over Modules: AutoDetector._restore()
    
    HTML->>Modules: initUI(vizMode)
    alt vizMode === 'map'
        Modules->>Modules: OverlayUI.init()
        Modules->>Modules: _loadShipmapAndStartViz()
    else vizMode === 'dashboard'
        Modules->>Modules: DashboardView.init()
        Modules->>Modules: OverlayUI.init()
    else vizMode === 'monitor'
        Modules->>Modules: OverlayUI.init()
    end
```

**Kluczowa zmiana vs oryginał:** Inicjalizacja jest teraz **asynchroniczna** — musimy poczekać na bridge connection i async storage reads zanim uruchomimy moduły. W oryginale `GM_getValue` jest synchroniczne, w bridge jest async.

### 7. Async Storage Adapter

Największa zmiana architekturalna: `GM_getValue` jest synchroniczne, ale bridge communication jest asynchroniczne. Rozwiązanie:

1. **Eager loading** — przy starcie aplikacji (po bridge connect) ładujemy WSZYSTKIE 14+ kluczy storage do in-memory cache
2. **Synchronous reads** — `StateStore.getRules()` etc. czytają z cache (synchronicznie)
3. **Async writes** — `StateStore.setRules()` etc. zapisują do cache I wysyłają async do bridge (fire-and-forget z retry)

```javascript
const StorageCache = {
  _cache: new Map(),
  
  // Called once after bridge connects — loads all keys
  async init() {
    const keys = [
      'car_rules', 'car_audit_log', 'car_snapshots', 'car_settings',
      'car_lock_info', 'car_proposals', 'car_rejected_cooldowns',
      'car_distance_data', 'car_cluster_threshold', 'car_commercial_identifiers',
      'car_low_volume_threshold', 'car_autodetect_settings',
      'car_viz_viewport', 'car_viz_mode', 'car_show_clusters',
      'car_shipmap_data_v2'
    ];
    for (const key of keys) {
      const val = await BridgeClient.storageGet(key);
      this._cache.set(key, val);
    }
  },
  
  // Synchronous read from cache
  get(key, fallback) {
    const val = this._cache.get(key);
    return val !== null && val !== undefined ? val : fallback;
  },
  
  // Write to cache + async persist
  set(key, value) {
    this._cache.set(key, value);
    BridgeClient.storageSet(key, value).catch(err => {
      console.error('[CAR] Storage persist failed:', key, err);
    });
  }
};
```

To pozwala zachować synchroniczny interfejs `StateStore` i wszystkich modułów korzystających z `GM_getValue` bez zmiany ich logiki.


## Data Models

### Bridge Message Protocol

Komunikacja między standalone app a bridge odbywa się przez wywołania funkcji na `window` (nie postMessage). Bridge rejestruje handler, app wywołuje handler bezpośrednio.

#### HTTP Request

```typescript
// Request (App → Bridge)
interface BridgeHttpRequest {
  method: 'GET' | 'POST' | 'PUT' | 'DELETE';
  url: string;
  headers?: Record<string, string>;
  body?: string | null;
  timeout?: number;  // ms, default 30000
}

// Response (Bridge → App)
interface BridgeHttpResponse {
  status: number;
  responseText: string;
  responseHeaders?: string;
}
```

#### Storage Operations

```typescript
// Storage Get (App → Bridge)
interface StorageGetRequest {
  key: string;
}
// Returns: string | null

// Storage Set (App → Bridge)
interface StorageSetRequest {
  key: string;
  value: string;
}
// Returns: true
```

### Storage Keys (backward compatible)

Wszystkie klucze zachowują format oryginalnego skryptu:

| Key | Typ wartości | Moduł | Opis |
|-----|-------------|-------|------|
| `car_rules` | `Rule[]` (JSON) | StateStore | Reguły użytkownika |
| `car_audit_log` | `AuditEntry[]` (JSON) | StateStore | Log audytu |
| `car_snapshots` | `Snapshot[]` (JSON) | StateStore | Snapshoty STEM (max 5) |
| `car_settings` | `Settings` (JSON) | StateStore | Ustawienia (mode, interval, limits) |
| `car_lock_info` | `LockInfo` (JSON) | SingleInstanceLock | Blokada instancji |
| `car_proposals` | `Proposal[]` (JSON) | StateStore | Aktywne propozycje |
| `car_rejected_cooldowns` | `Cooldown[]` (JSON) | StateStore | Cooldowny odrzuconych |
| `car_distance_data` | `DistanceData` (JSON) | DistanceManager | Cache dystansów gate→chute |
| `car_cluster_threshold` | `string` (number) | ClusterAnalyzer | Próg clusteringu |
| `car_commercial_identifiers` | `string[]` (JSON) | ContainerValidator | Identyfikatory commercial |
| `car_low_volume_threshold` | `string` (number) | VolumeAnalyzer | Próg low volume |
| `car_autodetect_settings` | `AutoDetectSettings` (JSON) | AutoDetector | Ustawienia auto-detekcji |
| `car_shipmap_data_v2` | `ShipmapElement[]` (JSON) | ChuteVisualizer | Cache shipmap |
| `car_viz_viewport` | `{z,x,y}` (JSON) | CanvasRenderer | Viewport canvas |
| `car_viz_mode` | `string` | OverlayUI | Tryb widoku: 'map' / 'monitor' / 'dashboard' |
| `car_show_clusters` | `boolean` | CanvasRenderer | Pokaż cluster highlights |

### Merged Chute Model (DataMerger output, unchanged)

```typescript
interface MergedChute {
  name: string;           // Chute label (e.g. "F-A-001")
  category: string;       // 'F-A' | 'F-B' | 'F-C' | 'BOX' | 'BAG' | 'GATE'
  x: number; y: number;   // Shipmap coordinates
  w: number; h: number;   // Shipmap dimensions
  
  // From Foresight
  wipCount: number | null;
  capacityPct: number | null;
  wipLevel: 'low' | 'medium' | 'high' | null;
  foresightSFs: string[];
  divertStatus: string | null;
  
  // From STEM
  stemDirection: string | null;
  stemResourceId: string | null;
  stemReservationId: string | null;
  
  // From Vinyaas
  vinyaasType: string | null;
  
  // From Vista
  containerCount: number | null;
  
  // From Grafana
  recircCount: number | null;
  
  // From DistanceManager
  distanceFromGate: number | null;
  
  // Computed
  hasProposal: boolean;
  proposalId: string | null;
}
```

### Bridge Connection States

```mermaid
stateDiagram-v2
    [*] --> Disconnected: App loads
    Disconnected --> Connected: Bridge registers handler
    Connected --> Error: Request fails
    Error --> Connected: Request succeeds
    Connected --> Disconnected: Bridge unregisters
    Disconnected --> Timeout: 30s without bridge
    Timeout --> Disconnected: User action / retry
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: HTTP request round-trip fidelity

*For any* valid HTTP request configuration (method, URL, headers, body), when the BridgeClient sends it through the bridge handler, the bridge SHALL forward all fields to GM_xmlhttpRequest unchanged, and the response (status, responseText) SHALL be returned to the caller without modification.

**Validates: Requirements 2.2, 2.3**

### Property 2: Storage round-trip preservation

*For any* storage key (string) and value (JSON-serializable object), calling `storageSet(key, JSON.stringify(value))` followed by `storageGet(key)` through the bridge SHALL return the exact same string, and `JSON.parse()` of the result SHALL produce an object deeply equal to the original value.

**Validates: Requirements 3.1, 3.2, 3.3, 5.5, 11.3, 16.2**

### Property 3: Provider failure preserves stale data

*For any* Data Provider (Foresight, STEM, Vinyaas, Grafana, Vista, SSP, QuickSight), if the provider has previously fetched data successfully and a subsequent fetch fails (network error, timeout, HTTP error), the provider SHALL retain its previously fetched data and not clear or corrupt it.

**Validates: Requirements 7.8, 15.2**

### Property 4: Bridge request timeout enforcement

*For any* HTTP request sent through the BridgeClient, if the bridge handler does not respond within 30 seconds, the request Promise SHALL reject with a timeout error, regardless of the request method, URL, or payload.

**Validates: Requirements 10.5**

### Property 5: Concurrent bridge requests independence

*For any* set of N concurrent HTTP requests (2 ≤ N ≤ 10) sent through the BridgeClient, each request SHALL resolve or reject independently — the resolution of one request SHALL not block, delay, or affect the resolution of any other concurrent request.

**Validates: Requirements 10.6**

### Property 6: DataMerger merge completeness

*For any* combination of provider data (Foresight chutes, STEM reservations, Vinyaas config, Grafana recirc, Vista containers, SSP gates) and shipmap elements, `DataMerger.merge()` SHALL produce a Map where every shipmap element with a matching chute label has fields populated from all available data sources that contain data for that chute.

**Validates: Requirements 13.1**

### Property 7: Corrupted storage graceful fallback

*For any* storage key used by CAR modules, if the stored value is `null`, `undefined`, empty string, or invalid JSON, the reading module SHALL fall back to its documented default value without throwing an exception.

**Validates: Requirements 16.3**

## Error Handling

### Bridge Disconnection

| Scenariusz | Zachowanie | UI Feedback |
|-----------|-----------|-------------|
| Bridge nie wykryty w 30s | Wyświetl error overlay z instrukcją instalacji bridge | Czerwony banner: "Bridge not detected — install car-bridge.user.js" |
| Bridge rozłączony w trakcie pracy | Wyświetl warning, kontynuuj z cached data | Żółty banner: "Bridge disconnected — reconnecting..." |
| Bridge reconnect | Wznów normalne operacje | Zielony indicator: "Connected" |

### Provider Failures

Każdy Data Provider implementuje ten sam wzorzec error handling:

```javascript
async function fetch() {
  try {
    const response = await BridgeClient.httpRequest({...});
    if (response.status >= 200 && response.status < 300) {
      latestData = parseResponse(response);
      lastFetchAt = Date.now();
      lastError = null;
    } else {
      throw new Error(`HTTP ${response.status}`);
    }
  } catch (err) {
    lastError = err.message;
    log(`${PROVIDER_NAME}: fetch failed — ${err.message}, using stale data`);
    // latestData remains unchanged — stale data preserved
  }
  return latestData;
}
```

### STEM Mutation Failures

ActionExecutor obsługuje błędy mutacji STEM:

1. **Retry** — 1 retry po 2s delay
2. **Log** — zapis do audit log z error message
3. **Mark failed** — propozycja oznaczona jako `status: 'failed'`
4. **Continue** — przejście do następnej propozycji w kolejce
5. **Notify** — OverlayUI wyświetla error w proposals tab

### Storage Failures

StorageCache obsługuje błędy zapisu:

1. **Cache always updated** — in-memory cache jest zawsze aktualny
2. **Async persist** — zapis do bridge jest fire-and-forget
3. **Retry on failure** — 1 retry po 1s
4. **Log on permanent failure** — console.error z key name
5. **No data loss** — cache jest source of truth, bridge persist jest best-effort

## Testing Strategy

### Podejście

Ta migracja jest **czysto architekturalna** — nie dodajemy nowych funkcji, jedynie zmieniamy warstwę I/O. Strategia testowania skupia się na:

1. **Bridge communication** — czy bridge poprawnie proxy'uje HTTP i storage
2. **Storage adapter** — czy StorageCache poprawnie cache'uje i persystuje
3. **Integration** — czy moduły działają poprawnie z bridge zamiast bezpośrednich GM_* calls
4. **Backward compatibility** — czy dane są kompatybilne z oryginalnym skryptem

### Test Pyramid

```
        ┌─────────────┐
        │   E2E (2-3)  │  Manual: load app, verify views, execute proposal
        ├─────────────┤
        │ Integration  │  Provider + Bridge mock, MainLoop cycle
        │   (10-15)    │
        ├─────────────┤
        │ Property     │  Bridge round-trip, storage, concurrency,
        │  Tests (7)   │  error resilience, DataMerger
        ├─────────────┤
        │ Unit Tests   │  BridgeClient API, StorageCache, timeout,
        │  (15-20)     │  connection states, error handling
        └─────────────┘
```

### Property-Based Testing

**Library:** [fast-check](https://github.com/dubzzz/fast-check) (JavaScript PBT library)

**Konfiguracja:**
- Minimum 100 iteracji per property test
- Każdy test tagowany komentarzem: `// Feature: car-standalone-migration, Property N: <title>`

**Property tests (7):**

| # | Property | Generator | Assertion |
|---|----------|-----------|-----------|
| 1 | HTTP round-trip | `fc.record({method, url, headers, body})` | Bridge forwards all fields, response returned unchanged |
| 2 | Storage round-trip | `fc.tuple(fc.string(), fc.jsonValue())` | Set then get returns same value |
| 3 | Provider failure resilience | `fc.constantFrom(...providers)` + `fc.anything()` | Failed fetch preserves previous data |
| 4 | Timeout enforcement | `fc.nat({max: 60000})` | Requests exceeding 30s are rejected |
| 5 | Concurrent independence | `fc.array(fc.record({...}), {minLength:2, maxLength:10})` | All requests resolve independently |
| 6 | DataMerger completeness | `fc.record({foresight, stem, vinyaas, ...})` | All matching chutes have all available fields |
| 7 | Corrupted storage fallback | `fc.constantFrom(...keys)` + `fc.oneof(fc.constant(null), fc.string())` | Invalid data → default value, no throw |

### Unit Tests (example-based)

| Obszar | Testy | Opis |
|--------|-------|------|
| BridgeClient | 5 | initBridge, register, unregister, status changes, error logging |
| StorageCache | 4 | init (load all keys), get with fallback, set + persist, batch load |
| Bridge timeout | 2 | 30s bridge detection timeout, 30s request timeout |
| Connection states | 3 | disconnected → connected → error → connected |
| Provider integration | 7 | Each provider fetches via bridge (1 per provider) |
| STEM mutations | 2 | Successful mutation, failed mutation with retry |
| View switching | 3 | Switch views, persist last view, restore on load |
| Backward compat | 2 | Read original format, write compatible format |

### Integration Tests

| Test | Opis |
|------|------|
| Full cycle | MainLoop executes one cycle: fetch all → merge → render |
| Proposal flow | Generate proposal → accept → execute via bridge → audit log |
| Bridge reconnect | Disconnect → reconnect → resume operations |
| Storage migration | Load data from "original script" format, verify all modules work |

### E2E Tests (manual)

1. Załaduj standalone HTML na Amazon Drive
2. Zainstaluj car-bridge.user.js w Tampermonkey
3. Zweryfikuj: bridge connects, data loads, views render, proposals work
4. Zweryfikuj: przełączanie widoków (Dashboard ↔ Canvas Map ↔ Monitor)
5. Zweryfikuj: STEM mutation (dry-run mode)

### Test Framework

- **Runner:** Vitest (zgodnie z istniejącymi projektami w workspace)
- **PBT:** fast-check
- **Mocking:** Vitest built-in mocks (vi.fn(), vi.mock())
- **DOM:** jsdom (Vitest environment)

