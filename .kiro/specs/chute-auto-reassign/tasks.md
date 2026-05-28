# Plan implementacji: Chute Auto-Reassign

## Przegląd

System wspomagania decyzji o przepinaniu chutów na sorterze KTW3-ShippingSorter1. Składa się z **7 MCP bridge'ów** (Python) i **skryptu TamperMonkey** (JS) z silnikiem propozycji (Advisor mode), walidatorami, analizą dystansów/clusterów/wolumenów i wizualizacją mapy chutów.

Faza 1 (zadania 1-13, ukończone): Foresight bridge → STEM bridge v2 → Vinyaas bridge → TamperMonkey core → Rule engine → Safety → UI overlay → Chute Visualizer.

Faza 2 (zadania 14-24): SSP bridge → QuickSight bridge → Vista/Tantei bridge → Advisor mode z ProposalEngine → DistanceManager → ClusterAnalyzer → ContainerValidator → VolumeAnalyzer → integracja pipeline.

## Zadania

- [x] 1. Foresight MCP Bridge
  - [x] 1.1 Utworzyć `mcp-bridges/foresight/mcp_bridge_foresight.py` — szkielet MCP server (browser-cookie3 + httpx, env vars, _log, _error_response)
  - [x] 1.2 Zaimplementować wspólny dokument GraphQL (`FORESIGHT_QUERY_DOC`) i helper `_foresight_query(operation_name, variables, cookies)`
  - [x] 1.3 Zaimplementować tool `foresight_projections` — getFacilityProjections z normalizacją drzewa sorter→chute→SF→packages
  - [x] 1.4 Zaimplementować tool `foresight_node_attributes` — getNodeAttributes (flagi LCOS, COSMIC, CrossBelt, strategies)
  - [x] 1.5 Zaimplementować tool `foresight_config` — getFacilityConfiguration (namespace/key/value)
  - [x] 1.6 Zaimplementować tool `foresight_dra_plan` — getResourceAllocationPlan (recommendations, currentAllocations, proposedAllocations)
  - [x] 1.7 Zaimplementować tool `foresight_sf_stats` — getStackingFilterStatistics (slammedVolume, recircVolume per SF)
  - [x] 1.8 Obsługa błędów: timeout, network, auth expired (SSO redirect detection), GraphQL errors
  - [ ]* 1.9 Testy jednostkowe: parsowanie nested graph, error handling, filtrowanie

- [x] 2. STEM MCP Bridge v2 — przebudowa na REST
  - [x] 2.1 Backup obecnego `mcp_bridge_stem.py` jako `mcp_bridge_stem_v1_backup.py`, utworzyć nowy plik
  - [x] 2.2 Zachować GET logic (reservations, resources, summary) z Kerberos/SSPI + CSRF token flow
  - [x] 2.3 Zaimplementować tool `stem_update_rule` — POST stub (loguje payload, zwraca NOT_IMPLEMENTED)
  - [x] 2.4 Zaimplementować tool `stem_delete_rule` — DELETE stub (loguje payload, zwraca NOT_IMPLEMENTED)
  - [x] 2.5 Zaimplementować tool `stem_bulk_reassign` — iteruje po liście operacji, wywołuje update/delete per operacja, zwraca raport
  - [x] 2.6 Zaimplementować tool `stem_snapshot` — GET all reservations i zwraca pełny obraz jako JSON (do zapisu przez TM)
  - [ ]* 2.7 Testy jednostkowe: GET parsing, CSRF flow, bulk reassign z mix success/fail

- [x] 3. Vinyaas MCP Bridge — stub
  - [x] 3.1 Utworzyć `mcp-bridges/vinyaas/mcp_bridge_vinyaas.py` — szkielet (browser-cookie3, env vars)
  - [x] 3.2 Zaimplementować tools stub: `vinyaas_sort_codes`, `vinyaas_stacking_filters`, `vinyaas_summary` — zwracają NOT_IMPLEMENTED z opisem
  - [ ]* 3.3 Testy jednostkowe: stub zwraca poprawny format JSON

- [x] 4. TamperMonkey Script — core
  - [x] 4.1 Utworzyć `chute-auto-reassign.user.js` z nagłówkiem (@match sort-eu.aka.amazon.com/foresight/*, @grant GM_xmlhttpRequest/GM_setValue/GM_getValue/GM_addStyle, @connect stem-eu.corp.amazon.com)
  - [x] 4.2 Moduł DataInterceptor — monkey-patch window.fetch, przechwytywać odpowiedzi GraphQL (getFacilityProjections), emitować custom event
  - [x] 4.3 Moduł StemClient — GM_xmlhttpRequest GET do STEM /node/KTW3/sortationRules + POST z CSRF token
  - [x] 4.4 Moduł StateStore — GM_setValue/GM_getValue wrapper dla: reguł, audit log, snapshotów, ustawień, lock info

- [x] 5. TamperMonkey — Rule Engine + Action Executor
  - [x] 5.1 Moduł RuleEngine — klasa z addRule/removeRule/evaluateAll, obsługa warunków: wip_threshold, slam_threshold, no_activity, compound (AND/OR)
  - [x] 5.2 Moduł ActionExecutor — sekwencyjne wykonywanie przepinań (2s delay), tryb dry_run vs auto, retry 2x z 5s delay przy błędzie
  - [x] 5.3 Pętla główna — timer co 60s: fetch Foresight → fetch STEM → evaluate rules → execute actions → log audit
  - [x] 5.4 Cooldown per reguła — minimalny czas między triggerami (domyślnie 60s)

- [x] 6. TamperMonkey — Safety Features
  - [x] 6.1 Change Limit Guard — blokada gdy planowane zmiany > 15% total chutów (konfigurowalny próg 5-50%)
  - [x] 6.2 Snapshot Manager — zapis pełnego obrazu STEM przed każdym cyklem przepinań, ring buffer max 5, restore z wybranego snapshotu
  - [x] 6.3 Single-Instance Lock — rezerwacja lock markera w STEM (nieużywany kierunek na nieużywany chute), heartbeat co 60s, stale po 5min, READ-ONLY mode dla drugiej instancji
  - [x] 6.4 Lock lifecycle — acquire on start, heartbeat interval, release on beforeunload, stale detection + takeover

- [x] 7. TamperMonkey — Reasoning Debugger
  - [x] 7.1 Moduł ReasoningEngine — generowanie ReasoningChain per ewaluacja reguły (steps z actual values, thresholds, met/not_met)
  - [x] 7.2 Reasoning summary string — "Rule [name] TRIGGERED because: WIP on [chute] = X (> Y threshold, held for Zs)" 
  - [x] 7.3 Dołączanie reasoning do AuditEntry (pole `reasoning` + `blockedReason`)

- [x] 8. TamperMonkey — UI Overlay
  - [x] 8.1 Bazowy panel overlay — pływający, draggable, toggle zwijanie, ciemny motyw, czytelne kolory (nie szare fonty)
  - [x] 8.2 Sekcja Status — stan pętli, ostatni cykl, licznik zmian, lock status (🟢 ACTIVE / 🟡 READ-ONLY / 🔴 ERROR)
  - [x] 8.3 Sekcja Reguły — lista z toggle enabled, formularz dodawania (warunki + akcje), import/export JSON
  - [x] 8.4 Sekcja Debugger — live feed ewaluacji z kolorami (🟢 triggered, ⚪ not met, 🔴 blocked), rozwijane szczegóły reasoning chain
  - [x] 8.5 Sekcja Audit Log — chronologiczna lista, filtrowanie po statusie, eksport JSON/CSV
  - [x] 8.6 Sekcja Snapshots — lista snapshotów z timestamp, przycisk "Restore", przycisk "Save manual snapshot"
  - [x] 8.7 Kontrolki: Start/Stop, Dry Run / Auto toggle, Force Evaluate, próg change limit (slider)

- [x] 9. Integracja i konfiguracja
  - [x] 9.1 Połączyć wszystkie moduły TM w jeden skrypt — kolejność init: Lock → DataInterceptor → StemClient → RuleEngine → ActionExecutor → UI
  - [x] 9.2 Dodać wpisy MCP bridge'ów do `.kiro/settings/mcp.json` (foresight, stem-v2, vinyaas)
  - [x] 9.3 Graceful degradation — jeśli Foresight/STEM niedostępny, UI pokazuje warning, pętla pauzuje
  - [ ]* 9.4 Test integracyjny end-to-end: pełny cykl dry-run (dane → ewaluacja → log → UI update)

- [x] 10. Chute Visualizer — Canvas Renderer
  - [x] 10.1 Załadować `shipmap_KTW3.json` jako stałą w userscripcie (lub fetch z GitHub raw) — wyfiltrować elementy `type === "chute"`
  - [x] 10.2 Moduł `CanvasRenderer` — pełnoekranowy `<canvas>`, ciemne tło (#1a1a2e), rysowanie chutów jako zaokrąglone prostokąty z pozycji shipmap (x, y, w, h)
  - [x] 10.3 Zoom (scroll wheel, min 0.1x max 5x) + Pan (drag lewym przyciskiem) z transformacjami canvas
  - [x] 10.4 Persystencja viewport state (zoom level, pan offset) w GM_setValue
  - [x] 10.5 Kolorowanie chutów wg WIP level: zielony (0-50), żółty (51-150), pomarańczowy (151-300), czerwony (>300), szary (brak danych)
  - [x] 10.6 Wewnątrz chute'a: renderować nazwę (F-A-001) i WIP count jako tekst
  - [x] 10.7 BG chuty: odrębne oznaczenie wizualne (przerywane obramowanie lub ikona)

- [x] 11. Chute Visualizer — Data Providers & Merger
  - [x] 11.1 Moduł `ForesightProvider` — pobiera WIP per chute z DataInterceptor.getLatestData() lub fetchDirect()
  - [x] 11.2 Moduł `StemProvider` — pobiera stacking filters per chute z StemClient.getRules()
  - [x] 11.3 Moduł `VinyaasProvider` — GM_xmlhttpRequest do Vinyaas API, pobiera typ kontenera (gaylord/pallet/cart) i adres sortowy per chute
  - [x] 11.4 Moduł `DataMerger` — łączy dane z 3 providerów po kluczu chuteId, tworzy MergedChute[] z computed fields (wipLevel, hasData)
  - [x] 11.5 Cykl odświeżania: Foresight co 60s, STEM co 120s, Vinyaas co 300s — po każdym merge przerysowanie canvas

- [x] 12. Chute Visualizer — Tooltip & Legend
  - [x] 12.1 Moduł `TooltipManager` — po najechaniu na chute wyświetla panel z detalami (nazwa, adres sortowy, SF, WIP, typ kontenera, kategoria, status)
  - [x] 12.2 Hit-testing: wykrywanie który chute jest pod kursorem (z uwzględnieniem zoom/pan transform)
  - [x] 12.3 Legenda — stały panel na canvas z objaśnieniem kolorów WIP i oznaczeń typów (BG vs box)

- [x] 13. Chute Visualizer — integracja z userscriptem
  - [x] 13.1 Rozszerzyć @match o exact `https://sort-eu.aka.amazon.com/foresight/` — na tej stronie ładować Visualizer zamiast overlay CAR Monitor
  - [x] 13.2 Przycisk przełączania widoku: "Map View" ↔ "Monitor View" — toggle między pełnoekranowym canvas a overlay CAR
  - [x] 13.3 Konfigurowalne progi WIP (slider w UI) — persystowane w StateStore

- [x] 14. SSP MCP Bridge — rozszerzenie o mapowanie gate→kierunek
  - [x] 14.1 Dodać tool `ssp_gate_directions` do istniejącego `mcp-bridges/ssp/mcp_bridge_ssp.py` — parsuje outbound loads i buduje mapę: gate (dock door) → lista obsługiwanych kierunków (stacking filters/routes)
    - Bazuje na istniejącym `ssp_get_outbound_loads` — grupuje loady po dockDoor, wyciąga unikalne routes per gate
    - _Requirements: 26.1, 26.3_
  - [x] 14.2 Włączyć SSP bridge w `.kiro/settings/mcp.json` (`disabled: false`)
    - _Requirements: 26.5_
  - [ ]* 14.3 Testy jednostkowe: ssp_gate_directions zwraca poprawny format JSON
    - _Requirements: 26.4_

- [x] 15. QuickSight MCP Bridge — dane historyczne o wolumenach
  - [x] 15.1 Rozszerzyć istniejący `mcp-bridges/quicksuite/mcp_bridge_quicksuite_v2.py` o narzędzia do pobierania wolumenów per kierunek, LUB utworzyć dedykowany `mcp-bridges/quicksight/mcp_bridge_quicksight.py` jeśli QuickSight wymaga innego podejścia niż QuickSuite
    - QuickSuite bridge już istnieje i łączy się z QuickSight — sprawdzić czy można dodać query o wolumeny per stacking filter
    - _Requirements: 30.2, 30.5_
  - [x] 15.2 Zaimplementować tools: `quicksight_volume_history` (direction → daily volumes za ostatnie 28 dni), `quicksight_direction_summary` (avg_daily, trend, ranking per kierunek)
    - Jeśli API nie jest jeszcze znane — stuby z NOT_IMPLEMENTED do uzupełnienia
    - _Requirements: 30.1, 30.3, 30.4, 30.6_
  - [x] 15.3 Dodać/zaktualizować wpis w `.kiro/settings/mcp.json`
    - _Requirements: 30.5_
  - [ ]* 15.4 Testy jednostkowe: zwraca poprawny format JSON, error handling
    - _Requirements: 30.4_

- [x] 16. Vista/Tantei — rozszerzenie o sprawdzanie stanu chute'a
  - [x] 16.1 Dodać tool `vista_chute_status` do istniejącego `mcp-bridges/vista/mcp_bridge_vista.py` — dla danego chute_id (lokacji) sprawdza czy są tam kontenery (Stacked state), zwraca: is_empty, package_count, container_count
    - Bazuje na istniejącym `vista_get_containers` z filtrem po location
    - _Requirements: 31.1, 31.3_
  - [x] 16.2 Dodać tool `tantei_chute_containers` do istniejącego `mcp-bridges/tantei/mcp_bridge_tantei.py` — batch search kontenerów na danym chute, zwraca szczegóły (typ, stacking filter, isClosed)
    - Fallback: jeśli Vista nie zwraca danych, użyj Tantei do weryfikacji
    - _Requirements: 31.1, 31.8_
  - [x] 16.3 Włączyć Vista i Tantei bridge'y w `.kiro/settings/mcp.json` (`disabled: false`)
    - _Requirements: 31.7_
  - [ ]* 16.4 Testy jednostkowe: vista_chute_status zwraca poprawny format, UNKNOWN fallback
    - _Requirements: 31.6_

- [x] 17. Checkpoint — nowe bridge'y
  - Upewnić się że wszystkie 3 nowe bridge'y (SSP, QuickSight, Vista) startują poprawnie jako MCP servery, wpisy w mcp.json są poprawne. Zapytać użytkownika jeśli są pytania.

- [x] 18. TamperMonkey — Advisor Mode + ProposalEngine
  - [x] 18.1 Zmodyfikować system trybów pracy: ADVISOR jako domyślny, DRY_RUN, AUTO (ukryty za flagą, wymaga dodatkowego potwierdzenia przy włączaniu)
    - Zaktualizować `OperationMode` type: `'ADVISOR' | 'DRY_RUN' | 'AUTO'`
    - Zaktualizować UI toggle: Advisor / Dry Run / Auto (Auto wymaga confirm dialog)
    - Zaktualizować StateStore — persystencja wybranego trybu
    - _Requirements: 12.1, 12.3, 13.1, 13.2, 13.4_
  - [x] 18.2 Moduł `ProposalEngine` — klasa z metodami: `generateProposals(triggeredRules, context)`, `approveProposal(id)`, `rejectProposal(id, comment?)`, `approveAll()`, `expireStaleProposals()`
    - Proposal data model: id, createdAt, expiresAt (15 min), priority (HIGH/MEDIUM/LOW), status (PENDING/APPROVED/REJECTED/EXPIRED/EXECUTING/EXECUTED/FAILED), action, ruleId, ruleName, reasoning
    - Mapa `rejectedCooldowns` — proposalKey → expiry timestamp (domyślnie 30 min)
    - _Requirements: 24.1, 24.4, 24.5, 24.6, 24.7_
  - [x] 18.3 Moduł `ProposalReasoning` — generowanie pełnego uzasadnienia per propozycja: summary (human-readable), conditionDetails, distanceInfo, clusterInfo, containerInfo, volumeInfo, chuteStatusInfo, estimatedImpact, supportingData
    - _Requirements: 24.1, 24.2_
  - [x] 18.4 Panel Proposals w UI — lista propozycji posortowana wg priorytetu z kolorami (🔴 HIGH, 🟡 MEDIUM, 🟢 LOW), przyciski "Approve" / "Reject" / "Approve All" per propozycja
    - Approve → wykonanie przepinania (POST do STEM) + log w Audit Log z operatorLogin
    - Reject → opcjonalny komentarz, start cooldown (30 min domyślnie, konfigurowalny)
    - Approve All → sekwencyjne wykonanie z 2s delay
    - Expired proposals (>15 min) → auto-mark EXPIRED, szary kolor
    - _Requirements: 13.1, 13.5, 24.2, 24.3, 24.4, 24.5, 24.6, 24.7_
  - [x] 18.5 Zaktualizować pętlę główną — w trybie ADVISOR: RuleEngine.evaluateAll() → ProposalEngine.generateProposals() → UI update (zamiast ActionExecutor)
    - W trybie DRY_RUN: log "WOULD reassign..." bez propozycji i bez POST
    - W trybie AUTO: ActionExecutor jak dotychczas (sekwencyjnie, 2s delay, retry 2x)
    - _Requirements: 12.2, 13.2, 13.3_
  - [x] 18.6 Zaktualizować AuditEntry — dodać pola: proposalId, proposalPriority, operatorLogin, operatorComment, distanceFromGate, chuteStatusAtTime
    - _Requirements: 14.1, 24.4, 24.5_
  - [ ]* 18.7 Testy jednostkowe ProposalEngine: generowanie propozycji, lifecycle (approve/reject/expire), cooldown po rejection, sortowanie wg priorytetu
    - **Property 1: Proposal completeness** — każda propozycja zawiera direction, source chute, target chute, priority, reasoning
    - **Validates: Requirements 24.1**
    - **Property 2: Proposal priority sorting** — sortowanie HIGH → MEDIUM → LOW, stable order
    - **Validates: Requirements 24.3**
    - **Property 3: Proposal lifecycle — cooldown and expiry** — rejected proposals nie pojawiają się w cooldown, expired po 15 min
    - **Validates: Requirements 24.5, 24.7**
    - **Property 13: Operation mode determines execution behavior** — ADVISOR generuje Proposal bez POST, DRY_RUN loguje bez Proposal i POST
    - **Validates: Requirements 12.2, 13.2**

- [x] 19. TamperMonkey — DistanceManager
  - [x] 19.1 Moduł `DistanceManager` — klasa z metodami: `loadFromFile(file)`, `getDistance(gateId, chuteId)`, `getNearestChutes(gateId, limit?)`, `isLoaded()`
    - Parsowanie CSV (kolumny: gate_id, chute_id, distance) i JSON
    - Walidacja formatu — czytelny komunikat błędu przy niepoprawnym pliku
    - Persystencja w GM_setValue — dane przeżywają reload strony
    - _Requirements: 25.1, 25.2, 25.6_
  - [x] 19.2 UI upload dystansów — przycisk "Upload Distance File" w panelu overlay, obsługa drag&drop lub file picker, wyświetlanie statusu: "Loaded: X entries, Y gates, Z chutes"
    - Ostrzeżenie gdy plik nie załadowany: "Distance data not loaded — proposals without proximity optimization"
    - _Requirements: 25.5, 25.6_
  - [x] 19.3 Integracja z ProposalEngine — proximity scoring: dla każdego kandydackiego chute'a oblicz odległość od gate'a obsługującego dany kierunek, preferuj bliższe chuty
    - Dodać distanceInfo do ProposalReasoning: "Chute [X] jest [Y]m od Gate [Z] (obsługuje kierunek [W])"
    - _Requirements: 25.3, 25.4_
  - [ ]* 19.4 Testy jednostkowe DistanceManager: parsowanie CSV/JSON, getNearestChutes, brak danych, round-trip
    - **Property 4: Distance file round-trip parsing** — serialize → parse → identical entries
    - **Validates: Requirements 25.1**
    - **Property 5: Proximity-based chute preference** — bliższy chute = wyższy score
    - **Validates: Requirements 25.3**

- [x] 20. TamperMonkey — ClusterAnalyzer
  - [x] 20.1 Moduł `ClusterAnalyzer` — klasa z metodami: `analyzeCluster(direction, chutePositions)`, `scoreProposalForClustering(direction, targetChute, existingChutes, positions)`
    - Cluster spread = max Euclidean distance między dowolnymi dwoma chutami tego samego kierunku
    - Konfigurowalny próg (domyślnie 50m lub 10 pozycji), persystowany w GM_setValue
    - Flaga CLUSTER_WARNING gdy spread > próg
    - _Requirements: 27.1, 27.2, 27.5_
  - [x] 20.2 Integracja z ProposalEngine — scoring: preferuj chute bliski centroidowi istniejącego clustera, dodaj clusterInfo do ProposalReasoning
    - Warning w propozycji: "Kierunek [X] rozrzucony na [N] chutach, max odległość [Y]m — rozważ konsolidację"
    - _Requirements: 27.2, 27.3_
  - [x] 20.3 Warstwa cluster view w Chute Visualizer — opcjonalne podświetlenie chutów tego samego kierunku tym samym kolorem
    - Toggle w UI: "Show clusters" on/off
    - _Requirements: 27.4_
  - [ ]* 20.4 Testy jednostkowe ClusterAnalyzer: cluster spread calculation, scoring propozycji, threshold warning
    - **Property 6: Cluster spread calculation and threshold warning** — spread = max distance, warning gdy > threshold
    - **Validates: Requirements 27.1, 27.2**
    - **Property 7: Cluster-aware chute scoring** — bliżej centroidu = wyższy score
    - **Validates: Requirements 27.3**

- [x] 21. TamperMonkey — ContainerValidator
  - [x] 21.1 Moduł `ContainerValidator` — klasa z metodami: `isCommercialDirection(stackingFilter)`, `isAllowedContainer(containerType)`, `validateProposal(direction, targetChuteContainerType)`, `detectViolations(stemRules, chuteTypes)`
    - Lista identyfikatorów komercyjnych: ['DHL', 'AtPost', 'InPost', 'DPD', 'UPS'] — konfigurowalny w GM_setValue
    - Dozwolone kontenery dla commercial: pallet, gaylord. Zablokowane: cart, ampale
    - Ampale traktowane jak cart — NIE może być używane dla zamówień komercyjnych
    - _Requirements: 28.1, 28.2, 28.3, 28.4_
  - [x] 21.2 Integracja z ProposalEngine — filtrowanie chutów: wyklucz cart/ampale dla commercial directions, dodaj containerInfo do ProposalReasoning
    - Log: "Chute [X] excluded — container type [cart/ampale] not allowed for commercial direction [Y]"
    - _Requirements: 28.1, 28.2_
  - [x] 21.3 Wykrywanie naruszeń w istniejących przypisaniach STEM — `detectViolations()` skanuje aktualne reservations i zgłasza commercial directions na cart/ampale
    - Alert w UI: "ALERT: Kierunek komercyjny [X] przypisany do chute [Y] z kontenerem [cart/ampale] — wymaga przepinania"
    - Oznaczenie na Chute Visualizer: czerwona ramka z ikoną ⚠️
    - _Requirements: 28.5, 28.6_
  - [x] 21.4 UI konfiguracji identyfikatorów komercyjnych — lista z możliwością dodawania/usuwania, persystowana w GM_setValue
    - _Requirements: 28.4_
  - [ ]* 21.5 Testy jednostkowe ContainerValidator: identyfikacja commercial directions, walidacja container type, wykrywanie violations
    - **Property 8: Commercial direction container enforcement** — commercial → only pallet/gaylord, cart/ampale excluded
    - **Validates: Requirements 28.1, 28.2, 28.3**
    - **Property 9: Container violation detection** — wykrywa commercial na cart/ampale, nie flaguje non-commercial
    - **Validates: Requirements 28.5**

- [x] 22. TamperMonkey — VolumeAnalyzer
  - [x] 22.1 Moduł `VolumeAnalyzer` — klasa z metodą: `analyzeDirection(direction, foresightWip, quicksightHistory?)`
    - Konfigurowalny próg niskiego wolumenu (domyślnie 50 paczek/shift, zakres 10-500), persystowany w GM_setValue
    - Łączenie danych: Foresight WIP (bieżące) + QuickSight (historyczne) → avgVolume
    - Fallback: gdy QuickSight niedostępny → Foresight-only z ostrzeżeniem "Based on current data only — historical data unavailable"
    - Wynik: VolumeAssessment z recommendation: 'prefer_manual_box' (niski wolumen) lub 'any_chute_type'
    - _Requirements: 29.1, 29.2, 29.4, 29.5_
  - [x] 22.2 Integracja z ProposalEngine — dla kierunków z niskim wolumenem preferuj chuty manual/box, dodaj volumeInfo do ProposalReasoning
    - Sugestia: "Kierunek [X] ma [Y] paczek/shift — rozważ przeniesienie na manual [Z] (bliżej gate [W])"
    - _Requirements: 29.1, 29.3_
  - [ ]* 22.3 Testy jednostkowe VolumeAnalyzer: próg niskiego wolumenu, fallback na Foresight-only, recommendation
    - **Property 10: Low volume → manual/box preference** — poniżej progu = prefer_manual_box, powyżej = any_chute_type
    - **Validates: Requirements 29.1, 29.3**

- [x] 23. Integracja — połączenie nowych modułów w pipeline
  - [x] 23.1 Podłączyć pipeline ProposalEngine: RuleEngine → DistanceManager → ClusterAnalyzer → ContainerValidator → VolumeAnalyzer → Vista/Tantei → Proposal
    - Każdy moduł wzbogaca propozycję o swoje dane i scoring
    - Vista/Tantei non-blocking — jeśli niedostępny, ChuteStatus = UNKNOWN z ostrzeżeniem
    - _Requirements: 24.1, 25.3, 27.3, 28.1, 29.1, 31.3, 31.9_
  - [x] 23.2 Zaktualizować pętlę główną — dodać fetch danych z nowych bridge'ów (SSP co 300s, QuickSight co 600s, Vista co 60s) do cyklu odświeżania
    - Graceful degradation — jeśli bridge niedostępny, moduł działa bez tych danych z ostrzeżeniem
    - _Requirements: 25.5, 29.5, 31.9_
  - [x] 23.3 Zaktualizować UI overlay — dodać nowe sekcje: Proposals panel (18.4), Distance upload (19.2), Container config (21.4), Volume threshold slider (22.1), Cluster toggle (20.3)
    - Zaktualizować @connect w nagłówku TamperMonkey dla nowych domen (SSP, QuickSight, Vista)
    - _Requirements: 12.1, 13.1, 13.4, 24.2, 25.5, 28.4_
  - [x] 23.4 Zaktualizować Chute Visualizer — dodać warstwy: container violations (czerwona ramka ⚠️), cluster view (kolorowanie per kierunek), chute status z Vista (empty/not empty w tooltip)
    - Rozszerzyć MergedChute o pola: chuteStatus (Vista), containerViolation (ContainerValidator)
    - Rozszerzyć tooltip o: stan chute'a (Empty / X packages), odległość od gate'a
    - _Requirements: 27.4, 28.6, 31.4_
  - [ ]* 23.5 Test integracyjny: pełny cykl Advisor mode — dane → ewaluacja → pipeline → propozycje → approve → POST → audit log
    - **Property 11: Chute status affects proposal readiness and priority** — NOT_EMPTY = warning + niższy priorytet
    - **Validates: Requirements 31.4, 31.5**
    - **Property 12: Vista unavailable → non-blocking proposals** — UNKNOWN = propozycja generowana z ostrzeżeniem
    - **Validates: Requirements 31.9**

- [x] 24. Checkpoint końcowy — Faza 2
  - Upewnić się że wszystkie testy przechodzą, pipeline Advisor mode działa end-to-end, nowe bridge'y są w mcp.json. Zapytać użytkownika jeśli są pytania.

## Uwagi

- Zadania `*` są opcjonalne (testy) — mogą być pominięte dla szybszego MVP
- POST STEM (2.3, 2.4) i Vinyaas (3.2) to stuby do uzupełnienia po przechwyceniu API z UI
- Nowe bridge'y (SSP, QuickSight, Vista) również startują jako stuby — do uzupełnienia po przechwyceniu API
- Bridge'y wzorowane na `mcp-bridges/stem/mcp_bridge_stem.py` i `mcp-bridges/fclm/mcp_bridge_fclm.py`
- Faza 1 (zadania 1-13): bridge'y + TamperMonkey core + Visualizer — UKOŃCZONA
- Faza 2 (zadania 14-24): nowe bridge'y + Advisor mode + walidatory + integracja
- Vista/Tantei jest non-blocking — timeout 15s, UNKNOWN fallback, nie blokuje propozycji
- Property-based testy walidują correctness properties z design.md (Properties 1-13)
