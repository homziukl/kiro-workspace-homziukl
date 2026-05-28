# Dokument Projektowy — Amazon Tampermonkey Firefox Extension

## Przegląd

Rozszerzenie przeglądarki Firefox (Manifest V2, WebExtensions API) pełniące rolę menedżera skryptów użytkownika z pełnym parytetem funkcjonalnym 1:1 z Tampermonkey. Architektura oparta na modelu background script + content scripts + popup/options pages, z izolowanym sandboxem dla skryptów użytkownika, kompletnym GM_API, systemem wstrzykiwania opartym na dopasowywaniu wzorców URL, oraz rozszerzeniami obejmującymi profilowanie wydajności, automatyzację, marketplace i framework testowy.

Rozszerzenie celuje w Firefox 115 ESR+ i wykorzystuje natywne `browser.*` API z polyfill dla `chrome.*`. Kluczowe decyzje techniczne:
- **Manifest V2** — pełne wsparcie dla `browser.webRequest` (blocking), content scripts i background pages
- **CodeMirror 6** — edytor kodu z podświetlaniem składni, autouzupełnianiem GM_API i walidacją nagłówka meta
- **IndexedDB + browser.storage.local** — hybrydowy model przechowywania (IndexedDB dla dużych danych, storage.local dla ustawień i synchronizacji)
- **Content Script Sandbox** — izolacja skryptów użytkownika przez `wrappedJSObject` i `exportFunction` (Firefox-specific)

## Architektura

### Diagram Architektury Wysokopoziomowej

```mermaid
graph TB
    subgraph "Firefox Browser"
        subgraph "Background Script (Persistent)"
            BG[Background Page]
            SM[ScriptManager]
            IE[InjectionEngine]
            ST[StorageManager]
            GM[GM_API Bridge]
            SC[Scheduler]
            PR[Profiler]
            NC[NotificationCenter]
            SY[SyncManager]
            AU[AuditLogger]
            HC[HashVerifier]
        end

        subgraph "Content Scripts"
            CS1[Content Script - Tab 1]
            CS2[Content Script - Tab 2]
            SB1[Sandbox - Script A]
            SB2[Sandbox - Script B]
        end

        subgraph "UI Pages"
            PP[Popup Page]
            OP[Options Page]
            ED[Editor Page]
            DB[Dashboard]
            MK[Marketplace]
        end

        subgraph "Storage Layer"
            IDB[(IndexedDB)]
            BSL[(browser.storage.local)]
            BSS[(browser.storage.sync)]
            PC[(Precompiled Cache)]
        end
    end

    BG --> SM
    BG --> IE
    BG --> ST
    BG --> GM
    BG --> SC
    BG --> PR
    BG --> NC
    BG --> SY
    BG --> AU
    BG --> HC

    IE --> CS1
    IE --> CS2
    CS1 --> SB1
    CS1 --> SB2
    CS2 --> SB1

    PP -->|browser.runtime.sendMessage| BG
    OP -->|browser.runtime.sendMessage| BG
    ED -->|browser.runtime.sendMessage| BG

    ST --> IDB
    ST --> BSL
    SY --> BSS
    IE --> PC
end
```

### Wzorzec Komunikacji

```mermaid
sequenceDiagram
    participant Tab as Strona (Tab)
    participant CS as Content Script
    participant SB as Sandbox
    participant BG as Background Script
    participant ST as Storage

    Tab->>CS: Page load event
    CS->>BG: getMatchingScripts(url)
    BG->>ST: loadScripts(patterns)
    ST-->>BG: scripts[]
    BG-->>CS: scripts + GM_API config
    CS->>SB: inject(script, gmApi)
    SB->>BG: GM_xmlhttpRequest(details)
    BG-->>SB: response
    SB->>CS: GM_addStyle(css)
    CS->>Tab: DOM modification
```


## Komponenty i Interfejsy

### 1. Background Page (`background.js`)

Centralny punkt koordynacji rozszerzenia. Persistent background page (Manifest V2) zarządzający wszystkimi modułami.

**Odpowiedzialność:** Inicjalizacja modułów, routing wiadomości, zarządzanie cyklem życia rozszerzenia.

**Mapowanie wymagań:** Req 14.1, 14.2, 14.3

### 2. ScriptManager

Moduł CRUD dla skryptów użytkownika.

```typescript
interface ScriptManager {
  install(source: string, origin: 'file' | 'url' | 'manual'): Promise<UserScript>;
  uninstall(scriptId: string): Promise<void>; // -> Trash
  update(scriptId: string, code: string): Promise<UserScript>;
  toggle(scriptId: string, enabled: boolean): Promise<void>;
  reorder(scriptIds: string[]): Promise<void>;
  checkUpdates(): Promise<UpdateInfo[]>;
  getAll(): Promise<UserScript[]>;
  getById(scriptId: string): Promise<UserScript | null>;
}
```

**Mapowanie wymagań:** Req 1, 2, 19, 20

### 3. InjectionEngine

Silnik dopasowywania URL i wstrzykiwania skryptów na strony.

```typescript
interface InjectionEngine {
  matchUrl(url: string, patterns: UrlPattern[]): boolean;
  getMatchingScripts(url: string, tabId: number): Promise<UserScript[]>;
  inject(tabId: number, script: UserScript, frameId?: number): Promise<void>;
  cleanup(tabId: number, scriptId: string): Promise<void>;
  evaluateConditions(script: UserScript, tabId: number): Promise<boolean>;
}
```

**Mapowanie wymagań:** Req 3, 16, 17, 24, 25, 29

### 4. MetaHeaderParser

Parser i Pretty Printer nagłówków meta.

```typescript
interface MetaHeaderParser {
  parse(source: string): ParseResult<ScriptMetadata>;
  format(metadata: ScriptMetadata): string; // Pretty Printer
  validate(metadata: ScriptMetadata): ValidationResult;
  extractDirectives(source: string): Directive[];
}
```

**Mapowanie wymagań:** Req 15, 24

### 5. GM_API Bridge

Most między sandboxem skryptów a API rozszerzenia. Każda funkcja GM_* jest proxy przekazującym wywołania do background script przez `browser.runtime.sendMessage`.

```typescript
interface GM_APIBridge {
  // Storage (Req 5)
  GM_setValue(scriptId: string, key: string, value: any): Promise<void>;
  GM_getValue(scriptId: string, key: string, defaultValue?: any): Promise<any>;
  GM_deleteValue(scriptId: string, key: string): Promise<void>;
  GM_listValues(scriptId: string): Promise<string[]>;
  GM_setValues(scriptId: string, values: Record<string, any>): Promise<void>;
  GM_getValues(scriptId: string, keysOrDefaults: string[] | Record<string, any>): Promise<Record<string, any>>;
  GM_deleteValues(scriptId: string, keys: string[]): Promise<void>;
  GM_addValueChangeListener(scriptId: string, key: string, callback: ValueChangeCallback): string;
  GM_removeValueChangeListener(listenerId: string): void;

  // Network (Req 4, 7)
  GM_xmlhttpRequest(scriptId: string, details: XHRDetails): AbortHandle;
  GM_download(scriptId: string, details: DownloadDetails): void;
  GM_webRequest(scriptId: string, rules: WebRequestRule[], listener: Function): void;
  GM_cookie: {
    list(scriptId: string, details: CookieFilter): Promise<Cookie[]>;
    set(scriptId: string, details: CookieDetails): Promise<void>;
    delete(scriptId: string, details: CookieFilter): Promise<void>;
  };

  // DOM (Req 6)
  GM_addElement(scriptId: string, tagOrParent: string | Node, tag?: string, attrs?: Record<string, any>): Element;
  GM_addStyle(scriptId: string, css: string): HTMLStyleElement;

  // Tabs (Req 8)
  GM_openInTab(scriptId: string, url: string, options?: TabOptions): TabHandle;
  GM_getTab(scriptId: string): Promise<TabObject>;
  GM_saveTab(scriptId: string, tab: TabObject): Promise<void>;
  GM_getTabs(scriptId: string): Promise<Record<string, TabObject>>;

  // UI (Req 4)
  GM_notification(scriptId: string, details: NotificationDetails): void;
  GM_setClipboard(scriptId: string, data: string, type?: string): void;
  GM_registerMenuCommand(scriptId: string, caption: string, callback: Function): string;
  GM_unregisterMenuCommand(scriptId: string, menuCmdId: string): void;

  // Info & Resources (Req 9)
  GM_info(scriptId: string): GM_InfoObject;
  GM_log(scriptId: string, message: string): void;
  GM_getResourceText(scriptId: string, name: string): string;
  GM_getResourceURL(scriptId: string, name: string): string;
  GM_audio: AudioAPI;

  // Utilities (Req 27)
  GM_throttle(fn: Function, ms: number): Function;
  GM_debounce(fn: Function, ms: number): Function;
}
```

**Mapowanie wymagań:** Req 4, 5, 6, 7, 8, 9, 27

### 6. StorageManager

Warstwa abstrakcji nad mechanizmami przechowywania danych.

```typescript
interface StorageManager {
  // Script storage (IndexedDB)
  saveScript(script: UserScript): Promise<void>;
  loadScript(scriptId: string): Promise<UserScript | null>;
  loadAllScripts(): Promise<UserScript[]>;
  deleteScript(scriptId: string): Promise<void>;

  // GM_API data (IndexedDB, per-script namespace)
  setGMValue(scriptId: string, key: string, value: any): Promise<void>;
  getGMValue(scriptId: string, key: string): Promise<any>;
  deleteGMValue(scriptId: string, key: string): Promise<void>;
  listGMKeys(scriptId: string): Promise<string[]>;

  // Settings (browser.storage.local)
  getSettings(): Promise<ExtensionSettings>;
  updateSettings(partial: Partial<ExtensionSettings>): Promise<void>;

  // Trash (IndexedDB)
  moveToTrash(scriptId: string): Promise<void>;
  restoreFromTrash(scriptId: string): Promise<void>;
  getTrash(): Promise<TrashedScript[]>;
  emptyTrash(): Promise<void>;
  autoCleanTrash(maxAgeDays: number): Promise<void>;

  // Snapshots (IndexedDB)
  createSnapshot(scriptId: string): Promise<Snapshot>;
  getSnapshots(scriptId: string): Promise<Snapshot[]>;
  restoreSnapshot(scriptId: string, snapshotId: string): Promise<void>;

  // Resource cache (IndexedDB)
  cacheResource(url: string, content: ArrayBuffer, meta: ResourceMeta): Promise<void>;
  getCachedResource(url: string): Promise<CachedResource | null>;

  // Precompiled cache (IndexedDB)
  cacheCompiled(scriptId: string, hash: string, blob: Blob): Promise<void>;
  getCompiled(scriptId: string, hash: string): Promise<Blob | null>;
  pruneCache(maxSizeBytes: number): Promise<void>;
}
```

**Mapowanie wymagań:** Req 5, 11, 16, 17, 19, 20, 28

### 7. SyncManager

Synchronizacja danych między urządzeniami.

```typescript
interface SyncManager {
  enable(): Promise<void>;
  disable(): Promise<void>;
  sync(): Promise<SyncResult>;
  resolveConflict(scriptId: string, resolution: 'local' | 'remote' | 'merge'): Promise<void>;
  getStatus(): SyncStatus;
}
```

**Mapowanie wymagań:** Req 21

### 8. SecurityManager

Zarządzanie bezpieczeństwem, sandboxingiem i weryfikacją integralności.

```typescript
interface SecurityManager {
  createSandbox(script: UserScript, grants: string[]): SandboxContext;
  validateGrant(scriptId: string, apiName: string): boolean;
  checkConnectDomain(scriptId: string, url: string): boolean;
  encryptSensitiveData(data: any): Promise<EncryptedData>;
  decryptSensitiveData(encrypted: EncryptedData): Promise<any>;
  computeHash(content: string): Promise<string>;
  verifyHash(content: string, expectedHash: string): Promise<boolean>;
  verifySRI(content: ArrayBuffer, expectedHash: string): Promise<boolean>;
}
```

**Mapowanie wymagań:** Req 13, 16.4, 16.5, 17.3, 43

### 9. Profiler

Profilowanie wydajności skryptów.

```typescript
interface Profiler {
  startProfiling(scriptId: string, tabId: number): ProfileSession;
  stopProfiling(sessionId: string): ProfileResult;
  getStats(scriptId: string): ProfileStats;
  exportData(format: 'json' | 'csv'): Promise<Blob>;
  isEnabled(): boolean;
  toggle(enabled: boolean): void;
}
```

**Mapowanie wymagań:** Req 26

### 10. AuditLogger

Dziennik audytu operacji skryptów.

```typescript
interface AuditLogger {
  log(entry: AuditEntry): Promise<void>;
  query(filter: AuditFilter): Promise<AuditEntry[]>;
  export(filter: AuditFilter): Promise<Blob>;
  prune(maxAgeDays: number): Promise<void>;
  setPrivacy(scriptId: string, enabled: boolean): Promise<void>;
}
```

**Mapowanie wymagań:** Req 41

### 11. UI Components

#### Popup (`popup.html` + `popup.js`)
- Lista skryptów dopasowanych do bieżącej karty z przełącznikami
- Globalny przełącznik rozszerzenia
- Badge z liczbą aktywnych skryptów
- Przycisk nagrywania makr
- Wskaźniki throttlingu i mockowania

**Mapowanie wymagań:** Req 12, 39.1, 42.4, 50.5

#### Options Page (`options.html` + `options.js`)
Pełnostronicowy SPA z zakładkami:
- **Pulpit** — podsumowanie, oś czasu, szybkie akcje (Req 47)
- **Skrypty** — lista z folderami, drag-and-drop, filtry (Req 2, 45)
- **Edytor** — CodeMirror 6 z GM_API autocomplete (Req 10, 31, 32, 34, 35)
- **Marketplace** — katalog skryptów (Req 33)
- **Logi** — konsola logów (Req 18)
- **Kosz** — usunięte skrypty (Req 19)
- **Profiler** — wykresy wydajności (Req 26)
- **Uprawnienia** — macierz uprawnień (Req 40)
- **Audyt** — dziennik operacji (Req 41)
- **Mockowanie API** — edytor reguł (Req 50)
- **Łańcuchy** — edytor łańcuchów skryptów (Req 36)
- **Harmonogram** — cron builder (Req 37)
- **Synchronizacja** — konfiguracja sync (Req 21)
- **Listy domen** — biała/czarna lista (Req 22)
- **Ustawienia** — konfiguracja globalna, motyw, skróty (Req 44, 46)
- **Powiadomienia** — centrum powiadomień (Req 48)

#### Editor Page
Dedykowana strona edytora (otwierana w nowej karcie) z:
- CodeMirror 6 z podświetlaniem JS/TS/CSS
- Panel snippetów (Req 32)
- Drzewo plików dla skryptów wieloplikowych (Req 34)
- Panel debuggera (Req 35)
- Panel konsoli (Req 35.4)
- Diff viewer dla snapshotów (Req 20.3)
- Panel testów (Req 51)


## Modele Danych

### UserScript

```typescript
interface UserScript {
  id: string;                          // UUID v4
  metadata: ScriptMetadata;            // Parsed meta header
  code: string;                        // Full source code (including header)
  enabled: boolean;
  order: number;                       // Execution order (drag-and-drop)
  folderId: string | null;             // Folder assignment
  locked: boolean;                     // Lock mode (Req 43.4)
  contentHash: string;                 // SHA-256 hash (Req 43.1)
  createdAt: number;                   // Unix timestamp
  updatedAt: number;
  deletedAt: number | null;            // Soft delete for trash
  installSource: 'file' | 'url' | 'manual' | 'marketplace';
  installUrl: string | null;
  isMultiFile: boolean;                // @module directive
  files?: ScriptFile[];                // Multi-file scripts
  type: 'js' | 'ts' | 'css';          // Script type
}

interface ScriptMetadata {
  name: string;                        // @name (required)
  namespace: string | null;            // @namespace
  version: string | null;              // @version
  description: string | null;          // @description
  author: string | null;               // @author
  copyright: string | null;            // @copyright
  license: string | null;              // @license
  homepage: string | null;             // @homepage / @homepageURL / @website / @source
  supportURL: string | null;           // @supportURL
  icon: string | null;                 // @icon
  icon64: string | null;               // @icon64 / @icon64URL

  // URL matching
  match: string[];                     // @match
  include: string[];                   // @include
  exclude: string[];                   // @exclude
  excludeMatch: string[];              // @exclude-match

  // Execution
  runAt: 'document-start' | 'document-end' | 'document-idle' | 'document-body' | 'context-menu';
  runIn: string | null;                // @run-in
  noframes: boolean;                   // @noframes
  unwrap: boolean;                     // @unwrap
  sandbox: 'raw' | 'JavaScript' | 'DOM' | null; // @sandbox

  // Permissions
  grant: string[];                     // @grant
  connect: string[];                   // @connect

  // Resources
  require: RequireDirective[];         // @require
  resource: ResourceDirective[];       // @resource

  // Updates
  updateURL: string | null;            // @updateURL
  downloadURL: string | null;          // @downloadURL

  // Tags & info
  antifeature: string[];               // @antifeature
  tag: string[];                       // @tag
  webRequest: WebRequestRule | null;   // @webRequest

  // Custom directives (Req 25, 29, 31, 34, 38, 51)
  waitFor: string | null;              // @wait-for (CSS selector)
  ifElement: string | null;            // @if-element (CSS selector)
  ifTime: string | null;               // @if-time (e.g. "08:00-17:00")
  ifDay: string | null;                // @if-day (e.g. "mon,tue,wed")
  isTypeScript: boolean;               // @ts
  isModule: boolean;                   // @module
  onEvent: string[];                   // @on-event
  isTest: boolean;                     // @test
  typeCss: boolean;                    // @type css
}

interface RequireDirective {
  url: string;
  integrity: string | null;            // SRI hash
}

interface ResourceDirective {
  name: string;
  url: string;
  integrity: string | null;
}
```

### GM_API Storage Data

```typescript
// Per-script isolated storage namespace
// IndexedDB store: "gm_storage"
// Key format: "{scriptId}::{key}"
interface GMStorageEntry {
  scriptId: string;
  key: string;
  value: any;                          // JSON-serializable
  updatedAt: number;
}

// Value change listeners (in-memory)
interface ValueChangeListener {
  id: string;                          // UUID
  scriptId: string;
  key: string;
  callback: (key: string, oldValue: any, newValue: any, remote: boolean) => void;
}
```

### Extension Settings

```typescript
interface ExtensionSettings {
  // Global
  enabled: boolean;                    // Global on/off
  theme: 'dark' | 'light' | 'auto';   // Req 44
  language: string;

  // Domain lists (Req 22)
  whitelist: string[];
  blacklist: string[];
  whitelistMode: boolean;              // true = only whitelist domains

  // Injection
  defaultWaitForTimeout: number;       // ms, default 10000 (Req 25.4)

  // Cache (Req 28)
  precompiledCacheMaxSize: number;     // bytes, default 50MB

  // Profiler (Req 26)
  profilerEnabled: boolean;

  // Live Reload (Req 30)
  liveReloadEnabled: boolean;

  // Audit (Req 41)
  auditRetentionDays: number;          // default 30
  auditDisabledScripts: string[];      // scriptIds

  // Trash (Req 19)
  trashRetentionDays: number;          // default 30

  // Snapshots (Req 20)
  maxSnapshotsPerScript: number;       // default 20

  // Network sandbox (Req 42)
  globalNetworkBudget: NetworkBudget;
  perScriptNetworkLimits: Record<string, NetworkLimits>;

  // Sync (Req 21)
  syncEnabled: boolean;
  syncBackend: 'firefox-sync' | 'custom';

  // Keyboard shortcuts (Req 46)
  shortcuts: Record<string, string>;

  // Notifications (Req 48)
  notificationPreferences: {
    errors: boolean;
    updates: boolean;
    security: boolean;
    sync: boolean;
  };

  // Enterprise (Req 23)
  managedConfig: ManagedConfig | null;
}

interface NetworkBudget {
  maxRequestsPerSecond: number;
  maxBytesPerMinute: number;
  defaultTimeout: number;              // ms, default 30000
}

interface NetworkLimits {
  maxRequestsPerSecond: number;
  maxBytesPerMinute: number;
  timeout: number;
}
```

### Trash & Snapshots

```typescript
interface TrashedScript {
  script: UserScript;
  gmData: Record<string, any>;        // Preserved GM_API data
  deletedAt: number;
}

interface Snapshot {
  id: string;
  scriptId: string;
  code: string;
  metadata: ScriptMetadata;
  description: string | null;
  createdAt: number;
}
```

### Profiler Data

```typescript
interface ProfileResult {
  scriptId: string;
  tabId: number;
  url: string;
  executionTimeMs: number;
  memoryUsageBytes: number;
  domOperations: number;
  networkRequests: number;
  timestamp: number;
}
```

### Audit Log

```typescript
interface AuditEntry {
  id: string;
  scriptId: string;
  scriptName: string;
  type: 'execution' | 'network' | 'storage' | 'dom' | 'install' | 'update' | 'error';
  details: Record<string, any>;
  url: string;
  timestamp: number;
}
```

### Script Chain & Schedule

```typescript
interface ScriptChain {
  id: string;
  name: string;
  steps: ChainStep[];
  onError: 'skip' | 'retry' | 'abort';
  createdAt: number;
}

interface ChainStep {
  scriptId: string;
  order: number;
}

interface ScheduledScript {
  id: string;
  scriptId: string;
  cronExpression: string;              // Cron-like format
  targetUrl: string | null;            // URL to open if context needed
  autoCloseTab: boolean;
  enabled: boolean;
  lastRun: number | null;
  history: ScheduleExecution[];
}

interface ScheduleExecution {
  timestamp: number;
  status: 'success' | 'error';
  durationMs: number;
  error: string | null;
}
```

### Macro

```typescript
interface MacroAction {
  type: 'click' | 'input' | 'scroll' | 'navigate' | 'wait';
  selector: string | null;
  value: string | null;
  x: number | null;
  y: number | null;
  delayMs: number;
  timestamp: number;
}

interface Macro {
  id: string;
  name: string;
  actions: MacroAction[];
  targetUrl: string;
  createdAt: number;
}
```

### API Mock Rules

```typescript
interface MockRule {
  id: string;
  name: string;
  enabled: boolean;
  urlPattern: string;                  // Glob or regex
  method: string | null;               // GET, POST, etc.
  response: {
    status: number;
    headers: Record<string, string>;
    body: string;
    delay: number;                     // ms
  };
}
```

### Folder

```typescript
interface ScriptFolder {
  id: string;
  name: string;
  color: string;                       // Hex color
  order: number;
  createdAt: number;
}
```

### Marketplace

```typescript
interface MarketplaceEntry {
  id: string;
  scriptName: string;
  author: string;
  description: string;
  version: string;
  category: string;
  targetDomains: string[];
  downloadUrl: string;
  installCount: number;
  rating: number;
  reviews: Review[];
  publishedAt: number;
  updatedAt: number;
}

interface Review {
  author: string;
  rating: number;
  comment: string;
  createdAt: number;
}
```



## Struktura Plików

```
amazon-tampermonkey-firefox/
├── manifest.json                          # Manifest V2 — uprawnienia, content scripts, background
├── package.json                           # Zależności dev (webpack, eslint, web-ext)
├── webpack.config.js                      # Bundling background, popup, options, content scripts
├── tsconfig.json                          # Konfiguracja TypeScript
├── web-ext-config.js                      # Konfiguracja web-ext (Firefox dev tools)
│
├── src/
│   ├── background/
│   │   ├── index.ts                       # Entry point background page
│   │   ├── script-manager.ts              # ScriptManager — CRUD skryptów
│   │   ├── injection-engine.ts            # InjectionEngine — dopasowanie URL, wstrzykiwanie
│   │   ├── storage-manager.ts             # StorageManager — IndexedDB + browser.storage
│   │   ├── sync-manager.ts                # SyncManager — Firefox Sync / custom backend
│   │   ├── security-manager.ts            # SecurityManager — sandbox, hash, SRI, szyfrowanie
│   │   ├── profiler.ts                    # Profiler — pomiary wydajności per skrypt
│   │   ├── audit-logger.ts               # AuditLogger — dziennik operacji
│   │   ├── scheduler.ts                   # Scheduler — cron-like harmonogram skryptów
│   │   ├── notification-center.ts         # NotificationCenter — agregacja powiadomień
│   │   ├── network-sandbox.ts             # NetworkSandbox — rate limiting, budżet transferu
│   │   ├── hash-verifier.ts              # HashVerifier — weryfikacja integralności skryptów
│   │   ├── macro-recorder.ts             # MacroRecorder — nagrywanie/odtwarzanie makr
│   │   ├── chain-executor.ts             # ChainExecutor — łańcuchy skryptów
│   │   └── api-mocker.ts                 # APIMocker — przechwytywanie i mockowanie HTTP
│   │
│   ├── content/
│   │   ├── content-script.ts              # Główny content script — wstrzykiwanie + sandbox
│   │   ├── sandbox.ts                     # Sandbox — izolacja skryptów (wrappedJSObject)
│   │   ├── gm-api-bridge.ts              # GM_API Bridge — proxy GM_* do background
│   │   ├── mutation-observer.ts           # MutationObserver — @wait-for, @if-element
│   │   └── live-reload.ts                # LiveReload — hot-swap skryptów bez przeładowania
│   │
│   ├── popup/
│   │   ├── popup.html                     # Popup HTML
│   │   ├── popup.ts                       # Popup logic — lista skryptów, przełączniki
│   │   └── popup.css                      # Popup styles (dark/light theme)
│   │
│   ├── options/
│   │   ├── options.html                   # Options page HTML (SPA shell)
│   │   ├── options.ts                     # Options entry point — router, inicjalizacja
│   │   ├── options.css                    # Options global styles
│   │   ├── pages/
│   │   │   ├── dashboard.ts               # Pulpit — podsumowanie, oś czasu
│   │   │   ├── scripts-list.ts            # Lista skryptów z folderami, drag-and-drop
│   │   │   ├── editor.ts                  # Edytor — CodeMirror 6 wrapper
│   │   │   ├── marketplace.ts             # Marketplace — katalog skryptów
│   │   │   ├── logs.ts                    # Konsola logów
│   │   │   ├── trash.ts                   # Kosz skryptów
│   │   │   ├── profiler-view.ts           # Profiler — wykresy wydajności
│   │   │   ├── permissions.ts             # Panel uprawnień — macierz skrypty × API
│   │   │   ├── audit.ts                   # Dziennik audytu
│   │   │   ├── api-mock.ts               # Mockowanie API — edytor reguł
│   │   │   ├── chains.ts                  # Łańcuchy skryptów — edytor wizualny
│   │   │   ├── scheduler-view.ts          # Harmonogram — cron builder
│   │   │   ├── sync.ts                    # Synchronizacja — konfiguracja
│   │   │   ├── domain-lists.ts            # Biała/czarna lista domen
│   │   │   ├── notifications.ts           # Centrum powiadomień
│   │   │   └── settings.ts               # Ustawienia globalne, motyw, skróty
│   │   └── components/
│   │       ├── script-card.ts             # Karta skryptu (reużywalny komponent)
│   │       ├── folder-tree.ts             # Drzewo folderów
│   │       ├── diff-viewer.ts             # Porównanie wersji (snapshoty)
│   │       ├── cron-builder.ts            # Wizualny edytor cron
│   │       ├── command-palette.ts         # Paleta poleceń (Ctrl+Shift+P)
│   │       └── theme-toggle.ts            # Przełącznik motywu dark/light
│   │
│   ├── editor/
│   │   ├── editor-page.html               # Dedykowana strona edytora (nowa karta)
│   │   ├── editor-page.ts                 # Entry point edytora
│   │   ├── codemirror-setup.ts            # Konfiguracja CodeMirror 6
│   │   ├── gm-api-completions.ts          # Autouzupełnianie GM_API
│   │   ├── meta-header-lint.ts            # Walidacja nagłówka meta w czasie rzeczywistym
│   │   ├── snippet-library.ts             # Biblioteka snippetów
│   │   ├── debugger-panel.ts              # Panel debuggera
│   │   ├── console-panel.ts              # Panel konsoli (GM_log, console.log)
│   │   ├── test-runner-panel.ts           # Panel testów (framework testowy)
│   │   └── typescript-worker.ts           # Web Worker — transpilacja TS → JS
│   │
│   ├── core/
│   │   ├── meta-header-parser.ts          # MetaHeaderParser — parse + format + validate
│   │   ├── url-matcher.ts                 # URL pattern matching (match, glob, regex)
│   │   ├── domain-matcher.ts              # Domain list matching (wildcard support)
│   │   ├── condition-evaluator.ts         # Ewaluacja @if-element, @if-time, @if-day
│   │   ├── sri-verifier.ts               # SRI hash verification (sha256/384/512)
│   │   ├── crypto-utils.ts               # Hash computation, encryption/decryption
│   │   ├── throttle-debounce.ts           # GM_throttle / GM_debounce implementacja
│   │   ├── cron-parser.ts                # Parser wyrażeń cron-like
│   │   └── types.ts                       # Wspólne typy TypeScript (interfejsy z design.md)
│   │
│   ├── lib/
│   │   ├── browser-polyfill.ts            # Polyfill chrome.* → browser.*
│   │   ├── idb-wrapper.ts                # Wrapper IndexedDB (Promise-based)
│   │   └── event-bus.ts                   # Wewnętrzny event bus (background ↔ UI)
│   │
│   └── assets/
│       ├── icons/
│       │   ├── icon-16.png
│       │   ├── icon-32.png
│       │   ├── icon-48.png
│       │   └── icon-128.png
│       └── themes/
│           ├── dark.css
│           └── light.css
│
├── _locales/
│   ├── en/messages.json                   # Angielski
│   └── pl/messages.json                   # Polski
│
├── test/
│   ├── unit/
│   │   ├── meta-header-parser.test.ts     # Testy parsera nagłówka meta
│   │   ├── url-matcher.test.ts            # Testy dopasowania URL
│   │   ├── domain-matcher.test.ts         # Testy dopasowania domen
│   │   ├── condition-evaluator.test.ts    # Testy ewaluacji warunków
│   │   ├── sri-verifier.test.ts           # Testy weryfikacji SRI
│   │   ├── storage-manager.test.ts        # Testy storage (mock IndexedDB)
│   │   ├── crypto-utils.test.ts           # Testy hash/szyfrowanie
│   │   └── throttle-debounce.test.ts      # Testy throttle/debounce
│   ├── property/
│   │   ├── meta-header-roundtrip.prop.ts  # Property: parse → format → parse
│   │   ├── url-matching.prop.ts           # Property: URL matching correctness
│   │   ├── gm-storage-roundtrip.prop.ts   # Property: setValue → getValue
│   │   ├── import-export-roundtrip.prop.ts# Property: export → import
│   │   ├── grant-enforcement.prop.ts      # Property: @grant access control
│   │   ├── storage-isolation.prop.ts      # Property: per-script data isolation
│   │   ├── domain-list.prop.ts            # Property: blacklist/whitelist enforcement
│   │   ├── hash-integrity.prop.ts         # Property: content hash verification
│   │   └── condition-eval.prop.ts         # Property: conditional loading AND logic
│   └── integration/
│       ├── injection-flow.test.ts         # Integracja: pełny flow wstrzykiwania
│       ├── live-reload.test.ts            # Integracja: live reload
│       └── sync-conflict.test.ts          # Integracja: konflikty synchronizacji
│
└── dist/                                  # Output webpack — gotowe rozszerzenie
    ├── manifest.json
    ├── background.js
    ├── content.js
    ├── popup/
    ├── options/
    ├── editor/
    └── assets/
```


## Właściwości Poprawności

*Właściwość poprawności to cecha lub zachowanie, które powinno być prawdziwe we wszystkich prawidłowych wykonaniach systemu — formalny zapis tego, co system powinien robić. Właściwości stanowią pomost między specyfikacjami czytelnymi dla człowieka a gwarancjami poprawności weryfikowalnymi maszynowo.*

### Właściwość 1: Round-trip parsowania nagłówka meta

*Dla dowolnego* prawidłowego obiektu metadanych `ScriptMetadata`, sformatowanie go do tekstu nagłówka meta za pomocą `MetaHeaderParser.format()`, a następnie sparsowanie wyniku za pomocą `MetaHeaderParser.parse()` powinno zwrócić obiekt metadanych równoważny oryginałowi.

**Waliduje: Wymaganie 15.12**

### Właściwość 2: Round-trip przechowywania danych GM_API

*Dla dowolnego* identyfikatora skryptu, dowolnego klucza (niepusty string) i dowolnej wartości JSON-serializowalnej (string, number, boolean, null, tablica, obiekt), wywołanie `GM_setValue(key, value)` a następnie `GM_getValue(key)` powinno zwrócić wartość identyczną z zapisaną. Analogicznie, *dla dowolnego* zestawu par klucz-wartość, `GM_setValues(values)` a następnie `GM_getValues(keys)` powinno zwrócić identyczne wartości.

**Waliduje: Wymagania 5.9, 5.10**

### Właściwość 3: Round-trip importu i eksportu skryptów

*Dla dowolnego* prawidłowego `UserScript` z metadanymi i danymi GM_API, wyeksportowanie skryptu do pliku `.user.js` (lub archiwum ZIP), a następnie zaimportowanie go z powrotem powinno zachować identyczną treść kodu, metadane i dane GM_API.

**Waliduje: Wymaganie 11.5**

### Właściwość 4: Round-trip danych karty (Tab)

*Dla dowolnego* obiektu danych karty, wywołanie `GM_saveTab(tabData)` a następnie `GM_getTab()` powinno zwrócić obiekt zawierający wszystkie zapisane dane.

**Waliduje: Wymaganie 8.4**

### Właściwość 5: Round-trip zasobów zewnętrznych

*Dla dowolnego* prawidłowego zasobu tekstowego (CSS, JSON, XML, TXT), pobranie i zcache'owanie zasobu, a następnie odczyt przez `GM_getResourceText(name)` powinno zwrócić identyczną zawartość tekstową jak oryginalne źródło.

**Waliduje: Wymaganie 17.6**

### Właściwość 6: Poprawność dopasowania wzorców URL

*Dla dowolnego* URL i dowolnego zestawu wzorców (match patterns, wyrażenia regularne, wzorce glob) oraz reguł `@include`/`@exclude`/`@exclude-match`, wynik `InjectionEngine.matchUrl(url, patterns)` powinien być `true` wtedy i tylko wtedy, gdy URL pasuje do co najmniej jednego wzorca `@match`/`@include` ORAZ nie pasuje do żadnego wzorca `@exclude`/`@exclude-match`.

**Waliduje: Wymagania 3.1, 3.3**

### Właściwość 7: Zachowanie kolejności wstrzykiwania skryptów

*Dla dowolnego* zestawu skryptów z przypisaną kolejnością (pole `order`) pasujących do tego samego URL, kolejność wstrzykiwania zwrócona przez `InjectionEngine.getMatchingScripts(url)` powinna być zgodna z kolejnością zdefiniowaną przez użytkownika (rosnąco po `order`).

**Waliduje: Wymaganie 3.5**

### Właściwość 8: Egzekwowanie uprawnień @grant

*Dla dowolnego* skryptu z zestawem deklaracji `@grant` i dowolnej funkcji GM_API, wywołanie funkcji powinno zakończyć się sukcesem wtedy i tylko wtedy, gdy funkcja jest zadeklarowana w `@grant`. Wywołanie funkcji niezadeklarowanej w `@grant` powinno zgłosić błąd z komunikatem wskazującym brakującą deklarację.

**Waliduje: Wymagania 4.8, 4.9**

### Właściwość 9: Izolacja danych storage między skryptami

*Dla dowolnych* dwóch różnych identyfikatorów skryptów (scriptId_A ≠ scriptId_B) i dowolnego klucza, wartość zapisana przez `GM_setValue` w kontekście skryptu A nie powinna być dostępna przez `GM_getValue` w kontekście skryptu B. Każdy skrypt powinien widzieć wyłącznie własne dane.

**Waliduje: Wymaganie 13.2**

### Właściwość 10: Egzekwowanie domen @connect

*Dla dowolnego* skryptu z zestawem deklaracji `@connect` i dowolnego URL żądania sieciowego, `GM_xmlhttpRequest` powinno zezwolić na żądanie wtedy i tylko wtedy, gdy domena URL jest wymieniona w `@connect`. Żądania do domen spoza `@connect` powinny być blokowane.

**Waliduje: Wymaganie 13.5**

### Właściwość 11: Egzekwowanie czarnej i białej listy domen

*Dla dowolnej* domeny na czarnej liście (z obsługą wzorców wildcard, np. `*.example.com`) i dowolnego skryptu pasującego do tej domeny, `InjectionEngine` nie powinien wstrzykiwać skryptu. Analogicznie, w trybie białej listy, wstrzykiwanie powinno być dozwolone wyłącznie na domenach z białej listy.

**Waliduje: Wymagania 22.2, 22.4**

### Właściwość 12: Weryfikacja integralności SRI

*Dla dowolnej* zawartości binarnej i jej prawidłowego hasha SRI (sha256, sha384 lub sha512), `SecurityManager.verifySRI(content, hash)` powinno zwrócić `true`. *Dla dowolnej* zawartości z niepasującym hashem, weryfikacja powinna zwrócić `false`. Funkcja hashująca powinna być deterministyczna — ten sam input zawsze daje ten sam hash.

**Waliduje: Wymagania 16.4, 16.5**

### Właściwość 13: Spójność hasha zawartości skryptu

*Dla dowolnego* skryptu, obliczenie hasha zawartości (`SecurityManager.computeHash(code)`) powinno być deterministyczne — ten sam kod zawsze daje ten sam hash. Ponadto, *dla dowolnego* niezmodyfikowanego skryptu, hash obliczony przy ładowaniu powinien odpowiadać hashowi zapisanemu przy ostatnim zapisie (round-trip). Zmiana choćby jednego znaku w kodzie powinna skutkować innym hashem.

**Waliduje: Wymagania 43.1, 43.2**

### Właściwość 14: Round-trip kosza skryptów (usunięcie i przywrócenie)

*Dla dowolnego* prawidłowego `UserScript` z powiązanymi danymi GM_API, przeniesienie skryptu do kosza (`moveToTrash`), a następnie przywrócenie (`restoreFromTrash`) powinno zwrócić skrypt do stanu identycznego z oryginałem — zachowując kod, metadane i dane GM_API.

**Waliduje: Wymagania 19.1, 19.3**

### Właściwość 15: Ewaluacja warunków ładowania (AND logic)

*Dla dowolnego* skryptu z kombinacją dyrektyw warunkowych (`@if-element`, `@if-time`, `@if-day`) i dowolnego kontekstu strony (obecność elementów DOM, bieżąca godzina, dzień tygodnia), `InjectionEngine.evaluateConditions()` powinno zwrócić `true` wtedy i tylko wtedy, gdy WSZYSTKIE zadeklarowane warunki są spełnione jednocześnie (logiczne AND). Jeśli choćby jeden warunek nie jest spełniony, skrypt nie powinien być wstrzykiwany.

**Waliduje: Wymagania 29.4, 29.5**


## Obsługa Błędów

### Błędy wykonania skryptów użytkownika
- Każdy skrypt wykonywany w sandboxie jest opakowany w `try/catch` — błąd jednego skryptu nie blokuje pozostałych (Req 3.6)
- Błędy logowane w konsoli rozszerzenia z: nazwą skryptu, URL strony, treścią błędu, numerem linii, timestampem (Req 18.2)
- Skrypty z powtarzającymi się błędami oznaczane wizualnie w popup i options page

### Błędy sieciowe (GM_xmlhttpRequest)
- Timeout per-skryptowy (domyślnie 30s) z konfiguracją w NetworkSandbox (Req 42.2)
- Rate limiting — przekroczenie limitu blokuje kolejne żądania z logowaniem ostrzeżenia (Req 42.5)
- Błędy CORS obsługiwane przez background script proxy — nigdy nie eksponowane do content script

### Błędy storage
- IndexedDB niedostępne → fallback na `browser.storage.local` z ostrzeżeniem
- Quota exceeded → powiadomienie użytkownika z sugestią czyszczenia cache/kosza
- Konflikty synchronizacji → dialog wyboru wersji (lokalna/zdalna/merge) (Req 21.4)

### Błędy parsowania nagłówka meta
- Brak wymaganej dyrektywy `@name` → odrzucenie skryptu z komunikatem (Req 15.10)
- Nieprawidłowe wzorce `@match`/`@include` → ostrzeżenie w edytorze, skrypt nie wstrzykiwany na błędne wzorce
- Nieprawidłowy format `@if-time`/`@if-day` → warunek traktowany jako niespełniony z logowaniem ostrzeżenia

### Błędy zasobów zewnętrznych (@require, @resource)
- URL nieosiągalny → ostrzeżenie, skrypt pomijany na stronie (Req 16.3)
- Weryfikacja SRI nieudana → odrzucenie zasobu, log błędu integralności, skrypt pomijany (Req 16.5)
- Cache zasobów niedostępny → ponowne pobranie z sieci

### Błędy integralności
- Hash skryptu nie pasuje → alert użytkownika o wykryciu modyfikacji (Req 43.3)
- Próba edycji zablokowanego skryptu → komunikat o konieczności odblokowania (Req 43.5)

## Strategia Testowania

### Podejście dwutorowe

Projekt stosuje komplementarne podejście testowe:

1. **Testy jednostkowe** — weryfikacja konkretnych przykładów, przypadków brzegowych i warunków błędów
2. **Testy właściwości (property-based testing)** — weryfikacja uniwersalnych właściwości na losowo generowanych danych wejściowych

### Biblioteka property-based testing

Projekt używa **fast-check** (`fc`) — biblioteki property-based testing dla TypeScript/JavaScript.

Konfiguracja:
- Minimum **100 iteracji** per test właściwości (ze względu na losowość generatorów)
- Każdy test właściwości oznaczony komentarzem referencyjnym do dokumentu projektowego
- Format tagu: `Feature: amazon-tampermonkey-firefox, Property {numer}: {opis}`

### Testy jednostkowe (unit tests)

Framework: **Vitest** (szybki, natywne wsparcie TypeScript, kompatybilny z Jest API)

Zakres testów jednostkowych:
- `meta-header-parser.test.ts` — konkretne przykłady parsowania, brakujące dyrektywy, edge cases
- `url-matcher.test.ts` — konkretne wzorce match/glob/regex, przypadki brzegowe
- `domain-matcher.test.ts` — wildcard matching, puste listy, edge cases
- `condition-evaluator.test.ts` — konkretne kombinacje @if-time/@if-day/@if-element
- `sri-verifier.test.ts` — znane hashe, nieprawidłowe formaty, edge cases
- `storage-manager.test.ts` — CRUD operacje z mock IndexedDB
- `crypto-utils.test.ts` — deterministyczność hashowania, znane wektory testowe
- `throttle-debounce.test.ts` — timing, wielokrotne wywołania, anulowanie

### Testy właściwości (property-based tests)

Każda właściwość z sekcji "Właściwości Poprawności" implementowana jako JEDEN test property-based:

| Plik testu | Właściwość | Tag |
|---|---|---|
| `meta-header-roundtrip.prop.ts` | Właściwość 1 | `Feature: amazon-tampermonkey-firefox, Property 1: Meta header parse/format round-trip` |
| `gm-storage-roundtrip.prop.ts` | Właściwość 2 | `Feature: amazon-tampermonkey-firefox, Property 2: GM storage setValue/getValue round-trip` |
| `import-export-roundtrip.prop.ts` | Właściwość 3 | `Feature: amazon-tampermonkey-firefox, Property 3: Import/export round-trip` |
| `gm-storage-roundtrip.prop.ts` | Właściwość 4 | `Feature: amazon-tampermonkey-firefox, Property 4: Tab data save/get round-trip` |
| `gm-storage-roundtrip.prop.ts` | Właściwość 5 | `Feature: amazon-tampermonkey-firefox, Property 5: External resource round-trip` |
| `url-matching.prop.ts` | Właściwość 6 | `Feature: amazon-tampermonkey-firefox, Property 6: URL pattern matching correctness` |
| `url-matching.prop.ts` | Właściwość 7 | `Feature: amazon-tampermonkey-firefox, Property 7: Script injection order preservation` |
| `grant-enforcement.prop.ts` | Właściwość 8 | `Feature: amazon-tampermonkey-firefox, Property 8: @grant access control enforcement` |
| `storage-isolation.prop.ts` | Właściwość 9 | `Feature: amazon-tampermonkey-firefox, Property 9: Per-script storage data isolation` |
| `grant-enforcement.prop.ts` | Właściwość 10 | `Feature: amazon-tampermonkey-firefox, Property 10: @connect domain enforcement` |
| `domain-list.prop.ts` | Właściwość 11 | `Feature: amazon-tampermonkey-firefox, Property 11: Blacklist/whitelist domain enforcement` |
| `hash-integrity.prop.ts` | Właściwość 12 | `Feature: amazon-tampermonkey-firefox, Property 12: SRI hash verification` |
| `hash-integrity.prop.ts` | Właściwość 13 | `Feature: amazon-tampermonkey-firefox, Property 13: Content hash consistency` |
| `import-export-roundtrip.prop.ts` | Właściwość 14 | `Feature: amazon-tampermonkey-firefox, Property 14: Trash delete/restore round-trip` |
| `condition-eval.prop.ts` | Właściwość 15 | `Feature: amazon-tampermonkey-firefox, Property 15: Conditional loading AND logic` |

### Testy integracyjne

Framework: **Vitest** + **webextensions-polyfill** (mock browser API)

Zakres:
- `injection-flow.test.ts` — pełny flow: ładowanie strony → dopasowanie → sandbox → wstrzyknięcie → GM_API
- `live-reload.test.ts` — zapis w edytorze → cleanup starej wersji → wstrzyknięcie nowej
- `sync-conflict.test.ts` — jednoczesna modyfikacja → wykrycie konfliktu → rozwiązanie

### Generatory danych testowych (fast-check arbitraries)

Kluczowe generatory do testów właściwości:
- `arbitraryScriptMetadata()` — losowe obiekty `ScriptMetadata` z prawidłowymi dyrektywami
- `arbitraryMatchPattern()` — losowe wzorce match (`*://*.domain.tld/*`)
- `arbitraryUrl()` — losowe URL-e (http/https, różne domeny, ścieżki, parametry)
- `arbitraryJsonValue()` — losowe wartości JSON-serializowalne (string, number, boolean, null, array, object)
- `arbitraryUserScript()` — losowe obiekty `UserScript` z prawidłowymi metadanymi i kodem
- `arbitraryGrant()` — losowe zestawy deklaracji `@grant` z puli dostępnych GM_API
- `arbitraryDomainPattern()` — losowe wzorce domen z wildcard (`*.example.com`)
- `arbitraryCronExpression()` — losowe wyrażenia cron-like
- `arbitraryConditionSet()` — losowe kombinacje `@if-element`, `@if-time`, `@if-day`
