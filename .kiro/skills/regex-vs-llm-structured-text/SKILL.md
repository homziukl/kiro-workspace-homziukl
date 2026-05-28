---
name: "Regex vs LLM Structured Text"
version: "1.0.0"
description: "Decision framework: when to use regex vs LLM for text parsing, hybrid approaches, performance, cost"
tags:
  - regex
  - llm
  - text-parsing
  - decision-framework
  - hybrid
---

# Regex vs LLM Structured Text

## Kiedy używać
Przy parsowaniu i ekstrakcji danych z tekstu. Aktywuj ten skill gdy:
- Musisz wybrać między regex a LLM do parsowania tekstu
- Parsujesz semi-structured data (logi, emaile, dokumenty)
- Potrzebujesz hybrid approach (regex + LLM)
- Optymalizujesz koszt i wydajność text processing pipeline

## Instrukcje
1. **Decision matrix**: regex dla structured/predictable patterns, LLM dla unstructured/variable text
2. **Regex when**: format jest stały, wzorzec jest jasny, wydajność krytyczna, koszt musi być zero
3. **LLM when**: format jest zmienny, potrzebne rozumienie kontekstu, edge cases są liczne
4. **Hybrid**: regex dla prostych pól (daty, emaile, URL), LLM dla złożonych (intencja, sentiment)
5. **Performance**: regex = mikrosekundy, LLM = sekundy — 1000x różnica
6. **Cost**: regex = free, LLM = $0.001-0.03 per request — przy dużym wolumenie to się sumuje
7. **Accuracy**: regex = 100% dla known patterns, LLM = 95-99% ale obsługuje unknown patterns
8. **Maintenance**: regex = trudne do utrzymania przy złożonych wzorcach, LLM = prompt update
9. **Fallback**: regex first → jeśli fail → LLM (best of both worlds)
10. **Validation**: zawsze waliduj output LLM z schema (Zod, Pydantic) — LLM może hallucinate

## Przykłady

```markdown
# Decision matrix
| Kryterium | Regex | LLM | Hybrid |
|-----------|-------|-----|--------|
| Stały format (CSV, JSON) | ✅ | ❌ | — |
| Zmienny format (email body) | ❌ | ✅ | — |
| Daty, emaile, URL | ✅ | ❌ | — |
| Intencja, sentiment | ❌ | ✅ | — |
| Logi z known format | ✅ | ❌ | — |
| Logi z unknown format | ❌ | ✅ | — |
| Wysoki wolumen (>10k/s) | ✅ | ❌ | ✅ |
| Niski wolumen (<100/day) | — | ✅ | — |
```

```typescript
// Hybrid approach: regex for simple fields, LLM for complex
interface ParsedEmail {
  from: string;
  date: string;
  subject: string;
  intent: 'question' | 'complaint' | 'request' | 'info';
  urgency: 'low' | 'medium' | 'high';
}

function parseEmail(raw: string): ParsedEmail {
  // Regex for structured fields (fast, free, 100% accurate)
  const from = raw.match(/From: (.+)/)?.[1] ?? '';
  const date = raw.match(/Date: (.+)/)?.[1] ?? '';
  const subject = raw.match(/Subject: (.+)/)?.[1] ?? '';

  // LLM for semantic fields (slower, costs money, but handles variability)
  const { intent, urgency } = await classifyWithLLM(raw);

  return { from, date, subject, intent, urgency };
}
```

```typescript
// Regex-first with LLM fallback
function extractAmount(text: string): number | null {
  // Try regex first (fast, free)
  const match = text.match(/\$?([\d,]+\.?\d{0,2})/);
  if (match) return parseFloat(match[1].replace(',', ''));

  // Fallback to LLM (handles "twenty dollars", "2k", etc.)
  return extractAmountWithLLM(text);
}
```

## Anty-wzorce
- LLM dla prostych, stałych wzorców (email regex, date parsing) — overkill
- Regex dla zmiennego, naturalnego tekstu (sentiment, intencja) — zbyt kruche
- Brak walidacji output LLM (hallucinations = bad data)
- Brak fallback strategy (regex OR LLM, nigdy oba)
- Ignorowanie kosztów LLM przy dużym wolumenie
- Złożone regex zamiast prostego LLM call (unmaintainable regex)
- LLM bez structured output (JSON mode, function calling)
