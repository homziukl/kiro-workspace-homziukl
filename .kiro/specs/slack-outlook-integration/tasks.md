# Plan Implementacji: Integracja Slack i Outlook

## Przegląd

Implementacja dwóch bridge'ów MCP (Slack i Outlook) w Pythonie, zgodnych z wzorcem istniejących bridge'ów (Rodeo, Rainbow). Kolejność: Outlook Bridge (prostszy, 2 narzędzia + TokenManager) → Slack Bridge (4 narzędzia) → testy → konfiguracja MCP.

## Zadania

- [x] 1. Implementacja Outlook Bridge
  - [x] 1.1 Utworzenie pliku `mcp-bridges/outlook/mcp_bridge_outlook.py` z podstawową strukturą
    - Utworzenie katalogu `mcp-bridges/outlook/`
    - Importy: `asyncio`, `json`, `os`, `sys`, `time`, `re`, `base64`, `mimetypes`, `httpx`, `mcp`
    - Stałe: `OUTLOOK_TIMEOUT`, `EMAIL_REGEX`, `MIME_TYPES`
    - Instancja serwera: `app = Server("outlook-bridge")`
    - Funkcja logowania: `_log()` z prefixem `[outlook-bridge]`
    - Entry point `main()` z walidacją env vars (`OUTLOOK_CLIENT_ID`, `OUTLOOK_CLIENT_SECRET`, `OUTLOOK_TENANT_ID`, `OUTLOOK_SENDER_EMAIL`) i exit(1) jeśli brakuje
    - _Wymagania: 5.1, 5.3, 11.2, 11.3, 11.5, 11.8, 11.10_

  - [x] 1.2 Implementacja klasy `TokenManager` z OAuth 2.0 client credentials flow
    - Metoda `get_token()` — zwraca cached token lub odświeża jeśli < 5 min do wygaśnięcia
    - Metoda `_refresh()` — POST do `https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token`
    - Logowanie prefixu client_id (pierwsze 8 znaków) do stderr
    - _Wymagania: 5.2, 5.4, 5.5, 5.6_

  - [x] 1.3 Implementacja `_request_with_retry` dla transient errors (5xx)
    - Retry max 2 razy z backoff [1s, 3s]
    - Obsługa timeout z konfigurowalnym `OUTLOOK_TIMEOUT` (domyślnie 30s)
    - _Wymagania: 10.5, 10.6_

  - [x] 1.4 Implementacja narzędzia `outlook_send_email`
    - Rejestracja w `@app.list_tools()` z inputSchema
    - Walidacja formatu email (regex) przed wysyłką — lista błędnych adresów w odpowiedzi
    - POST do `https://graph.microsoft.com/v1.0/users/{sender}/sendMail`
    - Obsługa HTML body (`contentType: "HTML"`)
    - Obsługa CC i BCC
    - Zwrot message ID jako potwierdzenie
    - _Wymagania: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6_

  - [x] 1.5 Implementacja narzędzia `outlook_send_email_with_attachments`
    - Rejestracja w `@app.list_tools()` z inputSchema
    - Walidacja dostępności każdego załącznika (plik/URL) przed wysyłką
    - Walidacja łącznego rozmiaru ≤ 25 MB
    - Kodowanie base64, detekcja MIME type z rozszerzenia
    - Pobieranie plików z URL przez httpx
    - _Wymagania: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6_

  - [x] 1.6 Implementacja `call_tool` dispatcher z error handling
    - Dispatch do `outlook_send_email` / `outlook_send_email_with_attachments`
    - Error handling: `PermissionError`, `httpx.ConnectError`, `httpx.HTTPStatusError`, `httpx.TimeoutException`, `ValueError`, `FileNotFoundError`, `Exception`
    - Logowanie requestów i response status codes do stderr
    - _Wymagania: 10.2, 10.3, 10.6_

- [x] 2. Checkpoint — Outlook Bridge
  - Upewnij się, że plik `mcp_bridge_outlook.py` jest kompletny i nie ma błędów składniowych. Zapytaj użytkownika, jeśli pojawią się wątpliwości.

- [x] 3. Implementacja Slack Bridge — narzędzia podstawowe
  - [x] 3.1 Utworzenie pliku `mcp-bridges/slack/mcp_bridge_slack.py` z podstawową strukturą
    - Utworzenie katalogu `mcp-bridges/slack/`
    - Importy: `asyncio`, `json`, `os`, `sys`, `httpx`, `mcp`
    - Stałe: `SLACK_TIMEOUT`
    - Instancja serwera: `app = Server("slack-bridge")`
    - Funkcja logowania: `_log()` z prefixem `[slack-bridge]`
    - Entry point `main()` z walidacją `SLACK_BOT_TOKEN`, weryfikacją tokena przez `auth.test`, logowaniem prefixu tokena (10 znaków)
    - `_request_with_retry` z retry dla 5xx + obsługa Slack rate limit 429 (`Retry-After`)
    - _Wymagania: 1.1, 1.2, 1.3, 1.4, 1.5, 10.1, 10.4, 10.6, 11.1, 11.3, 11.4, 11.7, 11.9, 11.10_

  - [x] 3.2 Implementacja narzędzia `slack_send_message`
    - Rejestracja w `@app.list_tools()` z inputSchema (channel_id, text, thread_ts)
    - Detekcja Block Kit JSON (jeśli `text` jest valid JSON z kluczem `blocks`)
    - POST do `https://slack.com/api/chat.postMessage`
    - Zwrot ts i channel jako potwierdzenie
    - _Wymagania: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [x] 3.3 Implementacja narzędzia `slack_upload_file`
    - Rejestracja w `@app.list_tools()` z inputSchema (channel_id, file_source, filename, initial_comment)
    - Obsługa ścieżek lokalnych (odczyt z dysku) i URL (pobranie przez httpx)
    - Walidacja rozmiaru pliku ≤ 50 MB
    - POST do `https://slack.com/api/files.uploadV2`
    - Zwrot file_id i permalink
    - _Wymagania: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

  - [x] 3.4 Implementacja narzędzia `slack_list_channels`
    - Rejestracja w `@app.list_tools()` z inputSchema (filter, limit)
    - GET `https://slack.com/api/conversations.list` z cursor pagination
    - Filtrowanie po nazwie (case-insensitive substring)
    - Limit clamped do max 500
    - Zwrot: id, name, topic, num_members, is_private
    - _Wymagania: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6_

  - [x] 3.5 Implementacja `call_tool` dispatcher z error handling
    - Dispatch do wszystkich 4 narzędzi (send_message, upload_file, list_channels, distribute_report — placeholder)
    - Error handling analogiczny do Outlook Bridge
    - Logowanie requestów i response status codes do stderr
    - _Wymagania: 10.1, 10.3_

- [x] 4. Checkpoint — Slack Bridge (narzędzia podstawowe)
  - Upewnij się, że `slack_send_message`, `slack_upload_file`, `slack_list_channels` są kompletne i nie ma błędów składniowych. Zapytaj użytkownika, jeśli pojawią się wątpliwości.

- [x] 5. Implementacja `distribute_report` (orkiestracja cross-bridge)
  - [x] 5.1 Implementacja narzędzia `distribute_report` w Slack Bridge
    - Rejestracja w `@app.list_tools()` z inputSchema (report_source, slack_channels, email_recipients, subject, message_body, schedule_cron, schedule_name)
    - Walidacja: co najmniej jeden target (slack_channels lub email_recipients)
    - Walidacja: report_source dostępny (plik istnieje / URL zwraca 200) PRZED jakąkolwiek dostawą
    - Struktury danych: `DeliveryResult`, `DistributionSummary`
    - _Wymagania: 8.1, 8.2, 8.5_

  - [x] 5.2 Implementacja dostawy Slack w `distribute_report`
    - Upload raportu do każdego kanału z message_body jako initial_comment
    - Reużycie wewnętrznej logiki `slack_upload_file`
    - Zbieranie wyników per kanał (success/failure)
    - _Wymagania: 8.3, 8.6, 8.7_

  - [x] 5.3 Implementacja dostawy Outlook w `distribute_report`
    - Bezpośrednie wywołanie HTTP do Graph API (nie przez MCP)
    - Odczyt credentials z tych samych env vars co Outlook Bridge
    - Wysyłka e-mail z załącznikiem (raport) do email_recipients
    - Zbieranie wyników (success/failure)
    - _Wymagania: 8.4, 8.6, 8.7_

  - [x] 5.4 Implementacja integracji z Quick Suite Scheduler
    - Obsługa opcjonalnego `schedule_cron` — tłumaczenie cron na opis naturalny
    - Zwrot info do Kiro agent (automation_id, project_arn, editor link)
    - Obsługa `schedule_name` (domyślnie "Report Distribution - {subject}")
    - Graceful degradation: jeśli Quick Suite niedostępny → immediate delivery + warning
    - _Wymagania: 9.1, 9.2, 9.3, 9.4, 9.5, 9.6, 9.7_

- [x] 6. Checkpoint — distribute_report
  - Upewnij się, że `distribute_report` jest kompletny, obsługuje oba kanały (Slack + Outlook) i zwraca poprawne summary. Zapytaj użytkownika, jeśli pojawią się wątpliwości.

- [x] 7. Testy jednostkowe i właściwości — Outlook Bridge
  - [x] 7.1 Utworzenie `mcp-bridges/outlook/tests/test_outlook_unit.py`
    - Testy: startup z brakującymi credentials → exit z listą
    - Testy: OAuth token request failure → error z kodem MS
    - Testy: Graph API 403/404 → descriptive error
    - Testy: załączniki > 25 MB → error
    - Testy: niedostępny załącznik → error bez wysyłki
    - Testy: tool registration — schema validation
    - _Wymagania: 5.3, 5.4, 6.6, 7.4, 7.5_

  - [ ]* 7.2 Write property test: Credential prefix logging (Property 1)
    - **Property 1: Credential prefix logging**
    - **Validates: Requirements 1.5, 5.6**

  - [ ]* 7.3 Write property test: Email address validation (Property 10)
    - **Property 10: Email address validation**
    - **Validates: Requirements 6.5**

  - [ ]* 7.4 Write property test: HTML body content type (Property 11)
    - **Property 11: HTML body content type**
    - **Validates: Requirements 6.4**

  - [ ]* 7.5 Write property test: Base64 attachment round-trip (Property 12)
    - **Property 12: Base64 attachment round-trip**
    - **Validates: Requirements 7.2, 7.3**

  - [ ]* 7.6 Write property test: Invalid attachments prevent sending (Property 13)
    - **Property 13: Invalid attachments prevent sending**
    - **Validates: Requirements 7.5**

  - [ ]* 7.7 Write property test: MIME type detection from extension (Property 14)
    - **Property 14: MIME type detection from extension**
    - **Validates: Requirements 7.6**

  - [ ]* 7.8 Write property test: OAuth token auto-refresh (Property 9)
    - **Property 9: OAuth token auto-refresh**
    - **Validates: Requirements 5.5**

  - [ ]* 7.9 Write property test: Configurable timeout applied (Property 20)
    - **Property 20: Configurable timeout applied**
    - **Validates: Requirements 10.4, 10.5**

  - [ ]* 7.10 Write property test: Transient error retry with exponential backoff (Property 21)
    - **Property 21: Transient error retry with exponential backoff**
    - **Validates: Requirements 10.6**

- [x] 8. Testy jednostkowe i właściwości — Slack Bridge
  - [x] 8.1 Utworzenie `mcp-bridges/slack/tests/test_slack_unit.py`
    - Testy: startup z brakującym SLACK_BOT_TOKEN → exit
    - Testy: startup z invalid token → error message
    - Testy: send_message do nieistniejącego kanału → error z kodem Slack
    - Testy: rate limit 429 → retry po Retry-After
    - Testy: upload pliku > 50 MB → error
    - Testy: upload z nieistniejącej ścieżki → error
    - Testy: list_channels z pustym workspace → sugestia
    - Testy: tool registration — schema validation
    - Testy distribute_report: brak targets → error
    - Testy distribute_report: wszystkie deliveries failed → error z detalami
    - Testy distribute_report: niedostępny report_source → error bez prób dostarczenia
    - _Wymagania: 1.3, 1.4, 2.4, 2.5, 3.4, 3.6, 4.4, 8.5, 8.7, 8.2_

  - [ ]* 8.2 Write property test: Successful response completeness (Property 2)
    - **Property 2: Successful response completeness**
    - **Validates: Requirements 2.2, 3.5, 6.3, 9.5**

  - [ ]* 8.3 Write property test: Block Kit passthrough (Property 3)
    - **Property 3: Block Kit passthrough**
    - **Validates: Requirements 2.3**

  - [ ]* 8.4 Write property test: File content integrity through upload (Property 4)
    - **Property 4: File content integrity through upload**
    - **Validates: Requirements 3.2, 3.3**

  - [ ]* 8.5 Write property test: Channel list data completeness (Property 5)
    - **Property 5: Channel list data completeness**
    - **Validates: Requirements 4.1**

  - [ ]* 8.6 Write property test: Channel filter by name substring (Property 6)
    - **Property 6: Channel filter by name substring**
    - **Validates: Requirements 4.3**

  - [ ]* 8.7 Write property test: Pagination collects all channels (Property 7)
    - **Property 7: Pagination collects all channels**
    - **Validates: Requirements 4.5**

  - [ ]* 8.8 Write property test: Limit parameter caps results (Property 8)
    - **Property 8: Limit parameter caps results**
    - **Validates: Requirements 4.6**

  - [ ]* 8.9 Write property test: Report source validated before delivery (Property 15)
    - **Property 15: Report source validated before delivery**
    - **Validates: Requirements 8.2**

  - [ ]* 8.10 Write property test: Each target receives delivery attempt (Property 16)
    - **Property 16: Each target receives delivery attempt**
    - **Validates: Requirements 8.3, 8.4**

  - [ ]* 8.11 Write property test: Distribution summary accuracy (Property 17)
    - **Property 17: Distribution summary accuracy**
    - **Validates: Requirements 8.6**

  - [ ]* 8.12 Write property test: Cron to human-readable conversion (Property 18)
    - **Property 18: Cron to human-readable conversion**
    - **Validates: Requirements 9.2**

  - [ ]* 8.13 Write property test: Log prefix consistency (Property 19)
    - **Property 19: Log prefix consistency**
    - **Validates: Requirements 10.1, 10.2**

- [x] 9. Checkpoint — Testy
  - Upewnij się, że wszystkie testy przechodzą. Zapytaj użytkownika, jeśli pojawią się wątpliwości.

- [x] 10. Konfiguracja MCP
  - [x] 10.1 Dodanie wpisów konfiguracyjnych do `.kiro/settings/mcp.json`
    - Wpis `slack-bridge`: command `python`, args `["mcp-bridges/slack/mcp_bridge_slack.py"]`, env `SLACK_BOT_TOKEN`, `disabled: true`
    - Wpis `outlook-bridge`: command `python`, args `["mcp-bridges/outlook/mcp_bridge_outlook.py"]`, env `OUTLOOK_CLIENT_ID`, `OUTLOOK_CLIENT_SECRET`, `OUTLOOK_TENANT_ID`, `OUTLOOK_SENDER_EMAIL`, `disabled: true`
    - Format zgodny z istniejącymi wpisami w projekcie
    - _Wymagania: 12.1, 12.2, 12.3, 12.4, 12.5_

- [x] 11. Checkpoint końcowy
  - Upewnij się, że oba bridge'e są kompletne, testy przechodzą, konfiguracja MCP jest poprawna. Zapytaj użytkownika, jeśli pojawią się wątpliwości.

## Uwagi

- Zadania oznaczone `*` są opcjonalne i mogą być pominięte dla szybszego MVP
- Każde zadanie odwołuje się do konkretnych wymagań dla traceability
- Checkpointy zapewniają inkrementalną walidację
- Testy właściwości (Hypothesis) walidują uniwersalne właściwości poprawności
- Testy jednostkowe (pytest) walidują konkretne przykłady i edge case'y
