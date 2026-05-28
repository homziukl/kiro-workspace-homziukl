---
name: "Article Writing"
version: "1.0.0"
description: "Long-form writing in a supplied voice without generic AI tone"
tags:
  - writing
  - article
  - blog
  - seo
  - content
---

# Article Writing

## Kiedy używać
Przy pisaniu długich artykułów, postów blogowych i treści eksperckich. Aktywuj gdy:
- Piszesz artykuł techniczny lub blogpost
- Potrzebujesz dopasować styl do istniejącego głosu autora (voice matching)
- Optymalizujesz treść pod SEO
- Integrujesz research i cytaty ze źródeł
- Chcesz uniknąć generycznego tonu AI

## Instrukcje
1. **Voice matching**: przeanalizuj 2-3 istniejące teksty autora. Zwróć uwagę na: długość zdań, ulubione zwroty, poziom formalności, użycie metafor, strukturę akapitów
2. **Struktura**: Hook (pierwsze 2 zdania przyciągają uwagę) → Context (dlaczego to ważne) → Body (główna treść z podtytułami) → Conclusion (podsumowanie + CTA)
3. **Hook patterns**: pytanie retoryczne, zaskakująca statystyka, kontrowersyjna teza, osobista anegdota, problem czytelnika
4. **Akapity**: max 3-4 zdania. Jeden akapit = jedna myśl. Krótkie akapity są łatwiejsze do skanowania
5. **Podtytuły (H2/H3)**: co 200-300 słów. Informacyjne, nie clickbaitowe. Zawierają keyword gdy naturalnie pasuje
6. **SEO**: keyword w tytule, pierwszym akapicie, 2-3 podtytułach. Keyword density 1-2%. Meta description 150-160 znaków
7. **Cytaty i źródła**: inline links `[opis](url)`, nie footnotes. Parafrazuj zamiast cytować dosłownie. Podawaj datę publikacji źródła
8. **Unikaj AI-tonu**: nie używaj "In conclusion", "It's worth noting", "Let's dive in", "In today's world", "game-changer", "leverage", "delve"
9. **Readability**: Flesch-Kincaid Grade Level 8-10 (zrozumiały dla szerokiej publiczności). Unikaj żargonu bez wyjaśnienia
10. **Długość**: 1500-2500 słów dla standardowego artykułu, 3000-5000 dla deep dive

## Przykłady

```markdown
# Struktura artykułu technicznego

## Hook + Context (100-150 słów)
Zaskakujący fakt lub problem czytelnika. Dlaczego powinien czytać dalej.

## Sekcja 1: Problem (300-400 słów)
Opis problemu z konkretnymi przykładami. Dane, statystyki.

## Sekcja 2: Rozwiązanie (400-600 słów)
Krok po kroku. Kod, diagramy, screenshoty.

## Sekcja 3: Praktyka (300-400 słów)
Real-world case study. Wyniki, metryki.

## Podsumowanie + CTA (100-150 słów)
Kluczowe wnioski (max 3). Co czytelnik powinien zrobić dalej.
```

```markdown
# Voice matching checklist
- [ ] Przeanalizowałem 2-3 istniejące teksty autora
- [ ] Zidentyfikowałem: ton (formalny/nieformalny), długość zdań, ulubione zwroty
- [ ] Pierwszy draft napisany w zidentyfikowanym stylu
- [ ] Sprawdziłem czy nie wkradły się AI-izmy ("delve", "leverage", "game-changer")
- [ ] Przeczytałem na głos — czy brzmi jak autor?
```

## Anty-wzorce
- Generyczny wstęp "In today's fast-paced world..." — nudny, natychmiast rozpoznawalny jako AI
- Zbyt długie akapity (> 5 zdań) — czytelnik traci wątek
- Keyword stuffing — powtarzanie frazy kluczowej w każdym zdaniu
- Brak konkretów — "wiele firm" zamiast "37% firm z raportu Gartner 2024"
- Pasywna strona ("zostało zaimplementowane") zamiast aktywnej ("zaimplementowaliśmy")
- Listy bez kontekstu — bullet points nie zastąpią wyjaśnienia
- Brak CTA na końcu — czytelnik nie wie co robić dalej
