# Requirements Document

## Introduction

System wspomagania decyzji o przepinaniu chutów (sortation chutes) na sorterze KTW3-ShippingSorter1. W pierwszej fazie system działa jako **Advisor** — analizuje stan sortacji, odległości gate-chute, wolumeny historyczne i bieżące, a następnie **proponuje** operatorowi optymalne przepinania z uzasadnieniem. Operator podejmuje ostateczną decyzję i zatwierdza lub odrzuca propozycje. Automatyczne wykonywanie przepinań (tryb AUTO) pozostaje w kodzie jako opcja na przyszłość, ale domyślnie jest wyłączone.

System uwzględnia:
- **Bliskość fizyczną** — propozycje otwarcia dodatkowych flatów/chutów bazują na odległości gate→chute (plik dystansów)
- **Clustering kierunków** — subsort danego kierunku nie powinien być rozrzucony po całym magazynie, chuty powinny być blisko siebie
- **Typ kontenera** — zamówienia komercyjne (DHL, AtPost, InPost itp.) mogą trafiać TYLKO na palety/gaylord, NIE na carty ani ampale
- **Priorytet manual/box** — kierunki z niskim wolumenem powinny trafiać na manualne chuty (boxy)
- **Dane historyczne** — bridge do QuickSight z wolumenami per kierunek
- **Stan chute'a** — bridge do Vista/Tantei sprawdzający czy chute jest pusty przed propozycją przepinania

Projekt startuje jako skrypt TamperMonkey (userscript) działający na domenie `sort-eu.aka.amazon.com`, z dostępem do sesji SSO. Docelowo zostanie przekształcony w samodzielną stronę.

Źródła danych:
- **Foresight** (GET only) — `https://sort-eu.aka.amazon.com/graphql` — GraphQL API zwracający stan sortera: WIP, projekcje wolumenów, obciążenie chutów, rekomendacje DRA
- **STEM** (GET + POST) — `https://stem-eu.corp.amazon.com/node/KTW3/sortationRules` — reguły sortowania (reservations): odczyt aktualnych przypisań chute→kierunek oraz zapis nowych przypisań
- **SSP** — system przypisań gate→kierunek — informacja który gate obsługuje który kierunek
- **QuickSight** — dane historyczne o wolumenach paczek/zamówień per kierunek
- **Vista/Tantei** — monitoring stanu chute'a w czasie rzeczywistym (czy jest pusty, ile paczek)

## Glossary

- **Foresight**: system Amazon do prognozowania wolumenów outbound na sorterze — WIP, Split WIP, SLAM received, pending induction
- **Foresight_GraphQL**: endpoint `https://sort-eu.aka.amazon.com/graphql` — wszystkie operacje przez POST z `operationName`
- **STEM**: System for Tracking Equipment and Maintenance — zarządzanie konfiguracją sortowania (reguły, sprzęt)
- **STEM_REST_API**: REST endpointy STEM do odczytu i zapisu reguł sortowania (do przechwycenia z UI)
- **Reservation**: reguła sortowania w STEM — przypisanie kierunku (stackingFilter) do zasobu (chute)
- **stackingFilter**: kierunek/trasa przypisana do chute'a (np. `AMZL-DAH1-ND`, `AIR-EDDP`)
- **Chute**: zjazd na sorterze, identyfikowany przez label (np. `S01485`, `BOX-078-A`)
- **WIP**: Work In Progress — wolumen paczek w pipeline'ie sortowania
- **Split_WIP**: frakcja WIP przypadająca na konkretny chute
- **CPT**: Critical Pull Time — deadline na wyciągnięcie paczek
- **DRA**: Dynamic Resource Allocation — system rekomendacji przepinań w Foresight
- **Reassignment_Rule**: reguła użytkownika: warunek + akcja przepinania
- **Dry_Run**: tryb testowy — symulacja bez zapisu do STEM
- **Audit_Log**: rejestr przepinań z timestampem, uzasadnieniem i statusem
- **CSRF_Token**: token anti-CSRF wymagany przy POST do STEM
- **MCP_Bridge**: Python server implementujący Model Context Protocol do komunikacji z zewnętrznym API
- **Advisor_Mode**: tryb pracy systemu — system generuje propozycje przepinań z uzasadnieniem, ale NIE wykonuje ich automatycznie; operator decyduje o zatwierdzeniu
- **Gate**: brama załadunkowa w magazynie, przez którą wychodzą paczki na konkretny kierunek/trasę
- **Gate_Chute_Distance**: odległość fizyczna (w metrach lub jednostkach magazynowych) między gate'em a chute'em — im bliżej, tym efektywniejszy transport
- **Ampale**: plastikowa paleta (nowy typ kontenera) — traktowana jak cart, NIE może być używana do zamówień komercyjnych
- **Manual_Chute**: chute typu box/manual — ładowany ręcznie przez pracowników, nie bezpośrednio do kontenerów; preferowany dla kierunków z niskim wolumenem
- **Commercial_Order**: zamówienie komercyjne (DHL, AtPost, InPost, DPD, UPS itp.) — wymaga kontenera typu pallet/gaylord, NIE cart/ampale
- **SSP**: system przypisań gate→kierunek — źródło informacji który gate obsługuje który kierunek sortowania
- **QuickSight**: narzędzie BI Amazona — źródło danych historycznych o wolumenach paczek/zamówień per kierunek
- **Vista**: system monitoringu chute'ów w czasie rzeczywistym — informacja czy chute jest pusty, ile paczek czeka
- **Tantei**: alternatywny/uzupełniający system monitoringu stanu chute'a
- **Direction_Cluster**: grupa chutów obsługujących ten sam kierunek sortowania — powinny być fizycznie blisko siebie na sorterze
- **Proposal**: propozycja przepinania wygenerowana przez system w trybie Advisor — zawiera: co przepiąć, skąd, dokąd, dlaczego, priorytet

## Requirements

### Requirement 1: Foresight MCP Bridge — pobieranie projekcji WIP
**User Story:** Jako operator sortacji chcę pobierać aktualne projekcje WIP z Foresight, aby wiedzieć jakie wolumeny spływają na poszczególne chuty i sortery.

**Acceptance Criteria:**
1. Given site code KTW3, when bridge wywołuje `getFacilityProjections`, then zwraca drzewo: sorter → chute → stacking area z pakietami (SLAM received, pending induction, WIP 15/30/60/120/180/240 min, Split WIP, next CPT)
2. Given poprawna sesja SSO, when bridge łączy się z `https://sort-eu.aka.amazon.com/graphql`, then uwierzytelnia się cookie z przeglądarki (browser-cookie3)
3. Given odpowiedź GraphQL, when dane zawierają `chuteToVirtualSorterMappings`, then bridge zwraca mapowanie chute→virtualSorter
4. Given timeout lub błąd sieci, when bridge nie może połączyć się z Foresight, then zwraca czytelny komunikat błędu z typem (TIMEOUT, NETWORK, AUTH_EXPIRED)

### Requirement 2: Foresight MCP Bridge — atrybuty i konfiguracja facility

**User Story:** Jako operator chcę znać konfigurację facility (flagi LCOS, COSMIC, CrossBelt, progi), aby system wiedział jakie strategie sortowania są aktywne.

**Acceptance Criteria:**
1. Given site code, when bridge wywołuje `getNodeAttributes`, then zwraca flagi: isLcosEnabled, isCosmicEnabled, isCrossBeltEnabled, optimizationStrategyAttributeList
2. Given site code, when bridge wywołuje `getFacilityConfiguration`, then zwraca konfigurację użytkownika (namespace, key, value) z timestampem i userId
3. Given odpowiedź, when dane zawierają cosmicAttributes, then bridge parsuje isAutoModeEnabled i isCosmicEnabled

### Requirement 3: Foresight MCP Bridge — rekomendacje DRA

**User Story:** Jako operator chcę pobierać rekomendacje DRA (Dynamic Resource Allocation), aby widzieć proponowane przepinania i ich statusy.

**Acceptance Criteria:**
1. Given site code i strategy, when bridge wywołuje `getResourceAllocationPlan`, then zwraca plan z: planId, recommendations (stackingFilter, currentAllocations, proposedAllocations, status, chutes, nextCpt)
2. Given rekomendacja, when ma proposedAllocations, then bridge zwraca: operation (ADD/REMOVE), proposedResources z resourceLabel i chute info
3. Given rekomendacja, when ma dependentRecommendationGroup, then bridge zwraca id grupy i kolejność w grupie

### Requirement 4: Foresight MCP Bridge — statystyki stacking filters

**User Story:** Jako operator chcę znać wolumeny SLAM i recirkulacji per stacking filter, aby ocenić obciążenie kierunków.

**Acceptance Criteria:**
1. Given site code, strategy i lista stackingFilters, when bridge wywołuje `getStackingFilterStatistics`, then zwraca per filter: stackingFilterName, slammedVolume, recircVolume
2. Given pusta lista filtrów, when bridge wywołuje query, then zwraca pusty wynik bez błędu

### Requirement 5: Foresight MCP Bridge — struktura i konfiguracja

**User Story:** Jako developer chcę aby bridge Foresight był MCP serverem w Pythonie, zgodnym z wzorcem istniejących bridge'ów.

**Acceptance Criteria:**
1. Given bridge, when uruchomiony, then działa jako MCP server (stdio transport) z narzędziami: `foresight_projections`, `foresight_node_attributes`, `foresight_config`, `foresight_dra_plan`, `foresight_sf_stats`
2. Given bridge, when konfigurowany, then przyjmuje env vars: `FORESIGHT_BASE_URL`, `FORESIGHT_SITE_CODE`, `FORESIGHT_TIMEOUT`
3. Given bridge, when wysyła GraphQL query, then używa wspólnego dokumentu query z `operationName` do wyboru operacji (wzorzec z Foresight SPA)
4. Given bridge, when plik umieszczony w `mcp-bridges/foresight/mcp_bridge_foresight.py`, then jest zgodny z konwencją projektu

### Requirement 6: STEM Bridge rebuild — odczyt reguł sortowania (REST)

**User Story:** Jako operator chcę odczytywać aktualne reguły sortowania z STEM przez REST API (zamiast GraphQL), aby mieć dostęp do pełnych danych o przypisaniach chute→kierunek.

**Acceptance Criteria:**
1. Given site code KTW3, when bridge pobiera reguły, then używa REST endpointów przechwyconych z UI strony `https://stem-eu.corp.amazon.com/node/KTW3/sortationRules`
2. Given odpowiedź REST, when dane zawierają reservations, then bridge normalizuje je do formatu: chute, direction, all_directions, reservation_id, start_time, end_time, user_login, properties
3. Given auth, when bridge łączy się z STEM, then używa Kerberos/SSPI (httpx_negotiate_sspi) — ten sam wzorzec co obecny bridge
4. Given CSRF, when bridge potrzebuje tokenu, then pobiera go z `/csrfToken` endpoint

### Requirement 7: STEM Bridge rebuild — zapis reguł sortowania (POST)

**User Story:** Jako system automatyzacji chcę zapisywać nowe przypisania chutów w STEM przez POST, aby automatycznie przepinać kierunki.

**Acceptance Criteria:**
1. Given nowe przypisanie (chute + stackingFilter), when bridge wysyła POST, then używa REST endpointu STEM do utworzenia/aktualizacji reservation
2. Given POST request, when wysyłany, then zawiera CSRF token w headerze `anti-csrftoken-a2z`
3. Given sukces POST, when STEM potwierdza zapis, then bridge zwraca nowy/zaktualizowany reservation z ID
4. Given błąd POST (409 conflict, 400 bad request), when STEM odrzuca zmianę, then bridge zwraca czytelny komunikat z kodem błędu
5. Given operacja DELETE, when trzeba usunąć przypisanie, then bridge obsługuje usuwanie reservation

### Requirement 8: STEM Bridge rebuild — struktura MCP

**User Story:** Jako developer chcę aby przebudowany bridge STEM był MCP serverem zastępującym obecny `mcp-bridges/stem/mcp_bridge_stem.py`.

**Acceptance Criteria:**
1. Given bridge, when uruchomiony, then udostępnia narzędzia: `stem_get_sortation_rules`, `stem_get_equipment`, `stem_summary`, `stem_update_rule`, `stem_delete_rule`
2. Given bridge, when plik w `mcp-bridges/stem/mcp_bridge_stem.py`, then zastępuje obecną implementację (backup starej jako `_old`)
3. Given bridge, when REST endpointy nie są jeszcze znane, then implementacja POST/DELETE jest stubem z TODO do uzupełnienia po przechwyceniu calli z UI

### Requirement 9: TamperMonkey Script — odczyt danych z Foresight

**User Story:** Jako operator chcę aby skrypt TamperMonkey automatycznie pobierał dane WIP z Foresight, aby miał aktualny obraz stanu sortera.

**Acceptance Criteria:**
1. Given skrypt uruchomiony na `https://sort-eu.aka.amazon.com/foresight/*`, then przechwytuje lub odpytuje GraphQL API o projekcje WIP
2. Given dane WIP, when pobrane, then skrypt parsuje drzewo: sorter → chute → stacking filter z wolumenami
3. Given odświeżanie, when dane się zmieniają (Foresight auto-refresh co ~30s), then skrypt aktualizuje swój stan

### Requirement 10: TamperMonkey Script — odczyt reguł z STEM

**User Story:** Jako operator chcę aby skrypt pobierał aktualne reguły sortowania z STEM, aby wiedział jakie przypisania chute→kierunek obowiązują.

**Acceptance Criteria:**
1. Given skrypt, when potrzebuje reguł STEM, then wykonuje cross-origin fetch do `https://stem-eu.corp.amazon.com` z credentials (SSO cookies)
2. Given odpowiedź STEM, when zawiera reservations, then skrypt buduje mapę: chute → [przypisane kierunki]
3. Given błąd CORS lub auth, when fetch się nie powiedzie, then skrypt wyświetla komunikat z instrukcją (np. "otwórz STEM w nowej karcie aby odświeżyć sesję")

### Requirement 11: TamperMonkey Script — definiowanie reguł przepinania

**User Story:** Jako operator chcę definiować reguły przepinania chutów w UI skryptu, aby system wiedział kiedy i jak przepinać.

**Acceptance Criteria:**
1. Given UI skryptu, when operator tworzy regułę, then definiuje: warunek (np. "WIP na chute X > 200 przez 5 min") + akcję (np. "przepnij kierunek Y z chute X na chute Z")
2. Given reguły, when zapisane, then przechowywane w localStorage/GM_setValue z możliwością eksportu/importu JSON
3. Given reguła, when warunek spełniony, then skrypt oznacza ją jako "triggered" i przechodzi do wykonania (lub dry run)

### Requirement 12: TamperMonkey Script — wykonywanie przepinań (Advisor jako domyślny tryb)

**User Story:** Jako operator chcę aby system domyślnie działał w trybie Advisor (propozycje), a tryb AUTO był dostępny jako opcja do włączenia w przyszłości.

**Acceptance Criteria:**
1. Given domyślna konfiguracja, when skrypt startuje, then tryb pracy ustawiony jest na ADVISOR (nie AUTO)
2. Given tryb ADVISOR, when reguła triggered, then system generuje Proposal z uzasadnieniem i wyświetla go operatorowi BEZ automatycznego wysyłania POST do STEM
3. Given tryb AUTO (opcjonalny, ukryty za flagą), when włączony przez operatora, then skrypt wysyła POST do STEM zmieniający przypisanie chute
4. Given przepinanie (w trybie AUTO), when wykonane, then skrypt loguje: timestamp, reguła, stary stan, nowy stan, status (success/fail)
5. Given przepinanie (w trybie AUTO), when STEM zwraca błąd, then skrypt retry max 2 razy z 5s delay, potem oznacza jako FAILED
6. Given wiele reguł triggered jednocześnie, when kolejkowane, then wykonywane sekwencyjnie (nie równolegle) z 2s delay między nimi

### Requirement 13: TamperMonkey Script — tryby pracy (Advisor / Dry Run / Auto)

**User Story:** Jako operator chcę przełączać się między trybami pracy: Advisor (propozycje), Dry Run (symulacja) i Auto (automatyczne wykonanie), aby kontrolować poziom automatyzacji.

**Acceptance Criteria:**
1. Given tryb Advisor (domyślny), when reguła triggered, then system wyświetla propozycję w panelu Proposals z przyciskami "Approve" / "Reject" / "Approve All"
2. Given tryb Dry Run, when reguła triggered, then skrypt loguje planowaną akcję BEZ wysyłania POST do STEM i BEZ wyświetlania propozycji do zatwierdzenia
3. Given dry run log, when wyświetlany, then pokazuje: "WOULD reassign [kierunek] from [chute_old] to [chute_new] because [warunek]"
4. Given przełącznik trybów (Advisor / Dry Run / Auto), when w UI, then widoczny i łatwo dostępny; tryb Auto wymaga dodatkowego potwierdzenia przy włączaniu
5. Given tryb Advisor, when operator klika "Approve" na propozycji, then system wykonuje przepinanie (POST do STEM) i loguje wynik

### Requirement 14: TamperMonkey Script — Audit Log

**User Story:** Jako operator chcę pełny log wszystkich przepinań (wykonanych i planowanych), aby mieć historię zmian.

**Acceptance Criteria:**
1. Given każda akcja (wykonana lub dry run), when zalogowana, then zawiera: timestamp, rule_name, condition_met, old_assignment, new_assignment, status, response_code
2. Given audit log, when wyświetlany w UI, then sortowany chronologicznie z filtrowaniem po statusie (SUCCESS, FAILED, DRY_RUN)
3. Given audit log, when eksportowany, then jako JSON lub CSV


### Requirement 15: Zabezpieczenie przed masowym przepinaniem (Change Limit)

**User Story:** Jako operator chcę aby system nie przepinał więcej niż 15% chutów naraz, aby uniknąć destabilizacji sortera.

**Acceptance Criteria:**
1. Given konfigurowalny próg (domyślnie 15%), when liczba planowanych zmian w jednym cyklu przekracza próg, then system blokuje WSZYSTKIE zmiany w tym cyklu i loguje ostrzeżenie
2. Given blokada, when wyświetlana w UI, then pokazuje: "BLOCKED: X changes planned, limit is Y (Z%)" z listą planowanych zmian
3. Given próg, when konfigurowany przez użytkownika, then akceptuje wartości 5-50% z domyślnym 15%
4. Given snapshot STEM, when przed każdym cyklem przepinań, then system zapisuje pełny obraz aktualnych reguł sortowania (snapshot) do GM_setValue
5. Given snapshot, when użytkownik klika "Reset to snapshot", then system przywraca wszystkie reguły do stanu ze snapshotu przez serię POST do STEM
6. Given snapshoty, when przechowywane, then system trzyma ostatnie 5 snapshotów z timestampem i opisem (auto/manual)

### Requirement 16: Zabezpieczenie single-instance (Lock Mechanism)

**User Story:** Jako operator chcę aby skrypt działał tylko na jednym stanowisku jednocześnie, aby uniknąć konfliktów przy równoczesnym przepinaniu z dwóch komputerów.

**Acceptance Criteria:**
1. Given mechanizm lock, when skrypt startuje, then przypisuje unikatowy "lock direction" (nieużywany kierunek) do nieużywanego chute'a w STEM jako marker
2. Given lock marker w STEM, when inny instance skryptu startuje, then wykrywa istniejący lock i przechodzi w tryb READ-ONLY (widzi dane, nie przepina)
3. Given lock, when instance który go posiada zamyka stronę/tab, then lock jest zwalniany (usunięcie markera z STEM)
4. Given lock, when instance nie odświeżył locka przez >5 minut (heartbeat), then lock uznawany za stale i może być przejęty przez inny instance
5. Given lock status, when wyświetlany w UI, then pokazuje: "ACTIVE — you own the lock" / "READ-ONLY — lock held by [login] since [time]"

### Requirement 17: Debugger z reasoning

**User Story:** Jako operator chcę widzieć szczegółowe uzasadnienie dlaczego system przepiął (lub chciał przepiąć) dany chute, aby rozumieć logikę decyzji.

**Acceptance Criteria:**
1. Given każda ewaluacja reguły, when reguła jest triggered, then system generuje reasoning chain: "Rule [name] triggered because: [condition details with actual values] → Action: [reassign X from A to B]"
2. Given reasoning, when wyświetlany w debuggerze, then zawiera: aktualne wartości WIP/SLAM, próg z reguły, czas spełnienia warunku, stan chute'a źródłowego i docelowego
3. Given debugger panel w UI, when otwarty, then pokazuje live feed ewaluacji reguł z kolorami: zielony (triggered), szary (not met), czerwony (blocked by limit/lock)
4. Given reasoning, when zapisywany w audit log, then każdy wpis zawiera pełny reasoning string oprócz standardowych pól
5. Given eksport, when użytkownik eksportuje audit log, then reasoning jest częścią eksportu (JSON/CSV)


### Requirement 18: Vinyaas MCP Bridge — odczyt konfiguracji sort codes

**User Story:** Jako operator chcę pobierać konfigurację sort codes z Vinyaas, aby wiedzieć jakie stacking filters są zdefiniowane i jak mapują się na kierunki sortowania.

**Acceptance Criteria:**
1. Given site code KTW3, when bridge pobiera dane z Vinyaas, then zwraca listę sort codes z ich konfiguracją (stacking filters, mapowania, statusy)
2. Given auth, when bridge łączy się z `https://vinyaas-ui-eu.amazon.com`, then uwierzytelnia się przez SSO cookies z przeglądarki (browser-cookie3)
3. Given odpowiedź, when dane zawierają sort code configurations, then bridge normalizuje je do płaskiej struktury: sort_code, stacking_filter, direction, status, properties
4. Given timeout lub błąd sieci, when bridge nie może połączyć się z Vinyaas, then zwraca czytelny komunikat błędu (TIMEOUT, NETWORK, AUTH_EXPIRED)

### Requirement 19: Vinyaas MCP Bridge — struktura MCP

**User Story:** Jako developer chcę aby bridge Vinyaas był MCP serverem w Pythonie, zgodnym z wzorcem istniejących bridge'ów.

**Acceptance Criteria:**
1. Given bridge, when uruchomiony, then działa jako MCP server (stdio transport) z narzędziami: `vinyaas_sort_codes`, `vinyaas_stacking_filters`, `vinyaas_summary`
2. Given bridge, when konfigurowany, then przyjmuje env vars: `VINYAAS_BASE_URL`, `VINYAAS_SITE_CODE`, `VINYAAS_TIMEOUT`
3. Given bridge, when plik umieszczony w `mcp-bridges/vinyaas/mcp_bridge_vinyaas.py`, then jest zgodny z konwencją projektu
4. Given API Vinyaas, when endpointy nie są jeszcze w pełni znane, then bridge startuje z podstawowym GET i jest rozbudowywany po przechwyceniu calli z UI



### Requirement 20: Chute Visualizer — pełnoekranowy widok mapy chutów

**User Story:** Jako operator sortacji chcę widzieć graficzną mapę wszystkich chutów sortera z danymi w czasie rzeczywistym, aby mieć pełny obraz stanu sortacji w jednym widoku.

**Acceptance Criteria:**
1. Given strona `https://sort-eu.aka.amazon.com/foresight/` (exact match), when userscript się ładuje, then wyświetla pełnoekranowy canvas z layoutem chutów z `shipmap_KTW3.json`
2. Given canvas, when użytkownik scrolluje/pinchuje, then obsługuje zoom in/out i pan (drag) — analogicznie do Ship Map Builder
3. Given layout, when chute ma pozycję (x, y, w, h) w shipmap JSON, then jest rysowany na canvas w odpowiednim miejscu
4. Given chute na canvas, when użytkownik najedzie myszką, then wyświetla tooltip z detalami: nazwa (F-A-050b), adres sortowy (s1003), stacking filter, WIP, typ kontenera, status

### Requirement 21: Chute Visualizer — dane z wielu źródeł

**User Story:** Jako operator chcę aby wizualizacja łączyła dane z Foresight, STEM i Vinyaas, aby widzieć pełny kontekst per chute.

**Acceptance Criteria:**
1. Given chute na mapie, when dane z Foresight dostępne, then wyświetla WIP count i koloruje chute wg poziomu WIP (zielony=niski, żółty=średni, czerwony=wysoki)
2. Given chute na mapie, when dane ze STEM dostępne, then wyświetla przypisany stacking filter (kierunek sortowania)
3. Given chute na mapie, when dane z Vinyaas dostępne, then wyświetla typ kontenera (gaylord, pallet, cart) i adres sortowy
4. Given brak danych z jednego źródła, when inne źródła dostępne, then chute wyświetla dostępne dane z oznaczeniem brakujących (np. szary kolor = brak danych Foresight)

### Requirement 22: Chute Visualizer — rozróżnienie typów chutów

**User Story:** Jako operator chcę wizualnie rozróżniać typy chutów (BG/bag, box, SIOC itp.), aby szybko identyfikować strefy sortera.

**Acceptance Criteria:**
1. Given chute typu BG (bag), when wyświetlany na mapie, then ma odrębny kształt lub obramowanie odróżniające go od box chutów
2. Given legenda, when widoczna na mapie, then wyjaśnia kolorowanie (WIP level) i oznaczenia typów (BG vs box vs inne)

### Requirement 23: Chute Visualizer — rozszerzalność

**User Story:** Jako developer chcę aby architektura wizualizacji pozwalała łatwo dodawać nowe źródła danych i warstwy informacji.

**Acceptance Criteria:**
1. Given architektura, when nowe źródło danych (np. Vista, Rainbow), then można je dodać jako nowy data provider bez modyfikacji renderera
2. Given data model per chute, when rozszerzany o nowe pola, then tooltip i kolorowanie automatycznie uwzględniają nowe dane


### Requirement 24: Advisor Mode — propozycje przepinań z uzasadnieniem

**User Story:** Jako operator sortacji chcę otrzymywać propozycje przepinań z pełnym uzasadnieniem, aby podejmować świadome decyzje bez konieczności samodzielnej analizy danych.

**Acceptance Criteria:**
1. Given cykl ewaluacji reguł, when system wykryje potrzebę przepinania, then generuje Proposal zawierający: kierunek do przepięcia, chute źródłowy, chute docelowy, priorytet (HIGH/MEDIUM/LOW), reasoning z danymi liczbowymi
2. Given Proposal, when wyświetlany w panelu UI, then zawiera: opis akcji, uzasadnienie (dlaczego ten chute, dlaczego teraz), dane wspierające (WIP, odległość od gate'a, wolumen historyczny), szacowany wpływ na sortację
3. Given lista Proposals, when operator przegląda, then propozycje posortowane wg priorytetu z kolorowym oznaczeniem (czerwony=HIGH, żółty=MEDIUM, zielony=LOW)
4. Given Proposal, when operator klika "Approve", then system wykonuje przepinanie w STEM i loguje decyzję operatora w Audit Log
5. Given Proposal, when operator klika "Reject", then system loguje odrzucenie z opcjonalnym komentarzem operatora i nie proponuje tej samej zmiany przez konfigurowalny cooldown (domyślnie 30 min)
6. Given przycisk "Approve All", when operator klika, then system wykonuje wszystkie propozycje sekwencyjnie z 2s delay i loguje wyniki
7. Given Proposal, when nie zatwierdzony ani odrzucony przez 15 minut, then system oznacza go jako EXPIRED i generuje nową ewaluację w następnym cyklu


### Requirement 25: Gate-to-Chute Distance Data — dane o odległościach

**User Story:** Jako operator chcę aby system uwzględniał fizyczną odległość między gate'ami a chutami, aby propozycje przepinań minimalizowały dystans transportu paczek.

**Acceptance Criteria:**
1. Given plik z dystansami (CSV/JSON), when załadowany do systemu, then system parsuje mapę: (gate_id, chute_id) → distance
2. Given plik dystansów, when format niepoprawny lub brakuje wymaganych kolumn, then system wyświetla czytelny komunikat błędu z opisem oczekiwanego formatu
3. Given propozycja otwarcia dodatkowego flata/chute'a, when system generuje Proposal, then uwzględnia odległość od gate'a obsługującego dany kierunek i preferuje chuty bliższe gate'owi
4. Given Proposal, when wyświetlany, then zawiera informację o odległości: "Chute [X] jest [Y]m od Gate [Z] (obsługuje kierunek [W])"
5. Given brak danych o dystansach, when plik nie załadowany, then system działa bez uwzględniania odległości i wyświetla ostrzeżenie w UI: "Distance data not loaded — proposals without proximity optimization"
6. Given plik dystansów, when załadowany, then przechowywany w GM_setValue z możliwością aktualizacji (upload nowego pliku)


### Requirement 26: SSP Bridge — mapowanie gate→kierunek

**User Story:** Jako operator chcę aby system wiedział który gate obsługuje który kierunek sortowania, aby propozycje przepinań uwzględniały bliskość chute'a do właściwego gate'a.

**Acceptance Criteria:**
1. Given site code KTW3, when bridge pobiera dane z SSP, then zwraca mapę: gate_id → lista obsługiwanych kierunków (stacking filters)
2. Given auth, when bridge łączy się z SSP, then uwierzytelnia się przez SSO cookies z przeglądarki (browser-cookie3) lub Kerberos/SSPI
3. Given odpowiedź SSP, when dane zawierają przypisania gate→kierunek, then bridge normalizuje je do struktury: gate_id, gate_name, directions[], status
4. Given bridge, when uruchomiony, then działa jako MCP server (stdio transport) z narzędziami: `ssp_gate_directions`, `ssp_gate_summary`
5. Given bridge, when plik umieszczony w `mcp-bridges/ssp/mcp_bridge_ssp.py`, then jest zgodny z konwencją projektu
6. Given API SSP, when endpointy nie są jeszcze w pełni znane, then bridge startuje jako stub z TODO do uzupełnienia po przechwyceniu calli z UI
7. Given timeout lub błąd sieci, when bridge nie może połączyć się z SSP, then zwraca czytelny komunikat błędu (TIMEOUT, NETWORK, AUTH_EXPIRED)


### Requirement 27: Direction Clustering — grupowanie kierunków fizycznie blisko siebie

**User Story:** Jako operator chcę aby system pilnował, żeby subsort danego kierunku nie był rozrzucony po całym magazynie, lecz skupiony na chutach blisko siebie.

**Acceptance Criteria:**
1. Given kierunek przypisany do wielu chutów, when system analizuje rozmieszczenie, then oblicza "cluster spread" — maksymalną odległość między chutami obsługującymi ten sam kierunek
2. Given cluster spread przekraczający konfigurowalny próg (domyślnie: 50m lub 10 pozycji na sorterze), when system generuje Proposal, then oznacza go flagą "CLUSTER_WARNING" z opisem: "Kierunek [X] rozrzucony na [N] chutach, max odległość [Y]m — rozważ konsolidację"
3. Given propozycja przepinania, when system wybiera chute docelowy, then preferuje chute fizycznie bliski innym chutom już obsługującym ten sam kierunek
4. Given Chute Visualizer, when wyświetla mapę, then chuty obsługujące ten sam kierunek mogą być podświetlone tym samym kolorem (warstwa "cluster view")
5. Given konfiguracja, when operator ustawia próg cluster spread, then akceptuje wartości w metrach lub pozycjach sortera, persystowane w GM_setValue


### Requirement 28: Container Type Enforcement — wymuszanie typu kontenera dla zamówień komercyjnych

**User Story:** Jako operator chcę aby system pilnował, że zamówienia komercyjne (DHL, AtPost, InPost itp.) trafiają TYLKO na chuty z paletami/gaylord, a NIE na carty ani ampale.

**Acceptance Criteria:**
1. Given zamówienie komercyjne (stacking filter zawierający identyfikator komercyjny: DHL, AtPost, InPost, DPD, UPS lub inny zdefiniowany w konfiguracji), when system generuje Proposal, then proponuje TYLKO chuty z typem kontenera pallet lub gaylord
2. Given chute z typem kontenera cart lub ampale, when system rozważa go jako cel dla kierunku komercyjnego, then wyklucza go z propozycji i loguje powód: "Chute [X] excluded — container type [cart/ampale] not allowed for commercial direction [Y]"
3. Given nowy typ kontenera ampale, when dodany do systemu, then traktowany identycznie jak cart — NIE może być używany dla zamówień komercyjnych
4. Given lista identyfikatorów komercyjnych, when konfigurowana przez operatora, then przechowywana w GM_setValue z możliwością dodawania/usuwania identyfikatorów
5. Given Proposal naruszający regułę kontenera, when system wykryje naruszenie w istniejących przypisaniach STEM, then generuje ostrzeżenie: "ALERT: Kierunek komercyjny [X] przypisany do chute [Y] z kontenerem [cart/ampale] — wymaga przepinania"
6. Given Chute Visualizer, when wyświetla chute z naruszeniem reguły kontenera, then oznacza go wizualnie (np. czerwona ramka z ikoną ⚠️)


### Requirement 29: Low Volume Sort → Manual Priority — priorytet manualnych chutów dla niskich wolumenów

**User Story:** Jako operator chcę aby kierunki z niskim wolumenem paczek/zamówień były priorytetowo przypisywane do manualnych chutów (boxy), aby zoptymalizować wykorzystanie zasobów sortera.

**Acceptance Criteria:**
1. Given kierunek z wolumenem poniżej konfigurowalnego progu (domyślnie: 50 paczek/shift), when system generuje Proposal, then preferuje chuty typu manual/box nad chutami typu flat/BG
2. Given próg niskiego wolumenu, when konfigurowany przez operatora, then akceptuje wartości 10-500 paczek/shift z domyślnym 50
3. Given kierunek z niskim wolumenem przypisany do chute'a typu flat/BG, when system wykryje to w analizie, then generuje Proposal z sugestią przeniesienia na manual/box: "Kierunek [X] ma [Y] paczek/shift — rozważ przeniesienie na manual [Z] (bliżej gate [W])"
4. Given dane o wolumenie, when pobierane, then system korzysta z danych bieżących (Foresight WIP) oraz historycznych (QuickSight) do oceny czy kierunek jest nisko-wolumenowy
5. Given brak danych historycznych (QuickSight niedostępny), when system ocenia wolumen, then bazuje wyłącznie na bieżących danych Foresight z oznaczeniem: "Based on current data only — historical data unavailable"


### Requirement 30: QuickSight Bridge — dane historyczne o wolumenach

**User Story:** Jako operator chcę mieć dostęp do danych historycznych o wolumenach paczek/zamówień per kierunek, aby lepiej planować przypisania chutów i przewidywać obciążenie.

**Acceptance Criteria:**
1. Given site code KTW3, when bridge pobiera dane z QuickSight, then zwraca wolumeny historyczne per kierunek (stacking filter): daily/weekly aggregaty za ostatnie 4 tygodnie
2. Given auth, when bridge łączy się z QuickSight, then uwierzytelnia się przez SSO cookies z przeglądarki (browser-cookie3) lub dedykowany API token
3. Given odpowiedź QuickSight, when dane zawierają wolumeny, then bridge normalizuje je do struktury: stacking_filter, date, package_count, order_count, avg_daily, trend (growing/stable/declining)
4. Given bridge, when uruchomiony, then działa jako MCP server (stdio transport) z narzędziami: `quicksight_volume_history`, `quicksight_direction_summary`, `quicksight_trend_analysis`
5. Given bridge, when plik umieszczony w `mcp-bridges/quicksight/mcp_bridge_quicksight.py`, then jest zgodny z konwencją projektu
6. Given API QuickSight, when endpointy nie są jeszcze w pełni znane, then bridge startuje jako stub z TODO do uzupełnienia po przechwyceniu calli z UI
7. Given timeout lub błąd sieci, when bridge nie może połączyć się z QuickSight, then zwraca czytelny komunikat błędu (TIMEOUT, NETWORK, AUTH_EXPIRED)


### Requirement 31: Vista/Tantei Bridge — sprawdzanie czy chute jest pusty

**User Story:** Jako operator chcę aby system sprawdzał czy chute, który chcemy przepiąć, jest faktycznie pusty, aby uniknąć przepinania chute'a z paczkami w środku.

**Acceptance Criteria:**
1. Given chute_id, when bridge odpytuje Vista/Tantei, then zwraca stan chute'a: is_empty (boolean), package_count, last_package_time, status (ACTIVE/IDLE/CLOSED)
2. Given auth, when bridge łączy się z Vista/Tantei, then uwierzytelnia się przez SSO cookies z przeglądarki (browser-cookie3) lub Kerberos/SSPI
3. Given Proposal przepinania, when system sprawdza chute źródłowy, then odpytuje Vista/Tantei o stan chute'a PRZED wyświetleniem propozycji operatorowi
4. Given chute NIE jest pusty (package_count > 0), when system generuje Proposal, then dodaje ostrzeżenie: "⚠️ Chute [X] contains [Y] packages — suggest closing chute first before reassignment" i obniża priorytet propozycji
5. Given chute jest pusty, when system generuje Proposal, then oznacza go jako "READY" — gotowy do natychmiastowego przepinania
6. Given bridge, when uruchomiony, then działa jako MCP server (stdio transport) z narzędziami: `vista_chute_status`, `vista_chute_summary`, `vista_bulk_status`
7. Given bridge, when plik umieszczony w `mcp-bridges/vista/mcp_bridge_vista.py`, then jest zgodny z konwencją projektu
8. Given API Vista/Tantei, when endpointy nie są jeszcze w pełni znane, then bridge startuje jako stub z TODO do uzupełnienia po przechwyceniu calli z UI
9. Given timeout lub błąd sieci, when bridge nie może połączyć się z Vista/Tantei, then zwraca czytelny komunikat błędu i system traktuje stan chute'a jako "UNKNOWN" — wyświetla ostrzeżenie ale nie blokuje propozycji
