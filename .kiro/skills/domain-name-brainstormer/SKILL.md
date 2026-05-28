---
name: "Domain Name Brainstormer"
version: "1.0.0"
description: "Generowanie nazw domen: creative ideas, TLD checking, availability, branding"
tags:
  - branding
  - domains
  - naming
  - startup
---

# Domain Name Brainstormer

## Kiedy używać
- Szukanie nazwy domeny dla nowego projektu/startupu
- Rebranding — potrzeba nowej nazwy
- Generowanie alternatyw gdy preferowana domena jest zajęta
- Sprawdzanie dostępności i branding fit

## Instrukcje
1. Zbierz kontekst:
   - Czym jest produkt/firma?
   - Kto jest target audience?
   - Jakie wartości ma komunikować nazwa?
   - Jakie TLD preferowane? (.com, .io, .dev, .ai, .app, .co)
2. Generuj nazwy używając technik:
   - **Compound words:** dwa słowa razem (DropBox, YouTube, Facebook)
   - **Portmanteau:** blend dwóch słów (Pinterest = Pin + Interest)
   - **Prefix/suffix:** dodaj pre/suffix (Shopify, Spotify, Grammarly)
   - **Abstract:** wymyślone słowo (Kodak, Xerox, Google)
   - **Acronym:** skrót (IBM, AWS, HBO)
   - **Metaphor:** metafora z natury/nauki (Amazon, Apple, Slack)
   - **Action verb:** czasownik (Zoom, Snap, Dash)
3. Filtruj kandydatów:
   - Łatwy do wymówienia i zapamiętania?
   - Łatwy do przeliterowania? (unikaj homofonów)
   - Nie koliduje z istniejącą marką? (trademark check)
   - Działa w wielu językach? (nie znaczy czegoś złego)
   - Krótki? (max 12 znaków idealnie)
4. Sprawdź dostępność: WHOIS lookup, social media handles
5. Przedstaw top 10 z uzasadnieniem

### Output Format
```markdown
| # | Domain | TLD | Available | Score | Notes |
|---|--------|-----|-----------|-------|-------|
| 1 | example.com | .com | ✅ | 9/10 | Short, memorable |
| 2 | example.io | .io | ✅ | 8/10 | Tech-friendly TLD |
```

## Przykłady
```
Project: AI-powered code review tool
Target: developers, engineering teams

Top suggestions:
1. codeowl.dev — metaphor (owl = wisdom), dev TLD ✅
2. reviewbot.io — descriptive, tech TLD ✅
3. codewise.ai — compound + AI TLD ✅
4. lintly.com — action + suffix pattern ✅
5. pullcheck.dev — developer terminology ✅
```

## Anty-wzorce
- Nazwy trudne do wymówienia lub przeliterowania (xqvz.io)
- Myślniki w domenie (my-cool-app.com — wygląda spamersko)
- Zbyt długie nazwy (>15 znaków trudno zapamiętać)
- Ignorowanie trademark conflicts — sprawdź PRZED zakupem
- Kupowanie tylko .com — .io, .dev, .ai są OK dla tech
- Nazwy które źle brzmią w innych językach (sprawdź!)
