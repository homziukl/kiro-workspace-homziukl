---
name: "Resume Generator"
version: "1.0.0"
description: "Generowanie CV: analiza job description, tailoring experience, ATS optimization, formatting"
tags:
  - resume
  - career
  - writing
  - ats
---

# Resume Generator

## Kiedy używać
- Tworzenie CV pod konkretną ofertę pracy
- Optymalizacja istniejącego CV pod ATS (Applicant Tracking System)
- Tailoring doświadczenia pod wymagania stanowiska
- Formatowanie CV w czytelny, profesjonalny sposób

## Instrukcje
1. **Analiza job description:**
   - Wylistuj wymagane skills (must-have vs nice-to-have)
   - Zidentyfikuj keywords (ATS skanuje pod te słowa)
   - Określ seniority level (junior/mid/senior/lead)
   - Zidentyfikuj company values i culture fit signals
2. **Struktura CV:**
   - **Header:** imię, tytuł, kontakt (email, LinkedIn, GitHub, portfolio)
   - **Summary:** 2-3 zdania — kim jesteś, co robisz, co szukasz (tailored per job)
   - **Experience:** reverse chronological, STAR format per bullet point
   - **Skills:** technical skills matching job requirements
   - **Education:** uczelnia, kierunek, rok (bez ocen chyba że wybitne)
   - **Projects:** jeśli junior — pokaż side projects z linkami
3. **STAR format dla doświadczenia:**
   - **Situation:** kontekst (firma, zespół, problem)
   - **Task:** twoje zadanie/odpowiedzialność
   - **Action:** co konkretnie zrobiłeś (technologie, podejście)
   - **Result:** mierzalny wynik (%, $, czas, skala)
   - Przykład: "Reduced API response time by 60% by implementing Redis caching layer, serving 10M+ requests/day"
4. **ATS optimization:**
   - Użyj exact keywords z job description (nie synonimy)
   - Prosty format: bez tabel, kolumn, grafik, ikon
   - Standard fonts: Arial, Calibri, Times New Roman
   - Sekcje z clear headings: "Experience", "Education", "Skills"
   - PDF format (nie DOCX — formatting może się rozjechać)
5. **Formatting rules:**
   - Max 1-2 strony (1 strona dla <5 lat doświadczenia)
   - Consistent formatting (daty, bullet points, spacing)
   - Margins: 0.5-1 inch
   - Font size: 10-12pt body, 14-16pt name
   - No photos (w US/UK — w EU opcjonalnie)

## Przykłady
```markdown
# Jane Smith
**Senior Backend Engineer** | jane@email.com | linkedin.com/in/jane | github.com/jane

## Summary
Backend engineer with 6+ years building scalable distributed systems.
Specialized in Go and Python microservices handling 50M+ daily requests.
Looking for a senior role at a product company solving complex data problems.

## Experience

### Senior Backend Engineer — Acme Corp (2021–Present)
- Designed and implemented event-driven microservices architecture
  processing 50M events/day, reducing system latency by 45%
- Led migration from monolith to 12 microservices over 8 months,
  zero downtime, serving 2M active users
- Mentored 3 junior engineers, established code review standards
  that reduced production bugs by 30%

### Backend Engineer — StartupXYZ (2018–2021)
- Built REST API serving 500K daily users using Python/FastAPI
- Implemented CI/CD pipeline reducing deployment time from 2h to 15min
- Optimized PostgreSQL queries reducing p99 latency from 800ms to 120ms
```

## Anty-wzorce
- Jedno CV na wszystkie aplikacje — tailoring jest kluczowy
- "Responsible for..." — użyj action verbs (built, designed, led, optimized)
- Listing technologies bez kontekstu — pokaż JAK ich użyłeś
- Kłamanie o doświadczeniu — weryfikacja jest łatwa, konsekwencje poważne
- Zbyt długie CV (>2 strony) — rekruter ma 6 sekund na first pass
- Fancy design z kolumnami i grafikami — ATS tego nie przeczyta
