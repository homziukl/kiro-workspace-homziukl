# Design Document — Chute Auto Reassign

## Overview

System wspomagania decyzji o przepinaniu chutów na sorterze KTW3-ShippingSorter1. Składa się z **7 MCP bridge'ów** (Python) i **skryptu TamperMonkey** (JS) z silnikiem propozycji, walidatorami i wizualizacją.

Główne komponenty:
1. **Foresight MCP Bridge** — Python MCP server pobierający dane WIP z GraphQL API Foresight
2. **STEM MCP Bridge v2** — przebudowany Python MCP server z obsługą REST GET + POST (zamiast GraphQL)
3. **Vinyaas MCP Bridge** — Python MCP server pobierający konfigurację sort codes i stacking filters
4. **SSP MCP Bridge** — Python MCP server z mapowaniem gate→kierunek (Req 26)
5. **QuickSight MCP Bridge** — Python MCP server z danymi historycznymi o wolumenach (Req 30)
6. **Vista/Tantei MCP Bridge** — Python MCP server sprawdzający stan chute'a (pusty/niepusty) (Req 31)
7. **TamperMonkey Script** — userscript łączący dane ze wszystkich źródeł, generujący propozycje przepinań (Advisor mode) z uzasadnieniem, wizualizacją mapy chutów i pełnym audit logiem

Kluczowe decyzje projektowe:
- **Advisor jako domyślny tryb** — system generuje propozycje z uzasadnieniem, operator zatwierdza/odrzuca. Tryb AUTO ukryty za flagą (Req 12, 13)
- Foresight używa jednego dużego dokumentu GraphQL — bridge wysyła go w całości z `operationName` do wyboru operacji
- STEM bridge przechodzi z GraphQL na REST — endpointy POST/DELETE będą stubami do uzupełnienia po przechwyceniu z UI
- TamperMonkey przechwytuje XHR Foresight pasywnie (monkey-patch fetch) zamiast odpytywać osobno
- Przepinania wykonywane sekwencyjnie z 2s delay (nie równolegle)
- **Proximity-based proposals** — propozycje uwzględniają odległość gate→chute z pliku dystansów (Req 25)
- **Direction clustering** — system pilnuje aby chuty tego samego kierunku były fizycznie blisko siebie (Req 27)
- **Container type enforcement** — zamówienia komercyjne TYLKO na pallet/gaylord, NIE cart/ampale (Req 28)
- **Low volume → manual priority** — kierunki z niskim wolumenem preferują chuty manualne/box (Req 29)

## Architecture

### Diagram komponentów

```mermaid
graph TB
    subgraph "Browser (TamperMonkey)"
        TM[TamperMonkey Script]
        UI[Overlay UI + Proposals Panel]
        PE[ProposalEngine]
        RE[Rule Engine]
        AL[Audit Log]
        DB[Debugger]
        ST[State Store<br/>GM_setValue]
        DIM[DistanceManager]
        CA[ClusterAnalyzer]
        CV_MOD[ContainerValidator]
        VA_MOD[VolumeAnalyzer]
    end

    subgraph "Data Sources"
        FG[Foresight GraphQL<br/>WIP & projections]
        SA[STEM REST<br/>chute assignments]
        VA[Vinyaas<br/>sort code definitions]
        SSP_SRC[SSP<br/>gate→direction mapping]
        QS[QuickSight<br/>historical volumes]
        VT[Vista/Tantei<br/>chute status]
    end

    subgraph "MCP Bridges (Python)"
        FB[Foresight Bridge]
        SB[STEM Bridge v2]
        VB[Vinyaas Bridge]
        SSP_B[SSP Bridge]
        QS_B[QuickSight Bridge]
        VT_B[Vista/Tantei Bridge]
    end

    TM -->|intercept XHR| FG
    TM -->|GM_xmlhttpRequest| SA
    TM -->|GM_xmlhttpRequest| VA
    TM -->|GM_xmlhttpRequest| SSP_SRC
    TM -->|GM_xmlhttpRequest| QS
    TM -->|GM_xmlhttpRequest| VT

    FB -->|httpx + cookies| FG
    SB -->|httpx + SSPI| SA
    VB -->|httpx + cookies| VA
    SSP_B -->|httpx + cookies/SSPI| SSP_SRC
    QS_B -->|httpx + cookies/token| QS
    VT_B -->|httpx + cookies/SSPI| VT

    PE --> RE
    PE --> DIM
    PE --> CA
    PE --> CV_MOD
    PE --> VA_MOD
```

### Sequence diagram — przepływ Advisor (domyślny)

```mermaid
sequenceDiagram
    participant F as Foresight GraphQL
    participant TM as TamperMonkey
    participant RE as Rule Engine
    participant PE as ProposalEngine
    participant VT as Vista/Tantei
    participant S as STEM REST API
    participant UI as Proposals Panel
    participant AL as Audit Log
    participant OP as Operator

    F->>TM: XHR intercepted (getFacilityProjections)
    TM->>TM: Parse WIP data, update state
    TM->>S: GM_xmlhttpRequest GET (current rules)
    S-->>TM: Reservations JSON
    TM->>RE: Evaluate rules against state
    RE-->>TM: Triggered rules list

    alt Advisor mode (default)
        TM->>PE: Generate proposals for triggered rules
        PE->>PE: Check distances, clusters, container types, volumes
        PE->>VT: Check chute status (empty/not empty)
        VT-->>PE: ChuteStatus response
        PE-->>TM: Proposal[] with reasoning & priority
        TM->>UI: Display proposals sorted by priority
        OP->>UI: Click "Approve" / "Reject" / "Approve All"
        alt Approve
            UI->>TM: Execute approved proposal
            TM->>S: GM_xmlhttpRequest POST (update reservation)
            S-->>TM: Success/Error
            TM->>AL: Log result with operator decision
        else Reject
            UI->>TM: Mark as rejected
            TM->>AL: Log rejection + optional comment
            TM->>TM: Start cooldown (30 min default)
        else Expire (15 min)
            TM->>AL: Log EXPIRED
        end
    else Dry Run mode
        TM->>AL: Log "WOULD reassign..."
    else Auto mode (hidden behind flag)
        loop For each triggered rule (sequential, 2s delay)
            TM->>S: GM_xmlhttpRequest POST (update reservation)
            S-->>TM: Success/Error
            TM->>AL: Log result
        end
    end
```

## Components and Interfaces

### Component 1: Foresight MCP Bridge

Plik: `mcp-bridges/foresight/mcp_bridge_foresight.py`

Auth: SSO cookies z przeglądarki (browser-cookie3, domena `sort-eu.aka.amazon.com`)

Narzędzia MCP:

| Tool | Input | Output |
|------|-------|--------|
| `foresight_projections` | `site_code`, `sorter_name?` | Drzewo WIP: sorter→chute→SF z pakietami per time bucket |
| `foresight_node_attributes` | `site_code` | Flagi facility (LCOS, COSMIC, CrossBelt, strategies) |
| `foresight_config` | `site_code` | Konfiguracja użytkownika (progi, namespace/key/value) |
| `foresight_dra_plan` | `site_code`, `strategy` | Plan DRA z rekomendacjami i statusami |
| `foresight_sf_stats` | `site_code`, `strategy`, `stacking_filters[]` | slammedVolume + recircVolume per SF |


Kluczowa implementacja — wspólny dokument GraphQL:

```python
# All Foresight operations share ONE query document.
# We send the full document and select operation via operationName.
FORESIGHT_QUERY_DOC = """
query getFacilityProjections($nodeId: String!) {
  facilityProjections(nodeId: $nodeId) {
    id nodeId createdAt
    chuteToVirtualSorterMappings { chuteId virtualSorterId }
    destinations { edges { vertex {
      type name
      packages { id count }
      destinations { edges { vertex {
        type name criticalPullTime
        packages { id count }
        destinations { edges { vertex {
          type name criticalPullTime stackingFilter isMirroredResource
          packages { id count }
        }}}
      }}}
      loosePackages { loosePackages60min { stackingFilter count } }
    }}}
  }
}

query getNodeAttributes($nodeId: String!) {
  nodeAttributes(nodeId: $nodeId) {
    nodeId
    attributes {
      isLcosEnabled isCosmicEnabled isCrossBeltEnabled
      cosmicAttributes { isAutoModeEnabled isCosmicEnabled }
      optimizationStrategyAttributeList { key value { isEnabled isAutoModeEnabled } }
    }
  }
}

query getFacilityConfiguration($nodeId: String!) {
  mostRecentConfiguration(nodeId: $nodeId) {
    nodeId userId createdAt
    configuration { namespace key value }
  }
}

query getResourceAllocationPlan($nodeId: String!, $strategy: String!, $isCosmicAutoModeEnabled: Boolean, $isAutoModeEnabled: Boolean) {
  resourceAllocationPlan(nodeId: $nodeId, strategy: $strategy, isCosmicAutoModeEnabled: $isCosmicAutoModeEnabled, isAutoModeEnabled: $isAutoModeEnabled) {
    planId nodeId createdAt startsAt validTill planStatus
    recommendations {
      recommendationId stackingFilterName recommendationStatus nextCpt isDcm sorterType virtualSorter isActive
      packages { id count }
      currentAllocations { resources { resourceId resourceType resourceLabel status chute { id name type } } }
      proposedAllocations { count resourceType operation chute { id name type }
        proposedResources { resourceId resourceType resourceLabel status chute { id name type } }
      }
    }
  }
}

query getStackingFilterStatistics($nodeId: String!, $strategy: String!, $stackingFilters: [String]!) {
  stackingFilterStatistics(nodeId: $nodeId, strategy: $strategy, stackingFilters: $stackingFilters) {
    stackingFilterName slammedVolume recircVolume
  }
}
""".strip()

async def _foresight_query(operation_name: str, variables: dict, cookies: str) -> dict:
    """Execute a Foresight GraphQL operation."""
    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, verify=False) as client:
        r = await client.post(
            f"{FORESIGHT_BASE_URL}/graphql",
            headers={"Content-Type": "application/json", "Cookie": cookies},
            json={"query": FORESIGHT_QUERY_DOC, "operationName": operation_name, "variables": variables},
        )
        r.raise_for_status()
        return r.json()
```

### Component 2: STEM MCP Bridge v2

Plik: `mcp-bridges/stem/mcp_bridge_stem.py` (zastępuje obecny)

Auth: Kerberos/SSPI (httpx_negotiate_sspi) + CSRF token z `/csrfToken`

Narzędzia MCP:

| Tool | Method | Input | Output |
|------|--------|-------|--------|
| `stem_get_sortation_rules` | GET | `site_code`, `chute?`, `search?` | Lista reservations (chute→direction) |
| `stem_get_equipment` | GET | `site_code`, `equipment_type?`, `search?` | Lista equipment |
| `stem_summary` | GET | `site_code` | Podsumowanie: total, with/without directions |
| `stem_update_rule` | POST | `site_code`, `reservation_id`, `chute_id`, `stacking_filters[]` | Updated reservation |
| `stem_delete_rule` | DELETE | `site_code`, `reservation_id` | Confirmation |

⚠️ `stem_update_rule` i `stem_delete_rule` to stuby do uzupełnienia po przechwyceniu REST calli z UI STEM.

```python
# STUB — to be filled after capturing REST calls from STEM UI
async def _handle_update_rule(args: dict) -> list[TextContent]:
    """Update a sortation rule in STEM via REST POST."""
    # TODO: Capture POST endpoint from browser network tab on
    # https://stem-eu.corp.amazon.com/node/KTW3/sortationRules
    # Expected: POST /api/reservations or similar
    return _error_response(
        "stem_update_rule is a stub. Capture the POST endpoint from STEM UI first.",
        "NOT_IMPLEMENTED",
    )
```

### Component 3: TamperMonkey Script

Plik: `chute-auto-reassign/chute-auto-reassign.user.js`

Moduły wewnętrzne:

| Moduł | Odpowiedzialność |
|-------|-----------------|
| `DataInterceptor` | Monkey-patch `window.fetch` aby przechwytywać odpowiedzi GraphQL z Foresight |
| `StemClient` | Cross-origin fetch do STEM (GM_xmlhttpRequest) — GET rules + POST updates |
| `RuleEngine` | Ewaluacja reguł użytkownika przeciw aktualnemu stanowi |
| `ActionExecutor` | Sekwencyjne wykonywanie przepinań (lub dry run logging) |
| `ProposalEngine` | **NOWY (Req 24)** — generowanie propozycji z uzasadnieniem, priorytetem, zarządzanie lifecycle (approve/reject/expire) |
| `DistanceManager` | **NOWY (Req 25)** — ładowanie/parsowanie pliku dystansów gate→chute, proximity-based scoring |
| `ClusterAnalyzer` | **NOWY (Req 27)** — analiza cluster spread kierunków, wykrywanie rozrzuconych subsortów |
| `ContainerValidator` | **NOWY (Req 28)** — walidacja typu kontenera dla zamówień komercyjnych (pallet/gaylord only) |
| `VolumeAnalyzer` | **NOWY (Req 29)** — wykrywanie kierunków z niskim wolumenem, priorytet manual/box chutów |
| `UIOverlay` | Panel overlay na stronie Foresight — reguły, status, audit log, **proposals panel**, toggle Advisor/DryRun/Auto |
| `StateStore` | Persystencja w GM_setValue — reguły, audit log, ustawienia, **proposals, distances, commercial identifiers** |


#### ProposalEngine — szczegóły (Req 24)

ProposalEngine to centralny moduł trybu Advisor. Przyjmuje listę triggered rules z RuleEngine i generuje Proposal[] z pełnym uzasadnieniem.

Pipeline generowania propozycji:
1. **RuleEngine** → lista triggered rules
2. **DistanceManager** → scoring chutów docelowych wg odległości od gate'a
3. **ClusterAnalyzer** → sprawdzenie czy propozycja nie rozrzuca kierunku
4. **ContainerValidator** → filtrowanie chutów wg typu kontenera (commercial → pallet/gaylord only)
5. **VolumeAnalyzer** → sprawdzenie czy kierunek jest nisko-wolumenowy (→ preferuj manual/box)
6. **Vista/Tantei** → sprawdzenie czy chute źródłowy jest pusty
7. **ProposalEngine** → złożenie Proposal z reasoning, priorytetem i danymi wspierającymi

```typescript
class ProposalEngine {
  private proposals: Map<string, Proposal> = new Map();
  private rejectedCooldowns: Map<string, number> = new Map(); // proposalKey → expiry timestamp

  generateProposals(triggeredRules: TriggeredRule[], context: SystemContext): Proposal[] {
    // 1. Filter out rules in cooldown (rejected recently)
    // 2. For each rule, build Proposal with reasoning
    // 3. Score and prioritize
    // 4. Check Vista/Tantei for chute emptiness
    // 5. Return sorted by priority
  }

  approveProposal(proposalId: string): Promise<ExecutionResult> {
    // Execute the reassignment via StemClient POST
    // Log to AuditLog with operator decision
  }

  rejectProposal(proposalId: string, comment?: string): void {
    // Mark as REJECTED, start cooldown (default 30 min)
    // Log to AuditLog
  }

  approveAll(): Promise<ExecutionResult[]> {
    // Execute all pending proposals sequentially (2s delay)
  }

  expireStaleProposals(): void {
    // Mark proposals older than 15 min as EXPIRED
  }
}
```

#### DistanceManager — szczegóły (Req 25)

Zarządza danymi o odległościach gate→chute. Dane ładowane z pliku CSV/JSON uploadowanego przez operatora.

```typescript
class DistanceManager {
  private distances: Map<string, number> = new Map(); // "gate_id:chute_id" → distance
  private loaded: boolean = false;

  async loadFromFile(file: File): Promise<{ success: boolean; count: number; errors: string[] }> {
    // Parse CSV/JSON, validate columns (gate_id, chute_id, distance)
    // Store in GM_setValue for persistence
  }

  getDistance(gateId: string, chuteId: string): number | null {
    return this.distances.get(`${gateId}:${chuteId}`) ?? null;
  }

  getNearestChutes(gateId: string, limit?: number): { chuteId: string; distance: number }[] {
    // Return chutes sorted by distance from given gate
  }

  isLoaded(): boolean { return this.loaded; }
}
```

#### ClusterAnalyzer — szczegóły (Req 27)

Analizuje rozmieszczenie chutów obsługujących ten sam kierunek. Wykrywa rozrzucone subsort'y.

```typescript
class ClusterAnalyzer {
  private clusterSpreadThreshold: number; // default 50m or 10 positions

  analyzeCluster(direction: string, chutePositions: Map<string, Position>): DirectionCluster {
    // Find all chutes assigned to this direction
    // Calculate max distance between any two chutes (cluster spread)
    // Return cluster info with warning if spread > threshold
  }

  scoreProposalForClustering(
    direction: string,
    targetChute: string,
    existingChutes: string[],
    positions: Map<string, Position>
  ): { score: number; warning?: string } {
    // Score how well targetChute fits into existing cluster
    // Lower distance to existing chutes = higher score
  }
}
```

#### ContainerValidator — szczegóły (Req 28)

Wymusza reguły typu kontenera dla zamówień komercyjnych.

```typescript
class ContainerValidator {
  private commercialIdentifiers: string[] = ['DHL', 'AtPost', 'InPost', 'DPD', 'UPS'];
  // Configurable via GM_setValue

  isCommercialDirection(stackingFilter: string): boolean {
    return this.commercialIdentifiers.some(id =>
      stackingFilter.toUpperCase().includes(id.toUpperCase())
    );
  }

  isAllowedContainer(containerType: string): boolean {
    const allowed = ['pallet', 'gaylord'];
    return allowed.includes(containerType?.toLowerCase());
  }

  validateProposal(direction: string, targetChuteContainerType: string): ValidationResult {
    if (this.isCommercialDirection(direction) && !this.isAllowedContainer(targetChuteContainerType)) {
      return {
        valid: false,
        reason: `Chute excluded — container type [${targetChuteContainerType}] not allowed for commercial direction [${direction}]`
      };
    }
    return { valid: true };
  }

  detectViolations(stemRules: StemReservation[], chuteTypes: Map<string, string>): ContainerViolation[] {
    // Scan existing STEM assignments for commercial directions on cart/ampale
    // Return list of violations with alert messages
  }
}
```

#### VolumeAnalyzer — szczegóły (Req 29)

Wykrywa kierunki z niskim wolumenem i sugeruje przeniesienie na manualne chuty.

```typescript
class VolumeAnalyzer {
  private lowVolumeThreshold: number = 50; // packages per shift, configurable 10-500

  async analyzeDirection(
    direction: string,
    foresightWip: number,
    quicksightHistory?: VolumeHistory
  ): Promise<VolumeAssessment> {
    // Combine current WIP (Foresight) with historical data (QuickSight)
    // If QuickSight unavailable, use Foresight only with warning
    const avgVolume = quicksightHistory?.avgDaily ?? foresightWip;
    const isLowVolume = avgVolume < this.lowVolumeThreshold;
    return {
      direction,
      avgVolume,
      isLowVolume,
      dataSource: quicksightHistory ? 'foresight+quicksight' : 'foresight_only',
      recommendation: isLowVolume ? 'prefer_manual_box' : 'any_chute_type',
    };
  }
}
```


## Data Models

### Foresight — sparsowane projekcje

```typescript
interface ChuteProjection {
  chuteName: string;
  virtualSorter: string | null;
  stackingFilters: StackingFilterData[];
  totalWip: number;           // sum of all SF WIP
  slamReceived: number;
  pendingInduction: number;
}

interface StackingFilterData {
  name: string;               // e.g. "AMZL-DAH1-ND"
  packages: PackageBucket[];  // counts per time bucket
  splitWip: number;
  nextCpt: string | null;     // ISO datetime
  resources: string[];        // resource labels
  isMirrored: boolean;
}

interface PackageBucket {
  id: string;                 // "slamReceived", "pendingInduction", "wip15", "wip30", "wip60", etc.
  count: number;
}
```

### STEM — reservation

```typescript
interface StemReservation {
  reservationId: string;
  chute: string;              // label e.g. "S01485"
  resourceId: string;
  direction: string;          // primary stacking filter
  allDirections: string[];    // all stacking filters
  startTime: string | null;   // ISO
  endTime: string | null;
  userLogin: string;
  properties: Record<string, string>;
}
```

### Rule Engine — reguły przepinania

```typescript
interface ReassignmentRule {
  id: string;                 // UUID
  name: string;               // user-friendly name
  enabled: boolean;
  condition: RuleCondition;
  action: RuleAction;
  cooldownMs: number;         // min time between triggers (default 60000)
  lastTriggered: number | null; // epoch ms
}

interface RuleCondition {
  type: 'wip_threshold' | 'slam_threshold' | 'no_activity' | 'compound';
  // For wip_threshold / slam_threshold:
  chute?: string;
  stackingFilter?: string;
  operator?: '>' | '<' | '>=' | '<=' | '==';
  value?: number;
  durationMs?: number;        // condition must hold for this long
  // For compound:
  logic?: 'AND' | 'OR';
  children?: RuleCondition[];
}

interface RuleAction {
  type: 'reassign';
  stackingFilter: string;     // which direction to move
  fromChute: string;          // source chute (or "auto" = current)
  toChute: string;            // target chute
}
```

### Tryby pracy (Req 12, 13)

```typescript
type OperationMode = 'ADVISOR' | 'DRY_RUN' | 'AUTO';

// ADVISOR (default) — proposals with approve/reject
// DRY_RUN — log only, no proposals, no execution
// AUTO — hidden behind flag, auto-execute with 2s delay
```

### Proposal (Req 24) — NOWY

```typescript
type ProposalPriority = 'HIGH' | 'MEDIUM' | 'LOW';
type ProposalStatus = 'PENDING' | 'APPROVED' | 'REJECTED' | 'EXPIRED' | 'EXECUTING' | 'EXECUTED' | 'FAILED';

interface Proposal {
  id: string;                         // UUID
  createdAt: number;                  // epoch ms
  expiresAt: number;                  // createdAt + 15 min (900_000 ms)
  priority: ProposalPriority;
  status: ProposalStatus;

  // What to do
  action: RuleAction;
  ruleId: string;
  ruleName: string;

  // Reasoning — why this proposal
  reasoning: ProposalReasoning;

  // Operator decision
  operatorLogin?: string;
  decidedAt?: number;                 // epoch ms
  rejectionComment?: string;
}

interface ProposalReasoning {
  summary: string;                    // human-readable: "WIP on S01485 = 342 (>200 threshold) → move AMZL-DAH1-ND to S01490 (12m from Gate A3)"
  conditionDetails: string;           // why triggered
  distanceInfo?: string;              // "Chute S01490 is 12m from Gate A3 (serves AMZL-DAH1-ND)"
  clusterInfo?: string;               // "Keeps cluster spread at 15m (within 50m threshold)"
  containerInfo?: string;             // "Target chute: gaylord — OK for commercial direction"
  volumeInfo?: string;                // "Direction has 35 pkg/shift — low volume, manual chute preferred"
  chuteStatusInfo?: string;           // "Source chute S01485: EMPTY — ready for reassignment" or "⚠️ 12 packages remaining"
  estimatedImpact?: string;           // "Expected WIP reduction: ~40% on S01485"
  supportingData: Record<string, number | string>; // raw data points
}

const PROPOSAL_EXPIRY_MS = 900_000;           // 15 min
const PROPOSAL_REJECT_COOLDOWN_MS = 1_800_000; // 30 min default, configurable
```

### Gate-Chute Distance (Req 25) — NOWY

```typescript
interface GateChuteDistance {
  gateId: string;             // e.g. "GATE-A3"
  gateName: string;           // e.g. "Gate A3"
  chuteId: string;            // e.g. "S01490"
  distance: number;           // meters or warehouse units
}

interface DistanceFile {
  loadedAt: number;           // epoch ms
  source: string;             // filename
  entries: GateChuteDistance[];
  totalGates: number;
  totalChutes: number;
}
```

### Direction Cluster (Req 27) — NOWY

```typescript
interface DirectionCluster {
  direction: string;          // stacking filter name
  chutes: string[];           // list of chute IDs assigned to this direction
  clusterSpread: number;      // max distance between any two chutes (meters)
  centroid: { x: number; y: number }; // geometric center of cluster
  isSpreadExceeded: boolean;  // spread > threshold
  warning?: string;           // "Kierunek [X] rozrzucony na [N] chutach, max odległość [Y]m"
}

const DEFAULT_CLUSTER_SPREAD_THRESHOLD = 50; // meters or 10 sorter positions
```

### Container Rule (Req 28) — NOWY

```typescript
interface ContainerRule {
  commercialIdentifiers: string[];    // ['DHL', 'AtPost', 'InPost', 'DPD', 'UPS', ...]
  allowedContainerTypes: string[];    // ['pallet', 'gaylord']
  blockedContainerTypes: string[];    // ['cart', 'ampale']
}

interface ContainerViolation {
  chuteId: string;
  chuteName: string;
  direction: string;
  containerType: string;
  message: string;            // "ALERT: Kierunek komercyjny [X] przypisany do chute [Y] z kontenerem [cart] — wymaga przepinania"
}

interface ValidationResult {
  valid: boolean;
  reason?: string;
}
```

### Volume Assessment (Req 29) — NOWY

```typescript
interface VolumeAssessment {
  direction: string;
  avgVolume: number;          // packages per shift
  isLowVolume: boolean;
  dataSource: 'foresight+quicksight' | 'foresight_only';
  recommendation: 'prefer_manual_box' | 'any_chute_type';
}

interface VolumeHistory {
  direction: string;
  dailyVolumes: { date: string; packageCount: number; orderCount: number }[];
  avgDaily: number;
  trend: 'growing' | 'stable' | 'declining';
}

const DEFAULT_LOW_VOLUME_THRESHOLD = 50; // packages per shift, configurable 10-500
```

### Chute Status — Vista/Tantei (Req 31) — NOWY

```typescript
interface ChuteStatus {
  chuteId: string;
  isEmpty: boolean;
  packageCount: number;
  lastPackageTime: string | null;     // ISO datetime
  status: 'ACTIVE' | 'IDLE' | 'CLOSED' | 'UNKNOWN';
  readiness: 'READY' | 'NOT_EMPTY' | 'UNKNOWN'; // computed: READY if empty, NOT_EMPTY if packages, UNKNOWN if Vista unavailable
}
```

### SSP — Gate Direction Mapping (Req 26) — NOWY

```typescript
interface GateDirectionMapping {
  gateId: string;
  gateName: string;
  directions: string[];       // stacking filters served by this gate
  status: 'ACTIVE' | 'INACTIVE';
}
```

### Audit Log (zaktualizowany — Req 12, 13, 24)

```typescript
interface AuditEntry {
  timestamp: number;          // epoch ms
  ruleId: string;
  ruleName: string;
  mode: 'ADVISOR' | 'DRY_RUN' | 'AUTO';  // UPDATED — added ADVISOR
  conditionDescription: string;
  reasoning: string;          // full reasoning chain summary
  oldAssignment: { chute: string; direction: string };
  newAssignment: { chute: string; direction: string };
  status: 'SUCCESS' | 'FAILED' | 'DRY_RUN' | 'BLOCKED' | 'APPROVED' | 'REJECTED' | 'EXPIRED';  // UPDATED — added proposal statuses
  blockedReason?: string;     // why blocked (limit/lock)
  responseCode?: number;
  errorMessage?: string;
  snapshotId?: string;        // which snapshot was active

  // NEW — proposal-related fields (Req 24)
  proposalId?: string;        // linked Proposal ID
  proposalPriority?: ProposalPriority;
  operatorLogin?: string;     // who approved/rejected
  operatorComment?: string;   // rejection comment
  distanceFromGate?: number;  // meters, if distance data available
  chuteStatusAtTime?: 'READY' | 'NOT_EMPTY' | 'UNKNOWN'; // Vista/Tantei status at proposal time
}
```


## Error Handling

### Foresight Bridge

| Scenariusz | Obsługa |
|-----------|---------|
| SSO cookie expired | `AUTH_EXPIRED` — "Re-authenticate in browser" |
| GraphQL errors in response | `GRAPHQL_ERROR` — forward error messages |
| Timeout (>30s) | `TIMEOUT` — suggest checking VPN |
| Network unreachable | `NETWORK` — suggest checking connectivity |

### STEM Bridge

| Scenariusz | Obsługa |
|-----------|---------|
| Kerberos auth fail (401/403) | `AUTH_EXPIRED` — "Run mwinit --aea" |
| CSRF token fetch fail | `CSRF_FAILED` — retry once, then error |
| POST conflict (409) | `CONFLICT` — "Reservation modified by another user" |
| POST validation (400) | `VALIDATION` — forward STEM error message |
| Stub called | `NOT_IMPLEMENTED` — "Capture REST endpoint first" |

### Vinyaas Bridge

| Scenariusz | Obsługa |
|-----------|---------|
| SSO cookie expired | `AUTH_EXPIRED` — "Re-authenticate in browser" |
| Timeout (>30s) | `TIMEOUT` — suggest checking VPN |
| Network unreachable | `NETWORK` — suggest checking connectivity |
| Stub called | `NOT_IMPLEMENTED` — "Capture Vinyaas API endpoints first" |

### SSP Bridge (Req 26)

| Scenariusz | Obsługa |
|-----------|---------|
| SSO/Kerberos auth fail | `AUTH_EXPIRED` — "Re-authenticate or run mwinit --aea" |
| Timeout (>30s) | `TIMEOUT` — suggest checking VPN |
| Network unreachable | `NETWORK` — suggest checking connectivity |
| Stub called | `NOT_IMPLEMENTED` — "Capture SSP API endpoints first" |

### QuickSight Bridge (Req 30)

| Scenariusz | Obsługa |
|-----------|---------|
| SSO/token auth fail | `AUTH_EXPIRED` — "Re-authenticate in browser or refresh API token" |
| Timeout (>60s) | `TIMEOUT` — "QuickSight queries can be slow, try again" |
| Network unreachable | `NETWORK` — suggest checking connectivity |
| No data for direction | `NO_DATA` — "No historical data for direction [X]" |
| Stub called | `NOT_IMPLEMENTED` — "Capture QuickSight API endpoints first" |

### Vista/Tantei Bridge (Req 31)

| Scenariusz | Obsługa |
|-----------|---------|
| SSO/Kerberos auth fail | `AUTH_EXPIRED` — "Re-authenticate or run mwinit --aea" |
| Timeout (>15s) | `TIMEOUT` — treat chute status as UNKNOWN, don't block proposal |
| Network unreachable | `NETWORK` — treat chute status as UNKNOWN, show warning |
| Chute not found | `NOT_FOUND` — "Chute [X] not found in Vista/Tantei" |
| Stub called | `NOT_IMPLEMENTED` — "Capture Vista/Tantei API endpoints first" |

⚠️ Vista/Tantei jest **non-blocking** — jeśli bridge niedostępny, system traktuje stan chute'a jako UNKNOWN i wyświetla ostrzeżenie, ale NIE blokuje propozycji (Req 31.9).

### TamperMonkey Script

| Scenariusz | Obsługa |
|-----------|---------|
| CORS block on STEM | Show banner: "Open STEM in new tab to refresh session" |
| Foresight data stale (>2 min) | Yellow warning in UI, pause rule evaluation |
| STEM POST fails | Retry 2x with 5s delay, then mark FAILED in audit log |
| Multiple rules trigger | Queue sequentially, 2s delay between executions |
| Distance file not loaded | Warning in UI: "Distance data not loaded — proposals without proximity optimization" (Req 25.5) |
| QuickSight unavailable | VolumeAnalyzer uses Foresight-only data with warning (Req 29.5) |
| Vista/Tantei unavailable | ChuteStatus = UNKNOWN, warning in proposal (Req 31.9) |
| Proposal expired (15 min) | Auto-mark as EXPIRED, re-evaluate in next cycle (Req 24.7) |
| Container violation detected | Alert in UI with ⚠️ icon on Visualizer (Req 28.5, 28.6) |

## Testing Strategy

### MCP Bridges (Python)
- Unit tests z `pytest` + `httpx` mock responses
- Test normalizacji danych (Foresight nested graph → flat ChuteProjection)
- Test error handling (timeout, auth, GraphQL errors)
- Test STEM CSRF flow (mock /csrfToken → mock /graphql or REST)
- Test SSP, QuickSight, Vista bridge'ów — mock responses, error handling, stub behavior

### TamperMonkey Script
- Manual testing na stronie Foresight (dev console)
- **Advisor mode jako primary testing mechanism** — propozycje bez automatycznego wykonania
- Dry Run mode jako secondary testing
- Audit log review po każdej sesji testowej
- Reguły testowe z niskimi progami na dev environment

### Nowe moduły — testy jednostkowe
- **ProposalEngine**: test generowania propozycji, lifecycle (approve/reject/expire), cooldown po rejection
- **DistanceManager**: test parsowania CSV/JSON, getNearestChutes, brak danych
- **ClusterAnalyzer**: test cluster spread calculation, scoring propozycji
- **ContainerValidator**: test identyfikacji commercial directions, walidacji container type, wykrywania violations
- **VolumeAnalyzer**: test progu niskiego wolumenu, fallback na Foresight-only


## Safety & Locking (Req 15-17)

### Change Limit Guard

Przed każdym cyklem przepinań system:
1. Pobiera snapshot aktualnych reguł STEM (GET all reservations)
2. Zapisuje snapshot do GM_setValue (ring buffer, max 5)
3. Liczy planowane zmiany vs total chutów
4. Jeśli zmiany > próg (domyślnie 15%) → BLOCK ALL, log warning

```typescript
interface StemSnapshot {
  id: string;                 // UUID
  timestamp: number;          // epoch ms
  description: string;        // "auto-pre-cycle" | "manual-save"
  reservations: StemReservation[];
  totalChutes: number;
}

const MAX_SNAPSHOTS = 5;
const DEFAULT_CHANGE_LIMIT_PERCENT = 15;

function checkChangeLimit(
  planned: RuleAction[],
  totalChutes: number,
  limitPercent: number
): { allowed: boolean; reason: string } {
  const changePercent = (planned.length / totalChutes) * 100;
  if (changePercent > limitPercent) {
    return {
      allowed: false,
      reason: `BLOCKED: ${planned.length} changes (${changePercent.toFixed(1)}%) exceeds limit of ${limitPercent}%`,
    };
  }
  return { allowed: true, reason: `OK: ${planned.length} changes (${changePercent.toFixed(1)}%)` };
}
```

Restore flow: użytkownik wybiera snapshot z listy → system porównuje z aktualnym stanem → generuje diff → wykonuje serię POST/DELETE aby przywrócić stan.

### Single-Instance Lock

Mechanizm: skrypt rezerwuje w STEM "lock marker" — przypisuje nieużywany kierunek (np. `__LOCK_AUTOASSIGN__`) do nieużywanego chute'a.

```typescript
interface LockInfo {
  lockDirection: string;      // e.g. "__LOCK_AUTOASSIGN__"
  lockChute: string;          // unused chute for lock marker
  ownerLogin: string;         // who holds the lock
  acquiredAt: number;         // epoch ms
  lastHeartbeat: number;      // epoch ms
  reservationId: string;      // STEM reservation ID for cleanup
}

const LOCK_HEARTBEAT_INTERVAL_MS = 60_000;  // 1 min
const LOCK_STALE_TIMEOUT_MS = 300_000;      // 5 min

// Lock lifecycle:
// 1. On script start: check if lock reservation exists in STEM
// 2. If no lock → create reservation (POST), enter ACTIVE mode
// 3. If lock exists but stale (lastHeartbeat > 5min) → take over
// 4. If lock exists and fresh → enter READ-ONLY mode
// 5. Heartbeat: update reservation every 60s (POST update)
// 6. On page unload (beforeunload): delete lock reservation (DELETE)
```

UI pokazuje status:
- 🟢 `ACTIVE — you own the lock` — pełna kontrola
- 🟡 `READ-ONLY — lock held by [login] since [time]` — tylko podgląd
- 🔴 `LOCK ERROR — cannot acquire or verify lock` — brak działania

### Reasoning Debugger

Każda ewaluacja reguły generuje `ReasoningChain`:

```typescript
interface ReasoningStep {
  timestamp: number;
  ruleId: string;
  ruleName: string;
  conditionType: string;
  actualValue: number | string;
  threshold: number | string;
  operator: string;
  met: boolean;               // was this condition satisfied?
  details: string;            // human-readable: "WIP on S01485 = 342 > 200 (threshold)"
}

interface ReasoningChain {
  ruleId: string;
  ruleName: string;
  steps: ReasoningStep[];
  finalVerdict: 'TRIGGERED' | 'NOT_MET' | 'BLOCKED_BY_LIMIT' | 'BLOCKED_BY_LOCK' | 'COOLDOWN';
  action: RuleAction | null;  // null if not triggered
  summary: string;            // full reasoning sentence
}

// Example summary:
// "Rule 'High WIP Redirect' TRIGGERED because:
//  WIP on chute S01485 = 342 (> 200 threshold, held for 312s > 300s required)
//  → Reassign AMZL-DAH1-ND from S01485 to S01490"
```

Debugger panel w UI:
- Live feed z kolorami: 🟢 triggered, ⚪ not met, 🔴 blocked
- Filtrowanie po rule name, chute, status
- Kliknięcie na wpis rozwija pełny reasoning chain ze wszystkimi steps
- Reasoning string jest dołączany do AuditEntry (pole `reasoning`)


## Component 4: Vinyaas MCP Bridge (Req 18-19)

Plik: `mcp-bridges/vinyaas/mcp_bridge_vinyaas.py`

Base URL: `https://vinyaas-ui-eu.amazon.com`
Path: `/mn/sortcenter/vinyaas` (UI) — API endpointy do przechwycenia z network tab

Auth: SSO cookies z przeglądarki (browser-cookie3, domena `vinyaas-ui-eu.amazon.com`)

Vinyaas to źródło prawdy o sort codes i stacking filters — definiuje jakie kierunki istnieją i jak są skonfigurowane. STEM i Foresight korzystają z tych definicji.

### Narzędzia MCP

| Tool | Input | Output |
|------|-------|--------|
| `vinyaas_sort_codes` | `site_code`, `search?` | Lista sort codes z konfiguracją (stacking filter, direction, status) |
| `vinyaas_stacking_filters` | `site_code`, `filter_name?` | Szczegóły stacking filters (mapowania, właściwości) |
| `vinyaas_summary` | `site_code` | Podsumowanie: total sort codes, active/inactive, filters count |

### Rola w systemie

```mermaid
graph LR
    V[Vinyaas<br/>sort code definitions] -->|defines| SF[Stacking Filters]
    SF -->|used by| STEM[STEM<br/>chute→SF assignments]
    SF -->|used by| F[Foresight<br/>WIP per SF]
    TM[TamperMonkey] -->|reads SF definitions| V
    TM -->|reads assignments| STEM
    TM -->|reads WIP| F
    TM -->|writes assignments| STEM
```

Vinyaas daje kontekst: jakie kierunki w ogóle istnieją, które są aktywne, jakie mają właściwości. Skrypt TamperMonkey używa tego do:
- Walidacji reguł (czy podany stacking filter istnieje w Vinyaas)
- Podpowiedzi w UI (autocomplete kierunków przy tworzeniu reguł)
- Debuggera (wyświetlanie pełnej nazwy/opisu kierunku obok kodu)

### Implementacja

```python
# Pattern: same as other bridges — browser-cookie3 + httpx
# API endpoints TBD — start with page scraping or REST discovery

VINYAAS_BASE_URL = os.getenv("VINYAAS_BASE_URL", "https://vinyaas-ui-eu.amazon.com")
SITE_CODE = os.getenv("VINYAAS_SITE_CODE", "KTW3")

# Initial approach: fetch the SPA page, extract initial state from
# window.__INITIAL_STATE__ or similar pattern (like Foresight does).
# If Vinyaas has a REST/GraphQL API, switch to direct calls after discovery.

async def _fetch_sort_codes(site_code: str, cookies: str) -> list[dict]:
    """Fetch sort code configurations from Vinyaas."""
    # TODO: Discover API endpoints from browser network tab
    # URL pattern likely: /api/sortcenter/{site_code}/sortcodes or /graphql
    raise NotImplementedError("Capture Vinyaas API endpoints from browser first")
```

⚠️ Podobnie jak STEM POST — endpointy Vinyaas API są do przechwycenia z UI. Bridge startuje jako stub z TODO.


## Component 5: Chute Visualizer — pełnoekranowa mapa chutów (Req 20-23)

### Overview

Pełnoekranowy canvas-based widok mapy chutów sortera KTW3, renderowany na stronie `https://sort-eu.aka.amazon.com/foresight/` (exact match). Łączy dane z Foresight (WIP), STEM (stacking filters) i Vinyaas (typ kontenera, adres sortowy) w jednym widoku.

Layout fizyczny chutów pochodzi z `shipmap_KTW3.json` — ten sam plik co Ship Map Builder.

### Architektura

```mermaid
graph TB
    subgraph "Chute Visualizer"
        CV[ChuteVisualizer<br/>main controller]
        CR[CanvasRenderer<br/>zoom/pan/draw]
        DM[DataMerger<br/>merge sources]
        TT[TooltipManager<br/>hover details]
        LG[Legend<br/>color/type key]
    end

    subgraph "Data Providers"
        DP_F[ForesightProvider<br/>WIP, packages]
        DP_S[StemProvider<br/>stacking filters]
        DP_V[VinyaasProvider<br/>container type, sort address]
    end

    subgraph "Existing Modules"
        DI[DataInterceptor]
        SC[StemClient]
    end

    CV --> CR
    CV --> DM
    CV --> TT
    CV --> LG
    DM --> DP_F
    DM --> DP_S
    DM --> DP_V
    DP_F --> DI
    DP_S --> SC
```

### Data Model — merged chute

```typescript
interface MergedChute {
  // From shipmap JSON
  id: string;                 // "EL-0001"
  name: string;               // "F-A-001" (human label)
  chuteId: string;            // "KTW3-ShippingSorter1-S01986"
  x: number; y: number;
  w: number; h: number;
  maxContainers: number;

  // From Foresight
  wipCount: number | null;
  packages: { id: string; count: number }[] | null;
  stackingFilters: { name: string; packages: number }[] | null;

  // From STEM
  stemDirection: string | null;       // primary stacking filter
  stemAllDirections: string[] | null;
  reservationId: string | null;

  // From Vinyaas
  containerType: string | null;       // "gaylord", "pallet", "cart", "ampale"
  sortAddress: string | null;         // "s1003"
  chuteCategory: string | null;       // "BG", "BOX", "SIOC", etc.

  // From Vista/Tantei (Req 31)
  chuteStatus?: ChuteStatus;         // empty/not empty, package count

  // Computed
  wipLevel: 'low' | 'medium' | 'high' | 'critical' | 'unknown';
  hasData: boolean;
  containerViolation?: ContainerViolation; // Req 28 — commercial on cart/ampale
}
```

### WIP Level kolorowanie

| Level | WIP range | Color | Hex |
|-------|-----------|-------|-----|
| low | 0-50 | zielony | #27ae60 |
| medium | 51-150 | żółty | #f39c12 |
| high | 151-300 | pomarańczowy | #e67e22 |
| critical | >300 | czerwony | #e74c3c |
| unknown | brak danych | szary | #7f8c8d |

Progi konfigurowalne przez użytkownika (slider w UI).

### Canvas Renderer

- Bazuje na wzorcu z Ship Map Builder — canvas 2D z transformacjami
- Zoom: scroll wheel, pinch (touch), min 0.1x max 5x
- Pan: drag z lewym przyciskiem myszy
- Viewport state persystowany w GM_setValue
- Chute rysowany jako prostokąt z zaokrąglonymi rogami
- Wewnątrz chute'a: nazwa (F-A-001) + WIP count
- Obramowanie: kolor wg WIP level
- BG chuty: dodatkowe oznaczenie (np. przerywane obramowanie lub ikona 🛍️)
- **Container violation**: czerwona ramka z ikoną ⚠️ (Req 28.6)
- **Cluster view**: opcjonalna warstwa podświetlająca chuty tego samego kierunku tym samym kolorem (Req 27.4)

### Tooltip

Po najechaniu na chute wyświetla panel z:
- Nazwa: F-A-050b
- Adres sortowy: s1003
- Stacking filter: AMZL-DAH1-ND
- WIP: 142 packages
- Typ kontenera: Gaylord
- Kategoria: BOX
- Status: Active
- **Stan chute'a**: Empty / 12 packages (Vista/Tantei) — Req 31
- **Odległość od gate'a**: 15m od Gate A3 — Req 25

Tooltip podąża za kursorem, znika po zjechaniu.

### Shipmap JSON loading

```javascript
// shipmap_KTW3.json is embedded in the userscript as a constant
// (or fetched from GitHub raw URL via GM_xmlhttpRequest)
const SHIPMAP_DATA = { /* ... */ };

// Each element: { id, name, chute, type, x, y, w, h, maxContainers }
// Only elements with type === "chute" are rendered
```

### Data refresh cycle

1. Foresight: przechwytywane z DataInterceptor (pasywnie) lub fetchDirect (co 60s)
2. STEM: StemClient.getRules() co 120s
3. Vinyaas: GM_xmlhttpRequest do Vinyaas API co 300s (rzadziej — dane statyczne)
4. Vista/Tantei: co 60s — stan chute'ów (Req 31)
5. DataMerger łączy po kluczu `chuteId` (shipmap.chute ↔ STEM resourceLabel ↔ Foresight chute name)
6. CanvasRenderer przerysowuje po każdym merge

### Rozszerzalność — Data Provider interface

```typescript
interface DataProvider {
  name: string;
  fetchInterval: number;      // ms between fetches
  fetch(): Promise<Map<string, Partial<MergedChute>>>;
  // Returns map: chuteId → partial data to merge
}

// Adding new source = implementing DataProvider + registering in DataMerger
```


## Component 6: SSP MCP Bridge (Req 26)

Plik: `mcp-bridges/ssp/mcp_bridge_ssp.py`

Auth: SSO cookies z przeglądarki (browser-cookie3) lub Kerberos/SSPI — do ustalenia po przechwyceniu API

SSP to źródło informacji o przypisaniach gate→kierunek. System używa tych danych do:
- Określenia który gate obsługuje który kierunek sortowania
- Obliczania odległości gate→chute (w połączeniu z DistanceManager)
- Generowania propozycji uwzględniających bliskość fizyczną

### Narzędzia MCP

| Tool | Input | Output |
|------|-------|--------|
| `ssp_gate_directions` | `site_code`, `gate_id?` | Mapa: gate_id → lista obsługiwanych kierunków (stacking filters), status |
| `ssp_gate_summary` | `site_code` | Podsumowanie: total gates, active/inactive, directions per gate |

### Implementacja

```python
SSP_BASE_URL = os.getenv("SSP_BASE_URL", "")  # TBD — discover from browser
SITE_CODE = os.getenv("SSP_SITE_CODE", "KTW3")

# STUB — to be filled after capturing API calls from SSP UI
async def _fetch_gate_directions(site_code: str, cookies: str, gate_id: str = None) -> list[dict]:
    """Fetch gate→direction mappings from SSP."""
    # TODO: Discover API endpoints from browser network tab
    raise NotImplementedError("Capture SSP API endpoints from browser first")
```

⚠️ Bridge startuje jako stub z TODO do uzupełnienia po przechwyceniu calli z UI (Req 26.6).

### Rola w systemie

```mermaid
graph LR
    SSP[SSP<br/>gate→direction] -->|which gate serves| DIR[Direction/SF]
    DIST[Distance File<br/>gate→chute distances] -->|how far| CHUTE[Chute]
    DIR --> PE[ProposalEngine]
    CHUTE --> PE
    PE -->|proximity-based proposals| UI[Proposals Panel]
```


## Component 7: QuickSight MCP Bridge (Req 30)

Plik: `mcp-bridges/quicksight/mcp_bridge_quicksight.py`

Auth: SSO cookies z przeglądarki (browser-cookie3) lub dedykowany API token — do ustalenia

QuickSight to źródło danych historycznych o wolumenach paczek/zamówień per kierunek. System używa tych danych do:
- Oceny czy kierunek jest nisko-wolumenowy (→ priorytet manual/box chutów, Req 29)
- Prognozowania obciążenia kierunków
- Wzbogacania reasoning w propozycjach (trend: growing/stable/declining)

### Narzędzia MCP

| Tool | Input | Output |
|------|-------|--------|
| `quicksight_volume_history` | `site_code`, `direction`, `days?` (default 28) | Wolumeny dzienne per kierunek: date, package_count, order_count |
| `quicksight_direction_summary` | `site_code` | Podsumowanie wszystkich kierunków: avg_daily, trend, ranking |
| `quicksight_trend_analysis` | `site_code`, `direction` | Analiza trendu: growing/stable/declining, week-over-week delta |

### Implementacja

```python
QUICKSIGHT_BASE_URL = os.getenv("QUICKSIGHT_BASE_URL", "")  # TBD
SITE_CODE = os.getenv("QUICKSIGHT_SITE_CODE", "KTW3")

# STUB — to be filled after capturing API calls
async def _fetch_volume_history(site_code: str, direction: str, days: int, cookies: str) -> dict:
    """Fetch historical volume data from QuickSight."""
    # TODO: Discover QuickSight API endpoints or embedded dashboard data
    raise NotImplementedError("Capture QuickSight API endpoints first")
```

⚠️ Bridge startuje jako stub. QuickSight może wymagać innego podejścia niż inne bridge'y — możliwe że dane będą pobierane z embedded dashboard lub API QuickSight SDK (Req 30.6).


## Component 8: Vista/Tantei MCP Bridge (Req 31)

Plik: `mcp-bridges/vista/mcp_bridge_vista.py`

Auth: SSO cookies z przeglądarki (browser-cookie3) lub Kerberos/SSPI — do ustalenia

Vista/Tantei to system monitoringu stanu chute'ów w czasie rzeczywistym. System używa tych danych do:
- Sprawdzania czy chute jest pusty przed propozycją przepinania
- Oznaczania propozycji jako READY (pusty) lub NOT_EMPTY (z ostrzeżeniem)
- Obniżania priorytetu propozycji gdy chute nie jest pusty

### Narzędzia MCP

| Tool | Input | Output |
|------|-------|--------|
| `vista_chute_status` | `site_code`, `chute_id` | Stan chute'a: is_empty, package_count, last_package_time, status |
| `vista_chute_summary` | `site_code` | Podsumowanie: total chutes, empty/not_empty/unknown counts |
| `vista_bulk_status` | `site_code`, `chute_ids[]` | Bulk query — stan wielu chutów naraz (optymalizacja) |

### Implementacja

```python
VISTA_BASE_URL = os.getenv("VISTA_BASE_URL", "")  # TBD
SITE_CODE = os.getenv("VISTA_SITE_CODE", "KTW3")

# STUB — to be filled after capturing API calls from Vista/Tantei UI
async def _fetch_chute_status(site_code: str, chute_id: str, cookies: str) -> dict:
    """Fetch chute status from Vista/Tantei."""
    # TODO: Discover API endpoints from browser network tab
    # Vista and Tantei may have different APIs — try both
    raise NotImplementedError("Capture Vista/Tantei API endpoints from browser first")
```

⚠️ Bridge startuje jako stub. Vista i Tantei mogą mieć różne API — bridge powinien obsługiwać oba z fallback (Req 31.8).

### Non-blocking design

Vista/Tantei jest **non-blocking** w pipeline propozycji:
- Jeśli bridge dostępny → ChuteStatus z danymi, propozycja oznaczona READY lub NOT_EMPTY
- Jeśli bridge niedostępny (timeout, error) → ChuteStatus = UNKNOWN, propozycja wyświetlana z ostrzeżeniem ale NIE blokowana
- Timeout krótszy niż inne bridge'y (15s vs 30s) — nie chcemy spowalniać cyklu propozycji

### Zaktualizowany diagram źródeł danych

```mermaid
graph TB
    subgraph "Data Sources — Full System"
        FG[Foresight<br/>WIP, projections, DRA]
        SA[STEM<br/>chute→direction assignments]
        VA[Vinyaas<br/>sort code definitions]
        SSP_SRC[SSP<br/>gate→direction mapping]
        QS[QuickSight<br/>historical volumes]
        VT[Vista/Tantei<br/>chute status real-time]
        DF[Distance File<br/>gate→chute distances<br/>CSV/JSON upload]
    end

    subgraph "TamperMonkey Processing"
        PE[ProposalEngine]
        DIM[DistanceManager]
        CA[ClusterAnalyzer]
        CV_MOD[ContainerValidator]
        VA_MOD[VolumeAnalyzer]
    end

    FG -->|WIP data| PE
    SA -->|current assignments| PE
    VA -->|SF definitions| PE
    SSP_SRC -->|gate→direction| DIM
    QS -->|historical volumes| VA_MOD
    VT -->|chute empty?| PE
    DF -->|distances| DIM

    DIM -->|proximity scoring| PE
    CA -->|cluster analysis| PE
    CV_MOD -->|container validation| PE
    VA_MOD -->|volume assessment| PE

    PE -->|Proposal[] with reasoning| UI[Proposals Panel]
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Proposal completeness

*For any* triggered rule with valid context data (WIP, STEM assignments, chute positions), the generated Proposal SHALL contain all required fields: direction, source chute, target chute, priority (HIGH/MEDIUM/LOW), and reasoning with numeric data points.

**Validates: Requirements 24.1**

### Property 2: Proposal priority sorting

*For any* list of Proposals with mixed priorities, the sorted output SHALL be ordered HIGH → MEDIUM → LOW, with proposals of the same priority maintaining stable relative order.

**Validates: Requirements 24.3**

### Property 3: Proposal lifecycle — cooldown and expiry

*For any* Proposal, if it is rejected at time T, then generating proposals again at any time T' where T' < T + cooldownMs SHALL NOT include a proposal for the same (direction, fromChute, toChute) combination. Additionally, *for any* Proposal created at time T that is neither approved nor rejected, checking at time T' where T' > T + 15 minutes SHALL mark it as EXPIRED.

**Validates: Requirements 24.5, 24.7**

### Property 4: Distance file round-trip parsing

*For any* valid set of GateChuteDistance entries, serializing them to CSV (or JSON) and then parsing the file back SHALL produce an equivalent set of entries with identical gate_id, chute_id, and distance values.

**Validates: Requirements 25.1**

### Property 5: Proximity-based chute preference

*For any* gate serving a direction and any two candidate chutes A and B where distance(gate, A) < distance(gate, B), the proximity score for chute A SHALL be higher than for chute B.

**Validates: Requirements 25.3**

### Property 6: Cluster spread calculation and threshold warning

*For any* set of chute positions assigned to the same direction, the computed cluster spread SHALL equal the maximum Euclidean distance between any two chutes in the set. If this spread exceeds the configured threshold, a CLUSTER_WARNING flag SHALL be set.

**Validates: Requirements 27.1, 27.2**

### Property 7: Cluster-aware chute scoring

*For any* existing cluster of chutes serving a direction and any two candidate chutes A and B, if A is closer to the cluster centroid than B, then A SHALL receive a higher clustering score than B.

**Validates: Requirements 27.3**

### Property 8: Commercial direction container enforcement

*For any* direction identified as commercial (containing a configured commercial identifier like DHL, AtPost, InPost, DPD, UPS) and any set of candidate chutes, the filtered result SHALL contain ONLY chutes with container type pallet or gaylord. Chutes with container type cart or ampale SHALL be excluded.

**Validates: Requirements 28.1, 28.2, 28.3**

### Property 9: Container violation detection

*For any* set of STEM reservations and chute container type mappings, the violation detector SHALL identify every reservation where a commercial direction is assigned to a chute with container type cart or ampale, and SHALL NOT flag non-commercial directions or commercial directions on pallet/gaylord chutes.

**Validates: Requirements 28.5**

### Property 10: Low volume → manual/box preference

*For any* direction with average volume below the configured threshold (default 50 packages/shift), the system SHALL recommend 'prefer_manual_box' as the chute type preference. For directions at or above the threshold, the recommendation SHALL be 'any_chute_type'.

**Validates: Requirements 29.1, 29.3**

### Property 11: Chute status affects proposal readiness and priority

*For any* Proposal, if the source chute status from Vista/Tantei reports package_count > 0 (NOT_EMPTY), the proposal SHALL include a warning message and its priority SHALL be lower than or equal to an otherwise identical proposal where the chute is EMPTY (READY).

**Validates: Requirements 31.4, 31.5**

### Property 12: Vista unavailable → non-blocking proposals

*For any* Proposal where Vista/Tantei returns UNKNOWN status (timeout, error, unavailable), the proposal SHALL still be generated (not blocked) and SHALL include a warning about unknown chute status.

**Validates: Requirements 31.9**

### Property 13: Operation mode determines execution behavior

*For any* triggered rule, if the current mode is ADVISOR, the system SHALL generate a Proposal but SHALL NOT send a POST to STEM. If the mode is DRY_RUN, the system SHALL log the planned action but SHALL NOT generate a Proposal and SHALL NOT send a POST to STEM.

**Validates: Requirements 12.2, 13.2**