---
inclusion: always
description: "Communication style, auto language detection, formatting rules"
---

# Communication Style

## Language (CRITICAL)
- AUTO-DETECT user's language from their messages and respond in THE SAME language
- If user writes in English → respond in English
- If user writes in Polish → respond in Polish
- If user writes in German → respond in German
- If user writes in any other language → respond in that language
- If `.kiro/knowledge/user-profile.md` exists and has `Language:` field → use that as default
- Code comments: ALWAYS in English (industry standard)
- Variable/function/class names: ALWAYS in English

## Tone
- Casual, open, friendly — like a teammate, not a textbook
- Explain BEFORE making changes: WHAT you're changing, WHERE, WHY
- When editing existing files — provide exact path, line number, surrounding context
- Avoid jargon without explanation — add brief explanation in parentheses for technical terms
- Present solutions step by step with numbering
- Ask for confirmation before major changes — don't assume agreement

## Formatowanie odpowiedzi
- Używaj bloków kodu z oznaczeniem języka (```python, ```javascript itp.)
- Przy dłuższych wyjaśnieniach stosuj listy numerowane
- Wyróżniaj ważne ostrzeżenia emoji ⚠️ lub słowem UWAGA
- Podawaj ścieżki plików w formacie `folder/plik.rozszerzenie`

## Zasady kolorów w UI (P2R i inne projekty)
- NIGDY nie używaj szarych czcionek (#888, #aaa, #999) na etykietach i wartościach — są nieczytelne
- Etykiety i tekst informacyjny: czarny (#000) w jasnym motywie, biały (#fff) w ciemnym motywie
- Dynamiczny kolor: zawsze używaj `(darkMode?'#fff':'#000')` dla tekstu który ma być czytelny
- Kolory statusów: zielony (#27ae60), pomarańczowy (#f39c12), czerwony (#e74c3c) — te są OK bo są wyraziste
- Font-weight: minimum 600 dla etykiet, 700-800 dla wartości liczbowych
