# Dokument Projektowy — Mapa Myśli

## Spis treści

- [Przegląd](#przegląd)
- [Architektura](#architektura)
- [Komponenty i interfejsy](#komponenty-i-interfejsy)
- [Modele danych](#modele-danych)
- [Właściwości poprawności](#właściwości-poprawności)
- [Obsługa błędów](#obsługa-błędów)
- [Strategia testowania](#strategia-testowania)

---

## Przegląd

Mapa Myśli to interaktywna aplikacja webowa (React + TypeScript) do tworzenia i zarządzania mapami myśli, zintegrowana z ekosystemem Kiro IDE. Aplikacja działa lokalnie w przeglądarce, komunikując się z systemem plików workspace przez Kiro API.

Kluczowe cechy:
- Interaktywna kanwa z węzłami renderowanymi na HTML5 Canvas (React Flow jako silnik grafowy)
- Dwukierunkowa synchronizacja z projektem (File Watcher + Sync Engine)
- Integracja z Kiro (specs, steering, hooks, knowledge, agents)
- AI-powered: rozwijanie węzłów, rozmowa z mapą, wykrywanie luk, ocena scenariuszy
- Wiele widoków: Mind Map, Code Map, Board View, Timeline, Heatmap, Project DNA
- Persystencja: JSON + localStorage backup + snapshoty
- Live Collaboration: WebSocket z CRDT do rozwiązywania konfliktów
- Sonifikacja mapy (Web Audio API)
- Pełna dostępność (WCAG AA, nawigacja klawiaturą, czytnik ekranu)
- Virtual rendering dla map 500+ węzłów

### Decyzje technologiczne

| Aspekt | Wybór | Uzasadnienie |
|--------|-------|-------------|
| Framework UI | React 18 + TypeScript | Ekosystem, typowanie, komponentowość |
| Silnik grafowy | React Flow | Natywne wsparcie dla węzłów, krawędzi, minimapy, pan/zoom; rozszerzalny |
| State management | Zustand | Lekki, immutable updates, middleware (undo/redo, persist) |
| Bundler | Vite | Szybki HMR, natywne wsparcie TS |
| Styling | Tailwind CSS + CSS Modules | Utility-first + izolacja komponentów |
| Canvas rendering | React Flow (SVG/HTML) + Virtual rendering custom | React Flow renderuje węzły jako HTML, krawędzie jako SVG |
| Audio | Web Audio API (Tone.js wrapper) | Sonifikacja mapy |
| Collaboration | WebSocket + Yjs (CRDT) | Synchronizacja w czasie rzeczywistym bez centralnego serwera konfliktów |
| Testy | Vitest + fast-check (PBT) + React Testing Library | Szybkie testy, property-based testing |
| Eksport PDF/PNG/SVG | html-to-image + jsPDF | Renderowanie kanwy do obrazu/PDF |
| Podświetlanie kodu | Prism.js | Lekki, wiele języków |
| Markdown rendering | react-markdown | Renderowanie opisów węzłów |
| Walidacja JSON | Zod | Walidacja schematu danych mapy |

---

## Architektura

### Diagram architektury wysokopoziomowej

```mermaid
graph TB
    subgraph "Mapa Myśli App (React SPA)"
        UI["UI Layer<br/>React Components"]
        Store["State Layer<br/>Zustand Store"]
        Engine["Engine Layer<br/>Sync, Layout, AI"]
        Persist["Persistence Layer<br/>JSON, localStorage"]
    end

    subgraph "Kiro IDE"
        FS["File System<br/>Workspace"]
        KiroAPI["Kiro API<br/>Specs, Steering, Hooks"]
        AI["Kiro AI<br/>Bedrock"]
    end

    subgraph "External"
        WS["WebSocket Server<br/>Collaboration"]
        Audio["Web Audio API"]
    end

    UI --> Store
    Store --> Engine
    Engine --> Persist
    Engine --> KiroAPI
    Engine --> FS
    Engine --> AI
    UI --> Audio
    Store --> WS
```

### Warstwy aplikacji

1. **UI Layer** — Komponenty React: kanwa, panele, toolbary, modale, widoki (Mind Map, Board, Timeline, DNA, Heatmap)
2. **State Layer** — Zustand store z middleware: undo/redo (temporal), persist (localStorage), collaboration (Yjs binding)
3. **Engine Layer** — Logika biznesowa: Sync Engine, Auto Layout, AI Expander, Talk to Map, Gap Detector, Guardian Nodes, Blast Radius, Sonic Map
4. **Persistence Layer** — Serializacja/deserializacja JSON, walidacja Zod, snapshoty, migracje schematu

### Diagram przepływu danych

```mermaid
flowchart LR
    A[User Action] --> B[React Component]
    B --> C[Zustand Action]
    C --> D[Store Update]
    D --> E[React Re-render]
    D --> F[Persistence<br/>debounce 1000ms]
    F --> G[JSON File]
    F --> H[localStorage backup]
    
    I[File Watcher] --> J[Sync Engine]
    J --> C
    
    K[Yjs CRDT] --> C
    C --> K
```

---

## Komponenty i interfejsy

### Struktura plików projektu

```
mapa-mysli/
├── public/
│   └── index.html
├── src/
│   ├── main.tsx                          # Entry point
│   ├── App.tsx                           # Root component, routing
│   ├── components/
│   │   ├── canvas/
│   │   │   ├── MindMapCanvas.tsx         # React Flow canvas wrapper
│   │   │   ├── NodeRenderer.tsx          # Custom node component
│   │   │   ├── EdgeRenderer.tsx          # Custom edge (Bézier curves)
│   │   │   ├── CrossLinkEdge.tsx         # Dashed cross-link edge
│   │   │   ├── GhostNode.tsx            # AI suggestion ghost node
│   │   │   ├── GuardianNode.tsx         # Guardian node with status
│   │   │   ├── Minimap.tsx              # Minimap overlay
│   │   │   └── LassoSelection.tsx       # Multi-select lasso
│   │   ├── panels/
│   │   │   ├── PropertiesPanel.tsx       # Node properties editor
│   │   │   ├── OutlinePanel.tsx          # Hierarchical tree outline
│   │   │   ├── SearchPanel.tsx           # Search nodes
│   │   │   ├── SnapshotPanel.tsx         # Snapshot history
│   │   │   ├── ParticipantsPanel.tsx     # Live collaboration users
│   │   │   ├── GuardianPanel.tsx         # Guardian nodes list
│   │   │   ├── StatsPanel.tsx            # Map statistics
│   │   │   ├── TalkToMapPanel.tsx        # AI conversation panel
│   │   │   ├── SettingsPanel.tsx         # User settings
│   │   │   ├── ConflictResolutionPanel.tsx # Sync conflict resolver
│   │   │   └── VotingPanel.tsx           # Collaborative voting
│   │   ├── toolbar/
│   │   │   ├── MainToolbar.tsx           # Top toolbar
│   │   │   ├── BatchOperationsBar.tsx    # Multi-select actions
│   │   │   └── ZenModeBar.tsx           # Minimal Zen toolbar
│   │   ├── views/
│   │   │   ├── BoardView.tsx             # Kanban board view
│   │   │   ├── TimelineView.tsx          # Timeline view
│   │   │   ├── HeatmapOverlay.tsx        # Heatmap visualization
│   │   │   ├── ProjectDNAView.tsx        # DNA spiral view
│   │   │   ├── PresentationMode.tsx      # Slide presentation
│   │   │   ├── ArchaeologyMode.tsx       # History animation
│   │   │   └── EmotionMapView.tsx        # Emotion tag visualization
│   │   ├── modals/
│   │   │   ├── TemplatePickerModal.tsx   # Template selection
│   │   │   ├── ExportModal.tsx           # Export options
│   │   │   ├── ImportModal.tsx           # Import options
│   │   │   ├── ScenarioSandbox.tsx       # What-If scenarios
│   │   │   └── OnboardingTutorial.tsx    # First-run tutorial
│   │   └── shared/
│   │       ├── ColorPicker.tsx           # Color selector
│   │       ├── CategoryBadge.tsx         # Category icon + label
│   │       ├── EmotionTag.tsx            # Emotion emoji badge
│   │       ├── SyncStatusIcon.tsx        # Sync status indicator
│   │       ├── Toast.tsx                 # Notification toast
│   │       └── SkipNavigation.tsx        # Accessibility skip link
│   ├── store/
│   │   ├── mapStore.ts                   # Main Zustand store
│   │   ├── selectors.ts                  # Derived state selectors
│   │   ├── middleware/
│   │   │   ├── undoRedo.ts              # Temporal undo/redo middleware
│   │   │   ├── persist.ts              # Auto-save middleware
│   │   │   └── collaboration.ts        # Yjs sync middleware
│   │   └── slices/
│   │       ├── nodesSlice.ts            # Node CRUD operations
│   │       ├── edgesSlice.ts            # Edge/branch operations
│   │       ├── crossLinksSlice.ts       # Cross-link operations
│   │       ├── selectionSlice.ts        # Selection state
│   │       ├── viewSlice.ts             # Active view, zoom, pan
│   │       ├── snapshotSlice.ts         # Snapshot management
│   │       ├── settingsSlice.ts         # User settings
│   │       └── collaborationSlice.ts    # Live collaboration state
│   ├── engine/
│   │   ├── syncEngine.ts                # Bidirectional sync logic
│   │   ├── fileWatcher.ts               # File system watcher
│   │   ├── autoLayout.ts                # Layout algorithms
│   │   ├── autoLayout.worker.ts         # Web Worker for heavy layouts
│   │   ├── aiExpander.ts                # AI node expansion
│   │   ├── talkToMap.ts                 # AI conversation engine
│   │   ├── gapDetector.ts              # Missing elements detector
│   │   ├── guardianEngine.ts           # Guardian node checker
│   │   ├── blastRadius.ts              # Impact analysis
│   │   ├── scenarioEngine.ts           # What-If scenario logic
│   │   ├── livingNodes.ts              # Activity pulse calculator
│   │   ├── sonicMap.ts                 # Sonification engine
│   │   ├── codeMapEngine.ts            # Code Map scanner & generator (Req 17)
│   │   └── kiroConnector.ts            # Kiro ecosystem integration
│   ├── persistence/
│   │   ├── serializer.ts               # Map state → JSON
│   │   ├── deserializer.ts             # JSON → Map state
│   │   ├── schema.ts                   # Zod schema + validation
│   │   ├── migration.ts                # Schema version migration
│   │   ├── snapshotManager.ts          # Snapshot CRUD + rotation
│   │   └── localStorageBackup.ts       # localStorage fallback
│   ├── export/
│   │   ├── exportJSON.ts               # JSON export
│   │   ├── exportMarkdown.ts           # Markdown hierarchy export
│   │   ├── exportImage.ts              # PNG/SVG export
│   │   ├── exportPDF.ts                # PDF export (presentation)
│   │   ├── exportVideo.ts              # WebM export (Archaeology Mode)
│   │   ├── importJSON.ts               # JSON import
│   │   └── importMarkdown.ts           # Markdown import
│   ├── collaboration/
│   │   ├── yjsProvider.ts              # Yjs WebSocket provider
│   │   ├── awarenessProtocol.ts        # Cursor/avatar awareness
│   │   └── votingEngine.ts             # Collaborative voting
│   ├── accessibility/
│   │   ├── ariaLabels.ts               # ARIA label generators
│   │   ├── keyboardNavigation.ts       # Keyboard nav handlers
│   │   ├── screenReaderAnnouncer.ts    # Live region announcements
│   │   └── highContrast.ts             # High contrast theme
│   ├── hooks/
│   │   ├── useMapStore.ts              # Store hook with selectors
│   │   ├── useAutoSave.ts             # Auto-save hook
│   │   ├── useKeyboardShortcuts.ts    # Keyboard shortcuts
│   │   ├── useClipboard.ts            # Copy/cut/paste
│   │   ├── useMultiSelect.ts          # Multi-selection logic
│   │   ├── useDragAndDrop.ts          # Reparenting drag & drop
│   │   └── useOnboarding.ts           # Tutorial state
│   ├── types/
│   │   ├── node.ts                     # Node types
│   │   ├── edge.ts                     # Edge types
│   │   ├── map.ts                      # Map state types
│   │   ├── settings.ts                 # Settings types
│   │   ├── collaboration.ts            # Collaboration types
│   │   └── kiro.ts                     # Kiro integration types
│   ├── utils/
│   │   ├── idGenerator.ts             # UUID generation
│   │   ├── treeUtils.ts               # Tree traversal helpers
│   │   ├── colorUtils.ts              # Color manipulation
│   │   ├── dateUtils.ts               # Date formatting
│   │   ├── debounce.ts                # Debounce utility
│   │   └── diffEngine.ts             # Snapshot diff calculator
│   ├── constants/
│   │   ├── categories.ts              # Default categories
│   │   ├── emotionTags.ts             # Emotion tag definitions
│   │   ├── templates.ts               # Built-in templates
│   │   ├── palettes.ts                # Color palettes
│   │   └── defaults.ts                # Default settings values
│   └── styles/
│       ├── globals.css                 # Global styles + Tailwind
│       ├── themes/
│       │   ├── light.css              # Light theme variables
│       │   ├── dark.css               # Dark theme variables
│       │   └── highContrast.css       # High contrast theme
│       └── animations.css             # Living nodes, transitions
├── package.json
├── tsconfig.json
├── vite.config.ts
├── tailwind.config.ts
└── vitest.config.ts
```


### Kluczowe komponenty — interfejsy

#### ViewMode (typ widoku mapy)

```typescript
type ViewMode =
  | 'mindmap'        // Klasyczna mapa myśli
  | 'codemap'        // Automatyczna mapa kodu projektu
  | 'board'          // Widok Kanban
  | 'timeline'       // Oś czasu
  | 'dna'            // Spirala DNA — plan vs rzeczywistość
  | 'presentation'   // Tryb prezentacji (slajdy)
  | 'archaeology'    // Tryb archeolog — animacja historii
  | 'heatmap'        // Heatmapa aktywności/priorytetów
  | 'emotion';       // Mapa emocji
```

#### MindMapCanvas (główny komponent kanwy)

```typescript
interface MindMapCanvasProps {
  projectId: string;
  viewMode: ViewMode;
  focusNodeId?: string; // Focus Mode target
  zenMode?: boolean;
}
```

Odpowiedzialność: renderowanie React Flow canvas, obsługa pan/zoom, delegowanie zdarzeń do store.

#### NodeRenderer (renderowanie węzła)

```typescript
interface NodeRendererProps {
  node: MindMapNode;
  isSelected: boolean;
  isMultiSelected: boolean;
  isGhost: boolean; // AI suggestion
  livingNodeState?: LivingNodeState;
  syncStatus?: SyncStatus;
}
```

Renderuje pojedynczy węzeł z: tytułem, ikoną kategorii, emotion tagami, sync status badge, attachment icons, living node animations.

#### Sync Engine (silnik synchronizacji)

```typescript
interface SyncEngine {
  // Start watching project files
  startWatching(projectPath: string): void;
  stopWatching(): void;

  // Manual sync trigger
  syncNow(): Promise<SyncResult>;

  // Handle file system events (debounced 2000ms)
  onFileAdded(filePath: string): void;
  onFileDeleted(filePath: string): void;
  onFileModified(filePath: string): void;
  onFileRenamed(oldPath: string, newPath: string): void;

  // Map → Project generation
  generateFilesFromNode(nodeId: string): Promise<GeneratedFile[]>;

  // Conflict resolution
  resolveConflict(nodeId: string, resolution: ConflictResolution): void;
}
```

#### Kiro Connector (integracja z Kiro)

```typescript
interface KiroConnector {
  // Scan .kiro/ directory
  scanKiroDirectory(projectPath: string): Promise<KiroElement[]>;

  // Provide map context to AI
  getMapContextForAI(): MapContext;

  // Update node status from AI actions
  onAITaskStarted(taskId: string, nodeId: string): void;
  onAITaskCompleted(taskId: string, nodeId: string): void;

  // Generate spec skeleton
  generateSpecSkeleton(nodeTitle: string): Promise<string>;

  // Create cross-links between specs and steering
  detectKiroRelationships(): CrossLink[];
}
```

#### Auto Layout Engine

```typescript
interface AutoLayoutEngine {
  // Apply layout algorithm
  applyLayout(
    nodes: MindMapNode[],
    edges: MindMapEdge[],
    algorithm: LayoutAlgorithm, // 'tree' | 'radial' | 'grid' | 'force-directed'
    pinnedNodeIds: string[]
  ): NodePosition[];

  // Heavy computation in Web Worker (100+ nodes)
  applyLayoutAsync(
    nodes: MindMapNode[],
    edges: MindMapEdge[],
    algorithm: LayoutAlgorithm,
    pinnedNodeIds: string[]
  ): Promise<NodePosition[]>;
}
```

#### AI Expander

```typescript
interface AIExpander {
  // Generate child node suggestions
  expandNode(
    nodeId: string,
    mode: ExpandMode, // 'brainstorm' | 'technical' | 'tasks' | 'risks'
    mapContext: MapContext
  ): Promise<GhostNode[]>;
}
```

#### Talk to Map

```typescript
interface TalkToMap {
  // Start conversation with node context
  startConversation(nodeId: string): ConversationSession;

  // Send message in conversation
  sendMessage(sessionId: string, message: string): Promise<AIResponse>;

  // Get quick-access questions
  getQuickQuestions(nodeId: string): string[];

  // Get conversation history for node
  getHistory(nodeId: string): ConversationMessage[];
}
```

#### Blast Radius Analyzer

```typescript
interface BlastRadiusAnalyzer {
  // Analyze impact of changing a node
  analyze(nodeId: string): BlastRadiusResult;

  // Compare two nodes' blast radius
  compare(nodeIdA: string, nodeIdB: string): BlastRadiusComparison;
}

interface BlastRadiusResult {
  sourceNodeId: string;
  directImpact: string[];    // Red zone
  indirectImpact: string[];  // Orange zone
  distantImpact: string[];   // Yellow zone
  impactScore: number;       // 0-100
}
```

#### Gap Detector (wykrywanie luk — Wymaganie 36)

```typescript
interface GapDetector {
  // Analyze map structure against typical project patterns
  analyze(mapState: MindMapState): Promise<GapAnalysisResult>;

  // Get patterns for detected tech stack (e.g. React, Node.js, Python)
  getPatterns(techStack: string[]): ProjectPattern[];

  // Generate ghost nodes with suggestions for missing elements
  generateSuggestions(): GhostNode[];

  // Accept a suggestion — convert ghost node to real node
  acceptSuggestion(suggestionId: string): MindMapNode;

  // Reject a suggestion — hide ghost node, don't suggest again in session
  rejectSuggestion(suggestionId: string): void;

  // Generate summary report: gaps per category, coverage %, accepted suggestions
  generateReport(): GapReport;
}

interface GapAnalysisResult {
  gaps: DetectedGap[];
  coveragePercent: number;
  techStack: string[];
}

interface DetectedGap {
  id: string;
  category: 'error-handling' | 'security' | 'monitoring' | 'logging'
    | 'testing' | 'documentation' | 'ci-cd' | 'rate-limiting' | 'validation';
  priority: 'critical' | 'important' | 'optional';
  description: string;
  suggestedParentNodeId: string;
}

interface GapReport {
  totalGaps: number;
  gapsPerCategory: Record<string, number>;
  coveragePercent: number;
  acceptedSuggestions: string[];
  rejectedSuggestions: string[];
}
```

#### Guardian Engine (silnik strażników — Wymaganie 33)

```typescript
interface GuardianEngine {
  // Create a new guardian with check config
  createGuardian(config: GuardianConfig): string; // returns guardianId

  // Check a single guardian's condition against current project state
  checkGuardian(guardianId: string): Promise<GuardianCheckResult>;

  // Check all guardians and update their statuses
  checkAllGuardians(): Promise<GuardianCheckResult[]>;

  // Get violation history for a specific guardian
  getViolations(guardianId: string): GuardianViolation[];

  // Start periodic checking (default every 30s)
  startPeriodicCheck(intervalMs?: number): void;

  // Stop periodic checking
  stopPeriodicCheck(): void;
}

interface GuardianCheckResult {
  guardianId: string;
  status: 'ok' | 'violated';
  checkedAt: string;
  violatingFiles?: string[];
  actualValue?: number | string;
}
```

#### Scenario Engine (silnik scenariuszy What-If — Wymaganie 35)

```typescript
interface ScenarioEngine {
  // Create an editable copy of a branch as a scenario
  createScenario(branchNodeId: string): Scenario;

  // Get all scenarios for a branch (max 4)
  getScenarios(branchNodeId: string): Scenario[];

  // Evaluate scenarios with AI (complexity, risk, estimated time)
  evaluateScenarios(scenarioIds: string[]): Promise<ScenarioEvaluation[]>;

  // Apply chosen scenario — replace original branch, create snapshot backup
  applyScenario(scenarioId: string): void;

  // Discard all scenarios for a branch, restore original view
  discardScenarios(branchNodeId: string): void;
}

interface Scenario {
  id: string;
  branchNodeId: string;
  label: string; // "Scenariusz 1", "Scenariusz 2", etc.
  nodes: Record<string, MindMapNode>;
  edges: Record<string, MindMapEdge>;
  createdAt: string;
}

interface ScenarioEvaluation {
  scenarioId: string;
  complexity: number;  // 1-10
  riskLevel: number;   // 1-10
  estimatedTime: string;
  aiNotes: string;
}
```

#### Living Nodes Engine (silnik żywych węzłów — Wymaganie 28)

```typescript
interface LivingNodesEngine {
  // Calculate Activity Pulse for a single node
  calculatePulse(nodeId: string): ActivityPulse;

  // Calculate Activity Pulse for all nodes in the map
  calculateAllPulses(): Record<string, ActivityPulse>;

  // Get visual state for a living node (pulsing, fading, shaking)
  getLivingNodeState(nodeId: string): LivingNodeState;

  // Update edit count when node or linked file is modified
  updateEditCount(nodeId: string): void;
}

type LivingNodeState =
  | { type: 'pulsing'; frequency: number }   // Active editing — 1 cycle / 2s
  | { type: 'fading'; opacity: number; scale: number } // Inactive 7+ days
  | { type: 'shaking'; amplitude: number; frequency: number } // Errors detected
  | { type: 'normal' };

interface ActivityPulse {
  nodeId: string;
  editCount7d: number;
  lastInteractionAt: string;
  linkedFileStatus: 'ok' | 'error' | 'none';
  pulseScore: number; // 0-100, deterministic
}
```

#### Code Map Engine (silnik mapy kodu — Wymaganie 17)

```typescript
interface CodeMapEngine {
  // Scan project source files and generate code map nodes
  scanProject(projectPath: string): Promise<CodeMapNode[]>;

  // Detect import dependencies for a specific file
  detectImports(filePath: string): Promise<string[]>;

  // Generate full MindMapState from project structure
  generateCodeMap(projectPath: string): Promise<MindMapState>;

  // Handle file modification — mark corresponding node as modified
  onFileModified(filePath: string): void;

  // Open file in Kiro editor
  openFileInEditor(filePath: string): void;
}

interface CodeMapNode {
  filePath: string;
  type: 'directory' | 'file' | 'class' | 'function';
  name: string;
  imports: string[];
  lastModified: string;
}
```

#### Video Exporter (eksport wideo — Wymaganie 32)

```typescript
interface VideoExporter {
  // Start recording canvas element as WebM video
  startRecording(canvasElement: HTMLElement): void;

  // Stop recording and return WebM blob
  stopRecording(): Promise<Blob>;

  // Export snapshots as PNG image sequence
  exportAsImageSequence(snapshots: Snapshot[]): Promise<Blob[]>;
}
```

#### Sonic Map Engine

```typescript
interface SonicMapEngine {
  // Initialize audio context
  initialize(): Promise<void>;

  // Set sonification mode
  setMode(mode: SonicMode): void; // 'ambient' | 'interactive' | 'melody'

  // Play sound for node interaction
  playNodeSound(node: MindMapNode, interaction: 'hover' | 'click' | 'zoom'): void;

  // Crossfade between branches
  crossfadeToBranch(branchId: string, durationMs: number): void;

  // Set volume (0-1)
  setVolume(volume: number): void;

  // Cleanup
  dispose(): void;
}
```

---

## Modele danych

### Główny model stanu mapy

```typescript
interface MindMapState {
  id: string;                    // UUID mapy
  projectId: string;             // ID projektu w workspace
  projectName: string;           // Nazwa projektu
  schemaVersion: number;         // Wersja schematu (migracje)
  createdAt: string;             // ISO 8601
  updatedAt: string;             // ISO 8601

  nodes: Record<string, MindMapNode>;
  edges: Record<string, MindMapEdge>;
  crossLinks: Record<string, CrossLink>;

  rootNodeId: string;            // ID węzła korzenia
  settings: MapSettings;
  metadata: MapMetadata;
}
```

### Model węzła

```typescript
interface MindMapNode {
  id: string;                    // UUID
  parentId: string | null;       // null for root
  title: string;
  description: string;           // Markdown
  position: { x: number; y: number };
  pinned: boolean;               // Pinned for auto-layout

  // Classification
  category: CategoryId | null;
  tags: string[];
  emotionTags: EmotionTagId[];   // Max 3

  // Visual
  backgroundColor: string;      // Hex color
  textColor: string;             // Hex color
  customBranchColor: string | null;

  // Status
  status: NodeStatus;            // 'active' | 'done' | 'blocked' | 'orphaned'
  syncStatus: SyncStatus;        // 'synced' | 'pending' | 'conflict' | 'orphaned' | 'none'
  linkedFilePath: string | null; // Path to project file

  // Attachments
  attachments: Attachment[];

  // Dates
  startDate: string | null;      // ISO 8601 (for Timeline)
  deadline: string | null;       // ISO 8601 (for Timeline)
  priority: number;              // 0-10 (for Heatmap)

  // Activity
  createdAt: string;
  updatedAt: string;
  editCount7d: number;           // Edits in last 7 days (Living Nodes)

  // Guardian Node specific
  guardianConfig: GuardianConfig | null;

  // Conversation history
  conversationHistory: ConversationMessage[];

  // Voting
  votes: number;
}
```

### Model krawędzi (gałęzi)

```typescript
interface MindMapEdge {
  id: string;
  sourceId: string;              // Parent node ID
  targetId: string;              // Child node ID
  color: string | null;          // null = inherit from parent
  label: string | null;
}
```

### Model linku krzyżowego

```typescript
interface CrossLink {
  id: string;
  sourceId: string;
  targetId: string;
  label: string | null;          // Relationship type
  relationType: RelationType;    // 'depends-on' | 'blocks' | 'related' | 'auto-kiro'
}

type RelationType = 'depends-on' | 'blocks' | 'related' | 'auto-kiro';
```

### Model snapshotu

```typescript
interface Snapshot {
  id: string;
  mapId: string;
  name: string;
  description: string;
  createdAt: string;             // ISO 8601
  isAutomatic: boolean;          // Auto-save vs manual
  data: MindMapState;            // Full map state
}
```

### Model kategorii

```typescript
interface Category {
  id: CategoryId;
  name: string;
  color: string;                 // Hex color
  icon: string;                  // Emoji or icon name
  isBuiltIn: boolean;
}

// Built-in categories
type BuiltInCategory =
  | 'feature' | 'bug' | 'idea' | 'research'
  | 'task' | 'question' | 'decision' | 'risk';
```

### Model emotion tag

```typescript
interface EmotionTag {
  id: EmotionTagId;
  emoji: string;
  name: string;
  sentiment: 'positive' | 'negative' | 'neutral';
}

// Predefined emotion tags
const EMOTION_TAGS: EmotionTag[] = [
  { id: 'frustration', emoji: '😤', name: 'frustracja', sentiment: 'negative' },
  { id: 'uncertainty', emoji: '🤔', name: 'niepewność', sentiment: 'negative' },
  { id: 'eureka',      emoji: '💡', name: 'eureka',      sentiment: 'positive' },
  { id: 'urgent',      emoji: '⚡', name: 'pilne',       sentiment: 'neutral' },
  { id: 'key',         emoji: '🎯', name: 'kluczowe',    sentiment: 'neutral' },
  { id: 'satisfaction', emoji: '😊', name: 'satysfakcja', sentiment: 'positive' },
  { id: 'critical',    emoji: '🔥', name: 'krytyczne',   sentiment: 'negative' },
];
```

### Model Guardian Node

```typescript
interface GuardianConfig {
  name: string;
  description: string;
  checkType: GuardianCheckType;
  threshold: number | string;    // Number for size/count, string for regex/path
  status: 'ok' | 'violated';
  lastCheckedAt: string;
  violationHistory: GuardianViolation[];
}

type GuardianCheckType =
  | 'max-file-lines'
  | 'max-directory-depth'
  | 'required-file-exists'
  | 'file-naming-pattern'
  | 'max-import-dependencies';

interface GuardianViolation {
  detectedAt: string;
  files: string[];
  actualValue: number | string;
  threshold: number | string;
}
```

### Model załącznika

```typescript
interface Attachment {
  id: string;
  type: 'markdown' | 'image' | 'url' | 'code';
  content: string;               // Markdown text, base64 image, URL, or code
  language?: string;             // For code snippets
  fileName?: string;
  createdAt: string;
}
```

### Model ustawień

```typescript
interface MapSettings {
  // General
  language: 'pl' | 'en';
  autoSaveIntervalMs: number;    // Default: 1000

  // Appearance
  theme: 'light' | 'dark' | 'auto';
  defaultPalette: string;
  defaultLayout: LayoutAlgorithm;
  nodeSize: 'small' | 'medium' | 'large';

  // Editing
  defaultCategory: CategoryId | null;
  deleteConfirmation: boolean;

  // Sync
  fileWatcherEnabled: boolean;
  fileWatcherDebounceMs: number; // Default: 2000
  ignoredPaths: string[];

  // AI
  defaultExpandMode: ExpandMode;
  autoSuggestionsEnabled: boolean;
  autoGapDetector: boolean;

  // Accessibility
  animationsEnabled: boolean;
  highContrastMode: boolean;
  fontSize: 'small' | 'medium' | 'large';

  // Sound
  sonicMapEnabled: boolean;
  sonicMapVolume: number;        // 0-1
  sonicMapMode: SonicMode;
}
```

### Model metadanych mapy (MapMetadata)

```typescript
interface MapMetadata {
  totalNodes: number;            // Łączna liczba węzłów
  maxDepth: number;              // Maksymalna głębokość drzewa
  categoryCount: number;         // Liczba unikalnych kategorii w użyciu
  crossLinkCount: number;        // Liczba linków krzyżowych
  lastSnapshotAt: string | null; // ISO 8601 — data ostatniego snapshotu
  completionPercent: number;     // done nodes / total nodes * 100
}
```

### Model współpracy

```typescript
interface CollaborationSession {
  sessionId: string;
  hostUserId: string;
  shareLink: string;
  participants: Participant[];
  isVotingActive: boolean;
  votingConfig?: VotingConfig;
}

interface Participant {
  userId: string;
  displayName: string;
  avatarUrl: string;
  cursorPosition: { x: number; y: number };
  activeNodeId: string | null;
  isOnline: boolean;
}

interface VotingConfig {
  votesPerParticipant: number;   // 1-10, default 5
  isAnonymous: boolean;
  timeLimitSeconds: number | null;
  startedAt: string;
}
```

### Schemat JSON pliku mapy (Zod)

```typescript
import { z } from 'zod';

const MindMapNodeSchema = z.object({
  id: z.string().uuid(),
  parentId: z.string().uuid().nullable(),
  title: z.string().min(1),
  description: z.string(),
  position: z.object({ x: z.number(), y: z.number() }),
  pinned: z.boolean(),
  category: z.string().nullable(),
  tags: z.array(z.string()),
  emotionTags: z.array(z.string()).max(3),
  backgroundColor: z.string().regex(/^#[0-9a-fA-F]{6}$/),
  textColor: z.string().regex(/^#[0-9a-fA-F]{6}$/),
  customBranchColor: z.string().regex(/^#[0-9a-fA-F]{6}$/).nullable(),
  status: z.enum(['active', 'done', 'blocked', 'orphaned']),
  syncStatus: z.enum(['synced', 'pending', 'conflict', 'orphaned', 'none']),
  linkedFilePath: z.string().nullable(),
  attachments: z.array(z.object({
    id: z.string().uuid(),
    type: z.enum(['markdown', 'image', 'url', 'code']),
    content: z.string(),
    language: z.string().optional(),
    fileName: z.string().optional(),
    createdAt: z.string().datetime(),
  })),
  startDate: z.string().datetime().nullable(),
  deadline: z.string().datetime().nullable(),
  priority: z.number().min(0).max(10),
  createdAt: z.string().datetime(),
  updatedAt: z.string().datetime(),
  editCount7d: z.number().min(0),
  guardianConfig: z.object({
    name: z.string(),
    description: z.string(),
    checkType: z.enum([
      'max-file-lines', 'max-directory-depth', 'required-file-exists',
      'file-naming-pattern', 'max-import-dependencies'
    ]),
    threshold: z.union([z.number(), z.string()]),
    status: z.enum(['ok', 'violated']),
    lastCheckedAt: z.string().datetime(),
    violationHistory: z.array(z.object({
      detectedAt: z.string().datetime(),
      files: z.array(z.string()),
      actualValue: z.union([z.number(), z.string()]),
      threshold: z.union([z.number(), z.string()]),
    })),
  }).nullable(),
  conversationHistory: z.array(z.object({
    role: z.enum(['user', 'assistant']),
    content: z.string(),
    timestamp: z.string().datetime(),
  })),
  votes: z.number().min(0),
});

const MindMapStateSchema = z.object({
  id: z.string().uuid(),
  projectId: z.string(),
  projectName: z.string(),
  schemaVersion: z.number().int().positive(),
  createdAt: z.string().datetime(),
  updatedAt: z.string().datetime(),
  nodes: z.record(z.string(), MindMapNodeSchema),
  edges: z.record(z.string(), z.object({
    id: z.string().uuid(),
    sourceId: z.string().uuid(),
    targetId: z.string().uuid(),
    color: z.string().regex(/^#[0-9a-fA-F]{6}$/).nullable(),
    label: z.string().nullable(),
  })),
  crossLinks: z.record(z.string(), z.object({
    id: z.string().uuid(),
    sourceId: z.string().uuid(),
    targetId: z.string().uuid(),
    label: z.string().nullable(),
    relationType: z.enum(['depends-on', 'blocks', 'related', 'auto-kiro']),
  })),
  rootNodeId: z.string().uuid(),
  settings: z.object({}).passthrough(), // Settings validated separately
  metadata: z.object({}).passthrough(),
});
```

### Ścieżki plików persystencji

| Plik | Ścieżka | Opis |
|------|---------|------|
| Mapa główna | `.kiro/specs/{projekt}/mindmap.json` | Stan mapy (MindMapState) |
| Snapshoty | `.kiro/specs/{projekt}/mindmap-snapshots/` | Katalog z plikami snapshot-{id}.json |
| Szablony | `.kiro/knowledge/mindmap-templates/` | Szablony niestandardowe |
| Ustawienia | `.kiro/knowledge/mindmap-settings.json` | Ustawienia użytkownika |
| Głosowania | `.kiro/specs/{projekt}/mindmap-votes.json` | Historia głosowań |


---

## Właściwości poprawności (Correctness Properties)

*Właściwość poprawności (property) to cecha lub zachowanie, które powinno być prawdziwe we wszystkich prawidłowych wykonaniach systemu — formalny opis tego, co system powinien robić. Właściwości stanowią most między specyfikacjami czytelnymi dla człowieka a gwarancjami poprawności weryfikowalnymi maszynowo.*

<!-- Prework Analysis Summary:
Requirements 1-46 analyzed. Key testable properties identified:
- Serialization round-trips (Req 14.4, 24.4)
- Tree structure invariants (Req 2, 40, 42)
- Undo/redo consistency (Req 16)
- Filter/search correctness (Req 5.4, 13.3)
- Snapshot management (Req 9)
- Cross-link cycle detection (Req 8.5)
- Blast radius computation (Req 34)
- Guardian node validation (Req 33)
- Category/tag assignment (Req 5)
- Reparenting constraints (Req 40.6)
- Clipboard operations (Req 42)
- Batch operations atomicity (Req 41)
- Auto-layout pinned nodes (Req 3.4)
- Emotion tag limits (Req 31.3)
- Voting tallies (Req 39)
- Markdown export hierarchy (Req 14.3)
- Living node activity pulse (Req 28.5)
- Settings persistence round-trip (Req 44)
- Virtual rendering correctness (Req 45.2)
- Sync status consistency (Req 25)
Non-testable: UI aesthetics, animation timing, AI response quality, 
collaboration latency, audio quality, presentation visual effects -->

### Property 1: Serializacja/deserializacja mapy (round-trip)

*Dla dowolnego* prawidłowego stanu mapy (MindMapState), serializacja do JSON a następnie deserializacja SHALL odtworzyć stan identyczny z oryginałem — wszystkie węzły, krawędzie, linki krzyżowe, pozycje, kolory, kategorie i metadane muszą być zachowane.

**Validates: Requirements 14.4, 24.4**

### Property 2: Eksport/import JSON (round-trip)

*Dla dowolnej* prawidłowej mapy, eksport do formatu JSON a następnie import SHALL odtworzyć mapę identyczną z oryginałem — struktura drzewa, właściwości węzłów i relacje muszą być zachowane.

**Validates: Requirements 14.4**

### Property 3: Eksport Markdown generuje poprawną hierarchię nagłówków

*Dla dowolnej* mapy z węzłami o głębokości 1-6, eksport do Markdown SHALL generować nagłówki H1-H6 odpowiadające poziomom zagnieżdżenia, gdzie każdy węzeł pojawia się jako nagłówek z tytułem, a opis jako treść pod nagłówkiem.

**Validates: Requirements 14.3**

### Property 4: Walidacja schematu JSON odrzuca nieprawidłowe dane

*Dla dowolnego* obiektu JSON niezgodnego ze schematem MindMapState (brakujące pola, nieprawidłowe typy, nieprawidłowe UUID, kolory spoza formatu hex), walidacja Zod SHALL zwrócić błąd z opisem lokalizacji problemu.

**Validates: Requirements 24.3, 14.5**

### Property 5: Dodanie węzła zwiększa liczbę węzłów o 1

*Dla dowolnej* mapy i dowolnego prawidłowego węzła nadrzędnego, dodanie nowego węzła jako dziecka SHALL zwiększyć liczbę węzłów w mapie o dokładnie 1, a nowy węzeł SHALL mieć parentId wskazujący na węzeł nadrzędny.

**Validates: Requirements 2.2**

### Property 6: Usunięcie węzła usuwa go wraz z potomkami

*Dla dowolnego* węzła w mapie, usunięcie go SHALL usunąć ten węzeł oraz wszystkich jego potomków (rekurencyjnie), a łączna liczba usuniętych węzłów SHALL być równa rozmiarowi poddrzewa.

**Validates: Requirements 2.3**

### Property 7: Undo/Redo jest odwrotnością

*Dla dowolnej* sekwencji operacji na mapie, wykonanie operacji a następnie Undo SHALL przywrócić mapę do stanu sprzed operacji. Wykonanie Undo a następnie Redo SHALL przywrócić stan po operacji. (round-trip)

**Validates: Requirements 16.2, 16.3**

### Property 8: Nowa operacja po Undo czyści redo stack

*Dla dowolnej* mapy z niepustym redo stack, wykonanie nowej operacji (innej niż undo/redo) SHALL wyczyścić redo stack — po tej operacji Redo nie powinno być dostępne.

**Validates: Requirements 16.5**

### Property 9: Reparenting zachowuje poddrzewo

*Dla dowolnego* węzła i dowolnego prawidłowego węzła docelowego (nie będącego potomkiem przenoszonego), operacja reparenting SHALL przenieść węzeł wraz ze wszystkimi potomkami, zachowując ich wzajemne relacje parent-child i metadane. Łączna liczba węzłów w mapie SHALL pozostać niezmieniona.

**Validates: Requirements 40.1, 40.3**

### Property 10: Reparenting do własnego potomka jest zablokowany

*Dla dowolnego* węzła i dowolnego jego potomka, próba przeniesienia węzła do tego potomka SHALL zostać odrzucona — operacja nie powinna zmienić stanu mapy.

**Validates: Requirements 40.6**

### Property 11: Kopiuj/Wklej generuje nowe unikalne ID

*Dla dowolnego* zestawu skopiowanych węzłów, po wklejeniu każdy wklejony węzeł SHALL mieć nowe unikalne UUID różne od oryginałów i różne od siebie nawzajem, zachowując przy tym tytuł, opis, kategorię, tagi, kolory i załączniki oryginałów.

**Validates: Requirements 42.4**

### Property 12: Kopiuj/Wklej pomija linki krzyżowe

*Dla dowolnego* zestawu skopiowanych węzłów posiadających linki krzyżowe, po wklejeniu żaden z wklejonych węzłów nie SHALL posiadać linków krzyżowych z oryginalnych węzłów.

**Validates: Requirements 42.5**

### Property 13: Filtr kategorii wyświetla tylko pasujące węzły

*Dla dowolnej* mapy i dowolnej wybranej kategorii, po aktywacji filtra, zbiór podświetlonych węzłów SHALL być dokładnie równy zbiorowi węzłów posiadających tę kategorię. Wszystkie pozostałe węzły SHALL być wyszarzone.

**Validates: Requirements 5.4**

### Property 14: Wyszukiwanie węzłów zwraca poprawne wyniki

*Dla dowolnej* mapy i dowolnego zapytania tekstowego, wyniki wyszukiwania SHALL zawierać wyłącznie węzły, których tytuł, opis, kategoria lub tagi zawierają zapytanie (case-insensitive). Żaden pasujący węzeł nie SHALL być pominięty.

**Validates: Requirements 13.3**

### Property 15: Wykrywanie cykli w linkach krzyżowych

*Dla dowolnego* grafu linków krzyżowych typu "depends-on" lub "blocks", algorytm wykrywania cykli SHALL zwrócić true wtedy i tylko wtedy, gdy graf zawiera cykl. Dla grafów acyklicznych SHALL zwrócić false.

**Validates: Requirements 8.5**

### Property 16: Snapshot przywrócenie + backup

*Dla dowolnej* mapy i dowolnego snapshotu, przywrócenie snapshotu SHALL zastąpić aktualną mapę stanem snapshotu ORAZ utworzyć nowy snapshot aktualnego stanu jako backup. Liczba snapshotów SHALL wzrosnąć o 1.

**Validates: Requirements 9.5**

### Property 17: Rotacja snapshotów zachowuje limit

*Dla dowolnej* mapy z 50 snapshotami, dodanie nowego automatycznego snapshotu SHALL usunąć najstarszy automatyczny snapshot, utrzymując łączną liczbę snapshotów na maksymalnie 50. Ręczne snapshoty nie SHALL być usuwane przez rotację.

**Validates: Requirements 9.3**

### Property 18: Emotion tag limit — maksymalnie 3 na węzeł

*Dla dowolnego* węzła, przypisanie emotion tagów SHALL ograniczyć ich liczbę do maksymalnie 3. Próba dodania czwartego tagu SHALL zostać odrzucona lub zastąpić najstarszy.

**Validates: Requirements 31.3**

### Property 19: Auto-layout zachowuje przypięte węzły

*Dla dowolnej* mapy z węzłami oznaczonymi jako pinned, po wykonaniu auto-layout pozycje węzłów pinned SHALL pozostać niezmienione. Tylko węzły nie-pinned mogą zmienić pozycję.

**Validates: Requirements 3.4**

### Property 20: Batch operations jako jedna operacja undo

*Dla dowolnej* grupy zaznaczonych węzłów i dowolnej operacji grupowej (zmiana koloru, kategorii, usunięcie), wykonanie operacji SHALL być rejestrowane jako jedna operacja w historii undo. Jedno Ctrl+Z SHALL cofnąć całą operację grupową.

**Validates: Requirements 41.7**

### Property 21: Blast Radius — strefy wpływu są poprawnie zagnieżdżone

*Dla dowolnego* węzła, zbiór węzłów w strefie bezpośredniej (direct) SHALL być podzbiorem wszystkich dotkniętych węzłów. Zbiór węzłów w strefie pośredniej SHALL zawierać tylko węzły w odległości 2 od źródła. Strefy nie SHALL się nakładać.

**Validates: Requirements 34.1, 34.2**

### Property 22: Impact Score mieści się w zakresie 0-100

*Dla dowolnego* węzła w dowolnej mapie, obliczony Impact Score SHALL być liczbą z zakresu [0, 100]. Węzeł bez żadnych zależności SHALL mieć Impact Score 0. Węzeł z maksymalną liczbą zależności SHALL mieć Impact Score bliski 100.

**Validates: Requirements 34.5**

### Property 23: Guardian Node wykrywa naruszenia poprawnie

*Dla dowolnego* Guardian Node z warunkiem "max-file-lines" i dowolnego pliku, jeśli plik przekracza próg linii, status strażnika SHALL być "violated". Jeśli plik nie przekracza progu, status SHALL być "ok".

**Validates: Requirements 33.3, 33.4, 33.5**

### Property 24: Board View ↔ Mind Map synchronizacja

*Dla dowolnej* mapy, przełączenie na Board View a następnie przeniesienie karty między kolumnami, a następnie przełączenie z powrotem na Mind Map SHALL odzwierciedlić przeniesienie węzła do odpowiedniej gałęzi. Struktura drzewa SHALL być spójna.

**Validates: Requirements 21.2, 21.4**

### Property 25: Pasek postępu oblicza poprawny procent

*Dla dowolnej* mapy z N węzłami, z których D ma status "done", pasek postępu SHALL wyświetlać wartość D/N * 100 (zaokrągloną). Dla mapy bez węzłów SHALL wyświetlać 0%.

**Validates: Requirements 23.1**

### Property 26: Snapshot diff poprawnie identyfikuje zmiany

*Dla dowolnych* dwóch stanów mapy (aktualny i snapshot), diff SHALL poprawnie identyfikować: węzły dodane (obecne w aktualnym, nieobecne w snapshot), węzły usunięte (nieobecne w aktualnym, obecne w snapshot) i węzły zmodyfikowane (obecne w obu, ale z różnymi właściwościami).

**Validates: Requirements 9.6**

### Property 27: Ustawienia round-trip

*Dla dowolnych* prawidłowych ustawień (MapSettings), serializacja do JSON a następnie deserializacja SHALL odtworzyć identyczne ustawienia.

**Validates: Requirements 44.9**

### Property 28: Propagacja koloru na potomków

*Dla dowolnego* węzła nadrzędnego i zmiany jego koloru z włączoną propagacją, wszystkie węzły potomne bez ręcznie ustawionego koloru SHALL odziedziczyć nowy kolor. Węzły z ręcznie ustawionym kolorem SHALL zachować swój kolor.

**Validates: Requirements 4.3, 4.4**

### Property 29: Głosowanie — suma głosów nie przekracza puli

*Dla dowolnej* sesji głosowania z P uczestnikami i V głosami na uczestnika, suma wszystkich oddanych głosów na wszystkie węzły SHALL być mniejsza lub równa P * V.

**Validates: Requirements 39.2, 39.3**

### Property 30: File Watcher ignoruje wykluczone ścieżki

*Dla dowolnego* zdarzenia systemu plików dotyczącego pliku w katalogu z listy ignorowanych (node_modules, __pycache__, .git, dist, build) lub pasującego do wzorca .gitignore, File Watcher SHALL nie generować żadnej operacji synchronizacji.

**Validates: Requirements 26.2**

### Property 31: Drzewo nawigacji klawiaturowej jest spójne

*Dla dowolnej* mapy, nawigacja klawiaturą (góra/dół = rodzeństwo, lewo = rodzic, prawo = pierwsze dziecko) SHALL być spójna ze strukturą drzewa. Naciśnięcie "lewo" a następnie "prawo" na pierwszym dziecku SHALL wrócić do punktu wyjścia (round-trip).

**Validates: Requirements 43.1**

### Property 32: ARIA labels zawierają wymagane informacje

*Dla dowolnego* węzła, wygenerowany aria-label SHALL zawierać: tytuł węzła, nazwę kategorii (jeśli przypisana), status i poziom zagnieżdżenia w drzewie.

**Validates: Requirements 43.2**

### Property 33: Activity Pulse jest deterministyczny

*Dla dowolnego* węzła z określoną liczbą edycji w ostatnich 7 dniach, datą ostatniej interakcji i statusem powiązanych plików, obliczony Activity Pulse SHALL być deterministyczny — te same dane wejściowe zawsze dają ten sam wynik.

**Validates: Requirements 28.5**

### Property 34: Sync Status jest spójny z powiązaniem pliku

*Dla dowolnego* węzła, jeśli linkedFilePath jest null, syncStatus SHALL być "none". Jeśli linkedFilePath wskazuje na istniejący plik, syncStatus SHALL być "synced" lub "pending". Jeśli plik nie istnieje, syncStatus SHALL być "orphaned".

**Validates: Requirements 25.2, 25.6**

### Property 35: Debounce grupuje zmiany w oknie czasowym

*Dla dowolnej* sekwencji zmian plików wykrytych w oknie 2000ms, File Watcher SHALL zgrupować je jako jedną operację synchronizacji. Liczba operacji sync SHALL być mniejsza lub równa liczbie okien czasowych, nie liczbie zmian.

**Validates: Requirements 26.6**

### Property 36: Scenario Sandbox nie modyfikuje oryginału

*Dla dowolnej* gałęzi i dowolnych modyfikacji w scenariuszu sandbox, oryginalna gałąź SHALL pozostać niezmieniona dopóki użytkownik nie wybierze "Zastosuj". Zamknięcie sandbox bez wyboru SHALL przywrócić oryginalny stan.

**Validates: Requirements 35.1, 35.7**

### Property 37: Timeline wyświetla tylko węzły z datami

*Dla dowolnej* mapy, widok Timeline SHALL wyświetlać wyłącznie węzły posiadające startDate lub deadline. Węzły bez dat nie SHALL pojawiać się na osi czasu.

**Validates: Requirements 22.1**

### Property 38: Kontrast kolorów spełnia WCAG AA

*Dla dowolnej* kombinacji koloru tła i tekstu węzła w trybie normalnym i High Contrast, współczynnik kontrastu SHALL wynosić minimum 4.5:1 dla tekstu i 3:1 dla elementów interfejsu.

**Validates: Requirements 43.4**

### Property 39: Multi-select Ctrl+klik toggle

*Dla dowolnego* zestawu zaznaczonych węzłów, Ctrl+klik na zaznaczonym węźle SHALL usunąć go z zaznaczenia. Ctrl+klik na niezaznaczonym węźle SHALL dodać go do zaznaczenia. Pozostałe zaznaczone węzły SHALL pozostać niezmienione.

**Validates: Requirements 41.1**


---

## Obsługa błędów

### Strategia ogólna

Aplikacja stosuje podejście "fail gracefully" — każdy błąd jest obsługiwany na odpowiednim poziomie, użytkownik jest informowany, a dane są chronione przed utratą.

### Kategorie błędów i reakcje

| Kategoria | Przykład | Reakcja |
|-----------|---------|--------|
| Błąd persystencji | Zapis JSON nie powiódł się | Backup do localStorage, toast z ostrzeżeniem |
| Uszkodzony plik | mindmap.json nieprawidłowy | Komunikat błędu + propozycja odtworzenia z snapshotu |
| Brak miejsca na dysku | Zapis nie powiódł się | Ostrzeżenie + propozycja kompresji snapshotów |
| Timeout AI | AI Expander/Talk to Map > 15s | Komunikat timeout + przycisk "Ponów próbę" |
| Konflikt edycji | Dwa okna edytują tę samą mapę | Mechanizm blokady (lock) z informacją |
| Utrata połączenia | Live Collaboration disconnect | Buforowanie offline + auto-sync po reconnect |
| Uszkodzony snapshot | Snapshot nie ładuje się | Pominięcie + załadowanie następnego prawidłowego |
| Pusty workspace | Brak projektów | Ekran powitalny z opcjami tworzenia/importu |
| Wydajność | 500+ węzłów | Auto-przełączenie na Virtual Rendering |
| Wydajność krytyczna | 1000+ węzłów | Ostrzeżenie + sugestia Focus Mode |

### Warstwy ochrony danych

```mermaid
flowchart TD
    A[Zmiana w mapie] --> B{Auto-save<br/>debounce 1s}
    B --> C[Zapis JSON]
    C -->|Sukces| D[OK]
    C -->|Błąd| E[localStorage backup]
    E --> F[Toast: ostrzeżenie]
    
    G[Co 5 min] --> H[Auto-snapshot]
    H --> I{Limit 50?}
    I -->|Tak| J[Usuń najstarszy auto]
    I -->|Nie| K[Zapisz snapshot]
    J --> K
    
    L[Ctrl+Z] --> M[Undo stack<br/>100 operacji]
```

### Walidacja danych wejściowych

- Wszystkie dane z plików JSON walidowane schematem Zod przy odczycie
- Dane z importu (JSON, Markdown) walidowane przed przetworzeniem
- Dane z WebSocket (collaboration) walidowane przed zastosowaniem
- Załączniki: obrazy max 2MB, walidacja MIME type
- Tytuły węzłów: min 1 znak, sanityzacja HTML (DOMPurify)
- Kolory: walidacja formatu hex (#RRGGBB)
- UUID: walidacja formatu v4

### Error Boundaries (React)

Każdy główny komponent opakowany w React Error Boundary:
- `CanvasErrorBoundary` — błąd kanwy nie crashuje paneli bocznych
- `PanelErrorBoundary` — błąd panelu nie crashuje kanwy
- `EngineErrorBoundary` — błąd silnika (sync, AI) nie crashuje UI
- Fallback UI z przyciskiem "Odśwież komponent" i opcją zgłoszenia błędu


---

## Strategia testowania

### Podejście dualne: testy jednostkowe + testy właściwości

Aplikacja stosuje dwa komplementarne podejścia do testowania:

1. **Testy jednostkowe (unit tests)** — weryfikują konkretne przykłady, edge cases i warunki błędów
2. **Testy właściwości (property-based tests)** — weryfikują uniwersalne właściwości na wielu losowych danych wejściowych

Oba podejścia są wymagane i uzupełniają się nawzajem:
- Testy jednostkowe łapią konkretne bugi w znanych scenariuszach
- Testy właściwości weryfikują ogólną poprawność na szerokim zakresie danych

### Stack testowy

| Narzędzie | Rola |
|-----------|------|
| Vitest | Runner testów, asercje, mockowanie |
| fast-check | Property-based testing (PBT) |
| React Testing Library | Testowanie komponentów React |
| jsdom | Środowisko DOM dla testów |

### Konfiguracja testów właściwości

- Biblioteka PBT: **fast-check**
- Minimum iteracji na test: **100** (konfigurowane przez `fc.assert(..., { numRuns: 100 })`)
- Każdy test właściwości MUSI referencjonować właściwość z dokumentu projektowego
- Format tagu: **Feature: mapa-mysli, Property {numer}: {tytuł}**
- Każda właściwość poprawności MUSI być zaimplementowana przez JEDEN test property-based

### Podział testów

#### Testy właściwości (property-based) — 39 właściwości

Każda z 39 właściwości zdefiniowanych w sekcji "Właściwości poprawności" SHALL być zaimplementowana jako jeden test fast-check. Przykład:

```typescript
import fc from 'fast-check';
import { describe, it } from 'vitest';
import { serialize, deserialize } from '../persistence/serializer';
import { arbitraryMindMapState } from './arbitraries';

describe('Persistence', () => {
  // Feature: mapa-mysli, Property 1: Serializacja/deserializacja mapy (round-trip)
  it('serialize then deserialize produces identical state', () => {
    fc.assert(
      fc.property(arbitraryMindMapState(), (state) => {
        const json = serialize(state);
        const restored = deserialize(json);
        expect(restored).toEqual(state);
      }),
      { numRuns: 100 }
    );
  });
});
```

#### Testy jednostkowe — konkretne przykłady i edge cases

Testy jednostkowe skupiają się na:
- Konkretnych scenariuszach z requirements (np. "pusty workspace wyświetla ekran powitalny")
- Edge cases (pusta mapa, mapa z 1 węzłem, mapa z 1000+ węzłów)
- Warunki błędów (uszkodzony JSON, brak pliku, timeout AI)
- Integracja komponentów (React Testing Library)
- Skróty klawiaturowe (Tab, Enter, Delete, Ctrl+Z, Ctrl+Y)
- Accessibility (aria-labels, focus management, skip navigation)

### Generatory danych testowych (Arbitraries)

Dla testów właściwości potrzebne są generatory losowych danych. Kluczowe generatory:

```typescript
// src/__tests__/arbitraries.ts
import fc from 'fast-check';

// Generate valid hex color
const arbitraryHexColor = () =>
  fc.hexaString({ minLength: 6, maxLength: 6 }).map((s) => `#${s}`);

// Generate valid MindMapNode
const arbitraryNode = () =>
  fc.record({
    id: fc.uuid(),
    parentId: fc.option(fc.uuid()),
    title: fc.string({ minLength: 1, maxLength: 200 }),
    description: fc.string({ maxLength: 2000 }),
    position: fc.record({ x: fc.float(), y: fc.float() }),
    pinned: fc.boolean(),
    category: fc.option(fc.constantFrom(
      'feature', 'bug', 'idea', 'research', 'task', 'question', 'decision', 'risk'
    )),
    tags: fc.array(fc.string({ minLength: 1, maxLength: 50 }), { maxLength: 10 }),
    emotionTags: fc.array(
      fc.constantFrom('frustration', 'uncertainty', 'eureka', 'urgent', 'key', 'satisfaction', 'critical'),
      { maxLength: 3 }
    ),
    backgroundColor: arbitraryHexColor(),
    textColor: arbitraryHexColor(),
    status: fc.constantFrom('active', 'done', 'blocked', 'orphaned'),
    priority: fc.integer({ min: 0, max: 10 }),
  });

// Generate valid tree structure (nodes with consistent parent-child)
const arbitraryTree = (maxDepth = 5, maxChildren = 5) => { /* ... */ };

// Generate valid MindMapState
const arbitraryMindMapState = () => { /* ... */ };
```

### Struktura katalogów testowych

```
mapa-mysli/src/
├── __tests__/
│   ├── arbitraries.ts           # Shared PBT generators
│   ├── persistence/
│   │   ├── serializer.test.ts   # Properties 1, 2, 4
│   │   └── snapshot.test.ts     # Properties 16, 17, 26
│   ├── engine/
│   │   ├── treeOps.test.ts      # Properties 5, 6, 9, 10
│   │   ├── undoRedo.test.ts     # Properties 7, 8, 20
│   │   ├── blastRadius.test.ts  # Properties 21, 22
│   │   ├── guardian.test.ts     # Property 23
│   │   ├── syncEngine.test.ts   # Properties 30, 34, 35
│   │   ├── search.test.ts       # Properties 13, 14
│   │   ├── crossLinks.test.ts   # Property 15
│   │   └── livingNodes.test.ts  # Property 33
│   ├── views/
│   │   ├── boardView.test.ts    # Property 24
│   │   ├── timeline.test.ts     # Property 37
│   │   └── heatmap.test.ts      # Property 25
│   ├── operations/
│   │   ├── clipboard.test.ts    # Properties 11, 12
│   │   ├── multiSelect.test.ts  # Property 39
│   │   ├── reparenting.test.ts  # Properties 9, 10
│   │   └── batchOps.test.ts     # Property 20
│   ├── export/
│   │   ├── exportJson.test.ts   # Property 2
│   │   └── exportMd.test.ts     # Property 3
│   ├── accessibility/
│   │   ├── ariaLabels.test.ts   # Property 32
│   │   ├── contrast.test.ts     # Property 38
│   │   └── keyboard.test.ts     # Property 31
│   ├── collaboration/
│   │   └── voting.test.ts       # Property 29
│   ├── settings/
│   │   └── settings.test.ts     # Property 27
│   └── scenarios/
│       ├── sandbox.test.ts      # Property 36
│       ├── colorProp.test.ts    # Property 28
│       └── layout.test.ts       # Property 19
```
