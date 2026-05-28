# Dokument Wymagań — BMI Idle Time MCP Bridge

## Wprowadzenie

BMI (Business Metrics Intelligence) to wewnętrzne narzędzie Amazon do monitorowania metryk idle time (czasu bezczynności) pracowników w FC. Bridge MCP umożliwi Kiro pełny dostęp do dashboardów BMI, pobieranie danych o różnych typach idle time i metrykach, odkrywanie endpointów API oraz logowanie sesji. Bridge będzie zgodny z istniejącym wzorcem bridge'ów MCP w workspace (auto-cookie z Firefox, cookie refresher, httpx).

## Słownik

- **BMI_Bridge**: Serwer MCP łączący Kiro z aplikacją BMI (bmi.amazon.com), odpowiedzialny za pobieranie danych idle time
- **Dashboard**: Widok w BMI prezentujący metryki idle time w formacie `/dashboard/{IDLE_TYPE}/{METRIC_TYPE}`
- **Idle_Type**: Kategoria bezczynności pracownika (np. UNKNOWN_IDLE, SCHEDULED_BREAK, UNSCHEDULED_BREAK)
- **Metric_Type**: Rodzaj metryki obliczanej dla danego idle type (np. MEAN_DURATION, TOTAL_DURATION, COUNT, PERCENTAGE)
- **Cookie_Manager**: Moduł odpowiedzialny za automatyczne pobieranie ciasteczek sesji z przeglądarki Firefox za pomocą biblioteki browser-cookie3
- **Cookie_Refresher**: Komponent utrzymujący sesję SSO przy życiu poprzez periodyczne odwiedzanie BMI w tle (Playwright)
- **Sentry_SSO**: System uwierzytelniania Amazon (Midway) wydający tokeny JWT dla aplikacji wewnętrznych
- **Session_Logger**: Komponent odpowiedzialny za logowanie sesji użytkownika w BMI (endpoint `/logging/session`)
- **Endpoint_Discovery**: Mechanizm skanowania strony BMI w celu wykrycia dostępnych endpointów API

## Wymagania

### Wymaganie 1: Uwierzytelnianie i zarządzanie sesją

**User Story:** Jako użytkownik Kiro, chcę aby BMI Bridge automatycznie pobierał ciasteczka sesji z mojej przeglądarki Firefox, abym nie musiał ręcznie kopiować tokenów uwierzytelniających.

#### Kryteria Akceptacji

1. WHEN BMI_Bridge starts, THE Cookie_Manager SHALL extract essential cookies (JSESSIONID, amzn_sso_token, amzn_sso_rfp, WFC_ANALYTICS, WFC_INSTANCE, WFC_USER) from Firefox using browser-cookie3
2. WHEN the environment variable BMI_COOKIE is set to a value other than "auto", THE Cookie_Manager SHALL use the provided cookie string instead of extracting cookies from Firefox
3. WHEN the environment variable BMI_COOKIE is set to "auto" or is not set, THE Cookie_Manager SHALL extract cookies from Firefox automatically
4. WHEN multiple cookies with the same name exist for different domains, THE Cookie_Manager SHALL prefer cookies from the "bmi.amazon.com" domain over generic ".amazon.com" cookies
5. WHEN BMI_Bridge starts, THE Cookie_Refresher SHALL begin a background loop visiting BMI at a configurable interval to keep the Sentry_SSO session alive
6. IF browser-cookie3 fails to extract cookies, THEN THE BMI_Bridge SHALL log a descriptive error to stderr and return an authentication error message to the user

### Wymaganie 2: Pobieranie danych dashboardu idle time

**User Story:** Jako użytkownik Kiro, chcę pobierać dane z dashboardów BMI dla różnych typów idle time i metryk, abym mógł analizować bezczynność pracowników bez otwierania przeglądarki.

#### Kryteria Akceptacji

1. WHEN a user requests dashboard data with a specific idle type and metric type, THE BMI_Bridge SHALL fetch data from the BMI API endpoint corresponding to `/dashboard/{IDLE_TYPE}/{METRIC_TYPE}`
2. THE BMI_Bridge SHALL support at minimum the following idle types: UNKNOWN_IDLE, and accept any other idle type string provided by the user
3. THE BMI_Bridge SHALL support at minimum the following metric types: MEAN_DURATION, TOTAL_DURATION, COUNT, PERCENTAGE, and accept any other metric type string provided by the user
4. WHEN dashboard data is successfully retrieved, THE BMI_Bridge SHALL return the data as formatted JSON including the idle type, metric type, and response payload
5. IF the BMI API returns an HTTP error for a dashboard request, THEN THE BMI_Bridge SHALL return a descriptive error message including the HTTP status code

### Wymaganie 3: Pobieranie danych dla wszystkich typów idle time

**User Story:** Jako użytkownik Kiro, chcę pobrać dane dla wszystkich znanych typów idle time jednym poleceniem, abym mógł szybko uzyskać pełny obraz bezczynności.

#### Kryteria Akceptacji

1. WHEN a user requests data for all idle types, THE BMI_Bridge SHALL iterate over all known idle types and fetch dashboard data for each one using the specified metric type
2. WHEN fetching data for multiple idle types, THE BMI_Bridge SHALL continue processing remaining idle types even if one request fails, and include the error for the failed type in the result
3. WHEN all requests complete, THE BMI_Bridge SHALL return a consolidated JSON object with results keyed by idle type

### Wymaganie 4: Odkrywanie endpointów API

**User Story:** Jako użytkownik Kiro, chcę przeskanować stronę BMI i odkryć dostępne endpointy API, abym mógł poznać pełne możliwości systemu.

#### Kryteria Akceptacji

1. WHEN a user requests endpoint discovery, THE Endpoint_Discovery SHALL fetch the BMI main page HTML and scan it for API endpoint patterns
2. THE Endpoint_Discovery SHALL extract URLs matching patterns: paths containing "/dashboard/", "/logging/", "/api/", and JavaScript fetch/axios calls
3. THE Endpoint_Discovery SHALL extract JavaScript bundle URLs from script tags for further analysis
4. WHEN discovery completes, THE Endpoint_Discovery SHALL return a sorted list of discovered endpoints, JavaScript bundle URLs, and the total count of found endpoints

### Wymaganie 5: Logowanie sesji

**User Story:** Jako użytkownik Kiro, chcę logować sesję w BMI, aby system rejestrował aktywność i utrzymywał sesję przy życiu.

#### Kryteria Akceptacji

1. WHEN a user requests session logging, THE Session_Logger SHALL send a request to the BMI `/logging/session` endpoint with appropriate headers
2. WHEN the session logging request succeeds, THE Session_Logger SHALL return the response status and any response body
3. IF the session logging request fails, THEN THE Session_Logger SHALL return a descriptive error message

### Wymaganie 6: Surowy dostęp do endpointów

**User Story:** Jako użytkownik Kiro, chcę mieć możliwość odpytania dowolnego endpointu BMI podając ścieżkę, abym miał pełną elastyczność w eksploracji API.

#### Kryteria Akceptacji

1. WHEN a user provides a raw path, THE BMI_Bridge SHALL send a GET request to the specified path on the BMI base URL with full authentication headers
2. WHEN the response content type contains "json", THE BMI_Bridge SHALL parse and return the response as formatted JSON
3. WHEN the response content type does not contain "json", THE BMI_Bridge SHALL return the first 5000 characters of the response text along with the HTTP status code
4. IF the raw request fails with an HTTP error, THEN THE BMI_Bridge SHALL return the HTTP status code and truncated error response body

### Wymaganie 7: Wykrywanie wygaśnięcia sesji SSO

**User Story:** Jako użytkownik Kiro, chcę otrzymać czytelny komunikat gdy sesja SSO wygaśnie, abym wiedział że muszę odświeżyć logowanie w przeglądarce.

#### Kryteria Akceptacji

1. WHEN a BMI API response has HTTP status 401, THE BMI_Bridge SHALL raise an authentication error with a message instructing the user to refresh BMI in the browser
2. WHEN a BMI API response URL contains "SSO/redirect" or "sso/login", THE BMI_Bridge SHALL raise an authentication error with a message instructing the user to refresh BMI in the browser
3. THE BMI_Bridge SHALL check for SSO expiration on every API response before processing the response body

### Wymaganie 8: Konfiguracja MCP w Kiro

**User Story:** Jako użytkownik Kiro, chcę aby BMI Bridge był skonfigurowany w pliku `.kiro/settings/mcp.json`, abym mógł go włączać i wyłączać jak inne bridge'e.

#### Kryteria Akceptacji

1. THE BMI_Bridge SHALL be configurable via an entry in `.kiro/settings/mcp.json` with environment variables for BMI_BASE_URL, BMI_COOKIE, and PYTHONDONTWRITEBYTECODE
2. THE BMI_Bridge SHALL use "https://bmi.amazon.com" as the default value for BMI_BASE_URL
3. THE BMI_Bridge SHALL use "auto" as the default value for BMI_COOKIE, triggering automatic cookie extraction from Firefox

### Wymaganie 9: Obsługa błędów połączenia

**User Story:** Jako użytkownik Kiro, chcę otrzymać czytelne komunikaty błędów gdy połączenie z BMI nie powiedzie się, abym wiedział czy problem dotyczy VPN, sieci czy serwera.

#### Kryteria Akceptacji

1. IF a connection to BMI fails (ConnectError), THEN THE BMI_Bridge SHALL return a message suggesting the user check VPN connectivity
2. IF an unexpected exception occurs during a tool call, THEN THE BMI_Bridge SHALL return the exception type name and message without exposing stack traces
3. THE BMI_Bridge SHALL log all errors to stderr to preserve the MCP transport on stdout
