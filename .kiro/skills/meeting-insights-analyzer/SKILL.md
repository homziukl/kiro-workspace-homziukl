---
name: "Meeting Insights Analyzer"
version: "1.0.0"
description: "Analiza transkryptów spotkań: behavioral patterns, speaking ratios, action items"
tags:
  - meetings
  - analysis
  - communication
  - insights
---

# Meeting Insights Analyzer

## Kiedy używać
- Analiza transkryptów spotkań (Zoom, Teams, Google Meet)
- Identyfikacja action items i decyzji
- Analiza dynamiki grupy (kto mówi ile, kto dominuje)
- Wykrywanie conflict avoidance, filler words, leadership style

## Instrukcje
1. Parsuj transkrypt: zidentyfikuj mówców i ich wypowiedzi
2. Speaking ratio: % czasu per osoba, kto dominuje, kto milczy
3. Action items: zidentyfikuj zadania, deadlines, odpowiedzialne osoby
4. Decyzje: wylistuj podjęte decyzje z kontekstem
5. Sentiment: ogólny ton spotkania (pozytywny/neutralny/negatywny)
6. Filler words: policz "um", "uh", "like", "basically" per osoba
7. Questions asked: kto zadaje pytania, kto odpowiada
8. Topic flow: jakie tematy były omawiane i w jakiej kolejności
9. Follow-up: wygeneruj email z podsumowaniem i action items

### Format output
```markdown
## Meeting Summary
- **Date:** [data]
- **Duration:** [czas]
- **Participants:** [lista]

## Speaking Ratio
| Person | Time % | Words | Questions |
|--------|--------|-------|-----------|

## Action Items
- [ ] [Osoba] — [zadanie] — deadline: [data]

## Decisions Made
1. [Decyzja] — context: [dlaczego]

## Key Topics
1. [Temat] — [czas trwania] — [outcome]
```

## Przykłady
```
Meeting Summary:
- Duration: 45 min
- Participants: 5
- Speaking ratio: Alice 35%, Bob 25%, Carol 20%, Dave 15%, Eve 5%
- Action items: 3 (Alice: deploy by Friday, Bob: review PR, Carol: update docs)
- Decisions: 2 (switch to PostgreSQL, delay launch by 1 week)
- Sentiment: mostly positive, brief tension around timeline
- Eve barely spoke — consider following up for her input
```

## Anty-wzorce
- Analiza bez kontekstu (kto jest kim w organizacji — role mają znaczenie)
- Ignorowanie non-verbal cues (w transkrypcie ich nie ma — zaznacz to jako ograniczenie)
- Generowanie action items bez przypisania osoby i deadline
- Ocenianie osób które mało mówią jako "niezaangażowane" — mogą być introwertykami lub juniorami
- Pomijanie pytań bez odpowiedzi — to często najważniejsze tematy
