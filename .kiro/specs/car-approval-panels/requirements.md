# Requirements Document

## Introduction

Rozszerzenie aplikacji CAR (Chute Auto-Reassign) Standalone o dwa nowe panele informacyjne:

1. **Overloaded Chutes Panel** — sekcja u góry widoku Dashboard, wyświetlająca chute'y zbliżające się do limitu pojemności. Dane pochodzą z Foresight (odświeżane w tle co 60s). Panel pozwala operatorowi szybko zidentyfikować chute'y wymagające interwencji (np. reassign kierunku na wolny chute).

2. **Sort-Code Overview Panel** — nowy widok/panel w aplikacji prezentujący mapowanie sort-code'ów na stacking filtry i chute'y. Pokazuje ile chute'ów jest przypisanych do każdego sort-code'a oraz które kierunki (stacking filtry) nie mają przypisanego chute'a. Dane pochodzą z STEM (reservations) i Vinyaas (sort codes / node configuration).

## Glossary

- **CAR_App**: Aplikacja CAR Standalone — narzędzie do zarządzania i monitorowania przypisań chute'ów do kierunków sortacji w FC KTW3.
- **Overloaded_Chutes_Panel**: Komponent UI wyświetlający listę chute'ów, których WIP (Work In Progress) przekracza zdefiniowany próg ostrzegawczy.
- **Sort_Code_Overview_Panel**: Komponent UI prezentujący tabelę sort-code'ów z informacją o przypisanych chute'ach i nieprzypisanych kierunkach.
- **Foresight_Provider**: Moduł pobierający dane projekcji z Foresight GraphQL API (WIP, SLAM, recirc, next15/30/60 per chute).
- **STEM_Provider**: Moduł pobierający dane rezerwacji (chute → stacking filter) z STEM GraphQL API.
- **Vinyaas_Provider**: Moduł pobierający konfigurację node'a z Vinyaas API (sort codes, stacking filters, container types).
- **Data_Merger**: Moduł łączący dane z Foresight, STEM, Vinyaas, Vista i Grafana w zunifikowaną mapę chute'ów.
- **Dashboard_View**: Istniejący widok kolumnowy chute'ów w CAR_App.
- **WIP**: Work In Progress — liczba paczek aktualnie w buforze chute'a.
- **WIP_Level**: Klasyfikacja WIP: low (0-50), medium (51-150), high (151-300), critical (>300).
- **Stacking_Filter**: Kierunek sortacji (np. AMZL-DAH1-ND) przypisany do chute'a w STEM.
- **Sort_Code**: Kod sortowania w Vinyaas mapujący atrybuty paczki na Stacking_Filter.
- **Capacity_Threshold**: Próg WIP, powyżej którego chute jest uznawany za przeciążony (domyślnie: WIP_Level "high" = 151+).
- **Free_Chute**: Chute bez przypisanego Stacking_Filter w STEM.
- **Unassigned_Direction**: Stacking_Filter zdefiniowany w STEM/Vinyaas, który nie ma przypisanego żadnego chute'a.

---

## Requirements

### Requirement 1: Overloaded Chutes Panel — Rendering

**User Story:** Jako operator sortacji, chcę widzieć u góry Dashboard listę chute'ów zbliżających się do limitu pojemności, abym mógł szybko zidentyfikować miejsca wymagające interwencji.

#### Acceptance Criteria

1. WHEN the Dashboard_View renders, THE Overloaded_Chutes_Panel SHALL appear as a horizontal section above the column-based chute grid.
2. THE Overloaded_Chutes_Panel SHALL display all chutes where WIP_Level is "high" (151-300) or "critical" (>300).
3. WHEN no chutes have WIP_Level "high" or "critical", THE Overloaded_Chutes_Panel SHALL display a compact message "Brak przeciążonych chute'ów" and occupy minimal vertical space.
4. FOR EACH overloaded chute displayed, THE Overloaded_Chutes_Panel SHALL show: chute name, current WIP count, assigned Stacking_Filter (shortened), SLAM count, and recirc count.
5. THE Overloaded_Chutes_Panel SHALL color-code each chute card using status colors: orange (#f39c12) for WIP_Level "high", red (#e74c3c) for WIP_Level "critical".
6. THE Overloaded_Chutes_Panel SHALL sort chutes by WIP count in descending order (most overloaded first).

### Requirement 2: Overloaded Chutes Panel — Data Integration

**User Story:** Jako operator sortacji, chcę aby dane o przeciążeniu chute'ów były aktualne i odświeżane automatycznie, abym podejmował decyzje na podstawie bieżących informacji.

#### Acceptance Criteria

1. THE Overloaded_Chutes_Panel SHALL use data from Data_Merger (which combines Foresight_Provider WIP data with STEM_Provider direction data).
2. WHEN Foresight_Provider completes a background refresh cycle (every 60 seconds), THE Overloaded_Chutes_Panel SHALL update its displayed data within 2 seconds.
3. THE Overloaded_Chutes_Panel SHALL display a timestamp showing when the Foresight data was last refreshed.
4. IF Foresight_Provider returns null data, THEN THE Overloaded_Chutes_Panel SHALL display a warning indicator "Brak danych Foresight" instead of chute cards.

### Requirement 3: Overloaded Chutes Panel — Interaction

**User Story:** Jako operator sortacji, chcę móc kliknąć na przeciążony chute, aby zobaczyć szczegóły i szybko podjąć działanie.

#### Acceptance Criteria

1. WHEN the operator clicks on a chute card in the Overloaded_Chutes_Panel, THE CAR_App SHALL display the existing detail popup (from Dashboard_View) with full chute information.
2. WHEN the operator clicks on a chute card, THE CAR_App SHALL copy the Stacking_Filter to the clipboard (consistent with existing Dashboard_View behavior).
3. THE Overloaded_Chutes_Panel SHALL display a projected volume bar (next 15/30/60 min) for each chute card, using the same bar visualization as Dashboard_View.

### Requirement 4: Overloaded Chutes Panel — Configurable Threshold

**User Story:** Jako operator sortacji, chcę móc dostosować próg, od którego chute jest uznawany za przeciążony, aby dopasować panel do aktualnych warunków operacyjnych.

#### Acceptance Criteria

1. THE Overloaded_Chutes_Panel SHALL use a configurable Capacity_Threshold stored in StateStore settings.
2. THE Overloaded_Chutes_Panel SHALL default the Capacity_Threshold to WIP_Level "high" (WIP > 150).
3. WHERE the operator changes the Capacity_Threshold in the Monitor config tab, THE Overloaded_Chutes_Panel SHALL immediately re-filter the displayed chutes.

### Requirement 5: Sort-Code Overview Panel — View Registration

**User Story:** Jako operator sortacji, chcę mieć dostęp do nowego widoku Sort-Code Overview z paska nawigacji, abym mógł przełączać się między widokami.

#### Acceptance Criteria

1. THE CAR_App SHALL add a new view button "📋 Sort Codes" to the status bar alongside existing view buttons (Dashboard, Canvas Map, Monitor).
2. WHEN the operator clicks the "Sort Codes" view button, THE CAR_App SHALL switch to the Sort_Code_Overview_Panel and hide other views.
3. WHEN the operator switches away from the Sort_Code_Overview_Panel, THE CAR_App SHALL destroy the panel and restore the selected view.

### Requirement 6: Sort-Code Overview Panel — Direction Table

**User Story:** Jako operator sortacji, chcę widzieć tabelę wszystkich kierunków (stacking filtrów) z informacją o przypisanych chute'ach, abym wiedział które kierunki wymagają przypisania.

#### Acceptance Criteria

1. THE Sort_Code_Overview_Panel SHALL display a table of all Stacking_Filters known from STEM_Provider reservations.
2. FOR EACH Stacking_Filter, THE Sort_Code_Overview_Panel SHALL show: direction name, number of assigned chutes, list of assigned chute labels, and container type (from Vinyaas_Provider).
3. THE Sort_Code_Overview_Panel SHALL highlight Unassigned_Directions (Stacking_Filters with zero assigned chutes) with a red (#e74c3c) left border and "UNASSIGNED" badge.
4. THE Sort_Code_Overview_Panel SHALL sort directions by default: unassigned first, then by number of assigned chutes ascending.
5. THE Sort_Code_Overview_Panel SHALL display a summary header showing: total directions count, assigned directions count, unassigned directions count, and total chutes used.

### Requirement 7: Sort-Code Overview Panel — Sort Code Mapping

**User Story:** Jako operator sortacji, chcę widzieć mapowanie sort-code'ów na stacking filtry, abym rozumiał pełny łańcuch sortacji.

#### Acceptance Criteria

1. THE Sort_Code_Overview_Panel SHALL fetch sort-code data from Vinyaas_Provider (node configuration).
2. FOR EACH Stacking_Filter row, THE Sort_Code_Overview_Panel SHALL display associated sort codes (from Vinyaas) as compact badges.
3. IF Vinyaas_Provider data is not available, THEN THE Sort_Code_Overview_Panel SHALL display the direction table without sort-code badges and show a warning "Dane Vinyaas niedostępne".

### Requirement 8: Sort-Code Overview Panel — Search and Filter

**User Story:** Jako operator sortacji, chcę móc wyszukiwać i filtrować kierunki, abym szybko znalazł interesujący mnie sort-code lub kierunek.

#### Acceptance Criteria

1. THE Sort_Code_Overview_Panel SHALL provide a search input that filters directions by name, sort code, or chute label (substring match, case-insensitive).
2. THE Sort_Code_Overview_Panel SHALL provide filter toggles: "Show All", "Unassigned Only", "Multi-Chute" (directions with 2+ chutes).
3. WHEN the operator types in the search input, THE Sort_Code_Overview_Panel SHALL filter results in real-time (within 100ms).

### Requirement 9: Sort-Code Overview Panel — Data Refresh

**User Story:** Jako operator sortacji, chcę aby dane w panelu Sort-Code Overview były aktualne i mogły być odświeżone na żądanie.

#### Acceptance Criteria

1. THE Sort_Code_Overview_Panel SHALL use data from STEM_Provider (reservations + resources) and Vinyaas_Provider (sort codes).
2. THE Sort_Code_Overview_Panel SHALL provide a "Refresh" button that triggers a fresh fetch from STEM_Provider and Vinyaas_Provider.
3. WHILE the refresh is in progress, THE Sort_Code_Overview_Panel SHALL display a loading indicator and disable the Refresh button.
4. WHEN STEM_Provider or Vinyaas_Provider data changes (via background refresh), THE Sort_Code_Overview_Panel SHALL update its display automatically.

### Requirement 10: Sort-Code Overview Panel — Chute Interaction

**User Story:** Jako operator sortacji, chcę móc kliknąć na chute w tabeli Sort-Code Overview, aby przejść do niego na mapie Canvas.

#### Acceptance Criteria

1. WHEN the operator clicks on a chute label in the Sort_Code_Overview_Panel, THE CAR_App SHALL switch to Canvas Map view and zoom to the selected chute using CanvasRenderer.zoomToElement().
2. WHEN the operator clicks on a direction name, THE CAR_App SHALL copy the full Stacking_Filter name to the clipboard.

### Requirement 11: UI Style Compliance

**User Story:** Jako użytkownik aplikacji, chcę aby nowe panele były spójne wizualnie z istniejącym interfejsem CAR_App.

#### Acceptance Criteria

1. THE Overloaded_Chutes_Panel SHALL use white (#fff) text for labels and values on the dark background (#1a1a2e), with minimum font-weight 600 for labels and 700 for numeric values.
2. THE Sort_Code_Overview_Panel SHALL use white (#fff) text for labels and values on the dark background (#1a1a2e), with minimum font-weight 600 for labels and 700 for numeric values.
3. THE Overloaded_Chutes_Panel SHALL use the existing CAR_App font family ('Segoe UI', sans-serif) and color scheme (background #1a1a2e, header #0f3460, borders #333).
4. THE Sort_Code_Overview_Panel SHALL use the existing CAR_App font family ('Segoe UI', sans-serif) and color scheme (background #1a1a2e, header #0f3460, borders #333).
5. THE Overloaded_Chutes_Panel and Sort_Code_Overview_Panel SHALL use status colors: green (#27ae60) for healthy, orange (#f39c12) for warning, red (#e74c3c) for critical states.
