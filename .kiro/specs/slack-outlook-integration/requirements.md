# Dokument Wymagań — Integracja Slack i Outlook

## Wprowadzenie

Moduł integracji Slack i Outlook dla systemu dystrybucji raportów. Narzędzie raportujące (strona/aplikacja webowa) generuje raporty, które na podstawie harmonogramu Quick Suite mają być automatycznie wysyłane do kanałów Slack oraz odbiorców e-mail przez Outlook.

Moduł składa się z dwóch bridge'ów MCP (Slack i Outlook) oraz warstwy orkiestracji łączącej je z istniejącym Quick Suite Scheduler. Bridge'e działają analogicznie do istniejących bridge'ów w projekcie (Rodeo, Rainbow, Quick Suite) — jako serwery MCP komunikujące się przez stdio.

Priorytet 1: Zbudowanie konektorów Slack i Outlook jako samodzielnych bridge'ów MCP.
Priorytet 2: Podłączenie ich do istniejącego harmonogramu Quick Suite (Quick Flows / Automations).

## Słownik

- **Slack_Bridge**: moduł MCP odpowiedzialny za wysyłanie wiadomości i plików do kanałów/grup Slack przez Slack Web API
- **Outlook_Bridge**: moduł MCP odpowiedzialny za wysyłanie e-maili z załącznikami przez Microsoft Graph API
- **Quick_Suite_Scheduler**: istniejący mechanizm harmonogramowania w Quick Suite (Quick Flows + Automations) zarządzany przez `mcp_bridge_quicksuite_v2.py`
- **Report_Generator**: zewnętrzne narzędzie/strona webowa generująca raporty w formatach PDF, HTML, CSV lub XLSX
- **Distribution_Job**: pojedyncze zadanie dystrybucji łączące wygenerowany raport z listą odbiorców Slack i/lub Outlook
- **Bot_Token**: token OAuth aplikacji Slack (xoxb-*) z uprawnieniami do wysyłania wiadomości i plików
- **Graph_API_Token**: token dostępu Microsoft Graph API uzyskany przez OAuth 2.0 client credentials flow
- **Channel_Target**: identyfikator kanału lub grupy Slack (channel ID) będący celem dystrybucji
- **Email_Target**: adres e-mail lub lista dystrybucyjna będąca celem wysyłki raportu
- **MCP_Server**: serwer protokołu Model Context Protocol udostępniający narzędzia przez stdio
- **Cookie_Refresher**: istniejący komponent odświeżający sesje SSO w tle (moduł shared)

## Wymagania

### Wymaganie 1: Uwierzytelnianie Slack Bot Token

**User Story:** Jako użytkownik Kiro, chcę skonfigurować token bota Slack, aby bridge mógł wysyłać wiadomości i pliki do kanałów mojego workspace'u.

#### Kryteria Akceptacji

1. WHEN the Slack_Bridge starts, THE Slack_Bridge SHALL read the Bot_Token from the SLACK_BOT_TOKEN environment variable
2. WHEN the Slack_Bridge starts with a valid Bot_Token, THE Slack_Bridge SHALL verify the token by calling the Slack `auth.test` API endpoint and log the authenticated bot name and workspace to stderr
3. IF the SLACK_BOT_TOKEN environment variable is not set or empty, THEN THE Slack_Bridge SHALL log an error to stderr and exit with a non-zero exit code
4. IF the Bot_Token is invalid or revoked (Slack returns `invalid_auth`), THEN THE Slack_Bridge SHALL return a descriptive error message indicating the token needs to be regenerated in the Slack App settings
5. THE Slack_Bridge SHALL store the Bot_Token only in memory and log the token prefix (first 10 characters) to stderr for debugging purposes

### Wymaganie 2: Wysyłanie wiadomości na Slack

**User Story:** Jako użytkownik Kiro, chcę wysyłać wiadomości tekstowe i sformatowane do kanałów Slack, aby informować zespół o nowych raportach.

#### Kryteria Akceptacji

1. THE Slack_Bridge SHALL expose an MCP tool named `slack_send_message` that accepts a channel_id, message text, and optional thread_ts parameter
2. WHEN a message is sent successfully, THE Slack_Bridge SHALL return the message timestamp (ts) and channel ID as confirmation
3. THE Slack_Bridge SHALL support Slack Block Kit formatting in the message body for rich content (headers, sections, dividers)
4. IF the target channel does not exist or the bot lacks access, THEN THE Slack_Bridge SHALL return an error message including the Slack error code (`channel_not_found`, `not_in_channel`)
5. IF the Slack API returns a rate limit error (HTTP 429), THEN THE Slack_Bridge SHALL wait for the duration specified in the `Retry-After` header and retry the request once

### Wymaganie 3: Wysyłanie plików na Slack

**User Story:** Jako użytkownik Kiro, chcę wysyłać pliki raportów (PDF, CSV, XLSX) do kanałów Slack, aby odbiorcy mogli je pobrać bezpośrednio z konwersacji.

#### Kryteria Akceptacji

1. THE Slack_Bridge SHALL expose an MCP tool named `slack_upload_file` that accepts a channel_id, file path or file URL, filename, and optional initial comment
2. WHEN a file is uploaded from a local path, THE Slack_Bridge SHALL read the file and upload it using the Slack `files.uploadV2` API endpoint
3. WHEN a file is uploaded from a URL, THE Slack_Bridge SHALL first download the file content and then upload it to Slack
4. IF the file size exceeds 50 MB (Slack free tier limit), THEN THE Slack_Bridge SHALL return an error message indicating the file size limit
5. WHEN the upload completes successfully, THE Slack_Bridge SHALL return the Slack file ID and permalink as confirmation
6. IF the file path does not exist or the URL is unreachable, THEN THE Slack_Bridge SHALL return a descriptive error message indicating the source issue

### Wymaganie 4: Listowanie kanałów i grup Slack

**User Story:** Jako użytkownik Kiro, chcę przeglądać dostępne kanały i grupy Slack, abym wiedział gdzie mogę wysyłać raporty.

#### Kryteria Akceptacji

1. THE Slack_Bridge SHALL expose an MCP tool named `slack_list_channels` that returns a list of channels the bot has access to, including channel ID, name, topic, and member count
2. WHEN listing channels, THE Slack_Bridge SHALL include both public channels and private channels (groups) where the bot is a member
3. THE Slack_Bridge SHALL support an optional `filter` parameter to search channels by name substring
4. IF the bot has no access to any channels, THEN THE Slack_Bridge SHALL return a message suggesting the user invite the bot to at least one channel
5. WHEN the Slack workspace has more channels than a single API response allows (Slack returns max 200 per page), THE Slack_Bridge SHALL use cursor-based pagination to fetch all available channels
6. THE Slack_Bridge SHALL support an optional `limit` parameter (default 100, max 500) to control the maximum number of channels returned

### Wymaganie 5: Uwierzytelnianie Microsoft Graph API (Outlook)

**User Story:** Jako użytkownik Kiro, chcę skonfigurować dostęp do Microsoft Graph API, aby bridge mógł wysyłać e-maile przez moje konto Outlook.

#### Kryteria Akceptacji

1. WHEN the Outlook_Bridge starts, THE Outlook_Bridge SHALL read credentials from environment variables: OUTLOOK_CLIENT_ID, OUTLOOK_CLIENT_SECRET, OUTLOOK_TENANT_ID, and OUTLOOK_SENDER_EMAIL
2. WHEN all required credentials are present, THE Outlook_Bridge SHALL obtain an OAuth 2.0 access token using the client credentials flow from the Microsoft identity platform (`https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token`)
3. IF any required credential environment variable is missing, THEN THE Outlook_Bridge SHALL log an error to stderr listing the missing variables and exit with a non-zero exit code
4. IF the OAuth token request fails (invalid credentials, expired secret), THEN THE Outlook_Bridge SHALL return a descriptive error message including the Microsoft error code
5. WHEN the access token is within 5 minutes of expiration, THE Outlook_Bridge SHALL automatically request a new token before the next API call
6. THE Outlook_Bridge SHALL store credentials only in memory and log the client_id prefix (first 8 characters) to stderr for debugging purposes

### Wymaganie 6: Wysyłanie e-maili przez Outlook

**User Story:** Jako użytkownik Kiro, chcę wysyłać e-maile z raportami do odbiorców, aby dostarczać raporty bezpośrednio do skrzynek pocztowych.

#### Kryteria Akceptacji

1. THE Outlook_Bridge SHALL expose an MCP tool named `outlook_send_email` that accepts: recipients (list of email addresses), subject, body (HTML or plain text), and optional CC and BCC lists
2. WHEN an email is sent, THE Outlook_Bridge SHALL use the Microsoft Graph API endpoint `POST /users/{sender}/sendMail` with the configured OUTLOOK_SENDER_EMAIL
3. WHEN the email is sent successfully, THE Outlook_Bridge SHALL return the message ID as confirmation
4. THE Outlook_Bridge SHALL support HTML body content for formatted report summaries
5. IF any recipient email address has invalid format, THEN THE Outlook_Bridge SHALL return an error message listing the invalid addresses before attempting to send
6. IF the Graph API returns an error (403 Forbidden, 404 mailbox not found), THEN THE Outlook_Bridge SHALL return a descriptive error message including the Microsoft error code and suggested fix

### Wymaganie 7: Wysyłanie załączników przez Outlook

**User Story:** Jako użytkownik Kiro, chcę dołączać pliki raportów do e-maili, aby odbiorcy otrzymywali raporty jako załączniki.

#### Kryteria Akceptacji

1. THE Outlook_Bridge SHALL expose an MCP tool named `outlook_send_email_with_attachments` that extends `outlook_send_email` with an additional attachments parameter (list of file paths or URLs)
2. WHEN attachments are provided as local file paths, THE Outlook_Bridge SHALL read each file, encode it as base64, and include it in the Graph API request body
3. WHEN attachments are provided as URLs, THE Outlook_Bridge SHALL first download the file content and then encode it as base64
4. IF the total attachment size exceeds 25 MB (Microsoft Graph API limit for direct send), THEN THE Outlook_Bridge SHALL return an error message indicating the size limit
5. IF any attachment file path does not exist or URL is unreachable, THEN THE Outlook_Bridge SHALL return an error message listing the problematic attachments without sending the email
6. THE Outlook_Bridge SHALL detect the MIME type of each attachment based on file extension (PDF: application/pdf, CSV: text/csv, XLSX: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet, HTML: text/html)

### Wymaganie 8: Dystrybucja raportów — orkiestracja

**User Story:** Jako użytkownik Kiro, chcę zdefiniować zadanie dystrybucji łączące raport z listą odbiorców Slack i Outlook, aby jednym poleceniem wysłać raport do wszystkich.

**Uwaga architektoniczna:** Narzędzie `distribute_report` jest umieszczone w Slack_Bridge jako punkt orkiestracji. Dla wysyłki e-mail, Slack_Bridge wywołuje Outlook_Bridge wewnętrznie przez bezpośrednie wywołanie funkcji HTTP (nie przez MCP). Oba bridge'e działają jako niezależne serwery MCP, ale `distribute_report` koordynuje oba kanały dystrybucji z poziomu Slack_Bridge. Alternatywnie, orkiestracja może być realizowana z poziomu Kiro (agent wywołuje oba bridge'e sekwencyjnie) — w takim przypadku `distribute_report` obsługuje tylko kanały Slack, a Outlook_Bridge jest wywoływany osobno.

#### Kryteria Akceptacji

1. THE Slack_Bridge SHALL expose an MCP tool named `distribute_report` that accepts: report_source (file path or URL), slack_channels (optional list of channel IDs), email_recipients (optional list of email addresses), subject, and message_body
2. WHEN a Distribution_Job is executed, THE distribute_report tool SHALL first validate that the report_source is accessible (file exists or URL returns HTTP 200)
3. WHEN a Distribution_Job is executed with slack_channels, THE distribute_report tool SHALL upload the report file to each specified Slack channel with the message_body as initial comment, using the Slack_Bridge's internal `slack_upload_file` logic
4. WHEN a Distribution_Job is executed with email_recipients, THE distribute_report tool SHALL send an email with the report as attachment by making an HTTP POST request to the Microsoft Graph API using the Outlook_Bridge's credentials (read from the same environment variables: OUTLOOK_CLIENT_ID, OUTLOOK_CLIENT_SECRET, OUTLOOK_TENANT_ID, OUTLOOK_SENDER_EMAIL)
5. AT LEAST ONE of slack_channels or email_recipients MUST be provided; IF both are empty or missing, THEN THE distribute_report tool SHALL return an error indicating at least one target is required
6. WHEN a Distribution_Job completes, THE distribute_report tool SHALL return a summary listing successful and failed deliveries for each target, grouped by channel (Slack/Outlook)
7. IF both Slack and Outlook deliveries fail for all targets, THEN THE distribute_report tool SHALL return an error with details of each failure

### Wymaganie 9: Integracja z Quick Suite Scheduler

**User Story:** Jako użytkownik Kiro, chcę podłączyć dystrybucję raportów do harmonogramu Quick Suite, aby raporty były wysyłane automatycznie według ustalonego planu.

**Uwaga techniczna:** Quick Suite Automations używają Python DSL jako workflow_code i nie mają natywnego parametru cron. Integracja polega na: (1) utworzeniu Automation przez `quicksuite_create_automation` z opisem zawierającym harmonogram, (2) użyciu `quicksuite_automation_chat` do skonfigurowania triggera czasowego w workflow builderze. Cron expression podany przez użytkownika jest tłumaczony na opis naturalny dla automation assistant (np. "0 8 * * 1-5" → "Run every weekday at 8:00 AM").

#### Kryteria Akceptacji

1. THE distribute_report tool SHALL accept an optional `schedule_cron` parameter (cron expression) to register the distribution as a recurring job in Quick Suite
2. WHEN a schedule_cron is provided, THE distribute_report tool SHALL create a Quick Suite Automation via the existing `quicksuite_create_automation` bridge tool with a name and description that includes the human-readable schedule derived from the cron expression
3. AFTER creating the automation, THE distribute_report tool SHALL use `quicksuite_automation_chat` to instruct the automation assistant to configure a time-based trigger matching the cron schedule and a workflow step that invokes the report distribution
4. THE distribute_report tool SHALL accept an optional `schedule_name` parameter to identify the scheduled job in Quick Suite (default: "Report Distribution - {subject}")
5. WHEN a scheduled Distribution_Job is created, THE distribute_report tool SHALL return the Quick Suite automation ID, project ARN, and a direct link to the automation workflow editor
6. IF the Quick Suite bridge is not available or returns an error, THEN THE distribute_report tool SHALL still execute the immediate distribution and return a warning that scheduling failed
7. THE distribute_report tool SHALL NOT depend on the Quick Suite bridge being loaded in the same MCP session — scheduling is a best-effort feature

### Wymaganie 10: Obsługa błędów i logowanie

**User Story:** Jako użytkownik Kiro, chcę otrzymywać czytelne komunikaty błędów z obu bridge'ów, abym wiedział co poszło nie tak i jak to naprawić.

#### Kryteria Akceptacji

1. THE Slack_Bridge SHALL log all API requests and responses (status codes) to stderr with a `[slack-bridge]` prefix
2. THE Outlook_Bridge SHALL log all API requests and responses (status codes) to stderr with a `[outlook-bridge]` prefix
3. IF a network error occurs during any API call, THEN THE Slack_Bridge and Outlook_Bridge SHALL return an error message including the error type and suggest checking network connectivity
4. THE Slack_Bridge SHALL handle connection timeouts with a configurable timeout (default 30 seconds) via the SLACK_TIMEOUT environment variable
5. THE Outlook_Bridge SHALL handle connection timeouts with a configurable timeout (default 30 seconds) via the OUTLOOK_TIMEOUT environment variable
6. IF a transient error occurs (HTTP 500, 502, 503), THEN THE Slack_Bridge and Outlook_Bridge SHALL retry the request up to 2 times with exponential backoff (1 second, then 3 seconds)

### Wymaganie 11: Struktura i uruchomienie bridge'ów

**User Story:** Jako deweloper, chcę aby bridge'e Slack i Outlook były spójne z istniejącymi bridge'ami w projekcie, abym mógł je łatwo utrzymywać i rozszerzać.

#### Kryteria Akceptacji

1. THE Slack_Bridge SHALL be implemented as a single Python file `mcp_bridge_slack.py` in the `mcp-bridges/slack/` directory
2. THE Outlook_Bridge SHALL be implemented as a single Python file `mcp_bridge_outlook.py` in the `mcp-bridges/outlook/` directory
3. THE Slack_Bridge and Outlook_Bridge SHALL use the `mcp` library with Server and stdio transport, consistent with existing bridges (Rodeo, Rainbow, Quick Suite)
4. THE Slack_Bridge SHALL use `httpx` for async HTTP requests to the Slack Web API
5. THE Outlook_Bridge SHALL use `httpx` for async HTTP requests to the Microsoft Graph API
6. WHEN each bridge starts, THE bridge SHALL register all available tools and start the MCP stdio server loop
7. THE Slack_Bridge SHALL require dependencies: `mcp`, `httpx`
8. THE Outlook_Bridge SHALL require dependencies: `mcp`, `httpx`
9. THE Slack_Bridge and Outlook_Bridge SHALL NOT use `browser-cookie3` or the shared `CookieRefresher` module — both bridges use token-based authentication (Bot Token for Slack, OAuth 2.0 client credentials for Outlook) which does not require browser cookie management
10. THE Slack_Bridge and Outlook_Bridge SHALL follow the same `main()` pattern as existing bridges: create `Server` instance, register `@app.list_tools()` and `@app.call_tool()` handlers, run via `mcp.server.stdio.stdio_server()`

### Wymaganie 12: Konfiguracja MCP

**User Story:** Jako deweloper, chcę mieć gotowe wpisy konfiguracyjne MCP dla obu bridge'ów, abym mógł je szybko dodać do Kiro.

#### Kryteria Akceptacji

1. THE project SHALL include MCP configuration entries for both bridges, ready to be added to `.kiro/settings/mcp.json`
2. THE Slack_Bridge MCP configuration SHALL specify: command `python`, args `["mcp-bridges/slack/mcp_bridge_slack.py"]`, and required environment variables (SLACK_BOT_TOKEN)
3. THE Outlook_Bridge MCP configuration SHALL specify: command `python`, args `["mcp-bridges/outlook/mcp_bridge_outlook.py"]`, and required environment variables (OUTLOOK_CLIENT_ID, OUTLOOK_CLIENT_SECRET, OUTLOOK_TENANT_ID, OUTLOOK_SENDER_EMAIL)
4. EACH bridge configuration SHALL include a `disabled: true` flag by default, to be enabled after the user configures the required credentials
5. THE configuration entries SHALL follow the same format as existing bridge entries in the project's MCP configuration
