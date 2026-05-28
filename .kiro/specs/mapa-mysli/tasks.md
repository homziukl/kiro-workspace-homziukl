# Plan Implementacji: Mapa Myśli

## Przegląd

Implementacja interaktywnej aplikacji do map myśli zintegrowanej z Kiro IDE. Stack: React 18 + TypeScript, React Flow, Zustand, Vite, Tailwind CSS, Vitest + fast-check. Zadania ułożone w logicznej kolejności — każde buduje na poprzednich, bez osieroconego kodu.

## Zadania

- [x] 1. Scaffolding projektu i konfiguracja narzędzi
  - [x] 1.1 Zainicjalizuj projekt Vite z React 18 + TypeScript
    - Utwórz `mapa-mysli/` z `npm create vite@latest` (template react-ts)
    - Skonfiguruj `vite.config.ts`, `tsconfig.json`
    - Zainstaluj zależności: `reactflow`, `zustand`, `zod`, `fast-check`, `tailwindcss`, `postcss`, `autoprefixer`
    - Skonfiguruj `tailwind.config.ts` i `postcss.config.js`
    - Utwórz `vitest.config.ts` z jsdom environment
    - Utwórz `src/styles/globals.css` z dyrektywami Tailwind
    - _Wymagania: Decyzje technologiczne z design.md_

  - [x] 1.2 Utwórz strukturę katalogów projektu
    - Utwórz katalogi: `src/components/canvas/`, `src/components/panels/`, `src/components/toolbar/`, `src/components/views/`, `src/components/modals/`, `src/components/shared/`
    - Utwórz katalogi: `src/store/`, `src/store/middleware/`, `src/store/slices/`
    - Utwórz katalogi: `src/engine/`, `src/persistence/`, `src/export/`, `src/collaboration/`, `src/accessibility/`, `src/hooks/`, `src/types/`, `src/utils/`, `src/constants/`
    - Utwórz katalogi: `src/styles/themes/`, `src/__tests__/`
    - Utwórz `src/main.tsx` (entry point) i `src/App.tsx` (root component)
    - _Wymagania: Struktura plików z design.md_

- [x] 2. Typy, modele danych i stałe
  - [x] 2.1 Zdefiniuj typy węzłów, krawędzi i stanu mapy
    - Utwórz `src/types/node.ts` z interfejsami: `MindMapNode`, `NodeStatus`, `SyncStatus`, `LivingNodeState`, `ActivityPulse`, `GuardianConfig`, `GuardianViolation`, `Attachment`, `ConversationMessage`
    - Utwórz `src/types/edge.ts` z interfejsami: `MindMapEdge`, `CrossLink`, `RelationType`
    - Utwórz `src/types/map.ts` z interfejsami: `MindMapState`, `MapSettings`, `MapMetadata`, `ViewMode`, `LayoutAlgorithm`, `ExpandMode`, `SonicMode`
    - Utwórz `src/types/settings.ts` z interfejsem `MapSettings` (pełna definicja)
    - Utwórz `src/types/collaboration.ts` z interfejsami: `CollaborationSession`, `Participant`, `VotingConfig`
    - Utwórz `src/types/kiro.ts` z interfejsami: `KiroElement`, `MapContext`, `GeneratedFile`, `ConflictResolution`
    - _Wymagania: 2.1-2.7, 4.1-4.6, 5.1-5.5, 8.1-8.5, 24.1, 28.1-28.7, 31.1-31.7, 33.1-33.7, 34.1-34.7_

  - [x] 2.2 Zdefiniuj stałe i predefiniowane wartości
    - Utwórz `src/constants/categories.ts` z 8 wbudowanymi kategoriami: feature, bug, idea, research, task, question, decision, risk — każda z nazwą, kolorem i ikoną
    - Utwórz `src/constants/emotionTags.ts` z 7 predefiniowanymi emotion tagami (frustracja, niepewność, eureka, pilne, kluczowe, satysfakcja, krytyczne)
    - Utwórz `src/constants/palettes.ts` z 12 predefiniowanymi paletami kolorystycznymi
    - Utwórz `src/constants/defaults.ts` z domyślnymi wartościami ustawień (MapSettings defaults)
    - Utwórz `src/constants/templates.ts` z 8 wbudowanymi szablonami map (Architektura projektu, Sprint planning, Analiza SWOT, User journey, Drzewo decyzyjne, Retrospektywa, Brainstorm, Roadmapa)
    - _Wymagania: 4.2, 5.1, 15.1, 31.1, 44.1-44.8_

- [x] 3. Schemat walidacji Zod i persystencja
  - [x] 3.1 Zaimplementuj schemat Zod i walidację
    - Utwórz `src/persistence/schema.ts` z pełnym schematem Zod: `MindMapNodeSchema`, `MindMapEdgeSchema`, `CrossLinkSchema`, `MindMapStateSchema`, `MapSettingsSchema`
    - Zaimplementuj funkcje walidacji: `validateMapState(data: unknown): MindMapState`, `validatePartial(data: unknown): Partial<MindMapState>`
    - Zaimplementuj szczegółowe komunikaty błędów z lokalizacją problemu
    - _Wymagania: 24.3, 14.5_

  - [x] 3.2 Zaimplementuj serializer i deserializer
    - Utwórz `src/persistence/serializer.ts` z funkcjami: `serialize(state: MindMapState): string`, `deserialize(json: string): MindMapState`
    - Deserializacja SHALL walidować dane schematem Zod
    - _Wymagania: 24.1, 24.4_

  - [x] 3.3 Zaimplementuj migrację schematu
    - Utwórz `src/persistence/migration.ts` z funkcją `migrate(data: unknown, fromVersion: number): MindMapState`
    - Obsłuż migrację z wersji 1 do aktualnej
    - _Wymagania: 24.6_

  - [x] 3.4 Zaimplementuj localStorage backup
    - Utwórz `src/persistence/localStorageBackup.ts` z funkcjami: `saveBackup(state: MindMapState)`, `loadBackup(mapId: string): MindMapState | null`, `clearBackup(mapId: string)`
    - _Wymagania: 24.5_

  - [ ]* 3.5 Napisz testy właściwości dla serializacji (Property 1, 4)
    - **Property 1: Serializacja/deserializacja mapy (round-trip)**
    - **Validates: Requirements 14.4, 24.4**
    - **Property 4: Walidacja schematu JSON odrzuca nieprawidłowe dane**
    - **Validates: Requirements 24.3, 14.5**

  - [ ]* 3.6 Napisz testy właściwości dla ustawień (Property 27)
    - **Property 27: Ustawienia round-trip**
    - **Validates: Requirements 44.9**

- [x] 4. Zustand store z middleware
  - [x] 4.1 Zaimplementuj główny store Zustand i slices
    - Utwórz `src/store/mapStore.ts` — główny store łączący wszystkie slices
    - Utwórz `src/store/slices/nodesSlice.ts` z akcjami: `addNode`, `removeNode`, `updateNode`, `moveNode` (reparenting)
    - Utwórz `src/store/slices/edgesSlice.ts` z akcjami: `addEdge`, `removeEdge`, `updateEdge`
    - Utwórz `src/store/slices/crossLinksSlice.ts` z akcjami: `addCrossLink`, `removeCrossLink`, `updateCrossLink`
    - Utwórz `src/store/slices/selectionSlice.ts` z akcjami: `selectNode`, `toggleSelection`, `selectRange`, `selectAll`, `clearSelection`
    - Utwórz `src/store/slices/viewSlice.ts` z akcjami: `setViewMode`, `setZoom`, `setPan`, `setFocusNode`
    - Utwórz `src/store/slices/snapshotSlice.ts` z akcjami: `createSnapshot`, `restoreSnapshot`, `deleteSnapshot`
    - Utwórz `src/store/slices/settingsSlice.ts` z akcjami: `updateSettings`, `resetSettings`
    - Utwórz `src/store/selectors.ts` z selektorami: `getNodeById`, `getChildren`, `getSubtree`, `getRootNode`, `getNodesByCategory`, `getNodesByTag`, `getCompletionPercent`
    - _Wymagania: 2.1-2.7, 5.4, 9.1-9.6, 10.1-10.5, 23.1-23.4, 44.1-44.10_

  - [x] 4.2 Zaimplementuj middleware undo/redo
    - Utwórz `src/store/middleware/undoRedo.ts` z logiką temporal undo/redo
    - Przechowuj historię ostatnich 100 operacji
    - Grupuj szybkie edycje tekstu w oknie 500ms jako jedną operację
    - Nowa operacja po undo czyści redo stack
    - _Wymagania: 16.1-16.5_

  - [x] 4.3 Zaimplementuj middleware persist (auto-save)
    - Utwórz `src/store/middleware/persist.ts` z auto-save debounce 1000ms
    - Zapis do pliku JSON + fallback do localStorage przy błędzie
    - _Wymagania: 24.2, 24.5_

  - [ ]* 4.4 Napisz testy właściwości dla undo/redo (Property 7, 8)
    - **Property 7: Undo/Redo jest odwrotnością**
    - **Validates: Requirements 16.2, 16.3**
    - **Property 8: Nowa operacja po Undo czyści redo stack**
    - **Validates: Requirements 16.5**

- [x] 5. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 6. Narzędzia pomocnicze (utils)
  - [x] 6.1 Zaimplementuj utility functions
    - Utwórz `src/utils/idGenerator.ts` z generatorem UUID v4
    - Utwórz `src/utils/treeUtils.ts` z funkcjami: `getSubtree`, `getAncestors`, `getDepth`, `isDescendant`, `getSiblings`, `getTreePath`
    - Utwórz `src/utils/colorUtils.ts` z funkcjami: `hexToRgb`, `rgbToHex`, `getContrastRatio`, `ensureWcagAA`, `lighten`, `darken`
    - Utwórz `src/utils/dateUtils.ts` z formatowaniem dat ISO 8601
    - Utwórz `src/utils/debounce.ts` z generyczną funkcją debounce
    - Utwórz `src/utils/diffEngine.ts` z funkcją `diffSnapshots(current, snapshot): SnapshotDiff` — identyfikuje dodane, usunięte i zmodyfikowane węzły
    - _Wymagania: 2.3, 9.6, 43.4_

  - [ ]* 6.2 Napisz testy właściwości dla snapshot diff (Property 26)
    - **Property 26: Snapshot diff poprawnie identyfikuje zmiany**
    - **Validates: Requirements 9.6**


- [x] 7. Podstawowa kanwa z węzłami (MindMapCanvas)
  - [x] 7.1 Zaimplementuj komponent MindMapCanvas
    - Utwórz `src/components/canvas/MindMapCanvas.tsx` — wrapper React Flow z obsługą pan/zoom
    - Podłącz do Zustand store (nodes, edges, selection)
    - Obsłuż zdarzenia: onNodeClick, onNodeDoubleClick, onNodeDrag, onConnect, onPaneClick
    - Renderuj krawędzie jako krzywe Béziera
    - _Wymagania: 2.1, 2.5, 2.6_

  - [x] 7.2 Zaimplementuj NodeRenderer (custom node)
    - Utwórz `src/components/canvas/NodeRenderer.tsx` — custom node React Flow
    - Renderuj: tytuł, ikonę kategorii, emotion tagi (emoji), sync status badge, ikony załączników
    - Obsłuż stany: selected, multi-selected, ghost (AI suggestion), living node animations
    - Inline editing po double-click (tytuł + opis)
    - _Wymagania: 2.4, 5.5, 31.2, 28.1-28.3_

  - [x] 7.3 Zaimplementuj EdgeRenderer i CrossLinkEdge
    - Utwórz `src/components/canvas/EdgeRenderer.tsx` — custom edge (krzywe Béziera, kolor dziedziczony z rodzica)
    - Utwórz `src/components/canvas/CrossLinkEdge.tsx` — linia przerywana w innym kolorze, z etykietą relacji
    - Podświetlanie obu węzłów przy hover na cross-link
    - _Wymagania: 2.5, 4.4, 8.3, 8.4_

  - [x] 7.4 Zaimplementuj GhostNode (sugestie AI)
    - Utwórz `src/components/canvas/GhostNode.tsx` — półprzezroczysty węzeł z przyciskami Accept/Reject
    - _Wymagania: 7.3_

  - [x] 7.5 Podłącz App.tsx do kanwy
    - Zintegruj MindMapCanvas w App.tsx
    - Załaduj lub utwórz mapę przy starcie (węzeł root z nazwą projektu)
    - _Wymagania: 1.2, 1.4_

- [x] 8. Operacje na drzewie (dodawanie, usuwanie, edycja węzłów)
  - [x] 8.1 Zaimplementuj logikę operacji na węzłach w store
    - `addNode`: tworzy nowy węzeł jako dziecko zaznaczonego, generuje UUID, ustawia domyślne wartości
    - `removeNode`: usuwa węzeł wraz z potomkami (rekurencyjnie), usuwa powiązane krawędzie i cross-linki
    - `updateNode`: aktualizuje właściwości węzła (tytuł, opis, kategoria, tagi, kolory, status)
    - Aktualizuj `metadata.totalNodes`, `metadata.maxDepth` po każdej operacji
    - _Wymagania: 2.2, 2.3, 2.4, 23.2_

  - [ ]* 8.2 Napisz testy właściwości dla operacji na drzewie (Property 5, 6)
    - **Property 5: Dodanie węzła zwiększa liczbę węzłów o 1**
    - **Validates: Requirements 2.2**
    - **Property 6: Usunięcie węzła usuwa go wraz z potomkami**
    - **Validates: Requirements 2.3**

- [x] 9. Skróty klawiaturowe
  - [x] 9.1 Zaimplementuj hook useKeyboardShortcuts
    - Utwórz `src/hooks/useKeyboardShortcuts.ts`
    - Tab → dodaj dziecko zaznaczonego węzła
    - Enter → dodaj rodzeństwo zaznaczonego węzła
    - Delete → usuń zaznaczony węzeł (z potwierdzeniem jeśli włączone w settings)
    - Ctrl+Z → undo, Ctrl+Y → redo
    - Ctrl+C → kopiuj, Ctrl+X → wytnij, Ctrl+V → wklej
    - Ctrl+A → zaznacz wszystkie
    - Ctrl+Shift+Z → Zen Mode
    - _Wymagania: 2.7, 16.2, 16.3, 38.1, 42.1-42.3_

- [x] 10. Snapshot manager i wersjonowanie
  - [x] 10.1 Zaimplementuj SnapshotManager
    - Utwórz `src/persistence/snapshotManager.ts`
    - `createSnapshot(name, description, isAutomatic)`: tworzy snapshot z pełnym stanem mapy
    - `restoreSnapshot(snapshotId)`: przywraca snapshot + tworzy backup aktualnego stanu
    - `rotateSnapshots()`: utrzymuje limit 50, usuwa najstarsze automatyczne
    - Auto-snapshot co 5 minut podczas aktywnej edycji
    - _Wymagania: 9.1-9.5_

  - [ ]* 10.2 Napisz testy właściwości dla snapshotów (Property 16, 17)
    - **Property 16: Snapshot przywrócenie + backup**
    - **Validates: Requirements 9.5**
    - **Property 17: Rotacja snapshotów zachowuje limit**
    - **Validates: Requirements 9.3**

- [x] 11. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 12. Auto-layout (4 algorytmy + Web Worker)
  - [x] 12.1 Zaimplementuj algorytmy auto-layout
    - Utwórz `src/engine/autoLayout.ts` z 4 algorytmami: tree, radial, grid, force-directed
    - Każdy algorytm przyjmuje nodes, edges, pinnedNodeIds i zwraca nowe pozycje
    - Węzły pinned zachowują swoje pozycje
    - _Wymagania: 3.1, 3.2, 3.4_

  - [x] 12.2 Zaimplementuj Web Worker dla dużych map
    - Utwórz `src/engine/autoLayout.worker.ts` — Web Worker wykonujący obliczenia layout dla 100+ węzłów
    - Utwórz `applyLayoutAsync` w `autoLayout.ts` delegujący do workera
    - _Wymagania: 3.5_

  - [x] 12.3 Zaimplementuj animację przejścia layout
    - Animuj przejście węzłów z aktualnych pozycji do nowych w 500ms (CSS transition lub requestAnimationFrame)
    - Dodaj przycisk "Auto Layout" do toolbara z wyborem algorytmu
    - _Wymagania: 3.3_

  - [ ]* 12.4 Napisz test właściwości dla pinned nodes (Property 19)
    - **Property 19: Auto-layout zachowuje przypięte węzły**
    - **Validates: Requirements 3.4**

- [x] 13. Kolory i stylizacja
  - [x] 13.1 Zaimplementuj ColorPicker i propagację kolorów
    - Utwórz `src/components/shared/ColorPicker.tsx` — selektor koloru tła i tekstu z 12 paletami + custom color
    - Zaimplementuj propagację koloru na potomków (z pytaniem użytkownika)
    - Gałęzie dziedziczą kolor od rodzica (chyba że ustawiony ręcznie)
    - _Wymagania: 4.1-4.4_

  - [x] 13.2 Zaimplementuj motywy jasny/ciemny/high contrast
    - Utwórz `src/styles/themes/light.css`, `dark.css`, `highContrast.css` z CSS custom properties
    - Zaimplementuj przełączanie motywów w store (settings.theme)
    - High contrast: kontrast min 4.5:1 tekst, 3:1 UI elements
    - _Wymagania: 4.5, 43.4, 43.5_

  - [ ]* 13.3 Napisz testy właściwości dla kolorów (Property 28, 38)
    - **Property 28: Propagacja koloru na potomków**
    - **Validates: Requirements 4.3, 4.4**
    - **Property 38: Kontrast kolorów spełnia WCAG AA**
    - **Validates: Requirements 43.4**

- [x] 14. Kategorie i tagi
  - [x] 14.1 Zaimplementuj system kategorii i tagów
    - Utwórz `src/components/shared/CategoryBadge.tsx` — ikona + etykieta kategorii na węźle
    - Zaimplementuj tworzenie custom kategorii (nazwa, kolor, ikona)
    - Zaimplementuj przypisywanie wielu tagów tekstowych do węzła
    - Auto-kolor węzła przy przypisaniu kategorii
    - _Wymagania: 5.1-5.3, 5.5, 4.6_

  - [x] 14.2 Zaimplementuj filtrowanie po kategorii
    - Aktywacja filtra wyszarza węzły nienależące do wybranej kategorii, podświetla pasujące
    - _Wymagania: 5.4_

  - [ ]* 14.3 Napisz test właściwości dla filtra kategorii (Property 13)
    - **Property 13: Filtr kategorii wyświetla tylko pasujące węzły**
    - **Validates: Requirements 5.4**

- [x] 15. Linki krzyżowe
  - [x] 15.1 Zaimplementuj tworzenie i zarządzanie linkami krzyżowymi
    - Tryb "Link": przeciągnij linię z węzła do węzła → utwórz CrossLink
    - Etykieta relacji: "zależy od", "blokuje", "powiązane"
    - Wykrywanie cykli w grafie zależności (depends-on, blocks) → ikona ⚠️
    - _Wymagania: 8.1-8.5_

  - [ ]* 15.2 Napisz test właściwości dla wykrywania cykli (Property 15)
    - **Property 15: Wykrywanie cykli w linkach krzyżowych**
    - **Validates: Requirements 8.5**

- [x] 16. Reparenting (drag & drop między gałęziami)
  - [x] 16.1 Zaimplementuj reparenting
    - Utwórz `src/hooks/useDragAndDrop.ts`
    - Drag & drop węzła na inny węzeł → przeniesienie jako dziecko docelowego
    - Highlight węzła docelowego podczas drag-over
    - Przeniesienie zachowuje potomków i metadane
    - Blokada przeniesienia do własnego potomka (komunikat błędu)
    - Menu kontekstowe "Przenieś do..." z wyszukiwaniem
    - _Wymagania: 40.1-40.6_

  - [ ]* 16.2 Napisz testy właściwości dla reparenting (Property 9, 10)
    - **Property 9: Reparenting zachowuje poddrzewo**
    - **Validates: Requirements 40.1, 40.3**
    - **Property 10: Reparenting do własnego potomka jest zablokowany**
    - **Validates: Requirements 40.6**

- [x] 17. Multi-select i operacje grupowe
  - [x] 17.1 Zaimplementuj multi-select i batch operations
    - Utwórz `src/hooks/useMultiSelect.ts` — Ctrl+klik (toggle), Shift+klik (range), Ctrl+A (select all)
    - Utwórz `src/components/canvas/LassoSelection.tsx` — prostokątne zaznaczenie na kanwie
    - Utwórz `src/components/toolbar/BatchOperationsBar.tsx` — pasek akcji: zmiana koloru, kategorii, usunięcie, przeniesienie, grupowanie
    - Operacje grupowe rejestrowane jako jedna operacja undo
    - _Wymagania: 41.1-41.7_

  - [ ]* 17.2 Napisz testy właściwości dla multi-select i batch ops (Property 39, 20)
    - **Property 39: Multi-select Ctrl+klik toggle**
    - **Validates: Requirements 41.1**
    - **Property 20: Batch operations jako jedna operacja undo**
    - **Validates: Requirements 41.7**

- [x] 18. Kopiuj/Wklej
  - [x] 18.1 Zaimplementuj clipboard operations
    - Utwórz `src/hooks/useClipboard.ts`
    - Ctrl+C: kopiuj zaznaczone węzły + potomków do clipboard
    - Ctrl+X: kopiuj + usuń z mapy
    - Ctrl+V: wklej jako dzieci zaznaczonego węzła z nowymi UUID
    - Pomiń cross-linki przy wklejaniu
    - Obsłuż Cross_Map_Paste (między mapami projektów)
    - Komunikat gdy clipboard pusty
    - _Wymagania: 42.1-42.7_

  - [ ]* 18.2 Napisz testy właściwości dla clipboard (Property 11, 12)
    - **Property 11: Kopiuj/Wklej generuje nowe unikalne ID**
    - **Validates: Requirements 42.4**
    - **Property 12: Kopiuj/Wklej pomija linki krzyżowe**
    - **Validates: Requirements 42.5**

- [x] 19. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 20. Persystencja — zapis/odczyt mapy z pliku
  - [x] 20.1 Zintegruj persystencję z plikiem JSON
    - Zaimplementuj zapis mapy do `.kiro/specs/{projekt}/mindmap.json` (debounce 1000ms)
    - Zaimplementuj odczyt mapy z pliku przy starcie (z walidacją Zod + migracja)
    - Fallback do localStorage backup przy błędzie zapisu
    - Obsłuż uszkodzony plik: komunikat błędu + propozycja odtworzenia z snapshotu
    - _Wymagania: 1.3, 1.5, 24.1-24.6_

- [x] 21. Focus Mode
  - [x] 21.1 Zaimplementuj Focus Mode
    - Aktywacja na wybranym węźle → wyświetl tylko ten węzeł i potomków
    - Breadcrumb od korzenia do aktualnego węzła fokusowego
    - Klik na breadcrumb → zmiana fokusa na przodka
    - Dezaktywacja → przywrócenie pełnego widoku z animacją
    - Pełna edycja widocznych węzłów w Focus Mode
    - _Wymagania: 10.1-10.5_

- [x] 22. Minimap i nawigacja
  - [x] 22.1 Zaimplementuj minimapę i wyszukiwanie
    - Utwórz `src/components/canvas/Minimap.tsx` — pomniejszony widok mapy w rogu (React Flow MiniMap)
    - Klik na minimapę → przesunięcie widoku
    - Utwórz `src/components/panels/SearchPanel.tsx` — wyszukiwanie po tytule, opisie, kategorii, tagach
    - Wynik wyszukiwania → centrowanie widoku + pulsująca animacja
    - Utwórz `src/components/panels/OutlinePanel.tsx` — hierarchiczna lista węzłów z nawigacją kliknięciem
    - _Wymagania: 13.1-13.5_

  - [ ]* 22.2 Napisz test właściwości dla wyszukiwania (Property 14)
    - **Property 14: Wyszukiwanie węzłów zwraca poprawne wyniki**
    - **Validates: Requirements 13.3**

- [x] 23. Eksport/Import
  - [x] 23.1 Zaimplementuj eksport do JSON, Markdown, PNG, SVG, PDF
    - Utwórz `src/export/exportJSON.ts` — eksport pełnego stanu mapy
    - Utwórz `src/export/exportMarkdown.ts` — hierarchia nagłówków H1-H6 z tytułami i opisami
    - Utwórz `src/export/exportImage.ts` — PNG/SVG via html-to-image
    - Utwórz `src/export/exportPDF.ts` — PDF via jsPDF
    - Utwórz `src/components/modals/ExportModal.tsx` — modal wyboru formatu
    - _Wymagania: 14.1, 14.3_

  - [x] 23.2 Zaimplementuj import z JSON i Markdown
    - Utwórz `src/export/importJSON.ts` — import z walidacją Zod
    - Utwórz `src/export/importMarkdown.ts` — parsowanie hierarchii nagłówków
    - Utwórz `src/components/modals/ImportModal.tsx` — modal importu z walidacją
    - Szczegółowy komunikat błędu przy nieprawidłowym formacie
    - _Wymagania: 14.2, 14.4, 14.5_

  - [ ]* 23.3 Napisz testy właściwości dla eksportu/importu (Property 2, 3)
    - **Property 2: Eksport/import JSON (round-trip)**
    - **Validates: Requirements 14.4**
    - **Property 3: Eksport Markdown generuje poprawną hierarchię nagłówków**
    - **Validates: Requirements 14.3**

- [x] 24. Szablony map
  - [x] 24.1 Zaimplementuj system szablonów
    - Utwórz `src/components/modals/TemplatePickerModal.tsx` — modal wyboru szablonu z podglądem
    - Generowanie mapy z predefiniowaną strukturą, kategoriami i kolorami
    - Zapisywanie aktualnej mapy jako szablonu niestandardowego do `.kiro/knowledge/mindmap-templates/`
    - _Wymagania: 15.1-15.4_

- [x] 25. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 26. Emotion Tags i Emotion Map View
  - [x] 26.1 Zaimplementuj emotion tagi i widok emocji
    - Utwórz `src/components/shared/EmotionTag.tsx` — emoji badge na węźle
    - Przypisywanie max 3 emotion tagów do węzła
    - Utwórz `src/components/views/EmotionMapView.tsx` — podświetlenie węzłów kolorami emocji, wyszarzenie bez tagów
    - Filtrowanie po emotion tag → wyświetl węzły + ścieżki do korzenia
    - Sugestia AI gdy gałąź ma 3+ węzły z frustracją/niepewnością
    - _Wymagania: 31.1-31.7_

  - [ ]* 26.2 Napisz test właściwości dla emotion tag limit (Property 18)
    - **Property 18: Emotion tag limit — maksymalnie 3 na węzeł**
    - **Validates: Requirements 31.3**

- [x] 27. Panel właściwości węzła i załączniki
  - [x] 27.1 Zaimplementuj PropertiesPanel i załączniki
    - Utwórz `src/components/panels/PropertiesPanel.tsx` — edytor właściwości: tytuł, opis (Markdown), kategoria, tagi, kolory, daty, priorytet, emotion tagi
    - Obsłuż załączniki: tekst Markdown, obraz (PNG/JPG max 2MB), link URL, fragment kodu (z podświetlaniem Prism.js)
    - Miniatura obrazu na węźle, ikony typów załączników (📎🖼️🔗💻)
    - Podgląd załącznika w panelu bocznym
    - _Wymagania: 18.1-18.5, 4.1_

- [x] 28. Gamifikacja i statystyki
  - [x] 28.1 Zaimplementuj panel statystyk i pasek postępu
    - Utwórz `src/components/panels/StatsPanel.tsx` — statystyki: łączna liczba węzłów, głębokość drzewa, kategorie, cross-linki, data utworzenia
    - Pasek postępu: done/total * 100%
    - Oznaczanie węzła jako "done" → przekreślenie + opacity 60%
    - _Wymagania: 23.1-23.4_

  - [ ]* 28.2 Napisz test właściwości dla paska postępu (Property 25)
    - **Property 25: Pasek postępu oblicza poprawny procent**
    - **Validates: Requirements 23.1**

- [x] 29. Heatmapa aktywności i priorytetów
  - [x] 29.1 Zaimplementuj widok Heatmap
    - Utwórz `src/components/views/HeatmapOverlay.tsx` — gradient kolorów na węzłach (niebieski → żółty → czerwony)
    - Metryki: priorytet (ręczny), liczba potomków, data ostatniej edycji, liczba cross-linków
    - Tooltip z wartością metryki przy hover
    - _Wymagania: 12.1-12.4_

- [x] 30. Board View (Kanban)
  - [x] 30.1 Zaimplementuj widok Kanban
    - Utwórz `src/components/views/BoardView.tsx` — gałęzie 1. poziomu jako kolumny, potomkowie jako karty
    - Drag & drop kart między kolumnami → przeniesienie węzła między gałęziami
    - Karty wyświetlają: tytuł, kategorię, priorytet, liczbę pod-węzłów
    - Przełączenie Board → Mind Map odzwierciedla zmiany
    - _Wymagania: 21.1-21.4_

  - [ ]* 30.2 Napisz test właściwości dla Board View sync (Property 24)
    - **Property 24: Board View ↔ Mind Map synchronizacja**
    - **Validates: Requirements 21.2, 21.4**

- [x] 31. Timeline View
  - [x] 31.1 Zaimplementuj widok osi czasu
    - Utwórz `src/components/views/TimelineView.tsx` — pozioma oś czasu z węzłami posiadającymi daty
    - Grupowanie po gałęziach (kolorami), linia dzisiejszej daty
    - Węzły przeterminowane: czerwone, zbliżające się do deadline: pomarańczowe
    - Drag na osi → aktualizacja dat węzła
    - _Wymagania: 22.1-22.5_

  - [ ]* 31.2 Napisz test właściwości dla Timeline (Property 37)
    - **Property 37: Timeline wyświetla tylko węzły z datami**
    - **Validates: Requirements 22.1**

- [x] 32. Living Nodes (żywe węzły)
  - [x] 32.1 Zaimplementuj Living Nodes engine i animacje
    - Utwórz `src/engine/livingNodes.ts` — obliczanie Activity Pulse: editCount7d, lastInteractionAt, linkedFileStatus → pulseScore
    - Utwórz `src/styles/animations.css` — animacje: pulsing (aktywne), fading (nieaktywne 7+ dni), shaking (błędy)
    - Tooltip z Activity Pulse info przy hover
    - Przycisk "Pokaż aktywność" → tryb wizualizacji
    - Opcja wyłączenia animacji w ustawieniach dostępności
    - _Wymagania: 28.1-28.7_

  - [ ]* 32.2 Napisz test właściwości dla Activity Pulse (Property 33)
    - **Property 33: Activity Pulse jest deterministyczny**
    - **Validates: Requirements 28.5**

- [x] 33. Blast Radius (zasięg wpływu)
  - [x] 33.1 Zaimplementuj Blast Radius analyzer
    - Utwórz `src/engine/blastRadius.ts` — analiza zależności: direct (czerwony), indirect (pomarańczowy), distant (żółty)
    - Impact Score 0-100 na podstawie liczby dotkniętych węzłów, głębokości propagacji, krytyczności
    - Ostrzeżenie gdy Impact Score > 70
    - Podświetlenie ścieżki zależności przy hover
    - Porównanie blast radius dwóch węzłów (split-view)
    - _Wymagania: 34.1-34.7_

  - [ ]* 33.2 Napisz testy właściwości dla Blast Radius (Property 21, 22)
    - **Property 21: Blast Radius — strefy wpływu są poprawnie zagnieżdżone**
    - **Validates: Requirements 34.1, 34.2**
    - **Property 22: Impact Score mieści się w zakresie 0-100**
    - **Validates: Requirements 34.5**

- [x] 34. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 35. Guardian Nodes (węzły-strażnicy)
  - [x] 35.1 Zaimplementuj Guardian Engine
    - Utwórz `src/engine/guardianEngine.ts` — tworzenie strażników, cykliczne sprawdzanie (co 30s), historia naruszeń
    - Typy sprawdzeń: max-file-lines, max-directory-depth, required-file-exists, file-naming-pattern, max-import-dependencies
    - Status: ok (🛡️ zielony) / violated (🚨 czerwony + toast)
    - Utwórz `src/components/canvas/GuardianNode.tsx` — wizualizacja strażnika
    - Utwórz `src/components/panels/GuardianPanel.tsx` — lista strażników, statusy, historia naruszeń
    - _Wymagania: 33.1-33.7_

  - [ ]* 35.2 Napisz test właściwości dla Guardian Node (Property 23)
    - **Property 23: Guardian Node wykrywa naruszenia poprawnie**
    - **Validates: Requirements 33.3, 33.4, 33.5**

- [x] 36. Scenario Sandbox (What-If)
  - [x] 36.1 Zaimplementuj Scenario Engine
    - Utwórz `src/engine/scenarioEngine.ts` — tworzenie kopii gałęzi (max 4 scenariusze), porównanie side-by-side
    - Utwórz `src/components/modals/ScenarioSandbox.tsx` — widok porównawczy z oznaczeniem różnic
    - Ocena AI: złożoność (1-10), ryzyko (1-10), szacowany czas
    - "Zastosuj" → zamień oryginalną gałąź + snapshot backup
    - Zamknięcie bez wyboru → usunięcie scenariuszy, przywrócenie oryginału
    - _Wymagania: 35.1-35.7_

  - [ ]* 36.2 Napisz test właściwości dla Scenario Sandbox (Property 36)
    - **Property 36: Scenario Sandbox nie modyfikuje oryginału**
    - **Validates: Requirements 35.1, 35.7**

- [x] 37. Sync Engine + File Watcher
  - [x] 37.1 Zaimplementuj File Watcher
    - Utwórz `src/engine/fileWatcher.ts` — monitorowanie systemu plików: dodanie, usunięcie, modyfikacja, zmiana nazwy
    - Ignorowanie: node_modules, __pycache__, .git, dist, build + wzorce z .gitignore
    - Debounce 2000ms — grupowanie zmian jako jedna operacja sync
    - Toast z informacją o liczbie zmian
    - Przycisk "Synchronizuj teraz" gdy watcher wyłączony
    - _Wymagania: 26.1-26.8_

  - [x] 37.2 Zaimplementuj Sync Engine
    - Utwórz `src/engine/syncEngine.ts` — dwukierunkowa synchronizacja
    - Plik dodany → nowy węzeł z kategorią wg typu pliku
    - Plik usunięty → węzeł "orphaned" + propozycja usunięcia
    - Plik zmodyfikowany → aktualizacja metadanych + wskaźnik zmiany
    - Nowy węzeł "feature"/"spec" → propozycja generowania plików
    - Sync Status na każdym węźle (synced/pending/conflict/orphaned/none)
    - Panel rozwiązywania konfliktów
    - Logowanie operacji sync z możliwością cofnięcia
    - Utwórz `src/components/panels/ConflictResolutionPanel.tsx`
    - Utwórz `src/components/shared/SyncStatusIcon.tsx`
    - _Wymagania: 25.1-25.8_

  - [ ]* 37.3 Napisz testy właściwości dla sync (Property 30, 34, 35)
    - **Property 30: File Watcher ignoruje wykluczone ścieżki**
    - **Validates: Requirements 26.2**
    - **Property 34: Sync Status jest spójny z powiązaniem pliku**
    - **Validates: Requirements 25.2, 25.6**
    - **Property 35: Debounce grupuje zmiany w oknie czasowym**
    - **Validates: Requirements 26.6**

- [x] 38. Kiro Connector (integracja z ekosystemem Kiro)
  - [x] 38.1 Zaimplementuj Kiro Connector
    - Utwórz `src/engine/kiroConnector.ts`
    - Skanowanie `.kiro/` → generowanie węzłów dla specs, steering, hooks, agents, skills
    - Auto-update przy dodaniu/usunięciu pliku w `.kiro/`
    - Podgląd pliku Kiro w panelu bocznym
    - Auto cross-linki między specs a steering files
    - Generowanie szkieletu spec z węzła typu "spec"
    - Badge statusu spec (draft/in-progress/complete)
    - Kontekst mapy dla AI (getMapContextForAI)
    - Auto-update statusu węzła po zakończeniu zadania AI
    - _Wymagania: 6.1-6.8, 27.1-27.7_

- [x] 39. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 40. AI Expander
  - [x] 40.1 Zaimplementuj AI Expander
    - Utwórz `src/engine/aiExpander.ts` — generowanie 3-7 sugerowanych pod-węzłów
    - Tryby: brainstorm (kreatywny), technical (architektura), tasks (podział na zadania), risks (analiza ryzyka)
    - Uwzględnianie kontekstu całej mapy + plików projektu
    - Sugestie jako ghost nodes z opcją accept/reject per węzeł
    - Komunikat gdy brak kontekstu (pusty opis)
    - _Wymagania: 7.1-7.5_

- [x] 41. Talk to Map (rozmowa z mapą)
  - [x] 41.1 Zaimplementuj Talk to Map
    - Utwórz `src/engine/talkToMap.ts` — konwersacja AI w kontekście węzła
    - Utwórz `src/components/panels/TalkToMapPanel.tsx` — panel konwersacji
    - Kontekst: tytuł, opis, przodkowie, potomkowie, cross-linki, kategoria, tagi, pliki
    - Predefiniowane pytania: "Co blokuje?", "Jakie ryzyka?", "Ile czasu?", "Co najpierw?"
    - Przyciski akcji z sugestii AI (dodaj węzeł, utwórz link)
    - Historia konwersacji per węzeł
    - Komunikat o ograniczonym kontekście gdy brak opisu/potomków
    - _Wymagania: 29.1-29.7_

- [x] 42. Gap Detector (wykrywanie luk)
  - [x] 42.1 Zaimplementuj Gap Detector
    - Utwórz `src/engine/gapDetector.ts` — analiza mapy vs typowe wzorce projektów
    - Kategorie luk: error-handling, security, monitoring, logging, testing, documentation, ci-cd, rate-limiting, validation
    - Priorytety: krytyczny, ważny, opcjonalny
    - Sugestie jako ghost nodes z opisem
    - Accept → pełnoprawny węzeł, Reject → ukryj (nie sugeruj ponownie w sesji)
    - Raport: luki per kategoria, % pokrycia, zaakceptowane sugestie
    - _Wymagania: 36.1-36.7_

- [x] 43. Code Map (mapa kodu)
  - [x] 43.1 Zaimplementuj Code Map Engine
    - Utwórz `src/engine/codeMapEngine.ts` — skanowanie plików źródłowych → węzły (katalogi, pliki, klasy, funkcje)
    - Wykrywanie zależności importów → cross-linki
    - Oznaczanie zmodyfikowanych plików z datą
    - Przełączanie Mind Map ↔ Code Map
    - Klik na węzeł pliku → otwarcie w edytorze Kiro
    - _Wymagania: 17.1-17.5_

- [x] 44. Project DNA View
  - [x] 44.1 Zaimplementuj widok Project DNA
    - Utwórz `src/components/views/ProjectDNAView.tsx` — spirala DNA: "Plan" (mapa) vs "Rzeczywistość" (kod)
    - Mostki: zielone (zsynchronizowane), czerwone (niezaimplementowane), pomarańczowe (nieplanowane)
    - Wskaźnik % zgodności planu z rzeczywistością
    - Klik na element → centrowanie na węźle lub otwarcie pliku
    - _Wymagania: 30.1-30.7_

- [x] 45. Presentation Mode
  - [x] 45.1 Zaimplementuj tryb prezentacji
    - Utwórz `src/components/views/PresentationMode.tsx` — gałęzie jako slajdy
    - Nawigacja: strzałka prawo (następny), lewo (poprzedni), Escape (wyjście)
    - Slajd: tytuł, opis, ikona kategorii, pod-węzły jako lista
    - Animacja zoom-in na aktualną gałąź
    - Eksport prezentacji do PDF
    - _Wymagania: 11.1-11.5_

- [x] 46. Archaeology Mode + Video Export
  - [x] 46.1 Zaimplementuj tryb archeolog
    - Utwórz `src/components/views/ArchaeologyMode.tsx` — animacja historii mapy (snapshoty + operacje)
    - Pasek postępu z osią czasu, kontrolki: play, pause, przewijanie, prędkość (0.5x-4x)
    - Fade-in dla nowych węzłów, fade-out czerwony dla usuniętych
    - Panel boczny: data, autor, typ operacji, opis snapshotu
    - Utwórz `src/export/exportVideo.ts` — eksport do WebM lub sekwencji PNG
    - _Wymagania: 32.1-32.7_

- [x] 47. Checkpoint — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

- [x] 48. Sonic Map (sonifikacja)
  - [x] 48.1 Zaimplementuj Sonic Map Engine
    - Utwórz `src/engine/sonicMap.ts` — Web Audio API (Tone.js wrapper)
    - Instrument per gałąź główna, dźwięk zależny od: głębokości (wysokość tonu), potomków (głośność), kategorii (barwa)
    - Crossfade 500ms między gałęziami
    - 3 tryby: ambient, interactive, melody
    - Regulacja głośności niezależna od systemu
    - Synchronizacja z Archaeology Mode
    - Wyłączenie jednym kliknięciem z toolbara
    - _Wymagania: 37.1-37.7_

- [x] 49. Zen Mode
  - [x] 49.1 Zaimplementuj tryb Zen
    - Utwórz `src/components/toolbar/ZenModeBar.tsx` — minimalny pasek (Escape → opcje)
    - Ctrl+Shift+Z → ukryj panele, toolbary, minimapę, powiadomienia
    - Subtelne tło gradientowe, +20% odstępy między węzłami
    - Tylko skróty edycji i nawigacji
    - Timer Pomodoro (25/5 min) w rogu kanwy
    - Auto-snapshot "Zen session" po zakończeniu sesji Pomodoro
    - Zapamiętywanie ustawień Zen Mode
    - _Wymagania: 38.1-38.7_

- [x] 50. Live Collaboration (WebSocket + Yjs)
  - [x] 50.1 Zaimplementuj Live Collaboration
    - Utwórz `src/collaboration/yjsProvider.ts` — Yjs WebSocket provider
    - Utwórz `src/collaboration/awarenessProtocol.ts` — kursory i avatary uczestników
    - Utwórz `src/store/middleware/collaboration.ts` — Yjs sync middleware dla Zustand
    - Utwórz `src/store/slices/collaborationSlice.ts` — stan sesji, uczestnicy
    - Udostępnianie mapy przez unikalny link sesji
    - Synchronizacja zmian < 200ms
    - Last write wins + powiadomienie o konflikcie
    - Utwórz `src/components/panels/ParticipantsPanel.tsx` — lista uczestników z pozycjami
    - Buforowanie offline + auto-sync po reconnect
    - _Wymagania: 19.1-19.5, 45.5_

- [x] 51. Collaborative Voting
  - [x] 51.1 Zaimplementuj głosowanie zespołowe
    - Utwórz `src/collaboration/votingEngine.ts` — logika głosowania
    - Utwórz `src/components/panels/VotingPanel.tsx` — panel głosowania
    - Pula głosów per uczestnik (domyślnie 5, konfigurowalne 1-10)
    - Badge z liczbą głosów na węzłach (real-time)
    - Zamknięcie → ranking + podświetlenie top 3
    - Tryb jawny/anonimowy, opcjonalny limit czasowy z odliczaniem
    - Zapis wyników jako metadane węzłów
    - _Wymagania: 39.1-39.7_

  - [ ]* 51.2 Napisz test właściwości dla głosowania (Property 29)
    - **Property 29: Głosowanie — suma głosów nie przekracza puli**
    - **Validates: Requirements 39.2, 39.3**

- [x] 52. Dostępność (WCAG AA)
  - [x] 52.1 Zaimplementuj pełną dostępność
    - Utwórz `src/accessibility/keyboardNavigation.ts` — nawigacja klawiaturą: góra/dół (rodzeństwo), lewo (rodzic), prawo (dziecko)
    - Utwórz `src/accessibility/ariaLabels.ts` — generowanie aria-label: tytuł, kategoria, status, poziom zagnieżdżenia
    - Utwórz `src/accessibility/screenReaderAnnouncer.ts` — live region announcements (struktura drzewa, relacje)
    - Utwórz `src/accessibility/highContrast.ts` — logika przełączania High Contrast Mode
    - Utwórz `src/components/shared/SkipNavigation.tsx` — link "Przejdź do kanwy"
    - Widoczny focus ring na każdym interaktywnym elemencie
    - Wszystkie akcje dostępne bez myszy
    - _Wymagania: 43.1-43.8_

  - [ ]* 52.2 Napisz testy właściwości dla dostępności (Property 31, 32)
    - **Property 31: Drzewo nawigacji klawiaturowej jest spójne**
    - **Validates: Requirements 43.1**
    - **Property 32: ARIA labels zawierają wymagane informacje**
    - **Validates: Requirements 43.2**

- [x] 53. Ustawienia użytkownika
  - [x] 53.1 Zaimplementuj panel ustawień
    - Utwórz `src/components/panels/SettingsPanel.tsx` — kategorie: Ogólne, Wygląd, Edycja, Synchronizacja, AI, Dostępność, Dźwięk
    - Zapis do `.kiro/knowledge/mindmap-settings.json`
    - Przycisk "Przywróć domyślne" z potwierdzeniem
    - _Wymagania: 44.1-44.10_

- [x] 54. Obsługa błędów i edge cases
  - [x] 54.1 Zaimplementuj Error Boundaries i virtual rendering
    - Utwórz Error Boundaries: CanvasErrorBoundary, PanelErrorBoundary, EngineErrorBoundary
    - Fallback UI z przyciskiem "Odśwież komponent"
    - Virtual rendering dla 500+ węzłów (renderowanie tylko widocznych)
    - Ostrzeżenie wydajności dla 1000+ węzłów z sugestią Focus Mode
    - Mechanizm blokady (lock) dla mapy otwartej w dwóch oknach
    - Timeout AI 15s → komunikat + "Ponów próbę"
    - Obsługa uszkodzonych snapshotów (pominięcie + następny prawidłowy)
    - Brak miejsca na dysku → ostrzeżenie + kompresja snapshotów
    - Pusty workspace → ekran powitalny
    - _Wymagania: 45.1-45.8, 1.5_

- [x] 55. Onboarding i tutorial
  - [x] 55.1 Zaimplementuj onboarding
    - Utwórz `src/components/modals/OnboardingTutorial.tsx` — interaktywny przewodnik krok po kroku
    - Utwórz `src/hooks/useOnboarding.ts` — stan tutoriala (first run detection)
    - Kroki: tworzenie węzła, edycja, drag & drop, auto-layout, kategoria, kolor
    - Podświetlanie elementu UI na każdym kroku
    - Przycisk "Pomiń tutorial" na każdym kroku
    - Ponowne uruchomienie z menu Pomoc
    - Kontekstowe tooltipy dla zaawansowanych funkcji (Focus Mode, Blast Radius, Guardian)
    - Demo Map "Witaj w Mapie Myśli" z predefiniowaną strukturą
    - Panel "Co nowego" po aktualizacji
    - _Wymagania: 46.1-46.8_

- [x] 56. MainToolbar i integracja widoków
  - [x] 56.1 Zaimplementuj główny toolbar i przełączanie widoków
    - Utwórz `src/components/toolbar/MainToolbar.tsx` — pasek narzędzi z przyciskami: dodaj węzeł, auto-layout, widoki, eksport, import, ustawienia, pomoc
    - Przełączanie ViewMode: mindmap, codemap, board, timeline, dna, presentation, archaeology, heatmap, emotion
    - Integracja wszystkich paneli bocznych (properties, outline, search, snapshots, guardian, stats, talk-to-map, settings, participants, voting, conflict-resolution)
    - Toast notifications (`src/components/shared/Toast.tsx`)
    - _Wymagania: 1.1, 13.5, 23.4_

- [x] 57. Checkpoint końcowy — Upewnij się, że wszystkie testy przechodzą
  - Upewnij się, że wszystkie testy przechodzą, zapytaj użytkownika jeśli pojawią się pytania.

## Uwagi

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie referencjonuje konkretne wymagania dla śledzenia pokrycia
- Checkpointy zapewniają inkrementalną walidację
- Testy właściwości (PBT) weryfikują uniwersalne właściwości poprawności (39 properties z design.md)
- Testy jednostkowe weryfikują konkretne przykłady i edge cases
- Generatory danych testowych (arbitraries) w `src/__tests__/arbitraries.ts`
