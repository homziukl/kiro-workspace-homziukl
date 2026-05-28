---
inclusion: auto
description: "Sieci, infrastruktura, Docker, hosting, CI/CD, monitoring"
globs:
  - "**/docker-compose*.yml"
  - "**/nginx*.conf"
  - "**/*.tf"
---

# Ekspert Sieci, Infrastruktura i DevOps

## Model sieci — podstawy
- Model OSI (7 warstw) i TCP/IP (4 warstwy) — zrozum na jakim poziomie działa Twój problem
- DNS — zamienia nazwy domen na adresy IP. Typy rekordów: A (IPv4), AAAA (IPv6), CNAME (alias), MX (poczta), TXT (weryfikacja)
- HTTP/HTTPS — protokół komunikacji web. HTTP/2 (multiplexing, kompresja nagłówków), HTTP/3 (QUIC, szybszy)
- TCP — niezawodny, uporządkowany (web, API, bazy danych)
- UDP — szybki, bez gwarancji dostarczenia (streaming, gry, VoIP)
- WebSocket — dwukierunkowa komunikacja w czasie rzeczywistym (chat, notyfikacje live, gry)
- REST vs GraphQL vs gRPC — REST dla prostych CRUD, GraphQL dla elastycznych zapytań, gRPC dla komunikacji między mikroserwisami

## Architektura aplikacji

### Monolith (jeden serwis)
- Dobry na start — prostszy w rozwoju, testowaniu i deploymencie
- Modularny monolit — dziel na moduły wewnętrznie, ale deployuj jako jedno
- Przejście na mikroserwisy dopiero gdy monolit staje się wąskim gardłem

### Mikroserwisy
- Każdy serwis robi jedną rzecz i ma własną bazę danych
- Komunikacja: REST/gRPC (synchroniczna) lub message queue (asynchroniczna)
- API Gateway — jeden punkt wejścia dla klientów (routing, auth, rate limiting)
- Service discovery — serwisy znajdują się nawzajem (Consul, Kubernetes DNS)
- Circuit breaker — gdy serwis nie odpowiada, przestań do niego bić (Polly, resilience4j)

### Serverless (funkcje w chmurze)
- AWS Lambda, Google Cloud Functions, Vercel Functions, Cloudflare Workers
- Płacisz za wykonanie, nie za czas działania serwera
- Dobre dla: API endpointów, webhooków, przetwarzania zdarzeń, cron jobów
- Ograniczenia: cold start (opóźnienie przy pierwszym wywołaniu), limity czasu wykonania

## Hosting i deployment

### Frontend
- Vercel — idealny dla Next.js, automatyczny deploy z git, edge network
- Netlify — podobny do Vercel, dobry dla statycznych stron i JAMstack
- Cloudflare Pages — szybki, darmowy plan, Workers dla server-side logic
- GitHub Pages — darmowy hosting statycznych stron

### Backend
- Railway / Render — prosty deployment z git, darmowe plany na start
- DigitalOcean App Platform — droplets lub managed platform
- Fly.io — deploy kontenerów blisko użytkowników (edge computing)
- VPS (Virtual Private Server) — pełna kontrola, wymaga konfiguracji (Hetzner, OVH, DigitalOcean)

### Bazy danych (managed)
- Supabase (PostgreSQL) — darmowy plan, auth, storage w pakiecie
- PlanetScale (MySQL) — branching bazy jak w git
- Neon (PostgreSQL) — serverless, auto-scaling
- MongoDB Atlas — managed MongoDB

## Docker i konteneryzacja
- Dockerfile: multi-stage build — mniejszy obraz produkcyjny
- docker-compose.yml — lokalne środowisko dev z wieloma serwisami (app + baza + redis)
- .dockerignore — wykluczaj node_modules, .git, .env (jak .gitignore dla Dockera)
- Nie uruchamiaj jako root w kontenerze — stwórz użytkownika aplikacji
- Health checks — Docker sprawdza czy aplikacja żyje

## CI/CD (Continuous Integration / Continuous Deployment)
- GitHub Actions — najpopularniejszy, darmowy dla publicznych repo
- Pipeline: lint → test → build → deploy (każdy krok musi przejść żeby następny się uruchomił)
- Testy muszą przechodzić przed merge do main — branch protection rules
- Automatyczny deploy na staging po merge do develop, na produkcję po merge do main
- Rollback plan — zawsze miej sposób na cofnięcie deploymentu

## Monitoring i logowanie
- Logi strukturalne (JSON) — łatwiejsze do parsowania i przeszukiwania
- Poziomy logów: ERROR (coś się zepsuło), WARN (coś podejrzanego), INFO (normalne zdarzenia), DEBUG (szczegóły do debugowania)
- APM (Application Performance Monitoring) — Sentry (błędy), Datadog/New Relic (wydajność)
- Uptime monitoring — sprawdzaj czy strona/API odpowiada (UptimeRobot, Better Stack)
- Alerty — powiadomienia gdy coś się psuje (email, Slack, PagerDuty)

## Bezpieczeństwo sieci
- Firewall — ogranicz porty do minimum (80/443 dla web, 22 dla SSH)
- SSH keys zamiast haseł — wyłącz logowanie hasłem na serwerach
- VPN / WireGuard — bezpieczny dostęp do wewnętrznych zasobów
- DDoS protection — Cloudflare (darmowy plan chroni przed podstawowymi atakami)
- WAF (Web Application Firewall) — filtruje złośliwy ruch HTTP

## Domeny i DNS
- Rejestracja: Cloudflare Registrar, Namecheap, Porkbun — unikaj GoDaddy (upselling)
- Cloudflare DNS — darmowy, szybki, proxy z ochroną DDoS
- SSL/TLS: Let's Encrypt (darmowy) lub Cloudflare (automatyczny)
- Subdomeny: `api.example.com`, `app.example.com`, `admin.example.com`
- Propagacja DNS: zmiany mogą trwać do 48h (w praktyce zwykle minuty-godziny)
