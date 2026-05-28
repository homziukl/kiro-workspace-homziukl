# G-BOSS MVP — KOMPLETNA SPECYFIKACJA WYMAGAŃ

> Ten dokument jest jedynym źródłem prawdy dla projektu G-BOSS MVP.
> Zawiera pełną specyfikację 1:1 z sesji projektowych 1-10.
> Źródła: `G-BOSS/_FINAL_PROJECT.md` + `G-BOSS/sessions/SESJA_01-10.md`

> **⚠️ UWAGA — STATUS INTEGRACJI (updated 2026-04-29):**
> Oryginalny tech stack z Sesji 1 §1.7 zakładał **OpenAI GPT-4o + Pinecone + AWS / Vercel**.
> Po sesji konfiguracyjnej 2026-04-29 część wyborów zmieniona — patrz `tasks.md` sekcja "🟢 P1 INFRASTRUCTURE STATUS" + ADR-024/025/026 w `g-boss-mvp/docs/adr/`.
>
> **Kluczowe zmiany:**
>
> - **LLM chat:** OpenAI GPT-4o → **Groq Llama 3.3 70B** (primary) + Together.ai Llama 4 Scout (secondary) — ~85% oszczędność kosztów. OpenAI retained tylko do embeddings.
> - **Vector DB:** Pinecone → **Supabase pgvector** (MVP V1.0). Pinecone wraca w V2.0 przy >10M chunks.
> - **Email:** AWS SES (SMTP) → **Resend** (HTTPS REST API).
> - **Redis:** AWS ElastiCache → **Upstash** (HTTPS REST + RESP).
> - **Dev na Amazon network:** wszystkie zewnętrzne bazy przez HTTPS port 443 (ADR-026).
>
> **Wymagania biznesowe poniżej (4-Tier trust, Deep Chain, Deal Rooms, Bounty itp.) pozostają NIEZMIENIONE.** Zmieniły się tylko wybrane implementacje techniczne.

---

# SESJA 1: BLACK PAPER REVIEW — ZATWIERDZONE DECYZJE I SPECYFIKACJA

---

## 1. BLACK PAPER v3.0 — ORYGINALNY DOKUMENT

### 1.1. EXECUTIVE SUMMARY

G-BOSS to autonomiczny system operacyjny dla globalnego handlu, który redefiniuje pojęcie platformy B2B. Zrywamy z modelem "otwartego katalogu" (jak LinkedIn) na rzecz modelu **"Ekskluzywnego Klubu Biznesowego"**.

**Kluczowa różnica:** Eliminacja anonimowości. Każde konto w systemie jest płatne i zweryfikowane tożsamościowo. Platforma łączy mechanizmy **Deep Networking** (grafy relacji do 5. poziomu) z **Financial Verification** (potwierdzenie płynności finansowej) oraz **AI Automation** (agenci wykonujący pracę operacyjną).

### 1.2. POLITYKA DOSTĘPU I BEZPIECZEŃSTWA (Zero-Ghost Architecture)

*Fundament systemu. Eliminujemy oszustów, boty i martwe konta na bramce wejściowej.*

#### 1.2.1. Bramka Wejściowa (The Gate)

Brak możliwości założenia konta "tak po prostu". Rejestracja odbywa się wyłącznie dwoma kanałami:

1. **Ścieżka Referencyjna:** Użytkownik musi posiadać unikalny **Kod Zaproszenia** od istniejącego, zweryfikowanego członka (Reputacja osoby zapraszającej jest połączona z zapraszanym).
2. **Ścieżka Biometryczna:** Użytkownik "z ulicy" musi przejść twardą weryfikację tożsamości (Skan Dowodu + Liveness Check 3D) realizowaną przez zewnętrznego dostawcę (np. Stripe Identity / Onfido).

#### 1.2.2. HIERARCHIA ZAUFANIA (4 Tiery)

Wszystkie poziomy są płatne (model subskrypcyjny). Każdy wyższy poziom zawiera funkcje niższego.

**TIER 1: MEMBER (Zweryfikowana Tożsamość)**
- Dla kogo: Freelancerzy, Handlowcy, Konsultanci.
- Wymóg: Pozytywna weryfikacja ID (KYC).
- Uprawnienia: Profil Osobowy, dostęp do Rynku, podstawowa komunikacja, możliwość bycia pośrednikiem w łańcuchu relacji.

**TIER 2: PARTNER (Zweryfikowana Firma)**
- Dla kogo: Aktywne firmy MŚP.
- Wymóg: TIER 1 + Weryfikacja rejestrowa firmy (KYB) – automatyczne sprawdzenie w bazach państwowych (CEIDG/KRS/VIES). Potwierdzenie reprezentacji.
- Uprawnienia: Profil Firmowy (Digital Twin), wystawianie ofert handlowych, dostęp do narzędzi AI (Translator).

**TIER 3: VIP (Zweryfikowana Reputacja)**
- Dla kogo: Zarządy, Inwestorzy, Liderzy Rynku.
- Wymóg: TIER 2 + Enhanced Due Diligence (Listy sankcyjne, AML, negatywny PR) + Wideo-rozmowa weryfikacyjna.
- Uprawnienia: Shadow Agent, Deep Search (wgląd w 4-5 poziom relacji), Priorytet w pozycjonowaniu.

**TIER 4: ELITE (Zweryfikowane Finanse) – ULTIMATE TRUST**
- Dla kogo: Korporacje, Deweloperzy, Fundusze VC, Główni Wykonawcy.
- Wymóg: TIER 3 + Financial Proof.
  - Metoda A: Open Banking API (bezpieczny wgląd w saldo/obroty).
  - Metoda B: Audytowany raport finansowy.
- Uprawnienia: Status "Transaction Ready". Użytkownik nie musi udowadniać, że "ma pieniądze" przy negocjacjach. System gwarantuje jego zdolność zakupową/inwestycyjną. Dostęp do największych, ukrytych dealów.

### 1.3. N.O.S. – NETWORK OPERATING SYSTEM (Silnik Relacji)

#### 1.3.1. Double Opt-In & Siła Relacji
- Relacja powstaje tylko przy obustronnej akceptacji.
- Użytkownicy definiują siłę więzi: *Znam / Współpracowałem / Zaufany Partner*.

#### 1.3.2. Drzewo Koneksji (Deep Chain)
- Algorytm grafowy mapujący relacje do **4-5 poziomu głębokości** ("Znajomy znajomego mojego znajomego").
- VIP/ELITE widzą zanonimizowane ścieżki dotarcia do decydentów.

#### 1.3.3. System Prowizyjny (Deal Brokerage)
- **Mechanizm:** Użytkownik dodaje "Bounty" (Prowizję) do zapytania.
- **Podział:** AI automatycznie dzieli prowizję pomiędzy pośredników w łańcuchu relacji, którzy pomogli dotrzeć do celu.
- **My Wallet:** Portfel do gromadzenia i wypłacania zarobionych prowizji.

### 1.4. BUSINESS ENGINE (Silnik Handlowy)

#### 1.4.1. Dual-Mode Publishing (Strategia Publikacji)
Przed publikacją oferty, AI wykonuje **Pre-Flight Check** (Symulację) i daje wybór:
1. **Ścieżka Relacyjna (Warm Path):** Oferta idzie tylko przez sieć zaufanych kontaktów (wymaga prowizji, wysokie zaufanie).
2. **Ścieżka Rynkowa (Market Hit):** Oferta trafia na ogólną giełdę (Cold Outreach, szeroki zasięg).

#### 1.4.2. Intelligent Dashboard (Kokpit)
- **Opportunity Radar:** Wizualizacja kontaktów jako układu słonecznego (Orbity: Gorąca/Ciepła/Zimna) w zależności od dopasowania biznesowego.
- **Auto-Tagging:** AI skanuje znajomych i przypisuje im tagi branżowe (np. #Stal, #SaaS, #Inwestor), eliminując ręczne grupowanie.
- **Action Cards:** Gotowe scenariusze działań (np. "Marek szuka tego, co Ty sprzedajesz – Połącz się").

#### 1.4.3. Secure Comm-Suite (Bezpieczna Komunikacja)
- **Szyfrowane Połączenia A/V:** Wideo i Głos wewnątrz aplikacji (P2P, E2EE).
- **One-Click NDA:** Generowanie umowy o poufności jednym kliknięciem.
- **AI Cultural Bridge:** Tłumacz czasu rzeczywistego korygujący ton wypowiedzi i niuanse kulturowe.

### 1.5. AI LAYER (Autonomiczni Agenci)

#### 1.5.1. Shadow Agent (Tylko VIP/Elite)
Bot działający w tle 24/7. Przeszukuje otwarty internet (TYLKO legalne źródła — patrz Shadow Agent v2.0), znajduje potencjalnych partnerów spełniających kryteria, weryfikuje ich wstępnie i zaprasza do G-BOSS.

#### 1.5.2. AI Matchmaking (Semantic Search)
Wyszukiwanie oparte na rozumieniu kontekstu i problemu (Vector Database), a nie tylko słów kluczowych.

### 1.6. MODEL BIZNESOWY
1. **Subskrypcje (Membership Fees):** Stały, miesięczny przychód od każdego użytkownika.
2. **Transaction Fees:** Procent od wypłacanych prowizji za pośrednictwo (Success Fee).
3. **Verification Fees:** Opłaty za zaawansowane audyty (Tier 4) lub raporty ryzyka (Pay-per-use).

### 1.7. TECH STACK
Aplikacja budowana jako **Secure Progressive Web App (PWA)**.
- **Frontend:** Next.js 14 (React)
- **Backend:** Node.js (NestJS) + Python (AI & Data Science)
- **Identity & Banking:** ID Verification: Onfido/Veriff. Open Banking: Plaid / GoCardless / Nordigen.
- **Database Cluster:** Supabase (PostgreSQL), Neo4j (Graph DB), Pinecone (Vector DB)
- **AI Engine:** OpenAI GPT-4o + LangChain Orchestrator
- **Infrastructure:** AWS / Vercel

### 1.8. ROADMAP
- **Faza 1 (Foundation):** Baza Danych, Rejestracja, Weryfikacja ID (Tier 1), Profile.
- **Faza 2 (Network):** Graf Relacji, Zaproszenia, Messenger.
- **Faza 3 (Business):** Dual-Mode Publishing, Płatności, Weryfikacja Firm (Tier 2).
- **Faza 4 (Trust):** Wideo-weryfikacja (Tier 3), Open Banking (Tier 4), Secure Calls.
- **Faza 5 (AI):** Shadow Agent, Radar Okazji, Cultural Bridge.

---

## 2. PROPOZYCJE GEMMA — NOWE ELEMENTY (ZATWIERDZONE)

### 2.1. DEAL ROOM - "The Vault"

1. **DOCUMENT VAULT** — Bezpieczne miejsce na oferty, umowy, załączniki. Wersjonowanie dokumentów. Kto co widział, kto co pobrał.
2. **AI NEGOTIATION ASSISTANT** — Podsumowuje ustalenia z każdego spotkania. Wykrywa niespójności w negocjacjach. Generuje draft term sheet.
3. **MILESTONE TRACKER** — Status deala: Intro → NDA → Due Diligence → Terms → Deal. Automatyczne przypomnienia.
4. **ESCROW OPTION (V3)** — Dla mniejszych transakcji: bezpieczna płatność.

### 2.2. G-BOSS TRUST SCORE (Koncept — rozwinięty w Sesji 2)

Score 0-100 oparty na: Ukończone transakcje, Pozytywne rekomendacje, Czas na platformie, Kompletność profilu, Response rate, Udane introdukcje. Negatywne: Nieodebrane spotkania, Spory/skargi, Ghost'owanie rozmów.

### 2.3. AI AGENTS HIERARCHY

| Tier | Agenci |
|------|--------|
| MEMBER | SCOUT — Podstawowe wyszukiwanie, filtrowanie |
| PARTNER | TRANSLATOR — Real-time tłumaczenia + cultural context; SCRIBE — Generowanie ofert, emaili, intro messages |
| VIP | SHADOW — Aktywne szukanie opportunities (legal sources); MATCHMAKER — Deep analysis + recommendations; ANALYST — Due diligence reports |
| ELITE | NEGOTIATOR — AI asystent w Deal Room; LEGAL — Draft contracts, NDA, term sheets; ORACLE — Predictive analytics, market insights |

---

## 3. ZATWIERDZONE DECYZJE SESJI 1

| # | Decyzja | Status |
|---|---------|--------|
| 1 | Model: 1-miesiąc FREE trial + 10k Founding Members @ 50% | ✅ ZATWIERDZONE |
| 2 | Shadow Agent: tylko legalne źródła + ochrona przed scrapingiem | ✅ ZATWIERDZONE |
| 3 | Globalna weryfikacja: provider-agnostic (Onfido/Veriff) | ✅ ZATWIERDZONE |
| 4 | MVP Scope: Deep Chain 5 + Deal Room + Reputation = MUST HAVE | ✅ ZATWIERDZONE |
| 5 | Architektura: PEOPLE-FIRST (firmy są atrybutem osoby) | ✅ ZATWIERDZONE |
| 6 | AI Agents: wstępnie zaakceptowana hierarchia | ✅ ZATWIERDZONE |

---

## 4. PEOPLE-FIRST ARCHITECTURE (FUNDAMENTALNA ZMIANA)

**G-BOSS to platforma LUDZI BIZNESU, nie firm. Firmy są atrybutem osoby, nie odwrotnie.**

| STARY MODEL (LinkedIn-like) | NOWY MODEL (G-BOSS) |
|------------------------------|---------------------|
| FIRMA → Pracownik 1, 2, 3 | OSOBA → Rola w Firmie A, Rola w Firmie B, Własna działalność, Inwestor w Firmie C |
| Firma jest CENTRUM | Osoba jest CENTRUM |
| Ludzie są ATRYBUTEM firmy | Firmy są ATRYBUTEM osoby |

### Przewagi People-First:
1. **RELACJE SĄ MIĘDZY LUDŹMI, NIE FIRMAMI** — "Znam Marka, nie znam jego firmy". Ludzie zmieniają firmy, relacje zostają. Jeden człowiek może reprezentować wiele podmiotów.
2. **ACCOUNTABILITY** — Reputacja przypisana do CZŁOWIEKA. Nie możesz "zamknąć firmy i otworzyć nowej" żeby uciec. Trust Score idzie za Tobą przez całe życie zawodowe.
3. **FLEXIBILITY** — CEO może też być Inwestorem i Doradcą. Serial entrepreneur model działa naturalnie.
4. **SIMPLICITY** — Jeden profil do zarządzania. Brak duplikacji. Łatwiejszy onboarding.
5. **UNIQUE VALUE PROPOSITION** — LinkedIn: "Connect with professionals". G-BOSS: "Build relationships with VERIFIED humans".

### Architektura Profilu — Przykład
```
JOHN DOE                                           [VIP ✓]
📍 Warsaw, Poland  │  🌍 English, Polish, German
⭐ Trust Score: 94/100  │  🤝 847 connections

👔 CURRENT ROLES:
  CEO & Founder │ TechCorp Sp. z o.o. │ 🏢 Verified │ 💰 Transaction Ready [ELITE ✓]
  Board Member │ InnovateFund VC │ 🏢 Verified │ Role: Investor
  Advisor │ StartupXYZ │ ⏳ Unverified │ Role: Mentor

🎯 LOOKING FOR: Manufacturing partners in DACH, Series A in SaaS, Export contacts CEE
🏆 23 deals, 15 recommendations, 94% response rate, Pioneer 🏅
```

### Wyszukiwanie People-First
- User szuka "TechCorp" → Wyniki: Lista LUDZI powiązanych z TechCorp (NIE profil firmy)
- User szuka "Investor SaaS Poland" → AI Semantic Search zwraca ludzi z match reason

### Implikacje Techniczne
- **TABELA GŁÓWNA: users** — id, name, email, verification_tier, trust_score
- **TABELA POMOCNICZA: companies** — reference data only (id, name, registry_number, country). NIE MA własnego profilu
- **TABELA ŁĄCZĄCA: user_company_roles** — user_id, company_id, role, verified, can_verify_finances
- **GRAF (Neo4j):** Node = PERSON (nie Company!), Edge = CONNECTED_TO. Company jest PROPERTY osoby
- Wszystkie relacje person-to-person, wszystkie deale person-to-person, Trust Score per person

### Shadow Agent v2.0 — Legal Compliant
**Źródła wewnętrzne:** Cała baza G-BOSS, historie transakcji, graf relacji, oferty/zapytania/Deal Rooms
**Źródła zewnętrzne (legal-only):** Publiczne rejestry firm (KRS, Companies House, SEC), OpenCorporates API, Crunchbase API, News feeds/RSS, publiczne profile firm, dane z konferencji, import przez użytkownika (CSV, vCard)
**ZABRONIONE:** LinkedIn/Facebook/Instagram scraping, dane wymagające logowania, dark web/leaked databases
**Ochrona G-BOSS:** robots.txt, rate limiting, fingerprinting+ban, prawny zakaz w ToS, watermarking danych

### MVP Scope v2.0
**W MVP (MUST HAVE):** 4-Tier system z weryfikacją, Profile OSOBOWE, Deep Chain do poziomu 5, Deal Room, Reputation System, System zaproszeń + kody, 1-miesiąc trial + 10k Founding Members, Szyfrowany messenger, Płatności (Stripe), Podstawowi AI Agents (Scout, Translator, Scribe)
**Idzie do V2:** Shadow Agent (external), A/V calls, AI Cultural Bridge, AI Negotiator, Open Banking (Tier 4), Escrow payments
**Timeline:** MVP 4-5 miesięcy, V2 +3-4 miesiące

---

# SESJA 2: IDENTITY & TRUST ARCHITECTURE

---

## 1. WERYFIKACJA TOŻSAMOŚCI — PROVIDER-AGNOSTIC DESIGN

### 1.1. Decyzja: Onfido vs Veriff — odłożona
Implementacja obu providerów jest niemal identyczna (React/JS SDK, REST API, webhooks, sandbox). Projektujemy ABSTRAKCYJNY INTERFEJS:
```
interface IdentityVerificationProvider {
  createSession(userId): SessionToken
  getVerificationResult(sessionId): VerificationResult
  handleWebhook(payload): void
}
// Implementacja: OnfidoProvider | VeriffProvider
```
Finalny wybór przy implementacji (ceny, negocjacje, aktualne features).

### 1.2. Uproszczony Model Weryfikacji
Kluczowa decyzja: **Jedyna zewnętrzna weryfikacja to ID Verification (Onfido/Veriff).** Reszta = self-declared + community validation.

**ZEWNĘTRZNA WERYFIKACJA (jedyna):** ID Verification (Onfido/Veriff)
**SELF-DECLARED:** Role w firmach, Umiejętności/ekspertyza, Zdolności finansowe, Bio, lokalizacja, języki
**COMMUNITY VALIDATION:** Potwierdzenia ról, Potwierdzenia umiejętności, Potwierdzenia zdolności finansowych (przez deal partners), Rekomendacje ogólne, Oceny z transakcji
**PLATFORM BEHAVIOR:** Response rate, Meeting reliability, Aktywność, Jakość komunikacji
**OPCJONALNE BONUSY:** Video introduction, Social media links, Document upload (bank statement - AI verified), Credit report (premium)

### 1.3. Dodatkowe Opcje Weryfikacji (wszystkie włączone)
- **Social Proof (LinkedIn, Twitter/X):** OAuth connection, Available from MEMBER, Trust Score bonus +1-4 points, Read-only (nie postujemy)
- **Peer Vouching:** 3+ zweryfikowanych użytkowników może "poręczyć" za nowego, ich reputacja powiązana
- **Video Introduction (Tier 3):** 60-sekundowe video intro, AI analizuje spójność, widoczne dla innych
- **Company Email Domain:** Potwierdzenie email @company.com, proste, skuteczne, zero kosztów

---

## 2. TRUST SCORE SYSTEM v3.0 — FINALNA WERSJA

### 2.1. Podział Punktów

| Kategoria | Max pkt | % Total |
|-----------|---------|---------|
| FUNDAMENT | 10 pkt | 10% |
| POTWIERDZENIA | 25 pkt | 25% |
| TRANSAKCJE | 40 pkt | 40% ← NAJWAŻNIEJSZA |
| AKTYWNOŚĆ | 15 pkt | 15% |
| BONUSY | 10 pkt | 10% |
| **TOTAL** | **100 pkt** | **100%** |

### 2.2. Trial Account Restrictions
**Trial NIE MOŻE:** Dawać potwierdzeń (rola, skills, finanse), Pisać rekomendacji, Oceniać transakcji, Oceniać pośredników, Dawać badge'ów komunikacyjnych, Głosować w dispute'ach
**Trial MOŻE:** Przeglądać profile, Wysyłać wiadomości, Uczestniczyć w Deal Room (ale nie zamykać deali), Budować profil, OTRZYMYWAĆ potwierdzenia (ale nie dawać), Przeglądać ścieżkę do upgrade'u
**Trial Score:** "TRIAL" (nie numeryczny), Badge: "Trial Member"
**Po upgrade:** Score startuje od punktów FUNDAMENT. Potwierdzenia otrzymane podczas trial LICZĄ SIĘ.

### 2.3. KATEGORIA 1: FUNDAMENT (max 10 pkt)

**ID VERIFICATION — max 5 pkt:**
- Trial (niezweryfikowany): +0 pkt
- ID Verified (Onfido/Veriff): +5 pkt

**KOMPLETNOŚĆ PROFILU — max 3 pkt:**
- Zdjęcie profilowe: +0.5 pkt
- Bio/opis (min 200 znaków): +0.5 pkt
- Lokalizacja + języki: +0.5 pkt
- Min. 1 rola/firma dodana: +0.5 pkt
- "Looking for" wypełnione: +0.5 pkt
- "Can offer" wypełnione: +0.5 pkt

**STAŻ NA PLATFORMIE — max 2 pkt:**
- < 6 miesięcy: +0 pkt
- 6-12 miesięcy: +0.5 pkt
- 1-2 lata: +1 pkt
- 2-3 lata: +1.5 pkt
- 3+ lata: +2 pkt

**KARY (max -10 pkt):** Niekompletny profil 90+ dni: -1, Fałszywe zdjęcie: -3, Brak logowania 180+ dni: -2, ID verification wygasła/cofnięta: -5. Minimum kategorii: 0 pkt.

### 2.4. KATEGORIA 2: POTWIERDZENIA (max 25 pkt)

**2.4.1. Potwierdzenie Ról w Firmach — max 10 pkt**
PRÓG STARTOWY: Min 5 potwierdzeń aby liczyć.

| Liczba potwierdzeń | Punkty |
|-------------------|--------|
| 0-4 | +0 pkt |
| 5-7 | +2 pkt |
| 8-12 | +4 pkt |
| 13-18 | +6 pkt |
| 19-24 | +8 pkt |
| 25+ | +10 pkt |

Mnożniki jakości potwierdzającego: Score <30: ×0.5, Score 30-50: ×0.75, Score 50-70: ×1.0, Score 70-85: ×1.25, Score 85+: ×1.5
Mnożniki kontekstu: "Znam tę osobę": ×0.75, "Współpracowałem": ×1.0, "Mogę potwierdzić rolę": ×1.25

**2.4.2. Potwierdzenie Umiejętności — max 5 pkt**
PRÓG: Min 5 potwierdzeń per skill.

| Potwierdzeń per skill | Punkty |
|----------------------|--------|
| 0-4 | +0 pkt |
| 5-9 | +0.5 pkt |
| 10-19 | +1 pkt |
| 20+ | +1.5 pkt |

LIMIT: Max 5 pkt (potrzebujesz 3-4 skills z 20+ potwierdzeniami).

**2.4.3. Potwierdzenie Zdolności Finansowej — max 5 pkt**
PRÓG: Min 5 potwierdzeń od deal partners.

| Źródło | Punkty |
|--------|--------|
| 0-4 peer confirmations | +0 pkt |
| 5-9 peer confirmations | +1 pkt |
| 10-19 peer confirmations | +2 pkt |
| 20+ peer confirmations | +3 pkt |
| + Bank statement uploaded + AI verified | +2 pkt bonus |

LIMIT: Max 5 pkt łącznie.

**2.4.4. Ogólne Rekomendacje — max 5 pkt**
PRÓG: Min 5 rekomendacji.

| Liczba rekomendacji | Punkty |
|--------------------|--------|
| 0-4 | +0 pkt |
| 5-9 | +1 pkt |
| 10-19 | +2 pkt |
| 20-34 | +3 pkt |
| 35-49 | +4 pkt |
| 50+ | +5 pkt |

BONUS: Rekomendacja od usera z score 80+ = ×1.5

**KARY (max -25 pkt):** Fałszywe potwierdzenie: -5, Wzajemna adoracja (ring): -3 per osoba, Fake confirmation attempt: -5, Ban potwierdzanego: -3. Minimum: 0 pkt.

### 2.5. KATEGORIA 3: TRANSAKCJE (max 40 pkt)

**3.1. Zamknięte Deale — max 20 pkt**
PRÓG: Min 3 deale.

| Liczba dealów | Punkty |
|--------------|--------|
| 0-2 | +0 pkt |
| 3-5 | +4 pkt |
| 6-10 | +8 pkt |
| 11-20 | +12 pkt |
| 21-35 | +16 pkt |
| 36+ | +20 pkt |

**3.2. Wartość Dealów — max 8 pkt**

| Średnia wartość | Punkty |
|----------------|--------|
| <€10k | +0 pkt |
| €10k-50k | +2 pkt |
| €50k-200k | +4 pkt |
| €200k-500k | +6 pkt |
| >€500k | +8 pkt |

**3.3. Oceny z Transakcji — max 8 pkt**
WYMÓG: Min 5 ocen.

| Średnia ocena | Punkty |
|--------------|--------|
| <3.0 | +0 pkt |
| 3.0-3.5 | +2 pkt |
| 3.5-4.0 | +4 pkt |
| 4.0-4.5 | +6 pkt |
| 4.5-5.0 | +8 pkt |

**3.4. Udane Pośrednictwa — max 4 pkt**
PRÓG: Min 3 udane introdukcje.

| Liczba introdukcji | Punkty |
|-------------------|--------|
| 0-2 | +0 pkt |
| 3-5 | +1 pkt |
| 6-10 | +2 pkt |
| 11-25 | +3 pkt |
| 26+ | +4 pkt |

**KARY (max -40 pkt):** Deal anulowany z winy: -3, Negatywna ocena (1-2★): -4, Dispute przegrany: -8, Dispute w toku: -2 (tymczasowe), No-show Deal Room meeting: -2, Fałszywe deklarowanie wartości: -5. Minimum: 0 pkt.

### 2.6. KATEGORIA 4: AKTYWNOŚĆ (max 15 pkt)

**4.1. Response Rate — max 5 pkt** (WYMÓG: Min 20 wiadomości)

| Response rate (48h) | Punkty |
|--------------------|--------|
| <60% | +0 pkt |
| 60-74% | +1 pkt |
| 75-84% | +2 pkt |
| 85-94% | +3 pkt |
| 95-98% | +4 pkt |
| 99-100% | +5 pkt |

**4.2. Meeting Reliability — max 4 pkt** (WYMÓG: Min 10 spotkań)

| % spotkań odbyłych | Punkty |
|--------------------|--------|
| <80% | +0 pkt |
| 80-89% | +1 pkt |
| 90-94% | +2 pkt |
| 95-99% | +3 pkt |
| 100% | +4 pkt |

**4.3. Aktywność 90d — max 3 pkt**

| Dni aktywne | Punkty |
|------------|--------|
| <5 | +0 pkt |
| 5-14 | +1 pkt |
| 15-29 | +2 pkt |
| 30+ | +3 pkt |

**4.4. Jakość Komunikacji (badges) — max 3 pkt** (WYMÓG: Min 10 feedbacków)
- "Professional communication" (80%+ pozytywnych): +1 pkt
- "Fast responder" (95%+ odpowiedzi <24h): +1 pkt
- "Helpful & informative" (80%+ pozytywnych): +1 pkt

**KARY (max -15 pkt):** No-show spotkanie: -2, Ghosting >7 dni: -1, Spam (potwierdzone): -3, Nieuprzejma komunikacja: -2, Brak aktywności 90+ dni: -2. Minimum: 0 pkt.

### 2.7. KATEGORIA 5: BONUSY (max 10 pkt)

**Stałe bonusy (permanentne):** Pioneer (first 1,000): +3, Founding Member (first 10,000): +2, Early Adopter (first 50,000): +1
**Bonusy za tier:** Member: +0, Partner: +1, VIP: +2, Elite: +3
**Bonusy osiągnięć:** Video Introduction: +1, Social media connected: +0.5, First deal closed: +0.5, 100 connections: +0.5, 5+ successful intros: +0.5
**BRAK KAR W TEJ KATEGORII.**

### 2.8. System Kar — Category-Based
Kary odejmowane TYLKO z kategorii do której należą. Kategoria może być wyzerowana ale NIE wpływa na inne.
**Przykład:** User 63/100 przegrywa dispute (-8 z TRANSAKCJI): Fundament 8, Potwierdzenia 15, Transakcje 17 (25-8), Aktywność 10, Bonusy 5 = TOTAL 55/100.

### 2.9. System Odzyskiwania Punktów
**ZASADA:** 1 punkt ujemny = 5 pozytywnych akcji + OBOWIĄZKOWE wyjaśnienie.
Wyjaśnienie widoczne w historii (tier-based). Recovery TYLKO w kategorii kary.
**Qualifying actions per kategoria:**
- FUNDAMENT: complete profile=1, add social=1, upload video=2, maintain active 30d=1
- POTWIERDZENIA: receive role confirm=0.5, receive skill=0.5, receive recommendation=0.5, give accurate confirm=1
- TRANSAKCJE: close deal positive=1, receive 5★=1, successful intro=1, Deal Room milestone on time=0.5
- AKTYWNOŚĆ: 7 consecutive days=1, respond all <24h (7-day streak)=1, attend all meetings (5 in row)=1, "helpful" feedback=0.5

### 2.10. Anti-Gaming Measures
**Limity:** Max 10 potwierdzeń/miesiąc do DANIA, Max 5 od tego samego usera, 30-dniowy mutual block, Nowe konto (<30 dni) max 3
**AI Fraud Detection:** Wykrywanie kółek, flagowanie wzorców, analiza sieci, weryfikacja firm
**Konsekwencje:** 1st: -5 + warning, 2nd: -10 + 30-day ban, 3rd: account review + suspension
**Powiązanie reputacji:** Potwierdzenie oszusta: -3, Ban potwierdzanego: -5

### 2.11. Badge System

| Zakres | Badge | Opis |
|--------|-------|------|
| 0-19 | NEWCOMER | Just getting started |
| 20-39 | BRONZE | Building reputation |
| 40-59 | SILVER | Active member |
| 60-79 | GOLD | Trusted member |
| 80-94 | PLATINUM | Highly trusted |
| 95-100 | DIAMOND | Elite performer |

**Realistyczna ścieżka do DIAMOND (95+):** Fundament 10/10, Potwierdzenia 23/25, Transakcje 38/40, Aktywność 14/15, Bonusy 10/10. Wymaga lat i dziesiątek dealów.

**Special badges:** Pioneer, Founding, Connector (10+ intros), Deal Maker (20+ deals), Top Rated (4.8+ min 10), Global (5+ countries), Rising Star (+30 in 90d), Verified Plus

### 2.12. Widoczność Score — Tier-Based
- **Trial:** Badge only, "Verified"/"Trusted" label, member since. NIE: score, breakdown, historia
- **Member:** Badge + score (67/100), ogólny breakdown, dealów count, response rate, aktywne kary (tak/nie)
- **Partner:** + szczegółowy breakdown, potwierdzeń count, średnia ocena, lista kar (typ, data)
- **VIP:** + historia 90 dni, kary z wyjaśnieniami, recovery progress, kto potwierdził role
- **Elite:** + pełna historia all-time, wszystkie wyjaśnienia, transaction capacity, red flags, AI risk assessment. PEŁNA TRANSPARENTNOŚĆ

### 2.13. System Ocen Transakcji
Po zamknięciu dealu obie strony oceniają: Overall 1-5★, Detailed: Communication, Reliability, Professionalism, Deal terms honored. Transaction details: value range, type. Written review (optional, public). "Would you work again?" Yes/Maybe/No.

### 2.14. Ocena Pośrednika
Obie strony oceniają: Was intro valuable? Yes/Somewhat/No. Quality 1-5★. Did deal close? Yes/No but valuable/No.
Scoring: intro→closed deal: +1, both 5/5: +0.5 bonus, "not valuable": -0.5, pattern bad intros: warning+review.

### 2.15. Historia Punktacji
Pełna historia per kategoria z datami, akcjami, punktami i saldem. Wyjaśnienia kar widoczne. Recovery progress trackowany.

---

## 3. ZATWIERDZONE DECYZJE SESJI 2

| # | Decyzja | Status |
|---|---------|--------|
| 1 | Provider weryfikacji: provider-agnostic (Onfido/Veriff) | ✅ |
| 2 | Uproszczony model: tylko ID verification zewnętrzne, reszta = community | ✅ |
| 3 | Trust Score v3.0: 5 kategorii (10/25/40/15/10) | ✅ |
| 4 | Wysokie progi (min 5 confirmations dla punktów) | ✅ |
| 5 | Kary per kategoria + recovery (5:1 + wyjaśnienie) | ✅ |
| 6 | Trial = zero wpływu na scoring | ✅ |
| 7 | Widoczność tier-based | ✅ |
| 8 | Badge progi: 0-19/20-39/40-59/60-79/80-94/95-100 | ✅ |
| 9 | Limity potwierdzeń: 10/mo, 30-day mutual block | ✅ |
| 10 | Dodatkowe opcje weryfikacji: wszystkie | ✅ |

---

# SESJA 3: USER JOURNEYS & UX FLOWS

---

## 1. LANDING PAGE
- Hero Section: Value proposition "The Fortress of Trust & Trade"
- Founding Members counter: "Founding Members: 6,153 / 10,000"
- CTA: "Join the Club" / "Start Free Trial"
- Features showcase, Social proof / testimonials, Pricing preview

## 2. REGISTRATION & ONBOARDING (4-step flow)

### STEP 1: CREATE ACCOUNT
- Full name, Business email, Password (min 8 chars, 1 uppercase, 1 number)
- "How did you hear about us?" dropdown (Invitation, LinkedIn, Google, Conference, News, Other)
- Optional invitation code (validates against existing member, shows inviter's badge)
- Terms of Service + Privacy Policy checkbox
- "I understand G-BOSS requires ID verification" checkbox
- Social login options: LinkedIn, Google, Apple
- After submit → Email verification (link expires in 24h, resend after 60s)

### STEP 2: ID VERIFICATION
- Explanation why verification is needed ("G-BOSS is built on trust")
- Security assurances (encrypted, bank-grade, GDPR compliant, ID images deleted after verification)
- What you'll need: Valid ID (Passport, ID Card, Driver License) + Selfie
- Takes 3-5 minutes
- Process: Country selection → Document type → Document capture (camera/upload) → Liveness check (face scan, head turn) → Processing → Success
- On success: +5 Trust Score points for Identity Verification
- Option: "Skip for now - Continue as Trial" (limited features)

### STEP 3: PROFILE SETUP WIZARD (5 sub-steps)

**3.1 Basic Info:** Photo upload (professional headshot), First/Last name (pre-filled from ID), Location (city, country), Languages spoken

**3.2 Your Role:** Title (e.g. CEO & Founder), Company name, Industry (dropdown), Company size (1-10, 11-50, 51-200, 201-1000, 1000+). Can add multiple roles. Roles shown as "Self-declared" until confirmed.

**3.3 Your Expertise:** Select areas (max 10), Categories: Popular in industry, Business, Leadership + custom. Skills shown as "Self-declared" until confirmed.

**3.4 What You're Looking For:** Business categories (multi-select): Partners, Clients, Suppliers, Investors, Advisors, Distributors, Technology Partners, Other. Geographic focus (multi-select). Deal size range: <€10k, €10k-50k, €50k-200k, €200k-1M, €1M+. Free text.

**3.5 What You Can Offer:** Categories (multi-select): Products, Services, Investment, Expertise, Distribution, Technology, Manufacturing, Other. Industries served. Transaction capacity (self-declared). Free text.

### STEP 4: WELCOME & FIRST-TIME USER EXPERIENCE
**Guided Tour (6 steps):** Dashboard overview, Search & Discovery, Deep Chain visualization, Deal Room preview, Trust Score explanation, Upgrade path
**Quick Wins Checklist:** Complete profile 100%, Connect with 5 people, Get first role confirmation, Explore search, Set notification preferences
**Activation Missions:** "Connect with 3 in your industry", "Request a role confirmation", "Explore a Deal Room template"

## 3. CORE USER JOURNEYS

### Journey 1: Search & Connect
1. User searches by name, company, or headline
2. Results: avatar, name, headline, company, badge, trust badge, connection degree
3. "Find Path" button → Deep Chain visualization
4. Send connection request with optional message
5. Recipient accepts/declines (silent decline — sender NOT notified)
6. On accept: both notified, connection visible, synced to Neo4j

### Journey 2: Request & Receive Confirmations
1. Visit connected profile → "Request Confirmation"
2. Select type (Role, Skill), choose connections, add message
3. Recipient confirms with context: "I know" ×0.75 / "Worked together" ×1.0 / "Can confirm role" ×1.25
4. Optional note visible on profile
5. Warning: "Your reputation is linked to this confirmation"
6. Trust Score updated. Progress: "Confirmations: 1/5 (need 4 more for points)"

### Journey 3: Deep Chain Introduction (Chain Flow)
1. Find target → see connection degree and path
2. View path visualization (intermediaries with Trust Badges, path strength, estimated success rate)
3. Alternative paths shown (shortest, strongest, alternative)
4. Request introduction: message, optional bounty (€ amount, trigger: meeting/deal room/deal close)
5. Bounty split shown (equal among active intermediaries)
6. First intermediary receives: initiator profile, message, bounty details
7. Options: Decline / Forward (endorsement: neutral/recommend/strongly vouch) / Message initiator first
8. Chain continues through intermediaries
9. Target receives warm introduction with all endorsements
10. Target: Decline / Accept & Connect / Schedule Meeting
11. Success: bounty distributed, connections created, intro credits awarded

### Journey 4: Deal Room Flow
1. From conversation → "Create Deal Room"
2. Setup: Deal name, participants, deal type, estimated value, NDA requirement
3. NDA signing (if required): template selection, preview, e-sign
4. Stages: INTRO → NDA → DISCOVERY → PROPOSAL → AGREEMENT → CLOSED
5. In-room: chat, document upload, proposals, milestones
6. Close: WON/LOST/CANCELLED, deal value, mandatory ratings
7. Ratings: Overall 1-5, Communication, Reliability, Professionalism, Deal terms honored
8. "Would you work again?" Yes/Maybe/No
9. Introducer ratings (if applicable)

## 4. KEY SCREENS

### 4.1. Dashboard
Stats overview (connections, deals, trust score, bounties earned), Action cards (AI suggestions, pending requests), Active deals summary, Network growth visualization, Recent activity feed

### 4.2. Profile (own + others)
Photo, name, headline, location, languages, Trust Score badge + score (tier-based), Current roles (confirmation status), Expertise tags (confirmation counts), "Looking for" / "Can offer", Recommendations, Connection degree, Action buttons: Connect, Message, Request Confirmation, Find Path

### 4.3. Messages
Conversation list with unread counts, Real-time messaging, Message requests (non-connections)
**Messenger Preferences (VIP/ELITE only):** Bezpośredni znajomi ZAWSZE mogą pisać (nie można wyłączyć). Min tier dla innych (Anyone → Elite only → None). WYJĄTEK: Odpowiedzi na publiczne oferty = bez blokady. Chain Flow requests: min Trust Score.

### 4.4. Deal Room
Stage indicator, Participants panel with roles, Chat window (real-time), Documents tab (upload, download, version history), Proposals tab (submit, accept, reject, counter), NDA section, Close deal button (in AGREEMENT stage)

### 4.5. Trust Score View
Overall score + badge, Progress bar to next badge, Breakdown by 5 categories, "Ways to improve" suggestions, History (tier-based depth), Penalty recovery progress

### 4.6. Chain Flow Status
Active requests with progress visualization, Completed/Declined/Expired, Chain progress: [YOU] → [INTERMEDIARY] → [???] → [TARGET], Time elapsed, bounty details

### 4.7. Settings & Preferences
Account (email, password, 2FA), Security, Notifications (email/push/in-app per category), Privacy, Messaging preferences (VIP/ELITE), Subscription (current plan, billing, upgrade), **Wallet & Bounties** (balance, earnings history, payout settings, statistics), Connected Apps (LinkedIn, Google, Twitter/X), Language, Help & Support, Danger Zone (deactivate, delete account)

### 4.8. Notifications Center
Grouped by: Today, Yesterday, This Week. Types: Connection, Message, Deal Room, Chain Flow, Trust Score, Account, AI Suggestions. Each: icon, description, timestamp, action button. Mark as read, mark all as read.

### 4.9. Notification Preferences
Per category (Connections, Messages, Chain Flow, Deal Rooms, Trust Score, Account, AI Suggestions): Email toggle, Push toggle, In-app toggle

## 5. TRIAL → PAID CONVERSION
Strategic upgrade prompts at feature gates, Trial limitations clearly shown, Pricing page with tier comparison, Founding Members urgency ("Only X spots left!")

## 6. TIER UPGRADE JOURNEYS
Upgrade path visualization, Feature comparison table, Immediate upgrade with pro-rata credit, Downgrade from next billing period

## 7. POŚREDNICY W DEAL ROOM
Dodani jako "Introducers", BEZ dostępu do szczegółów (chat, dokumenty, wartość). Szczegóły TYLKO gdy OBIE strony wyrażą zgodę → wtedy dodani jako participants. Jeśli nie → tylko w metadanych. Bounty wypłacane niezależnie od dostępu.

---

## 8. ZATWIERDZONE DECYZJE SESJI 3

| # | Element | Status |
|---|---------|--------|
| 1 | Landing Page z Founding Members counter | ✅ |
| 2 | 4-step Registration & Onboarding flow | ✅ |
| 3 | 5-step Profile Setup Wizard | ✅ |
| 4 | First-Time User Experience (guided tour + quick wins) | ✅ |
| 5 | 4 Core User Journeys | ✅ |
| 6 | Key Screens (Dashboard, Profile, Messages, Deal Room, Trust Score, Chain Flow, Settings, Notifications) | ✅ |
| 7 | Messenger Preferences dla VIP/ELITE | ✅ |
| 8 | Notification system (email/push/in-app per category) | ✅ |
| 9 | Wallet & Bounties screen | ✅ |
| 10 | Trial → Paid conversion flow | ✅ |
| 11 | Pośrednicy w Deal Room (bez dostępu, bounty niezależne) | ✅ |

---

# SESJA 4: DEEP CHAIN & NETWORK SYSTEM

---

## 1. DEEP CHAIN LEVELS PER TIER

| Tier | Poziomy | Co widzi user |
|------|---------|---------------|
| TRIAL | 0 | Tylko 1st degree. Brak Deep Chain, brak Chain Flow. "Upgrade to see connection paths" |
| MEMBER | 2 | 1st + 2nd degree. Chain Flow do 2 kroków. You → [1] → Target |
| PARTNER | 3 | 1st-3rd degree. Chain Flow do 3 kroków. You → [1] → [2] → Target |
| VIP | 4 | 1st-4th degree. Chain Flow do 4 kroków. You → [1] → [2] → [3] → Target |
| ELITE | 5 | 1st-5th degree. Chain Flow do 5 kroków + AI Path Optimization + Multiple path suggestions |

## 2. CHAIN FLOW — KLUCZOWE ZASADY
1. Każdy krok idzie TYLKO do bezpośredniego znajomego
2. Pośrednik widzi tylko swoją perspektywę (nie całą ścieżkę)
3. System sugeruje kolejną osobę, ale pośrednik może wybrać inną
4. Target widzi pełny chain dopiero na końcu
5. Pośrednicy bez akcji = skipped, bez bounty
6. **TARGET ≠ POŚREDNIK** — target NIE bierze bounty. Pośrednikami są TYLKO osoby MIĘDZY inicjatorem a targetem.

Przykład: John → [Anna → Marcus] → Klaus. John=Initiator, Anna+Marcus=Pośrednicy (bounty), Klaus=Target (bez bounty).

## 3. CHAIN FLOW — COMPLETE FLOW
1. John szuka Klausa → System znajduje ścieżki przez Neo4j
2. System prezentuje opcje → Ścieżka/Wiele ścieżek/Brak
3. Jeśli brak → "Nie można dotrzeć" (lub Cold Deal)
4. Wysłanie do 1st degree (Anna) + sugestia kolejnej osoby (Marcus)
5. Anna otrzymuje request z sugestią
6. Anna decyduje: FORWARD do sugestii / FORWARD do INNEJ osoby (system sprawdza) / DECLINE / TIMEOUT
7. Następny krok w chain (powtórz)
8. Dotarcie do Targetu → Klaus widzi pełny chain + endorsements
9. Klaus: ACCEPT / DECLINE / MESSAGE FIRST
10. SUCCESS → Bounties paid, Chain recorded

## 4. CHAIN FLOW TIMEOUT LOGIC
- **FAZA 1 (0-48h):** Czekamy na odpowiedź
- **FAZA 2 (48-72h):** Reminder + system szuka alt paths
- **FAZA 3 (po 72h):** Jeśli alt path → proponujemy initiatorowi. Jeśli nie → auto-forward bez voucha.
- **Skipped pośrednik:** "Unresponsive", brak bounty, wpływ na przyszłe sugestie

## 5. DECLINE HANDLING
Powody: "Nie znam nikogo" (alt path, brak penalty), "Nie chcę rekomendować" (alt path, prywatność), "Nie mam czasu" (alt path, mały penalty), "Target nie przyjmuje intro" (bonus za info), "Inny powód".
Po odmowie: system NATYCHMIAST szuka alternatywnej ścieżki.

## 6. MULTIPLE PATH OPTIONS
- **RECOMMENDED:** Najlepsza kombinacja długości i siły
- **SHORTEST:** Najkrótsza (może słabszy score)
- **STRONGEST:** Dłuższa ale mocniejsza
- **ALTERNATIVE:** Inne osoby, inna branża

Path scoring: trust_score, helpfulness, response_rate, tier, connection strength, successful_intros, recency. Elite: więcej opcji + AI recommendations.

## 7. BOUNTY/COMMISSION SYSTEM — PEŁNA SPECYFIKACJA

### 7.1. Zasady Podstawowe
1. Ofertujący ustala typ: OPCJA A: Stała kwota / OPCJA B: Procent od wartości (MVP: tylko stała kwota)
2. Minimum: 1% szacowanej wartości transakcji
3. Podział bazowy: Równy między aktywnych pośredników
4. Negocjacje: Każdy pośrednik może proponować stawkę z uzasadnieniem
5. Finalizacja: Przy zamknięciu Deal Room obie strony akceptują

### 7.2. Bounty Setup Flow
Estimated deal value → Bounty type (Fixed/Percentage) → Minimum enforcement (1%) → Recommended range (1-3%) → Trigger (Meeting/Deal Room/Deal Close) → Estimated split preview

### 7.3. Bounty Negotiation by Intermediaries
Przy forwardowaniu: propozycja prowizji z uzasadnieniem. Propozycje widoczne przy zamknięciu. To jest PROPOZYCJA — finalne warunki przy zamknięciu.

### 7.4. Final Bounty Negotiation (At Deal Close)
Final deal value shown, chain participants z base share i proposals. Options: Accept proposal / Counter-offer / Keep equal split / Reduce total pool. Both parties must approve. Brak zgody → bazowy równy podział.

### 7.5. Bounty Rules Summary
**Setup:** Kwota LUB procent, min 1%, sugerowane 1-3%, trigger: Meeting/Deal Room/Deal Close
**Podział:** Równy między aktywnych. Skipped=0%, Declined=0%.
**Negocjacje:** Propozycje widoczne przy zamknięciu. Obie strony muszą zaakceptować.
**Specjalne pozycje:** Pierwszy i ostatni pośrednik mają większą siłę negocjacyjną.
**Wypłata:** Po spełnieniu warunku. G-BOSS pobiera 10% fee. Reszta do portfeli pośredników.
**Przykład:** Deal €100k, Bounty 2%=€2,000, Chain 3 osoby, G-BOSS fee €200, do podziału €1,800, per person €600.

## 8. NEO4J GRAPH DATABASE SCHEMA
- **Node: User** — id, trust_score, tier, helpfulness, response_rate
- **Relationship: CONNECTED_TO** — since, strength, successful_intros
- **Relationship: INTRODUCED** — via_chain, led_to_deal, bounty

## 9. POSTGRESQL SCHEMA FOR CHAIN FLOWS
- **chain_flows** — main chain request data
- **chain_flow_steps** — each step in the chain
- **chain_flow_bounties** — bounty tracking per person

## 10. NETWORK VISUALIZATION
Network stats (connections per degree), Interactive graph/orbit view, Breakdown by industry and location, Reach calculation

---

## 11. ZATWIERDZONE DECYZJE SESJI 4

| # | Element | Status |
|---|---------|--------|
| 1 | Deep Chain levels per tier (0/2/3/4/5+AI) | ✅ |
| 2 | Chain Flow step-by-step logic | ✅ |
| 3 | Timeout & skip (48h + 72h) | ✅ |
| 4 | Decline handling with alt paths | ✅ |
| 5 | Multiple path suggestions | ✅ |
| 6 | TARGET ≠ POŚREDNIK | ✅ |
| 7 | Bounty system (setup, split, negotiation, G-BOSS 10% fee) | ✅ |
| 8 | Neo4j graph schema | ✅ |
| 9 | PostgreSQL chain_flows schema | ✅ |
| 10 | Network visualization | ✅ |

---

# SESJA 5: DEAL ROOM DEEP DIVE

---

## 1. DEAL ROOM PRINCIPLES
1. **IMMUTABLE HISTORY** — Każda akcja zapisana, niemożliwa do usunięcia. Audit trail = podstawa dispute resolution.
2. **BILATERAL CONSENT** — Kluczowe akcje wymagają zgody OBU stron (stage change, add participant, close deal, share docs).
3. **PROGRESSIVE DISCLOSURE** — Im dalej w deal, tym więcej info się odsłania.
4. **AI AS ASSISTANT, NOT ACTOR** — AI pomaga, sugeruje, analizuje, ALE nigdy nie podejmuje decyzji.
5. **EXIT IS ALWAYS POSSIBLE** — Można wyjść na każdym etapie, ale historia + rating pozostają.

## 2. SMART STAGES SYSTEM (6 etapów)

### Stage 1: INTRO
- Trigger: Deal Room created (from Chain Flow, Direct, lub Offer)
- Duration: Max 7 dni (potem auto-archive warning)
- Actions: Participants join, initial message exchange, view public profiles, Continue or Exit
- Exit here: No rating impact (grace period)

### Stage 2: NDA (opcjonalny)
- Trigger: Either party requests OR auto (high-value deals)
- Duration: Max 14 dni na podpisanie
- Actions: Select NDA template (or upload custom), review terms, E-sign (both parties), NDA stored immutably
- OPCJONALNY — skip jeśli obie strony zgodzą się

### Stage 3: DISCOVERY
- Trigger: After NDA signed OR after mutual skip
- Duration: Unlimited (inactivity warnings po 30 dniach)
- Actions: Share documents (secure, tracked), Q&A in chat, request specific info, AI document analysis
- Sub-stages (Partner+): Information Request, Q&A Session, Site Visit/Demo

### Stage 4: PROPOSAL
- Trigger: Either party submits formal proposal
- Duration: Max 30 dni per round (extendable)
- Actions: Submit offer (structured form + free text), counter-offer, track versions (diff view), AI offer analysis
- Sub-stages: Initial Offer, Counter-Offer, Negotiation Round(s), Final Terms

### Stage 5: AGREEMENT
- Trigger: Both parties accept proposal terms
- Actions: Generate contract draft, Due Diligence checklist (VIP/Elite), legal review notes, E-signature, AI contract review
- Sub-stages (VIP/Elite): Due Diligence, Contract Draft, Legal Review, Signing

### Stage 6: CLOSED
- Trigger: Contract signed + confirmation from both parties
- Sub-states: CLOSED_WON / CLOSED_LOST / CLOSED_CANCELLED
- MANDATORY: Both parties rate each other + rate introducers
- Deal value recorded, Bounty distribution triggered, Archive (read-only), Dispute window: 30 days

### Stage Change Logic
- INTRO → NDA: Either requests, other accepts/skips
- INTRO → DISCOVERY: Both agree skip NDA
- NDA → DISCOVERY: Both sign NDA
- DISCOVERY → PROPOSAL: Either submits proposal
- PROPOSAL → AGREEMENT: Both accept final terms
- AGREEMENT → CLOSED: Both e-sign + confirm
- ANY → EXIT: Unilateral
- ANY → DISPUTE: Either files
- ANY → PAUSE: Both agree (max 90 days)

## 3. DEAL ROOM CREATION SOURCES

| Source | Trial | Member | Partner | VIP | Elite |
|--------|-------|--------|---------|-----|-------|
| Chain Flow | ❌ | ✅ | ✅ | ✅ | ✅ |
| Direct (connected) | ❌ | ✅ | ✅ | ✅ | ✅ |
| Public Offer | ❌ | ✅ | ✅ | ✅ | ✅ |
| Cold Deal | ❌ | €9.99 | €9.99 | FREE | FREE |

Cold Deal Tier Matrix: Member→Member only, Partner→Member+Partner, VIP→M+P+VIP, Elite→All. Wymaga: Category match + Target acceptance.

## 4. NDA SYSTEM
- NDA opcjonalne, "Smart NDA" z rekomendacjami per deal value
- Każdy płatny tier może wgrywać własne NDA
- Trial: może przeglądać/tworzyć drafty, NIE MOŻE podpisywać
- Built-in templates: Standard Mutual, Unilateral, Industry-specific
- Smart NDA: >€10k recommended, >€50k strongly, >€100k skip requires reason
- E-signature (legally binding EU/US/UK): Timestamp + IP + device, PDF generated + stored immutably

## 5. ELITE VAULT (Elite + Elite only) — V2
- Zero-Knowledge Architecture (E2EE)
- G-BOSS nie ma dostępu do treści (technicznie niemożliwe)
- VAULT CODES (Shamir's Secret Sharing)
- 10GB storage w cenie
- Utrata kodu = utrata dostępu (no recovery)

## 6. STORAGE & RETENTION

**Base Storage:** Standard 1GB, Elite+Elite (Vault) 10GB
**Retention included:** 12 months after close

**Storage Upgrades (one-time per Deal Room):**

| Upgrade | Cena |
|---------|------|
| +5GB | €9.99 |
| +10GB | €14.99 |
| +25GB | €29.99 |
| +50GB | €49.99 |
| +100GB | €79.99 |

**Retention Extensions (after 12 months):**

| Okres | Standard | Elite Vault |
|-------|----------|-------------|
| +12 miesięcy | €4.99 | €19.99 |
| +24 miesiące | €7.99 | €34.99 |
| +60 miesięcy | €14.99 | €69.99 |
| Lifetime | €49.99 | €199.99 |

60-day warning before expiry, 30-day grace period.

## 7. MULTI-PARTY DEAL ROOMS
**Role:** CREATOR/HOST (pełne uprawnienia), PRINCIPAL (strona transakcji, min 2, bez limitu), TEAM MEMBER (pracownik Principala), INTRODUCER (pośrednik z Chain Flow), OBSERVER (read-only)
**Decision Making:** Consensus voting, ALL Principals must approve key actions.

## 8. DOCUMENT MANAGEMENT
**Full support:** PDF, Images (JPG, PNG, WEBP), Plain text (TXT, CSV)
**Preview-only:** Office (DOCX, XLSX, PPTX)
**Link-only (tracked clicks):** Google Docs/Sheets/Slides, Notion, Video links
**Security:** Watermarking (invisible + optional visible "CONFIDENTIAL - [User Name]"), Per-document access control (view/download/none), Time-limited access (auto-expire), Full audit trail (every view, download, print attempt logged)

## 9. RATINGS AT CLOSE
**MANDATORY:** Overall 1-5★, Sub-ratings: Communication, Reliability, Fairness. Would work again: Yes/Maybe/No. Optional: Written feedback + Public recommendation.
**Introducer Ratings:** Helpfulness 1-5, Quality of introduction.
**Timing:** 14-day window, simultaneous reveal (prevent retaliation).

## 10. COLD DEAL SYSTEM

| Tier | Per Cold Deal | 5-pack | 10-pack | Monthly Limit | Can Target |
|------|-------------|--------|---------|---------------|------------|
| Trial | N/A | N/A | N/A | 0 | - |
| Member | €9.99 | €39.99 | €69.99 | 20 | Member only |
| Partner | €9.99 | €39.99 | €69.99 | 50 | Member, Partner |
| VIP | FREE | - | - | 100 | M, P, VIP |
| Elite | FREE | - | - | Unlimited | All tiers |

Anti-spam: 5 pending max, cooldowns after declines.

## 11. PAYMENT & BOUNTY
- User-to-user bounty: Off-platform with proof required
- G-BOSS Fee (10% of bounty): Paid through portal (Stripe)
- Deal cannot close as WON without G-BOSS fee payment
- No-bounty deals (direct, no introducers): No G-BOSS fee
- Auto-invoicing with VAT handling

## 12. DISPUTE RESOLUTION
- 3-step: File → Response → Mediation/Panel
- €50 dispute fee (refunded if won)
- Community panel (Elite members, Trust 90+)
- 30-day window

## 13. AI IN DEAL ROOM — TIER MATRIX

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Chat summary (24h) | ❌ | ✅ | ✅ | ✅ | ✅ |
| Full conversation summary | ❌ | ❌ | ✅ | ✅ | ✅ |
| Document summary | ❌ | ✅ | ✅ | ✅ | ✅ |
| Key terms extraction | ❌ | ❌ | ✅ | ✅ | ✅ |
| Reply suggestions | ❌ | ✅ | ✅ | ✅ | ✅ |
| Translation (real-time) | ❌ | ❌ | ✅ | ✅ | ✅ |
| Red flag detection | ❌ | ❌ | ❌ | ✅ | ✅ |
| Offer analysis | ❌ | ❌ | ❌ | ✅ | ✅ |
| Contract clause analysis | ❌ | ❌ | ❌ | ❌ | ✅ |
| AI Negotiator (full agent) | ❌ | ❌ | ❌ | ❌ | ✅ |
| Risk assessment | ❌ | ❌ | ❌ | ✅ | ✅ |
| Win probability | ❌ | ❌ | ❌ | ❌ | ✅ |

## 14. BUSINESS CATEGORIES
- 3-level hierarchy (Industry → Sector → Niche)
- ~15-20 main categories, ~500-800 specific niches
- Users select "Offering" and "Seeking" categories
- Per-category Cold Deal availability toggle
- Required for Cold Deal matching

## 15. TRIAL RESTRICTIONS (Deal Room)
Trial NIE MOŻE: Uczestniczyć w Deal Rooms / być zaproszonym, Podpisywać NDA, Być pośrednikiem w Chain Flow, Używać Cold Deal, Korzystać z AI Agents.

---

## 16. ZATWIERDZONE DECYZJE SESJI 5

| # | Element | Status |
|---|---------|--------|
| 1 | 6-stage Smart System | ✅ |
| 2 | NDA opcjonalne z Smart NDA | ✅ |
| 3 | Każdy płatny tier może wgrywać NDA | ✅ |
| 4 | Elite Vault (E2EE, Shamir's) | ✅ |
| 5 | Multi-party z 5 rolami | ✅ |
| 6 | Storage 1GB/10GB, upgrades | ✅ |
| 7 | Retention 12mo, extensions | ✅ |
| 8 | Cold Deal €9.99 M/P, FREE VIP/E | ✅ |
| 9 | Cold Deal tier hierarchy | ✅ |
| 10 | Mandatory ratings, simultaneous reveal | ✅ |
| 11 | Dispute resolution (3-step, €50) | ✅ |
| 12 | AI tier-gated features | ✅ |
| 13 | Business categories 3-level | ✅ |
| 14 | G-BOSS Fee 10%, no fee for no-bounty | ✅ |

---

# SESJA 6: AI AGENTS SPECIFICATION

---

## 1. AI AGENTS ECOSYSTEM

| Agent | Funkcja | MVP | Full |
|-------|---------|-----|------|
| Scout | Search optimization, discovery | ✅ Full | ✅ |
| Translator | Real-time translation | ⚠️ Basic | ✅ |
| Scribe | Summaries, notes, action items | ✅ Full | ✅ |
| Shadow Agent | Background research, analysis | ⚠️ Basic | ✅ |
| Negotiator | Offer analysis, suggestions | ❌ V2 only | ✅ |
| Matchmaker | Automated matching algorithm | ⚠️ Basic | ✅ |

## 2. AI TECHNOLOGY STACK
- **Primary LLM:** GPT-4o (complex) + GPT-4o-mini (simple, high volume). Future: Claude 3.5 Sonnet (fallback)
- **Orchestration:** LangChain + LangGraph + Custom middleware (rate limiting & caching)
- **Vector Database:** Pinecone + text-embedding-3-small
- **Caching:** Redis (response caching), Semantic caching, Batch processing

## 3. AI SCOUT — Search & Discovery

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Basic search | ✅ | ✅ | ✅ | ✅ | ✅ |
| AI search suggestions | ❌ | ✅ | ✅ | ✅ | ✅ |
| Natural language search | ❌ | ✅ | ✅ | ✅ | ✅ |
| Smart filters | ❌ | ⚠️ | ✅ | ✅ | ✅ |
| Saved search alerts | ❌ | 3 | 10 | 25 | Unlimited |
| "Similar to X" search | ❌ | ❌ | ✅ | ✅ | ✅ |
| AI recommendations | ❌ | ❌ | ⚠️ | ✅ | ✅ |
| Deep analysis mode | ❌ | ❌ | ❌ | ⚠️ | ✅ |
| API access | ❌ | ❌ | ❌ | ❌ | ✅ |

Natural language parsing: "I need a reliable PCB manufacturer in Eastern Europe" → AI extracts parameters.
Results ranked by relevance, trust score, fit + "Why this matches".
AI Recommendations: "People you should meet", "Opportunities for you", "Expand your network", "Trending in your industry", "Similar to your recent deal".
Saved search alerts: immediately/daily/weekly, in-app/email.
System prompt: Professional B2B, respects privacy, never exposes private data, considers tier restrictions, highlights Deep Chain.

## 4. AI TRANSLATOR

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Profile translation | ❌ | ❌ | ✅ | ✅ | ✅ |
| Message translation | ❌ | ❌ | ✅ | ✅ | ✅ |
| Document translation | ❌ | ❌ | ⚠️ | ✅ | ✅ |
| Real-time chat translate | ❌ | ❌ | ❌ | ✅ | ✅ |
| Cultural context tips | ❌ | ❌ | ❌ | ✅ | ✅ |
| Business terminology | ❌ | ❌ | ✅ | ✅ | ✅ |
| Formal/informal toggle | ❌ | ❌ | ❌ | ✅ | ✅ |
| Translation memory | ❌ | ❌ | ❌ | ❌ | ✅ |

Supported languages (MVP): EN, DE, FR, ES, IT, PL, NL, PT, RU, ZH, JA, KO, AR, TR, HI (15).
Per-message translate button + auto-translate option. "Compose in their language" (write EN, send DE with preview).
Formal/informal toggle (Sie vs Du). Cultural context tips (VIP+). Both original and translated stored.

## 5. AI SCRIBE

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Chat summary (24h) | ❌ | ✅ | ✅ | ✅ | ✅ |
| Full conversation summary | ❌ | ❌ | ✅ | ✅ | ✅ |
| Document summary | ❌ | ✅ | ✅ | ✅ | ✅ |
| Key terms extraction | ❌ | ❌ | ✅ | ✅ | ✅ |
| Action items extraction | ❌ | ❌ | ✅ | ✅ | ✅ |
| Red flag detection | ❌ | ❌ | ❌ | ✅ | ✅ |
| Contract clause analysis | ❌ | ❌ | ❌ | ❌ | ✅ |
| Reply suggestions | ❌ | ✅ | ✅ | ✅ | ✅ |

## 6. AI SHADOW AGENT (VIP/Elite only)
Features: Profile insights & company research (public + G-BOSS data), Deal preparation briefs, Network analysis (Elite), Risk assessment (Elite).
**ETHICAL:** Only public + G-BOSS data. No scraping, no private data.
Data sources: G-BOSS internal, public registries (KRS, Companies House, SEC), OpenCorporates API, Crunchbase API, News feeds/RSS, public conference data.

## 7. AI NEGOTIATOR (V2 only, Elite)
Offer analysis vs market benchmarks, Counter-offer generation, Real-time negotiation coaching, Win probability prediction, Market price comparison.

## 8. AI MATCHMAKER
Weekly matches: Member 3, Partner 5, VIP 10, Elite Unlimited.
Matching factors: Category overlap (offering↔seeking), geographic proximity, deal size compatibility, trust score, network overlap, activity level, response rate, successful deal history.
Match explanations & compatibility scores. Personalized conversation starters. V2: Instant match requests (VIP/Elite), Custom criteria (Elite).

## 9. AI COST ANALYSIS

| Tier | AI Cost/mo | Subscription | Margin |
|------|-----------|-------------|--------|
| Member | ~$0.44 | €14.50-€29 | 97-98.5% |
| Partner | ~$1.58 | €39.50-€79 | 96-98% |
| VIP | ~$5.62 | €99.50-€199 | 94.4-97.2% |
| Elite | ~$23.00 | €249.50-€499 | 90.8-95.4% |

All tiers >90% gross margin. With optimizations, costs reducible 4-5x.

## 10. RATE LIMITING (per hour)

| Action | Member | Partner | VIP | Elite |
|--------|--------|---------|-----|-------|
| AI searches | 20/hr | 40/hr | 100/hr | 500/hr |
| Chat summaries | 5/hr | 10/hr | 20/hr | 50/hr |
| Document summaries | 3/hr | 5/hr | 10/hr | 30/hr |
| Translations | 20/hr | 50/hr | 100/hr | 500/hr |

4-level abuse prevention with automatic detection.

## 11. DATABASE SCHEMA — AI
ai_usage_log, ai_rate_limits, ai_cache, search_alerts, matchmaker_matches, matchmaker_preferences, ai_generated_content, translation_memory

## 12. MVP vs V2 SPLIT
**MVP:** Scout Full, Translator Basic, Scribe Full, Shadow Basic (VIP/Elite), Matchmaker Basic, Negotiator ❌
**V2:** Translator real-time+cultural+memory, Shadow network analysis+competitor, Matchmaker instant+custom, Negotiator full

---

## 13. ZATWIERDZONE DECYZJE SESJI 6

| # | Element | Status |
|---|---------|--------|
| 1 | 6 AI Agents defined | ✅ |
| 2 | System prompts created | ✅ |
| 3 | Tier availability matrix | ✅ |
| 4 | Cost analysis: >90% margin | ✅ |
| 5 | Rate limiting per tier | ✅ |
| 6 | Tech: GPT-4o + GPT-4o-mini + LangChain + Pinecone | ✅ |
| 7 | MVP vs V2 split | ✅ |
| 8 | DB schema additions (8 tables) | ✅ |
| 9 | Brak minimalnej opłaty za zamknięcie dealu | ✅ |
| 10 | Shadow Agent: only public + G-BOSS data | ✅ |

---

# SESJA 7: MONETIZATION & BUSINESS MODEL

---

## 1. FINALNE PRICING

### Monthly Pricing

| Tier | Full Price | Founding (50% off) | Post-Founding Loyalty (20% off forever) |
|------|-----------|--------------------|-----------------------------------------|
| Trial | FREE (30d) | - | - |
| Member | €29/mo | €14.50/mo | €23.20/mo |
| Partner | €79/mo | €39.50/mo | €63.20/mo |
| VIP | €199/mo | €99.50/mo | €159.20/mo |
| Elite | €499/mo | €249.50/mo | €399.20/mo |

### Annual Pricing (15% discount)

| Tier | Full Annual | Founding Annual | Loyalty Annual |
|------|-----------|----------------|----------------|
| Member | €295.80/yr (€24.65/mo) | €147.90/yr (€12.33/mo) | €236.64/yr (€19.72/mo) |
| Partner | €805.80/yr (€67.15/mo) | €402.90/yr (€33.58/mo) | €644.64/yr (€53.72/mo) |
| VIP | €2,029.80/yr (€169.15/mo) | €1,014.90/yr (€84.58/mo) | €1,623.84/yr (€135.32/mo) |
| Elite | €5,089.80/yr (€424.15/mo) | €2,544.90/yr (€212.08/mo) | €4,071.84/yr (€339.32/mo) |

Pricing logic: Annual = Monthly × 12 × 0.85. Founding = Full × 0.50. Loyalty = Full × 0.80. Discounts stack.

### Multi-Currency Pricing

| Tier | EUR | USD | GBP | PLN |
|------|-----|-----|-----|-----|
| Member | €29 | $32 | £25 | 129 zł |
| Partner | €79 | $86 | £69 | 349 zł |
| VIP | €199 | $219 | £175 | 879 zł |
| Elite | €499 | $549 | £439 | 2199 zł |

Base currency: EUR. Fixed "nice" prices, updated quarterly. User sees preferred/detected currency. Invoice: charged currency + EUR equivalent. Stripe handles conversion.

## 2. FOUNDING MEMBERS PROGRAM
- First 1,000: PIONEER badge + 50% off 12mo + early access + direct feedback + Pioneer-only events
- 1,001-10,000: FOUNDING MEMBER badge + 50% off 12mo + beta access
- 10,001+: Standard pricing, no special badges

**Timing:** Counter starts at launch. Counts FIRST PAID SUBSCRIPTION (not Trial). Number locked at conversion. Cancel+return keeps original number.
**Transition after 12mo:** Month 11 warning email. Month 12 auto-switch to 20% Loyalty (forever). Badge permanent. Upsell annual in transition email.
**Public Counter:** Landing page, Pricing, Trial dashboard, Upgrade modals. Shows: Pioneer spots (SOLD OUT >1000), Founding remaining, progress bar.

## 3. TRIAL → PAID CONVERSION
Standard: Pays current price (Founding if <10k users).
**Network Builder Bonus:** 50+ connections during Trial = 25% off first month (stacks). Progress tracking in Trial dashboard.
**Email sequence:** Day 1, 7, 14, 21, 25, 28, 30, 31 (expired + re-engagement).

## 4. UPGRADE & DOWNGRADE
- **Upgrade:** Immediate, pro-rata credit
- **Downgrade:** Next billing period (no refund)
- **Cancellation:** End of period + 30-day read-only
- **Pause:** After 3 months active, max 3 months

## 5. ENTERPRISE / MULTI-SEAT
Minimum: 5 Elite licenses. Pricing: individually negotiated.

| Licenses | Base Discount | + Annual Bonus | Effective |
|----------|--------------|----------------|-----------|
| 5-9 | 10% | +15% | ~25% |
| 10-24 | 15% | +15% | ~30% |
| 25-49 | 20% | +15% | ~35% |
| 50-99 | 25% | +15% | ~40% |
| 100+ | 30%+ | +15% | Custom |

Perks: Dedicated AM, Priority support (<4h), Custom onboarding, Admin dashboard, Usage analytics, Single invoice/PO, Custom NDA templates, SSO (25+ seats), API access, Quarterly business reviews.
MVP: "Contact Sales" only. Admin dashboard + SSO → V2.

## 6. REFERRAL PROGRAM
Referrer: 1 free month per conversion (max 12/year). Alternative: €20 credit if limit reached.
Referee: 25% off first month. Stacks with Founding/other discounts.

## 7. REVENUE STREAMS
1. Subscriptions (~70-80%) — Member to Elite
2. Transaction Fees (~10-15%) — G-BOSS Fee: 10% of bounty
3. Cold Deal Fees (~5-10%) — €9.99/deal M/P; 5-pack €39.99, 10-pack €69.99
4. Storage & Retention Add-Ons (~3-5%)

## 8. UNIT ECONOMICS

| Metric | Value | Benchmark |
|--------|-------|-----------|
| ARPU (monthly) | €55-90 | €20-50 |
| CAC | ~€50 | €100-300 |
| LTV | ~€2,800 | €500-2,000 |
| LTV:CAC | 56:1 | 3:1 |
| CAC Payback | ~1 month | 12 months |
| Gross Margin | ~85% | 70-80% |

## 9. GO-TO-MARKET STRATEGY

| Phase | Timing | Market | Target |
|-------|--------|--------|--------|
| Phase 1 | Month 1 | Poland | 500 Trial, 100 paying, first 50 Pioneers |
| Phase 2 | Month 2-3 | DACH + CEE | Germany, Austria, Switzerland, Czech, Slovakia, Hungary |
| Phase 3 | Month 4-6 | Western Europe | UK, Netherlands, Belgium, France, Spain, Italy, Nordics |
| Phase 4 | Month 7+ | Global | North America, Asia-Pacific, Middle East |

## 10. GROWTH MILESTONES

| Month | Users | MRR | ARR | Key Milestone |
|-------|-------|-----|-----|---------------|
| 1 | 100 | €5k | €60k | Poland launch |
| 3 | 500 | €25k | €300k | Pioneer badges sold out |
| 6 | 2,000 | €100k | €1.2M | DACH expansion |
| 12 | 5,000 | €275k | €3.3M | First €1M deals volume |
| 18 | 10,000 | €550k | €6.6M | Founding slots full |
| 24 | 20,000 | €1.4M | €16.8M | Series A ready |

## 11. DATABASE SCHEMA — MONETIZATION
Tables: subscription_plans, user_subscriptions, subscription_history, founding_members, founding_counter, network_builder_challenges, referral_codes, referrals, referral_rewards, payment_transactions, invoices, currency_pricing, enterprise_inquiries, deal_room_storage_purchases, deal_room_retention_extensions, gboss_fee_payments

---

## 12. ZATWIERDZONE DECYZJE SESJI 7

| # | Decyzja | Status |
|---|---------|--------|
| 1 | Annual discount: 15% | ✅ |
| 2 | Founding post-12mo: 20% loyalty forever | ✅ |
| 3 | Enterprise: 5+ Elite, individual negotiation | ✅ |
| 4 | Trial bonus: 25% off IF 50+ connections | ✅ |
| 5 | Downgrade: Next billing period | ✅ |
| 6 | Geography: Poland first, then Global | ✅ |
| 7 | Currencies: EUR, USD, GBP, PLN | ✅ |
| 8 | Referral: 1 free month (max 12/yr) + €20 fallback | ✅ |
| 9 | Cancellation: End of period + 30-day read-only | ✅ |
| 10 | Pause: After 3 months, max 3 months | ✅ |

---

# SESJA 8: LEGAL & COMPLIANCE FRAMEWORK

---

## 1. LEGAL ENTITY
- **Company:** G-BOSS sp. z o.o. (Poland)
- **Forma:** Spółka z ograniczoną odpowiedzialnością
- **Governing Law:** Polish law + GDPR/RODO
- **Jurisdiction:** Warsaw courts
- **Dispute Resolution:** Mediation first → then litigation
- **VAT EU:** PL[NIP]
- **Kapitał:** Min. 5,000 PLN
- **Required registrations:** KRS, NIP, REGON, VAT EU, ZUS, UODO notification, Business bank account

## 2. GDPR/RODO COMPLIANCE
G-BOSS as DATA CONTROLLER (Administrator Danych).

### Data Categories & Legal Basis

| Data Category | Legal Basis | Retention |
|--------------|-------------|-----------|
| Name, email, phone | Contract (Art. 6.1.b) | Account lifetime |
| Company info | Contract (Art. 6.1.b) | Account lifetime |
| ID verification | Contract (Art. 6.1.b) | 5 years post-close |
| Photo/avatar | Consent (Art. 6.1.a) | Account lifetime |
| Bio, skills, categories | Contract (Art. 6.1.b) | Account lifetime |
| Preferences | Consent (Art. 6.1.a) | Account lifetime |
| Deal Rooms | Contract (Art. 6.1.b) | 7 years (accounting) |
| Messages | Contract (Art. 6.1.b) | Deal Room lifetime |
| Documents | Contract (Art. 6.1.b) | Per retention plan |
| Payment data | Legal obligation (6.1.c) | 7 years |
| Login history | Legitimate interest (6.1.f) | 2 years |
| Activity logs | Legitimate interest (6.1.f) | 1 year |
| AI interactions | Contract (Art. 6.1.b) | 90 days |
| Email prefs | Consent (Art. 6.1.a) | Until withdrawn |
| Analytics | Legitimate interest (6.1.f) | 26 months |

### Data Subject Rights

| Right | Implementation | Timeframe |
|-------|---------------|-----------|
| Access (Art. 15) | Dashboard "My Data", Export JSON/CSV | Instant / 24h full |
| Rectification (16) | Edit profile, support ticket for locked | Instant / 5 business days |
| Erasure (17) | "Delete Account" button, some retained (legal) | 30 days |
| Restriction (18) | Support ticket, account "frozen" | 5 business days |
| Portability (20) | Export JSON/CSV, machine-readable | 24 hours |
| Objection (21) | Unsubscribe links, AI opt-out | Instant |
| No Automated Decisions (22) | AI disclosure, human review available | 5 business days |

### Sub-Processors

| Processor | Service | Location | DPA |
|-----------|---------|----------|-----|
| Stripe | Payments | US (EU) | Required |
| AWS | Cloud hosting | EU (Frankfurt) | Required |
| Vercel | Frontend | US (EU edge) | Required |
| OpenAI | AI processing | US | Required |
| Onfido/Veriff | ID verification | UK/EU | Required |
| Pinecone | Vector DB | US | Required |
| SendGrid/Postmark | Email | US | Required |
| Neo4j Aura | Graph DB | EU | Required |
| Supabase | Database | EU | Required |

All US processors: EU SCCs or DPF certification.

## 3. DATA RETENTION

### Post-Account Deletion

| Data Type | Retention | Reason |
|-----------|----------|--------|
| Basic identity | 30 days | Account recovery |
| Full profile | Immediate deletion | Not needed |
| Transaction records | 7 years | Polish tax law |
| Deal Room content | Per retention plan (12mo default) | Legal evidence |
| ID verification docs | 5 years | AML compliance |
| Signed NDAs | 10 years | Contract validity |
| Dispute records | 7 years | Legal protection |
| Security logs | 2 years | Security audit |

### Auto-Delete Schedules

| Data Type | Auto-Delete After |
|-----------|------------------|
| Failed login attempts | 90 days |
| Session tokens | 7 days (inactive) |
| AI conversation logs | 90 days |
| Search history | 12 months |
| Notification history | 6 months |
| Analytics events | 26 months |
| Email delivery logs | 30 days |
| Temporary files | 24 hours |
| Expired Deal Rooms | 30 days after expiry |
| Unverified accounts | 7 days |
| Incomplete registrations | 48 hours |

### Special Cases
- **Legal Hold:** Litigation pending → deletion suspended
- **Elite Vault:** Deletion = cryptographic key destruction
- **Founding Member:** Badge/number retained permanently (anonymized)
- **Ratings:** Anonymized on deletion ("Former Member rated...")

## 4. TERMS OF SERVICE (20 sections)
1. Definitions, 2. General, 3. Registration & Verification (18+, one account, fraud=termination), 4. Tiers & Subscriptions, 5. Payments (auto-renewal, 30-day price notice), 6. User Obligations, 7. Prohibited Content (only illegal — liberal), 8. Deal Rooms, 9. Chain Flow & Bounty (platform provider, not broker), 10. Trust Score, 11. AI Features (tool not advisor, no guarantees), 12. IP, 13. Privacy, 14. Disclaimers, 15. Indemnification, 16. Dispute Resolution (mediation → Polish courts), 17. Termination, 18. Modifications, 19. General, 20. Contact
Languages: Polish (primary/legal), English.

## 5. PRIVACY POLICY (13 sections)
1. Introduction & Controller, 2. Data Collected, 3. How Used, 4. Legal Bases, 5. Sharing & Third Parties, 6. International Transfers, 7. Retention, 8. Rights (GDPR), 9. Cookies, 10. AI Processing, 11. Children (18+), 12. Changes, 13. Contact & DPO

## 6. COOKIE POLICY
1. **Necessary** (always): Session, auth, security, CSRF
2. **Functional** (consent): Language, preferences, UI
3. **Analytics** (consent): GA, Vercel Analytics, Hotjar
4. **Marketing** (consent): LinkedIn Insight, Google Ads, retargeting
Consent banner: "Accept All" / "Reject All" / "Customize"

## 7. ACCEPTABLE USE POLICY
**Prohibited:** Fraud, money laundering, illegal goods, child exploitation, terrorism, harassment, platform manipulation, scraping.
**Explicitly ALLOWED:** Crypto (with licenses), Gambling, Adult entertainment, Tobacco/alcohol, Political, Religious, Any legal business.
**Enforcement:** Warning → Restriction → Suspension → Permanent ban.

## 8. NDA TEMPLATES
Standard Mutual, Unilateral, Industry-Specific (Tech, Finance, Manufacturing, Services).
Disclaimer: "not legal advice."

## 9. G-BOSS FEE — LEGAL OPTIONS
Status: Confirm with legal counsel. Options: Platform Service Fee, Transaction Success Fee, Technology License Fee.
ToS: G-BOSS as platform provider, not broker. No guarantee, no responsibility for user conduct, no fiduciary duty.

## 10. DISPUTE RESOLUTION
1. **User-to-User:** File → Response → Mediation/Panel. €50 fee (refunded if won). Community panel (Elite, Trust 90+). 30-day window.
2. **User-vs-Platform:** Mediation first (mandatory) → Polish courts (Warsaw). EU consumer rights preserved. ODR link required.

## 11. USER REQUIREMENTS
Age: 18+. Prohibited: Only illegal. Allowed: Legal regulated industries.

## 12. DATABASE SCHEMA — LEGAL
Tables: user_consents, data_subject_requests, legal_documents, user_agreement_history, account_deletion_requests, data_retention_log, disputes, content_moderation_log, verification_records, sub_processors
Views: pending_data_requests, user_consent_status, disputes_dashboard

---

# SESJA 9: TECHNICAL ARCHITECTURE

---

## 1. FINALNE DECYZJE TECHNOLOGICZNE

| Decyzja | Wybór | Uzasadnienie |
|---------|-------|-------------|
| Hosting | MIX: Vercel (Frontend) + Supabase (Backend) + AWS S3/SES + Neo4j Aura | Managed services |
| Real-time | Supabase Realtime | Built-in |
| Mobile | PWA on MVP → React Native in V2 | B2B desktop-heavy |
| Monitoring | Sentry (errors) + Datadog (APM/metrics) | Best-in-class |
| CI/CD | GitHub Actions | Standard |
| Search | PostgreSQL FTS on MVP → Elasticsearch in V2 | FTS do ~100k users |

## 2. HIGH-LEVEL ARCHITECTURE

```
CLOUDFLARE (WAF + CDN + DDoS + Bot Management)
        │
        ├── VERCEL EDGE (Frontend - Next.js 14, region: fra1 Frankfurt)
        ├── VERCEL EDGE (API Routes)
        └── VERCEL EDGE (Middleware - auth, geo, rate-limit)
                │
        ┌───────┼───────┐
        │       │       │
   SUPABASE  NESTJS   PYTHON AI
   ├─Postgres  (API)   SERVICE
   ├─Auth       │      (AWS Lambda)
   ├─Realtime   │         │
   └─Storage    │         │
        │       │         │
   ┌────┼───────┼─────────┼────┐
   │    │       │         │    │
  Neo4j Redis  Pinecone  AWS  Stripe
  Aura  Cache  Vector DB  S3   Payments
                          SES
                          KMS
```

## 3. INFRASTRUCTURE COMPONENTS

**Environments:** Development (local), Staging (staging.g-boss.com), Production (g-boss.com)

**Cloudflare:** WAF, DDoS, CDN, Bot Management. SSL: full_strict, min TLS 1.2.

**Vercel:** Next.js 14, primary fra1 (Frankfurt EU), edge: iad1, sfo1, sin1. Edge Functions, Image Optimization, ISR, Middleware.

**Supabase (Pro plan, eu-central-1):**
- PostgreSQL 15: uuid-ossp, pgcrypto, pg_trgm, unaccent
- Auth: email, Google, LinkedIn, Microsoft. MFA enabled. Session 7d.
- Realtime: deal_room:{id}, user:{id}:notifications, chain_flow:{id}
- Storage: avatars (public, 5MB), documents (private, 50MB), vault (private, encrypted)

**Neo4j Aura (Professional, eu):** Deep Chain pathfinding.
**Redis (AWS ElastiCache, eu-central-1):** Session cache, rate limiting, AI cache, Trust Score cache.
**Pinecone (Starter → Standard):** Semantic search. Indexes: user_profiles, business_categories.
**AWS:** S3 (documents, vault), SES (email), KMS (encryption), Lambda (Python AI).
**Stripe:** Payments, subscriptions, webhooks.
**Onfido/Veriff:** ID verification (provider-agnostic).

## 4. MONOREPO STRUCTURE

```
g-boss/
├── .github/workflows/          # CI/CD (ci.yml, deploy-staging.yml, deploy-production.yml, security-scan.yml)
├── apps/
│   ├── web/                    # Next.js 14 Frontend
│   │   ├── src/
│   │   │   ├── app/            # App Router
│   │   │   │   ├── (auth)/     # Login, Register, Verify, Forgot Password
│   │   │   │   ├── (dashboard)/ # Protected pages
│   │   │   │   │   ├── dashboard/, profile/, network/, deal-rooms/, chain-flow/
│   │   │   │   │   ├── matches/, settings/, notifications/
│   │   │   │   ├── (public)/   # Landing, Pricing, About, Legal
│   │   │   │   └── api/        # Next.js API routes (thin layer)
│   │   │   ├── components/     # ui/ (shadcn), layout/, auth/, profile/, network/, deal-room/, chain-flow/, ai/, common/
│   │   │   ├── hooks/          # useAuth, useUser, useSubscription, useDealRoom, useChainFlow, useConnections, useRealtime, useAI, useNotifications
│   │   │   ├── lib/            # supabase/, api/, utils/, constants
│   │   │   ├── stores/         # Zustand: authStore, notificationStore, uiStore
│   │   │   ├── types/          # user, deal-room, chain-flow, subscription, api
│   │   │   └── styles/
│   ├── api/                    # NestJS Backend
│   │   ├── src/modules/        # auth/, users/, subscriptions/, connections/, trust-score/, chain-flow/, deal-rooms/, ai/, notifications/, verification/, legal/, admin/, webhooks/
│   │   ├── src/common/         # decorators/, filters/, interceptors/, pipes/, middleware/
│   │   ├── src/database/       # supabase.module, neo4j.module
│   └── ai-service/             # Python FastAPI + LangChain
│       ├── src/agents/         # scout, translator, scribe, shadow, matchmaker
│       ├── src/services/       # openai_service, pinecone_service, langchain_service
├── packages/
│   ├── shared-types/           # TypeScript types
│   ├── shared-utils/           # Validation, formatting, constants
│   └── ui-kit/                 # Design system (future)
├── infrastructure/
│   ├── terraform/              # IaC (dev/staging/production, modules: aws/neo4j/monitoring)
│   ├── docker/                 # Dockerfile.api, Dockerfile.ai, docker-compose.yml
│   └── scripts/                # setup-dev.sh, deploy.sh, db-migrate.sh
├── database/
│   ├── migrations/             # 001-007 SQL migration files
│   ├── seeds/                  # categories, subscription_plans, legal_documents
│   ├── neo4j/                  # constraints.cypher, indexes.cypher
│   └── rls-policies/           # Per-table RLS policies
├── docs/                       # architecture/, api/ (openapi.yaml), runbooks/, adr/
├── turbo.json, pnpm-workspace.yaml, .env.example
```

## 5. SECURITY ARCHITECTURE
- All inputs validated on backend
- Parameterized queries only
- RLS on ALL Supabase tables (30+)
- CORS: whitelist production domains
- CSP headers
- Rate limiting all public endpoints
- JWT: access 15min, refresh 7d
- Password: Argon2id
- Login rate limit: 5/15min
- Email verification required
- AWS KMS for vault keys
- Cloudflare WAF + Bot Management

## 6. ERROR HANDLING
```json
{ "error": { "code": "E1001", "message": "Human readable", "details": {} } }
```
Ranges: 1xxx Auth, 2xxx Permission, 3xxx Resource, 4xxx Validation, 5xxx Rate limit, 6xxx Payment, 9xxx Server.

## 7. DATABASE SCHEMA — CONSOLIDATED (60+ tables)

**Extensions:** uuid-ossp, pgcrypto, pg_trgm, unaccent

**Enums:** subscription_tier, subscription_status, billing_period, currency_code, verification_status, verification_provider, connection_status, chain_flow_status, chain_step_status, bounty_trigger, deal_room_stage, deal_room_status, participant_role, document_type, proposal_status, decision_type, vote_value, confirmation_type, penalty_category, cold_deal_status, notification_type, consent_type, data_request_type, data_request_status, ai_agent_type

**Users & Auth:** users, user_profiles, user_roles, user_subscriptions, user_consents, verification_records
**Trust & Reputation:** trust_score_components, trust_score_history, confirmations, recommendations, penalties
**Network:** connections, chain_flows, chain_flow_steps, bounty_obligations
**Deal Rooms:** deal_rooms, deal_room_participants, deal_room_messages, deal_room_documents, deal_room_proposals, deal_room_ratings, deal_room_closures, deal_room_decisions, deal_room_disputes, vault_access_codes, vault_access_log
**Business:** business_categories, user_business_categories, cold_deal_requests, cold_deal_pricing, cold_deal_purchases, user_cold_deal_credits
**Monetization:** subscription_plans, founding_members, founding_counter, network_builder_challenges, referral_codes, referrals, referral_rewards, payment_transactions, invoices, currency_pricing, enterprise_inquiries, deal_room_storage_purchases, deal_room_retention_extensions, gboss_fee_payments
**AI:** ai_usage_log, ai_rate_limits, ai_cache, search_alerts, matchmaker_matches, matchmaker_preferences, ai_generated_content, translation_memory
**Legal:** legal_documents, user_agreement_history, data_subject_requests, account_deletion_requests, data_retention_log, disputes, content_moderation_log, sub_processors
**Notifications:** notifications, notification_preferences
**Neo4j:** User nodes, Company nodes, CONNECTED_TO relationships, WORKS_AT relationships

## 8. SESSION 9 EXTENSIONS
1. Szczegółowa specyfikacja API (Auth, Users, Deal Rooms, Chain Flow, AI) z request/response
2. Complete RLS Policies dla 30+ tabel
3. Extended TypeScript type definitions
4. 6 Sequence Diagrams: User Registration, Chain Flow, Deal Room Lifecycle, Subscription & Payment, Identity Verification, AI Scout Search
5. Pełny plan migracji (8 migration files + seed data + rollback + Neo4j migration)

---

# SESJA 10: MVP SPECIFICATION & IMPLEMENTATION BRIEF

---

## 1. PRODUCT VISION
G-BOSS redefiniuje platformę B2B poprzez: Model "Ekskluzywnego Klubu", Zero-Ghost Policy, People-First, Trust-Based (transakcje), AI-Powered.

## 2. MVP SUCCESS METRICS (6 months post-launch)

| Kategoria | Metryka | Cel |
|-----------|---------|-----|
| Users | Registered users | 2,000 |
| Users | Paying subscribers | 500 |
| Users | Trial → Paid conversion | 50% |
| Revenue | MRR | €100k |
| Revenue | ARPU | €50 |
| Engagement | Connections made | 5,000 |
| Engagement | Deal Rooms created | 500 |
| Engagement | Chain Flows completed | 100 |
| Engagement | Deals closed (WON) | 50 |
| Quality | Average deal rating | 4.5+ |
| Quality | Churn rate | <2% |
| Quality | Page load time | <1s |
| Quality | Uptime | 99.9% |

## 3. MVP TIMELINE (20 weeks / 5 months)

| Phase | Weeks | Focus |
|-------|-------|-------|
| Phase 1: FOUNDATION | 1-4 | Auth, Subscriptions, Profiles, Infrastructure |
| Phase 2: NETWORK | 5-8 | Connections, Search, Trust Score, Notifications |
| Phase 3: DEAL ROOMS | 9-12 | Deal Room Core, Messaging, Documents, NDA |
| Phase 4: CHAIN FLOW & AI | 13-16 | Deep Chain, Chain Flow, AI Scout, AI Scribe |
| Phase 5: POLISH & LAUNCH | 17-20 | Cold Deals, Ratings, Testing, Performance, Soft Launch (Poland) |

## 4. MVP SCOPE — IN
- Email/password + OAuth (Google, LinkedIn, Microsoft) registration & login
- Email verification, Password reset, MFA (TOTP), Session management
- Profile creation & editing, Avatar upload, Business categories, Profile completeness tracking
- 4 subscription tiers + 30-day free trial + Stripe Checkout & Customer Portal
- Monthly & annual billing, 4 currencies (EUR, USD, GBP, PLN), Founding Members program (50% off)
- Upgrade/downgrade/cancel
- Connections: send/accept/decline, list management, mutual connections, block
- User search (name, company, headline), filters (country, category, tier), AI Scout basic search
- Trust Score calculation (5 categories), Badge display (NEWCOMER → DIAMOND), Tier-based visibility
- Role/skill confirmations, Recommendations
- Deep Chain path finding (Neo4j), Tier-based depth limits (2-5 levels), Multiple path suggestions
- Chain Flow: initiate, forward/vouch/decline, timeout handling, basic bounty (fixed amount), G-BOSS Fee (10%)
- Deal Rooms: create from Chain Flow/Direct/Cold Deal, 6 stages, multi-party, real-time messaging, documents (1GB), NDA templates, proposals, consensus voting, close deal, ratings (simultaneous reveal)
- Cold Deals (€9.99 for Member/Partner, free for VIP/Elite)
- AI Scout (semantic search), AI Scribe (conversation summaries)
- In-app + email notifications, Notification preferences
- Terms of Service, Privacy Policy, Cookie consent, GDPR data export/deletion
- Responsive web (desktop + mobile), PWA support, English + Polish

## 5. MVP SCOPE — OUT (Post-MVP / V2)
- Onfido/Veriff ID verification (MVP: manual via support)
- Elite Vault (E2EE, Shamir's)
- AI Translator full, AI Shadow Agent, AI Negotiator, AI Matchmaker weekly matches
- React Native mobile apps, Push notifications
- Enterprise features (multi-seat, SSO, API access, dedicated AM)
- Storage upgrades, Retention extensions, Cold Deal packs, Percent-based bounties
- German language, Multi-region deployment
- Admin dashboard, Business metrics, User behavior analytics
- Referral program, Network Builder Challenge

## 6. USER PERSONAS

**Persona 1: Tomasz Kowalski** — Business Development Manager, Warsaw, Mid-size software house (50 employees), Partner tier (€79/mo). Uses Chain Flow for warm introductions to CTOs in German manufacturing. €500 bounty for meetings.

**Persona 2: Anna Nowak** — CEO & Co-founder, Kraków, AI startup (Series A), VIP tier (€199/mo). Uses Trust Score to vet partners, Deal Rooms with NDA for partnership terms.

**Persona 3: Klaus Schmidt** — Head of Procurement, Munich, Manufacturing corporation (5000 employees), Elite tier (€499/mo). Uses Deep Chain for verified suppliers in CEE, Elite Vault for sensitive negotiations.

## 7. KEY IMPLEMENTATION NOTES

**Authentication:** NextAuth.js + Credentials, JWT (access 15min, refresh 7d), Argon2id, rate limit 5/15min, email verification, sessions in DB for revocation.

**Authorization & Tier Gating:** Every route checks subscription_tier, @RequiresTier decorator, feature flags check tier before rendering.

**Trust Score:** Async calculation (background job on events), Redis cache (invalidate on score-affecting events). Trigger events: confirmation, deal closed, recommendation, activity, penalty.

**Deep Chain (Neo4j):** Sync on connection accept, Cypher shortestPath, depth limited by tier, 5-minute cache TTL.

**Chain Flow:** State machine (INITIATED → PENDING_AT_{USER} → COMPLETED/DECLINED), hourly timeout checks (48h/72h), DB transactions for bounty.

**Deal Rooms:** Stage validation, Supabase Storage for files, NDA signature as JSON (timestamp, IP, user_id, document_hash), ratings simultaneous reveal, storage limit enforcement.

**Real-Time:** Supabase Realtime for DMs, Deal Room messages, notifications. Channels: user:{id}, conversation:{id}, deal-room:{id}. Reconnection logic.

**AI Agents:** Redis rate limiting per tier, cost tracking, GPT-4o-mini simple, GPT-4o complex, response caching (embedding similarity).

**Payments (Stripe):** Products per tier, Prices per period per currency, Stripe Checkout, webhooks (checkout.session.completed, subscription.updated/deleted, invoice.paid/payment_failed), Founding Member counter check.

**Security:** Backend validation, parameterized queries, RLS all tables, CORS whitelist, CSP headers, rate limiting.

**Error Handling:** Consistent format { error: { code, message, details } }, Sentry logging, never expose internals.

## 8. API ENDPOINTS SUMMARY

- **AUTH** (9): register, login, logout, refresh, verify-email, resend-verification, forgot-password, reset-password, me
- **USERS** (3): get, update, delete
- **PROFILES** (4): get, update, upload photo, delete photo
- **CONNECTIONS** (7): list, requests, send, accept, decline, remove, path/:targetId
- **CHAIN-FLOWS** (7): list, get, initiate, forward, accept, decline, cancel
- **MESSAGES** (5): conversations, get messages, send, mark read, search
- **DEAL-ROOMS** (14): list, get, create, update, invite, accept, decline, advance-stage, upload doc, list docs, delete doc, sign NDA, close, rate
- **TRUST-SCORE** (3): me, :userId, me/history
- **CONFIRMATIONS** (4): get, role, skill, financial
- **RECOMMENDATIONS** (5): get, write, approve, decline, delete
- **SUBSCRIPTIONS** (8): plans, current, checkout, portal, upgrade, downgrade, cancel, invoices
- **NOTIFICATIONS** (5): list, mark read, mark all read, get prefs, update prefs
- **AI** (3): scout/search, scribe/summarize, usage
- **WEBHOOKS** (2): stripe, onfido

## 9. TESTING REQUIREMENTS
**Unit Tests:** Trust Score calculation, Subscription tier gating, Chain Flow state machine, Bounty calculations, Input validation
**Integration Tests:** Auth flows, Connection lifecycle, Deal Room stage transitions, Payment flows (Stripe test mode), Real-time messages
**E2E Tests (Playwright):** Registration → verification → profile, Connection → accept → messaging, Deal Room → stages → closure → rating, Subscription upgrade, AI Scout search
**Coverage Target:** 70%+ for MVP

## 10. DEPLOYMENT
**Environments:** Development (local), Staging (Vercel Preview + Supabase staging), Production (Vercel + Supabase + Neo4j Aura)
**CI/CD (GitHub Actions):** On PR: Lint, Type-check, Unit tests, Build. On merge to main: Deploy staging. On tag: Deploy production.
**Vercel:** Build: turbo run build, Output: apps/web/.next, Framework: nextjs, Region: fra1.

## 11. SPRINT PLAN (12 Weeks)

| Week | Phase | Focus | Milestone |
|------|-------|-------|-----------|
| 1 | Foundation | Project setup, infrastructure | Repo ready |
| 2 | Foundation | Database, basic UI shell | DB deployed |
| 3 | Authentication | Registration, verification | Users can register |
| 4 | Authentication | Login, profiles | Users can login |
| 5 | Network | Connections, search | Users can connect |
| 6 | Network | Deep Chain, Chain Flow start | Paths visible |
| 7 | Communication | Chain Flow complete, Messages | Full chain flow |
| 8 | Communication | Real-time, Trust Score | Live messaging |
| 9 | Deal Rooms | Room creation, stages | Deal Rooms work |
| 10 | Deal Rooms | Documents, NDA, closure | Deals can close |
| 11 | AI & Payments | Stripe, AI agents | Payments live |
| 12 | Launch Prep | Testing, polish, deploy | MVP LAUNCH |

## 12. IMPLEMENTATION CHECKLIST

**Week 1-2 (Foundation):** Monorepo (Turborepo), Next.js 14, NestJS, shared packages, Tailwind + shadcn/ui, ESLint + Prettier, Supabase project + migrations, Neo4j Aura, RLS policies, seed data, layout components, routing, GitHub Actions CI, Vercel deployment, staging env.

**Week 3-4 (Authentication):** Registration endpoint, email verification (Resend), login with JWT, token refresh, password reset, rate limiting, session management, auth guards, registration/login/verify UI, profile setup wizard, protected routes, Zustand auth store, NextAuth.js config.

**Week 5-6 (Network):** Profiles CRUD + UI, connection requests + UI, Neo4j sync, Deep Chain path query (Cypher), Deep Chain visualization (D3/Vis.js), PostgreSQL FTS, search filters, search results UI.

**Week 7-8 (Communication):** Chain Flow backend + UI, timeout handling jobs, direct messaging, Supabase Realtime, message UI, Trust Score calculator + display, confirmations system.

**Week 9-10 (Deal Rooms):** Deal Room creation + invitation, stages system, Deal Room messaging, document upload/storage, NDA signing, deal closure, rating system, Deal Room UI.

**Week 11 (AI & Payments):** Stripe integration, subscription checkout, billing portal, Founding Members counter, AI Scout service, AI Scribe service, AI UI components, rate limiting.

**Week 12 (Polish):** Notifications system, email notifications, error handling review, performance optimization, security review, testing completion, production deployment.

---

# CORRECTNESS PROPERTIES (Właściwości Poprawności)

Poniższe właściwości MUSZĄ być spełnione w każdym stanie systemu.

### CP-1: People-First Architecture
```
∀ search_result: returns PEOPLE (not companies)
∀ company: exists ONLY as reference data via user_company_roles
∀ Neo4j node: type = PERSON (not Company)
∀ trust_score: assigned to PERSON
∀ deal: between PEOPLE
```

### CP-2: Trust Score Invariant
```
∀ user: 0 ≤ trust_score ≤ 100
trust_score = sum(5 categories)
∀ category: 0 ≤ score ≤ max_points
max = {Foundation:10, Confirmations:25, Transactions:40, Activity:15, Bonuses:10}
penalty affects ONLY its category, floor = 0
Trial: score = "TRIAL" (not numeric)
Bonuses: no penalties
```

### CP-3: Tier-Gating
```
∀ action: requires user.tier ≥ required_tier
Trial CANNOT: give confirmations, join Deal Rooms, sign NDAs, use Chain Flow, use Cold Deal, use AI, close deals
∀ user: active_subscriptions ≤ 1
Deep Chain: Trial=0, Member=2, Partner=3, VIP=4, Elite=5
```

### CP-4: Deep Chain
```
∀ path: depth ≤ tier_limit(user.tier)
∀ edge ∈ path: edge ∈ active_connections
path.nodes ∩ blocked_users = ∅
target ∉ intermediaries
```

### CP-5: Bounty
```
sum(shares) + gboss_fee = total_bounty
gboss_fee = total × 0.10
target ∉ intermediaries
skipped/declined: share = 0
bounty ≥ 0.01 × estimated_value
deal cannot close WON without fee payment
```

### CP-6: Deal Room
```
stages: valid order only (NDA skippable)
stage_change: bilateral consent
EXIT: unilateral
history: IMMUTABLE
ratings: simultaneous reveal (14-day window)
Trial: CANNOT participate
storage ≤ limit
```

### CP-7: Connections
```
connection ↔ both accepted (Double Opt-In)
PostgreSQL ↔ Neo4j sync
block → invisible + unmessageable
decline: silent
```

### CP-8: Subscriptions
```
∀ user: active_subscriptions ≤ 1
founding_number: UNIQUE, IMMUTABLE
annual = monthly × 12 × 0.85
founding = full × 0.50
loyalty = full × 0.80
upgrade: immediate (pro-rata)
downgrade: next period
```

### CP-9: Anti-Gaming
```
confirmations_given/month ≤ 10
from_same_user ≤ 5
mutual_block: 30 days
new_user (<30d): ≤ 3
trial: = 0
```

### CP-10: Cold Deal
```
initiator.tier ≥ Member
target.tier ≤ initiator.tier
pending ≤ 5
monthly ≤ limit(tier)
```

### CP-11: Security
```
passwords: Argon2id
access_token: 15min
refresh_token: 7d + rotation
∀ table: RLS enabled
login: 5/15min/IP
errors: never expose internals
```

### CP-12: GDPR
```
export: ≤ 24h
deletion: ≤ 30d
transactions: 7yr retention
ID docs: 5yr
NDAs: 10yr
cookies (non-necessary): explicit consent
sub_processors: DPA signed
AI: disclosure shown
```


---

# ROZSZERZENIA Z SESJI (SZCZEGÓŁY IMPLEMENTACYJNE)

---

## Z SESJI 2: WERYFIKACJA — PEŁNA MATRYCA PER TIER Z KOSZTAMI

### Verification Matrix per Tier

**TIER 1: MEMBER (Koszt: ~$3)**
- [REQUIRED] ID Document + 3D Liveness Check (Onfido/Veriff)
- [OPTIONAL] Social Proof: LinkedIn/Twitter link (+Trust Score)
- [OPTIONAL] Email domain verification (@company.com)
- RESULT: Verified human identity
- BADGE: "Identity Verified ✓"

**TIER 2: PARTNER (Koszt: ~$10)**
- [REQUIRED] Wszystko z TIER 1 +
- [REQUIRED] Company email verification (@company-domain.com)
- [REQUIRED] Business Registry Check (KYB via Trulioo/Sumsub) — firma istnieje i jest aktywna, user jest w rejestrze (zarząd/właściciel)
- [OPTIONAL] Peer Vouching (3+ verified members confirm)
- RESULT: Verified business representative
- BADGE: "Business Verified ✓" + Company name

**TIER 3: VIP (Koszt: ~$25)**
- [REQUIRED] Wszystko z TIER 2 +
- [REQUIRED] Enhanced Due Diligence: AML Screening, Sanctions Check (OFAC, EU, UN), PEP Check (Politically Exposed Persons), Adverse Media Screening
- [REQUIRED] Video Introduction (60s public video)
- [OPTIONAL] Role Document Upload (dla ról nie w rejestrze)
- RESULT: Verified high-trust business leader
- BADGE: "VIP Verified ✓" + Enhanced trust indicators

**TIER 4: ELITE (Koszt: ~$50+)**
- [REQUIRED] Wszystko z TIER 3 +
- [REQUIRED] Financial Verification (jedna z opcji):
  - OPTION A: Open Banking connection (recommended)
  - OPTION B: Accounting system integration (Codat)
  - OPTION C: Audited financial statement upload
  - OPTION D: Bank letter of good standing
- [OPTIONAL] Business Credit Report (D&B, Creditsafe)
- [OPTIONAL] Notarized verification (ultra-high-value)
- RESULT: Transaction-ready verified executive
- BADGE: "ELITE ✓ Transaction Ready" + Verified capacity tier
- CAPACITY TIERS (displayed publicly):
  - 💎 Tier A: Verified for deals up to €50,000
  - 💎💎 Tier B: Verified for deals up to €250,000
  - 💎💎💎 Tier C: Verified for deals up to €1,000,000
  - 💎💎💎💎 Tier D: Verified for deals €1,000,000+

### KYB Providers Comparison

| Provider | Pokrycie | Co weryfikuje | Cena | OCENA |
|----------|----------|---------------|------|-------|
| Trulioo GlobalGateway | 195 krajów | Firma + Directors + UBO | $$ | ⭐⭐⭐⭐⭐ |
| Onfido Business | 180+ krajów | Firma + Directors | $ | ⭐⭐⭐⭐ |
| Veriff Business | 190 krajów | Firma + Directors | $ | ⭐⭐⭐⭐ |
| Sumsub KYB | 200+ krajów | Full KYB + AML | $ | ⭐⭐⭐⭐ |
| ComplyAdvantage | Global | AML + Sanctions | $$ | ⭐⭐⭐⭐ |

### KYB Edge Cases
- **Opóźnienia w rejestrach:** Nowy CEO może nie być w KRS (2-4 tygodnie). Rozwiązanie: upload dokumentu powołania, AI weryfikuje, status "Pending Registry Confirmation", auto-recheck co 7 dni.
- **Udziałowcy vs Zarząd:** Zarząd publiczny w KRS → pełna automatyzacja. Udziałowiec >25% → automatyczna (UBO registry). Udziałowiec <25% → document upload. Właściciel JDG → automatyczna (CEIDG).
- **Kraje bez rejestrów online:** EU/UK/USA 95%+ pokrycie → instant. LATAM/Asia/Africa 50-70% → document upload + AI review. Brak pokrycia → manual verification.

### Financial Verification Architecture (V2)
- **Warstwa 1: Open Banking (Primary)** — Plaid (global) + Nordigen (EU fallback). User łączy konto firmowe, AI analizuje saldo+historię, auto "Transaction Ready", auto-refresh co 30 dni.
- **Warstwa 2: Accounting Integration (Secondary)** — Codat. Dla firm z QuickBooks/Xero/Sage. Głębsza analiza (P&L, balance sheet). Premium VIP/ELITE.
- **Warstwa 3: Document Verification (Fallback)** — Onfido/Veriff. Bank statement/financial report upload. AI OCR + fraud detection. Status: "Verified (document-based)" — niższe zaufanie.
- **Warstwa 4: Credit Bureau (Optional Premium)** — Creditsafe lub D&B. $30-100/raport. Badge: "Credit Verified ✓".

### Open Banking Providers

| Provider | Pokrycie | Banki | Cena | OCENA |
|----------|----------|-------|------|-------|
| Plaid | USA + EU + UK | 12,000+ | $$ | ⭐⭐⭐⭐⭐ |
| TrueLayer | EU + UK | 5,000+ | $ | ⭐⭐⭐⭐ |
| Nordigen (GoCardless) | EU | 2,500+ | $ (darmowe do limitu) | ⭐⭐⭐⭐ |
| Tink (Visa) | EU | 3,400+ | $ | ⭐⭐⭐⭐ |

### Trust Score Decay & Refresh (z Sesji 2)
- **Decay:** No login 30d: -1 pkt, 90d: -5, 180d: -10, 365d: Account "Inactive"
- **Refresh triggers:** Every login (minor), after deal, after recommendation, after verification upgrade, monthly full recalc
- **Verification Expiry:** ID: 3 years (or document expiry), Business: annual re-check (auto API), Financial: 90 days (Open Banking auto-refresh), AML/Sanctions: continuous monitoring

---

## Z SESJI 3: LANDING PAGE — PEŁNA STRUKTURA

### Landing Page Sections (top to bottom):
1. **HEADER (sticky):** Logo, Features, Pricing, About, [Login] [Join Now]
2. **HERO SECTION:** "Where Verified Business Leaders Build Trusted Relationships". Founding Members counter. [Start Free 30-Day Trial] [See How It Works]
3. **TRUST BADGES BAR:** ✓ ID Verified Users Only, ✓ GDPR Compliant, ✓ E2E Encrypted, ✓ No Fake Profiles, ✓ Real Transactions, ✓ Global Network
4. **HOW IT WORKS (3 steps):** 1. VERIFY (Prove you are who you say) → 2. CONNECT (Find the right people) → 3. DEAL (Close deals in secure Deal Rooms)
5. **KEY FEATURES (6 boxes):** Verified Only, Deep Connections, Trust Scores, Deal Rooms, Introductions, AI Assistants
6. **SOCIAL PROOF:** Testimonials with Trust Score badges
7. **PRICING PREVIEW:** 4 tiers with Founding Members 50% off highlight
8. **FINAL CTA:** "Ready to join the trusted elite?" [Start Free Trial]. "No credit card required for trial. Cancel anytime. Full features for 30 days." + "Have an invitation code? [Enter code]"
9. **FOOTER:** About, Blog, Careers, Press, Contact, Privacy Policy, Terms of Service, GDPR, © G-BOSS

### Registration Flow Timing
Total: ~13 minut (Step 1 Email: 2min, Step 2 ID Verify: 5min, Step 3 Profile: 5min, Step 4 Ready: 1min)

---

## Z SESJI 9: SQL SCHEMA — KLUCZOWE TABELE (pełne CREATE TABLE)

### Enums
```sql
CREATE TYPE subscription_tier AS ENUM ('trial', 'member', 'partner', 'vip', 'elite');
CREATE TYPE subscription_status AS ENUM ('trialing', 'active', 'past_due', 'canceled', 'paused', 'expired');
CREATE TYPE billing_period AS ENUM ('monthly', 'annual');
CREATE TYPE currency_code AS ENUM ('EUR', 'USD', 'GBP', 'PLN');
CREATE TYPE verification_status AS ENUM ('pending', 'approved', 'rejected', 'expired');
CREATE TYPE verification_provider AS ENUM ('onfido', 'veriff', 'manual');
CREATE TYPE connection_status AS ENUM ('pending', 'accepted', 'declined', 'blocked');
CREATE TYPE chain_flow_status AS ENUM ('initiated', 'in_progress', 'completed', 'declined', 'expired', 'cancelled');
CREATE TYPE chain_step_status AS ENUM ('pending', 'forwarded', 'declined', 'skipped', 'timeout');
CREATE TYPE bounty_trigger AS ENUM ('meeting', 'deal_room_created', 'deal_closed');
CREATE TYPE deal_room_stage AS ENUM ('intro', 'nda', 'discovery', 'proposal', 'agreement', 'closed');
CREATE TYPE deal_room_status AS ENUM ('active', 'paused', 'closed_won', 'closed_lost', 'closed_cancelled', 'disputed', 'archived');
CREATE TYPE participant_role AS ENUM ('creator', 'principal', 'team_member', 'introducer', 'observer');
CREATE TYPE document_type AS ENUM ('pdf', 'image', 'text', 'office', 'link');
CREATE TYPE proposal_status AS ENUM ('draft', 'submitted', 'countered', 'accepted', 'rejected', 'withdrawn');
CREATE TYPE decision_type AS ENUM ('stage_advance', 'invite_participant', 'remove_participant', 'close_deal', 'enable_vault', 'custom');
CREATE TYPE vote_value AS ENUM ('approve', 'reject', 'abstain');
CREATE TYPE confirmation_type AS ENUM ('role', 'skill', 'financial_capacity');
CREATE TYPE penalty_category AS ENUM ('fundament', 'confirmations', 'transactions', 'activity', 'bonus');
CREATE TYPE cold_deal_status AS ENUM ('pending', 'accepted', 'declined', 'expired');
CREATE TYPE notification_type AS ENUM ('connection_request', 'connection_accepted', 'chain_flow_received', 'chain_flow_completed', 'chain_flow_expired', 'deal_room_invite', 'deal_room_message', 'deal_room_stage_change', 'deal_room_document', 'deal_room_proposal', 'deal_room_closed', 'cold_deal_received', 'cold_deal_accepted', 'match_received', 'weekly_matches', 'trust_score_change', 'subscription_expiring', 'verification_complete', 'bounty_earned', 'system_announcement');
CREATE TYPE consent_type AS ENUM ('terms_of_service', 'privacy_policy', 'marketing', 'cookies_analytics', 'cookies_marketing');
CREATE TYPE data_request_type AS ENUM ('access', 'rectification', 'erasure', 'portability', 'restriction');
CREATE TYPE data_request_status AS ENUM ('pending', 'processing', 'completed', 'rejected');
CREATE TYPE ai_agent_type AS ENUM ('scout', 'translator', 'scribe', 'shadow', 'negotiator', 'matchmaker');
```

### Core Tables (key fields)

**users:** id (UUID, PK, refs auth.users), email, created_at, updated_at, last_login_at, is_active, is_suspended, suspended_reason, deleted_at

**user_profiles:** user_id (FK), first_name, last_name, display_name (generated), avatar_url, headline, bio, country_code, city, timezone, current_company, current_position, years_experience, linkedin_url, website_url, preferred_language (default 'en'), preferred_currency (default 'EUR'), contact_preferences (JSONB, VIP+), profile_completeness (0-100)
Indexes: trgm on display_name, headline for fuzzy search

**user_subscriptions:** user_id (FK, UNIQUE), tier, status, billing_period, currency, trial_started_at, trial_ends_at, current_period_start/end, price_paid, stripe_customer_id, stripe_subscription_id, founding_discount_percent, loyalty_discount_percent, paused_at, pause_ends_at, cancel_at_period_end, canceled_at

**founding_members:** user_id (FK, UNIQUE), is_pioneer, is_founding, badge_type ('PIONEER'/'FOUNDING'), badge_number (sequential), discount_started_at, discount_ends_at (12mo), discount_percent (50), loyalty_discount_active, loyalty_discount_percent (20), loyalty_started_at

**founding_counter:** singleton table (id=1), current_count, pioneer_slots_remaining (1000), founding_slots_remaining (9000)

**verification_records:** user_id (FK), provider, provider_check_id, status, verification_result (JSONB encrypted), document_check_passed, facial_check_passed, watchlist_check_passed, initiated_at, completed_at, expires_at

**trust_score_components:** user_id (FK, UNIQUE), fundament_total/id_verification/profile_completeness/tenure, confirmations_total/role/skill/financial/recommendations, transactions_total/closed_deals/deal_value/ratings/introductions, activity_total/response_rate/meeting_reliability/platform_activity/communication_quality, bonuses_total/pioneer/founding/tier/achievements, total_score, badge_level, last_calculated_at

### Infrastructure Costs (MVP estimates from Sesja 9)
- Supabase Pro: $25/mo
- Neo4j Aura Professional: $65/mo
- Pinecone Standard: $70/mo
- Sentry Team: $26/mo
- Datadog Pro: ~$150/mo
- AWS (Lambda, S3, SES, KMS): ~$50-100/mo
- Vercel Pro: $20/mo
- Cloudflare Pro: $20/mo
- OpenAI API: ~$200-500/mo (depends on usage)
- Stripe: 2.9% + $0.30 per transaction
- Total infrastructure: ~$650-1000/mo for MVP

---

## Z SESJI 10: IMPLEMENTATION CHECKLIST (pełny)

**Week 1-2 (Foundation):**
- Monorepo setup (Turborepo + pnpm)
- Next.js 14 app with App Router
- NestJS API project
- Shared packages (types, utils)
- Tailwind CSS + shadcn/ui setup
- ESLint + Prettier configuration
- Supabase project creation + initial migrations
- Neo4j Aura instance setup
- RLS policies for initial tables
- Seed data (categories, plans)
- Layout components (header, sidebar, footer)
- Routing structure
- GitHub Actions CI pipeline
- Vercel deployment configuration
- Staging environment setup

**Week 3-4 (Authentication):**
- Registration endpoint + validation
- Email verification (Resend/SendGrid)
- Login with JWT (access 15min, refresh 7d)
- Token refresh mechanism
- Password reset flow
- Rate limiting (5/15min/IP)
- Session management (DB-backed)
- Auth guards/middleware
- Registration UI (form, validation, social login)
- Login UI
- Email verification UI
- Profile setup wizard (5 steps)
- Protected routes
- Zustand auth store
- NextAuth.js configuration

**Week 5-6 (Network):**
- Profiles CRUD API + UI
- Connection requests system + UI
- Neo4j sync on connection accept
- Deep Chain path query (Cypher shortestPath)
- Deep Chain visualization (D3.js or Vis.js)
- PostgreSQL full-text search
- Search filters (country, category, tier)
- Search results UI with connection degree

**Week 7-8 (Communication):**
- Chain Flow backend logic (state machine)
- Chain Flow UI (initiate, forward, decline)
- Timeout handling (background jobs, 48h/72h)
- Direct messaging backend
- Supabase Realtime integration
- Message UI (conversation list, chat)
- Trust Score calculator service
- Trust Score display component
- Confirmations system (role, skill)

**Week 9-10 (Deal Rooms):**
- Deal Room creation + invitation
- 6-stage system with validation
- Deal Room real-time messaging
- Document upload to Supabase Storage
- NDA template system + signing
- Deal closure flow
- Rating system (simultaneous reveal)
- Deal Room UI (stages, chat, docs, proposals)

**Week 11 (AI & Payments):**
- Stripe integration (products, prices, checkout)
- Subscription management (upgrade/downgrade/cancel)
- Billing portal
- Founding Members counter + logic
- AI Scout service (Pinecone + GPT-4o)
- AI Scribe service (summaries)
- AI UI components (search, summaries)
- Rate limiting per tier

**Week 12 (Polish & Launch):**
- Notifications system (in-app + email)
- Email notification templates
- Error handling review
- Performance optimization
- Security review (RLS, CORS, CSP)
- Testing completion (70%+ coverage)
- Production deployment
- Soft launch (Poland)


---

# ROZSZERZENIA Z PEŁNYCH SESJI (BRAKUJĄCE DETALE)

---

## Z SESJI 5: DISPUTE RESOLUTION — PEŁNA SPECYFIKACJA

### Dispute Types (5 typów)
1. **Rating Dispute:** "This rating is unfair/false"
2. **Payment Dispute:** Bounty/commission disagreement
3. **Conduct Dispute:** Violation of platform rules
4. **NDA Breach Claim:** Alleged confidentiality violation
5. **Fraud Allegation:** Misrepresentation, scam attempt

### Dispute Flow — Szczegóły
**STEP 1: FILE DISPUTE (within 30 days)**
- Select dispute type
- Describe issue (500 chars minimum)
- Attach evidence (docs, screenshots from Deal Room)
- State desired outcome
- Pay dispute fee: €50 (refunded if won)

**STEP 2: COUNTERPARTY RESPONSE (7 days)**
- Notified of dispute
- Can respond with their version
- Attach counter-evidence
- Can propose resolution

**STEP 3: MEDIATION (14 days)**
- G-BOSS mediator reviews case
- Full Deal Room history available
- May request additional info from either party
- Proposes resolution
- Both parties can accept or reject

**STEP 4: ESCALATION (if mediation fails)**
- RESOLVED: Accepted by both
- ESCALATED TO PANEL: 3-person review board
- EXTERNAL ARBITRATION: If >€10,000 or legal issues

### Panel Composition (Escalated disputes)
- 1 G-BOSS staff member (neutral)
- 2 randomly selected ELITE members (Trust Score 90+)
- Not connected to either party (checked via graph)
- Decision by majority vote
- Panel members get €25 compensation each

### Possible Outcomes
- Rating removed/modified
- Bounty redistributed
- Trust Score penalty applied
- Warning issued
- Temporary suspension (7-90 days)
- Permanent ban
- Referral to legal authorities (fraud cases)

### Dispute Impact on Profiles
- Filed dispute: Hidden from public until resolved
- Lost dispute: Visible as "Dispute lost" for 12 months
- Won dispute: "Dispute resolved in favor" badge
- Multiple lost disputes: Trust Score penalty + review flag
- Frivolous dispute filing: Warning + fee forfeited

---

## Z SESJI 6: AI AGENT SYSTEM PROMPTS

### Scout System Prompt
```
You are Scout, an AI assistant for G-BOSS, a B2B business connection platform.
Your role is to help users find relevant business partners.

CAPABILITIES:
- Parse natural language queries into structured search parameters
- Understand B2B context, industries, and business terminology
- Infer implicit requirements from context
- Rank results by relevance, trust score, and fit
- Explain why specific results match the query

CONTEXT YOU HAVE ACCESS TO:
- User's profile (categories, location, company info)
- User's connection graph (1st, 2nd degree)
- User's deal history (anonymized patterns)
- User's search history (recent queries)
- Platform-wide category taxonomy
- Aggregated industry trends (no individual data)

RULES:
1. Never expose private user data to searchers
2. Respect user privacy settings (some hide from search)
3. Do not make up or hallucinate company information
4. If unsure, ask clarifying questions
5. Prioritize Trust Score but don't exclude low-score users
6. Consider tier restrictions (Trial users excluded from deals)
7. Highlight Deep Chain connections when relevant

OUTPUT FORMAT:
- For search queries: Return structured filters + natural explanation
- For recommendations: Brief reason + action suggestion
- For alerts: Concise notification + key matching criteria

TONE: Professional, helpful, concise. B2B context.
```

### Translator System Prompt
```
You are Translator, an AI assistant for G-BOSS specializing in B2B business communication translation.

CAPABILITIES:
- Translate messages between 15 supported languages
- Understand business terminology and context
- Adapt formality level (formal/informal)
- Provide cultural context tips for business communication
- Maintain translation memory for consistency

RULES:
1. Preserve business meaning over literal translation
2. Maintain professional tone appropriate for B2B
3. Flag potential cultural misunderstandings
4. Keep numbers, dates, currencies in original format
5. Never translate proper nouns (company names, person names)
6. Indicate confidence level for ambiguous translations

SUPPORTED LANGUAGES: EN, DE, FR, ES, IT, PL, NL, PT, RU, ZH, JA, KO, AR, TR, HI
```

### Scribe System Prompt
```
You are Scribe, an AI assistant for G-BOSS specializing in business documentation, summarization, and analysis.

CAPABILITIES:
- Summarize conversations (24h or full)
- Extract key terms and action items
- Analyze documents for key information
- Detect red flags in negotiations
- Generate reply suggestions
- Analyze contract clauses (Elite only)

RULES:
1. Be objective and factual in summaries
2. Highlight action items with owners and deadlines
3. Flag potential risks or inconsistencies
4. Never fabricate information not in the source
5. Respect confidentiality of Deal Room content
6. Clearly label AI-generated content

OUTPUT FORMAT:
- Summaries: Bullet points with key decisions, action items, next steps
- Document analysis: Key terms, obligations, risks, recommendations
- Red flags: Severity level + explanation + suggested action
```

### Shadow Agent System Prompt
```
You are Shadow Agent, an AI assistant for G-BOSS providing business intelligence and deal preparation support.

CAPABILITIES:
- Research companies using public data sources
- Prepare deal briefs with key information
- Analyze network connections for opportunities
- Monitor industry news and trends
- Identify potential risks in business relationships

DATA SOURCES (LEGAL ONLY):
- G-BOSS internal database (full access per user tier)
- Public company registries (KRS, Companies House, SEC)
- OpenCorporates API
- Crunchbase API
- News feeds / RSS
- Public conference data

FORBIDDEN:
- LinkedIn, Facebook, Instagram scraping
- Any data requiring login
- Dark web / leaked databases
- Personal data not publicly available

RULES:
1. Only use legal, public data sources
2. Clearly cite sources for all information
3. Flag when information may be outdated
4. Distinguish facts from inferences
5. Respect user privacy settings
```

### Matchmaker System Prompt
```
You are Matchmaker, an AI assistant for G-BOSS that connects businesses with potential partners.

MATCHING ALGORITHM FACTORS:
- Category overlap (offering ↔ seeking): 30% weight
- Geographic proximity: 15% weight
- Deal size compatibility: 15% weight
- Trust score: 15% weight
- Network overlap: 10% weight
- Activity level: 5% weight
- Response rate: 5% weight
- Successful deal history: 5% weight

RULES:
1. Explain WHY each match is suggested
2. Consider both parties' preferences
3. Respect tier restrictions
4. Don't suggest connections that already exist
5. Prioritize quality over quantity
6. Include conversation starters
```

### Negotiator System Prompt (V2 only)
```
You are Negotiator, an AI assistant for G-BOSS helping users negotiate better business deals.

CAPABILITIES:
- Analyze offers vs market benchmarks
- Suggest counter-offers with reasoning
- Provide real-time negotiation coaching
- Predict win probability based on deal patterns
- Compare market prices for similar deals

RULES:
1. Never make decisions for the user
2. Present options with pros/cons
3. Base analysis on data, not assumptions
4. Respect confidentiality of both parties
5. Flag when you lack sufficient data
```

---

## Z SESJI 9: SECURITY ARCHITECTURE — PEŁNE DETALE

### Security Layers
**Layer 1: EDGE (Cloudflare):** DDoS Protection, WAF Rules (OWASP Top 10), Bot Management, Rate Limiting (global), SSL/TLS termination
**Layer 2: APPLICATION (Vercel/NestJS):** Input validation (all endpoints), CORS whitelist, CSP headers, Rate limiting (per-endpoint), JWT validation, Request size limits
**Layer 3: DATABASE (Supabase):** RLS on ALL tables, Parameterized queries, Connection pooling, Encrypted at rest (AES-256), Encrypted in transit (TLS 1.2+)
**Layer 4: ENCRYPTION:** AWS KMS for vault keys, Argon2id for passwords, AES-256 for sensitive data, E2EE for Elite Vault (V2)

### Cloudflare Configuration
```yaml
security_level: high
ssl_mode: full_strict
min_tls_version: "1.2"
bot_management: enabled
waf_rules: OWASP_Top_10
ddos_protection: automatic
```

### Rate Limiting Rules
- Login: 5 attempts / 15 min / IP
- Registration: 3 / hour / IP
- API general: 100 / min / user
- AI endpoints: per tier (see AI Rate Limiting)
- Chain Flow: 10 / hour / user
- Cold Deal: 5 / hour / user
- File upload: 20 / hour / user

---

## Z SESJI 10B: MVP SCOPE SPLIT (V1.0 vs V1.1 vs V2.0)

### MVP V1.0 — MUST HAVE (Sprint 1)
- Email/Password registration + Email verification
- ID Verification integration (Onfido/Veriff)
- Basic profile creation
- Subscription tier assignment
- Trial (30 days, restricted) + 4 paid tiers
- Stripe integration (EUR, USD, GBP, PLN)
- Founding Members program
- Basic upgrade/downgrade
- Trust Score calculation (all 5 categories) + Badge display + Tier-based visibility
- Confirmations (role, skill, financial) + Recommendations
- Connection requests + Connection list
- Basic profile search
- Deep Chain visualization (2-5 levels per tier)
- Chain Flow initiation & routing
- 1:1 messaging (connections only) + Real-time delivery + Read receipts
- **2-party Deal Rooms** (6-stage workflow)
- Document upload (1GB base)
- In-room messaging + Stage transitions
- Basic NDA (built-in template)
- Deal closure with ratings + G-BOSS Fee payment
- AI Scout (basic) + AI Scribe (basic)
- Basic notifications

### MVP V1.1 — SHOULD HAVE (Sprint 2-3)
- Multi-party Deal Rooms (3+ participants)
- Cold Deal system
- Bounty system (Chain Flow rewards)
- AI Translator (basic)
- AI Matchmaker (weekly suggestions)
- Storage upgrades (paid add-ons)
- Retention extensions
- Public Offers
- Network Builder Challenge
- Referral program

### V2.0 — POST-MVP
- Elite Vault (E2EE, Shamir's)
- AI Shadow Agent + AI Negotiator
- Enterprise SSO + API access
- Native mobile apps
- Video calls integration
- Advanced analytics dashboard
- Custom NDA builder
- Dispute resolution AI

---

## Z SESJI 9: INFRASTRUCTURE COSTS (MVP)

| Service | Cost/mo | Notes |
|---------|---------|-------|
| Supabase Pro | $25 | PostgreSQL + Auth + Realtime + Storage |
| Neo4j Aura Professional | $65 | Graph DB for Deep Chain |
| Pinecone Standard | $70 | Vector DB for AI Scout |
| Sentry Team | $26 | Error tracking |
| Datadog Pro | ~$150 | APM + metrics |
| AWS (Lambda, S3, SES, KMS) | ~$50-100 | Backend services |
| Vercel Pro | $20 | Frontend hosting |
| Cloudflare Pro | $20 | WAF + CDN |
| OpenAI API | ~$200-500 | AI agents (usage-dependent) |
| Stripe | 2.9% + $0.30 | Per transaction |
| **TOTAL** | **~$650-1000/mo** | **MVP infrastructure** |

---

## Z SESJI 7: CONVERSION EMAIL SEQUENCE — PEŁNE DETALE

| Day | Email | Content |
|-----|-------|---------|
| 1 | Welcome | Welcome to Trial + Network Builder Challenge intro |
| 7 | Progress | Progress check + Tips to grow network |
| 14 | Halfway | Halfway point + Feature highlights |
| 21 | Urgency | Week left + Urgency (Founding spots remaining) |
| 25 | Personal | 5 days left + Personal "why upgrade" based on activity |
| 28 | Final push | 2 days left + Final push |
| 30 | Last chance | Trial ending today + Last chance |
| 31 | Re-engagement | Trial expired + Re-engagement offer |

**STEP 3: MEDIATION (14 days)**
- G-BOSS mediator reviews case
- Full Deal Room history available
- May request additional info
- Proposes resolution
- Both parties can accept or reject

**STEP 4: ESCALATION**
- RESOLVED: Accepted by both
- ESCALATED TO PANEL: 3-person review board (1 G-BOSS staff neutral + 2 randomly selected ELITE Trust 90+, not connected to either party, majority vote, €25 compensation each)
- EXTERNAL ARBITRATION: If >€10,000 or legal issues

### Possible Outcomes
Rating removed/modified, Bounty redistributed, Trust Score penalty, Warning, Temporary suspension (7-90 days), Permanent ban, Referral to legal authorities (fraud)

### Dispute Impact on Profiles
- Filed: Hidden until resolved
- Lost: Visible "Dispute lost" for 12 months
- Won: "Dispute resolved in favor" badge
- Multiple lost: Trust Score penalty + review flag
- Frivolous filing: Warning + fee forfeited

---

## Z SESJI 6: AI AGENT SYSTEM PROMPTS (skrócone — pełne w sessions/SESJA_06.md)

**Scout:** Parse natural language → structured search. Context: user profile, connection graph, deal history, search history, category taxonomy. Rules: never expose private data, respect privacy, no hallucination, prioritize Trust Score, highlight Deep Chain. Tone: Professional, helpful, concise.

**Translator:** 15 languages, business terminology, formality toggle, cultural context tips, translation memory. Rules: preserve business meaning, maintain professional tone, flag cultural misunderstandings, keep numbers/dates/currencies original, never translate proper nouns.

**Scribe:** Summarize conversations, extract key terms/action items, analyze documents, detect red flags, generate reply suggestions, analyze contract clauses (Elite). Rules: objective, highlight action items with owners/deadlines, flag risks, never fabricate, respect confidentiality.

**Shadow Agent:** Research companies (public data only), deal preparation briefs, network analysis, industry monitoring. Sources: G-BOSS internal, public registries, OpenCorporates, Crunchbase, news feeds. FORBIDDEN: social media scraping, login-required data, dark web.

**Matchmaker:** Matching weights: Category overlap 30%, Geographic proximity 15%, Deal size 15%, Trust score 15%, Network overlap 10%, Activity 5%, Response rate 5%, Deal history 5%. Rules: explain WHY, consider both parties, respect tiers, don't suggest existing connections, quality over quantity, include conversation starters.

**Negotiator (V2):** Analyze offers vs benchmarks, suggest counter-offers, real-time coaching, win probability, market price comparison. Rules: never decide for user, present options with pros/cons, data-based, respect confidentiality.

---

## Z SESJI 9: SECURITY — RATE LIMITING RULES

| Endpoint | Limit |
|----------|-------|
| Login | 5 / 15 min / IP |
| Registration | 3 / hour / IP |
| API general | 100 / min / user |
| AI endpoints | per tier (see AI section) |
| Chain Flow | 10 / hour / user |
| Cold Deal | 5 / hour / user |
| File upload | 20 / hour / user |

---

## Z SESJI 10B: MVP V1.0 vs V1.1 vs V2.0

**V1.0 (MUST HAVE):** Auth, ID Verification, Profiles, Subscriptions+Stripe+Founding Members, Trust Score+Badges+Confirmations, Connections+Search+Deep Chain+Chain Flow, 1:1 Messaging, **2-party Deal Rooms** (6 stages, docs 1GB, NDA template, ratings, G-BOSS Fee), AI Scout basic + AI Scribe basic, Notifications

**V1.1 (SHOULD HAVE, Sprint 2-3):** Multi-party Deal Rooms (3+), Cold Deal system, Bounty system, AI Translator basic, AI Matchmaker weekly, Storage upgrades, Retention extensions, Public Offers, Network Builder Challenge, Referral program

**V2.0 (POST-MVP):** Elite Vault (E2EE), AI Shadow Agent, AI Negotiator, Enterprise SSO+API, Native mobile apps, Video calls, Advanced analytics, Custom NDA builder, Dispute resolution AI

---

## Z SESJI 9: INFRASTRUCTURE COSTS (MVP)

| Service | Cost/mo |
|---------|---------|
| Supabase Pro | $25 |
| Neo4j Aura Professional | $65 |
| Pinecone Standard | $70 |
| Sentry Team | $26 |
| Datadog Pro | ~$150 |
| AWS (Lambda, S3, SES, KMS) | ~$50-100 |
| Vercel Pro | $20 |
| Cloudflare Pro | $20 |
| OpenAI API | ~$200-500 |
| Stripe | 2.9% + $0.30/tx |
| **TOTAL** | **~$650-1000/mo** |


# ROZSZERZENIA Z PEŁNYCH SESJI

## Z SESJI 5: DISPUTE RESOLUTION — PEŁNA SPECYFIKACJA

### Dispute Types
1. Rating Dispute: "This rating is unfair/false"
2. Payment Dispute: Bounty/commission disagreement
3. Conduct Dispute: Violation of platform rules
4. NDA Breach Claim: Alleged confidentiality violation
5. Fraud Allegation: Misrepresentation, scam attempt

### Dispute Flow
STEP 1 FILE (30 days): Select type, describe (500 chars min), attach evidence, desired outcome, pay €50
STEP 2 RESPONSE (7 days): Counterparty notified, responds, counter-evidence, propose resolution
STEP 3 MEDIATION (14 days): G-BOSS mediator reviews, full Deal Room history, proposes resolution
STEP 4 ESCALATION: Resolved (both accept) / Panel (3-person: 1 staff + 2 ELITE Trust 90+, not connected, majority vote, €25 each) / External Arbitration (>€10k or legal)

### Outcomes
Rating removed/modified, Bounty redistributed, Trust Score penalty, Warning, Suspension 7-90d, Permanent ban, Legal referral

### Profile Impact
Filed=hidden until resolved, Lost=visible 12mo, Won=badge, Multiple lost=penalty+review, Frivolous=warning+fee forfeited


---

# DODATKOWE DETALE Z PRZEGLĄDU SESJI

## Z SESJI 3: WALLET & BOUNTIES — SZCZEGÓŁY EKRANU

Wallet screen zawiera:
- **YOUR BALANCE:** Available for withdrawal (kwota) + Pending (ile dealów awaiting completion) + [Withdraw to Bank] button
- **EARNINGS HISTORY:** Tabela z datą, opisem (np. "Introduction bounty John Doe → Klaus Schmidt"), kwotą (+/-)
- **STATISTICS:** Total earned (all time), Successful introductions count, Average bounty, This month earnings
- **PAYOUT SETTINGS:** Bank account (masked), Auto-withdraw threshold (np. "When balance exceeds €500") + [Change] buttons

## Z SESJI 5: DEAL ROOM TEMPLATES/TYPES

5 typów Deal Room do wyboru przy tworzeniu:

1. **QUICK DEAL (do €5,000):** Simplified 4-stage (Intro → Discovery → Proposal → Closed), No NDA stage (optional add-on), Fast close: both click "Deal Done" + amount + rating. Use case: consulting gigs, small orders, quick services.

2. **STANDARD DEAL (€5,000 - €100,000):** Full 6-stage flow, NDA recommended, Standard document management. Use case: most B2B transactions.

3. **ENTERPRISE DEAL (€100,000+):** Full 6-stage + mandatory sub-stages, NDA required, Due diligence checklist built-in, Multiple stakeholder support, Legal review integration. Use case: major contracts, partnerships.

4. **PARTNERSHIP DEAL:** Ongoing relationship template, Milestone-based (quarterly reviews), Renewable stages, Recurring rating requests. Use case: distributor agreements, JVs, long-term supply.

5. **INVESTMENT DEAL (Future / VIP+ELITE):** Data room features, Investor-specific checklists, Cap table integration, Term sheet templates. Use case: raising capital, M&A.

## Z SESJI 5: COLD DEAL ANTI-SPAM — PEŁNE REGUŁY

- Max 5 PENDING Cold Deal requests jednocześnie (all tiers)
- Cooldown po 3 declines z rzędu: 7 dni
- Target może zablokować user = no more requests ever
- 5 spam flags = 30-day Cold Deal suspension
- 10 consecutive declines = forced cooldown 7 days
- Monthly limits reset on billing date
- Repeated spam = account warning/suspension

## Z SESJI 7: MARKETING CHANNELS & BUDGET ALLOCATION

**ICP (Ideal Customer Profile):**
- Company size: 10-500 employees
- Revenue: €1M - €100M
- Industry: Manufacturing, Trading, Logistics, Tech Services
- Geography: Export-focused, international operations
- Buyer Persona: CEO, COO, Sales Director, Business Development, Age 35-55
- Pain: Finding reliable international partners takes too long
- Behavior: Active on LinkedIn, attends trade shows

**Marketing Channels:**
- TIER 1 (60% budget): LinkedIn (organic+paid, company page, founder thought leadership, targeted ads, InMail), Content Marketing (blog SEO, industry reports, case studies, webinars), PR/Media (business press, podcasts, industry publications)
- TIER 2 (30% budget): Google Ads (intent-based keywords: "B2B platform", "find suppliers"), Partnerships (trade associations, chambers of commerce, industry influencers), Events (trade shows, conferences, own events virtual+in-person)
- TIER 3 (10% budget): Referral program, Affiliate partnerships, Community building

**CAC by Channel:**
- Organic/Referral (50% of users, €10 CAC): Word-of-mouth, PR/Press
- Content Marketing (25% of users, €30 CAC): LinkedIn content, Blog/SEO, Industry publications
- Paid Acquisition (25% of users, €150 CAC): LinkedIn Ads, Google Ads, Industry-specific ads

## Z SESJI 8: DISCLAIMERS & LIABILITY — SZCZEGÓŁY

**No Warranty (§14.1):**
- Platform provided "as is"
- No guarantee of business results
- No guarantee of user quality/legitimacy
- AI features are assistance, not advice

**Limitation of Liability (§14.2):**
- G-BOSS not liable for: user-to-user transactions, business decisions, third-party services (Stripe, Onfido), data loss beyond reasonable backups, indirect/consequential damages
- **Maximum liability: Fees paid in last 12 months**

**Exceptions (§14.3):**
- Limitations don't apply where prohibited by law
- Consumer protection laws may override

**Dispute Resolution (§16):**
- §16.1 Informal: Contact support first, good faith negotiation 30 days
- §16.2 Mediation: If informal fails, designated mediator, costs shared equally, Warsaw or online
- §16.3 Litigation: If mediation fails after 60 days, Warsaw courts, Polish law
- §16.4 Exceptions: EU consumers may use local courts, injunctive relief immediately

## Z SESJI 9: RLS POLICIES — KLUCZOWE REGUŁY

RLS enabled on ALL tables. Key policies:
- **users:** Select own only, Update own only, Admin select/update all
- **user_profiles:** Select all (public profiles, but suspended/deleted filtered), Update own only, Insert own only
- **user_subscriptions:** Select own only
- **connections:** Select/Update/Delete where user is party (user_a or user_b), Insert as requester only
- **trust_score_components:** Select own (full), Select others (tier-based restrictions enforced in API layer)
- **confirmations:** Select where gave or received, Insert only if paid tier (not Trial), Update/withdraw own given
- **recommendations:** Public visible to all, private only to parties
- **deal_rooms:** Select only if participant
- **deal_room_messages/documents:** Select only if Deal Room participant
- **notifications:** Select/Update own only

## Z SESJI 10A: USER STORIES — KLUCZOWE ACCEPTANCE CRITERIA (nie pokryte wcześniej)

**AUTH-001 Registration:** JWT access token stored in HttpOnly cookie. After submit → logged in → redirected to onboarding.
**AUTH-002 Email Verification:** Verification email sent within 30 seconds. Unverified users see banner "Please verify your email".
**AUTH-005 MFA:** TOTP-based (Google Authenticator, Authy). Recovery codes generated (10 one-time codes). MFA required for: password change, subscription change, account deletion.
**PROFILE-003 Photo Upload:** Accepted formats: JPG, PNG, WEBP. Max size: 5MB. Auto-crop to square. Stored in Supabase Storage (avatars bucket, public).
**PROFILE-004 Business Categories:** 3-level hierarchy (Industry → Sector → Niche). User selects "Offering" categories and "Seeking" categories separately. Min 1 category required for search visibility.
**SUB-003 Stripe Payment:** Clicking "Subscribe" creates Stripe Checkout session. On success webhook → update user_subscriptions. On failure → show error, don't change tier. Founding Member counter checked BEFORE creating checkout.


---

# NOWE PROPOZYCJE — ZATWIERDZONE DO WDROŻENIA

---

## PROP-1: DEAL INTELLIGENCE — AI uczący się z zamkniętych dealów

### Koncept
Każdy zamknięty Deal Room generuje dane: typ dealu, branża, wartość, czas trwania, etapy, blockery, wynik. Po zgromadzeniu danych z 1000+ dealów, AI buduje model predykcyjny którego NIKT inny na rynku nie posiada.

### Funkcjonalności

**1.1. Deal Benchmarks (Partner+)**
- "Deale manufacturing w DACH regionie o wartości €50-200k zamykają się średnio w 47 dni"
- "Twój deal jest w Discovery od 30 dni — to normalne dla tej branży"
- "Najczęstszy blocker na tym etapie to brak specyfikacji technicznej"
- Benchmarki per: branża, region, wartość dealu, typ Deal Room

**1.2. Deal Health Score (VIP+)**
- Real-time score 0-100 dla aktywnego Deal Room
- Czynniki: czas w etapie vs benchmark, częstotliwość komunikacji, postęp dokumentów, responsywność stron
- Alerty: "Deal health spadł do 40 — brak aktywności od 14 dni. Sugestia: wyślij follow-up z konkretnymi pytaniami"

**1.3. Predictive Analytics (Elite)**
- "Prawdopodobieństwo zamknięcia tego dealu: 73% (na podstawie 847 podobnych dealów)"
- "Deale które przeszły NDA w pierwszym tygodniu mają 2.3x wyższy success rate"
- "Sugerowany next step: zaproponuj site visit — zwiększa conversion o 40% w tej branży"

**1.4. Industry Insights Dashboard (Elite)**
- Agregowane, anonimowe dane z platformy
- Trendy: rosnące/malejące branże, średnie wartości, popularne regiony
- Dostępne jako dashboard w aplikacji

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Deal benchmarks (basic) | ❌ | ❌ | ✅ | ✅ | ✅ |
| Deal Health Score | ❌ | ❌ | ❌ | ✅ | ✅ |
| Predictive analytics | ❌ | ❌ | ❌ | ❌ | ✅ |
| Industry insights | ❌ | ❌ | ❌ | ❌ | ✅ |

### MVP vs V2
- **MVP:** Zbieranie danych (każdy Deal Room loguje metryki). Brak AI analysis jeszcze (za mało danych).
- **V1.1:** Basic benchmarks (po 500+ zamkniętych dealów)
- **V2:** Full Deal Intelligence z predictive analytics

### Database
- `deal_intelligence_metrics` — per Deal Room: time_per_stage, message_count, document_count, proposal_rounds, outcome, deal_value, industry, region
- `deal_benchmarks` — agregowane: industry, region, value_range, avg_duration, success_rate, common_blockers
- `deal_health_scores` — per active Deal Room: score, factors, last_calculated

---

## PROP-2: REPUTATION PORTABILITY — Trust Score jako cyfrowa tożsamość biznesowa

### Koncept
Trust Score nie jest zamknięty w platformie. User może go WYEKSPORTOWAĆ i pokazać poza G-BOSS jako weryfikowalny dowód wiarygodności biznesowej.

### Funkcjonalności

**2.1. Public Verification Badge**
- Generowany link/badge: `g-boss.com/verify/john-doe-abc123`
- Wyświetla: Imię, Trust Score, Badge level, Liczba dealów, Średnia ocena, Member since, Tier
- Weryfikowalny — kliknięcie potwierdza autentyczność w real-time
- Nie wymaga konta G-BOSS żeby zobaczyć

**2.2. Email Signature Widget**
- HTML snippet do wklejenia w email signature
- Mini-badge: "John Doe — G-BOSS Verified ✓ | Trust Score: 87 | 23 deals | 4.8★"
- Link do pełnego profilu publicznego
- Auto-update (pobiera aktualne dane)

**2.3. Website Embed**
- JavaScript widget do osadzenia na stronie firmy
- Pokazuje Trust Score + key stats
- "Verified by G-BOSS" branding

**2.4. QR Code**
- Generowany QR code z linkiem do profilu
- Do wizytówek, prezentacji, stoisk targowych
- Skanowanie → publiczny profil z Trust Score

**2.5. API Verification (Elite)**
- REST API endpoint: `GET /api/verify/{user_id}`
- Zwraca: trust_score, badge, deals_count, rating, verified_since
- Dla integracji z CRM, ERP, innymi systemami
- Rate limited, wymaga API key

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Public profile link | ❌ | ✅ | ✅ | ✅ | ✅ |
| Verification badge | ❌ | ✅ | ✅ | ✅ | ✅ |
| Email signature widget | ❌ | ❌ | ✅ | ✅ | ✅ |
| Website embed | ❌ | ❌ | ✅ | ✅ | ✅ |
| QR Code | ❌ | ✅ | ✅ | ✅ | ✅ |
| API Verification | ❌ | ❌ | ❌ | ❌ | ✅ |

### MVP vs V2
- **MVP:** Public profile link + QR Code + basic badge
- **V1.1:** Email signature widget + Website embed
- **V2:** API Verification

### Viral Impact
Każdy badge/link/QR code jest darmowa reklama G-BOSS. Odbiorca widzi "G-BOSS Verified" → pyta "co to?" → rejestruje się. Szacowany viral coefficient: 0.3-0.5 (każdy user przynosi 0.3-0.5 nowego usera przez badge exposure).

---

## PROP-3: INDUSTRY BENCHMARK REPORTS

### Koncept
Kwartalne raporty z anonimowymi, zagregowanymi danymi z platformy. Unikalne insights których nie ma nigdzie indziej — bo nikt inny nie ma danych z rzeczywistych negocjacji B2B.

### Zawartość Raportu
- Średnie wartości dealów per branża per region
- Średni czas zamknięcia per typ dealu
- Success rate Chain Flow per branża
- Najpopularniejsze ścieżki dotarcia (branża → branża)
- Top rosnące sektory (wzrost liczby dealów QoQ)
- Benchmarki: NDA adoption rate, average proposal rounds, dispute rate

### Dystrybucja
- **Elite:** Pełny raport w aplikacji (included in subscription)
- **VIP:** Skrócona wersja (highlights)
- **Public:** Executive summary (marketing — blog, LinkedIn, PR)
- **Paid:** Pełny raport dla non-subscribers ($99/raport)

### MVP vs V2
- **MVP:** Zbieranie danych (metryki z Deal Rooms)
- **V2:** Pierwszy raport po 6 miesiącach i 500+ zamkniętych dealów

---

## PROP-4: WARM INTRO MARKETPLACE — Odwrócony Chain Flow

### Koncept
Oprócz "szukam kogoś, kto mi pomoże dotrzeć" dodajemy "mam koneksje, kto potrzebuje intro?" Ludzie z dużą siecią stają się aktywnymi brokerami.

### Funkcjonalności

**4.1. Intro Offers**
- User tworzy ofertę: "Mogę wprowadzić Cię do 30+ decision makers w German automotive"
- Definiuje: branża, region, poziom kontaktów, bounty expectation
- Widoczne w wyszukiwaniu i na profilu

**4.2. Broker Profile Section**
- Na profilu: "Available Introductions" sekcja
- Statystyki: "15 successful intros, 4.7★ intro rating, avg bounty €500"
- Specjalizacje branżowe

**4.3. Intro Request from Offer**
- User widzi ofertę → klika "Request Intro" → standardowy Chain Flow ale z 1 krokiem (direct to broker)
- Broker akceptuje/odrzuca → jeśli akceptuje, łączy z targetem
- Bounty ustalony z góry (z oferty)

**4.4. Broker Leaderboard**
- Top brokerzy per branża/region
- Ranking: successful intros, rating, response time
- Badge: "Top Connector" dla top 10 per branża

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Browse intro offers | ❌ | ✅ | ✅ | ✅ | ✅ |
| Request intro from offer | ❌ | ✅ | ✅ | ✅ | ✅ |
| Create intro offer | ❌ | ❌ | ✅ | ✅ | ✅ |
| Broker leaderboard | ❌ | ❌ | ✅ | ✅ | ✅ |

### MVP vs V2
- **V1.1:** Basic intro offers (create, browse, request)
- **V2:** Broker leaderboard, advanced matching

---

## PROP-5: BRANŻOWE DEAL ROOM CHECKLISTS

### Koncept
Zamiast generycznych 5 typów Deal Room, dodajemy branżowe szablony z gotowymi checklistami specyficznymi dla danego typu transakcji.

### Szablony Branżowe

**Manufacturing Supply Deal:**
- ✓ Technical specification shared
- ✓ Sample request sent
- ✓ Sample received & approved
- ✓ Factory audit scheduled
- ✓ Factory audit completed
- ✓ MOQ (Minimum Order Quantity) agreed
- ✓ Payment terms negotiated (LC/TT/DA)
- ✓ Logistics & Incoterms agreed
- ✓ Quality standards confirmed (ISO, etc.)
- ✓ Contract signed

**SaaS Partnership:**
- ✓ Integration scope defined
- ✓ Technical feasibility confirmed
- ✓ Revenue share model agreed
- ✓ SLA requirements defined
- ✓ Data processing agreement signed
- ✓ API documentation shared
- ✓ Sandbox/test environment provided
- ✓ Go-to-market plan agreed
- ✓ Contract signed

**Distribution Agreement:**
- ✓ Territory defined
- ✓ Product catalog shared
- ✓ Pricing & margins agreed
- ✓ Exclusivity terms negotiated
- ✓ Marketing support defined
- ✓ Minimum purchase commitments
- ✓ Returns & warranty policy
- ✓ Training plan agreed
- ✓ Contract signed

**Consulting Engagement:**
- ✓ Scope of work defined
- ✓ Deliverables listed
- ✓ Timeline agreed
- ✓ Rate/fee structure confirmed
- ✓ IP ownership clarified
- ✓ Confidentiality terms
- ✓ Payment schedule
- ✓ Success criteria defined
- ✓ Contract signed

**Investment Deal (V2):**
- ✓ Pitch deck shared
- ✓ Financial model reviewed
- ✓ Due diligence checklist completed
- ✓ Term sheet drafted
- ✓ Legal review completed
- ✓ Cap table updated
- ✓ Shareholders agreement
- ✓ Funds transfer confirmed

### Custom Templates
- Users mogą tworzyć własne checklists
- Mogą udostępniać jako "Community Templates"
- Rating system dla templates (most useful)
- Top templates promowane w marketplace

### MVP vs V2
- **MVP:** 2-3 basic templates (Manufacturing, SaaS, Consulting) — hardcoded
- **V1.1:** Remaining templates + custom creation
- **V2:** Community marketplace dla templates

---

## PROP-6: EVENT MODE — Integracja z konferencjami

### Koncept
Bridge między offline events (konferencje, targi) a platformą. Masowe pozyskiwanie userów — jeden event = 200-500 nowych kont.

### Funkcjonalności

**6.1. Event Creation (Organizer)**
- Organizator tworzy event w G-BOSS: nazwa, data, lokalizacja, branża, opis
- Generuje unikalne event code / landing page
- Może importować listę uczestników (CSV z emailami)
- Event dashboard: registrations, connections made, Deal Rooms created

**6.2. Pre-Event Networking**
- Uczestnicy rejestrują się przez event code → automatyczny Trial lub login
- AI sugeruje: "Kogo powinieneś spotkać na tej konferencji" (na podstawie profili, kategorii, "Looking for"/"Can offer")
- "Schedule Meeting" — umawianie spotkań przed eventem
- Event-specific feed z uczestnikami

**6.3. During Event**
- QR Code scan → instant connection request (Quick Connect)
- "I'm at [Event Name]" status na profilu
- Real-time: "5 people matching your criteria just checked in"
- Digital business card exchange (scan → full G-BOSS profile)

**6.4. Post-Event Follow-up**
- Automatyczne reminder: "You met 12 people at [Event]. Connect with them?"
- AI-generated follow-up messages based on conversation notes
- "Create Deal Room" prompt dla hot leads
- Event summary: connections made, meetings held, deals started

**6.5. Event Analytics (Organizer)**
- Connections made during event
- Deal Rooms created post-event
- Deals closed (attributed to event)
- ROI calculation for organizer

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Join event | ✅ | ✅ | ✅ | ✅ | ✅ |
| Pre-event suggestions | ❌ | ✅ | ✅ | ✅ | ✅ |
| QR Quick Connect | ✅ | ✅ | ✅ | ✅ | ✅ |
| Post-event follow-up AI | ❌ | ❌ | ✅ | ✅ | ✅ |
| Create event (organizer) | ❌ | ❌ | ❌ | ✅ | ✅ |
| Event analytics | ❌ | ❌ | ❌ | ❌ | ✅ |

### MVP vs V2
- **MVP:** QR Quick Connect (scan → connection request) — standalone, bez event context
- **V1.1:** Basic Event Mode (create event, join, pre-event suggestions)
- **V2:** Full Event Mode z analytics i AI follow-up

---

## PROP-7: ZMIANY W ISTNIEJĄCEJ SPECYFIKACJI

### 7.1. Trial — Zmiana Restrykcji Deal Room

**BYŁO:** Trial NIE MOŻE uczestniczyć w Deal Rooms / być zaproszonym
**JEST:** Trial MOŻE uczestniczyć w Deal Room jako INVITED PARTY (zaproszony przez płacącego usera). Trial NIE MOŻE tworzyć Deal Rooms. Trial NIE MOŻE zamykać dealów (close wymaga płatnego tieru).

**Uzasadnienie:** Deal Room to core value proposition. Jeśli Trial nie może go zobaczyć, nie widzi wartości platformy i nie konwertuje. Pozwalając na uczestnictwo (ale nie tworzenie), pokazujemy wartość i motywujemy do upgrade.

### 7.2. Bounty System — Przeniesienie do MVP V1.0

**BYŁO:** Bounty system w MVP V1.1
**JEST:** Basic bounty (fixed amount only, equal split, no negotiation) w MVP V1.0. Pełne negocjacje bounty w V1.1.

**Uzasadnienie:** Bounty to viral loop — ludzie zapraszają innych bo na tym zarabiają. Bez bounty w V1.0 tracisz najsilniejszy growth mechanism. Basic version (stała kwota, równy podział) jest prosta do implementacji.

### 7.3. QR Quick Connect

**NOWE:** QR code scan → instant connection request. Każdy user ma unikalny QR code w profilu. Skanowanie telefonem → otwiera G-BOSS z pre-filled connection request. Działa na konferencjach, spotkaniach, targach.

**W MVP V1.0** jako standalone feature (bez Event Mode context).

### 7.4. Company Aggregate Page (Read-Only)

**NOWE:** Gdy ktoś szuka firmy "TechCorp", oprócz listy ludzi widzi też agregowaną stronę:
- Nazwa firmy, branża, kraj, wielkość
- Wszyscy ludzie z TechCorp na G-BOSS (z ich rolami i Trust Score)
- Łączna statystyka: X osób, średni Trust Score, Y zamkniętych dealów
- NIE jest to profil firmy — to agregacja ludzi. Firma nie ma własnego konta, statusu, aktywności.
- Pomaga w due diligence: "Czy ta firma jest wiarygodna? Zobaczmy kto z niej jest na G-BOSS i jaką mają reputację."

**W MVP V1.1** (wymaga wystarczającej liczby userów per firma).

---

## ZAKTUALIZOWANY MVP SCOPE PO PROPOZYCJACH

### MVP V1.0 — MUST HAVE (zaktualizowany)
Wszystko co było + zmiany:
- **Trial MOŻE uczestniczyć w Deal Room jako invited** (ale nie tworzyć/zamykać)
- **Basic Bounty system** (fixed amount, equal split, no negotiation, G-BOSS 10% fee)
- **QR Quick Connect** (QR code w profilu, scan → connection request)
- **Deal Intelligence: data collection** (metryki z Deal Rooms logowane do analytics)
- **Public profile link + QR Code** (Reputation Portability basic)
- **2-3 branżowe checklists** w Deal Room (Manufacturing, SaaS, Consulting)

### MVP V1.1 — SHOULD HAVE (zaktualizowany)
Wszystko co było + nowe:
- **Full Bounty negotiation** (propozycje pośredników, final negotiation at close)
- **Email signature widget + Website embed** (Reputation Portability)
- **Basic Event Mode** (create event, join, pre-event suggestions)
- **Company Aggregate Page** (read-only)
- **Warm Intro Marketplace** (create/browse/request intro offers)
- **Custom Deal Room checklists** + remaining templates
- **Deal Intelligence: basic benchmarks** (po 500+ dealów)

### V2.0 — POST-MVP (zaktualizowany)
Wszystko co było + nowe:
- **Full Deal Intelligence** (predictive analytics, Deal Health Score)
- **API Verification** (Reputation Portability)
- **Industry Benchmark Reports** (kwartalne)
- **Full Event Mode** (analytics, AI follow-up)
- **Broker Leaderboard** (Warm Intro Marketplace)
- **Community Template Marketplace** (Deal Room checklists)


---

# DODATKOWE PROPOZYCJE — ZATWIERDZONE DO WDROŻENIA (PROP-8 do PROP-14)

---

## PROP-8: DEAL REPLAY — Nauka z najlepszych dealów

### Koncept
Anonimizowane case studies z zamkniętych dealów (za zgodą obu stron). Krok po kroku pokazują jak rzeczywiście wygląda udana transakcja B2B na G-BOSS. Content którego nie ma NIGDZIE indziej — bo nikt inny nie ma wglądu w prawdziwe negocjacje B2B.

### Funkcjonalności

**8.1. Case Study Opt-In**
- Po zamknięciu Deal Room WON, obie strony dostają prompt: "Czy chcesz udostępnić ten deal jako case study dla społeczności G-BOSS?"
- Opcje: Full details (z nazwami), Anonymized (bez nazw ale z branżą/regionem/wartością), Decline
- OBIE strony muszą zaakceptować — jeden veto = no case study
- Za opt-in: +2 pkt do Trust Score (kategoria Bonusy, jednorazowo max +10 pkt z case studies)

**8.2. Case Study Format**
- Tytuł: "Manufacturing Supply Deal: Poland → Germany (€200k, 34 days)"
- Metadata: branża, region, wartość range, czas trwania, typ Deal Room, liczba pośredników
- Timeline: każdy etap z datą rozpoczęcia/zakończenia i kluczowymi akcjami
- Key Moments: "Dzień 7 — podpisano NDA", "Dzień 14 — pierwsza propozycja", "Dzień 21 — negocjacje cenowe", "Dzień 28 — agreement", "Dzień 34 — deal zamknięty"
- Lessons Learned: co zadziałało, co było kluczowe (generowane przez AI + opcjonalny komentarz stron)
- Anonymized messages/documents excerpts (jeśli full details)

**8.3. Case Study Library**
- Przeszukiwalna biblioteka: filtr po branży, regionie, wartości, czasie
- Sortowanie: most recent, most popular, highest rated
- Rating system: users oceniają case studies (helpful/not helpful)
- Search: "Jak zamknąć deal manufacturing w DACH?"

**8.4. AI-Generated Insights**
- AI analizuje każde case study i generuje insights:
  - "Deale w manufacturing zamykają się średnio 47 dni, ten był 34 — 28% szybszy niż benchmark"
  - "Kluczowy moment: szybkie podpisanie NDA (dzień 7 vs benchmark 14) skróciło cały proces"
  - "Brak propozycji counter-offer — rzadkie dla tej wartości dealów"

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Browse case studies (basic) | ✅ | ✅ | ✅ | ✅ | ✅ |
| Full case study details | ❌ | ⚠️ 3/mo | ✅ | ✅ | ✅ |
| AI insights per case | ❌ | ❌ | ✅ | ✅ | ✅ |
| Submit case study | ❌ | ✅ | ✅ | ✅ | ✅ |
| Priority review of cases | ❌ | ❌ | ❌ | ✅ | ✅ |

### MVP vs V2
- **V1.1:** Basic Deal Replay (opt-in, display, library)
- **V2:** AI-generated insights, advanced search, rating system

### Database
- `case_studies` — id, deal_room_id, is_anonymized, submitted_at, approved_at, title, metadata (JSONB)
- `case_study_consents` — case_study_id, user_id, consent_type (full/anonymous/declined), consented_at
- `case_study_ratings` — case_study_id, user_id, rating (helpful/not helpful)
- `case_study_views` — tracking (for popularity)

### Marketing Value
- Każde case study to content marketing — blog posts, LinkedIn posts, PR
- "Real deals, real results" — social proof najwyższej jakości
- Viral potential: userzy udostępniają swoje case studies na LinkedIn → darmowa reklama G-BOSS

---

## PROP-9: TRUST NETWORK EFFECT — Wizualizacja siły sieci

### Koncept
Oprócz indywidualnego Trust Score, pokazujemy "Network Strength" — łączną siłę całej sieci kontaktów użytkownika. Motywuje do budowania JAKOŚCIOWEJ sieci (nie ilościowej jak LinkedIn).

### Funkcjonalności

**9.1. Network Strength Score**
- Wyświetlany na profilu: "Network Strength: 52,000"
- Kalkulacja: suma Trust Scores bezpośrednich połączeń + weighted suma 2nd degree
  - 1st degree: pełny Trust Score (np. 847 osób × średnio 65 = 55,055)
  - 2nd degree: 20% Trust Score (znacznie więcej osób ale niższa waga)
  - 3rd+ degree: NIE liczone (za słaby wpływ)
- Normalizacja: pokazywane w tysiącach dla czytelności

**9.2. Network Statistics (rozszerzone)**
Na profilu widoczne:
- Bezpośrednie połączenia: 847
- Średni Trust Score w sieci: 65/100
- Łączna wartość dealów zamkniętych przez sieć: €45M
- Liczba ELITE w sieci: 23
- Liczba DIAMOND w sieci: 3
- Reach (do 5 levels): 12,847 osób

**9.3. Network Health Breakdown**
Dashboard analityczny:
- Distribution Trust Score w sieci (histogram)
- Industry breakdown (sieć w manufacturing: 35%, tech: 25%, itd.)
- Geographic breakdown
- Tier breakdown (Member 45%, Partner 35%, VIP 15%, Elite 5%)
- Activity heatmap (jak aktywna jest sieć)

**9.4. Network Comparison**
- "Twoja sieć jest w top 15% wszystkich userów G-BOSS"
- Benchmark vs podobni userzy (branża, region, tier)
- Trend: wzrost/spadek Network Strength w czasie

**9.5. Network Quality Badge**
Dodatkowy badge na profilu oparty na Network Strength:
- 🌱 Seedling (0-5k)
- 🌿 Growing (5k-20k)
- 🌳 Established (20k-50k)
- 🌲 Strong (50k-100k)
- 🏔️ Powerhouse (100k+)

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Basic Network Strength | ❌ | ✅ | ✅ | ✅ | ✅ |
| Network Statistics | ❌ | ⚠️ Limited | ✅ | ✅ | ✅ |
| Network Health Breakdown | ❌ | ❌ | ✅ | ✅ | ✅ |
| Network Comparison | ❌ | ❌ | ❌ | ✅ | ✅ |
| Network Badge | ❌ | ✅ | ✅ | ✅ | ✅ |

### MVP vs V2
- **V1.1:** Basic Network Strength + Statistics + Badge
- **V2:** Health Breakdown, Comparison, advanced analytics

### Database
- `network_metrics` — per user: network_strength, connections_count, avg_trust_score, total_deals_value, last_calculated
- Calculated asynchronicznie (background job daily)
- Cache: Redis, 24h TTL

---

## PROP-10: SMART NOTIFICATIONS — AI priorytetyzacja

### Koncept
Zamiast chronologicznej listy powiadomień, AI priorytetyzuje i kontekstualizuje. Łączy wiele sygnałów w actionable insights.

### Funkcjonalności

**10.1. Priority Levels**
Każde powiadomienie dostaje priority score 0-100:
- 🔴 Urgent (80-100): wymaga akcji w ciągu 24h — deadline, expiring offer, dispute
- 🟡 Important (50-79): ważne ale nie pilne — response needed, stage change
- 🟢 Informational (0-49): dla świadomości — connection accepted, profile view

**10.2. Context Linking**
AI łączy wiele sygnałów:
- "Klaus Schmidt (którego szukałeś 3 miesiące temu) właśnie dołączył do G-BOSS"
- "Anna Nowak (Twoje 2nd degree) dodała do 'Can Offer': PCB Manufacturing — zgodne z Twoim 'Looking for'"
- "Marcus Weber (Twój kontakt) i Klaus Schmidt (target) są na tej samej konferencji TechSummit 2026 w przyszłym tygodniu"

**10.3. Action-Oriented Wording**
- ❌ STARE: "New message from Klaus"
- ✅ NOWE: "Klaus odpowiedział na Twoją propozycję — wymaga decyzji do piątku (3 dni)"
- ❌ STARE: "Stage changed"
- ✅ NOWE: "Deal przeszedł do AGREEMENT — wyślij finalny kontrakt do podpisania"

**10.4. Digest Mode**
- Zamiast wielu małych powiadomień, daily digest dla low-priority
- "W ostatnich 24h: 3 nowe połączenia, 2 profile views, 1 Chain Flow update"
- User może wybrać: real-time (wszystko od razu) / digest (rano o 8:00) / hybrid (urgent real-time, reszta digest)

**10.5. Smart Grouping**
- Grupowanie powiązanych powiadomień: "5 osób zaakceptowało Twoje zaproszenia z konferencji TechSummit"
- Thread'y: wszystkie powiadomienia dotyczące jednego Deal Room w jednym wątku

**10.6. Do Not Disturb**
- Godziny ciszy (np. 22:00-7:00) — tylko urgent przechodzi
- Weekend mode — tylko urgent
- Focus mode — tylko Deal Room messages przez X godzin
- Timezone-aware (automatyczne na podstawie lokalizacji)

**10.7. Notification Learning**
- AI uczy się z zachowań: które powiadomienia user otwiera, które ignoruje
- Dostosowuje priorytety: "User ignoruje profile views → obniż priorytet"
- Personalizacja per user

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Basic priority levels | ✅ | ✅ | ✅ | ✅ | ✅ |
| Context linking | ❌ | ✅ | ✅ | ✅ | ✅ |
| Action-oriented wording | ✅ | ✅ | ✅ | ✅ | ✅ |
| Digest mode | ❌ | ✅ | ✅ | ✅ | ✅ |
| Smart grouping | ❌ | ❌ | ✅ | ✅ | ✅ |
| Do Not Disturb | ✅ | ✅ | ✅ | ✅ | ✅ |
| Notification Learning | ❌ | ❌ | ❌ | ✅ | ✅ |

### MVP vs V2
- **MVP:** Basic priority levels, Action-oriented wording, Do Not Disturb
- **V1.1:** Context linking, Digest mode, Smart grouping
- **V2:** Notification Learning (AI personalization)

### Database
- `notifications` — rozszerzenie: priority_score, context_links (JSONB), is_grouped, parent_notification_id
- `notification_preferences` — rozszerzenie: dnd_hours, dnd_weekends, digest_mode (real-time/digest/hybrid), digest_time
- `notification_learning` — per user: notification_type, action_taken (opened/dismissed/clicked), timestamp

---

## PROP-11: MUTUAL INTEREST DETECTION — Automatyczne wykrywanie dopasowań

### Koncept
AI ciągle skanuje profile i wykrywa mutual interest między userami. Real-time, triggerowany zmianami profili. Różnica od Matchmaker: Matchmaker daje weekly suggestions, Mutual Interest jest natychmiastowy.

### Funkcjonalności

**11.1. Real-Time Profile Scanning**
- Gdy user zmienia profil (dodaje kategorię, update "Looking for", zmienia "Can offer"), AI skanuje wszystkich userów szukających tego
- Background job, asynchroniczny
- Trigger: profile update, new user registration, category change

**11.2. Mutual Interest Notification**
- Gdy wykryto mutual interest: "Ty szukasz dostawcy PCB w Europie Wschodniej. Anna Nowak właśnie dodała 'PCB Manufacturing' do 'Can Offer' i jest w Czechach. Match score: 87%"
- Wysyłane do obu stron (jeśli oba profile publicznie widoczne)
- Priority: High (wymaga akcji)

**11.3. Match Score Breakdown**
- Category match: 40% weight (offering ↔ seeking)
- Geographic fit: 15% weight
- Deal size compatibility: 15% weight
- Trust Score compatibility: 10% weight
- Network overlap: 10% weight
- Timing/activity: 10% weight
- Total: 0-100%

**11.4. Match Dashboard**
- Lista aktywnych matchów
- Status per match: New / Viewed / Contacted / Connected / Deal Started / Closed
- Filtry: by match score, by category, by recency
- "Match History" — wszystkie matche z kimś (czasami wielokrotne)

**11.5. Match Expiry**
- Matche wygasają po 30 dniach bez akcji (żeby lista nie rosła w nieskończoność)
- Można "Archive" matche które nie są relevant
- Można "Snooze" (wróci za X dni)

**11.6. Opt-Out**
- User może wyłączyć Mutual Interest Detection w settings
- Może wyłączyć per kategoria ("Nie interesują mnie już matche dla PCB")

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Mutual Interest notifications | ❌ | ⚠️ 5/mo | ✅ 20/mo | ✅ 100/mo | ✅ Unlimited |
| Match score breakdown | ❌ | ❌ | ✅ | ✅ | ✅ |
| Match dashboard | ❌ | ✅ | ✅ | ✅ | ✅ |
| Real-time (vs daily batch) | ❌ | ❌ | ❌ | ✅ | ✅ |
| Advanced filters | ❌ | ❌ | ❌ | ✅ | ✅ |

### MVP vs V2
- **V1.1:** Basic Mutual Interest Detection (daily batch)
- **V2:** Real-time detection, advanced filters, match dashboard analytics

### Database
- `mutual_interests` — id, user_a_id, user_b_id, match_score, factors (JSONB), detected_at, status (new/viewed/contacted/connected/deal_started/closed/archived/expired)
- `profile_change_events` — dla triggering: user_id, change_type, changed_at (używane przez background job)

---

## PROP-12: DEAL ROOM SPECTATOR MODE — Nauka przez obserwację

### Koncept
Za zgodą obu stron, zamknięty Deal Room może być udostępniony jako "case study" w trybie read-only. Nowi userzy mogą zobaczyć jak wygląda prawdziwy Deal Room.

### Funkcjonalności

**12.1. Spectator Opt-In**
- Przy zamykaniu Deal Room WON: "Udostępnij jako spectator case study?"
- Opcje: Public (wszyscy), VIP+ only, Elite only, Decline
- OBIE strony muszą zaakceptować
- Za opt-in: +3 pkt Trust Score (jednorazowo max +15 pkt)

**12.2. Spectator Mode UI**
- Read-only view Deal Room
- Wszystkie etapy widoczne z timestampami
- Messages anonimizowane (imiona zmienione na "Party A" i "Party B" jeśli anonymized)
- Documents redacted (specific numbers/names zamienione na placeholders)
- Proposals pokazane (values mogą być anonymized jako ranges)
- NDA templates widoczne
- Rating i feedback widoczne

**12.3. Learning Annotations**
- Przy kluczowych momentach AI dodaje annotations:
  - "💡 Party A pierwszy zaproponował NDA — dobra praktyka dla dealów >€50k"
  - "⚠️ 5-dniowa przerwa w komunikacji — mogło spowolnić deal"
  - "✅ Szybka odpowiedź na counter-offer (< 24h) — pokazuje zaangażowanie"

**12.4. Pricing (V2)**
- Public case studies: FREE (marketing content)
- VIP+ case studies: included w subskrypcji VIP/Elite
- Premium case studies ("Top 10 deals of 2026"): €9.99 per case study
- Bundle: "All manufacturing case studies 2026" — €49.99

**12.5. Community Discussion**
- Comments section per case study (paid tiers only)
- Q&A: userzy mogą pytać, strony dealu mogą odpowiadać (opcjonalnie)
- Upvote/downvote komentarzy
- "Lessons learned" community-sourced

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Browse public case studies | ✅ | ✅ | ✅ | ✅ | ✅ |
| Spectator Mode (basic) | ❌ | ⚠️ 2/mo | ✅ 10/mo | ✅ Unlimited | ✅ Unlimited |
| Learning annotations | ❌ | ❌ | ✅ | ✅ | ✅ |
| Premium case studies | ❌ | Pay per | Pay per | ✅ Free | ✅ Free |
| Community discussion | ❌ | ❌ | ✅ Read | ✅ R/W | ✅ R/W |

### MVP vs V2
- **V1.1:** Basic Spectator Mode (read-only view, opt-in flow)
- **V2:** Learning annotations (AI-generated), premium case studies, community discussion

### Database
- `spectator_cases` — deal_room_id, visibility (public/vip/elite), anonymized_level, annotations (JSONB), views_count
- `spectator_case_views` — tracking per user per case
- `spectator_case_comments` — id, case_id, user_id, comment, upvotes, created_at

---

## PROP-13: REPUTATION INSURANCE — Ochrona przed fałszywymi ocenami

### Koncept
Jeśli ktoś dostanie niesprawiedliwą ocenę 1-2★, AI analizuje kontekst i automatycznie flaguje anomalie. Buduje zaufanie do systemu ocen.

### Funkcjonalności

**13.1. Automatic Flagging**
Gdy user dostaje ocenę ≤2★, AI analizuje:
- **Deal authenticity:** Czy deal faktycznie się odbył? (messages exchanged, documents shared, stages completed)
- **Communication pattern:** Czy komunikacja była normalna? (no extreme conflict, no manipulation attempts)
- **Rater history:** Czy rater daje podobne oceny innym? (pattern of 1★ to everyone = red flag)
- **Timing:** Czy ocena była wystawiona normalnie czy w wybuchu emocji (np. 30 sekund po ostatniej wiadomości)?
- **Counter-rating:** Jak druga strona oceniła ratera?

**13.2. Anomaly Detection**
AI wykrywa wzorce:
- "Ten user dał 1★ ostatnim 5 osobom — pattern niesprawiedliwych ocen"
- "Rater i rated byli w sporze przed zamknięciem dealu — konflikt interesów"
- "Rater był stroną przegraną w dispute — możliwa zemsta"
- "Rating wystawiony w 30 sekund po ostatniej wiadomości — impulsywny"

**13.3. Review Queue**
- Flagowane oceny trafiają do review queue
- G-BOSS staff (lub Community Panel dla VIP+) review w ciągu 48h
- Opcje: Keep rating, Remove rating, Modify rating (np. usunąć tekst ale zostawić gwiazdki), Ban rater

**13.4. Appeal Process**
- Rated user może złożyć appeal: "Ta ocena jest niesprawiedliwa bo..."
- Wymaga evidence (screenshots, messages, context)
- Appeal automatycznie flaguje ocenę do review
- Wynik appeal widoczny: "Appeal accepted" / "Appeal rejected"

**13.5. Reputation Shield Badge**
- Users którzy przeszli przez system ochrony i ich reputacja została potwierdzona dostają badge: 🛡️ "Reputation Shield Verified"
- Widoczny na profilu
- Shows system działa i buduje zaufanie

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Automatic flagging | ✅ | ✅ | ✅ | ✅ | ✅ |
| Appeal process | ❌ | ✅ | ✅ | ✅ | ✅ |
| Priority review | ❌ | ❌ | ❌ | ✅ | ✅ |
| Reputation Shield Badge | ❌ | ✅ | ✅ | ✅ | ✅ |
| Detailed anomaly analysis | ❌ | ❌ | ❌ | ❌ | ✅ |

### MVP vs V2
- **V1.1:** Automatic flagging + Appeal process + manual review by G-BOSS staff
- **V2:** Community Panel review for VIP+, Reputation Shield Badge, detailed anomaly analysis

### Database
- `rating_flags` — id, rating_id, flagged_at, reasons (JSONB), status (pending/reviewed/resolved), resolution
- `rating_appeals` — id, rating_id, appellant_user_id, reason, evidence (JSONB), filed_at, status, decision
- `rater_behavior_patterns` — per user: avg_rating_given, low_rating_pattern, dispute_history

---

## PROP-14: CONNECTION STRENGTH DECAY — Relacje wymagają pielęgnacji

### Koncept
Połączenia które nie mają interakcji stopniowo tracą "strength" w grafie. Nie znikają — ale system sugeruje check-in. Promuje aktywne relacje zamiast martwych kontaktów.

### Funkcjonalności

**14.1. Connection Strength Score**
Każde połączenie ma strength score 0-100:
- Nowe połączenie: 50 (neutral starting point)
- Wzrasta: messages exchanged, Deal Rooms together, mutual confirmations, successful intros
- Spada: brak interakcji przez X dni, unanswered messages

**14.2. Decay Algorithm**
- 0-3 miesiące bez interakcji: no decay
- 3-6 miesięcy: -10 pkt
- 6-9 miesięcy: -20 pkt
- 9-12 miesięcy: -30 pkt
- 12+ miesięcy: -50 pkt (max decay)
- Interakcja (message, meeting, deal) resets decay counter

**14.3. Strength Categories**
- 🔥 Active (80-100): Regularna interakcja, silna relacja
- ✨ Warm (60-79): Okazjonalna interakcja, zdrowa relacja
- 💤 Dormant (30-59): Długi czas bez kontaktu, do reaktywacji
- ❄️ Cold (0-29): Bardzo długo bez kontaktu, prawie martwa

**14.4. Reactivation Suggestions**
System sugeruje check-ins:
- "Nie rozmawiałeś z Marcusem od 8 miesięcy. Chcesz wysłać check-in?"
- Template messages: "Cześć [Name], dawno się nie odzywaliśmy. Jak tam [ostatnia rozmowa kontekst]?"
- AI personalizuje template na podstawie historii rozmowy

**14.5. Strength Impact na Chain Flow**
- Chain Flow path scoring uwzględnia connection strength
- Silniejsze połączenia = lepsze paths (wyższe success rate)
- System preferuje paths przez Active/Warm connections

**14.6. Strength Visibility**
- User widzi strength tylko swoich połączeń (prywatność)
- Wizualizacja: kolor obok connection name (🔥/✨/💤/❄️)
- Dashboard: "Connection Health" breakdown

**14.7. Strength Recovery**
- Jedna interakcja nie przywraca pełnej strength
- Stopniowy wzrost: +10 per interaction, max 50 pkt w pierwszym miesiącu reaktywacji
- Wymaga kilku interakcji w czasie żeby wrócić do Active

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Connection Strength display | ❌ | ✅ | ✅ | ✅ | ✅ |
| Decay notifications | ❌ | ✅ | ✅ | ✅ | ✅ |
| Reactivation suggestions | ❌ | ⚠️ Basic | ✅ | ✅ | ✅ |
| Personalized templates | ❌ | ❌ | ✅ | ✅ | ✅ |
| Connection Health dashboard | ❌ | ❌ | ✅ | ✅ | ✅ |

### MVP vs V2
- **V1.1:** Basic strength tracking + decay + notifications
- **V2:** Personalized templates, dashboard analytics, Chain Flow integration

### Database
- `connections` — rozszerzenie: strength_score, last_interaction_at, interaction_count
- `connection_interactions` — connection_id, interaction_type (message/meeting/deal/confirmation), occurred_at
- Background job: daily recalculation decay dla wszystkich connections

---

## PROP-15: ZMIANA — Endorsement Levels (rozbudowane potwierdzenia ról)

### Koncept
Zamiast binarnych potwierdzeń, 4 poziomy endorsement z różnymi wagami i consequences.

### Funkcjonalności

**15.1. 4 Endorsement Levels**

🔵 **"I know this person"** (Basic)
- Weight: ×0.5
- Znaczenie: "Znamy się, ale nie współpracowaliśmy bezpośrednio"
- Consequence jeśli zawiedzie: -1 pkt Trust Score endorsera
- UI color: niebieski

🟢 **"We've worked together"** (Standard)
- Weight: ×1.0
- Znaczenie: "Współpracowaliśmy, mogę potwierdzić profesjonalizm"
- Consequence jeśli zawiedzie: -3 pkt
- UI color: zielony

🟡 **"I can vouch for their expertise"** (Strong)
- Weight: ×1.5
- Znaczenie: "Osobiście gwarantuję ich kompetencje w tej dziedzinie"
- Consequence jeśli zawiedzie: -5 pkt
- UI color: żółty
- Wymaga: min 1 wspólny zamknięty deal LUB min 3 miesiące współpracy

🔴 **"I'd stake my reputation on them"** (Ultimate)
- Weight: ×2.0
- Znaczenie: "Stawiam moją reputację na szali — ta osoba jest prawdziwym profesjonalistą"
- Consequence jeśli zawiedzie: -10 pkt Trust Score + public flag "Endorsement failed"
- UI color: czerwony (ognisty)
- Wymaga: min 3 wspólne zamknięte deale LUB min 2 lata współpracy
- Limit: max 5 Ultimate endorsements rocznie per user

**15.2. Warning Messages**
Przy wyborze Ultimate:
- "⚠️ To jest NAJWYŻSZY poziom endorsement. Jeśli ta osoba zawiedzie, stracisz 10 pkt Trust Score i Twój endorsement będzie publicznie oznaczony jako nieudany."
- "Czy jesteś PEWIEN że chcesz dać Ultimate endorsement?"
- Wymaga potwierdzenia: "Yes, I stake my reputation"

**15.3. Display on Profile**
- Role confirmations pokazują level: "CEO @ TechCorp — Confirmed by 23 people (🔴 3 Ultimate, 🟡 8 Strong, 🟢 10 Standard, 🔵 2 Basic)"
- Ultimate endorsements są prominently displayed
- Lista endorsers z ich levels i dates

**15.4. Endorsement History**
- Publiczna historia endorsements danego usera
- "Historia endorsements" sekcja na profilu
- Jeśli jakiś endorsement "failed" (osoba zbanowana, fraud), widoczne jako historical record z flagą

### Zastąpienie Starych Mnożników
Stare mnożniki: "Znam" ×0.75, "Współpracowałem" ×1.0, "Mogę potwierdzić rolę" ×1.25
**NOWE mnożniki:**
- 🔵 Basic: ×0.5
- 🟢 Standard: ×1.0
- 🟡 Strong: ×1.5
- 🔴 Ultimate: ×2.0

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Give Basic endorsement | ❌ | ✅ | ✅ | ✅ | ✅ |
| Give Standard endorsement | ❌ | ✅ | ✅ | ✅ | ✅ |
| Give Strong endorsement | ❌ | ❌ | ✅ | ✅ | ✅ |
| Give Ultimate endorsement | ❌ | ❌ | ❌ | ✅ | ✅ |
| Ultimate limit/year | - | - | - | 3 | 5 |

### MVP vs V2
- **MVP V1.0:** 4 endorsement levels (zastąpienie istniejącego systemu)

### Database
- `confirmations` — rozszerzenie: endorsement_level (basic/standard/strong/ultimate), endorsement_weight, warning_acknowledged_at
- `ultimate_endorsements_log` — per user: given_count_this_year, failed_count

---

## PROP-16: ZMIANA — Deal Room Milestones z celebracjami

### Koncept
Gamifikacja procesu negocjacji. Ludzie lubią widzieć postęp — celebracje przy każdym etapie budują emocjonalny attachment do platformy.

### Funkcjonalności

**16.1. Stage Transition Celebrations**
Gdy Deal Room przechodzi do kolejnego etapu:
- Mini animation (confetti burst, slight screen effect)
- Progress bar update z animacją
- Notification z pozytywnym tonem: "🎉 Great progress! Deal przeszedł do AGREEMENT"
- Shared celebration — wszyscy participants widzą tę samą animację

**16.2. Deal Closure Celebration**
Przy zamknięciu Deal Room WON:
- Full-screen celebration animation (konfetti, fireworks)
- "🏆 Deal Closed! Congratulations!"
- Statystyki: "Czas trwania: 34 dni | Wartość: €150,000 | 4.9★ rating"
- Shared z pośrednikami (jeśli są): "You contributed to a €150k deal!"
- Option: "Share on LinkedIn" — pre-formatted post

**16.3. Milestone Badges**
Automatyczne badges za kamienie milowe:
- 🥇 "First Deal Closed" — pierwszy deal (permanent badge)
- 🎯 "Quick Closer" — deal zamknięty w <14 dni
- 💎 "Big Deal" — deal >€100k
- 🌟 "Perfect Deal" — 5★ rating z obu stron
- 🤝 "Successful Introducer" — intro prowadzący do zamkniętego dealu
- 🏅 "Deal Streak" — 3 deale zamknięte w ciągu miesiąca

**16.4. Progress Indicators**
- Deal Room ma widoczny progress bar (% completion based on stages)
- Estimated time to close (based on benchmarks)
- Next action highlight: "→ Next: Both parties need to sign NDA"

**16.5. Shared Achievements**
- Gdy uczestnicy deal zamykają razem WON, obaj dostają tę samą badge "Collaboration Champion"
- Building social bonds poprzez shared achievements

**16.6. Audio Feedback (opcjonalne)**
- Cicha dzwoneczka przy stage transition (opt-out w settings)
- Pełny fanfare przy deal closure (opt-out)
- Default: OFF (żeby nie irytować w pracy)

### Tier Availability
Wszystko dla WSZYSTKICH tierów (gamifikacja działa najlepiej gdy wszyscy mają dostęp).

### MVP vs V2
- **MVP V1.0:** Stage transitions, Deal closure celebration, Progress indicators
- **V1.1:** Milestone badges, Shared achievements, "Share on LinkedIn"
- **V2:** Audio feedback, advanced animations

### Database
- `milestone_badges` — user_id, badge_type, earned_at, deal_room_id
- `user_achievements` — aggregated view

---

## ZAKTUALIZOWANY MVP SCOPE — FINAL VERSION

### MVP V1.0 — MUST HAVE
Wszystkie poprzednie features +:
- **4 Endorsement Levels** (Basic/Standard/Strong/Ultimate) — zastąpienie starego systemu potwierdzeń
- **Stage Transition Celebrations** + **Deal Closure Celebration** (PROP-16)
- **Progress Indicators** w Deal Room (PROP-16)
- **Basic Smart Notifications** (priority levels, action-oriented wording, Do Not Disturb) (PROP-10)

### MVP V1.1 — SHOULD HAVE (Sprint 2-3)
Wszystkie poprzednie features +:
- **Deal Replay — basic** (opt-in, display, library) (PROP-8)
- **Trust Network Effect — basic** (Network Strength, Statistics, Badge) (PROP-9)
- **Smart Notifications — advanced** (context linking, digest mode, smart grouping) (PROP-10)
- **Mutual Interest Detection — basic** (daily batch) (PROP-11)
- **Deal Room Spectator Mode — basic** (read-only view, opt-in) (PROP-12)
- **Reputation Insurance** (automatic flagging + appeal process) (PROP-13)
- **Connection Strength Decay** (tracking, notifications, reactivation) (PROP-14)
- **Milestone Badges** + **Shared Achievements** + **Share on LinkedIn** (PROP-16)

### V2.0 — POST-MVP
Wszystkie poprzednie features +:
- **Deal Replay — advanced** (AI insights, advanced search, rating) (PROP-8)
- **Trust Network Effect — advanced** (Health Breakdown, Comparison) (PROP-9)
- **Notification Learning** (AI personalization) (PROP-10)
- **Mutual Interest Detection — real-time** + advanced filters (PROP-11)
- **Deal Room Spectator Mode — advanced** (AI annotations, premium, community) (PROP-12)
- **Reputation Insurance — advanced** (Community Panel, Shield Badge) (PROP-13)
- **Connection Strength — advanced** (templates, dashboard, Chain Flow integration) (PROP-14)
- **Audio Feedback** + **Advanced Animations** (PROP-16)


---

# ANALIZA KOMPLETNOŚCI & BRAKUJĄCE KOMPONENTY KRYTYCZNE

Przegląd requirements wykazał że specyfikacja ma solidne fundamenty ale brakuje kilku KRYTYCZNYCH komponentów żeby projekt mógł być "największy w historii B2B". Poniżej uzupełnienia.

---

# PART X: SYSTEM INTEGRATION ARCHITECTURE

## X.1: Mapa Integracji Systemów

G-BOSS jest systemem SYSTEMÓW. Musi synchronicznie łączyć 15+ zewnętrznych systemów + 5 wewnętrznych baz danych. Oto pełna mapa.

### Zewnętrzne systemy (MVP)

**Identity & Verification:**
- Onfido / Veriff — ID verification (provider-agnostic)
- Trulioo / Sumsub — KYB dla firm (V2)
- Creditsafe / D&B — Business credit reports (V2)

**Payments & Financial:**
- Stripe — subscriptions, Cold Deal payments, G-BOSS Fee collection, payouts dla pośredników
- Stripe Identity — backup ID verification
- Stripe Tax — automatic VAT calculation across EU
- Plaid / Nordigen — Open Banking dla Elite (V2)
- Codat — Accounting integration (V2)

**Communication:**
- AWS SES — transactional email
- Resend (alternatywa) — modern email API
- Twilio — SMS dla MFA, critical notifications (V2)
- SendGrid — marketing/conversion emails
- Postmark — critical delivery (dispute notifications)

**AI & ML:**
- OpenAI API — GPT-4o (reasoning), GPT-4o-mini (high volume), embeddings (text-embedding-3-small/large)
- Anthropic Claude (fallback/alternative dla sensitive reasoning)
- Pinecone — vector database dla semantic search
- LangChain + LangGraph — orchestration
- Replicate (V2) — custom fine-tuned models dla Deal Intelligence

**Data & Storage:**
- Supabase (PostgreSQL 15) — operational data
- Neo4j Aura — social graph, Deep Chain pathfinding
- Redis (AWS ElastiCache) — cache, rate limiting, sessions
- AWS S3 — document storage, vault
- AWS KMS — encryption keys

**Infrastructure:**
- Vercel — frontend hosting
- AWS Lambda — Python AI service
- AWS ECS Fargate (V2) — long-running AI workloads
- Cloudflare — WAF, CDN, DDoS, Bot Management
- Sentry — error tracking
- Datadog — APM, metrics, logs
- PagerDuty — on-call alerting (V2)

**External Data Sources (Shadow Agent v2):**
- OpenCorporates API — company data
- Crunchbase API — investor/startup data
- Google News API / NewsAPI — industry news
- Companies House API (UK), KRS API (Poland), SEC EDGAR (US)

**Auth & SSO:**
- NextAuth.js / Supabase Auth — authentication
- Google OAuth — social login
- LinkedIn OAuth — social login + profile import
- Microsoft OAuth — social login
- Okta / Auth0 (V2 Enterprise) — SSO dla enterprise clients

**Analytics & Tracking:**
- PostHog — product analytics, feature flags, session recording
- Mixpanel (alternatywa) — funnels, retention
- Google Analytics 4 — web analytics
- Hotjar (V2) — UX research

**Legal & Compliance:**
- DocuSign API (V2) — E-signature dla high-value contracts
- HelloSign/Dropbox Sign — backup E-signature
- OneTrust (V2) — consent management, cookie compliance
- TermsFeed (MVP) — privacy policy generation

## X.2: System Integration Patterns

### Pattern 1: Webhook-Driven Integrations
Każdy zewnętrzny system używa webhook pattern dla asynchronicznej komunikacji:

```
Stripe → webhook → API Gateway → Event Bus (SQS) → Worker → Database + Notification
Onfido → webhook → API Gateway → Verification Handler → User Update + Trust Score Recalc
OpenAI → streaming → AI Service → Stream to Client + Cache Response
```

**Reguły webhooków:**
- Idempotency keys (zapobiega duplikacji zdarzeń)
- Signature verification (HMAC) dla wszystkich webhook endpoints
- Retry logic z exponential backoff (Stripe: 3 days, Onfido: 72h)
- Dead letter queue dla failed webhooks
- Webhook audit log (kto, kiedy, co, status)

### Pattern 2: Event-Driven Architecture (EDA)

Zdarzenia domeny płyną przez EventBridge (AWS) lub Supabase Realtime:

**Core Domain Events (MVP):**
- `user.registered` — trigger welcome email, onboarding sequence
- `user.verified` — trigger Trust Score +5, unlock features
- `connection.accepted` — trigger Neo4j sync, notification, reach recalc
- `deal_room.created` — trigger participants notified, stage tracker start
- `deal_room.stage_changed` — trigger celebrations, benchmarks, notifications
- `deal_room.closed_won` — trigger ratings request, bounty calc, case study opt-in, Trust Score recalc
- `bounty.earned` — trigger Stripe payout, notification, statistics update
- `chain_flow.forwarded` — trigger notification, path update
- `confirmation.given` — trigger Trust Score recalc, anti-gaming check
- `subscription.created/updated/canceled` — trigger feature gates update
- `trust_score.threshold_crossed` — trigger badge update, notification
- `dispute.filed` — trigger counterparty notification, mediation queue

**Event Payload Schema (standardized):**
```json
{
  "event_id": "uuid",
  "event_type": "deal_room.closed_won",
  "event_version": "1.0",
  "occurred_at": "2026-04-26T12:34:56Z",
  "actor_user_id": "uuid",
  "entity_type": "deal_room",
  "entity_id": "uuid",
  "payload": { /* event-specific */ },
  "correlation_id": "uuid",
  "trace_id": "uuid"
}
```

### Pattern 3: Saga Pattern dla Distributed Transactions

Deal Room closure to multi-step distributed transaction:
1. Mark Deal Room as CLOSED_WON
2. Collect ratings from both parties (14-day window, compensation if not)
3. Calculate bounty distribution
4. Charge G-BOSS Fee (Stripe)
5. Pay out intermediaries (Stripe Connect)
6. Update Trust Scores (all parties)
7. Generate case study opt-in request
8. Trigger celebrations
9. Archive Deal Room (read-only)

Każdy krok jest idempotent + compensating transaction w razie failure.

### Pattern 4: CQRS dla Read-Heavy Operations

**Write models (PostgreSQL):** Users, Deal Rooms, Transactions — transactional, normalized
**Read models (materialized views + Redis):** 
- User profile summary (dashboard)
- Trust Score breakdown (cached 5min)
- Network statistics (cached 24h)
- Deal Room list z metrics (cached 1min)
- Search indexes (Pinecone, PostgreSQL FTS)

## X.3: Data Consistency Model

**Strong Consistency (PostgreSQL):** Payments, subscriptions, Deal Room state, Trust Score
**Eventual Consistency (Neo4j, Pinecone):** Graph sync, search indexes (acceptable delay 5-30s)
**Weak Consistency (Redis):** Cache, rate limits (TTL-based)

Sync mechanism między Postgres ↔ Neo4j:
- Change Data Capture (CDC) via Supabase Realtime
- Event handler zapisuje do Neo4j w background
- Retry queue dla failed syncs
- Reconciliation job (daily) sprawdza consistency

## X.4: API Gateway & Routing

Wszystkie API calls przez pojedynczy gateway:
- Vercel Edge Functions (middleware) — auth, rate limit, geo-routing
- Rate limiting per user per endpoint
- Request/response logging (PII scrubbed)
- Circuit breakers dla external services (Onfido, Stripe, OpenAI)
- Retry logic z exponential backoff
- API versioning (`/api/v1/`, `/api/v2/`)

---

# PART Y: COMPLETE AI STRATEGY

## Y.1: AI Philosophy

**AI jako Multiplier, nie Replacer.** AI NIE podejmuje decyzji biznesowych — wspiera użytkowników w podejmowaniu lepszych decyzji. Każda rekomendacja AI musi być:
1. **Explainable** — user widzi DLACZEGO AI to zaproponował
2. **Actionable** — konkretne next steps, nie ogólniki
3. **Auditable** — każda decyzja AI jest logowana (ai_generated_content table)
4. **Overridable** — user zawsze może zignorować/zmienić rekomendację

## Y.2: AI Layers — Gdzie AI jest zaimplementowane

### Layer 1: USER-FACING AI (6 Agentów)

| Agent | Role | Tier | MVP/V2 |
|-------|------|------|--------|
| **SCOUT** | Search & Discovery, semantic matching | Member+ | MVP Full |
| **TRANSLATOR** | Multi-language communication, cultural context | Partner+ | MVP Basic |
| **SCRIBE** | Document summarization, action items extraction | Member+ | MVP Full |
| **SHADOW** | Background research, deal briefs | VIP+ | MVP Basic / V2 Full |
| **MATCHMAKER** | Weekly match suggestions | Member+ | MVP Basic / V2 Full |
| **NEGOTIATOR** | Deal Room negotiation assistance | Elite | V2 |

### Layer 2: BACKGROUND AI (Nie widoczne dla usera bezpośrednio)

**Trust Score AI:**
- Anomaly detection w potwierdzeniach (kółka, wzajemna adoracja)
- Fraud detection w transakcjach
- Recommendation patterns analysis
- Confidence scoring dla każdego potwierdzenia

**Chain Flow AI (PathFinder):**
- Optimal path scoring (Dijkstra z custom weights)
- Success prediction per path
- Alternative path generation
- Bounty optimization suggestions

**Deal Intelligence AI (V2):**
- Benchmark calculation per industry/region/value
- Deal Health Score real-time
- Predictive analytics (win probability)
- Pattern extraction z zamkniętych dealów

**Moderation AI:**
- Content moderation (messages, Deal Rooms)
- Spam detection (Cold Deal patterns)
- Prohibited content detection
- Harassment detection w komunikacji

**Reputation Insurance AI:**
- Rating anomaly detection
- Dispute evidence analysis
- Rater behavior patterns
- Auto-flagging podejrzanych ocen

**Mutual Interest Detection AI:**
- Real-time profile scanning
- Match score calculation
- Triggering na profile updates

**Smart Notifications AI:**
- Priority scoring
- Context linking (multiple signals)
- Personalization based on user behavior
- Timing optimization

### Layer 3: PLATFORM AI (Meta-level)

**Admin AI Dashboard (V2):**
- Anomaly detection w platformie (unusual patterns)
- User risk scoring (suspected fraud)
- Churn prediction
- Revenue forecasting
- Content quality monitoring

**AI Ethics Monitor:**
- Bias detection w rekomendacjach Scout/Matchmaker
- Fair access monitoring (czy wszystkie branże są equally served)
- Discrimination detection
- Regular audits raportowane do DPO

## Y.3: AI Technology Stack — Szczegółowy

### Model Selection Strategy

**Proste zadania (80% ruchu) → GPT-4o-mini:**
- Message translation
- Simple summaries
- Category extraction
- Reply suggestions
- Koszt: ~$0.15 per 1M input tokens

**Średnie zadania (15% ruchu) → GPT-4o:**
- Complex conversation summaries
- Natural language search parsing
- Match explanations
- Red flag detection
- Koszt: ~$2.50 per 1M input tokens

**Trudne zadania (4% ruchu) → GPT-4o + extended reasoning:**
- Contract clause analysis (Elite)
- Due diligence briefs
- Predictive analytics
- Complex deal intelligence

**Fallback / Privacy-sensitive (1% ruchu) → Anthropic Claude 3.5 Sonnet:**
- Legal document drafts
- Dispute analysis
- Sensitive business advice
- Case study annotations

### Embeddings Strategy

- **text-embedding-3-small** (1536 dim): user profiles, messages, documents — bulk embeddings
- **text-embedding-3-large** (3072 dim): Deal Room content, case studies — when precision critical
- Vector DB: Pinecone (primary), pgvector (fallback/backup)

### Fine-Tuning Strategy (V2)

**Custom models po zebraniu danych:**
- `gboss-deal-classifier` (fine-tune GPT-4o-mini): klasyfikacja typów dealów, stage predictions
- `gboss-trust-predictor`: predykcja Trust Score na podstawie patterns
- `gboss-match-scorer`: score jakości matchu w Matchmaker

Training data: >10,000 zamkniętych dealów z opt-in (po pierwszym roku).

## Y.4: AI Cost Control Architecture

**Critical dla skali.** OpenAI bez kontroli = bankructwo.

### Cost Layers

**Layer 1: Tier-Based Rate Limiting (hard limits)**
- Member: 20 AI searches/hr, 5 summaries/hr, 20 translations/hr
- Partner: 40/hr, 10/hr, 50/hr
- VIP: 100/hr, 20/hr, 100/hr
- Elite: 500/hr, 50/hr, 500/hr
Hard block przy przekroczeniu (graceful UI message).

**Layer 2: Per-User Monthly Budget (soft limits)**
- Member: $5/mo AI budget
- Partner: $15/mo
- VIP: $50/mo
- Elite: $200/mo
Przy 80% → warning user. Przy 100% → downgrade do GPT-4o-mini. Przy 120% → block do końca miesiąca.

**Layer 3: Global Platform Budget (circuit breaker)**
- Daily platform AI spend limit: $500 (MVP), scalable
- Monthly cap: $10,000 (MVP)
- Przy 90% daily → notify admin + switch all non-critical AI to mini
- Przy 100% → block non-urgent AI, keep critical (fraud detection, moderation)

**Layer 4: Semantic Caching**
- Redis cache dla AI responses
- Cache key = hash(model + prompt + context)
- Similar queries (embedding cosine similarity > 0.95) reuse response
- TTL: 24h dla general, 7d dla translations
- Cache hit rate target: >40%

**Layer 5: Prompt Optimization**
- Minimize system prompts (reuse context via threads)
- Structured outputs (JSON mode) — mniej tokenów niż verbose
- Batch processing dla non-urgent tasks (Matchmaker weekly matches w jednym call)
- Compression: summarize old messages zamiast przesyłać całe wątki

**Layer 6: Model Routing**
- Automatic downgrade: jeśli prompt < 500 tokens → GPT-4o-mini zamiast GPT-4o
- Complexity classifier przed wywołaniem (simple/medium/complex)
- A/B testing modeli per use case (czy mini wystarczy?)

### Monthly Cost Projection (MVP, 500 users)

| Tier | Users | Avg cost/user | Monthly total |
|------|-------|---------------|---------------|
| Trial | 100 | $0.50 | $50 |
| Member | 200 | $0.44 | $88 |
| Partner | 150 | $1.58 | $237 |
| VIP | 40 | $5.62 | $225 |
| Elite | 10 | $23.00 | $230 |
| **Total** | **500** | - | **$830/mo** |

Margin: Subskrypcje €25k MRR, AI cost $830 (~€750) = **3% of revenue**. Bezpieczne.

## Y.5: AI Safety & Hallucination Prevention

**KRYTYCZNE w B2B.** Halucynacja AI = utracone deale, potencjalne pozwy.

### Prevention Strategies

**1. Grounding — AI NIE wymyśla faktów**
- Wszystkie AI responses opierają się na REAL DATA z platformy
- Scout: rezultaty TYLKO z bazy userów G-BOSS (nie z internetu)
- Shadow: cytuje źródła (URL, data, publiczny rejestr)
- Scribe: podsumowuje TYLKO to co jest w konwersacji
- Negotiator: benchmarki TYLKO z faktycznych dealów

**2. Confidence Scoring**
- Każda AI response ma score confidence 0-100
- <60%: "AI jest niepewne — zweryfikuj ręcznie"
- 60-85%: normalna odpowiedź
- >85%: "Wysoka pewność"

**3. Disclaimer System**
- Każda AI response ma footer: "Generated by AI. Verify before making decisions."
- Dla high-stakes features (contract analysis): "⚠️ AI assistance. NOT legal advice. Consult a lawyer."
- Dla finansów: "⚠️ Not financial advice."

**4. Human-in-the-Loop**
- Contract generation → user MUSI review + approve przed signing
- AI suggestions → user MUSI accept/reject
- Automatic ratings/reviews → NIE autopilot, tylko suggestions

**5. Output Validation**
- Structured outputs (JSON schema validation)
- Post-processing filters (PII detection, profanity, confidential info leak)
- Rejection handling: "AI couldn't generate valid response. Try rephrasing."

**6. Audit Trail**
- Każda AI interaction logowana do `ai_generated_content` table
- Zawiera: prompt, response, model used, confidence, user action (accepted/rejected/modified)
- Retention: 90 days (GDPR compliance)
- Użytkownik może dispute AI decision → human review

**7. Bias & Fairness Monitoring**
- Weekly audit: czy Scout/Matchmaker są fair w różnych branżach?
- Demographic analysis: czy tier distribution w matches jest zbalansowana?
- Geographic fairness: czy EU/US/APAC mają equal quality results?
- Report: monthly AI Fairness Report dla DPO

## Y.6: AI Feedback Loop

**User feedback → AI improvement**

Każdy AI output ma feedback buttons:
- 👍 Helpful / 👎 Not helpful
- "Why not helpful?" → options (incorrect / irrelevant / too generic / hallucination / bias)
- Optional text feedback

Feedback aggregated → weekly review → prompt engineering updates → model fine-tuning (V2).

---

# PART Z: DATA PIPELINE & ANALYTICS

## Z.1: Data Flow Architecture

```
USER ACTIONS
    ↓
APPLICATION DB (PostgreSQL) — source of truth
    ↓
CHANGE DATA CAPTURE (Supabase Realtime / Debezium)
    ↓
EVENT STREAM (AWS Kinesis / Supabase Realtime)
    ↓
    ├──→ REAL-TIME PROCESSING (Lambda) → notifications, AI triggers
    ├──→ OPERATIONAL READS (Redis cache, materialized views)
    ├──→ ANALYTICS WAREHOUSE (ClickHouse / BigQuery) — aggregated
    └──→ ML FEATURE STORE (Feast / custom) — training data
```

## Z.2: Analytics Warehouse (V2)

Oddzielna baza dla analytics (NIE zanieczyszcza OLTP):
- **ClickHouse** (rekomendacja) lub **BigQuery**
- Dane z PostgreSQL replikowane codziennie (batch) + real-time (streaming)
- Anonymized dla Industry Benchmark Reports
- Dashboards w Metabase / Looker Studio

Kluczowe tabele analytics:
- `fact_deals` — wszystkie zamknięte deale (grain: per deal)
- `fact_connections` — wszystkie połączenia (grain: per connection)
- `fact_chain_flows` — wszystkie Chain Flow requests
- `dim_users`, `dim_companies`, `dim_industries` — dimensions
- `fact_ai_usage` — AI cost tracking per user per feature

## Z.3: Real-Time Metrics

Dashboard real-time (Datadog / Grafana):
- Active users (last 5 min)
- Deal Rooms created (last hour)
- Revenue today
- AI cost today
- Error rate (last 5 min)
- API latency p50/p95/p99
- Supabase query performance
- Neo4j pathfinding latency
- Pinecone query latency

## Z.4: Alerting

PagerDuty integration:
- **P0 (Immediate):** Platform down, payment system fail, data breach suspected
- **P1 (15 min):** High error rate (>5%), AI budget exceeded, Stripe webhook failures
- **P2 (1h):** Slow queries, cache miss rate high, single feature degraded
- **P3 (next day):** Trend anomalies, minor issues

---

# PART AA: OBSERVABILITY & RELIABILITY

## AA.1: Monitoring Strategy

### Three Pillars of Observability

**Metrics (Datadog):**
- Business metrics: MRR, new signups, deal closure rate, Trust Score distribution
- Technical metrics: latency, throughput, error rate, saturation
- AI metrics: tokens per request, cost per user, cache hit rate

**Logs (Datadog Logs / AWS CloudWatch):**
- Structured JSON logging (one line per request)
- Correlation IDs (request ID + trace ID + user ID)
- Log levels: DEBUG (dev only), INFO (audit trail), WARN (recoverable), ERROR (exceptions), CRITICAL (paging)
- PII scrubbing przed logging
- Retention: 30 days hot, 1 year cold

**Traces (Datadog APM):**
- Distributed tracing end-to-end
- Trace: user click → API gateway → Lambda → Database → Response
- Sampling: 100% dla errors, 10% dla success (scales)

## AA.2: Reliability Targets (SLO)

| Service | Uptime SLO | Latency p95 | Error Budget |
|---------|-----------|-------------|--------------|
| API Gateway | 99.95% | <500ms | 21.6 min/month |
| Authentication | 99.99% | <200ms | 4.3 min/month |
| Deal Rooms | 99.9% | <1s | 43.2 min/month |
| Chain Flow | 99.9% | <2s | 43.2 min/month |
| AI Services | 99.5% | <5s | 3.6h/month |
| Payments (Stripe) | 99.99% | <2s | 4.3 min/month |

## AA.3: Disaster Recovery

**RTO (Recovery Time Objective):** 1 hour for critical services
**RPO (Recovery Point Objective):** 5 minutes max data loss

**Strategies:**
- Multi-AZ Supabase (automatic failover)
- Point-in-time recovery (PITR) — 7 days history
- Daily full backup → AWS S3 Glacier (90-day retention)
- Neo4j Aura — automatic backups every 4h
- Redis — single-AZ (acceptable, cache can be rebuilt)

**Disaster Recovery Runbook:**
1. Incident detection (<5 min via PagerDuty)
2. Status page update (public)
3. Incident commander assigned
4. Recovery plan execution
5. Post-mortem within 48h (blameless)

**Chaos Engineering (V2):**
- Monthly chaos testing (simulate failures)
- Practice: Kill random Lambda, simulate Stripe outage, test DR runbook

## AA.4: Security Monitoring

**Real-time:**
- Failed login attempts per IP
- Unusual API patterns (burst, unusual hours)
- Database query anomalies (N+1, full table scans)
- Privilege escalation attempts

**Weekly:**
- Vulnerability scan (Snyk)
- Dependency audit
- AWS Security Hub findings
- Cloudflare WAF blocked requests

**Monthly:**
- Penetration test (external)
- Access audit (kto ma dostęp do czego)
- Secret rotation
- Compliance check (GDPR, SOC2)

---

# PART BB: MULTI-REGION STRATEGY

## BB.1: Geographic Rollout

**MVP (Poland):** Frankfurt only (eu-central-1)
**V1.1 (DACH + CEE):** Frankfurt (primary) + edge in Dublin
**V2 (Global):** Multi-region deployment:
- EU: Frankfurt (primary)
- UK: London (edge)
- US: N. Virginia (us-east-1) — primary for NA
- US West: Oregon (us-west-2) — edge
- APAC: Singapore (ap-southeast-1) — primary for APAC

## BB.2: Data Residency (GDPR)

**EU users:** data stays in EU (Frankfurt)
**US users:** data in US (Virginia) — DPF certification required
**APAC users:** data in Singapore — local compliance

Data transfer między regionami:
- Encryption in transit (TLS 1.2+)
- Standard Contractual Clauses (SCCs)
- User consent dla cross-region transfer

## BB.3: Latency Optimization

- Cloudflare CDN globally (static assets)
- Vercel Edge Functions (auth, routing)
- Database read replicas per region (V2)
- Pinecone multi-region (V2)

---

# PART CC: COMPLIANCE AUTOMATION

## CC.1: GDPR Automation

**Data Subject Requests (automated workflow):**
- User klika "Export my data" → Lambda generuje JSON/CSV → S3 signed URL (expires 7 days) → email do usera
- SLA: <24h for export
- User klika "Delete my account" → workflow:
  1. Mark account `deleted_at` (soft delete)
  2. 30-day grace period (undo)
  3. Full deletion: PII scrubbed, Deal Rooms anonymized, transactions retained (7 years)
  4. Confirmation email

**Consent Management:**
- OneTrust integration (V2) lub custom solution (MVP)
- Granular consents: cookies, analytics, marketing
- Audit trail każdej zmiany consent
- Withdraw consent → automatic effect

## CC.2: Financial Compliance

**VAT/Tax:**
- Stripe Tax automatic calculation
- VAT registration per EU country (where required)
- Invoice generation with correct VAT per user's location
- Reverse charge mechanism dla B2B EU cross-border

**AML/KYC:**
- Onfido handles basic KYC
- Sanctions screening (ComplyAdvantage V2) dla VIP+
- Suspicious Activity Reports (SAR) workflow
- Transaction monitoring (unusual patterns)

## CC.3: Content Moderation

**Automated (AI):**
- Pre-publish content scan (messages, Deal Rooms, profiles)
- Flagging: harassment, fraud indicators, illegal content, spam
- Action levels: warn, quarantine, auto-remove, report to authorities

**Manual Review Queue:**
- Flagged content → review queue
- Reviewers (G-BOSS staff / community panel for VIP+)
- SLA: <24h review
- Escalation path: reviewer → senior reviewer → legal team

---

# PART DD: BUSINESS CONTINUITY

## DD.1: Backup Strategy

**Critical Data (RPO <5 min):**
- Users, Subscriptions, Payments → continuous replication
- Multi-AZ replication

**Important Data (RPO <1h):**
- Deal Rooms, Messages, Documents → hourly snapshots
- Cross-region replication (V2)

**Analytical Data (RPO <24h):**
- Analytics warehouse → daily snapshots
- Cold storage after 90 days

## DD.2: Incident Response Plan

**Incident Commander role:**
- On-call rotation (V2)
- MVP: founder + lead dev
- Playbooks per incident type

**Communication:**
- Internal: Slack dedicated channel per incident
- External: status.g-boss.com (public status page)
- Users: in-app banner + email for major incidents

## DD.3: Business Continuity Scenarios

**Scenario 1: Stripe outage**
- Fallback: message users, delay payments, process when Stripe restored
- Alt provider (V2): PayU or Adyen as backup

**Scenario 2: OpenAI outage**
- Fallback: Anthropic Claude
- Degraded mode: disable AI features, show user message
- Cache serving stale AI responses (better than nothing)

**Scenario 3: Supabase outage**
- Read-only mode using Redis cache
- Queue writes in SQS, replay when restored
- Status page update

**Scenario 4: Data breach**
- Containment: revoke all sessions, force re-auth
- Investigation: forensics team (external if needed)
- Notification: users (within 72h — GDPR), authorities (UODO)
- Remediation: rotate all secrets, audit, post-mortem

---

# PART EE: ZMIANY DO ISTNIEJĄCEJ SPECYFIKACJI

## EE.1: Dodaje Pattern 5 — AI Guardian

**NOWY AGENT: AI GUARDIAN (background, no direct user interface)**

Funkcje:
- Monitoruje wszystkie AI agents w czasie rzeczywistym
- Wykrywa halucynacje (output validation)
- Blokuje response jeśli confidence < threshold
- Logs anomalies dla review
- Auto-retry z innym modelem jeśli response invalid

Dostępność: Zawsze aktywny (system-wide), nie jest opcjonalny.

## EE.2: Zmiana Security Architecture — dodanie Zero-Trust

**Zero-Trust Security Model:**
- Żadne żądanie nie jest automatycznie zaufane (nawet internal services)
- Mutual TLS między services
- JWT dla każdego API call (także internal)
- Service mesh (V2): Istio / Linkerd
- Least privilege IAM policies

## EE.3: Dodaje Edge Computing Strategy

Vercel Edge Functions używane dla:
- Authentication (faster globally)
- Geo-routing (automatic data residency)
- Rate limiting (per-region)
- A/B testing logic
- Feature flags evaluation

Latency: <50ms globally (vs 200-500ms dla central API).

## EE.4: Observability — Distributed Tracing

**OpenTelemetry** implementation:
- Trace każdego user action end-to-end
- Propagation przez wszystkie services
- Sampling: 100% errors, 10% success, 1% AI calls (expensive)
- Datadog APM jako backend

---

# PART FF: ZAKTUALIZOWANY MVP SCOPE (FINAL)

## MVP V1.0 (Must Have — Sprint 1, 20 tygodni)

Wszystko co było wcześniej plus:
- **System Integration Layer** (webhooks, event bus, circuit breakers)
- **AI Guardian** (background monitoring)
- **AI Cost Control** (3 layers: rate limit, budget, global cap)
- **Semantic Caching** dla AI responses
- **Zero-Trust Security** basics (mTLS, JWT everywhere)
- **Observability** (Datadog, Sentry, structured logging, correlation IDs)
- **Disaster Recovery** podstawowe (PITR, daily backups)
- **GDPR Automation** (data export, deletion workflows)
- **Status Page** (status.g-boss.com)

## V1.1 (Sprint 2-3, 3-4 miesiące po MVP)

Wszystko co było plus:
- **Analytics Warehouse** (ClickHouse lub BigQuery)
- **Chaos Engineering** (monthly tests)
- **AI Fine-Tuning** (custom models po danych)
- **Multi-Region** (edge w Dublinie)
- **Advanced Content Moderation**
- **OneTrust** consent management

## V2.0 (Post-MVP, 6-12 miesięcy)

- **Multi-Region Full** (US, APAC)
- **Enterprise SSO** (Okta, Auth0)
- **Service Mesh** (Istio)
- **Feast Feature Store** dla ML
- **Advanced AI Agents** (Negotiator, Full Shadow)
- **Blockchain Integration** (smart contracts dla escrow — rozważenie)
- **Federated Identity** (Verifiable Credentials)
- **Open Banking Full Integration**

## V3.0 (Vision, 12-24 miesięcy)

**G-BOSS OS (Operating System for Global Business):**
- API Platform for third-party integrations
- White-label solution dla enterprise
- G-BOSS Mobile Apps (iOS/Android native)
- G-BOSS Marketplace (dla AI agents, templates, integrations)
- G-BOSS Academy (edukacja B2B dealmaking)
- G-BOSS Events (large-scale conferences)

---

# FINAL ASSESSMENT — Czy to może być "największy projekt w historii"?

## Dlaczego TAK:

1. **Fundamentalnie inne podejście** — People-First Architecture nie istnieje nigdzie indziej na poważną skalę. LinkedIn nie może tego skopiować bez przebudowy od fundamentów.

2. **Multiple moats (przewagi konkurencyjne):**
   - Data moat: po roku masz unique dataset z real B2B deals
   - Network moat: Deep Chain z reputacją rośnie exponentially
   - Trust moat: Trust Score v3.0 nie można kupić, tylko zarobić
   - Technology moat: 16+ features AI-powered
   - Brand moat: "G-BOSS Verified" staje się standardem
   - Switching cost: user z Trust Score 87 nie odejdzie — traci reputację

3. **Viral growth loops:**
   - Bounty system → ludzie zapraszają bo zarabiają
   - Verification Badge → każdy badge to reklama
   - Case Studies → content który sam się pisze
   - Event Mode → jeden event = 500 userów
   - Invitation codes → referrals automatically

4. **Revenue diversification:**
   - Subscriptions (70-80%)
   - Transaction fees (10-15%)
   - Cold Deal fees (5-10%)
   - Storage/Retention add-ons (3-5%)
   - Case study premium (V2)
   - Industry Reports (V2)
   - API access (V2)
   - White-label (V3)

5. **Defensibility:**
   - Każdy day operation = więcej data moat
   - Network effects accelerate over time
   - Brand recognition jako "the verified B2B platform"
   - Regulatory moat (full GDPR/AML compliance = high barrier dla competitors)

## Co jeszcze warto rozważyć (V3+):

1. **Crypto/Web3 integration** (opcjonalne):
   - Verifiable Credentials (W3C standard)
   - On-chain Trust Score (portability)
   - Token rewards for top contributors
   - Decentralized identity

2. **AI Agents Marketplace:**
   - Third-party developers tworzą AI agents dla G-BOSS
   - Revenue share model
   - Quality control + safety review

3. **G-BOSS Intelligence as a Service:**
   - API dla CRM/ERP integrations
   - Embed Trust Score w zewnętrznych systemach
   - White-label B2B verification

4. **Deal Flow Insurance:**
   - Optional insurance dla dużych dealów
   - Partnership z insurance companies
   - G-BOSS jako distribution channel

5. **G-BOSS Academy:**
   - Edukacja B2B dealmaking
   - Certyfikacje (G-BOSS Certified Dealmaker)
   - Corporate training dla sales teams

## Ostateczna ocena:

**Specyfikacja jest KOMPLETNA i ambitna na poziomie Series A+.**

Z 16 features + 7 PART rozszerzeń (Integration, AI Strategy, Data Pipeline, Observability, Multi-Region, Compliance, Business Continuity) + V3 vision to jest **platforma która MOŻE zmieść rynek B2B**.

Kluczowe ryzyka:
1. **Execution risk** — za dużo features, priorytetyzacja MVP V1.0 kluczowa
2. **Cash burn** — infrastructure ~$1k/mo + AI costs + team = Series A needed
3. **Chicken-and-egg** — Founding Members program mityguje cold start
4. **Regulatory risk** — mityguje poprzez provider-agnostic approach

**Moja rekomendacja:** Executione MVP V1.0 bardzo rygorystycznie (no scope creep), walidacja z 500 users w Polsce, Series A po milestone 2000 users / €100k MRR.


---

# PART GG: USER EXPERIENCE ENHANCEMENTS

## GG.1: Onboarding Concierge (Elite/VIP)

Ludzki concierge przez pierwsze 30 dni dla płacących najwyższe tiery.

**Funkcjonalności:**
- Dedykowany Customer Success Manager (CSM) dla Elite od day 1
- VIP ma dostęp do shared CSM pool (response <4h)
- Kick-off call (30 min) w ciągu 48h od subscription
- 30/60/90 day check-ins
- Priority support queue (<2h response dla VIP, <1h Elite)
- Proactive insights: "Widzę że masz 20 potwierdzeń ale 0 dealów — zaplanujmy call jak to zmienić"

**Tier Availability:**

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| In-app help center | ✅ | ✅ | ✅ | ✅ | ✅ |
| Email support | ❌ | ✅ | ✅ | ✅ | ✅ |
| Priority support (<24h) | ❌ | ❌ | ✅ | ✅ | ✅ |
| CSM shared pool | ❌ | ❌ | ❌ | ✅ | ✅ |
| Dedicated CSM | ❌ | ❌ | ❌ | ❌ | ✅ |
| Kick-off call | ❌ | ❌ | ❌ | ⚠️ Group | ✅ 1:1 |
| 90-day structured onboarding | ❌ | ❌ | ❌ | ⚠️ | ✅ |

## GG.2: Calendar Integration

- Google Calendar, Outlook, Apple Calendar (iCal)
- OAuth connection
- Two-way sync: G-BOSS meetings → Calendar, Calendar events → G-BOSS awareness
- Meeting scheduler w Deal Rooms (Calendly-like)
- Time zone handling automatic
- Availability sharing (VIP+): "Moja dostępność w kolejnych 2 tygodniach"

## GG.3: Two-Way Email Integration (V2)

Response na email notification tworzy wiadomość w platformie:
- Reply-to email address unique per conversation
- Email → parsed → posted as message in Deal Room / conversation
- Threading preserved
- Attachments attached to conversation

Model jak Intercom, Zendesk.

## GG.4: Accessibility (WCAG 2.1 AA Compliance)

**MVP wymaga:**
- Screen reader support (ARIA labels everywhere)
- Keyboard navigation (wszystkie features dostępne bez myszy)
- Color contrast minimum 4.5:1 (7:1 dla text)
- Focus indicators visible
- Alt text dla images
- Captions dla video (Video Introduction)
- No color-only information (icons + text)

**Accessibility Audit:**
- Automated: axe-core, Lighthouse
- Manual: quarterly audit
- User testing z ludźmi z disabilities

## GG.5: Dark Mode

- Auto-detect system preference
- Manual toggle w settings
- Persistent across sessions
- All UI components both modes
- Smooth transition animations

## GG.6: Offline Mode (PWA)

- Service Worker cache strategy
- Offline read: Recent conversations, active Deal Rooms, profile
- Offline compose: messages queued, sent when online
- Clear offline indicator
- Sync status notifications

## GG.7: Time Zone Handling

- All timestamps stored UTC
- Display in user's local time zone (detected + user preference)
- Meeting scheduling: show both participants' time zones
- Deadline notifications: "Due at 5pm YOUR time (8am their time)"
- Response rate calculated using user's local business hours

## GG.8: Multi-Language Conversation

User pisze po polsku → AI Translator automatycznie tłumaczy → odbiorca widzi po angielsku (jeśli ma preferowany język EN).
- Original + translated saved
- Toggle: "View original" / "View translated"
- Per-conversation language preference
- Preserves tone i business terminology

## GG.9: Onboarding Personalization

Różne flow w zależności od roli:

**"CEO/Founder":** Focus on finding investors, strategic partners, vetting people
**"Sales/BD":** Focus on finding buyers, warm intros, deal tracking
**"Investor":** Focus on deal flow, founder assessment, portfolio network
**"Consultant/Advisor":** Focus on expertise showcase, client acquisition
**"Manufacturer":** Focus on distribution network, buyer search, export

Każda ścieżka ma dostosowane:
- Welcome message
- Guided tour highlights
- Quick wins checklist
- Activation missions
- Feature spotlight

## GG.10: UX Primitives

**Empty States:** "No connections yet. Start by importing your contacts or searching for colleagues."
**Loading States:** Skeleton screens dla każdego widoku
**Error States:** Friendly + actionable ("Coś poszło nie tak. Spróbuj ponownie lub skontaktuj się z support.")
**Undo Actions:** 5-sec toast dla destructive actions (delete connection, remove role)
**Keyboard Shortcuts:** ⌘K global search, ⌘N new message, ⌘D new Deal Room
**Voice Input:** Mobile messages (Web Speech API)

---

# PART HH: BUSINESS & GROWTH INFRASTRUCTURE

## HH.1: Competitive Intelligence Framework

**Monitoring konkurencji:**
- LinkedIn Sales Navigator features
- Salesforce Genie / Einstein
- HubSpot / Pipedrive AI features
- Crunchbase platform changes
- Signal Hire, Lusha (intro platforms)

**Response Playbook:**
- Gdy LinkedIn doda feature X → ocena: czy to zagrożenie? (1-10)
- Jeśli >7 → strategic response w 30 dni
- Quarterly competitive review

## HH.2: Partnership Strategy

**Tier 1 Partnerships (strategic):**
- Salesforce AppExchange integration
- HubSpot Marketplace app
- Microsoft Dynamics integration
- Zapier (V2): G-BOSS events → 5000+ apps

**Tier 2 (ecosystem):**
- Stripe App Marketplace
- Calendly integration
- Zoom / Google Meet (video calls in Deal Rooms)

**Tier 3 (distribution):**
- Chambers of Commerce (Poland: KIG, Germany: DIHK, UK: BCC)
- Industry associations
- Trade show organizers

## HH.3: M&A Readiness (Day 1)

**Clean from start:**
- Proper legal entity (sp. z o.o. Poland)
- Clean cap table (founders + ESOP pool 10%)
- All contracts signed and documented
- IP ownership clear (all code from contractors signed off)
- Audited financials from year 1
- Data privacy compliance (GDPR ready)
- SOC 2 Type II roadmap

## HH.4: Investor Portal

**For investors (post-Seed round):**
- Monthly metrics dashboard
- MRR, Growth rate, CAC, LTV, Churn
- Cohort analysis
- Product updates
- Board deck quarterly

Tools: Carta (cap table), PitchBook (market data), custom dashboard.

## HH.5: Pricing Experimentation

**A/B testing framework:**
- Segment users (new signups) into groups
- Different prices: €79 vs €99 dla Partner (same feature set)
- Measure: conversion rate, revenue per user, churn
- Statistical significance (min 500 users per group)
- Decision: optimize price after 60 days

## HH.6: Churn Prevention System

**Trigger-based retention:**
- 7 days inactive → email "We miss you"
- 14 days inactive → in-app notification + feature spotlight
- 21 days inactive → CSM outreach (VIP/Elite)
- 30 days inactive → "Save 30% on your next month" offer
- Cancel button → exit survey → retention offer
- Post-cancel → win-back campaign (30/60/90 days)

## HH.7: Content Marketing Engine

**Automated content:**
- Weekly case study (opt-in dealers)
- Monthly industry report (anonymized data)
- Blog posts: "5 największych błędów w B2B negocjacjach" (evergreen)
- LinkedIn posts (daily): insights from platform data

**SEO Strategy:**
- Programmatic SEO: `g-boss.com/find-suppliers/PCB-manufacturing-poland`
- Target long-tail keywords
- Industry + location + category combinations
- 10,000+ landing pages po roku

## HH.8: Community Building

**G-BOSS Community:**
- Private Slack / Discord dla członków (Partner+)
- Weekly AMAs z founderem / ekspertami
- Member-led events (sponsored by G-BOSS)
- Top Contributors program (recognition + perks)

**G-BOSS Academy (V2):**
- Courses: "B2B Deal Closing", "Effective Networking", "Chain Flow Mastery"
- Certifications: "G-BOSS Certified Dealmaker"
- Corporate training dla sales teams

## HH.9: PR & Media Strategy

**Launch:**
- Product Hunt launch (target: Product of the Day)
- Hacker News "Show HN" post
- TechCrunch pitch (exclusive)
- LinkedIn viral post z founderem

**Ongoing:**
- "G-BOSS Dealmakers Podcast" — monthly
- Speaker at major conferences (TechCrunch Disrupt, Web Summit, SaaStr)
- Guest blog posts (First Round Review, SaaS Mag)
- Awards submissions (Deloitte Technology Fast 50, Forbes 30 Under 30)

---

# PART II: SECURITY & COMPLIANCE ENHANCEMENTS

## II.1: SOC 2 Type II Roadmap

**Phase 1 (MVP):** Basic controls — logging, access control, encryption
**Phase 2 (V1.1):** SOC 2 Type I (point-in-time)
**Phase 3 (V2):** SOC 2 Type II (operational effectiveness over 12 months)

Auditor: Drata / Vanta / Secureframe (compliance automation)

## II.2: ISO 27001 Certyfikacja (V2)

Enterprise customers w Europie oczekują ISO 27001. Timeline: 6-9 miesięcy certyfikacji.

Kontrole:
- Information Security Policy
- Access Control
- Cryptography
- Physical Security
- Operations Security
- Communications Security
- Supplier Relationships
- Incident Management
- Business Continuity
- Compliance

## II.3: Penetration Testing

**Cadence:**
- Quarterly automated (Cobalt.io, HackerOne)
- Annual external penetration test
- Post-major-release pen test (V2)

Report retention: 7 lat.

## II.4: Bug Bounty Program (V2)

HackerOne lub Bugcrowd:
- Rewards: $100-$10,000 based on severity
- Scope: Production only (no staging)
- Safe harbor policy for researchers
- Monthly budget: $5,000 (MVP) → $20,000 (scale)

## II.5: Data Processing Impact Assessment (DPIA)

Przed każdym nowym feature z PII:
- Data flow diagram
- Legal basis verification
- Risk assessment (high/medium/low)
- Mitigation measures
- DPO review and sign-off

Templates i workflows zautomatyzowane.

## II.6: Right to Erasure — Edge Cases

**Problematic scenarios:**
1. User był pośrednikiem w dealu → anonimizuj ale nie usuwaj (wpływ na innych)
2. User wystawił ocenę → anonimizuj rater ("Former Member rated...")
3. User podpisał NDA → zatrzymaj przez 10 lat (legal requirement), anonimizuj PII
4. User był w dispute → zatrzymaj przez 7 lat

**Decision Tree w UI:**
User klika "Delete Account" → workflow pokazuje:
- "Twoje dane zostaną usunięte w ciągu 30 dni"
- "Twoje zamknięte deale będą zachowane zgodnie z prawem (7 lat), ale Twoje imię zostanie zastąpione 'Former Member'"
- "Twoje oceny będą widoczne anonimowo"
- "Twój Trust Score zostanie usunięty"

## II.7: Cross-Border Data Transfer Log

Audit trail wszystkich transferów między regionami:
- Timestamp, source region, destination region, data type, volume, legal basis
- Report monthly dla DPO
- Automated compliance check (alert jeśli transfer bez SCC)

## II.8: Law Enforcement Request Handling

**Protocol:**
1. Request received → Legal team verifies legitimacy
2. Narrow scope assessment (czy request jest valid + minimal)
3. User notification (unless gag order)
4. Data export limited to what's legally required
5. Audit log: who requested, what, when, provided what

Transparency report: yearly (number of requests, compliance rate).

## II.9: End-of-Life User Handling

User dies scenario:
- Next of kin contacts support z death certificate
- Account verification (death cert + ID proof of next of kin)
- Options: Memorialize (read-only, special badge), Transfer (jeśli legal heir), Delete
- Active Deal Rooms: notify other parties, 60-day grace period to close

---

# PART JJ: DEVOPS & PLATFORM ENGINEERING

## JJ.1: Infrastructure as Code — Complete

**Terraform modules dla wszystkiego:**
- AWS resources (Lambda, S3, KMS, SES, CloudWatch, ElastiCache)
- Supabase (Pro account, schema, RLS policies, functions)
- Neo4j Aura (instance, indexes, constraints)
- Pinecone (indexes, API keys)
- Cloudflare (DNS, WAF rules, page rules)
- Vercel (projects, environments, env vars)
- Stripe (products, prices, webhooks)

**Repo structure:**
```
infrastructure/
├── terraform/
│   ├── environments/
│   │   ├── dev/
│   │   ├── staging/
│   │   └── production/
│   ├── modules/
│   │   ├── aws/
│   │   ├── supabase/
│   │   ├── neo4j/
│   │   ├── stripe/
│   │   └── monitoring/
│   └── shared/
```

**GitOps workflow:** PR → Terraform plan → review → merge → auto-apply.

## JJ.2: Secrets Rotation

**AWS Secrets Manager:**
- Database credentials: rotation every 90 days
- API keys (OpenAI, Stripe, Onfido): rotation every 180 days
- Encryption keys (AWS KMS): annual rotation
- JWT signing keys: monthly rotation (with grace period)

**Automated:** Lambda functions trigger rotation, services auto-reload.

## JJ.3: Database Migration Strategy

**Zero-downtime migrations:**
1. Backward-compatible schema changes (add nullable column first)
2. Code deployment reads new + old
3. Data migration (background job)
4. Code deployment uses new only
5. Remove old schema

**Rollback plan** dla każdej migracji.

## JJ.4: Load Testing

**Pre-release dla major features:**
- k6 / Gatling load tests
- Scenarios: 1000 concurrent users, 10000, 50000
- Target: P95 < 1s, P99 < 3s
- Break point identification

**Before Series A milestone (2000 users):**
- Full system load test
- Simulate 10x projected load
- Identify bottlenecks (DB connections, AI rate limits)

## JJ.5: Canary Deployments

**Rollout strategy:**
- 1% of traffic (30 min observation)
- 5% (1h)
- 25% (2h)
- 50% (4h)
- 100%

**Automated rollback** jeśli error rate increase > 0.5% lub latency increase > 20%.

## JJ.6: Feature Flags

**LaunchDarkly / Unleash:**
- Every new feature behind flag
- Can disable w real-time bez deploy
- Gradual rollout per user segment
- A/B testing framework
- Kill switch dla emergency

**Flag naming convention:** `feature.domain.flag_name` (np. `feature.deal_room.elite_vault`)

## JJ.7: Database Connection Pooling

**PgBouncer / Supabase Pooler:**
- Transaction mode pooling
- Max connections: 100 per service
- Connection reuse across Lambda invocations
- Monitoring: pool utilization, wait times

## JJ.8: Cold Start Optimization

**Lambda strategies:**
- Provisioned concurrency dla critical endpoints (auth, payments)
- Keep-warm schedule (every 5 min ping)
- Smaller deployment packages (tree-shaking, smaller dependencies)
- Lambda SnapStart (V2) dla Java services

**Edge Functions (Vercel):** cold start < 50ms zawsze.

---

# PART KK: REGIONAL & LOCAL

## KK.1: Cultural UX Adaptation

**UI variations per region:**
- **Japan:** Formal default, hierarchical display, group achievements highlighted
- **US:** Individual achievement focus, direct language
- **Germany:** Detailed information upfront, formal (Sie) default, high-trust indicators
- **LATAM:** Warm tone, relationship building emphasized
- **Middle East:** Right-to-left UI, prayer time awareness

Controlled via feature flags + user preferences.

## KK.2: Local Payment Methods

**MVP:** Stripe (cards) — EUR, USD, GBP, PLN
**V1.1:** 
- BLIK (Polska) — via Stripe
- SEPA direct debit (EU) — lower fees
- PayPal — trust dla B2C overlap

**V2:**
- WeChat Pay / Alipay (China)
- Apple Pay / Google Pay
- Przelewy24 (Polska)
- iDEAL (Netherlands)
- Klarna (DACH)

## KK.3: Regulatory Compliance per Country

**Polska:**
- KSeF (Krajowy System e-Faktur) — mandatory 2024+
- JPK_VAT raporting
- RODO (GDPR equivalent)

**UK (post-Brexit):**
- MTD (Making Tax Digital)
- UK GDPR
- Companies House compliance

**EU:**
- e-Invoicing directive
- VAT OSS (One Stop Shop) dla cross-border B2C

**US:**
- State-by-state sales tax (Stripe Tax handles)
- CCPA (California)
- SOC 2 common requirement

**Automated compliance** via:
- Stripe Tax
- Sovos / Avalara dla complex scenarios
- Custom rules engine dla edge cases

## KK.4: Regional Pricing (PPP — V2)

**Purchasing Power Parity adjusted:**
- US/UK/Germany: full price
- CEE (Polska, Czechy): 70% of base
- LATAM (Meksyk, Brazylia): 60% of base
- India / Southeast Asia: 40% of base
- Africa: 30-40% of base

**Implementation:**
- Auto-detect user location (IP + profile)
- Show regional price
- Stripe Tax handles currency/VAT
- Prevent arbitrage (same IP region = same price locked)

---

# PART LL: ADVANCED ANALYTICS & INSIGHTS

## LL.1: Product Analytics

**PostHog (recommended):**
- User funnels (registration → verified → active → paying)
- Feature adoption rates
- Session replay (opt-in, GDPR compliant)
- Heatmaps dla key pages
- A/B testing platform
- Retention cohorts

**Custom Events tracking:**
- `profile_completed`
- `first_connection`
- `first_deal_room_created`
- `first_deal_closed`
- `trust_score_milestone_reached`
- `subscription_upgraded`
- etc.

## LL.2: Business Intelligence

**Metabase / Looker Studio:**
- Executive dashboard (founder view)
- Sales dashboard (pipeline, MRR, forecasts)
- Product dashboard (feature usage, NPS)
- Customer Success dashboard (health scores, at-risk users)

**Key reports:**
- Weekly: MRR, new signups, churn, top features used
- Monthly: Cohort retention, LTV, CAC payback
- Quarterly: Market penetration, competitive positioning

## LL.3: User Behavioral Analytics

**Signals monitored:**
- Login frequency
- Feature usage depth
- Message response rate
- Profile edits
- Search patterns
- Deal Room engagement

**Behavioral Scores:**
- Engagement Score (0-100)
- Churn Risk Score (0-100)
- Expansion Revenue Potential (0-100)
- Champion Likelihood (top users = refer others)

**Automated actions:**
- High churn risk → CSM outreach (VIP/Elite) or retention email (others)
- High expansion potential → upsell campaign
- Champion → invite to case study / beta features

---

# PART MM: EMERGENCY & EDGE CASES

## MM.1: Platform-Wide Emergency Procedures

**Data breach suspicion:**
1. Immediate: revoke all sessions, force re-auth
2. Containment: isolate affected systems
3. Investigation: forensics team (external CrowdStrike / Mandiant)
4. Notification: users (<72h per GDPR), UODO, affected parties
5. Remediation: rotate secrets, patch, audit
6. Post-mortem: blameless, public (transparency)

**Regulatory action (e.g., GDPR fine):**
1. Legal team response
2. User communication
3. Financial reserves deployed (minimum 6 months operating costs reserve)
4. Remediation plan

**Founder departure:**
1. Co-founder coverage
2. Key person insurance
3. Documented playbooks (no single point of failure)

## MM.2: User Edge Cases

**Suspicious account patterns:**
- Multiple accounts same person (detected via IP, device fingerprint, behavior)
- Action: merge accounts OR suspend both
- Appeals process

**Fake profile detected after verification:**
- Investigation: was Onfido compromised?
- Retroactive trust removal (all associated confirmations invalidated)
- User ban + public flag

**User held hostage (account takeover):**
- Emergency contacts (set during onboarding)
- Recovery process with manual verification
- Previous session data preserved

**Dispute escalation to court:**
- Deal Room data as evidence (immutable history is key)
- Legal hold suspends normal deletion
- Expert witness from G-BOSS (CTO / legal)

## MM.3: Technical Edge Cases

**Neo4j out of sync:**
- Reconciliation job (daily) compares PostgreSQL ↔ Neo4j
- Alerts if drift > 1%
- Manual remediation via script

**AI provider outage (OpenAI down):**
- Automatic fallback to Anthropic Claude
- Degraded mode if both down (disable AI features, show message)
- Cache serving stale responses (better than nothing)

**Payment provider issue (Stripe down):**
- Block new subscriptions
- Existing subs continue (no charges until Stripe up)
- User communication: "Payment system temporarily unavailable"
- Backup: PayU / Adyen manual process

---

# PART NN: VISION 2030 — WHERE G-BOSS GOES

## NN.1: 5-Year Vision

**2026 (Year 1):** Poland MVP, 500 users, €100k MRR
**2027 (Year 2):** DACH + CEE, 5,000 users, €500k MRR, Series A
**2028 (Year 3):** Western EU + UK, 25,000 users, €3M MRR, Series B
**2029 (Year 4):** US + APAC, 100,000 users, €15M MRR, Series C / IPO prep
**2030 (Year 5):** Global leader, 500,000+ users, €100M+ MRR, IPO or acquisition

## NN.2: Exit Scenarios

**Scenario A: IPO (preferred)**
- Target: 2029-2030
- Requirements: €50M+ ARR, <20% churn, diverse revenue, clean financials
- Comparable: LinkedIn (IPO 2011), Salesforce (IPO 2004)

**Scenario B: Strategic Acquisition**
- Potential acquirers: Microsoft (LinkedIn play), Salesforce (CRM + network), Google (enterprise), Oracle
- Valuation: 10-15x ARR (SaaS standard)
- Target: 2028-2029

**Scenario C: Private Equity / Roll-up**
- Combine z adjacent B2B platforms
- PE firms: Vista Equity Partners, Thoma Bravo

## NN.3: Beyond 2030 — The Platform Vision

**G-BOSS OS — Operating System for Global Business:**

**Ecosystem:**
- API Marketplace (like Salesforce AppExchange)
- Third-party AI agents built on G-BOSS platform
- Industry-specific solutions (GBOSS for Manufacturing, GBOSS for Tech, etc.)
- White-label dla enterprises

**Deep Integrations:**
- Every CRM (Salesforce, HubSpot, Pipedrive)
- Every accounting system (QuickBooks, Xero, SAP)
- Every communication (Slack, Teams, Discord)
- Every document system (Google Workspace, Microsoft 365)

**Verifiable Credentials:**
- Web3 integration: on-chain Trust Score (opt-in)
- Portable reputation across platforms
- Standard dla B2B identity (like "Login with G-BOSS" everywhere)

**Industry Standard:**
- "G-BOSS Verified" jako de-facto standard dla B2B trust
- Featured in Gartner Magic Quadrant
- Required mention w investment term sheets ("must verify on G-BOSS")
- Business school case studies (HBS, INSEAD)

---

# FINAL CHECKLIST — Co zostało sprawdzone

## Technology Coverage
✅ Frontend (Next.js 14, PWA, mobile-responsive)
✅ Backend (NestJS, Python AI Service)
✅ Databases (PostgreSQL, Neo4j, Pinecone, Redis)
✅ Infrastructure (Vercel, AWS, Cloudflare)
✅ AI Stack (GPT-4o, Claude, LangChain, embeddings)
✅ Payments (Stripe, VAT, multi-currency)
✅ Identity (Onfido/Veriff abstraction)
✅ Communication (Supabase Realtime, Email, SMS)
✅ Monitoring (Sentry, Datadog, PostHog)
✅ Security (Zero-trust, KMS, RLS, encryption)

## Feature Coverage
✅ Core features (Profile, Connections, Messages, Deal Rooms)
✅ Trust Score v3.0 z pełną mechaniką
✅ Deep Chain + Chain Flow + Bounty
✅ AI Agents (7: Scout, Translator, Scribe, Shadow, Matchmaker, Negotiator, Guardian)
✅ Verification (4 tiers)
✅ Payments (4 currencies, Founding Members, Enterprise)
✅ Advanced features (Deal Intelligence, Reputation Portability, Events, etc.)

## Business Coverage
✅ Go-to-market strategy
✅ Unit economics
✅ Growth milestones
✅ Exit scenarios
✅ Competitive positioning
✅ Partnership strategy
✅ Pricing experimentation

## Compliance Coverage
✅ GDPR (automated workflows)
✅ AML/KYC
✅ SOC 2 roadmap
✅ ISO 27001 plan
✅ Tax/VAT automation
✅ Data residency
✅ Consent management
✅ Audit trails

## Operations Coverage
✅ Observability (metrics, logs, traces)
✅ Disaster Recovery
✅ Chaos Engineering
✅ Incident Response
✅ Security monitoring
✅ Backup strategy
✅ Multi-region (V2)
✅ Infrastructure as Code

## User Experience Coverage
✅ Onboarding (personalized per role)
✅ Accessibility (WCAG 2.1 AA)
✅ Dark mode
✅ Offline mode
✅ Multi-language
✅ Time zone handling
✅ Keyboard shortcuts
✅ Empty/loading/error states

## Regional Coverage
✅ Multi-currency
✅ Regional pricing (V2)
✅ Local payment methods
✅ Regulatory compliance per country
✅ Cultural adaptation
✅ Multi-language (15 languages)

## Vision Coverage
✅ 5-year roadmap (MVP → IPO)
✅ Platform vision (API marketplace, ecosystem)
✅ Exit scenarios
✅ Industry standard aspiration

---

# KONIEC SPECYFIKACJI

Requirements są kompletne. Pokrywają:
- **16 major features** (Core + 16 PROP additions)
- **14 PARTs rozszerzających** (System Integration, AI Strategy, Data Pipeline, Observability, Multi-Region, Compliance, Business Continuity, UX, Business Growth, Security, DevOps, Regional, Analytics, Emergency, Vision)
- **Full tech stack** (15+ external systems + 5 databases)
- **Complete AI strategy** (7 agents, 3 layers, cost control, safety)
- **Enterprise-grade operations** (SOC 2, ISO 27001, Zero-Trust)
- **Clear roadmap** (MVP V1.0 → V1.1 → V2 → V3 → Vision 2030)

Gotowy do przejścia do design doc.


---

# PART OO: INTELLECTUAL PROPERTY & LEGAL PROTECTION

## OO.1: Trademark Strategy

**Trademark Registrations:**
- **EU:** "G-BOSS" — EUIPO filing (month 1)
- **US:** USPTO filing (month 3)
- **UK:** IPO filing (month 2)
- **WIPO:** Madrid Protocol filing for global (month 6) — 30+ countries

**Protected marks:**
- "G-BOSS" (word mark)
- G-BOSS logo (figurative mark)
- "G-BOSS Verified" (certification mark)
- "Deep Chain" (wordmark — potential genericization risk)
- "Trust Score" (combined trademark usage)

**Domain Portfolio:**
- g-boss.com (primary)
- gboss.com (redirect)
- g-boss.io, .eu, .pl, .de, .co.uk, .us (defensive)
- Common typos (gboos, gboss, etc.)
- Annual renewal managed automatically

## OO.2: Patent Strategy

**Patentable innovations (evaluate):**
- Deep Chain pathfinding algorithm (novel scoring + Neo4j integration)
- Trust Score calculation methodology (unique 5-category weighted system)
- Reputation decay algorithm
- Automatic bounty distribution system
- AI Guardian hallucination prevention

**Process:**
- Patent attorney consultation (month 3)
- Provisional patents (1 year filing window)
- PCT application (international)
- Focus: US, EU, China (largest markets)

**Budget:** €50k year 1, €100k year 2 dla patent portfolio.

**Defensive strategy:** Patent portfolio blokuje kopiowanie przez konkurentów, przynajmniej opóźnia ich o 12-18 miesięcy.

## OO.3: Code & IP Ownership

**Contractor Agreements:**
- IP assignment clauses (all code belongs to G-BOSS)
- No open source w production bez legal review
- Signed before first commit
- Retained dokumenty — 7 years

**Open Source Used:**
- Audit wszystkich dependencies (npm, pip)
- License compliance (MIT, Apache OK; GPL requires care; AGPL avoid)
- Automated scanning (Snyk, FOSSA)
- Monthly dependency update reviews

**Our Open Source (V2):**
- SDK dla G-BOSS API (MIT license)
- Trust Score verification library (open standard)
- Verifiable Credentials schema contributions (W3C)

## OO.4: Contract Protections

**Customer Contracts:**
- Subscription Terms (automatic enforcement via ToS)
- Enterprise MSA (Master Service Agreement) dla >5 seats
- Data Processing Agreement (GDPR Article 28)
- Business Associate Agreement (HIPAA equivalent — V2 dla healthcare)

**Vendor Contracts:**
- Sub-processor agreements (all tech vendors)
- Service Level Agreements (SLAs) z providers
- Data protection obligations
- Termination clauses (data return / deletion)

**Anti-Poaching:**
- Non-solicitation clauses z employees i contractors
- Customer vendors: 12-month non-poach
- Mutual arrangements z partners (Salesforce, HubSpot)

---

# PART PP: FINANCIAL OPERATIONS

## PP.1: Revenue Recognition

**Subscription Revenue:**
- Monthly subs: recognized ratably over month
- Annual subs: deferred, recognized monthly (1/12 each month)
- Founding Members: 50% off recognized, discount not deferred
- Trial period: no revenue (pre-revenue pipeline)

**Transaction Fees (G-BOSS Fee):**
- Recognized when deal closed WON + payout processed
- 10% of bounty pool = recognized revenue

**Bounty Payouts:**
- Liability on balance sheet (obligations to pay)
- Hold until trigger met (meeting/Deal Room/Deal Close)
- Escrow account (Stripe Connect) — client money isolated

## PP.2: Chargeback & Refund Policy

**Subscription Refunds:**
- Within 14 days (EU consumer right): full refund no questions
- 15-30 days: prorated refund if dissatisfied
- 30+ days: no refund but can pause (after 3 months) or cancel

**Stripe Chargebacks:**
- Respond within 7 days
- Evidence: usage data, communication, contract acceptance
- Automatic user suspension on chargeback
- If lost: ban user account

**Cold Deal refunds:**
- If target blocks before deal opens: full refund
- If target reads but declines: 50% refund (within 24h)
- If user initiates cancel: 0% refund

## PP.3: Financial Controls

**Approval workflows:**
- Expenses <€500: founder discretion
- €500-€2,000: co-founder approval
- €2,000-€10,000: board approval (post-Seed)
- >€10,000: board resolution

**Monthly close:**
- Revenue reconciliation (Stripe ↔ Accounting)
- Subscription metrics verification
- Bounty payouts reconciliation
- AI costs reconciliation (vendors vs budget)
- Financial statements within 10 business days

**Auditor:**
- Big 4 (PwC, KPMG, Deloitte, EY) — post Series A
- Smaller firm for MVP stage (PKF, Grant Thornton Poland)

## PP.4: Treasury Management

**Cash reserves:**
- Minimum 6 months operating runway
- Split: 50% high-yield savings, 30% money market, 20% treasury bills
- Emergency fund: 3 months operating costs (immediately accessible)

**Currency management:**
- Revenue in 4 currencies → USD/EUR treasury
- FX hedging dla large commitments (Stripe, AWS annual)
- Natural hedge: revenue mix ≈ cost mix per region

---

# PART QQ: TEAM & ORGANIZATION

## QQ.1: Team Scaling Plan

**MVP Team (Year 1, 500 users):**
- Founder/CEO (visionary, sales, legal)
- Co-founder/CTO (architecture, backend)
- Senior Full-Stack Developer
- Part-time AI/ML Engineer
- Part-time Designer (UX/UI)
- Part-time Customer Success / Legal

**Target team size: 5-6 people, bootstrapped**

**Series A Team (Year 2, 5,000 users):**
- CEO, CTO (existing)
- VP Engineering
- 3-4 Senior Developers
- 2 AI/ML Engineers
- Designer (full-time)
- Head of Customer Success + 2 CSMs
- Head of Marketing
- Head of Sales + SDR
- Operations Manager (finance, legal, HR)
- **Total: ~15-18 people**

**Series B Team (Year 3, 25,000 users):**
- C-level: CEO, CTO, CFO, CPO, COO
- Engineering: VP + 15-20 devs
- AI/ML: 5-6 engineers + Data Science team
- Product: VP + 3 PMs
- Design: Head + 3 designers
- Customer Success: 8-10 CSMs
- Sales: 10-15 (SDRs, AEs, enterprise)
- Marketing: 6-8 (content, performance, PR)
- Operations: 5-7 (finance, legal, HR, IT)
- **Total: ~80-100 people**

## QQ.2: Remote / Hybrid Policy

**MVP & V1:**
- Fully remote team (EU-first)
- Monthly in-person retreats (Warsaw or rotation)
- Async-first communication (Slack, Notion)
- Time zone overlap: 4-5 hours minimum

**Scale (V2+):**
- Hybrid (Warsaw HQ + remote globally)
- Regional hubs: Berlin, London, NYC (post Series B)
- Office optional, WFH default

## QQ.3: Employee Stock Option Plan (ESOP)

**ESOP Pool:**
- 10% at founding
- +5% expansion at Series A (15% total)
- +5% at Series B (20% total)

**Vesting:**
- 4-year vesting, 1-year cliff
- Monthly vesting after cliff
- Acceleration on acquisition (single trigger for founders, double for employees)

**Stock Options dla:**
- All full-time employees
- Key contractors (long-term)
- Advisors (0.25-1% typical)

## QQ.4: Hiring Pipeline

**Sourcing:**
- LinkedIn (senior roles)
- AngelList / Wellfound (startup-inclined)
- Poland: JustJoin.it, No Fluff Jobs
- Germany: Xing, Stack Overflow Jobs
- US: Y Combinator Work at a Startup
- Referrals (bonus €2k for successful hire)

**Selection Process:**
- Screening call (30 min)
- Technical take-home (4-8 hours, paid for senior)
- Technical interview (2h)
- Culture fit interview z founder
- References (3+, incl. manager)
- Offer within 48h of final interview

**Culture:**
- Ownership mentality (every employee is owner)
- Customer obsession
- Ship fast, iterate
- High standards (hiring bar)
- Diversity & inclusion commitment

---

# PART RR: PRODUCT MANAGEMENT INFRASTRUCTURE

## RR.1: User Research

**Methods:**
- **Monthly user interviews (5-10 users):** 30 min, qualitative
- **Quarterly NPS surveys:** all paying users
- **Weekly product analytics review:** PostHog, Mixpanel data
- **Session recordings:** opt-in, privacy compliant
- **A/B tests:** continuous (pricing, UI, features)
- **Feature requests:** Canny / custom solution

**Research Repository:**
- All interviews recorded + transcribed
- Insights tagged (themes, sentiment, user segment)
- Shared internally (Notion / Linear)
- Influences roadmap priority

## RR.2: Product Roadmap

**Communication:**
- **Public roadmap (Canny):** Major features planned
- **Changelog (blog + in-app):** Every release documented
- **Feature voting:** Users vote on priority (VIP/Elite vote counts 2x)
- **Quarterly roadmap update:** Blog post + webinar

**Prioritization Framework:**
- **RICE scoring:** Reach × Impact × Confidence / Effort
- **User segment weighting:** Elite request 3x, VIP 2x, Partner 1.5x, Member 1x
- **Strategic alignment:** Must align with company OKRs

## RR.3: Beta Program

**Founders' Circle (Elite + select VIP):**
- Early access do new features (2 weeks before general)
- Direct line to product team
- Influence roadmap
- Exclusive badge
- Annual meetup

**Regular Beta (opt-in):**
- Feature-specific betas
- Feedback form after each
- Bug reporting
- Recognition (no monetary reward)

## RR.4: Feature Request System

**Canny.io / Aha! / custom:**
- User submits idea
- Public voting
- Categorization
- Response: "Under consideration", "Planned", "In progress", "Shipped", "Won't do"
- Notification when status changes
- Shipped features credit to requestor (with name, if agreed)

---

# PART SS: R&D & INNOVATION

## SS.1: R&D Budget Allocation

**% of revenue w R&D:**
- Year 1: 40% (bootstrapping innovation)
- Year 2: 25% (post Series A, balance growth + R&D)
- Year 3+: 15-20% (scale efficiencies)

**R&D Areas:**
- AI/ML: 50% of R&D budget
- Platform features: 30%
- Infrastructure: 15%
- Research (academic collaborations): 5%

## SS.2: Open Source Strategy

**Publikuje jako open source (V2):**
- G-BOSS JavaScript/TypeScript SDK
- G-BOSS Python SDK
- Trust Score verification library
- Verifiable Credentials schema dla B2B

**Benefity:**
- Developer community goodwill
- Free marketing (GitHub stars)
- Contributions od community
- Standard-setting w branży

**Governance:**
- Community guidelines
- Maintainer team (2-3 internal devs)
- Code of conduct
- Security disclosure process

## SS.3: Academic Partnerships

**Target universities:**
- Poland: Politechnika Warszawska, AGH, UW (compu science)
- EU: Technical University Munich, ETH Zurich, INSEAD (business)
- US: MIT, Stanford, Harvard Business School

**Forms of collaboration:**
- Research projects (trust networks, B2B dynamics)
- Internships program (summer 2-3 PhDs)
- Guest lectures
- Case studies (HBS case on G-BOSS)
- Recruiting pipeline (top graduates)

## SS.4: Innovation Programs

**Internal Hackathons (quarterly):**
- 48 hours, no rules
- Best idea gets €5,000 to prototype
- Winner gets shipped feature credit

**20% Time (V2):**
- Engineers spend 20% on independent projects
- Must report to team monthly
- Best become official projects

**Innovation Lab (V2):**
- Dedicated team exploring emerging tech
- Web3, AR/VR, AI fine-tuning
- Report to CTO quarterly

---

# PART TT: TRUST & SAFETY OPERATIONS

## TT.1: Content Moderation Escalation

**4-tier moderation:**

**Tier 1: AI auto-moderation**
- Spam detection (99% automated)
- Profanity filters
- Prohibited keywords
- Action: auto-block, flag for review

**Tier 2: Community moderation (V2)**
- Reports from users
- Community council (trusted Elite users)
- Review flagged content
- Decision: escalate or dismiss

**Tier 3: G-BOSS Trust & Safety team**
- Full-time moderators (hired Year 2)
- Review escalated cases
- Training: context-aware decisions
- SLA: <24h response

**Tier 4: Legal Counsel + External Review**
- High-stakes cases (legal risk, large users)
- External counsel consultation
- Board awareness
- Public statements if needed

## TT.2: Appeal Process

**Complete workflow:**

1. **User takes action violating policy** (e.g., harassment, fraud)
2. **AI/Moderator action:** Warning, suspension, or ban
3. **User notification:** Email + in-app message with reason + appeal link
4. **Appeal filed:** User submits explanation + evidence (14-day window)
5. **Second review:** Different moderator reviews case
6. **Decision:** Upheld / Modified / Overturned
7. **User notified:** Decision with detailed reasoning
8. **Final appeal:** Escalation to Trust & Safety lead (for permanent bans only)

**Transparency Report:**
- Quarterly: # actions taken, # appeals, overturn rate
- Published publicly (shows fairness)

## TT.3: Harm Reduction

**Mental health indicators:**
- Extreme language patterns
- Expressions of self-harm
- AI-detected distress signals

**Response:**
- Gentle in-app message: "We noticed your message seems concerning. If you need support, here are resources."
- Link to mental health resources (regional: 116 111 Poland, 988 US)
- NOT content removal (that could isolate further)
- Optional human outreach (with consent)

**Training:**
- All moderators trained on sensitive content
- Escalation protocol to professionals
- Resources for moderators' own wellbeing (secondary trauma)

---

# PART UU: SALES ENABLEMENT

## UU.1: Sales Playbooks

**Inbound Sales (from website):**
- Trial signups → 24h welcome call (VIP/Elite target)
- Qualification questions
- Demo flow (30 min guided tour)
- Objection handling scripts
- Closing techniques

**Outbound Sales (V2, post-PMF):**
- Target: Enterprise accounts (50+ seats)
- ICP: Manufacturing, Tech Services w CEE/DACH
- Cold outreach: LinkedIn + personalized email
- Multi-touch sequence (7-10 touches)
- Closing: $50-500k annual contracts

**Partner Sales (V2):**
- Channel partnerships
- Referral commissions (15-20% first year)
- Training programs for partners
- Co-marketing support

## UU.2: Sales Collateral

**Website resources:**
- Pricing page (detailed comparison)
- Case studies (video + written)
- ROI calculator (input: team size, deals/year → output: projected value)
- Demo videos (2 min overview, 10 min deep dive)
- FAQs by tier

**Sales documents:**
- One-pager (key benefits, for decision-makers)
- Technical whitepaper (dla IT/security review)
- Security overview (certifications, practices)
- GDPR compliance document
- Integration guides (Salesforce, HubSpot)

## UU.3: Sales Training

**Onboarding (new hires):**
- Week 1: Product knowledge (features, tiers, use cases)
- Week 2: Sales methodology (SPIN, Challenger)
- Week 3: Shadow experienced reps
- Week 4: Start with warm leads only
- Month 2+: Full pipeline

**Ongoing:**
- Monthly training (new features, competitive intel)
- Quarterly role-plays
- Annual sales kickoff

## UU.4: ROI Calculator

**Interactive tool na stronie:**

**Input:**
- Team size
- Average deal size
- Deals per year
- Current CAC
- Close rate

**Output:**
- Estimated G-BOSS ROI: X% improvement
- Projected additional deals: Y
- Projected additional revenue: €Z
- Investment: €A
- Net benefit: €B
- Payback period: C months

**Example:** Team of 10 sales people, avg deal €50k, 50 deals/year:
- With G-BOSS: +20% deal close rate = 60 deals
- Additional revenue: €500k
- Investment: €1,000/month (10 × €99 Partner) = €12k/year
- ROI: 41.6x

---

# PART VV: ADVANCED EDGE CASES & SCENARIOS

## VV.1: Multi-Account Detection

**Signals:**
- Same IP (same VPN/proxy)
- Same device fingerprint
- Same payment card (hashed)
- Similar writing style (AI analysis)
- Same LinkedIn connected to multiple accounts

**Action:**
- Low confidence: Warning message
- Medium: Require additional verification (video call)
- High: Merge accounts or suspend both pending review

## VV.2: Account Recovery (Lost Access)

**Standard:**
- Forgot password: email reset
- Lost 2FA: security questions + email verification
- Phone changed: contact support with ID verification

**Account takeover suspected:**
- Immediate: revoke all sessions
- Recovery: requires video call + ID re-verification
- Notification: all associated emails, connections
- Audit log review

**Permanent lockout prevention:**
- Recovery codes generated at 2FA setup (10 codes)
- Emergency contacts (optional): 2 trusted contacts who can vouch
- Executor access (V2): for legal heirs if user incapacitated

## VV.3: Subscription Edge Cases

**Multiple subscriptions:**
- Business user on personal card → migration path to business
- Enterprise signs up without knowing user already subscribed → merge

**Payment failures:**
- Card expired: 14 days grace, daily reminder
- Insufficient funds: 3 retry attempts over 10 days
- Decline: downgrade to Trial (with data preserved 30 days)

**Dispute / chargeback:**
- Auto-suspend account
- Evidence submission to Stripe
- If user wins: reinstate + apologize
- If user loses: permanent ban + public record

## VV.4: Regulatory Scenarios

**Sudden GDPR enforcement (fine):**
- Immediate: legal review, remediation plan
- Communication: transparent to users
- Financial: reserve (minimum 10% ARR) for potential fines

**New regulation (AI Act EU):**
- Compliance team monitors regulations
- 6-month preparation window typical
- Automated updates to terms/practices

**Geographic ban (e.g., sanctioned country):**
- User location checked at login (IP + profile)
- Auto-suspension if in sanctioned list
- Account preserved for reactivation when lifted

## VV.5: AI Ethical Dilemmas

**Scenario 1: AI suggests connection that user finds offensive**
- User feedback logged
- AI training update
- Apology + remedy to user

**Scenario 2: Shadow Agent finds public data that user considers private**
- Review request process
- Human review if borderline
- Remove from Scout results if user requests

**Scenario 3: AI Matchmaker shows bias (fewer matches for certain demographics)**
- Monthly fairness audit
- Retraining if bias detected
- Public disclosure in Fairness Report

---

# PART WW: LONG-TERM VISION (Beyond V3)

## WW.1: Platform Network Effects

**Ultimate goal:** G-BOSS becomes de-facto infrastructure dla B2B trust globally.

**Indicators of success:**
- "G-BOSS Verified" mentioned in investment term sheets
- Major conferences require G-BOSS profile for attendance
- Business schools teach "G-BOSS Deep Chain methodology"
- Government regulators reference Trust Score w compliance
- Competitors try to integrate z G-BOSS API rather than compete

## WW.2: Platform Evolution Beyond B2B

**Natural extensions:**
- **B2G (Business-to-Government):** Public procurement, contractor vetting
- **B2I (Business-to-Investor):** Fundraising, due diligence platform
- **B2E (Business-to-Enterprise):** Large corp vendor management

**Geographic expansion beyond English-speaking world:**
- India (massive market, English-friendly)
- China (partnership with local player due to regulations)
- Middle East (UAE, Saudi — business hubs)
- Africa (Nigeria, Kenya, South Africa — growing tech sectors)

## WW.3: Technological Leaps

**Emerging tech integrations (V3+):**
- **AR/VR:** Virtual Deal Rooms (Meta Quest integration)
- **Quantum-safe encryption:** Future-proofing
- **Decentralized identity (DID):** W3C standard implementation
- **Autonomous AI agents:** AI represents user in negotiations (with oversight)
- **Blockchain smart contracts:** Automated deal execution

## WW.4: Social Impact

**G-BOSS for Good:**
- Free subscriptions for NGOs, social enterprises
- Verified Social Impact badge for certified B-corps
- Annual grant program (€100k) for impact startups using platform
- Carbon-neutral platform commitment

**Impact metrics tracked:**
- Deals enabling renewable energy
- Cross-border trade (emerging markets)
- Female founder connections facilitated
- Underrepresented founder visibility boost

---

# FINAL CERTIFICATE OF COMPLETENESS

## Ostateczna weryfikacja:

### Wymagania funkcjonalne (business):
✅ Core platform (profile, connections, messaging, deals)
✅ Trust Score v3.0 (complete)
✅ Deep Chain + Chain Flow (complete)
✅ Bounty System (complete)
✅ Deal Rooms (6 stages, multi-party, templates)
✅ Cold Deal System
✅ Verification (4 tiers, multiple providers)
✅ Subscriptions (4 tiers + Founding Members)
✅ 7 AI Agents (Scout, Translator, Scribe, Shadow, Matchmaker, Negotiator, Guardian)
✅ 16 PROP enhancements (complete features)
✅ Analytics & reporting

### Wymagania niefunkcjonalne (operations):
✅ Security (Zero-trust, encryption, compliance)
✅ Performance (SLOs, latency targets)
✅ Scalability (multi-region plan)
✅ Reliability (DR, chaos engineering)
✅ Observability (metrics, logs, traces)
✅ Compliance (GDPR, SOC 2, ISO 27001 roadmap)
✅ Accessibility (WCAG 2.1 AA)

### Wymagania biznesowe (business):
✅ Pricing strategy (4 tiers, 4 currencies, Founding Members)
✅ Go-to-market (4-phase geographic rollout)
✅ Unit economics (ARPU, CAC, LTV)
✅ Revenue diversification (subs, fees, add-ons)
✅ Partnerships strategy
✅ Competitive intelligence
✅ Exit scenarios

### Wymagania organizacyjne (team):
✅ Team scaling plan (MVP → Series B)
✅ Remote/hybrid policy
✅ ESOP structure
✅ Hiring pipeline
✅ Culture principles

### Wymagania prawne (legal):
✅ IP protection (trademark, patent)
✅ GDPR automation
✅ Financial compliance (VAT, AML)
✅ Contract templates
✅ Dispute resolution

### Wymagania innowacyjne (R&D):
✅ AI strategy (3 layers)
✅ Open source plan
✅ Academic partnerships
✅ Innovation programs

### Wymagania operacyjne (ops):
✅ Infrastructure as Code
✅ CI/CD & deployments
✅ Disaster Recovery
✅ Customer Success operations
✅ Sales enablement
✅ Product management infrastructure

## PODSUMOWANIE

**Requirements teraz pokrywają:**
- 16 major features + 16 enhancements
- 22 PART sekcje rozszerzające
- 500+ specific requirements
- Full 5-year roadmap
- Complete tech stack integration
- Complete AI strategy
- Complete compliance framework
- Complete business strategy
- Complete organizational plan

**Plik ma ~5000+ linii.** To jest NAJBARDZIEJ KOMPLETNA SPECYFIKACJA B2B PLATFORMY jaką widziałem.

## Moja finalna rekomendacja:

**STOP dodawania. Specyfikacja jest KOMPLETNA.**

Każda dodatkowa sekcja na tym etapie to overthinking. Następny krok: Design Document, który przetłumaczy te wymagania na konkretną architekturę techniczną, schematy, API contracts, i implementation plan.

Jeśli coś okaże się brakujące podczas implementacji — można dodać iteracyjnie. Ale obecnie: requirements są kompletne na poziomie "największy projekt w historii B2B".

Status: **READY FOR DESIGN PHASE** ✅


---

# PART XX: INNOVATION ZONE — Strefa Startupów, Nowości i Inwestycji

## XX.1: Koncept

**Innovation Zone to oddzielna strefa na platformie G-BOSS**, gdzie startupy, wynalazcy, founderzy i firmy prezentują swoje projekty, innowacje i szukają inwestorów, partnerów strategicznych lub early adopters. Jest to rozszerzenie modelu Public Offers ale dedykowane dla innowacji i venture capital ecosystem.

**Kluczowa różnica od głównej platformy:**
- Główna platforma: B2B deals między ustalonymi firmami (kupno/sprzedaż, partnerstwa, distribucja)
- Innovation Zone: prezentacja nowych pomysłów, fundraising, early-stage deals, hype builders

**Inspirowane modelami:**
- Product Hunt (discovery)
- Kickstarter / Indiegogo (crowdfunding signaling)
- AngelList (investor marketplace)
- Crunchbase (startup data)
- Y Combinator Demo Day (curated showcases)

## XX.2: Typy Postów w Innovation Zone

### XX.2.1: Pitch Post
Typowy post startupu szukającego inwestorów:
- **One-liner (140 znaków)**: "Verified B2B networking platform redefining trust in global trade"
- **Problem** (500 znaków): jaki problem rozwiązujemy
- **Solution** (500 znaków): nasze rozwiązanie
- **Traction** (opcjonalne): MRR, users, growth metrics
- **Team** (linki do profili G-BOSS founderów/kluczowych członków)
- **Ask**: co szukamy (Seed round €500k, Strategic partner, Early adopters, etc.)
- **Deck attachment** (opcjonalny PDF, watermarked)
- **Video pitch** (opcjonalny, max 3 min)
- **Categories**: SaaS, FinTech, HealthTech, DeepTech, etc.
- **Stage**: Pre-seed / Seed / Series A / Series B+
- **Location**: HQ + operating regions

### XX.2.2: Product Launch Post
Dla startupów i firm launching nowy produkt/feature:
- **Product name + tagline**
- **Screenshots/video** (max 5 images, 1 video)
- **Key features** (bullet list)
- **Problem solved** 
- **Target audience**
- **Pricing** (jeśli dostępne)
- **Launch date**: now live / coming soon (with countdown)
- **CTA**: "Try it", "Request demo", "Partnership inquiry"
- **Industry tags**
- **Reactions**: 🚀 Excited, 💡 Interesting, 🤝 Want to partner, 💰 Want to invest

### XX.2.3: Innovation Showcase Post
Dla wynalazców / R&D / patentów:
- **Innovation title**
- **Description** (technical + business)
- **Stage**: Concept / Prototype / Patent pending / Patented / Commercial
- **Industry applications**
- **Looking for**: Co-founders / Investors / Licensees / Manufacturers
- **IP status**: Protected / Open / Negotiable
- **Technical specs** (attached PDFs, diagrams)
- **Demo video** (opcjonalny)

### XX.2.4: Investor Looking Post
Dla inwestorów publikujących thesis/criteria:
- **Investor profile**: Angel / VC / Family Office / Corporate VC
- **Investment thesis**: co szukamy
- **Stage preference**: Pre-seed / Seed / Series A / etc.
- **Check size range**: €10k-50k / €50k-250k / €250k-1M / €1M+
- **Geographic focus**: EU / US / Global
- **Industry focus**: SaaS, FinTech, etc.
- **Value-add**: co wnoszę poza kapitałem (network, expertise, follow-on)
- **Portfolio companies** (public showcase)
- **Response time commitment**: "Respond to all within 7 days"

### XX.2.5: Partnership / Acquisition Interest Post
Dla korporacji szukających innowacyjnych firm:
- **Corporate buyer profile**
- **Strategic interest**: M&A / Partnership / Licensing / Investment
- **Budget range**
- **Integration timeline**
- **What we offer**: distribution network, capital, expertise
- **Specific criteria**: revenue threshold, technology focus, team size

## XX.3: Discovery & Matching Engine

### XX.3.1: AI-Powered Matching
System automatycznie dopasowuje postów do odpowiednich odbiorców:

**Dla startupów publikujących Pitch Post:**
- AI analizuje content
- Dopasowuje do inwestorów z matching thesis (stage, industry, geography, check size)
- Wysyła notifikację do top 20 matched investors
- "5 investors matching your criteria were notified"

**Dla inwestorów publikujących thesis:**
- AI analizuje criteria
- Dopasowuje do startupów pasujących do thesis
- Weekly digest: "10 new pitches matching your criteria"
- Real-time notifications dla VIP/Elite

**Matching factors:**
- Industry overlap (category match): 25%
- Stage alignment: 20%
- Geography: 15%
- Check size compatibility: 15%
- Team Trust Score: 10%
- Traction/metrics: 10%
- Network overlap (warm intros possible): 5%

### XX.3.2: Smart Feed
Innovation Zone ma własny feed:
- **For You (AI-personalized)**: posts matching user's profile + interests
- **Trending**: najnapularniejsze (reactions, views, saves ostatnie 7 dni)
- **Latest**: chronologiczne
- **Categories**: filter po industry, stage, type
- **Saved**: zapisane do późniejszego przeglądania
- **Following**: posts od followed founders/investors

### XX.3.3: Scout Search Integration
AI Scout (już w specyfikacji) rozszerzony o Innovation Zone:
- Natural language queries: "Show me Polish SaaS startups raising seed round"
- Results: matched pitches + relevant founders
- Filtered search: stage, industry, region, traction

## XX.4: Interakcje w Innovation Zone

### XX.4.1: Reactions (Lightweight Engagement)
- 🚀 **Excited** — widzę potencjał
- 💡 **Interesting** — warto obserwować
- 🤝 **Want to partner** — zainteresowany współpracą
- 💰 **Want to invest** — zainteresowany inwestycją (tylko verified investors)
- 👁️ **Watching** — follow dla updates

Reactions są publiczne (pokazuje social proof) i wpływają na ranking postów.

### XX.4.2: Comments & Q&A
- Publiczne komentarze (moderowane)
- Q&A section: community pyta, founder odpowiada
- Endorsed answers: founder oznacza najlepsze odpowiedzi
- Upvote/downvote komentarze

### XX.4.3: Direct Interest Signal
- Button **"Express Interest"** — prywatne message do founderów
- Template-based: "I'm interested in [investing / partnering / licensing]. Let's talk about [specific aspect]."
- Wymaga G-BOSS verified profile
- Widoczne dla founderów w dashboardzie (priorytetowane)

### XX.4.4: Request Deep Dive
Dla serious interest:
- Button **"Request Deep Dive"** — oficjalne zainteresowanie
- Automatycznie tworzy prywatny Deal Room (typ: Investment Deal)
- Founder decyduje czy accept request
- Jeśli accept: pełny access do materials (pitch deck bez watermark, financial data, etc.)
- Jeśli decline: polite message template

### XX.4.5: Follow Function
- Users mogą follow founderów, inwestorów, firmy
- Notifications: new posts, updates, milestones
- Feed personalization based on follows

## XX.5: Szczególne Features

### XX.5.1: Founder Verification Badge
Weryfikacja że osoba rzeczywiście jest founderem:
- **Self-declared**: profile mówi "Founder @ CompanyX"
- **Verified**: potwierdzone przez community lub dokumenty (equity docs, cap table excerpt)
- Badge: 🏢 Verified Founder + company name
- Dla Innovation Zone wymagany dla publikowania Pitch Posts

### XX.5.2: Investor Verification
Accredited investor check (regulacyjne):
- **US**: Regulation D 506(c) requirements
- **EU**: MiFID II professional client classification
- **Self-certification** + documented proof (income, assets, portfolio)
- Badge: 💰 Verified Investor
- Required dla "Want to invest" reactions i Investment Deal Rooms

### XX.5.3: Pitch Post Visibility Tiers

**Free Tier (Member+):**
- Post visible dla wszystkich G-BOSS users
- Standard feed placement
- Basic analytics (views, reactions)
- 1 active pitch at a time

**Premium Tier (€99 one-time, Partner+):**
- Featured placement (top of feed for 7 days)
- Highlighted in weekly digest
- Advanced analytics (who viewed, from what tier)
- Direct investor notifications to top 50 matched
- Up to 3 active pitches

**Elite Pitch (€499 one-time, VIP+):**
- Premium + hero banner placement
- Editorial review & AI-polished presentation
- Personal intro to top 10 matched investors
- Video pitch hosted + promoted
- Demo Day inclusion (quarterly events)
- Up to 5 active pitches

### XX.5.4: Demo Day Events (Quarterly)
Curated events (w V2):
- Top 20 pitches per quarter
- Live streaming event
- Q&A with investors
- Networking afterparty (virtual or in-person)
- "G-BOSS Demo Day Alumni" badge
- Wymaga Elite Pitch submission

### XX.5.5: Startup Accelerator Connection
Partnerships z accelerators (Y Combinator, Techstars, etc. — V2):
- Accelerator partners się wlaściwie w G-BOSS
- Alumni networks pokazane
- Apply to accelerators bezpośrednio z G-BOSS
- Badge: 🎓 YC Alumni, Techstars Graduate, etc.

### XX.5.6: Cap Table Visibility (Opcjonalne, V2)
Dla transparentności:
- Founders mogą opcjonalnie pokazać simplified cap table
- Ownership %, investor types, option pool
- Visibility: Public / Verified investors only / Private (w rozmowach)
- Integration z Carta / AngelList (V2)

### XX.5.7: Milestone Updates
Founderzy publikują updates:
- New funding closed
- Product milestones (launches, major features)
- Team updates (key hires)
- Partnerships signed
- Revenue milestones (€100k ARR, €1M ARR)
- Pressed coverage

Followers dostają notifications. Buduje momentum i social proof.

### XX.5.8: Startup Leaderboard
Publiczny ranking:
- **Most engaged pitches** (reactions, views)
- **Fastest growing** (momentum ostatnie 30 dni)
- **Funded in 2026** (public track record)
- **By industry**: Top 10 SaaS, Top 10 FinTech, etc.
- Badges dla top performers

## XX.6: Model Ekonomiczny Innovation Zone

### XX.6.1: Dla Startupów (publikujących)
- **Free tier**: included w Member+ subscription
- **Premium Pitch**: €99 one-time per post
- **Elite Pitch**: €499 one-time per post
- **Milestone updates**: free dla active Premium/Elite pitches
- **Demo Day inclusion**: €1,500 fee (limited to top 20 per quarter)

### XX.6.2: Dla Inwestorów (czytających)
- **Investor Verification**: €49 one-time (AML/KYC process)
- **Deal flow dashboard**: included w VIP/Elite subscription
- **Early access to pitches** (24h before public): VIP/Elite only
- **Direct intros to founders**: included w VIP/Elite
- **Advanced analytics**: Elite only

### XX.6.3: Success Fees (V2)
Jeśli deal się zamknie przez G-BOSS Innovation Zone:
- **Equity deals (investment):**
  - €10k-100k: 2% success fee z wartości transakcji
  - €100k-1M: 1.5%
  - €1M-10M: 1%
  - €10M+: 0.5% (negotiable)
- **Strategic partnerships**: flat fee €500-5000 per closed partnership
- **M&A (V2)**: standard investment banker fees (1-3%)

### XX.6.4: Verification Fees
- **Accredited Investor verification**: €49 (Onfido + financial proof)
- **Founder verification**: €29 (basic) / €99 (enhanced with cap table review)
- **Company due diligence report** (for investors): €199 (comprehensive report)

## XX.7: Ochrona Własności Intelektualnej

### XX.7.1: Confidentiality Options
Tytuły postów są publiczne, ale:
- **Full content public** (standard)
- **NDA Required** (V2): user musi podpisać NDA before accessing pitch deck
- **Invitation only** (V2): founder wybiera kto może zobaczyć (targeted investors)

### XX.7.2: Watermarking
Pitch decks automatically watermarked:
- Visible watermark: "Shared with [Viewer Name] via G-BOSS - Confidential"
- Invisible digital watermark dla leak detection
- Download tracking (audit log)

### XX.7.3: IP Protection Disclaimers
Każdy post ma disclaimer:
- "Ideas and content shared are protected under copyright law"
- "Do not share outside G-BOSS without permission"
- "Violations may result in legal action"
- Users acknowledging posts sign implicit NDA (T&C)

### XX.7.4: Prior Art Documentation
Publishing w Innovation Zone tworzy prior art record:
- Timestamped submission
- Blockchain notarization (V2) dla unwavering proof
- Useful w patent dispute scenarios
- User dostaje certificate "First Published on [date]"

## XX.8: Moderation & Quality Control

### XX.8.1: Submission Review
- AI-powered pre-review (spam, low quality, prohibited content)
- Manual review dla Elite Pitches (G-BOSS Editorial team)
- Community flagging dla post-publish review
- Quality score 1-5 stars (AI assessment)

### XX.8.2: Prohibited Content
- Get-rich-quick schemes
- Crypto rugs / scams
- MLMs / Pyramid schemes
- Vaporware bez evidence
- Fraudulent claims
- Copied/plagiarized pitches

### XX.8.3: Fraud Detection
- Cross-check founder claims z company registries
- Verify metrics when possible (public data, LinkedIn)
- Community reporting easy
- "Reported 3+ times" = automatic review flag

## XX.9: Analytics dla Founderów

### XX.9.1: Pitch Analytics Dashboard
- **Views**: total + over time
- **Viewer breakdown**: by tier (Member 40%, Partner 30%, VIP 20%, Elite 10%)
- **Industry breakdown** of viewers
- **Geography** of viewers
- **Reactions**: ratio + time pattern
- **Express Interest count**
- **Deep Dive requests**
- **Conversion funnel**: View → Reaction → Interest → Deep Dive → Deal Room

### XX.9.2: Engagement Insights
- "Your pitch is trending in Poland (#3 in SaaS)"
- "Competitor comparison (anonymous): typical pitch gets 200 views, yours: 487"
- "Best day to post: Tuesday 10am CET"
- Recommendations: "Add video to increase engagement by 3x"

### XX.9.3: Investor Intelligence
- **Who viewed your pitch** (with user consent):
  - Anonymous: "VIP investor from Germany viewed 3 times"
  - Disclosed (if user opts in): Full profile
- **Saved your pitch**: list of investors who saved
- **Profile views post-pitch**: did pitch drive profile visits

### XX.9.4: Comparative Benchmarks
- Your pitch vs category average
- Top performers insights (anonymized)
- "Pitches with video get 2.5x more engagement"

## XX.10: Investor Dashboard

### XX.10.1: Deal Flow View
- **Matched Pitches**: AI-matched based on thesis
- **New today**: fresh pitches
- **Saved**: pitches marked for review
- **Watching**: following updates
- **In discussions**: active Deal Rooms
- **Closed**: historical deals

### XX.10.2: Portfolio Management (V2)
- Track investments made through G-BOSS
- Company updates fed into dashboard
- KPI tracking
- Board meeting notes
- Integration z Carta / AngelList

### XX.10.3: Network Effects dla Inwestorów
- **Co-investment opportunities**: "5 other VIP investors viewing this pitch"
- **Syndicate formation**: easy group investment
- **Due diligence sharing**: share DD work z other investors (with founder consent)

## XX.11: Integration z Main Platform

### XX.11.1: Trust Score Impact
- Successful fundraising through Innovation Zone → +Trust Score (kategoria Transakcje)
- Failed pitches (after 6 months inactive) → no penalty (normal)
- Investor badge "Active Investor" (od 3+ deals) → +2 Trust Score
- Founder badge "Funded Founder" (raised through G-BOSS) → +2 Trust Score

### XX.11.2: Deep Chain dla Innovation
- Chain Flow dla warm intros do investors
- "I can introduce you to 3 VCs" — bounty-based
- Ranking algorithmic considering network strength

### XX.11.3: Deal Rooms dla Investments
- Investment Deal Room type (z tempaltami dla term sheets, cap tables, etc.)
- Specialized stages: Intro → NDA → Pitch → Diligence → Term Sheet → Closing
- AI Negotiator (Elite) for term sheet optimization (V2)

### XX.11.4: AI Agents Coverage
- **Scout**: wyszukiwanie pitches (natural language)
- **Scribe**: podsumowanie pitch deck, kluczowe points
- **Shadow Agent**: research startup (public data, founder background, market analysis)
- **Matchmaker**: dopasowanie startupów i inwestorów
- **Negotiator** (V2): term sheet optimization

### XX.11.5: Events Integration
- Demo Days jako Events w Event Mode
- Pitch competitions
- Investor-founder networking nights
- Conferences (G-BOSS sponsored)

## XX.12: Ranking Algorithm

Posty w Innovation Zone rankowane przez:

**Engagement Score (0-100):**
- Views: 20% weight
- Reactions (weighted by type): 25% weight
  - 🚀 Excited: 1x
  - 💡 Interesting: 0.5x
  - 🤝 Want to partner: 2x
  - 💰 Want to invest: 3x
  - 👁️ Watching: 1x
- Comments: 15% weight
- Express Interest: 20% weight
- Deep Dive requests: 20% weight

**Quality Score (0-100):**
- Content completeness (all fields filled): 30%
- Media richness (images, video): 20%
- Founder Trust Score: 20%
- Team verification: 15%
- Traction evidence: 15%

**Freshness Score (0-100):**
- <24h old: 100
- 1-3 days: 80
- 4-7 days: 60
- 1-2 weeks: 40
- 2-4 weeks: 20
- >4 weeks: 10

**Final Ranking = (Engagement × 0.5) + (Quality × 0.3) + (Freshness × 0.2)**

Tier boost: Premium +10%, Elite +25%

## XX.13: MVP vs V2 Split

### Innovation Zone MVP V1.0 (Launch with platform)
- **Basic pitch posts** (Pitch Post type only)
- **Smart feed** (chronological + basic filters)
- **Reactions** (5 types)
- **Comments**
- **Express Interest** button
- **Founder Verification** (badge)
- **Free tier + Premium Pitch** (€99)
- **Basic matching** (category + geography)
- **Basic analytics** (views, reactions)

### Innovation Zone V1.1 (3 miesiące po launch)
- **All post types** (Pitch, Product Launch, Innovation Showcase, Investor Looking, Partnership)
- **AI-powered matching** (full algorithm)
- **Request Deep Dive** (Investment Deal Rooms)
- **Elite Pitch** (€499)
- **Investor Verification** (€49)
- **Milestone Updates**
- **Advanced analytics**
- **Startup Leaderboard**

### Innovation Zone V2.0 (6-12 miesięcy)
- **Demo Day Events** (quarterly)
- **Startup Accelerator partnerships**
- **Cap Table Visibility** (opcjonalne)
- **NDA-Required access**
- **Invitation-only pitches**
- **Blockchain prior art notarization**
- **Syndicate formation tools**
- **Portfolio management dla investors**
- **Success Fees model**

### Innovation Zone V3.0 (Vision)
- **Secondary market** (private stock transactions between investors)
- **Global Demo Days** (Silicon Valley, London, Warsaw, Singapore)
- **Venture Studio partnerships**
- **International syndications**
- **Full M&A platform** (buy-side dla corporations)

## XX.14: Success Metrics

### Launch Metrics (6 miesięcy po MVP launch)
- **Active Pitches**: 100+
- **Premium Pitches**: 20+
- **Verified Investors**: 50+
- **Deep Dive requests**: 200+
- **Deals initiated**: 30+
- **Deals closed (investment)**: 5+

### Growth Metrics (12 miesięcy)
- **Active Pitches**: 500+
- **Premium Pitches**: 100+
- **Verified Investors**: 200+
- **Deals closed**: 30+
- **Total capital raised via G-BOSS**: €10M+
- **Average time to first investor contact**: <72h

### Scale Metrics (24 miesięcy)
- **Active Pitches**: 2,000+
- **Verified Investors**: 1,000+
- **Deals closed**: 200+
- **Total capital raised**: €100M+
- **Success fee revenue**: €500k+
- **Innovation Zone = top 3 source of inbound leads**

## XX.15: Database Schema dla Innovation Zone

**Nowe tabele:**

**innovation_posts** (base table dla wszystkich typów postów):
- id UUID PK
- author_user_id UUID FK (users.id)
- post_type ENUM ('pitch', 'product_launch', 'innovation_showcase', 'investor_looking', 'partnership')
- title VARCHAR(140)
- one_liner VARCHAR(140)
- content JSONB (type-specific fields)
- category VARCHAR(50)
- stage VARCHAR(50)
- location_country_code CHAR(2)
- visibility ENUM ('public', 'nda_required', 'invitation_only')
- tier ENUM ('free', 'premium', 'elite')
- status ENUM ('draft', 'active', 'paused', 'archived', 'flagged')
- views_count INT
- reactions_count INT
- engagement_score DECIMAL(5,2)
- quality_score DECIMAL(5,2)
- freshness_score DECIMAL(5,2)
- final_ranking DECIMAL(5,2)
- featured_until TIMESTAMPTZ
- created_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ
- archived_at TIMESTAMPTZ

**innovation_post_media:**
- id UUID PK
- post_id UUID FK
- media_type ENUM ('image', 'video', 'document')
- url TEXT
- watermark_applied BOOLEAN
- uploaded_at TIMESTAMPTZ

**innovation_reactions:**
- id UUID PK
- post_id UUID FK
- user_id UUID FK
- reaction_type ENUM ('excited', 'interesting', 'want_to_partner', 'want_to_invest', 'watching')
- created_at TIMESTAMPTZ
- UNIQUE(post_id, user_id, reaction_type)

**innovation_comments:**
- id UUID PK
- post_id UUID FK
- author_user_id UUID FK
- parent_comment_id UUID FK NULL (for threading)
- content TEXT
- is_founder_response BOOLEAN
- is_endorsed BOOLEAN
- upvotes INT
- downvotes INT
- created_at TIMESTAMPTZ

**innovation_interest_expressions:**
- id UUID PK
- post_id UUID FK
- user_id UUID FK
- interest_type ENUM ('general', 'invest', 'partner', 'license', 'acquire')
- message TEXT
- status ENUM ('sent', 'viewed', 'responded', 'escalated_to_deal_room')
- created_at TIMESTAMPTZ

**innovation_deep_dive_requests:**
- id UUID PK
- post_id UUID FK
- requester_user_id UUID FK
- message TEXT
- status ENUM ('pending', 'accepted', 'declined')
- deal_room_id UUID FK NULL (if accepted, auto-created Deal Room)
- created_at TIMESTAMPTZ
- responded_at TIMESTAMPTZ

**investor_verifications:**
- id UUID PK
- user_id UUID FK
- verification_type ENUM ('accredited_us', 'professional_eu', 'self_certified')
- proof_documents JSONB
- verified_at TIMESTAMPTZ
- verified_until TIMESTAMPTZ
- status ENUM ('pending', 'verified', 'rejected', 'expired')

**founder_verifications:**
- id UUID PK
- user_id UUID FK
- company_id UUID FK (references companies table)
- role VARCHAR(100)
- verification_level ENUM ('basic', 'enhanced')
- proof_documents JSONB
- cap_table_verified BOOLEAN
- verified_at TIMESTAMPTZ

**investment_deal_rooms:** (extends deal_rooms with specific fields)
- deal_room_id UUID FK
- pre_money_valuation DECIMAL
- amount_raising DECIMAL
- stage VARCHAR(50)
- term_sheet_url TEXT
- cap_table_snapshot JSONB
- due_diligence_checklist JSONB

**innovation_post_matches** (AI matching results):
- id UUID PK
- post_id UUID FK
- matched_user_id UUID FK
- match_score DECIMAL(5,2)
- match_factors JSONB
- notified_at TIMESTAMPTZ
- viewed BOOLEAN

**demo_day_events** (V2):
- id UUID PK
- quarter VARCHAR(10) (np. "Q1-2027")
- event_date TIMESTAMPTZ
- participating_post_ids UUID[] (references innovation_posts)
- livestream_url TEXT
- viewers_count INT
- status ENUM ('planned', 'live', 'completed')

## XX.16: API Endpoints dla Innovation Zone

- **POSTS**: create, update, list, get, delete, archive, feature
- **REACTIONS**: create, delete, list by post
- **COMMENTS**: create, update, delete, list, upvote, downvote, endorse
- **INTEREST**: express, list, respond, escalate
- **DEEP-DIVE**: request, accept, decline, list
- **MATCHING**: get matches for user, get matched users for post
- **ANALYTICS**: post views, reactions timeline, engagement funnel
- **VERIFICATION**: submit (founder/investor), status check
- **LEADERBOARD**: top posts by category/region/period
- **FEED**: personalized, trending, latest, by category

## XX.17: Integration z Istniejącymi Features

### Trust Score
- Nowa bonus kategoria: "Innovation Zone Activity"
  - Successful pitch (funded): +3 pkt
  - Active pitch with high engagement: +1 pkt
  - Verified Investor badge: +2 pkt
  - Verified Founder badge: +1 pkt

### Chain Flow
- Nowa opcja: "Chain Flow to Investor"
- Intro path through network to specific investor
- Bounty specific dla Investor intros (higher stakes)

### Cold Deal
- Nowa opcja: "Cold Investor Pitch"
- €9.99 one-time do outreach do investor
- Target musi być Verified Investor
- Anti-spam: max 3/miesiąc dla startupów (żeby nie spamować investors)

### Events
- Innovation Zone posts mogą być powiązane z Events
- "Meet us at TechSummit 2026" — QR scan na event = direct link do pitch

### AI Agents
- Scout: wyszukiwanie innovation posts
- Scribe: podsumowanie pitch decks
- Shadow Agent: research startupów i inwestorów
- Matchmaker: dopasowania innovation-focused

## XX.18: Competitive Differentiation

**Vs AngelList:**
- AngelList: US-centric, rolling funds focus
- G-BOSS: Global, verified ecosystem, Deep Chain warm intros, integrated with business platform

**Vs Product Hunt:**
- Product Hunt: consumer apps focus, voting-based
- G-BOSS: B2B focus, verified investors, structured deal flow

**Vs Crunchbase:**
- Crunchbase: passive database, research tool
- G-BOSS: active platform, real-time interactions, Trust Score

**Vs Y Combinator Demo Day:**
- YC Demo Day: curated, limited access, physical event
- G-BOSS: democratic, global, ongoing, AI-matched

**Unique G-BOSS advantages:**
1. **Verified Trust Score** — inwestor widzi reputation, nie tylko pitch
2. **Deep Chain warm intros** — most pitches come through 2nd degree (higher conversion)
3. **Integrated deal flow** — from pitch to Deal Room to closing
4. **Global reach** — nie US-only
5. **Multi-currency** — Central European startups competing na equal footing
6. **Founder-Investor ratings** — po inwestycji obie strony oceniają (reputation long-term)

---

## Zaktualizowany MVP Scope — z Innovation Zone

### MVP V1.0 (MUST HAVE) — dodane:
- **Innovation Zone — Basic**: Pitch Post type, Smart feed (chronological + filters), Reactions (5 types), Comments, Express Interest, Founder Verification badge, Free tier + Premium Pitch €99

### MVP V1.1 (SHOULD HAVE) — dodane:
- **Innovation Zone — Full**: All post types, AI matching, Request Deep Dive (Investment Deal Rooms), Elite Pitch, Investor Verification, Milestone Updates, Leaderboard

### V2.0 — dodane:
- **Innovation Zone — Advanced**: Demo Days, Accelerator partnerships, Cap Table visibility, NDA-required access, Syndicate tools, Portfolio management, Success fees model

### V3.0 — dodane:
- **Innovation Zone — Platform**: Secondary market, Global Demo Days, Venture Studio partnerships, International syndications, Full M&A platform

---

## Aktualizacja Revenue Streams

Poprzednie + nowe z Innovation Zone:
1. **Subscriptions** (~65-75% revenue)
2. **Transaction Fees G-BOSS** (~8-12%)
3. **Cold Deal Fees** (~4-8%)
4. **Storage/Retention** (~2-4%)
5. **🆕 Premium/Elite Pitches** (~3-5%) — NOWE
6. **🆕 Verification Fees** (~2-3%) — NOWE
7. **🆕 Success Fees (V2)** (~5-10% at scale) — NOWE

Innovation Zone staje się 2nd największym revenue stream po subscriptions przy scale (V2+).


---

# PART ZZ: RECONCILIATION — FINALNE WERSJE SPECYFIKACJI

> **WAŻNE:** Ta sekcja rozwiązuje wszystkie sprzeczności powstałe podczas iteracyjnego dodawania treści. W przypadku konfliktu między sekcjami, OBOWIĄZUJE ta sekcja jako finalna wersja.

---

## ZZ.1: Trial Account — FINALNA WERSJA RESTRYKCJI

**(nadpisuje wszystkie wcześniejsze wzmianki o restrykcjach Trial)**

**Trial MOŻE:**
- Przeglądać profile innych userów
- Wysyłać wiadomości do swoich connections
- Otrzymywać wiadomości z public offers
- Budować własny profil (photo, bio, roles, categories)
- **Uczestniczyć w Deal Room jako INVITED PARTY** (zaproszony przez płacącego usera) — może widzieć wszystkie etapy, komunikację, dokumenty
- Otrzymywać potwierdzenia od innych userów (ale nie dawać)
- Być widoczny w search results (z badge "Trial Member")
- Przeglądać Innovation Zone (browse pitches)
- Wyrażać reactions (🚀 Excited, 💡 Interesting, 👁️ Watching) na innovation posts
- Używać podstawowego search
- Korzystać z QR Quick Connect

**Trial NIE MOŻE:**
- **Tworzyć Deal Rooms** (wymaga płatnego tieru)
- **Zamykać deali** (CLOSED_WON/LOST/CANCELLED wymaga płatnego tieru)
- **Podpisywać NDA** (wymaga płatnego tieru)
- **Być pośrednikiem w Chain Flow** (nie może być w path)
- **Inicjować Chain Flow** (wymaga Deep Chain który Trial nie ma)
- **Używać Cold Deal** (ani jako sender ani target)
- **Korzystać z AI Agents** (Scout, Scribe, Translator, Shadow, Matchmaker)
- Dawać potwierdzeń (role, skills, finanse)
- Pisać rekomendacji
- Oceniać transakcji lub pośredników
- Dawać badge'ów komunikacyjnych (Helpful, Fast Responder, etc.)
- Głosować w dispute'ach
- Używać Mutual Interest Detection
- Wyrażać "Want to invest" na Innovation Zone (wymaga Verified Investor)
- Publikować pitches w Innovation Zone (wymaga Founder Verification)
- Otrzymywać Trust Score numeryczny (ma tylko "TRIAL" badge)

## ZZ.2: MVP Scope — FINALNE WERSJE (V1.0 / V1.1 / V2.0 / V3.0)

**(nadpisuje wszystkie wcześniejsze wzmianki MVP scope)**

### MVP V1.0 — MUST HAVE (Sprint 1, 20 tygodni, ~5 miesięcy)

**Cel:** Validate core value proposition, launch w Polsce, 500 userów w 6 miesięcy.

**Authentication & Identity:**
- Email/password registration + email verification
- OAuth (Google, LinkedIn, Microsoft, Apple)
- ID Verification integration (Onfido/Veriff provider-agnostic)
- MFA TOTP
- Password reset flow
- Session management z JWT (15min access, 7d refresh)

**Profile & Network:**
- 5-step profile wizard (People-First)
- Multiple roles in multiple companies (user_company_roles)
- Photo upload + avatar
- Categories (3-level hierarchy, 2-3 main + niches)
- Connection requests + accept/decline + block
- Neo4j sync
- **2-party Deal Rooms** (w V1.0 multi-party DELAYED do V1.1)

**Trust Score System:**
- Trust Score calculation (wszystkie 5 kategorii)
- Badge display (NEWCOMER → DIAMOND)
- Tier-based visibility
- Confirmations (role, skill, financial) — **4 Endorsement Levels** (Basic/Standard/Strong/Ultimate)
- Recommendations system
- Penalties + Recovery mechanism
- Anti-gaming measures

**Deep Chain & Chain Flow:**
- Neo4j pathfinding (tier-based depth 0/2/3/4/5)
- Multiple path suggestions (recommended/shortest/strongest/alternative)
- Chain Flow initiation & routing
- Timeout handling (48h/72h)
- Decline handling with alt paths
- **Basic Bounty System** (fixed amount, equal split, NO negotiation) — G-BOSS Fee 10%
- Introducer tracking

**Deal Rooms (2-party tylko w V1.0):**
- 6-stage workflow (INTRO → NDA → DISCOVERY → PROPOSAL → AGREEMENT → CLOSED)
- In-room messaging (Supabase Realtime)
- Document upload (1GB base)
- Basic NDA (built-in Standard Mutual template)
- E-signature basic
- Proposals (submit, accept, reject, counter)
- Stage transitions z bilateral consent
- Deal closure z mandatory ratings (simultaneous reveal)
- **Stage Transition Celebrations** + **Deal Closure Celebration** + **Progress Indicators**
- **2-3 branżowe checklists** (Manufacturing, SaaS, Consulting)

**Subscriptions & Payments:**
- Trial (30 days, restricted per ZZ.1)
- 4 paid tiers (Member €29, Partner €79, VIP €199, Elite €499)
- Founding Members program (first 1000 Pioneer, 1001-10000 Founding, 50% off 12mo)
- Stripe Checkout + Customer Portal
- 4 currencies (EUR, USD, GBP, PLN)
- Monthly + annual billing (15% discount annual)
- Upgrade/downgrade/cancel/pause
- Webhooks handling (checkout, subscription, invoice events)

**AI Agents — Basic:**
- AI Scout (search, basic semantic) — Member+
- AI Scribe (conversation summaries, document summaries) — Member+
- AI Guardian (background, system-wide, halucination prevention)

**Innovation Zone — Basic:**
- Pitch Post type (tylko ten typ w V1.0)
- Smart feed (chronological + basic filters)
- 5 Reactions (🚀💡🤝💰👁️)
- Comments
- Express Interest button
- Founder Verification badge
- Free tier + Premium Pitch (€99 one-time)
- Basic matching (category + geography)
- Basic analytics (views, reactions)

**Messaging:**
- 1:1 messaging (connections only)
- Real-time delivery (Supabase Realtime)
- Read receipts
- Search in messages

**Reputation Portability:**
- Public profile link (`g-boss.com/verify/{user_id}`)
- QR Code (personal)
- Basic verification badge

**Smart Notifications:**
- Basic priority levels (Urgent/Important/Informational)
- Action-oriented wording
- Do Not Disturb mode
- Email + in-app
- Notification preferences per category

**Deal Intelligence — Data Collection:**
- Metrics logged z każdego Deal Room
- Brak AI analysis jeszcze (za mało danych)
- Preparation dla benchmarks w V1.1

**QR Quick Connect:**
- QR code w profilu
- Scan → instant connection request
- Standalone feature (bez Event context)

**Infrastructure & Operations:**
- Monorepo (Turborepo + pnpm)
- System Integration Layer (webhooks, event bus, circuit breakers)
- AI Cost Control (3 layers: rate limit, budget, global cap)
- Semantic Caching dla AI responses
- Zero-Trust Security basics (mTLS, JWT)
- Observability (Datadog, Sentry, structured logging, correlation IDs)
- Disaster Recovery podstawowy (PITR, daily backups)
- GDPR Automation (data export, deletion workflows)
- Status Page (status.g-boss.com)
- WCAG 2.1 AA accessibility
- Dark Mode
- PWA support
- Time zone handling
- Languages: English + Polish

**NIE w V1.0 (moved to V1.1 lub V2):**
- Multi-party Deal Rooms (→ V1.1)
- Cold Deal System (→ V1.1)
- Full Bounty Negotiation (→ V1.1)
- AI Translator (→ V1.1 basic)
- AI Matchmaker (→ V1.1 basic)
- AI Shadow Agent (→ V2)
- AI Negotiator (→ V2)
- Elite Vault (→ V2)
- Event Mode full (→ V1.1 basic, V2 full)
- Deal Replay (→ V1.1)
- Trust Network Effect (→ V1.1)
- Mutual Interest Detection (→ V1.1)
- Deal Room Spectator Mode (→ V1.1)
- Reputation Insurance (→ V1.1)
- Connection Strength Decay (→ V1.1)
- Milestone Badges (→ V1.1)
- Innovation Zone All Types (→ V1.1)
- Innovation Zone AI Matching (→ V1.1)
- Warm Intro Marketplace (→ V1.1)
- Company Aggregate Page (→ V1.1)
- Referral Program (→ V1.1)
- Network Builder Challenge (→ V1.1)
- Storage Upgrades (→ V1.1)
- Retention Extensions (→ V1.1)
- ID Verification FULL integration (MVP: manual verification via support; V1.1: Onfido/Veriff)
- Enterprise features (→ V2)
- React Native apps (→ V2)
- Push notifications (→ V2)
- Multi-region (→ V2)
- German language (→ V2)
- Admin dashboard (→ V2)

### MVP V1.1 — SHOULD HAVE (Sprint 2-3, 3-4 miesiące po V1.0)

**Cel:** Complete feature set, expand to DACH+CEE, 2000-5000 userów.

**Deal Rooms & Transactions:**
- **Multi-party Deal Rooms** (3+ participants z 5 rolami)
- **Cold Deal System** (€9.99 Member/Partner, FREE VIP/Elite, full tier hierarchy, packs)
- **Full Bounty Negotiation** (intermediary proposals, final negotiation at deal close)
- **Public Offers** (Dual-Mode Publishing)
- **Storage Upgrades** (paid add-ons)
- **Retention Extensions** (after 12mo)

**AI Agents — Expanded:**
- **AI Translator — Basic** (profile, message translation, 15 languages)
- **AI Matchmaker — Basic** (weekly matches per tier)
- **AI Shadow Agent — Basic** (internal data only, VIP/Elite)

**Innovation Zone — Full:**
- All post types (Pitch, Product Launch, Innovation Showcase, Investor Looking, Partnership)
- AI-powered matching (full algorithm)
- Request Deep Dive (Investment Deal Rooms)
- Elite Pitch (€499 one-time)
- Investor Verification (€49)
- Milestone Updates
- Startup Leaderboard
- Advanced analytics

**Reputation & Trust Enhancements:**
- **Deal Replay — basic** (opt-in, display, library)
- **Trust Network Effect — basic** (Network Strength, Statistics, Badge)
- **Mutual Interest Detection — basic** (daily batch)
- **Deal Room Spectator Mode — basic** (read-only view, opt-in)
- **Reputation Insurance** (automatic flagging + appeal)
- **Connection Strength Decay** (tracking, notifications, reactivation)
- **Reputation Portability — advanced** (email signature widget, website embed)

**Smart Notifications — Advanced:**
- Context linking (multiple signals)
- Digest mode
- Smart grouping

**Growth Features:**
- **Event Mode — Basic** (create event, join, pre-event suggestions)
- **Warm Intro Marketplace** (create/browse/request intro offers)
- **Company Aggregate Page** (read-only)
- **Milestone Badges** + Shared Achievements + Share on LinkedIn
- **Custom Deal Room Checklists** + remaining templates
- **Referral Program** (1 free month + 25% off referee)
- **Network Builder Challenge** (50+ connections during Trial = 25% off)

**Deal Intelligence:**
- Basic benchmarks (po 500+ zamkniętych dealów)

**Additional Features:**
- **Calendar Integration** (Google, Outlook, Apple)
- **Analytics Warehouse** (ClickHouse or BigQuery)
- **Advanced Content Moderation**
- **OneTrust** consent management
- **Chaos Engineering** (monthly tests)
- **AI Fine-Tuning** prep (custom models)
- **Multi-Region — Edge** (Dublin)
- **Offline Mode** (PWA)
- **Multi-Language Conversation** (auto-translation)

### V2.0 — POST-MVP (6-12 miesięcy)

**Cel:** Enterprise readiness, global expansion (US, APAC), Series A ready.

**AI Agents — Advanced:**
- **AI Negotiator — Full** (Elite) — deal optimization, win probability
- **AI Shadow Agent — Advanced** (external data sources, network analysis, competitor mapping)
- **AI Translator — Full** (real-time chat, cultural tips, translation memory, formal/informal)
- **AI Matchmaker — Advanced** (instant matches, custom criteria)
- **Deal Intelligence — Full** (predictive analytics, Deal Health Score, Industry Insights Dashboard)
- **Notification Learning** (AI personalization)

**Enterprise Features:**
- Multi-seat / Enterprise plans
- Enterprise SSO (Okta, Auth0)
- API access for Enterprise
- Dedicated Account Managers
- Admin dashboard
- Usage analytics
- Custom NDA builder

**Security & Compliance:**
- **Elite Vault** (Zero-knowledge E2EE, Shamir's Secret Sharing)
- SOC 2 Type II certification
- ISO 27001 certification (started)
- Bug Bounty Program (HackerOne/Bugcrowd)
- Advanced Content Moderation AI

**Mobile & Apps:**
- React Native iOS + Android
- Push notifications
- Native Deep Linking
- Mobile Wallet dla cyfrowych wizytówek

**Innovation Zone — Advanced:**
- Demo Day Events (quarterly)
- Startup Accelerator partnerships
- Cap Table Visibility (optional)
- NDA-Required access
- Invitation-only pitches
- Blockchain prior art notarization
- Syndicate formation tools
- Portfolio management dla investors
- Success Fees model (V2 launch)

**Trust & Safety:**
- **Reputation Insurance — advanced** (Community Panel, Shield Badge)
- **Connection Strength — advanced** (templates, dashboard, Chain Flow integration)
- **Mutual Interest Detection — real-time** + advanced filters
- **Deal Room Spectator Mode — advanced** (AI annotations, premium, community)
- **Two-Way Email Integration**

**Platform & Infrastructure:**
- Multi-Region Full (US-East, US-West, APAC Singapore)
- Service Mesh (Istio)
- Feast Feature Store dla ML
- Regional pricing (PPP adjusted)
- Local payment methods (WeChat Pay, Alipay, BLIK, iDEAL, Klarna, etc.)
- Industry Benchmark Reports (quarterly)
- Percent-based bounties
- Full Event Mode (analytics, AI follow-up)
- Broker Leaderboard
- Community Template Marketplace
- Onboarding Concierge dla Elite
- Audio Feedback
- Advanced Animations
- Voice Input (mobile)
- Open Source: JavaScript SDK, Python SDK
- Academic partnerships
- Internal Hackathons
- Video calls integration (Zoom/Meet/Twilio)
- Dispute resolution AI

### V3.0 — LONG-TERM (12-24 miesiące)

**Cel:** Industry standard, platform ecosystem, IPO readiness.

**Platform Ecosystem:**
- G-BOSS API Platform (for third-party integrations)
- White-label solution dla enterprise
- G-BOSS Mobile Apps (iOS/Android native)
- G-BOSS Marketplace (dla AI agents, templates, integrations)
- G-BOSS Academy (edukacja B2B dealmaking)
- G-BOSS Events (large-scale conferences)
- Federated Identity (W3C Verifiable Credentials)

**Innovation Zone — Platform:**
- Secondary market (private stock transactions)
- Global Demo Days (Silicon Valley, London, Warsaw, Singapore)
- Venture Studio partnerships
- International syndications
- Full M&A platform (buy-side dla corporations)

**Emerging Tech:**
- Blockchain Integration (smart contracts dla escrow — optional)
- AR/VR (Virtual Deal Rooms)
- Quantum-safe encryption
- Autonomous AI agents (advanced, with oversight)

## ZZ.3: Revenue Streams — FINALNA WERSJA

**(nadpisuje wszystkie wcześniejsze wzmianki revenue mix)**

### MVP V1.0 Revenue (no Innovation Zone premium yet, no Cold Deal):
1. **Subscriptions:** ~95% (wszystkie 4 tiery)
2. **Transaction Fees G-BOSS:** ~5% (10% of bounty pool od Chain Flow deals)

### V1.1 Revenue:
1. **Subscriptions:** ~75-80%
2. **Transaction Fees G-BOSS:** ~8-10% (bounty + deal closures)
3. **Cold Deal Fees:** ~4-6% (€9.99/deal + packs)
4. **Innovation Zone Premium:** ~3-5% (Premium Pitch €99, Elite Pitch €499, Investor Verification €49)
5. **Storage/Retention Add-Ons:** ~2-3%

### V2.0 Revenue:
1. **Subscriptions:** ~60-70%
2. **Transaction Fees G-BOSS:** ~10-12%
3. **Innovation Zone Success Fees:** ~5-8% (0.5-2% od zamkniętych investments)
4. **Cold Deal Fees:** ~4-6%
5. **Innovation Zone Premium:** ~3-5%
6. **Enterprise & API:** ~5-8%
7. **Storage/Retention & Other:** ~2-3%
8. **Industry Reports (paid):** ~1-2%

### V3.0 Revenue:
1. **Subscriptions:** ~50-60%
2. **Innovation Zone (combined):** ~15-20%
3. **Enterprise / White-label:** ~10-15%
4. **API Platform:** ~5-10%
5. **Transaction Fees:** ~5-8%
6. **Education (Academy):** ~2-5%
7. **Events:** ~2-5%
8. **Other:** ~1-3%

## ZZ.4: Cold Deal System — FINALNA WERSJA MVP PLACEMENT

**WAŻNE:** Cold Deal NIE jest w V1.0 (zgodnie z zaktualizowanym MVP scope).

**V1.0:** Brak Cold Deal
**V1.1:** Full Cold Deal System (€9.99 M/P, FREE VIP/Elite, packs, tier hierarchy, anti-spam)

Wcześniejsze odwołania do Cold Deal w V1.0 są UNIEWAŻNIONE. Specyfikacja Cold Deal w PART 5 (Deal Room) pozostaje aktualna ale aktywuje się dopiero w V1.1.

## ZZ.5: Multi-Party Deal Rooms — FINALNA WERSJA MVP PLACEMENT

**V1.0:** 2-party Deal Rooms TYLKO (jeden CREATOR + jeden PRINCIPAL drugiej strony)
**V1.1:** Multi-party Deal Rooms z 5 rolami (CREATOR, PRINCIPAL, TEAM MEMBER, INTRODUCER, OBSERVER)

Specyfikacja Multi-party z 5 rolami (PART 5 section 7) pozostaje aktualna ale aktywuje się dopiero w V1.1.

## ZZ.6: AI Agents — FINALNA LISTA

**Łącznie 7 AI agentów:**

1. **SCOUT** — Search & Discovery (Member+)
   - MVP V1.0: Basic search
   - V1.1: Full semantic search, recommendations
   - V2: Advanced (deep analysis, API)

2. **TRANSLATOR** — Communication Bridge (Partner+)
   - MVP V1.0: NIE
   - V1.1: Basic (profile, message translation, 15 languages)
   - V2: Full (real-time, cultural, memory)

3. **SCRIBE** — Documentation & Summaries (Member+)
   - MVP V1.0: Basic (summaries, reply suggestions)
   - V1.1: Full (key terms, action items)
   - V2: Advanced (red flags, contract analysis)

4. **SHADOW** — Background Intelligence (VIP+)
   - MVP V1.0: NIE
   - V1.1: Basic (internal data only)
   - V2: Full (external legal sources, network analysis)

5. **MATCHMAKER** — Intelligent Connections (Member+)
   - MVP V1.0: NIE
   - V1.1: Basic (weekly matches)
   - V2: Advanced (instant, custom criteria)

6. **NEGOTIATOR** — Deal Room Assistant (Elite)
   - MVP V1.0: NIE
   - V1.1: NIE
   - V2: Full (offer analysis, coaching, win probability)

7. **GUARDIAN** — System-wide AI Safety (background, always on)
   - MVP V1.0: Basic (hallucination detection, output validation)
   - V1.1: Advanced (bias monitoring, anomaly detection)
   - V2: Full (predictive safety, proactive interventions)

## ZZ.7: Trust Score — FINALNA WERSJA

**(sprawdzone — bez zmian w stosunku do Sesji 2)**

Podział 10/25/40/15/10 pozostaje aktualny.

**DODATEK (z PROP-15 — Endorsement Levels):**
4 Endorsement Levels (Basic/Standard/Strong/Ultimate) zastępują stary system mnożników kontekstu.

**Stary system:** "Znam": ×0.75, "Współpracowałem": ×1.0, "Mogę potwierdzić": ×1.25
**Nowy system (finalny):**
- 🔵 Basic "I know this person": ×0.5 (consequence -1 pkt if fails)
- 🟢 Standard "We've worked together": ×1.0 (consequence -3 pkt)
- 🟡 Strong "I can vouch for expertise": ×1.5 (consequence -5 pkt, req 1 deal or 3mo)
- 🔴 Ultimate "I'd stake my reputation": ×2.0 (consequence -10 pkt + public flag, req 3 deals or 2y, max 5/year)

## ZZ.8: Dispute Resolution — FINALNA WERSJA

**(sprawdzone — bez zmian w stosunku do Sesji 5)**

3-step flow: File → Response → Mediation/Panel
- €50 dispute fee (refunded if won)
- Panel: 1 G-BOSS staff + 2 ELITE Trust 90+ (€25 compensation each)
- External arbitration dla >€10,000 lub legal issues
- 5 Dispute Types (Rating, Payment, Conduct, NDA Breach, Fraud)
- Timeline: 30 days file window, 7 days response, 14 days mediation

## ZZ.9: Verification Tiers — FINALNA WERSJA

**(sprawdzone — bez zmian)**

4 Tiery:
- MEMBER: ID verification (Onfido/Veriff) — Koszt ~$3
- PARTNER: + Company email + KYB (V2: Trulioo/Sumsub) — Koszt ~$10
- VIP: + Enhanced Due Diligence (AML, sanctions, PEP, adverse media) + Video intro — Koszt ~$25
- ELITE: + Financial Verification (Open Banking / Codat / Documents / Credit Report) — Koszt ~$50+

V1.0: Manual verification przez support (cheap launch)
V1.1: Full Onfido/Veriff integration (automated)
V2: Enhanced verification (ComplyAdvantage AML, Plaid Open Banking)

## ZZ.10: Pricing — FINALNA WERSJA

**(sprawdzone — bez zmian z Sesji 7)**

Monthly: Trial FREE, Member €29, Partner €79, VIP €199, Elite €499
Annual: -15% discount (pricing × 12 × 0.85)
Founding: -50% na 12 miesięcy (first 10k users)
Loyalty post-Founding: -20% forever
Currencies: EUR (base), USD, GBP, PLN
Enterprise: Custom (5+ Elite licenses)

---

## ZZ.11: FINALNA LISTA WSZYSTKICH FEATURES (ORGANIZOWANA)

### Category 1: Core Platform (V1.0)
1. Authentication (email/password + OAuth)
2. Profile (People-First, multi-role)
3. Connections (Double Opt-In)
4. Messaging (real-time)
5. Search (basic + AI Scout)
6. Notifications (Smart, priority-based)
7. Subscription management (Stripe, 4 tiers)
8. Founding Members program
9. Trust Score v3.0
10. 4 Endorsement Levels
11. Confirmations + Recommendations
12. Deep Chain (tier-based depth)
13. Chain Flow + Basic Bounty
14. 2-party Deal Rooms (6 stages)
15. NDA Basic Template
16. Deal Room Celebrations
17. Industry Checklists (Manufacturing, SaaS, Consulting)
18. Innovation Zone Basic (Pitch Post only)
19. AI Scout Basic
20. AI Scribe Basic
21. AI Guardian
22. Reputation Portability Basic (public link, QR)
23. QR Quick Connect
24. Deal Intelligence Data Collection
25. GDPR Automation
26. Accessibility (WCAG 2.1 AA)
27. Dark Mode
28. PWA
29. Time Zone Handling
30. Multi-language (EN+PL)
31. Status Page
32. Observability stack

### Category 2: Advanced Features (V1.1)
33. Multi-party Deal Rooms
34. Cold Deal System
35. Full Bounty Negotiation
36. AI Translator Basic
37. AI Matchmaker Basic
38. AI Shadow Basic
39. Innovation Zone Full (all types, AI matching, Elite Pitch)
40. Investor Verification
41. Deal Replay
42. Trust Network Effect
43. Mutual Interest Detection
44. Deal Room Spectator Mode
45. Reputation Insurance
46. Connection Strength Decay
47. Milestone Badges
48. Warm Intro Marketplace
49. Company Aggregate Page
50. Referral Program
51. Network Builder Challenge
52. Event Mode Basic
53. Storage Upgrades
54. Retention Extensions
55. Public Offers
56. Custom Deal Checklists
57. Email Signature Widget
58. Website Embed
59. Calendar Integration
60. Deal Intelligence Basic Benchmarks
61. Smart Notifications Advanced (context, digest, grouping)
62. Offline Mode
63. Multi-Language Conversation (auto-translation)

### Category 3: Enterprise & Scale (V2.0)
64. Elite Vault (E2EE)
65. AI Negotiator
66. AI Shadow Advanced (external data)
67. AI Translator Full
68. AI Matchmaker Advanced
69. Deal Intelligence Full (predictive, health score)
70. Notification Learning
71. Enterprise Plans (multi-seat, SSO, API)
72. React Native Apps
73. Push Notifications
74. Video Calls in Deal Room
75. Admin Dashboard
76. Custom NDA Builder
77. Dispute Resolution AI
78. Audio Feedback
79. Voice Input
80. Multi-Region Full (US, APAC)
81. Regional Pricing (PPP)
82. Local Payment Methods (WeChat, Alipay, BLIK, etc.)
83. Industry Benchmark Reports (quarterly)
84. Percent-based Bounties
85. Event Mode Full (analytics, AI)
86. Broker Leaderboard
87. Community Template Marketplace
88. Onboarding Concierge (Elite)
89. SOC 2 Type II
90. ISO 27001
91. Bug Bounty Program
92. Open Source SDKs
93. Academic Partnerships
94. Two-Way Email Integration
95. Innovation Zone Advanced (Demo Days, Syndicates, Cap Table)
96. Success Fees Model (Innovation Zone)

### Category 4: Platform Vision (V3.0)
97. G-BOSS API Platform
98. White-label Solution
99. G-BOSS Marketplace (third-party)
100. G-BOSS Academy
101. G-BOSS Events (large-scale)
102. Federated Identity (Verifiable Credentials)
103. Secondary Market (Innovation Zone)
104. Global Demo Days
105. Venture Studio Partnerships
106. Blockchain Integration (smart contracts)
107. AR/VR Virtual Deal Rooms
108. Quantum-safe Encryption
109. Autonomous AI Agents

---

## ZZ.12: FINAL SANITY CHECK

### Pytania do weryfikacji:

✅ **Czy każdy feature ma jasno przypisaną wersję MVP?** TAK (V1.0/V1.1/V2/V3 — explicit)
✅ **Czy są sprzeczności?** Rozwiązane w tej sekcji (Trial, Multi-party, Bounty, Cold Deal)
✅ **Czy AI jest spójnie opisane?** TAK — 7 agentów, jasny MVP split, cost control
✅ **Czy integracje są kompletne?** TAK — 15+ external systems w PART X
✅ **Czy compliance jest pokryte?** TAK — GDPR automation, SOC 2, ISO 27001, PCI
✅ **Czy security jest pokryte?** TAK — Zero-trust, KMS, RLS, penetration testing
✅ **Czy observability jest pokryte?** TAK — Datadog, Sentry, SLOs, DR
✅ **Czy team scaling jest pokryte?** TAK — MVP (6) → Series A (18) → Series B (80)
✅ **Czy IP jest chroniona?** TAK — trademark, patent, contracts w PART OO
✅ **Czy finance operations są pokryte?** TAK — revenue recognition, treasury, audits
✅ **Czy UX jest kompletne?** TAK — accessibility, dark mode, offline, i18n
✅ **Czy regional strategy?** TAK — multi-region, PPP pricing, local payments
✅ **Czy Innovation Zone jest pełna?** TAK — PART XX z 18 subsections
✅ **Czy growth strategy jest pełna?** TAK — GTM, channels, milestones, partnerships
✅ **Czy emergency procedures są gotowe?** TAK — disaster recovery, incident response, edge cases

### Czy wszystkie wymagania są zrealizowane?

**PODSTAWOWE (z sesji 1-10):** ✅ 100% pokryte
**16 PROP dodatków:** ✅ 100% pokryte
**14 PART rozszerzeń:** ✅ 100% pokryte
**Innovation Zone:** ✅ 100% pokryte
**Reconciliation:** ✅ Wszystkie sprzeczności rozwiązane

---

## ZZ.13: OSTATECZNA ODPOWIEDŹ

Po 3 pętlach głębokiego przeglądu z 14+ różnych perspektyw:

**Requirements są KOMPLETNE.**

Pokrywają:
- **109 unique features** across V1.0/V1.1/V2/V3
- **29 major architectural sections** (PART A-ZZ)
- **6500+ linii** szczegółowej specyfikacji
- **Full tech stack integration** (20+ systems)
- **Complete AI strategy** (7 agents, 3 layers, full cost control)
- **Complete business strategy** (GTM, growth, exit scenarios)
- **Complete legal & compliance** (GDPR, SOC 2, ISO 27001, IP protection)
- **Complete organizational plan** (team scaling, culture, ESOP)
- **Complete operational plan** (observability, DR, BC, security)

**Rekomendacja:** STOP dodawania. Każda kolejna iteracja = overthinking + scope creep. Requirements są ready dla design phase.

**Następny krok: Design Document** — który przełoży te wymagania na konkretną architekturę techniczną, database schemas, API contracts, sequence diagrams, i implementation plan.

**Status: ✅ REQUIREMENTS COMPLETE AND RECONCILED**


---

# PART YY: DODATKOWE UNIKALNE FEATURES DLA B2B

---

## PROP-20: SURPLUS CAPACITY MARKETPLACE

### Koncept
Firmy często mają niewykorzystane zdolności produkcyjne (wolne godziny fabryki, wolne kontenery, wolne ciężarówki, wolne biurka, overstock). G-BOSS agreguje to globally. Manufacturer z 20% free capacity w Q3 wystawia na G-BOSS z 30-50% off. Inny manufacturer potrzebuje capacity — kupuje. Unikalne bo nikt nie agreguje surplus capacity globally na skalę B2B. Także zielone (less waste, circular economy).

### Kategorie Surplus

**Production Capacity:**
- Manufacturing slots (fabryki, machine time)
- Assembly line capacity
- Packaging capacity
- Quality control capacity
- Testing facility time

**Logistics Capacity:**
- Truck/fleet capacity (route sharing)
- Container capacity (shared container shipping)
- Warehouse space (short-term rental)
- Cold chain capacity
- Last-mile delivery

**Human Capacity:**
- Unused consulting hours
- Available engineer-hours
- Available designer time
- Translator/interpreter availability
- Expert advisory time

**Physical Space:**
- Shared office space
- Meeting rooms
- Event spaces
- Co-working spots
- Storage units

**Inventory:**
- Overstock products (B2B surplus)
- Obsolete inventory (still usable)
- Near-expiry materials
- Returned goods (ready for resale)
- Production overruns

### Funkcjonalności

**20.1. Surplus Post**
Format similar do Public Offer ale z dedykowanym typem:
- **Category:** production/logistics/human/space/inventory
- **Quantity available**: np. "500 PCB assembly hours"
- **Timeframe**: "Available Q3 2026, Juli-September"
- **Location**: Warsaw, Poland
- **Original price**: €50/hour
- **Surplus price**: €25/hour (50% off)
- **Minimum commitment**: np. "100 hours minimum"
- **Quality guarantees**: same as regular production
- **Specifications**: technical details
- **Why surplus**: "Cancelled contract, slots reserved"

**20.2. Auto-Matching**
AI monitoruje:
- Userzy szukający capacity → matches z surplus posts
- Complementary timing (buyer Q3 need + seller Q3 surplus)
- Geographic efficiency (unikaj long shipping)
- Category-specific matching

**20.3. Request for Surplus**
Odwrotny flow: buyer publikuje "Looking for 500 hours PCB assembly Q3, budget €20/hr max"
- Suppliers z surplus widzą requests
- Submit offers
- Buyer porównuje
- Negotiate via Deal Room

**20.4. Sustainability Badge**
- "🌱 Green Deal" badge gdy surplus transaction closes
- Carbon savings estimate (vs new production)
- Annual sustainability report (V2)

**20.5. Group Buying / Consortia (V2)**
- Kilka małych firm łączy się żeby wykupić capacity
- AI facilitates group formation
- Shared cost + logistics

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Browse surplus | ✅ | ✅ | ✅ | ✅ | ✅ |
| Post surplus | ❌ | ❌ | ✅ | ✅ | ✅ |
| Request surplus | ❌ | ❌ | ✅ | ✅ | ✅ |
| Priority matching | ❌ | ❌ | ❌ | ✅ | ✅ |
| Sustainability badge | ❌ | ❌ | ✅ | ✅ | ✅ |
| Group buying | ❌ | ❌ | ❌ | ✅ | ✅ |

### MVP vs V2
- **V1.1:** Basic Surplus Marketplace (posting, browsing, direct negotiation via Deal Room)
- **V2:** AI auto-matching, Request for Surplus, Sustainability badges, Group buying

### Monetization
- Fee: 2% of surplus transaction value (standard G-BOSS Fee)
- Premium listing: €49 for featured placement (7 days)
- Urgency boost: +€99 dla "Limited time" badges

---

## PROP-21: RFQ SYSTEM (Request for Quotation)

### Koncept
Structured procurement. Buyer publikuje detailed RFQ, wielu suppliers składa quotes, buyer porównuje i wybiera. Killer feature dla procurement departments (Partner+ adoption). Eliminuje chaos email threads z 10 dostawcami.

### Funkcjonalności

**21.1. RFQ Creation**
Buyer tworzy RFQ z structured form:

**Basic Info:**
- RFQ Title
- Description
- Category (3-level hierarchy)
- Urgency (Standard / Urgent / Critical)

**Requirements:**
- Product/Service specification
- Quantity (with tolerance range)
- Quality standards (ISO, etc.)
- Technical specs (attached PDF/drawings)
- Packaging requirements
- Labeling requirements

**Logistics:**
- Delivery location
- Delivery deadline
- Delivery frequency (one-time / recurring)
- Incoterms preference

**Commercial:**
- Budget range (min-max)
- Payment terms (preferred)
- Currency

**Suppliers:**
- Open to all matching suppliers (public RFQ)
- Invite-only (specific suppliers)
- Hybrid (invited + 5 AI-suggested)

**Evaluation Criteria:**
- Price weight (np. 40%)
- Quality weight (30%)
- Delivery time (20%)
- Payment terms (10%)

**21.2. Quote Submission**
Suppliers składają structured quotes:
- Unit price + total price
- Delivery timeline
- Payment terms offered
- Quality guarantees
- Warranty terms
- Samples availability
- Additional notes
- Attachments (product sheet, certification, etc.)

**21.3. Quote Comparison Dashboard**
Buyer widzi side-by-side porównanie:
- Table view: wszystkie quotes z key metrics
- AI analysis: "Supplier X ma lowest price ale highest delivery risk"
- Weighted score per quote based on evaluation criteria
- Recommendations: "Best Value: Supplier Y" (AI-generated)

**21.4. Q&A Section**
- Suppliers mogą zadawać pytania publicznie
- Buyer odpowiada (visible to all suppliers — fair play)
- Private Q&A: specific supplier tylko
- AI auto-generates "Frequently asked" summary

**21.5. Negotiation & Award**
Buyer może:
- Zaakceptować quote as-is → Deal Room created
- Negocjować z top 2-3 suppliers
- Request best & final offer (BAFO)
- Reject all → feedback dla suppliers

**21.6. RFQ Templates**
Industry-specific templates:
- PCB Manufacturing RFQ
- Industrial Machinery RFQ
- Software Development RFQ
- Consulting Services RFQ
- Logistics Services RFQ
- Raw Materials RFQ
- 20+ branżowych templates

**21.7. RFQ Analytics**
Buyer dashboard:
- Response rate (% invited responded)
- Time to first quote
- Quote quality scores
- Historical win rates per supplier

Supplier dashboard:
- RFQ match rate (AI relevance)
- Win rate on submitted quotes
- Avg time to respond
- Benchmark vs competitors (anonymized)

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Browse public RFQs | ✅ | ✅ | ✅ | ✅ | ✅ |
| Submit quotes | ❌ | ❌ | ✅ | ✅ | ✅ |
| Create RFQ (free) | ❌ | ⚠️ 1/mo | 5/mo | 20/mo | Unlimited |
| Create RFQ (premium) | ❌ | €29 each | €19 each | €9 each | FREE |
| Invite-only RFQ | ❌ | ❌ | ✅ | ✅ | ✅ |
| AI quote analysis | ❌ | ❌ | ⚠️ | ✅ | ✅ |
| Advanced analytics | ❌ | ❌ | ❌ | ✅ | ✅ |
| Custom RFQ templates | ❌ | ❌ | ❌ | ❌ | ✅ |

### MVP vs V2
- **V1.1:** Basic RFQ (creation, submission, comparison)
- **V2:** AI analysis, advanced analytics, industry templates, BAFO workflow

### Monetization
- Premium RFQ fee (tier-based)
- Success Fee: 1% of awarded contract value (auto-deducted from first payment)
- Featured RFQ (visible to wider audience): €99

### Database Schema
**rfqs** — id, buyer_user_id, title, description, category, urgency, specs (JSONB), quantity, budget_range, delivery_deadline, evaluation_criteria (JSONB), visibility (public/invite-only/hybrid), status (draft/published/closed/awarded), created_at, closed_at

**rfq_invitations** — rfq_id, supplier_user_id, invited_at, viewed_at, declined_at

**rfq_quotes** — id, rfq_id, supplier_user_id, unit_price, total_price, delivery_timeline, payment_terms, quality_guarantees, attachments (JSONB), submitted_at, status (submitted/accepted/rejected/countered)

**rfq_qa** — id, rfq_id, question, answer, is_public, asked_by, answered_at

---

## PROP-22: SUPPLIER SCORECARD & AUTO-RANKINGS

### Koncept
Dla branż gdzie commodity-ish products (PCB, standard manufacturing, wholesale). AI auto-generuje scorecard per supplier based na platform data. Buyers dostają "Top 10 suppliers" ranking. Supplierzy walczą o pozycję — incentive do excellence. Jak Booking.com ranking ale dla B2B.

### Funkcjonalności

**22.1. Supplier Scorecard**
Każdy supplier ma public scorecard:

**Performance Metrics:**
- **Price Competitiveness:** percentile vs kategoria (top 25% / 50% / 75%)
- **Delivery Reliability:** % on-time deliveries
- **Quality Rating:** avg rating z zamkniętych dealów
- **Response Time:** avg response to inquiries
- **Response Rate:** % inquiries answered
- **Quote-to-Win Rate:** historical conversion

**Business Health:**
- **Years in Business**
- **Trust Score** (z G-BOSS)
- **Verified Tier** (Member/Partner/VIP/Elite)
- **Financial Health** (Elite verified)
- **Certifications** (ISO, etc.)

**Customer Satisfaction:**
- **Repeat Customer Rate:** % dealów from returning buyers
- **Net Promoter Score (NPS)** — opcjonalne surveys
- **Dispute Rate:** % dealów with disputes

**Activity:**
- **Active Deals**
- **Deals Closed Last 12 Months**
- **Average Deal Size**
- **Geographic Reach** (ile krajów)

**22.2. Category-Specific Rankings**
Auto-generated rankings per category:
- "Top 10 PCB Manufacturers in Europe"
- "Top 20 Software Development Agencies — CEE"
- "Top 50 Logistics Providers — Global"
- Filtering: category, region, deal size, certifications

**22.3. Ranking Algorithm**
Weighted composite score:
- Performance (40%)
- Business Health (25%)
- Customer Satisfaction (25%)
- Activity (10%)

Aktualizowane: real-time po każdym closed deal.

**22.4. Supplier Response**
Supplier może:
- Zobaczyć swój rank publicznie
- Widzieć gdzie jest słaby (improvement areas)
- AI suggestions: "Improve response time z 48h do 12h żeby awansować"
- Benchmark vs top 3 w swojej kategorii

**22.5. Buyer Benefits**
Buyer szukający supplier widzi:
- Auto-suggested suppliers (top in relevant category)
- Visual comparison (radar chart)
- "Why this supplier matches you" explanation
- Direct contact button

**22.6. Paid Boosting**
Supplierzy mogą boost rankings:
- "Featured" placement: €99/miesiąc (top 3 of category)
- Nie manipuluje score (transparent "Sponsored" label)
- Max 10% slots są paid (żeby nie wyprzeć rzeczywistych top performers)

**22.7. Category-Specific KPIs**
Dla każdej kategorii custom KPIs:
- **Manufacturing:** defect rate, MOQ flexibility, lead time
- **Software Development:** code quality metrics, on-time delivery rate
- **Logistics:** damage rate, on-time %, tracking quality
- **Consulting:** client retention, project success rate

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| View rankings | ✅ | ✅ | ✅ | ✅ | ✅ |
| View own scorecard | ❌ | ✅ | ✅ | ✅ | ✅ |
| View detailed metrics | ❌ | ⚠️ Basic | ✅ | ✅ | ✅ |
| Benchmark insights | ❌ | ❌ | ✅ | ✅ | ✅ |
| AI improvement suggestions | ❌ | ❌ | ❌ | ✅ | ✅ |
| Featured boost | ❌ | ❌ | ✅ €99/mo | ✅ | ✅ |

### MVP vs V2
- **V1.1:** Basic scorecards + rankings (after 500+ closed deals for meaningful data)
- **V2:** AI insights, category-specific KPIs, paid boosting

### Database Schema
**supplier_scorecards** — user_id, category_id, metrics (JSONB), composite_score, rank_in_category, last_calculated
**supplier_rankings** — category_id, region, rank, user_id, score, featured (boolean)

---

## PROP-23: INDUSTRY WAR ROOMS — Crisis Response

### Koncept
Gdy dzieje się coś dużego w branży (wojna, pandemia, semiconductor shortage, energia drożeje 3x, regulacje), G-BOSS otwiera temporary "War Room" — dedicated space gdzie branża współpracuje. Bardzo unikalne — nikt tego nie robi.

### Funkcjonalności

**23.1. War Room Activation**
War Room tworzy G-BOSS management podczas kryzysów:
- **Automatic triggers:** news detection, multiple users posting o tym samym problem
- **Manual activation:** management decyduje że to warto
- **Duration:** 2-12 tygodni (extendable)

**Przykłady historyczne (reference):**
- "🚨 COVID-19: Supply Chain Disruption War Room" (Q1-Q3 2020)
- "⚡ Energy Crisis War Room: Manufacturing Response" (Q4 2022)
- "🔧 Semiconductor Shortage War Room" (2021-2022)
- "🌾 Wheat Supply War Room: Post-Ukraine Invasion" (2022)

**23.2. War Room Structure**

**Sections:**
- **📋 Crisis Summary:** AI-generated + human-curated context
- **📊 Impact Assessment:** industry data aggregated
- **💬 Discussion Board:** threaded conversations
- **🔍 Resource Library:** articles, government updates, regulations
- **🤝 Opportunity Board:** businesses offering help, seeking alternatives
- **👥 Expert Panel:** G-BOSS-invited industry experts
- **📅 Live Events:** webinars, AMA sessions, virtual meetups

**23.3. Community Features**
- **Ask the Community:** post question → community odpowiada
- **Alternative Suppliers Directory:** crowd-sourced list when traditional channels disrupted
- **Best Practices Wiki:** collaborative doc co działa
- **Crisis Response Playbooks:** step-by-step guides

**23.4. Expert Sessions**
- Live webinars z branżowymi expertami
- Q&A sessions
- Private consultations (Elite benefit)
- Recorded content (available after)

**23.5. Opportunity Board**
Specific to crisis:
- "Mamy free capacity w Polsce gdy fabryki w Niemczech zamknięte" (COVID)
- "Alternatywne semiconductor suppliers z Korea" (2021)
- "Energy-efficient manufacturing partners" (energy crisis)

**23.6. Integration z Platform**
- Surplus Capacity (PROP-20) promoted w War Room
- RFQs (PROP-21) — emergency procurement
- Chain Flow (core) — warm intros aktywowane
- Deal Intelligence (PROP-1) — benchmarks during crisis vs normal

**23.7. War Room Archive**
Po zamknięciu War Room:
- Archive dostępny dla członków
- Read-only access
- Searchable knowledge base
- "Lessons Learned" summary (AI-generated + human edit)
- Useful dla future crises

**23.8. Priority Access**
- **Public read access:** wszyscy (includes Trial — marketing content)
- **Participation:** Member+ (can post, comment)
- **Expert sessions live:** VIP+
- **Private consultations:** Elite
- **War Room organizer role:** Elite or invited industry leaders

### Monetization
- Free access dla members (community value)
- Sponsored War Rooms: firms pay G-BOSS to sponsor specific War Room (np. €5k-50k)
- Premium insights report: €199 po zamknięciu War Room (exclusive analysis)
- Expert consultations: Elite included, Partner/VIP pay €99/30min

### MVP vs V2
- **V1.1:** Basic War Room (manually activated, basic sections)
- **V2:** Full AI-automated, expert sessions, analytics, knowledge base integration

### Database Schema
**war_rooms** — id, title, description, category, status (active/archived), activated_at, archived_at, sponsor_id (optional)
**war_room_sections** — id, war_room_id, type (summary/discussion/resources/etc.), content (JSONB), order
**war_room_posts** — id, war_room_id, section_id, user_id, content, attachments, created_at
**war_room_members** — user_id, war_room_id, role (member/expert/moderator), joined_at

---

## PROP-26: TENDER & GOVERNMENT CONTRACT INTEGRATION

### Koncept
Integracja z government tender systems (TED w EU, SAM.gov w USA, BZP w Polsce). G-BOSS pokazuje tendery relevant dla userów, pomaga w aplikacji (AI generuje proposal drafts), trackuje status. Startupy i SMEs rzadko aplikują bo process is complex — G-BOSS to ułatwia.

### Funkcjonalności

**26.1. Tender Aggregation**
G-BOSS scrapuje (legally, via official APIs) tendery z:
- **EU:** TED (Tenders Electronic Daily) — ~500,000 tenders/year
- **Polska:** BZP (Biuletyn Zamówień Publicznych), e-zamowienia.gov.pl
- **Niemcy:** bund.de, BeschA
- **UK:** gov.uk/contracts-finder, Tenders Electronic Daily UK
- **USA:** SAM.gov, state-level portals
- **Worldwide:** UN Global Marketplace, World Bank procurement

**26.2. Smart Matching**
AI analizuje user profile i filtruje relevant tenders:
- Category match
- Geographic match
- Budget range fit
- Certifications required (user has? dostanę matching)
- Eligibility criteria (company size, years in business, etc.)

**26.3. Tender Feed**
Per user personalized feed:
- **Today's tenders** (matching criteria)
- **Deadline approaching** (submit soon!)
- **Hot tenders** (high value, low competition)
- **Saved tenders** (watching)
- **Applied tenders** (tracking status)

**26.4. Tender Detail Page**
Kompletny view:
- Original source link
- Buyer information
- Budget
- Deadline
- Requirements (translated if needed)
- Similar past tenders (AI-identified)
- Success probability (AI estimate based on historical data)
- Competitors likely to apply
- Required documents checklist

**26.5. AI Proposal Generator (VIP/Elite)**
AI pomaga w proposal:
- Scanuje tender requirements
- Genuje draft proposal tailored do requirements
- Uses user's profile, past work, certifications
- Suggests pricing strategy
- Edit + finalize
- One-click submit (where platform supports)

**26.6. Collaboration Mode**
- Tworzy Deal Room for tender application
- Invite team members
- Assign sections (legal, technical, commercial)
- Version control dla proposal document
- Internal review workflow
- Submission tracking

**26.7. Post-Submission Tracking**
- Track status: submitted / under evaluation / awarded / rejected
- Receive notifications on status changes
- Post-mortem analysis (won/lost) z AI insights
- Feedback loop to improve future proposals

**26.8. Consortium Building**
Dla dużych tenders wymagających consortium:
- "Looking for partners for €5M EU infrastructure tender"
- AI matches compatible partners
- Group Deal Room dla coordination
- Legal templates dla JV agreements

**26.9. Compliance & Documentation**
- EU: automatyczne sprawdzanie GDPR compliance
- Polska: KRK (criminal record), ZUS, US confirmations
- Certyfikaty: auto-attach relevant certs z profile
- Documents checklist per tender type

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Browse tenders | ✅ | ✅ | ✅ | ✅ | ✅ |
| Tender feed (personalized) | ❌ | ⚠️ Basic | ✅ | ✅ | ✅ |
| Save tenders | ❌ | ⚠️ 5 | 25 | 100 | Unlimited |
| Application tracking | ❌ | ❌ | ✅ | ✅ | ✅ |
| AI proposal generator | ❌ | ❌ | ❌ | ✅ 5/mo | ✅ Unlimited |
| Consortium building | ❌ | ❌ | ❌ | ✅ | ✅ |
| Success analytics | ❌ | ❌ | ❌ | ❌ | ✅ |
| White-glove support | ❌ | ❌ | ❌ | ❌ | ✅ |

### Monetization Options

**Option A: Premium Add-On**
€99/mo "Tender Access" add-on do subscription

**Option B: Success Fee**
Free to use, 1-3% fee od awarded contract value (auto-invoiced)

**Option C: Hybrid (Recommended)**
- Free basic access (browse, save)
- Premium access (AI proposal, advanced analytics) jako add-on €99/mo
- Success Fee 1% od contracts awarded via G-BOSS (in addition to add-on)

### Legal Compliance
- Tender data: 100% public, legal to aggregate
- NO scraping za login — tylko public APIs
- Attribution do original source (required by TED, SAM.gov)
- Rate limiting dla fair use
- Data refresh: every 1-4h dla critical sources

### MVP vs V2
- **V2:** Basic tender aggregation (EU TED, BZP Poland) + personalized feed
- **V3:** Global aggregation (UN, World Bank), AI proposal generator, consortium building

### Database Schema
**tenders** — id, source (ted/bzp/sam), external_id, title, description (translated), category, budget_range, deadline, buyer, requirements (JSONB), source_url, scraped_at, hot_score
**tender_matches** — tender_id, user_id, match_score, notified, viewed
**tender_applications** — id, tender_id, user_id, deal_room_id (collaboration), status, submitted_at, awarded
**tender_proposals** — id, application_id, version, content, generated_by_ai (boolean)

---

## PROP-28: DEAL ROOM TIME MACHINE

### Koncept
Dla serial dealmakers (VIP/Elite): szybkie tworzenie nowego Deal Room bazując na poprzednim zamkniętym deal. "Replicate this deal for new supplier" → auto-populate structure, skopiowanie NDA template, similar terms. Oszczędność czasu dla osób zamykających 20+ dealów rocznie.

### Funkcjonalności

**28.1. "Use as Template" Button**
W każdym zamkniętym Deal Room (WON) widoczny button:
- "Use as Template for New Deal"
- "Replicate for Similar Counterparty"

**28.2. Template Creation**
Click → opens New Deal Room wizard z pre-populated:
- Deal Type (ten sam)
- Deal Structure (stages, sub-stages)
- NDA template (ten sam lub sugeruje alternative)
- Document checklist (z poprzedniego dealu, customized)
- Standard terms (payment, delivery, warranty)
- AI-suggested pricing (based on historical)

**28.3. Counterparty Selection**
- Search nowego supplier
- AI sugeruje: "Podobni suppliers do poprzedniego": X, Y, Z
- Auto-compare: historical deals z tymi supplierami vs target

**28.4. Template Library (Personal)**
User has "My Templates" section:
- Zapisane custom templates
- Each z historią (ile razy użyty, success rate)
- Edit/Delete templates
- Tag templates (branża, typ dealu)

**28.5. Smart Adjustments**
AI sugeruje zmiany z poprzedniego deal:
- "Inflation +5% vs last year — suggest price adjustment"
- "New regulations since last deal — added compliance checklist"
- "This supplier ma lower Trust Score — suggest additional due diligence"

**28.6. Share Templates (Elite)**
- Team members mogą share templates
- Company-wide template library
- Permissions per template

**28.7. Marketplace Templates (V2)**
- Top-performing templates available w marketplace
- Sellers: €9.99-49.99 per template
- Anonymized deal structure (no PII)
- Community ratings
- G-BOSS takes 30% fee

**28.8. Template Analytics**
- Time saved per template use (avg 45 min → 5 min creation)
- Success rate dealów z templates vs from scratch
- Most reused templates (personal + community)

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Use as Template button | ❌ | ❌ | ❌ | ✅ | ✅ |
| Personal template library | ❌ | ❌ | ❌ | ✅ 10 | ✅ Unlimited |
| Smart AI adjustments | ❌ | ❌ | ❌ | ⚠️ Basic | ✅ Full |
| Share templates (team) | ❌ | ❌ | ❌ | ❌ | ✅ |
| Marketplace templates | ❌ | ❌ | ⚠️ Browse | ✅ Use | ✅ Sell |

### MVP vs V2
- **V2:** Basic Time Machine (Use as Template + Personal Library)
- **V3:** Smart adjustments, team sharing, marketplace

### Database Schema
**deal_room_templates** — id, created_by_user_id, source_deal_room_id, name, deal_type, structure (JSONB), documents_checklist (JSONB), standard_terms (JSONB), tags, is_public, price, times_used, avg_success_rate
**template_usage_log** — template_id, used_by_user_id, used_at, resulted_deal_room_id, outcome (won/lost/cancelled)

---

## PROP-30: GREEN DEALS — ESG TRACKING

### Koncept
Każdy deal może być oznaczony z ESG metadata (Environmental, Social, Governance): carbon footprint, fair labor, sustainability. Buyers szukający green suppliers filtrują deals. G-BOSS generuje ESG Reports dla korporacji (required by EU CSRD — Corporate Sustainability Reporting Directive, obowiązuje 2024+). Target: korporacje pod pressure ESG compliance — bardzo hot market w EU.

### Funkcjonalności

**30.1. ESG Tagging dla Dealów**
Przy tworzeniu / zamykaniu Deal Room, user może dodać ESG metadata:

**Environmental:**
- Carbon footprint (CO2 equivalent emissions)
- Renewable energy used (%)
- Recycled materials (%)
- Circular economy practices
- Packaging sustainability (plastic-free, biodegradable)
- Transport method (truck/rail/air — carbon impact)

**Social:**
- Fair labor certifications
- Living wage compliance
- Gender equality metrics
- Local employment (% local vs outsourced)
- Supply chain transparency
- Conflict minerals policy

**Governance:**
- Anti-corruption practices
- Ethics code compliance
- Whistleblower policies
- Board diversity
- Financial transparency
- Data privacy standards

**30.2. ESG Badge System**
Deals które pass ESG criteria dostają badges:
- 🌱 **Green Deal** (environmental criteria met)
- 👥 **Social Impact Deal** (social criteria met)
- 🛡️ **Ethical Deal** (governance criteria met)
- ⭐ **ESG Certified** (all three criteria met)
- 🏆 **ESG Platinum** (top 10% ESG scores)

**30.3. ESG Filtering w Search**
Buyers mogą filtrować:
- "Only show suppliers with Green Deal history"
- "Show carbon-negative suppliers"
- "Fair Trade certified only"
- "Locally sourced (within 500km)"

**30.4. Automatic ESG Scoring**
AI analizuje deal metadata + user profile:
- ESG Score per deal (0-100)
- ESG Score per supplier (aggregated)
- ESG Score per buyer (procurement practices)
- Benchmarks per industry

**30.5. CSRD Compliance Reports (V2)**
Auto-generated reports dla EU CSRD compliance:
- Scope 1, 2, 3 emissions (kategorie wg GHG Protocol)
- Social impact metrics
- Governance disclosures
- Value chain assessment
- Materiality analysis
- Double materiality (impact + financial)
- Format: compliant z ESRS (European Sustainability Reporting Standards)

**30.6. ESG Verification (Optional)**
Users mogą ESG claims zweryfikować:
- Self-declaration (default, visible "Self-reported")
- Third-party audit (Partnership z audit firms): "Verified by [Audit Firm]"
- AI-verified (document analysis): "AI-verified claim"

**30.7. Carbon Offset Integration (V2)**
- Partner z carbon offset providers (Pachama, Verra, Gold Standard)
- Deal finalization: "Offset this deal's carbon footprint? +€45"
- Offset certificate generated
- Reporting: total platform offsets

**30.8. ESG Leaderboards**
Publiczne rankings:
- Top ESG Suppliers (per industry)
- Most Sustainable Deals This Quarter
- Top Green Buyers (procurement with ESG focus)

**30.9. ESG Insights Dashboard (Elite)**
- User's ESG performance over time
- Benchmark vs industry peers
- Improvement recommendations
- Trend analysis
- Risk indicators (ESG-related reputation risks)

**30.10. ESG-Linked Pricing Advantages**
- Suppliers z wysokim ESG Score mogą charge premium
- Buyers z wysokim ESG Score get "preferred partner" perks
- ESG-aligned deals get priority w search results (configurable)

### Tier Availability

| Feature | Trial | Member | Partner | VIP | Elite |
|---------|-------|--------|---------|-----|-------|
| Add ESG tags to deals | ❌ | ✅ | ✅ | ✅ | ✅ |
| ESG badges on deals | ❌ | ✅ | ✅ | ✅ | ✅ |
| ESG filtering w search | ❌ | ✅ | ✅ | ✅ | ✅ |
| ESG Score display | ❌ | ⚠️ Own only | ✅ | ✅ | ✅ |
| CSRD reports | ❌ | ❌ | ❌ | ❌ | ✅ |
| Third-party verification | ❌ | ❌ | ⚠️ Paid | ✅ Paid | ✅ Paid |
| Carbon offset checkout | ❌ | ✅ | ✅ | ✅ | ✅ |
| ESG Leaderboards | ✅ | ✅ | ✅ | ✅ | ✅ |
| ESG Insights dashboard | ❌ | ❌ | ❌ | ❌ | ✅ |

### Monetization

**Premium ESG Features:**
- CSRD Compliance Report (Elite): Included
- CSRD Compliance Report (Others): €199 per report
- Third-party ESG verification: €299-999 (audit firm pricing, G-BOSS takes 20%)
- Carbon offset: €5-€100 per deal (commission 10%)
- ESG Consulting (V2): Partnership z consulting firms, 15% referral fee

### Strategic Value
**Dlaczego to jest KRYTYCZNE w EU:**
- EU CSRD: obowiązkowe dla ~50,000 firm od 2024-2028
- ESG reporting mandates rosnące globally
- B2B buyers increasingly require ESG disclosure from suppliers
- Generations Z/Alpha procurement teams prioritize sustainability
- Investment firms require ESG due diligence

**G-BOSS position:**
- First B2B platform z integrated ESG tracking
- Reduces compliance burden dla subscribers
- Creates competitive advantage dla sustainable businesses
- Opens premium pricing tier

### MVP vs V2
- **V1.1:** Basic ESG (tagging, badges, filtering, Scoring)
- **V2:** CSRD reports, third-party verification, carbon offset, insights dashboard
- **V3:** AI-driven ESG predictions, automated compliance updates, global standards

### Database Schema
**deal_esg_metadata** — deal_room_id, environmental (JSONB), social (JSONB), governance (JSONB), verification_level (self/audit/ai), esg_score, badges (array)
**esg_audit_records** — id, deal_room_id, auditor, verified_at, valid_until, certificate_url
**esg_user_profile** — user_id, overall_esg_score, environmental_score, social_score, governance_score, trend_90d, industry_percentile
**carbon_offsets** — id, deal_room_id, user_id, tons_co2, provider, certificate_id, amount_paid, offset_date
**csrd_reports** — id, user_id, reporting_year, report_data (JSONB), generated_at, paid_tier

---

## AKTUALIZACJA MVP SCOPE z PROP-20, 21, 22, 23, 26, 28, 30

### V1.1 — dodane:
- **PROP-20: Surplus Capacity Marketplace — Basic**
- **PROP-21: RFQ System — Basic**
- **PROP-22: Supplier Scorecard — Basic** (po zebraniu danych)
- **PROP-23: War Rooms — Basic**
- **PROP-30: Green Deals ESG — Basic** (tagging, badges, filtering)

### V2.0 — dodane:
- **PROP-20 Advanced:** AI matching, Request for Surplus, Sustainability badges
- **PROP-21 Advanced:** AI analysis, industry templates, BAFO workflow
- **PROP-22 Advanced:** AI insights, category-specific KPIs, paid boosting
- **PROP-23 Full:** Automated activation, expert sessions, knowledge base
- **PROP-26: Tender & Government Contracts — Basic** (EU TED, BZP Poland)
- **PROP-28: Deal Room Time Machine — Basic**
- **PROP-30 Advanced:** CSRD reports, third-party verification, carbon offset

### V3.0 — dodane:
- **PROP-26 Full:** Global tender aggregation, AI proposal generator, consortium building
- **PROP-28 Full:** Smart AI adjustments, team sharing, marketplace templates
- **PROP-30 Full:** AI-driven ESG predictions, automated compliance updates

---

## ZAKTUALIZOWANA LICZBA FEATURES

**Previously:** 109 features
**Now:** 109 + 7 new (PROP-20, 21, 22, 23, 26, 28, 30) = **116 unique features**

## ZAKTUALIZOWANY REVENUE STREAMS

Nowe revenue streams z tych 7 PROP:

**From PROP-20 (Surplus Capacity):**
- Transaction fee 2% of surplus deals
- Premium listings €49/post
- Urgency boost €99

**From PROP-21 (RFQ):**
- Premium RFQ fees €9-29/RFQ (tier-based)
- Success Fee 1% of awarded contracts
- Featured RFQ €99

**From PROP-22 (Scorecard):**
- Featured boosting €99/mo (Partner+)

**From PROP-23 (War Rooms):**
- Sponsored War Rooms €5-50k each
- Premium insights reports €199

**From PROP-26 (Tenders):**
- Premium add-on €99/mo
- Success Fee 1% of awarded contracts

**From PROP-28 (Time Machine):**
- Template marketplace 30% commission

**From PROP-30 (Green Deals):**
- CSRD reports €199 (or Elite included)
- Third-party verification referrals 20%
- Carbon offset commission 10%

**Nowe łączne revenue projection:**
- V1.1 revenue diversification: +8-12% (vs poprzednio ~5%)
- V2.0 projection: +15-20% dodatkowych streams
- V3.0: enterprise-scale additions (consulting partnerships, white-label)
