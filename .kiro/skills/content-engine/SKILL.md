---
name: "Content Engine"
version: "1.0.0"
description: "Multi-platform social content and repurposing workflows"
tags:
  - content
  - social-media
  - marketing
  - repurposing
  - newsletter
---

# Content Engine

## Kiedy używać
Przy tworzeniu i repurposingu treści na wiele platform. Aktywuj gdy:
- Przekształcasz artykuł/blog w posty social media
- Tworzysz content calendar z harmonogramem publikacji
- Dostosowujesz treść do specyfiki platformy (Twitter/X, LinkedIn, Instagram)
- Budujesz newsletter z istniejących treści
- Śledzisz metryki i analizujesz engagement

## Instrukcje
1. **Content pillar**: jeden długi artykuł (pillar content) → 5-10 krótszych formatów na różne platformy
2. **Twitter/X**: max 280 znaków. Hook w pierwszym zdaniu. Thread: 3-7 tweetów, każdy samodzielny. Emoji oszczędnie (1-2 max)
3. **LinkedIn**: 1300 znaków optimal. Pierwsza linia = hook (widoczna przed "see more"). Krótkie akapity (1-2 zdania). Hashtagi na końcu (3-5)
4. **Instagram**: caption max 2200 znaków. Pierwsze 125 znaków widoczne. Hashtagi: 5-15 relevantnych. CTA w caption
5. **Newsletter**: subject line < 50 znaków. Preview text 40-90 znaków. Struktura: TL;DR → główna treść → linki → CTA
6. **Repurposing flow**: Blog → Twitter thread → LinkedIn post → Newsletter section → Instagram carousel
7. **Scheduling**: najlepsze godziny — LinkedIn: wt-czw 8-10, Twitter: wt-pt 9-12, Instagram: pon-pt 11-13
8. **Tone adaptation**: LinkedIn = profesjonalny, Twitter = zwięzły i bezpośredni, Instagram = wizualny i inspirujący
9. **Analytics tracking**: UTM params na każdym linku. Format: `?utm_source=platform&utm_medium=social&utm_campaign=nazwa`
10. **Batch creation**: twórz content na tydzień naraz, nie dzień po dniu

## Przykłady

```markdown
# Repurposing: Blog → Multi-platform

## Źródło: Blog post "5 wzorców projektowych w Go" (2000 słów)

### → Twitter/X Thread (5 tweetów)
1/ Używasz Go w produkcji? Oto 5 wzorców które zmienią jakość Twojego kodu 🧵

2/ 1. Repository Pattern — oddziel logikę biznesową od dostępu do danych.
Interface + implementacja = łatwe testowanie i wymiana storage.

3/ 2. Functional Options — zamiast 15 parametrów w konstruktorze,
użyj `WithTimeout(5*time.Second)`. Czytelne i rozszerzalne.

[...]

5/ 5. Circuit Breaker — gdy zewnętrzny serwis pada, nie bombarduj go requestami.
Fail fast, retry z backoff. Twoi użytkownicy Ci podziękują.

### → LinkedIn Post
Pracuję z Go od 4 lat i te 5 wzorców projektowych zmieniły jakość mojego kodu.

Repository Pattern → testowalność
Functional Options → czytelne API
[...]

Który wzorzec używasz najczęściej? Podziel się w komentarzach.

#golang #softwareengineering #designpatterns

### → Newsletter Section
**🔧 Wzorce Go w praktyce**
Nowy artykuł na blogu — 5 wzorców projektowych które stosuję w każdym projekcie Go.
[Czytaj więcej →](url?utm_source=newsletter&utm_medium=email&utm_campaign=go-patterns)
```

## Anty-wzorce
- Copy-paste tego samego tekstu na wszystkie platformy — każda ma inny format i ton
- Zbyt dużo hashtagów (> 15 na Instagram, > 5 na LinkedIn) — wygląda jak spam
- Brak CTA — post bez pytania lub zachęty do akcji generuje mniej engagement
- Publikowanie bez UTM params — nie wiesz skąd przychodzi ruch
- Ignorowanie analytics — publikujesz w ciemno, nie wiesz co działa
- Newsletter jako wall of text — skanuj, nie czytaj. Używaj nagłówków i bullet points
- Brak spójności wizualnej — każdy post wygląda inaczej, brak rozpoznawalności marki
