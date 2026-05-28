---
name: "Content Research Writer"
version: "1.0.0"
description: "Research + pisanie: source finding, citation, hooks, section feedback, SEO"
tags:
  - writing
  - research
  - content
  - seo
---

# Content Research Writer

## Kiedy używać
- Pisanie artykułów opartych na research (blog posts, whitepapers)
- Szukanie i weryfikacja źródeł
- Tworzenie content z cytowaniami i referencjami
- Optymalizacja treści pod SEO
- Feedback na poszczególne sekcje tekstu

## Instrukcje
1. **Research phase:**
   - Zdefiniuj temat i target audience
   - Szukaj źródeł: academic papers, official docs, reputable blogs, data reports
   - Priorytetyzuj: primary sources > secondary > tertiary
   - Weryfikuj: cross-reference min. 2-3 źródła per claim
   - Zapisz wszystkie źródła z URL i datą dostępu
2. **Outline:**
   - Hook: dlaczego czytelnik powinien czytać dalej?
   - Thesis: główna teza artykułu (1 zdanie)
   - Sections: logiczny flow od problemu do rozwiązania
   - Each section: claim → evidence → analysis → transition
   - Conclusion: podsumowanie + CTA
3. **Writing:**
   - Hook patterns: zaskakująca statystyka, pytanie, anegdota, kontrowersja
   - Paragraphs: max 3-4 zdania (web reading = scanning)
   - Subheadings: co 200-300 słów (ułatwia skanowanie)
   - Active voice > passive voice
   - Concrete examples > abstract theory
   - Citations: inline `[Source Name](url)` lub footnotes
4. **SEO optimization:**
   - Target keyword w: title, H1, first paragraph, URL, meta description
   - Related keywords (LSI) naturalnie w treści
   - Internal links do powiązanych artykułów
   - External links do autorytatywnych źródeł
   - Alt text dla obrazów
   - Meta description: 150-160 znaków z keyword i CTA
5. **Section feedback:**
   - Clarity: czy czytelnik zrozumie bez kontekstu?
   - Evidence: czy claims są poparte źródłami?
   - Flow: czy przejście z poprzedniej sekcji jest naturalne?
   - Length: czy sekcja jest proporcjonalna do ważności tematu?
   - Engagement: czy jest element interaktywny (pytanie, przykład)?

## Przykłady
```markdown
## Article Outline: "Why PostgreSQL Beats MySQL for Startups in 2024"

### Hook
"73% of YC startups in the latest batch chose PostgreSQL.
Here's why — and what they know that you might not."

### Sections
1. The State of Databases in 2024 (data + trends)
2. PostgreSQL Advantages (JSONB, extensions, performance)
3. MySQL Advantages (simplicity, hosting, community)
4. Real-World Comparison (benchmarks, use cases)
5. Migration Guide (if you're switching)
6. Conclusion + Decision Framework

### SEO
- Target keyword: "PostgreSQL vs MySQL 2024"
- Related: "best database for startups", "PostgreSQL advantages"
- Meta: "PostgreSQL vs MySQL in 2024: data-driven comparison
  for startups. Benchmarks, features, and migration guide."
```

```markdown
### Citation Formats

Inline: According to [DB-Engines Ranking](https://db-engines.com),
PostgreSQL has been the fastest-growing database for 3 consecutive years.

Footnote: PostgreSQL supports JSONB indexing, enabling
sub-millisecond queries on document data.[^1]

[^1]: PostgreSQL Documentation, "JSON Types",
https://www.postgresql.org/docs/current/datatype-json.html
```

## Anty-wzorce
- Pisanie bez research — "I think" nie jest źródłem
- Cytowanie bez weryfikacji — sprawdź czy źródło jest aktualne i wiarygodne
- Keyword stuffing — SEO ≠ powtarzanie keyword 50 razy
- Wall of text — formatuj, dodaj subheadings, bullet points
- Brak CTA — czytelnik skończył czytać, co teraz?
- Plagiat — parafrazuj, cytuj, dawaj credit — nigdy nie kopiuj
