# Dokument Wymagań — Mapa Myśli

## Wprowadzenie

Mapa Myśli to wizualna, interaktywna aplikacja do tworzenia i zarządzania mapami myśli, głęboko zintegrowana z ekosystemem Kiro IDE. Każdy projekt w workspace posiada własną mapę myśli, którą użytkownik może budować ręcznie lub z pomocą AI. Mapa pełni rolę żywego dokumentu projektu — jest dwukierunkowo zsynchronizowana ze strukturą kodu i plikami projektu. Zmiany w projekcie automatycznie aktualizują mapę, a zmiany na mapie mogą generować odpowiednie elementy w projekcie. Aplikacja łączy klasyczne mind-mapping z inteligentnym kontekstem kodu, analizą zależności, generowaniem treści i ciągłą synchronizacją — tworząc narzędzie, jakiego jeszcze nie było.

## Słownik

- **Mapa_Myśli**: Wizualna struktura drzewiasta reprezentująca pomysły, zadania i zależności projektu
- **Węzeł**: Pojedynczy element (bloczek) na mapie myśli, zawierający tytuł, opis, kategorię i metadane
- **Gałąź**: Połączenie między węzłem nadrzędnym a podrzędnym, z opcjonalnym kolorem i etykietą
- **Kanwa**: Interaktywna przestrzeń robocza, na której wyświetlana jest mapa myśli (pan, zoom, drag)
- **Auto_Layout**: Algorytm automatycznego rozmieszczania węzłów na kanwie
- **Kategoria**: Etykieta klasyfikująca węzeł (np. "feature", "bug", "idea", "research")
- **Kiro_Connector**: Moduł integrujący mapę z ekosystemem Kiro (specs, steering, hooks, knowledge)
- **Snapshot**: Zapisany stan mapy myśli w danym momencie (wersjonowanie)
- **Focus_Mode**: Tryb skupienia wyświetlający tylko wybraną gałąź i jej potomków
- **AI_Expander**: Moduł AI rozwijający węzeł o sugerowane pod-węzły na podstawie kontekstu
- **Heatmapa**: Wizualizacja aktywności/ważności węzłów za pomocą gradientu kolorów
- **Link_Krzyżowy**: Połączenie między dwoma węzłami z różnych gałęzi (cross-link)
- **Prezentacja_Mode**: Tryb sekwencyjnego wyświetlania gałęzi mapy jako slajdów
- **Sync_Engine**: Moduł odpowiedzialny za dwukierunkową synchronizację między stanem projektu a mapą myśli
- **File_Watcher**: Komponent monitorujący zmiany w systemie plików projektu (dodanie, usunięcie, modyfikacja plików)
- **Project_Mirror**: Automatyczna reprezentacja struktury projektu na mapie myśli, aktualizowana w czasie rzeczywistym
- **Sync_Status**: Status synchronizacji węzła z projektem: "synced" (zsynchronizowany), "pending" (oczekuje), "conflict" (konflikt), "orphaned" (osierocony — element istnieje na mapie, ale nie w projekcie)
- **Living_Node**: Węzeł z dynamiczną wizualizacją odzwierciedlającą jego aktualny stan aktywności (pulsowanie, gaśnięcie, drżenie)
- **Activity_Pulse**: Wizualny wskaźnik aktywności węzła oparty na częstotliwości edycji i interakcji w określonym oknie czasowym
- **Talk_to_Map**: Moduł konwersacyjny AI umożliwiający zadawanie pytań w kontekście konkretnego węzła i całej mapy
- **Project_DNA**: Wizualizacja porównawcza w formie spirali DNA zestawiająca plan (mapę) z rzeczywistością (kodem projektu)
- **Emotion_Tag**: Emocjonalny znacznik przypisany do węzła (frustracja, niepewność, eureka, pilne, kluczowe) używany do analizy sentymentu mapy
- **Archaeology_Mode**: Tryb odtwarzania historii mapy jako animacji klatka po klatce, od pierwszego węzła do stanu obecnego
- **Guardian_Node**: Specjalny węzeł monitorujący zdefiniowany warunek architektoniczny lub projektowy i alarmujący przy jego naruszeniu
- **Blast_Radius**: Wizualizacja zasięgu wpływu zmiany węzła na inne węzły mapy, oparta na analizie zależności
- **Scenario_Sandbox**: Tryb eksperymentalny umożliwiający tworzenie alternatywnych kopii gałęzi mapy do porównania scenariuszy
- **Gap_Detector**: Moduł AI analizujący mapę pod kątem brakujących elementów w porównaniu z typowymi wzorcami projektów
- **Sonic_Map**: Moduł sonifikacji mapy, przypisujący dźwięki do gałęzi i węzłów na podstawie ich właściwości
- **Rhythm_Engine**: Silnik generujący dźwięki i melodie na podstawie struktury i nawigacji po mapie
- **Reparenting**: Operacja przenoszenia węzła (wraz z potomkami) z jednej gałęzi do drugiej metodą drag & drop lub z menu kontekstowego
- **Multi_Select**: Tryb zaznaczania wielu węzłów jednocześnie za pomocą Ctrl+klik, Shift+klik lub lasso selection na kanwie
- **Batch_Operations**: Operacje grupowe wykonywane na wielu zaznaczonych węzłach jednocześnie (zmiana koloru, kategorii, usunięcie, przeniesienie)
- **Lasso_Selection**: Prostokątny obszar zaznaczenia rysowany na kanwie w celu zaznaczenia wielu węzłów naraz
- **Clipboard**: Wewnętrzny schowek aplikacji przechowujący skopiowane węzły z ich strukturą i metadanymi
- **Cross_Map_Paste**: Funkcja wklejania węzłów skopiowanych z jednej mapy do innej mapy w ramach workspace
- **High_Contrast_Mode**: Tryb wyświetlania o podwyższonym kontraście kolorów, spełniający wymagania WCAG AA
- **Settings_Panel**: Panel konfiguracji użytkownika z kategoriami ustawień, dostępny z paska narzędzi
- **Virtual_Rendering**: Technika renderowania tylko widocznych węzłów na kanwie w celu optymalizacji wydajności dużych map
- **Onboarding_Tutorial**: Interaktywny przewodnik krok po kroku prowadzący nowego użytkownika przez podstawowe funkcje aplikacji
- **Demo_Map**: Przykładowa mapa myśli "Witaj w Mapie Myśli" z predefiniowaną strukturą demonstrującą możliwości aplikacji

## Wymagania

### Wymaganie 1: Zarządzanie projektami i mapami

**User Story:** Jako użytkownik, chcę wybierać projekt z workspace i mieć dla niego dedykowaną mapę myśli, abym mógł organizować pomysły per-projekt.

#### Kryteria Akceptacji

1. WHEN użytkownik otwiera aplikację Mapa_Myśli, THE Mapa_Myśli SHALL wyświetlić listę wszystkich projektów wykrytych w workspace
2. WHEN użytkownik wybiera projekt z listy, THE Mapa_Myśli SHALL załadować lub utworzyć mapę myśli przypisaną do wybranego projektu
3. THE Mapa_Myśli SHALL przechowywać dane każdej mapy w pliku JSON w katalogu `.kiro/specs/{projekt}/mindmap.json`
4. WHEN użytkownik tworzy nowy projekt, THE Mapa_Myśli SHALL automatycznie wygenerować pustą mapę z węzłem głównym o nazwie projektu
5. IF plik mapy jest uszkodzony lub nieczytelny, THEN THE Mapa_Myśli SHALL wyświetlić komunikat błędu i zaproponować odtworzenie z ostatniego Snapshot

---

### Wymaganie 2: Interaktywna kanwa z węzłami

**User Story:** Jako użytkownik, chcę interaktywnie dodawać, usuwać i edytować węzły na kanwie, abym mógł swobodnie budować strukturę mapy.

#### Kryteria Akceptacji

1. THE Kanwa SHALL obsługiwać przesuwanie (pan), powiększanie (zoom) i obrót widoku za pomocą myszy i gestów
2. WHEN użytkownik klika przycisk "Dodaj węzeł", THE Mapa_Myśli SHALL utworzyć nowy Węzeł jako dziecko aktualnie zaznaczonego węzła
3. WHEN użytkownik naciska klawisz Delete na zaznaczonym węźle, THE Mapa_Myśli SHALL usunąć Węzeł wraz z wszystkimi jego potomkami po potwierdzeniu
4. WHEN użytkownik dwukrotnie klika na Węzeł, THE Mapa_Myśli SHALL otworzyć edytor inline umożliwiający zmianę tytułu i opisu
5. THE Kanwa SHALL renderować Gałęzie jako krzywe Béziera łączące węzły nadrzędne z podrzędnymi
6. WHEN użytkownik przeciąga Węzeł na kanwie (drag & drop), THE Mapa_Myśli SHALL zaktualizować pozycję węzła w czasie rzeczywistym
7. THE Mapa_Myśli SHALL obsługiwać skróty klawiaturowe: Tab (dodaj dziecko), Enter (dodaj rodzeństwo), Delete (usuń), Ctrl+Z (cofnij), Ctrl+Y (ponów)

---

### Wymaganie 3: Automatyczne układanie mapy (Auto Layout)

**User Story:** Jako użytkownik, chcę mieć opcję automatycznego ułożenia mapy, abym nie musiał ręcznie pozycjonować każdego węzła.

#### Kryteria Akceptacji

1. WHEN użytkownik klika przycisk "Auto Layout", THE Auto_Layout SHALL rozmieścić wszystkie węzły na kanwie według wybranego algorytmu
2. THE Auto_Layout SHALL oferować minimum 4 algorytmy: drzewo (tree), promieniowy (radial), siatka (grid), organiczny (force-directed)
3. WHEN Auto_Layout jest aktywowany, THE Mapa_Myśli SHALL animować przejście węzłów z aktualnych pozycji do nowych w czasie 500ms
4. THE Auto_Layout SHALL zachować ręcznie przypięte węzły (pinned) na ich pozycjach i rozmieszczać pozostałe wokół nich
5. WHEN mapa zawiera więcej niż 100 węzłów, THE Auto_Layout SHALL wykonać obliczenia w Web Worker, aby nie blokować interfejsu

---

### Wymaganie 4: Kolory i stylizacja wizualna

**User Story:** Jako użytkownik, chcę ustawiać kolory dla węzłów i gałęzi, abym mógł wizualnie rozróżniać różne obszary mapy.

#### Kryteria Akceptacji

1. WHEN użytkownik otwiera panel właściwości węzła, THE Mapa_Myśli SHALL wyświetlić selektor koloru tła i koloru tekstu
2. THE Mapa_Myśli SHALL oferować 12 predefiniowanych palet kolorystycznych oraz opcję koloru niestandardowego (color picker)
3. WHEN użytkownik zmienia kolor węzła nadrzędnego, THE Mapa_Myśli SHALL zaproponować propagację koloru na węzły potomne
4. THE Gałąź SHALL dziedziczyć kolor od węzła nadrzędnego, chyba że użytkownik ustawi kolor gałęzi ręcznie
5. THE Mapa_Myśli SHALL obsługiwać tryb jasny i ciemny, automatycznie dostosowując kontrast węzłów
6. WHEN użytkownik przypisuje Kategorię do węzła, THE Mapa_Myśli SHALL automatycznie zastosować kolor przypisany do danej Kategorii

---

### Wymaganie 5: System kategorii i tagów

**User Story:** Jako użytkownik, chcę przypisywać kategorie i tagi do węzłów, abym mógł filtrować i organizować mapę tematycznie.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL oferować predefiniowane Kategorie: "feature", "bug", "idea", "research", "task", "question", "decision", "risk"
2. WHEN użytkownik tworzy nową Kategorię, THE Mapa_Myśli SHALL zapisać ją z nazwą, kolorem i ikoną
3. THE Mapa_Myśli SHALL umożliwiać przypisanie wielu tagów tekstowych do jednego węzła
4. WHEN użytkownik aktywuje filtr kategorii, THE Kanwa SHALL wyszarzyć węzły nienależące do wybranej Kategorii i podświetlić pasujące
5. THE Mapa_Myśli SHALL wyświetlać ikonę Kategorii na węźle obok tytułu

---

### Wymaganie 6: Integracja z ekosystemem Kiro

**User Story:** Jako użytkownik, chcę aby mapa myśli była połączona z moim ekosystemem Kiro (specs, steering, hooks, knowledge), abym miał pełny kontekst projektu w jednym miejscu.

#### Kryteria Akceptacji

1. THE Kiro_Connector SHALL skanować katalog `.kiro/` projektu i automatycznie generować węzły dla: specs, steering files, hooks, agents i skills
2. WHEN plik w katalogu `.kiro/` zostaje dodany lub usunięty, THE Kiro_Connector SHALL zaktualizować odpowiedni węzeł na mapie
3. WHEN użytkownik klika węzeł powiązany z plikiem Kiro, THE Mapa_Myśli SHALL wyświetlić podgląd zawartości pliku w panelu bocznym
4. THE Kiro_Connector SHALL tworzyć automatyczne Linki_Krzyżowe między węzłami specs a powiązanymi steering files
5. WHEN użytkownik tworzy nowy węzeł typu "spec", THE Kiro_Connector SHALL zaproponować wygenerowanie szkieletu pliku specyfikacji w `.kiro/specs/`
6. THE Mapa_Myśli SHALL wyświetlać status każdego spec (draft, in-progress, complete) jako badge na węźle
7. WHILE Kiro AI pracuje nad zadaniem w projekcie, THE Kiro_Connector SHALL sprawdzać mapę myśli w celu uzyskania kontekstu: zaplanowanych elementów, zależności i statusów
8. WHEN Kiro AI zakończy zadanie (np. wygeneruje plik, ukończy spec), THE Kiro_Connector SHALL automatycznie zaktualizować status odpowiedniego węzła na mapie

---

### Wymaganie 7: AI Expander — inteligentne rozwijanie węzłów

**User Story:** Jako użytkownik, chcę aby AI sugerowało pod-węzły i rozwijało moje pomysły, abym mógł szybciej budować kompletne mapy.

#### Kryteria Akceptacji

1. WHEN użytkownik klika "Rozwiń z AI" na wybranym węźle, THE AI_Expander SHALL wygenerować 3-7 sugerowanych pod-węzłów na podstawie tytułu i kontekstu gałęzi
2. THE AI_Expander SHALL uwzględniać kontekst całej mapy oraz pliki projektu przy generowaniu sugestii
3. WHEN sugestie AI są wyświetlone, THE Mapa_Myśli SHALL prezentować je jako węzły-duchy (ghost nodes) z opcją akceptacji lub odrzucenia każdego z osobna
4. THE AI_Expander SHALL oferować tryby rozwijania: "brainstorm" (kreatywny), "technical" (architektura), "tasks" (podział na zadania), "risks" (analiza ryzyka)
5. IF AI_Expander nie może wygenerować sugestii z powodu braku kontekstu, THEN THE Mapa_Myśli SHALL wyświetlić komunikat z prośbą o dodanie opisu do węzła

---

### Wymaganie 8: Linki krzyżowe i relacje

**User Story:** Jako użytkownik, chcę tworzyć połączenia między węzłami z różnych gałęzi, abym mógł wizualizować zależności i relacje.

#### Kryteria Akceptacji

1. WHEN użytkownik przeciąga linię z jednego węzła do drugiego w trybie "Link", THE Mapa_Myśli SHALL utworzyć Link_Krzyżowy między tymi węzłami
2. THE Link_Krzyżowy SHALL posiadać opcjonalną etykietę opisującą typ relacji (np. "zależy od", "blokuje", "powiązane")
3. THE Kanwa SHALL renderować Linki_Krzyżowe jako linie przerywane w kolorze innym niż standardowe Gałęzie
4. WHEN użytkownik najedzie kursorem na Link_Krzyżowy, THE Mapa_Myśli SHALL podświetlić oba połączone węzły
5. THE Mapa_Myśli SHALL wykrywać cykliczne zależności i oznaczać je wizualnym ostrzeżeniem (ikona ⚠️)

---

### Wymaganie 9: Wersjonowanie i snapshoty

**User Story:** Jako użytkownik, chcę zapisywać wersje mapy i wracać do poprzednich stanów, abym mógł eksperymentować bez ryzyka utraty pracy.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL automatycznie zapisywać Snapshot co 5 minut podczas aktywnej edycji
2. WHEN użytkownik klika "Zapisz snapshot", THE Mapa_Myśli SHALL utworzyć nazwany Snapshot z opcjonalnym opisem
3. THE Mapa_Myśli SHALL przechowywać maksymalnie 50 Snapshotów na mapę, usuwając najstarsze automatyczne przy przekroczeniu limitu
4. WHEN użytkownik wybiera Snapshot z listy historii, THE Mapa_Myśli SHALL wyświetlić podgląd mapy z tego momentu
5. WHEN użytkownik potwierdza przywrócenie Snapshotu, THE Mapa_Myśli SHALL zastąpić aktualną mapę wybranym Snapshotem i utworzyć Snapshot aktualnego stanu jako backup
6. THE Mapa_Myśli SHALL wyświetlać wizualny diff między aktualną mapą a wybranym Snapshotem, oznaczając dodane, usunięte i zmodyfikowane węzły

---

### Wymaganie 10: Focus Mode — tryb skupienia

**User Story:** Jako użytkownik, chcę skupić się na wybranej gałęzi mapy, abym nie był rozpraszany przez resztę struktury.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje Focus_Mode na wybranym węźle, THE Kanwa SHALL wyświetlić tylko ten węzeł i jego potomków, ukrywając resztę mapy
2. THE Focus_Mode SHALL wyświetlać ścieżkę nawigacji (breadcrumb) od korzenia do aktualnego węzła fokusowego
3. WHEN użytkownik klika element breadcrumb, THE Focus_Mode SHALL przesunąć fokus na wybrany węzeł przodka
4. WHEN użytkownik dezaktywuje Focus_Mode, THE Kanwa SHALL przywrócić pełny widok mapy z animacją przejścia
5. WHILE Focus_Mode jest aktywny, THE Mapa_Myśli SHALL umożliwiać pełną edycję widocznych węzłów (dodawanie, usuwanie, przenoszenie)

---

### Wymaganie 11: Prezentacja Mode — mapa jako slajdy

**User Story:** Jako użytkownik, chcę prezentować mapę myśli jako sekwencję slajdów, abym mógł używać jej podczas spotkań i prezentacji.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje Prezentacja_Mode, THE Mapa_Myśli SHALL przekształcić gałęzie mapy w sekwencję slajdów nawigowanych strzałkami
2. THE Prezentacja_Mode SHALL wyświetlać każdy węzeł z jego tytułem, opisem, ikoną kategorii i pod-węzłami jako punkty listy
3. THE Prezentacja_Mode SHALL obsługiwać nawigację klawiaturą: strzałka w prawo (następny), strzałka w lewo (poprzedni), Escape (wyjście)
4. WHEN użytkownik jest w Prezentacja_Mode, THE Kanwa SHALL animować przejścia między slajdami z efektem zoom-in na aktualną gałąź
5. THE Mapa_Myśli SHALL umożliwiać eksport prezentacji do formatu PDF

---

### Wymaganie 12: Heatmapa aktywności i priorytetów

**User Story:** Jako użytkownik, chcę widzieć wizualną heatmapę pokazującą ważność i aktywność węzłów, abym mógł szybko identyfikować kluczowe obszary.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje widok Heatmapa, THE Kanwa SHALL nałożyć gradient kolorów na węzły na podstawie wybranej metryki
2. THE Heatmapa SHALL oferować metryki: priorytet (ustawiony ręcznie), liczba potomków, data ostatniej edycji, liczba linków krzyżowych
3. THE Heatmapa SHALL używać gradientu od niebieskiego (niski) przez żółty (średni) do czerwonego (wysoki)
4. WHEN użytkownik najedzie kursorem na węzeł w trybie Heatmapa, THE Mapa_Myśli SHALL wyświetlić tooltip z wartością metryki

---

### Wymaganie 13: Minimap i nawigacja globalna

**User Story:** Jako użytkownik, chcę mieć minimapę i szybką nawigację, abym mógł sprawnie poruszać się po dużych mapach.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL wyświetlać minimapę w rogu kanwy pokazującą pomniejszony widok całej mapy
2. WHEN użytkownik klika na obszar minimapy, THE Kanwa SHALL przesunąć widok do klikniętego regionu
3. THE Mapa_Myśli SHALL oferować pole wyszukiwania węzłów po tytule, opisie, kategorii i tagach
4. WHEN użytkownik wybiera wynik wyszukiwania, THE Kanwa SHALL wycentrować widok na znalezionym węźle i podświetlić go pulsującą animacją
5. THE Mapa_Myśli SHALL wyświetlać panel "Outline" z hierarchiczną listą wszystkich węzłów, umożliwiającą nawigację kliknięciem

---

### Wymaganie 14: Eksport i import danych

**User Story:** Jako użytkownik, chcę eksportować i importować mapy w różnych formatach, abym mógł dzielić się nimi i integrować z innymi narzędziami.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL eksportować mapę do formatów: JSON, Markdown (hierarchia nagłówków), PNG, SVG, PDF
2. THE Mapa_Myśli SHALL importować mapy z formatów: JSON (własny format), Markdown (hierarchia nagłówków)
3. WHEN użytkownik eksportuje do Markdown, THE Mapa_Myśli SHALL generować hierarchię nagłówków (H1-H6) z tytułami węzłów i opisami jako treść
4. FOR ALL prawidłowych map w formacie JSON, eksport a następnie import SHALL odtworzyć mapę identyczną z oryginałem (właściwość round-trip)
5. IF importowany plik zawiera nieprawidłowy format, THEN THE Mapa_Myśli SHALL wyświetlić szczegółowy komunikat błędu wskazujący lokalizację problemu

---

### Wymaganie 15: Szablony map i szybki start

**User Story:** Jako użytkownik, chcę korzystać z gotowych szablonów map, abym mógł szybko rozpocząć pracę nad typowymi scenariuszami.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL oferować minimum 8 wbudowanych szablonów: "Architektura projektu", "Sprint planning", "Analiza SWOT", "User journey", "Drzewo decyzyjne", "Retrospektywa", "Brainstorm", "Roadmapa"
2. WHEN użytkownik wybiera szablon, THE Mapa_Myśli SHALL wygenerować mapę z predefiniowaną strukturą węzłów, kategoriami i kolorami
3. THE Mapa_Myśli SHALL umożliwiać zapisanie aktualnej mapy jako szablonu niestandardowego
4. WHEN użytkownik zapisuje szablon niestandardowy, THE Mapa_Myśli SHALL przechować go w katalogu `.kiro/knowledge/mindmap-templates/`

---

### Wymaganie 16: Undo/Redo i historia operacji

**User Story:** Jako użytkownik, chcę cofać i ponawiać operacje, abym mógł swobodnie eksperymentować z mapą.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL przechowywać historię ostatnich 100 operacji w bieżącej sesji
2. WHEN użytkownik wykonuje Ctrl+Z, THE Mapa_Myśli SHALL cofnąć ostatnią operację i przywrócić poprzedni stan mapy
3. WHEN użytkownik wykonuje Ctrl+Y, THE Mapa_Myśli SHALL ponowić ostatnio cofniętą operację
4. THE Mapa_Myśli SHALL grupować szybkie sekwencje edycji tekstu (w oknie 500ms) jako jedną operację w historii
5. WHEN użytkownik wykonuje nową operację po cofnięciu, THE Mapa_Myśli SHALL usunąć historię operacji "do przodu" (redo stack)

---

### Wymaganie 17: Analiza kodu i wizualizacja zależności

**User Story:** Jako użytkownik, chcę aby mapa automatycznie wizualizowała strukturę kodu projektu, abym miał przegląd architektury bez ręcznego tworzenia węzłów.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje tryb "Code Map", THE Kiro_Connector SHALL przeskanować pliki źródłowe projektu i wygenerować mapę z węzłami reprezentującymi katalogi, pliki i główne symbole (klasy, funkcje)
2. THE Kiro_Connector SHALL wykrywać zależności importów między plikami i tworzyć Linki_Krzyżowe między odpowiednimi węzłami
3. WHEN plik źródłowy zostaje zmodyfikowany, THE Kiro_Connector SHALL oznaczyć odpowiedni węzeł jako "zmodyfikowany" z datą ostatniej zmiany
4. THE Mapa_Myśli SHALL umożliwiać przełączanie między widokiem "Mind Map" (ręczna mapa) a "Code Map" (automatyczna) dla tego samego projektu
5. WHEN użytkownik klika węzeł pliku w trybie Code Map, THE Mapa_Myśli SHALL otworzyć plik w edytorze Kiro

---

### Wymaganie 18: Notatki głosowe i multimedia w węzłach

**User Story:** Jako użytkownik, chcę dodawać notatki głosowe, obrazy i linki do węzłów, abym mógł wzbogacić mapę o różne typy treści.

#### Kryteria Akceptacji

1. THE Węzeł SHALL obsługiwać załączniki typu: tekst sformatowany (Markdown), obraz (PNG/JPG, max 2MB), link URL, fragment kodu (code snippet)
2. WHEN użytkownik dodaje obraz do węzła, THE Mapa_Myśli SHALL wyświetlać miniaturę obrazu na węźle
3. WHEN użytkownik dodaje fragment kodu, THE Mapa_Myśli SHALL renderować go z podświetlaniem składni odpowiednim dla wykrytego języka
4. THE Mapa_Myśli SHALL wyświetlać ikony typów załączników na węźle (📎 plik, 🖼️ obraz, 🔗 link, 💻 kod)
5. WHEN użytkownik klika ikonę załącznika, THE Mapa_Myśli SHALL otworzyć podgląd załącznika w panelu bocznym

---

### Wymaganie 19: Tryb współpracy w czasie rzeczywistym (Live Collaboration)

**User Story:** Jako użytkownik, chcę współpracować z innymi osobami na tej samej mapie w czasie rzeczywistym, abym mógł prowadzić sesje brainstormingowe zdalnie.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL umożliwiać udostępnienie mapy przez wygenerowanie unikalnego linku sesji
2. WHEN drugi użytkownik dołącza przez link sesji, THE Mapa_Myśli SHALL wyświetlić kursor i avatar każdego uczestnika na kanwie
3. WHILE sesja współpracy jest aktywna, THE Mapa_Myśli SHALL synchronizować zmiany między uczestnikami w czasie poniżej 200ms
4. IF dwóch użytkowników edytuje ten sam węzeł jednocześnie, THEN THE Mapa_Myśli SHALL zastosować strategię "last write wins" i powiadomić drugiego użytkownika o konflikcie
5. THE Mapa_Myśli SHALL wyświetlać panel uczestników z listą aktywnych użytkowników i ich aktualną pozycją na mapie

---

### Wymaganie 20: Inteligentne sugestie kontekstowe (Smart Context)

**User Story:** Jako użytkownik, chcę otrzymywać inteligentne sugestie na podstawie kontekstu mojego projektu, abym odkrywał powiązania których sam bym nie zauważył.

#### Kryteria Akceptacji

1. WHEN użytkownik dodaje nowy węzeł, THE Mapa_Myśli SHALL analizować istniejące węzły i sugerować potencjalne Linki_Krzyżowe do powiązanych tematów
2. THE Mapa_Myśli SHALL wykrywać duplikaty i podobne węzły na mapie i oznaczać je ikoną "możliwy duplikat"
3. WHEN mapa zawiera węzły bez potomków przez ponad 7 dni, THE Mapa_Myśli SHALL oznaczyć je jako "do rozwinięcia" z subtelnym wizualnym wskaźnikiem
4. THE Mapa_Myśli SHALL generować podsumowanie mapy w formie tekstowej na żądanie użytkownika, uwzględniając strukturę, kategorie i priorytety

---

### Wymaganie 21: Tryb Kanban na mapie (Board View)

**User Story:** Jako użytkownik, chcę przełączyć widok mapy na tablicę Kanban, abym mógł zarządzać zadaniami w kontekście mapy myśli.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje "Board View", THE Mapa_Myśli SHALL przekształcić gałęzie pierwszego poziomu w kolumny Kanban, a ich potomków w karty
2. THE Mapa_Myśli SHALL umożliwiać przeciąganie kart między kolumnami, co automatycznie przenosi węzeł między gałęziami na mapie
3. THE Mapa_Myśli SHALL wyświetlać na kartach Kanban: tytuł, kategorię, priorytet i liczbę pod-węzłów
4. WHEN użytkownik przełącza z Board View na Mind Map, THE Mapa_Myśli SHALL odzwierciedlić wszystkie zmiany dokonane w widoku Kanban

---

### Wymaganie 22: Timeline — oś czasu projektu

**User Story:** Jako użytkownik, chcę widzieć mapę myśli jako oś czasu, abym mógł planować i śledzić postęp projektu chronologicznie.

#### Kryteria Akceptacji

1. WHEN użytkownik przypisuje daty (start/deadline) do węzłów, THE Mapa_Myśli SHALL umożliwiać przełączenie na widok Timeline
2. THE Timeline SHALL wyświetlać węzły z datami na poziomej osi czasu, grupowane po gałęziach (kolorami)
3. THE Timeline SHALL oznaczać węzły przeterminowane kolorem czerwonym i węzły zbliżające się do deadline kolorem pomarańczowym
4. WHEN użytkownik przeciąga węzeł na osi czasu, THE Mapa_Myśli SHALL zaktualizować daty węzła odpowiednio
5. THE Timeline SHALL wyświetlać dzisiejszą datę jako pionową linię referencyjną

---

### Wymaganie 23: Gamifikacja i postęp

**User Story:** Jako użytkownik, chcę widzieć postęp mojej pracy na mapie w formie statystyk i osiągnięć, abym był zmotywowany do rozwijania projektów.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL wyświetlać pasek postępu projektu obliczany na podstawie stosunku węzłów oznaczonych jako "done" do wszystkich węzłów
2. THE Mapa_Myśli SHALL zbierać statystyki mapy: łączna liczba węzłów, głębokość drzewa, liczba kategorii, liczba linków krzyżowych, data utworzenia
3. WHEN użytkownik oznacza węzeł jako "done", THE Mapa_Myśli SHALL wizualnie przekreślić węzeł i zmniejszyć jego opacity do 60%
4. THE Mapa_Myśli SHALL wyświetlać panel statystyk dostępny z paska narzędzi

---

### Wymaganie 24: Persystencja i serializacja danych mapy

**User Story:** Jako użytkownik, chcę aby dane mapy były niezawodnie zapisywane i odczytywane, abym nie tracił pracy.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL serializować stan mapy do formatu JSON zawierającego: węzły, gałęzie, linki krzyżowe, pozycje, kolory, kategorie i metadane
2. THE Mapa_Myśli SHALL automatycznie zapisywać mapę po każdej zmianie z debounce 1000ms
3. THE Mapa_Myśli SHALL walidować strukturę JSON przy odczycie za pomocą schematu (JSON Schema)
4. FOR ALL prawidłowych stanów mapy, serializacja a następnie deserializacja SHALL odtworzyć stan identyczny z oryginałem (właściwość round-trip)
5. IF zapis do pliku nie powiedzie się, THEN THE Mapa_Myśli SHALL przechować dane w pamięci lokalnej (localStorage) jako backup i powiadomić użytkownika
6. THE Mapa_Myśli SHALL obsługiwać migrację formatu danych przy aktualizacji schematu, zachowując kompatybilność wsteczną

---

### Wymaganie 25: Dwukierunkowa synchronizacja Projekt ↔ Mapa (Bidirectional Sync)

**User Story:** Jako użytkownik, chcę aby mapa myśli była żywym dokumentem mojego projektu — zmiany w projekcie automatycznie aktualizują mapę, a zmiany na mapie generują odpowiednie elementy w projekcie.

#### Kryteria Akceptacji

1. WHEN nowy plik lub katalog zostaje dodany do projektu, THE Sync_Engine SHALL automatycznie utworzyć odpowiedni Węzeł na mapie z kategorią odpowiadającą typowi pliku (np. "feature" dla spec, "task" dla kodu)
2. WHEN plik projektu zostaje usunięty, THE Sync_Engine SHALL oznaczyć odpowiedni Węzeł na mapie statusem "orphaned" i zaproponować użytkownikowi usunięcie lub zachowanie węzła
3. WHEN plik projektu zostaje zmodyfikowany, THE Sync_Engine SHALL zaktualizować metadane odpowiedniego węzła (data modyfikacji, status) i oznaczyć go wizualnym wskaźnikiem zmiany
4. WHEN użytkownik dodaje nowy Węzeł na mapie z kategorią "feature" lub "spec", THE Sync_Engine SHALL zaproponować wygenerowanie odpowiednich plików w projekcie (spec, kod szkieletowy, testy)
5. WHEN użytkownik potwierdza generowanie plików z mapy, THE Sync_Engine SHALL utworzyć pliki w odpowiednich katalogach projektu i powiązać je z węzłem na mapie
6. THE Sync_Engine SHALL wyświetlać Sync_Status na każdym węźle powiązanym z elementem projektu jako ikonę statusu
7. IF Sync_Engine wykryje konflikt między stanem mapy a stanem projektu (np. plik usunięty ręcznie, ale węzeł istnieje), THEN THE Sync_Engine SHALL wyświetlić panel rozwiązywania konfliktów z opcjami: "zaktualizuj mapę", "przywróć plik", "ignoruj"
8. THE Sync_Engine SHALL logować wszystkie operacje synchronizacji w historii z możliwością cofnięcia ostatniej synchronizacji

---

### Wymaganie 26: Automatyczna detekcja zmian w projekcie (File Watcher)

**User Story:** Jako użytkownik, chcę aby system automatycznie wykrywał zmiany w plikach projektu i aktualizował mapę bez mojej interwencji.

#### Kryteria Akceptacji

1. THE File_Watcher SHALL monitorować system plików projektu w czasie rzeczywistym, wykrywając: dodanie nowych plików, usunięcie plików, modyfikację zawartości plików i zmianę nazw plików
2. THE File_Watcher SHALL ignorować pliki i katalogi zdefiniowane w `.gitignore` oraz katalogi tymczasowe (`node_modules`, `__pycache__`, `.git`, `dist`, `build`)
3. WHEN File_Watcher wykryje nowy plik źródłowy (np. `.ts`, `.py`, `.kt`, `.java`), THE Sync_Engine SHALL utworzyć Węzeł w gałęzi Project_Mirror z nazwą pliku, ścieżką i wykrytym typem
4. WHEN File_Watcher wykryje nowy plik specyfikacji w `.kiro/specs/`, THE Sync_Engine SHALL utworzyć Węzeł w gałęzi "Specs" z tytułem i statusem spec
5. WHEN File_Watcher wykryje zmianę nazwy pliku, THE Sync_Engine SHALL zaktualizować tytuł i ścieżkę odpowiedniego węzła na mapie
6. THE File_Watcher SHALL grupować zmiany wykryte w oknie 2000ms jako jedną operację synchronizacji (debounce), aby uniknąć nadmiernych aktualizacji mapy
7. WHEN użytkownik dezaktywuje File_Watcher, THE Mapa_Myśli SHALL wyświetlić przycisk "Synchronizuj teraz" umożliwiający ręczne uruchomienie skanowania zmian
8. THE File_Watcher SHALL wyświetlać dyskretne powiadomienie (toast) przy każdej automatycznej aktualizacji mapy, informujące o liczbie dodanych, zmodyfikowanych i usuniętych węzłów

---

### Wymaganie 27: Mapa jako źródło prawdy dla AI (AI Project Context)

**User Story:** Jako użytkownik, chcę aby Kiro AI podczas pracy nad projektem korzystała z mapy myśli jako źródła prawdy o stanie projektu — co jest zaplanowane, co zrobione, jakie są zależności.

#### Kryteria Akceptacji

1. WHEN Kiro AI rozpoczyna pracę nad zadaniem w projekcie, THE Kiro_Connector SHALL odczytać aktualny stan mapy myśli i dostarczyć AI kontekst: listę zaplanowanych elementów, ukończonych zadań i zależności między węzłami
2. THE Kiro_Connector SHALL udostępniać mapę myśli jako ustrukturyzowany kontekst (JSON) dostępny dla AI przez API kontekstowe
3. WHEN Kiro AI generuje nowy plik lub komponent, THE Kiro_Connector SHALL automatycznie dodać odpowiedni Węzeł na mapie z kategorią, statusem "in-progress" i powiązaniem do wygenerowanego pliku
4. WHEN Kiro AI ukończy zadanie, THE Kiro_Connector SHALL zaktualizować status odpowiedniego węzła na mapie na "done" i dodać znacznik czasu ukończenia
5. THE Kiro_Connector SHALL umożliwiać AI odczytanie zależności z mapy (Linki_Krzyżowe, relacje parent-child) w celu ustalenia kolejności realizacji zadań
6. WHEN użytkownik pyta AI o stan projektu, THE Kiro_Connector SHALL wygenerować podsumowanie na podstawie mapy: procent ukończenia, otwarte zadania, zablokowane elementy, ostatnie zmiany
7. IF węzeł na mapie posiada status "blocked" lub Link_Krzyżowy typu "blokuje", THEN THE Kiro_Connector SHALL poinformować AI o blokadzie przed rozpoczęciem pracy nad zależnym zadaniem


---

### Wymaganie 28: Żywe węzły z pulsem projektu (Living Nodes)

**User Story:** Jako użytkownik, chcę aby węzły na mapie wizualnie odzwierciedlały swoją aktywność i stan, abym widział mapę jako żywy organizm projektu, a nie statyczny diagram.

#### Kryteria Akceptacji

1. WHILE użytkownik aktywnie edytuje Węzeł lub powiązany plik, THE Living_Node SHALL pulsować animacją rozszerzania i kurczenia z częstotliwością 1 cykl na 2 sekundy
2. WHEN Węzeł nie był edytowany ani przeglądany przez 7 dni, THE Living_Node SHALL stopniowo zmniejszać opacity węzła do 40% i skalować go do 80% oryginalnego rozmiaru
3. WHEN Węzeł jest powiązany z plikiem zawierającym błędy kompilacji lub otwarte bugi, THE Living_Node SHALL wyświetlać animację drżenia (shake) z amplitudą 2px i częstotliwością 3Hz
4. WHEN użytkownik najedzie kursorem na Living_Node, THE Mapa_Myśli SHALL wyświetlić tooltip z informacją o Activity_Pulse: data ostatniej edycji, liczba edycji w ostatnim tygodniu, status błędów
5. THE Mapa_Myśli SHALL obliczać Activity_Pulse każdego węzła na podstawie: liczby edycji w ostatnich 7 dniach, daty ostatniej interakcji i statusu powiązanych plików
6. WHEN użytkownik klika przycisk "Pokaż aktywność", THE Kanwa SHALL przejść w tryb wizualizacji aktywności, gdzie wszystkie węzły jednocześnie wyświetlają swój stan Living_Node
7. THE Mapa_Myśli SHALL umożliwiać wyłączenie animacji Living_Node w ustawieniach dostępności (accessibility)

---

### Wymaganie 29: Rozmowa z mapą (Talk to Map)

**User Story:** Jako użytkownik, chcę kliknąć na dowolny węzeł i zadać AI pytanie w jego kontekście, abym mógł uzyskać analizę ryzyk, blokad i priorytetów bez opuszczania mapy.

#### Kryteria Akceptacji

1. WHEN użytkownik klika prawym przyciskiem na Węzeł i wybiera "Porozmawiaj", THE Talk_to_Map SHALL otworzyć panel konwersacji z kontekstem wybranego węzła
2. THE Talk_to_Map SHALL dostarczyć AI pełny kontekst: tytuł i opis wybranego węzła, jego przodków, potomków, Linki_Krzyżowe, kategorię, tagi oraz powiązane pliki projektu
3. WHEN użytkownik zadaje pytanie w panelu konwersacji, THE Talk_to_Map SHALL przekazać pytanie do AI wraz z kontekstem węzła i całej mapy
4. THE Talk_to_Map SHALL obsługiwać predefiniowane pytania szybkiego dostępu: "Co blokuje ten element?", "Jakie są ryzyka?", "Ile czasu to zajmie?", "Co powinienem zrobić najpierw?"
5. WHEN AI sugeruje akcję w odpowiedzi (np. "dodaj węzeł", "utwórz link"), THE Talk_to_Map SHALL wyświetlić przycisk umożliwiający wykonanie sugerowanej akcji bezpośrednio na mapie
6. THE Talk_to_Map SHALL przechowywać historię konwersacji per węzeł, dostępną przy ponownym otwarciu panelu
7. IF wybrany węzeł nie posiada opisu ani potomków, THEN THE Talk_to_Map SHALL poinformować użytkownika o ograniczonym kontekście i zasugerować uzupełnienie danych węzła

---

### Wymaganie 30: Mapa DNA projektu (Project DNA)

**User Story:** Jako użytkownik, chcę widzieć wizualizację porównującą plan projektu (mapę) z rzeczywistością (kodem), abym natychmiast identyfikował rozbieżności między zamierzeniami a realizacją.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje widok "Project DNA", THE Project_DNA SHALL wygenerować wizualizację spirali DNA z dwoma łańcuchami: "Plan" (węzły mapy) i "Rzeczywistość" (elementy wykryte w kodzie projektu)
2. THE Project_DNA SHALL łączyć odpowiadające sobie elementy obu łańcuchów mostkami (crossbars) tam, gdzie węzeł mapy ma powiązany plik lub komponent w projekcie
3. WHEN element istnieje na mapie, ale nie ma odpowiednika w kodzie projektu, THE Project_DNA SHALL oznaczyć brakujący mostek kolorem czerwonym z etykietą "Niezaimplementowane"
4. WHEN element istnieje w kodzie projektu, ale nie ma odpowiednika na mapie, THE Project_DNA SHALL oznaczyć go kolorem pomarańczowym z etykietą "Nieplanowane"
5. WHEN oba łańcuchy są połączone mostkiem, THE Project_DNA SHALL oznaczyć mostek kolorem zielonym z etykietą "Zsynchronizowane"
6. THE Project_DNA SHALL wyświetlać wskaźnik procentowy zgodności planu z rzeczywistością (stosunek zielonych mostków do wszystkich elementów)
7. WHEN użytkownik klika na element spirali DNA, THE Mapa_Myśli SHALL wycentrować widok na odpowiednim węźle mapy lub otworzyć powiązany plik projektu

---

### Wymaganie 31: Emocjonalne tagi (Emotion Tags)

**User Story:** Jako użytkownik, chcę oznaczać węzły emocjami i otrzymywać analizę rozkładu emocji na mapie, abym mógł identyfikować problematyczne obszary projektu i podejmować lepsze decyzje.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL oferować predefiniowane Emotion_Tag: 😤 "frustracja", 🤔 "niepewność", 💡 "eureka", ⚡ "pilne", 🎯 "kluczowe", 😊 "satysfakcja", 🔥 "krytyczne"
2. WHEN użytkownik przypisuje Emotion_Tag do węzła, THE Mapa_Myśli SHALL wyświetlić emoji tagu na węźle obok ikony kategorii
3. THE Mapa_Myśli SHALL umożliwiać przypisanie maksymalnie 3 Emotion_Tag do jednego węzła
4. WHEN użytkownik aktywuje widok "Mapa emocji", THE Kanwa SHALL podświetlić węzły kolorami odpowiadającymi dominującemu Emotion_Tag i wyszarzyć węzły bez tagów emocjonalnych
5. WHEN gałąź mapy zawiera więcej niż 3 węzły z Emotion_Tag "frustracja" lub "niepewność", THE Mapa_Myśli SHALL wyświetlić sugestię AI: analiza przyczyn negatywnych emocji w gałęzi i propozycje uproszczenia
6. THE Mapa_Myśli SHALL generować raport rozkładu emocji na żądanie użytkownika, zawierający: liczbę tagów per typ, gałęzie z największą koncentracją negatywnych emocji i trend zmian w czasie
7. WHEN użytkownik filtruje mapę po Emotion_Tag, THE Kanwa SHALL wyświetlić tylko węzły z wybranym tagiem i ich ścieżki do korzenia

---

### Wymaganie 32: Tryb archeolog (Archaeology Mode)

**User Story:** Jako użytkownik, chcę odtworzyć historię rozwoju mapy jako animację, abym mógł zobaczyć ewolucję myślenia o projekcie i wykorzystać to do retrospektyw i onboardingu.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje Archaeology_Mode, THE Mapa_Myśli SHALL odtworzyć historię mapy jako animację, wyświetlając kolejne Snapshoty i operacje od pierwszego węzła do stanu obecnego
2. THE Archaeology_Mode SHALL wyświetlać pasek postępu z osią czasu, umożliwiający przewijanie animacji do dowolnego momentu
3. THE Archaeology_Mode SHALL obsługiwać kontrolki odtwarzania: play, pause, przewijanie do przodu i do tyłu, regulacja prędkości (0.5x, 1x, 2x, 4x)
4. WHEN animacja wyświetla dodanie nowego węzła, THE Archaeology_Mode SHALL animować pojawienie się węzła z efektem fade-in i podświetleniem
5. WHEN animacja wyświetla usunięcie węzła, THE Archaeology_Mode SHALL animować zniknięcie węzła z efektem fade-out w kolorze czerwonym
6. THE Archaeology_Mode SHALL wyświetlać panel boczny z informacją o aktualnie wyświetlanym momencie: data, autor operacji, typ operacji, opis Snapshotu
7. THE Mapa_Myśli SHALL umożliwiać eksport animacji Archaeology_Mode do formatu wideo (WebM) lub sekwencji obrazów PNG

---

### Wymaganie 33: Węzły-strażnicy (Guardian Nodes)

**User Story:** Jako użytkownik, chcę tworzyć specjalne węzły monitorujące warunki architektoniczne i projektowe, abym był automatycznie alarmowany gdy zasady projektu są naruszane.

#### Kryteria Akceptacji

1. WHEN użytkownik tworzy Guardian_Node, THE Mapa_Myśli SHALL wyświetlić formularz definiowania warunku strażnika z polem: nazwa, opis warunku, typ sprawdzenia i próg alarmowy
2. THE Guardian_Node SHALL obsługiwać typy sprawdzeń: "max rozmiar pliku" (liczba linii), "max głębokość katalogu", "wymagany plik istnieje", "wzorzec nazewnictwa plików" (regex), "max liczba zależności importów"
3. WHILE File_Watcher jest aktywny, THE Guardian_Node SHALL cyklicznie sprawdzać swój warunek co 30 sekund i aktualizować status wizualny
4. WHEN Guardian_Node wykryje naruszenie warunku, THE Guardian_Node SHALL zmienić kolor na czerwony, wyświetlić ikonę alarmu 🚨 i wyświetlić powiadomienie toast z opisem naruszenia
5. WHEN warunek Guardian_Node jest spełniony, THE Guardian_Node SHALL wyświetlać ikonę tarczy 🛡️ w kolorze zielonym
6. THE Mapa_Myśli SHALL wyświetlać panel "Strażnicy" z listą wszystkich Guardian_Node, ich statusami i historią naruszeń
7. WHEN użytkownik klika na naruszenie w panelu strażników, THE Mapa_Myśli SHALL wyświetlić szczegóły: które pliki naruszają warunek, wartość aktualną vs próg, datę wykrycia

---

### Wymaganie 34: Mapa ciepła decyzji / Blast Radius (Decision Impact Map)

**User Story:** Jako użytkownik, chcę widzieć zasięg wpływu zmiany dowolnego węzła na resztę mapy, abym mógł podejmować świadome decyzje architektoniczne.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje tryb "Blast Radius" na wybranym węźle, THE Mapa_Myśli SHALL przeanalizować zależności węzła (Linki_Krzyżowe, relacje parent-child, powiązania z plikami) i wyświetlić wizualizację zasięgu wpływu
2. THE Blast_Radius SHALL wyświetlać koncentryczne strefy wpływu: strefa bezpośrednia (kolor czerwony, bezpośrednie zależności), strefa pośrednia (kolor pomarańczowy, zależności drugiego stopnia), strefa daleka (kolor żółty, zależności trzeciego stopnia i dalsze)
3. THE Mapa_Myśli SHALL wyświetlać liczbę węzłów dotkniętych zmianą w każdej strefie wpływu
4. WHEN użytkownik najedzie kursorem na węzeł w strefie wpływu, THE Mapa_Myśli SHALL podświetlić ścieżkę zależności od węzła źródłowego do wskazanego węzła
5. THE Blast_Radius SHALL obliczać i wyświetlać wskaźnik "Impact Score" (0-100) na podstawie: liczby dotkniętych węzłów, głębokości propagacji i krytyczności dotkniętych elementów
6. WHEN Impact Score przekracza wartość 70, THE Mapa_Myśli SHALL wyświetlić ostrzeżenie: "Wysoki zasięg wpływu — rozważ podzielenie tego komponentu"
7. THE Mapa_Myśli SHALL umożliwiać porównanie Blast_Radius dwóch węzłów obok siebie w widoku split-view

---

### Wymaganie 35: Tryb What-If / Scenario Sandbox

**User Story:** Jako użytkownik, chcę tworzyć alternatywne wersje gałęzi mapy i porównywać scenariusze, abym mógł eksperymentować z architekturą bez ryzyka i podejmować lepsze decyzje.

#### Kryteria Akceptacji

1. WHEN użytkownik klika "What-If" na wybranej gałęzi, THE Scenario_Sandbox SHALL utworzyć edytowalną kopię gałęzi oznaczoną etykietą "Scenariusz 1" i wyświetlić ją obok oryginału
2. THE Scenario_Sandbox SHALL umożliwiać tworzenie maksymalnie 4 scenariuszy dla jednej gałęzi jednocześnie
3. THE Scenario_Sandbox SHALL wyświetlać scenariusze w widoku porównawczym (side-by-side) z wizualnym oznaczeniem różnic między oryginałem a każdym scenariuszem
4. WHEN użytkownik klika "Oceń scenariusze", THE Scenario_Sandbox SHALL przekazać scenariusze do AI, która oceni każdy pod kątem: złożoności implementacji (1-10), poziomu ryzyka (1-10) i szacowanego czasu realizacji
5. THE Scenario_Sandbox SHALL wyświetlać wyniki oceny AI jako tabelę porównawczą obok wizualizacji scenariuszy
6. WHEN użytkownik wybiera scenariusz i klika "Zastosuj", THE Scenario_Sandbox SHALL zastąpić oryginalną gałąź wybranym scenariuszem i utworzyć Snapshot stanu przed zmianą
7. WHEN użytkownik zamyka Scenario_Sandbox bez wyboru, THE Mapa_Myśli SHALL usunąć wszystkie tymczasowe scenariusze i przywrócić oryginalny widok mapy

---

### Wymaganie 36: Automatyczne wykrywanie luk (Gap Detector)

**User Story:** Jako użytkownik, chcę aby AI analizowała moją mapę i sugerowała brakujące elementy, abym miał kompletną architekturę projektu bez przeoczonych aspektów.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje Gap_Detector, THE Gap_Detector SHALL przeanalizować strukturę mapy i porównać ją z typowymi wzorcami projektów odpowiadającymi wykrytemu stosowi technologicznemu
2. THE Gap_Detector SHALL wykrywać brakujące elementy w kategoriach: obsługa błędów (error handling), bezpieczeństwo (security), monitoring, logowanie, testy, dokumentacja, CI/CD, rate limiting, walidacja danych
3. WHEN Gap_Detector wykryje brakujący element, THE Gap_Detector SHALL wyświetlić sugestię jako węzeł-duch (ghost node) w odpowiednim miejscu mapy z opisem dlaczego element jest potrzebny
4. THE Gap_Detector SHALL przypisać każdej sugestii priorytet: "krytyczny" (brak może powodować awarie), "ważny" (brak wpływa na jakość), "opcjonalny" (dobra praktyka)
5. WHEN użytkownik akceptuje sugestię Gap_Detector, THE Mapa_Myśli SHALL przekształcić węzeł-duch w pełnoprawny Węzeł z kategorią i opisem
6. WHEN użytkownik odrzuca sugestię, THE Gap_Detector SHALL ukryć węzeł-duch i nie proponować tego samego elementu ponownie w bieżącej sesji
7. THE Gap_Detector SHALL wyświetlać raport podsumowujący: liczba wykrytych luk per kategoria, procent pokrycia wzorca i lista zaakceptowanych sugestii

---

### Wymaganie 37: Mapa dźwiękowa (Sonic Map)

**User Story:** Jako użytkownik, chcę opcjonalnie włączyć sonifikację mapy, abym mógł nawigować po projekcie również za pomocą dźwięku i odkrywać wzorce niedostrzegalne wizualnie.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje Sonic_Map w ustawieniach, THE Rhythm_Engine SHALL przypisać każdej gałęzi głównej unikalny instrument dźwiękowy (np. piano, strings, synth pad)
2. WHEN użytkownik nawiguje po mapie (hover, klik, zoom), THE Rhythm_Engine SHALL generować dźwięki odpowiadające właściwościom aktualnego węzła: głębokość w drzewie zmienia wysokość tonu, liczba potomków zmienia głośność, kategoria zmienia barwę
3. WHEN użytkownik przechodzi między gałęziami, THE Sonic_Map SHALL płynnie przejść (crossfade) między instrumentami przypisanymi do gałęzi w czasie 500ms
4. THE Sonic_Map SHALL oferować 3 tryby sonifikacji: "ambient" (subtelne tło), "interactive" (dźwięk przy każdej interakcji), "melody" (ciągła melodia oparta na strukturze mapy)
5. THE Mapa_Myśli SHALL umożliwiać regulację głośności Sonic_Map niezależnie od dźwięków systemowych
6. WHEN Sonic_Map jest aktywna i użytkownik aktywuje Archaeology_Mode, THE Rhythm_Engine SHALL generować ścieżkę dźwiękową synchronizowaną z animacją historii mapy
7. THE Mapa_Myśli SHALL umożliwiać wyłączenie Sonic_Map jednym kliknięciem z paska narzędzi, bez wchodzenia w ustawienia


---

### Wymaganie 38: Tryb Zen — minimalistyczna praca z mapą (Zen Mode)

**User Story:** Jako użytkownik, chcę włączyć tryb Zen usuwający wszystkie rozpraszacze z interfejsu, abym mógł skupić się wyłącznie na myśleniu i budowaniu mapy w pełnej koncentracji.

#### Kryteria Akceptacji

1. WHEN użytkownik aktywuje Zen Mode (skrót Ctrl+Shift+Z), THE Mapa_Myśli SHALL ukryć wszystkie panele boczne, paski narzędzi, minimapę, powiadomienia i statystyki, pozostawiając wyłącznie kanwę z mapą
2. WHILE Zen Mode jest aktywny, THE Kanwa SHALL wyświetlać subtelne tło gradientowe i zwiększyć odstępy między węzłami o 20% dla lepszej czytelności
3. WHILE Zen Mode jest aktywny, THE Mapa_Myśli SHALL obsługiwać wyłącznie skróty klawiaturowe do edycji (Tab, Enter, Delete, Ctrl+Z, Ctrl+Y) i nawigacji (strzałki, spacja do centrowania)
4. WHEN użytkownik naciśnie Escape w Zen Mode, THE Mapa_Myśli SHALL wyświetlić dyskretny pasek z opcjami: "Wróć do normalnego widoku", "Timer skupienia", "Zapisz snapshot"
5. THE Zen Mode SHALL oferować opcjonalny timer Pomodoro (25 min pracy / 5 min przerwy) wyświetlany jako subtelny wskaźnik w rogu kanwy
6. WHEN timer Pomodoro zakończy sesję pracy, THE Mapa_Myśli SHALL automatycznie zapisać Snapshot z etykietą "Zen session" i datą
7. THE Mapa_Myśli SHALL zapamiętywać ostatnio używane ustawienia Zen Mode (timer, tło, poziom zoom) i przywracać je przy kolejnej aktywacji

---

### Wymaganie 39: Głosowanie zespołowe na węzły (Collaborative Voting)

**User Story:** Jako użytkownik prowadzący sesję współpracy, chcę umożliwić uczestnikom głosowanie na węzły mapy, abym mógł demokratycznie ustalać priorytety i podejmować decyzje zespołowe.

#### Kryteria Akceptacji

1. WHILE sesja współpracy (Live Collaboration) jest aktywna, THE Mapa_Myśli SHALL udostępniać opcję "Rozpocznij głosowanie" w panelu uczestników
2. WHEN host sesji rozpoczyna głosowanie, THE Mapa_Myśli SHALL wyświetlić każdemu uczestnikowi pulę głosów (domyślnie 5 głosów) i umożliwić przypisanie głosów do dowolnych węzłów na mapie
3. THE Mapa_Myśli SHALL wyświetlać liczbę oddanych głosów na każdym węźle jako badge z liczbą, widoczny dla wszystkich uczestników w czasie rzeczywistym
4. WHEN host sesji zamyka głosowanie, THE Mapa_Myśli SHALL wyświetlić ranking węzłów posortowany malejąco według liczby głosów i wizualnie podświetlić 3 węzły z największą liczbą głosów
5. THE Mapa_Myśli SHALL umożliwiać konfigurację głosowania: liczba głosów na uczestnika (1-10), tryb głosowania (jawne lub anonimowe), czas trwania głosowania (opcjonalny limit)
6. WHEN głosowanie ma ustawiony limit czasowy, THE Mapa_Myśli SHALL wyświetlać odliczanie widoczne dla wszystkich uczestników i automatycznie zamknąć głosowanie po upływie czasu
7. THE Mapa_Myśli SHALL zapisywać wyniki głosowania jako metadane węzłów, dostępne w panelu historii głosowań


---

### Wymaganie 40: Drag & drop węzła między gałęziami (Reparenting)

**User Story:** Jako użytkownik, chcę przenosić węzły między gałęziami mapy metodą drag & drop lub z menu kontekstowego, abym mógł reorganizować strukturę mapy bez konieczności usuwania i ponownego tworzenia węzłów.

#### Kryteria Akceptacji

1. WHEN użytkownik przeciąga Węzeł i upuszcza go na inny Węzeł, THE Mapa_Myśli SHALL przenieść przeciągany Węzeł jako dziecko węzła docelowego (Reparenting)
2. WHILE użytkownik przeciąga Węzeł nad potencjalnym węzłem docelowym, THE Kanwa SHALL podświetlić węzeł docelowy wizualnym obramowaniem (highlight) sygnalizującym możliwość upuszczenia
3. WHEN Reparenting zostaje wykonany, THE Mapa_Myśli SHALL przenieść Węzeł wraz z wszystkimi jego potomkami do nowej gałęzi, zachowując ich wzajemne relacje i metadane
4. WHEN użytkownik klika prawym przyciskiem na Węzeł i wybiera "Przenieś do...", THE Mapa_Myśli SHALL wyświetlić listę dostępnych węzłów docelowych z możliwością wyszukiwania
5. WHEN użytkownik wykonuje Ctrl+Z po operacji Reparenting, THE Mapa_Myśli SHALL cofnąć przeniesienie i przywrócić Węzeł do oryginalnej gałęzi
6. IF użytkownik próbuje przenieść Węzeł do jednego z jego własnych potomków, THEN THE Mapa_Myśli SHALL zablokować operację i wyświetlić komunikat: "Nie można przenieść węzła do jego własnego potomka"

---

### Wymaganie 41: Multi-select i operacje grupowe (Batch Operations)

**User Story:** Jako użytkownik, chcę zaznaczać wiele węzłów jednocześnie i wykonywać na nich operacje grupowe, abym mógł efektywnie zarządzać dużymi mapami bez powtarzania tych samych akcji na każdym węźle osobno.

#### Kryteria Akceptacji

1. WHEN użytkownik klika Węzeł z wciśniętym klawiszem Ctrl, THE Multi_Select SHALL dodać lub usunąć Węzeł z aktualnego zaznaczenia bez wpływu na pozostałe zaznaczone węzły
2. WHEN użytkownik klika Węzeł z wciśniętym klawiszem Shift, THE Multi_Select SHALL zaznaczyć zakres węzłów od ostatnio zaznaczonego do klikniętego (w kolejności drzewa)
3. WHEN użytkownik rysuje prostokąt zaznaczenia na kanwie (Lasso_Selection), THE Multi_Select SHALL zaznaczyć wszystkie węzły znajdujące się wewnątrz prostokąta
4. WHEN więcej niż jeden Węzeł jest zaznaczony, THE Mapa_Myśli SHALL wyświetlić pasek Batch_Operations z dostępnymi akcjami: zmiana koloru, zmiana kategorii, usunięcie, przeniesienie do innej gałęzi, grupowanie w nową gałąź
5. THE Kanwa SHALL wizualnie oznaczać zaznaczone węzły wyróżnionym obramowaniem i podświetleniem tła
6. WHEN użytkownik naciska Ctrl+A, THE Multi_Select SHALL zaznaczyć wszystkie węzły widoczne w aktualnym widoku (w Focus_Mode — wszystkie widoczne węzły fokusowej gałęzi)
7. WHEN użytkownik wykonuje operację grupową z paska Batch_Operations, THE Mapa_Myśli SHALL zastosować wybraną akcję do wszystkich zaznaczonych węzłów jako jedną operację w historii Undo

---

### Wymaganie 42: Kopiuj/Wklej węzły (Copy/Paste Nodes)

**User Story:** Jako użytkownik, chcę kopiować, wycinać i wklejać węzły (wraz z potomkami) w ramach mapy i między mapami różnych projektów, abym mógł ponownie wykorzystywać struktury bez ręcznego odtwarzania.

#### Kryteria Akceptacji

1. WHEN użytkownik naciska Ctrl+C na zaznaczonym Węźle lub grupie węzłów, THE Mapa_Myśli SHALL skopiować zaznaczone węzły wraz z ich potomkami do wewnętrznego Clipboard
2. WHEN użytkownik naciska Ctrl+V, THE Mapa_Myśli SHALL wkleić zawartość Clipboard jako dzieci aktualnie zaznaczonego Węzła
3. WHEN użytkownik naciska Ctrl+X na zaznaczonym Węźle lub grupie węzłów, THE Mapa_Myśli SHALL skopiować zaznaczone węzły do Clipboard i usunąć je z mapy
4. WHEN węzły są wklejane, THE Mapa_Myśli SHALL przypisać każdemu wklejonemu Węzłowi nowe unikalne ID, zachowując: tytuł, opis, kategorię, tagi, kolory i załączniki
5. WHEN węzły są wklejane, THE Mapa_Myśli SHALL pominąć Linki_Krzyżowe z oryginalnych węzłów, ponieważ powiązania mogą nie mieć sensu w nowym kontekście
6. THE Mapa_Myśli SHALL obsługiwać Cross_Map_Paste — wklejanie węzłów skopiowanych z mapy jednego projektu do mapy innego projektu w ramach workspace
7. IF Clipboard jest pusty podczas próby wklejenia, THEN THE Mapa_Myśli SHALL wyświetlić dyskretne powiadomienie: "Schowek jest pusty — najpierw skopiuj węzły (Ctrl+C)"

---

### Wymaganie 43: Dostępność i nawigacja klawiaturą (Accessibility)

**User Story:** Jako użytkownik, chcę w pełni obsługiwać mapę myśli za pomocą klawiatury i czytnika ekranu, abym mógł korzystać z aplikacji niezależnie od ograniczeń wzrokowych lub motorycznych.

#### Kryteria Akceptacji

1. THE Mapa_Myśli SHALL obsługiwać pełną nawigację klawiaturą po węzłach: strzałka góra/dół przechodzi między rodzeństwem, strzałka lewo przechodzi do rodzica, strzałka prawo przechodzi do pierwszego dziecka
2. THE Mapa_Myśli SHALL przypisać każdemu Węzłowi atrybut aria-label zawierający: tytuł węzła, nazwę kategorii, status i poziom zagnieżdżenia w drzewie
3. WHILE użytkownik nawiguje po mapie za pomocą czytnika ekranu, THE Mapa_Myśli SHALL ogłaszać strukturę drzewa, poziom zagnieżdżenia aktualnego węzła i relacje z węzłami sąsiednimi (rodzic, rodzeństwo, dzieci)
4. THE Kanwa SHALL spełniać minimalne wymagania kontrastu kolorów WCAG AA: współczynnik kontrastu 4.5:1 dla tekstu i 3:1 dla elementów interfejsu
5. WHEN użytkownik aktywuje High_Contrast_Mode, THE Mapa_Myśli SHALL przełączyć paletę kolorów na wariant o podwyższonym kontraście z wyraźnymi obramowaniami węzłów i pogrubionymi etykietami
6. THE Mapa_Myśli SHALL zapewniać dostępność wszystkich interakcji bez użycia myszy — każda akcja dostępna z klawiatury lub menu kontekstowego
7. THE Mapa_Myśli SHALL wyświetlać link "Przejdź do kanwy" (skip navigation) na początku interfejsu, umożliwiający pominięcie pasków narzędzi i paneli bocznych
8. THE Kanwa SHALL wyświetlać widoczny wskaźnik fokusa (focus ring) na każdym interaktywnym elemencie podczas nawigacji klawiaturą

---

### Wymaganie 44: Ustawienia i konfiguracja użytkownika (User Settings)

**User Story:** Jako użytkownik, chcę konfigurować zachowanie i wygląd aplikacji Mapa Myśli w centralnym panelu ustawień, abym mógł dostosować narzędzie do swoich preferencji i stylu pracy.

#### Kryteria Akceptacji

1. WHEN użytkownik klika ikonę ustawień na pasku narzędzi, THE Settings_Panel SHALL otworzyć panel z kategoriami ustawień: Ogólne, Wygląd, Edycja, Synchronizacja, AI, Dostępność, Dźwięk
2. THE Settings_Panel SHALL oferować ustawienia kategorii Ogólne: język interfejsu, domyślny projekt, interwał auto-save (w milisekundach)
3. THE Settings_Panel SHALL oferować ustawienia kategorii Wygląd: tryb kolorystyczny (jasny, ciemny, automatyczny), domyślna paleta kolorów, domyślny algorytm Auto_Layout, rozmiar węzłów
4. THE Settings_Panel SHALL oferować ustawienia kategorii Edycja: domyślne kategorie dla nowych węzłów, domyślne Emotion_Tag, zachowanie klawisza Delete (z potwierdzeniem lub bez potwierdzenia)
5. THE Settings_Panel SHALL oferować ustawienia kategorii Synchronizacja: File_Watcher włączony/wyłączony, interwał debounce (w milisekundach), lista ignorowanych ścieżek
6. THE Settings_Panel SHALL oferować ustawienia kategorii AI: domyślny tryb AI_Expander, auto-sugestie włączone/wyłączone, automatyczne uruchamianie Gap_Detector
7. THE Settings_Panel SHALL oferować ustawienia kategorii Dostępność: animacje włączone/wyłączone, High_Contrast_Mode, rozmiar czcionki
8. THE Settings_Panel SHALL oferować ustawienia kategorii Dźwięk: Sonic_Map włączona/wyłączona, głośność, tryb sonifikacji (ambient, interactive, melody)
9. THE Mapa_Myśli SHALL zapisywać ustawienia użytkownika w pliku `.kiro/knowledge/mindmap-settings.json`
10. WHEN użytkownik klika przycisk "Przywróć domyślne", THE Settings_Panel SHALL zresetować wszystkie ustawienia do wartości fabrycznych po potwierdzeniu przez użytkownika

---

### Wymaganie 45: Obsługa błędów i edge cases (Error Handling & Performance)

**User Story:** Jako użytkownik, chcę aby aplikacja Mapa Myśli gracefully obsługiwała sytuacje brzegowe i błędy, abym nie tracił danych i mógł kontynuować pracę nawet w niestandardowych warunkach.

#### Kryteria Akceptacji

1. WHEN workspace nie zawiera żadnych projektów, THE Mapa_Myśli SHALL wyświetlić ekran powitalny z opcjami: "Utwórz pierwszy projekt" i "Importuj mapę"
2. WHEN mapa zawiera więcej niż 500 węzłów, THE Kanwa SHALL automatycznie przełączyć się na Virtual_Rendering (renderowanie tylko widocznych węzłów) i lazy loading gałęzi poza widokiem
3. WHEN mapa zawiera więcej niż 1000 węzłów, THE Mapa_Myśli SHALL wyświetlić ostrzeżenie o wydajności z sugestią użycia Focus_Mode do pracy z wybranymi gałęziami
4. IF ta sama mapa jest otwarta jednocześnie w dwóch oknach aplikacji, THEN THE Mapa_Myśli SHALL wykryć konflikt i zastosować mechanizm blokady (lock) z informacją: "Mapa jest edytowana w innym oknie"
5. IF połączenie sieciowe zostanie utracone podczas sesji Live Collaboration, THEN THE Mapa_Myśli SHALL buforować zmiany lokalne offline i zsynchronizować je automatycznie po przywróceniu połączenia
6. IF AI_Expander lub Talk_to_Map nie odpowiada w ciągu 15 sekund, THEN THE Mapa_Myśli SHALL wyświetlić komunikat o przekroczeniu czasu oczekiwania z przyciskiem "Ponów próbę"
7. IF Snapshot jest uszkodzony i nie może zostać załadowany, THEN THE Mapa_Myśli SHALL pominąć uszkodzony Snapshot, załadować następny prawidłowy i powiadomić użytkownika o pominiętym elemencie
8. IF zapis mapy nie powiedzie się z powodu braku miejsca na dysku, THEN THE Mapa_Myśli SHALL wyświetlić ostrzeżenie przed utratą danych i zaproponować kompresję starych Snapshotów w celu zwolnienia miejsca

---

### Wymaganie 46: Onboarding i interaktywny tutorial (First Run Experience)

**User Story:** Jako nowy użytkownik, chcę zostać przeprowadzony przez podstawowe funkcje aplikacji za pomocą interaktywnego tutoriala, abym szybko nauczył się korzystać z Mapy Myśli bez czytania dokumentacji.

#### Kryteria Akceptacji

1. WHEN użytkownik uruchamia aplikację Mapa_Myśli po raz pierwszy, THE Onboarding_Tutorial SHALL wyświetlić interaktywny przewodnik krok po kroku prowadzący przez podstawowe funkcje
2. THE Onboarding_Tutorial SHALL prowadzić użytkownika przez kolejne kroki: tworzenie węzła, edycja tytułu i opisu, drag & drop, uruchomienie Auto_Layout, przypisanie kategorii, zmiana koloru węzła
3. WHILE Onboarding_Tutorial jest aktywny, THE Mapa_Myśli SHALL podświetlać odpowiedni element interfejsu na każdym kroku i oczekiwać na wykonanie akcji przez użytkownika przed przejściem do następnego kroku
4. THE Onboarding_Tutorial SHALL wyświetlać przycisk "Pomiń tutorial" widoczny na każdym kroku, umożliwiający natychmiastowe zakończenie przewodnika
5. WHEN użytkownik wybiera "Tutorial" z menu Pomoc, THE Mapa_Myśli SHALL ponownie uruchomić Onboarding_Tutorial niezależnie od tego, czy został wcześniej ukończony
6. WHEN użytkownik po raz pierwszy korzysta z zaawansowanej funkcji (Focus_Mode, Blast_Radius, Guardian_Node), THE Mapa_Myśli SHALL wyświetlić kontekstowy tooltip z krótkim wyjaśnieniem funkcji i linkiem do pełnej dokumentacji
7. THE Mapa_Myśli SHALL oferować Demo_Map "Witaj w Mapie Myśli" z predefiniowaną strukturą demonstrującą możliwości aplikacji, dostępną z ekranu powitalnego
8. WHEN aplikacja zostaje zaktualizowana do nowej wersji, THE Mapa_Myśli SHALL wyświetlić panel "Co nowego" z listą nowych funkcji i zmian, zamykalny jednym kliknięciem
